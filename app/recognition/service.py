"""MOD-REC FaceRecognizer service integrating PH-05 AlignedFace and PH-06 TemplateRepo."""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np

from app.config import AppSettings
from app.database.contracts import FaceTemplateRecord
from app.database.repositories import TemplateRepo
from app.logging import get_logger
from app.recognition.backend import SFaceBackend
from app.recognition.contracts import (
    RecognitionBackend,
    RecognitionConfig,
    RecognitionError,
    RecognitionEvidence,
)
from app.recognition.matcher import IdentityMatcher
from app.recognition.validator import validate_and_normalize_embedding
from app.vision.alignment.contracts import AlignedFace
from app.vision.detection import compute_file_sha256
from app.vision.pipeline import VisionStepOutput


class FaceRecognizer:
    """Offline face recognition service producing RecognitionEvidence (never authorization)."""

    def __init__(
        self,
        config: RecognitionConfig | None = None,
        backend: RecognitionBackend | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or RecognitionConfig()
        self._backend: RecognitionBackend = backend or SFaceBackend()
        self._matcher = IdentityMatcher(
            similarity_threshold=self._config.similarity_threshold,
            margin_threshold=self._config.margin_threshold,
            embedding_dim=self._config.embedding_dim,
            model_version=self._config.model_version,
        )
        self._logger = get_logger("MOD-REC", software_version=software_version)

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings,
        backend: RecognitionBackend | None = None,
    ) -> FaceRecognizer:
        cfg = RecognitionConfig(
            model_path=settings.recognition_model_path,
            sha256=settings.recognition_model_sha256,
            similarity_threshold=settings.recognition_similarity_threshold,
            margin_threshold=settings.recognition_margin_threshold,
            embedding_dim=settings.recognition_embedding_dim,
            model_version=settings.recognition_model_version,
            preprocessing_version=settings.alignment_version,
        )
        return cls(config=cfg, backend=backend, software_version=settings.app_version)

    def load(self, model_path: str, sha256: str) -> None:
        """Verify local SFace model SHA-256 before activating backend (REC_003 on failure)."""
        if not model_path or not model_path.strip():
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model unavailable",
                detail="model_path must not be blank",
            )
        expected_sha = sha256.strip().lower()
        if len(expected_sha) != 64 or any(c not in "0123456789abcdef" for c in expected_sha):
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model checksum invalid",
                detail="Expected 64-char hex SHA-256 digest",
            )
        path = Path(model_path)
        if not path.is_file():
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model file missing",
                detail=f"Model not found: {path.name}",
            )
        actual_sha = compute_file_sha256(path)
        if actual_sha.lower() != expected_sha:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model checksum mismatch",
                detail="Model file SHA-256 verification failed",
            )
        try:
            self._backend.load(str(path))
            if not self._backend.is_ready():
                raise RuntimeError("Backend reported not ready after load")
        except RecognitionError:
            self.close()
            raise
        except Exception as exc:
            self.close()
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition initialization failed",
                detail="Recognition backend failed to initialize",
            ) from exc

    def is_ready(self) -> bool:
        return self._backend.is_ready()

    def extract_embedding(self, aligned: AlignedFace) -> np.ndarray:
        """Extract and L2-normalize 128-D float32 embedding from validated AlignedFace."""
        if not self.is_ready():
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model not loaded",
                detail="Call load() before extracting embeddings",
            )
        if aligned.preprocessing_version != self._config.preprocessing_version:
            raise RecognitionError(
                reason_code="REC_004",
                user_message="Preprocessing version mismatch",
                detail=(
                    f"Expected {self._config.preprocessing_version}, "
                    f"got {aligned.preprocessing_version}"
                ),
            )
        if (
            not isinstance(aligned.crop_bgr, np.ndarray)
            or aligned.crop_bgr.shape != (112, 112, 3)
            or aligned.crop_bgr.dtype != np.uint8
        ):
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Invalid aligned face crop",
                detail="AlignedFace.crop_bgr must be (112, 112, 3) uint8",
            )
        raw_vec = self._backend.extract_raw(aligned.crop_bgr)
        return validate_and_normalize_embedding(raw_vec, self._config.embedding_dim)

    def extract(self, aligned: AlignedFace) -> tuple[np.ndarray, str]:
        """Implement PH-06 EmbeddingExtractorProtocol returning (unit_vec, model_version)."""
        return self.extract_embedding(aligned), self._config.model_version

    def evaluate(
        self,
        embedding: np.ndarray,
        gallery: list[FaceTemplateRecord],
        track_id: str,
        session_id: str,
        frame_id: str,
    ) -> RecognitionEvidence:
        """Match validated probe embedding against provided gallery."""
        t0 = time.perf_counter()
        evidence = self._matcher.match(
            probe_embedding=embedding,
            gallery=gallery,
            session_id=session_id,
            track_id=track_id,
            frame_id=frame_id,
        )
        evidence.duration_ms = (time.perf_counter() - t0) * 1000.0
        self._logger.info(
            "Recognition evaluated",
            extra={
                "event_type": "RecognitionEvent",
                "outcome": evidence.outcome,
                "best_score": round(evidence.best_score, 4),
                "margin": round(evidence.margin, 4),
                "model_version": evidence.model_version,
                "track_id": track_id,
            },
        )
        return evidence

    def recognize_step(
        self,
        step_output: VisionStepOutput,
        session_id: str,
        template_repo: TemplateRepo,
    ) -> RecognitionEvidence:
        """Validate current-frame VisionStepOutput, extract embedding, query repo, and match."""
        t0 = time.perf_counter()
        if (
            step_output.tracking is None
            or not step_output.tracking.evidence_valid
            or step_output.tracking.session_status != "ACTIVE"
            or step_output.tracking.session_id != session_id
            or step_output.tracking.active_track is None
        ):
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Invalid tracking state for recognition",
                detail="VisionStepOutput lacks valid ACTIVE tracking for session",
            )
        if step_output.quality is None or not step_output.quality.passed:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Quality gate not passed",
                detail="Cannot recognize frame that failed quality gate",
            )
        if step_output.aligned is None:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Aligned face unavailable",
                detail="VisionStepOutput.aligned is None",
            )

        track = step_output.tracking.active_track
        aligned = step_output.aligned
        if (
            aligned.frame_id != step_output.frame.frame_id
            or aligned.track_id != track.track_id
            or step_output.quality.frame_id != step_output.frame.frame_id
            or step_output.quality.track_id != track.track_id
        ):
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Frame or track mismatch",
                detail="Mismatched frame_id/track_id across tracking, quality, and alignment",
            )

        gallery = template_repo.get_all_enrolled_templates(
            model_version=self._config.model_version,
            preprocessing_version=self._config.preprocessing_version,
        )
        if not gallery:
            mismatched = template_repo.count_mismatched_templates(
                model_version=self._config.model_version,
                preprocessing_version=self._config.preprocessing_version,
            )
            if mismatched > 0:
                raise RecognitionError(
                    reason_code="REC_004",
                    user_message="Enrolled templates require re-enrollment",
                    detail=f"Found {mismatched} incompatible templates and 0 compatible templates",
                )

        probe = self.extract_embedding(aligned)
        evidence = self.evaluate(
            embedding=probe,
            gallery=gallery,
            track_id=track.track_id,
            session_id=session_id,
            frame_id=step_output.frame.frame_id,
        )
        evidence.duration_ms = (time.perf_counter() - t0) * 1000.0
        return evidence

    def close(self) -> None:
        """Idempotent backend cleanup."""
        try:
            self._backend.close()
        except Exception as exc:
            self._logger.warning(
                "Exception during recognition backend close",
                exc_info=exc,
                extra={"event_type": "SystemEvent"},
            )
