"""MOD-LIV LivenessDetector service (PH-08)."""

from __future__ import annotations

import math
import statistics
import threading
import time
from pathlib import Path

from app.config import AppSettings
from app.liveness.backend import MiniFASNetBackend, extract_face_context_crop
from app.liveness.contracts import (
    LivenessBackend,
    LivenessConfig,
    LivenessError,
    LivenessEvidence,
    LivenessInput,
)
from app.liveness.validator import validate_liveness_input, verify_recognition_liveness_binding
from app.logging import get_logger
from app.recognition.contracts import RecognitionEvidence
from app.vision.contracts import TrackingResult
from app.vision.detection import compute_file_sha256


class LivenessDetector:
    """Offline passive RGB PAD evaluator producing LivenessEvidence (never start auth)."""

    def __init__(
        self,
        config: LivenessConfig | None = None,
        backend: LivenessBackend | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or LivenessConfig()
        self._backend: LivenessBackend = backend or MiniFASNetBackend(
            live_class_index=self._config.live_class_index
        )
        self._lock = threading.RLock()
        self._consumed_keys: set[tuple[str, str, str]] = set()
        self._logger = get_logger("MOD-LIV", software_version=software_version)

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings,
        backend: LivenessBackend | None = None,
    ) -> LivenessDetector:
        cfg = LivenessConfig(
            model_path=settings.liveness_model_path,
            sha256=settings.liveness_model_sha256,
            threshold=settings.liveness_threshold,
            inconclusive_margin=settings.liveness_inconclusive_margin,
            min_frames=settings.liveness_min_frames,
            max_evidence_age_ms=settings.liveness_max_evidence_age_ms,
            bbox_scale=settings.liveness_bbox_scale,
            model_version=settings.liveness_model_version,
        )
        return cls(config=cfg, backend=backend, software_version=settings.app_version)

    def load(self, model_path: str, sha256: str) -> None:
        """Verify local PAD ONNX SHA-256 before activating backend (LIV_004 on failure)."""
        if not model_path or not model_path.strip():
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model unavailable",
                detail="model_path must not be blank",
            )
        expected_sha = sha256.strip().lower()
        if len(expected_sha) != 64 or any(c not in "0123456789abcdef" for c in expected_sha):
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model checksum invalid",
                detail="Expected 64-char hex SHA-256 digest",
            )
        path = Path(model_path)
        if not path.is_file():
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model file missing",
                detail=f"Model not found: {path.name}",
            )
        actual_sha = compute_file_sha256(path)
        if actual_sha.lower() != expected_sha:
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model checksum mismatch",
                detail="Model file SHA-256 verification failed",
            )
        with self._lock:
            try:
                self._backend.load(str(path))
                if not self._backend.is_ready():
                    raise RuntimeError("Backend reported not ready after load")
            except LivenessError:
                self.close()
                raise
            except Exception as exc:
                self.close()
                raise LivenessError(
                    reason_code="LIV_004",
                    user_message="Liveness initialization failed",
                    detail="Liveness backend failed to initialize",
                ) from exc

    def is_ready(self) -> bool:
        return self._backend.is_ready()

    def evaluate(self, liveness_input: LivenessInput) -> LivenessEvidence:
        """Evaluate multi-frame sequence; fail closed on any error or insufficient evidence."""
        t0 = time.perf_counter()
        if not self.is_ready():
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model not loaded",
                detail="Call load() before evaluating liveness",
            )
        validate_liveness_input(
            liveness_input=liveness_input,
            min_frames=self._config.min_frames,
            max_evidence_age_ms=self._config.max_evidence_age_ms,
        )

        scores: list[float] = []
        with self._lock:
            for frame, det in zip(liveness_input.frames, liveness_input.detections, strict=True):
                assert frame.image_bgr is not None
                crop = extract_face_context_crop(
                    frame.image_bgr,
                    det.bbox,
                    scale=self._config.bbox_scale,
                    output_size=self._config.input_size,
                )
                prob = self._backend.predict_live_prob(crop)
                if not math.isfinite(prob) or not (0.0 <= prob <= 1.0):
                    raise LivenessError(
                        reason_code="LIV_004",
                        user_message="Invalid liveness score",
                        detail="Backend returned non-finite or out-of-range score",
                    )
                scores.append(float(prob))

        mean_score = float(statistics.mean(scores))
        low_band = self._config.threshold - self._config.inconclusive_margin
        if mean_score >= self._config.threshold:
            outcome = "LIVE_CANDIDATE"
            is_live = True
            reason_code = "LIVE_PASS"
        elif self._config.inconclusive_margin > 0.0 and mean_score >= low_band:
            outcome = "INCONCLUSIVE"
            is_live = False
            reason_code = "LIV_002"
        else:
            outcome = "SPOOF_SUSPECTED"
            is_live = False
            reason_code = "LIV_001"

        duration_ms = (time.perf_counter() - t0) * 1000.0
        self._logger.info(
            "Liveness evaluated",
            extra={
                "event_type": "LivenessEvent",
                "is_live": is_live,
                "confidence": round(mean_score, 4),
                "reason_code": reason_code,
                "model_version": self._config.model_version,
                "track_id": liveness_input.track_id,
            },
        )
        return LivenessEvidence(
            session_id=liveness_input.session_id,
            track_id=liveness_input.track_id,
            frame_ids=[f.frame_id for f in liveness_input.frames],
            is_live=is_live,
            confidence=mean_score,
            reason_code=reason_code,
            model_version=self._config.model_version,
            outcome=outcome,  # type: ignore[arg-type]
            duration_ms=duration_ms,
        )

    def verify_binding(
        self,
        recognition: RecognitionEvidence,
        liveness: LivenessEvidence,
        current_frame_id: str,
        tracking: TrackingResult,
        record_consumption: bool = True,
    ) -> None:
        """Verify strengthened recognition-to-liveness binding and block evidence reuse."""
        with self._lock:
            verify_recognition_liveness_binding(
                recognition=recognition,
                liveness=liveness,
                current_frame_id=current_frame_id,
                tracking=tracking,
                consumed_keys=self._consumed_keys,
                record_consumption=record_consumption,
            )

    def reset(self) -> None:
        with self._lock:
            self._consumed_keys.clear()

    def close(self) -> None:
        with self._lock:
            self._consumed_keys.clear()
            try:
                self._backend.close()
            except Exception as exc:
                self._logger.warning(
                    "Exception during liveness backend close",
                    exc_info=exc,
                    extra={"event_type": "SystemEvent"},
                )
