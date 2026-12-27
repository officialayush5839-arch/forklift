"""MOD-ENR EnrollmentService implementation (PH-06)."""

from __future__ import annotations

import time
import uuid
from datetime import datetime, timezone

import numpy as np

from app.config import AppSettings
from app.database.contracts import DatabaseError, OperatorRecord, OperatorStatus
from app.database.db import SQLiteDatabase
from app.database.repositories import EventRepo, OperatorRepo, TemplateRepo
from app.enrollment.contracts import (
    EnrollmentConfig,
    EnrollmentError,
    EnrollmentSessionState,
)
from app.interfaces import EmbeddingExtractorProtocol
from app.logging import get_logger
from app.vision.alignment.contracts import AlignedFace
from app.vision.quality.contracts import QualityResult


class EnrollmentService:
    """Manages consent-gated, quality-gated, atomic operator enrollment (MOD-ENR)."""

    def __init__(
        self,
        db: SQLiteDatabase,
        operator_repo: OperatorRepo,
        template_repo: TemplateRepo,
        event_repo: EventRepo,
        extractor: EmbeddingExtractorProtocol,
        config: EnrollmentConfig | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._db = db
        self._operators = operator_repo
        self._templates = template_repo
        self._events = event_repo
        self._extractor = extractor
        self._config = config or EnrollmentConfig()
        self._sessions: dict[str, EnrollmentSessionState] = {}
        self._logger = get_logger("MOD-ENR", software_version=software_version)

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings,
        db: SQLiteDatabase,
        operator_repo: OperatorRepo,
        template_repo: TemplateRepo,
        event_repo: EventRepo,
        extractor: EmbeddingExtractorProtocol,
    ) -> EnrollmentService:
        cfg = EnrollmentConfig(
            required_samples=settings.enrollment_required_samples,
            max_samples=settings.enrollment_max_samples,
            duplicate_threshold=settings.enrollment_duplicate_threshold,
            session_timeout_s=settings.enrollment_session_timeout_s,
            embedding_dim=settings.enrollment_embedding_dim,
            model_version=settings.enrollment_model_version,
            preprocessing_version=settings.alignment_version,
        )
        return cls(
            db=db,
            operator_repo=operator_repo,
            template_repo=template_repo,
            event_repo=event_repo,
            extractor=extractor,
            config=cfg,
            software_version=settings.app_version,
        )

    def create_operator(
        self,
        display_name: str,
        consent_ack: bool,
        consent_version: str = "fg-consent-v1",
        consent_purpose: str = "forklift_operator_authentication",
    ) -> OperatorRecord:
        """Create permanent operator only when explicit consent is recorded (ENR_004)."""
        if (
            consent_ack is not True
            or not consent_version
            or not consent_version.strip()
            or not consent_purpose
            or not consent_purpose.strip()
        ):
            raise EnrollmentError(
                reason_code="ENR_004",
                user_message="Operator consent is required before enrollment",
                detail="consent_ack=True, consent_version, and consent_purpose are mandatory",
            )
        with self._db.transaction():
            op = self._operators.create_operator(
                display_name=display_name,
                consent_recorded=True,
                consent_version=consent_version.strip(),
                consent_purpose=consent_purpose.strip(),
            )
            self._events.log_system_event(
                component="MOD-ENR",
                severity="INFO",
                event_code="ENR_OPERATOR_CREATED",
                details=f"Created operator {op.operator_id}",
            )
        return op

    def start_enrollment(
        self,
        operator_id: str,
        vision_session_id: str | None = None,
    ) -> EnrollmentSessionState:
        """Start an isolated enrollment or re-enrollment session for a consented operator."""
        op = self._operators.get_operator(operator_id)
        if op.status == "Removed":
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Removed operator cannot be enrolled",
                detail=f"Operator {operator_id} is permanently Removed",
            )
        if not op.consent_recorded:
            raise EnrollmentError(
                reason_code="ENR_004",
                user_message="Operator consent is missing or withdrawn",
                detail=f"Operator {operator_id} has consent_recorded=False",
            )
        for existing in self._sessions.values():
            if existing.operator_id == operator_id and existing.status in (
                "INIT",
                "CAPTURING",
                "VALIDATED",
            ):
                raise EnrollmentError(
                    reason_code="ENR_001",
                    user_message="Enrollment session already active for operator",
                    detail=f"Operator {operator_id} already has an active session",
                )

        sess = EnrollmentSessionState(
            enrollment_session_id=f"ENR-{uuid.uuid4().hex[:12]}",
            operator_id=operator_id,
            vision_session_id=vision_session_id,
            status="INIT",
            samples_collected=0,
            samples_required=self._config.required_samples,
            created_ns=time.monotonic_ns(),
        )
        self._sessions[sess.enrollment_session_id] = sess
        return sess

    def _get_active_session(self, enrollment_session_id: str) -> EnrollmentSessionState:
        sess = self._sessions.get(enrollment_session_id)
        if sess is None:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment session not found",
                detail=f"Unknown enrollment_session_id: {enrollment_session_id}",
            )
        if sess.status not in ("INIT", "CAPTURING", "VALIDATED"):
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment session is not active",
                detail=f"Session {enrollment_session_id} is in terminal state {sess.status}",
            )
        elapsed_s = (time.monotonic_ns() - sess.created_ns) / 1_000_000_000.0
        if elapsed_s > self._config.session_timeout_s:
            sess.status = "FAILED"
            sess.clear_buffers()
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment session timed out",
                detail=(
                    f"Session {enrollment_session_id} exceeded "
                    f"{self._config.session_timeout_s}s"
                ),
            )
        return sess

    def _validate_and_normalize_embedding(
        self,
        raw_vec: np.ndarray,
        model_version: str,
    ) -> np.ndarray:
        if model_version != self._config.model_version:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Embedding model version mismatch",
                detail=(
                    f"Expected model_version={self._config.model_version}, " f"got {model_version}"
                ),
            )
        if not isinstance(raw_vec, np.ndarray) or not np.issubdtype(raw_vec.dtype, np.floating):
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Malformed embedding vector",
                detail="Embedding must be a floating-point numpy.ndarray",
            )
        vec = np.asarray(raw_vec, dtype=np.float32)
        if vec.ndim != 1 or vec.shape[0] != self._config.embedding_dim:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Invalid embedding dimensions",
                detail=f"Expected shape ({self._config.embedding_dim},), got {vec.shape}",
            )
        if not np.isfinite(vec).all():
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Non-finite embedding values",
                detail="Embedding contains NaN or Inf values",
            )
        norm = float(np.linalg.norm(vec))
        if not np.isfinite(norm) or norm <= 1e-6:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Zero-norm embedding rejected",
                detail="Embedding L2 norm must be > 1e-6",
            )
        return (vec / norm).astype(np.float32)

    def _check_duplicate_identity(self, probe_norm: np.ndarray, current_operator_id: str) -> None:
        """Duplicate-enrollment cosine guard against Active & Inactive operators (self-excluded)."""
        candidates = self._templates.get_all_enrolled_templates(
            model_version=self._config.model_version,
            preprocessing_version=self._config.preprocessing_version,
        )
        max_sim = -1.0
        matched_op: str | None = None
        for tpl in candidates:
            if tpl.operator_id == current_operator_id:
                continue  # Self-exclusion during re-enrollment
            stored = np.frombuffer(tpl.embedding_bytes, dtype=np.float32)
            if stored.shape != (self._config.embedding_dim,) or not np.isfinite(stored).all():
                raise EnrollmentError(
                    reason_code="ENR_001",
                    user_message="Stored template integrity error",
                    detail="Stored template dimensions or values invalid",
                )
            s_norm = float(np.linalg.norm(stored))
            if s_norm <= 1e-6:
                raise EnrollmentError(
                    reason_code="ENR_001",
                    user_message="Stored template integrity error",
                    detail="Stored template has zero norm",
                )
            stored_unit = stored / s_norm
            sim = float(np.clip(float(np.dot(probe_norm, stored_unit)), -1.0, 1.0))
            if sim > max_sim:
                max_sim = sim
                matched_op = tpl.operator_id

        if matched_op is not None and max_sim >= self._config.duplicate_threshold:
            raise EnrollmentError(
                reason_code="ENR_002",
                user_message="Duplicate operator identity detected",
                detail=f"Similarity {max_sim:.3f} >= threshold {self._config.duplicate_threshold}",
            )

    def capture_sample(
        self,
        enrollment_session_id: str,
        quality: QualityResult,
        aligned: AlignedFace | None,
        vision_session_id: str | None = None,
    ) -> EnrollmentSessionState:
        """Validate quality/alignment, extract & normalize embedding, and check duplicates."""
        sess = self._get_active_session(enrollment_session_id)
        if sess.samples_collected >= self._config.max_samples:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Maximum enrollment samples reached",
                detail=(
                    f"Session {enrollment_session_id} reached "
                    f"max_samples={self._config.max_samples}"
                ),
            )
        if (
            sess.vision_session_id is not None
            and vision_session_id is not None
            and vision_session_id != sess.vision_session_id
        ):
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Cross-session sample rejected",
                detail="Vision session_id does not match enrollment session",
            )
        if not quality.passed:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Sample failed quality assessment",
                detail=f"Quality rejected sample ({quality.reason_code})",
            )
        if aligned is None:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Aligned face crop required",
                detail="AlignedFace is None",
            )
        if aligned.frame_id != quality.frame_id or aligned.track_id != quality.track_id:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Mismatched quality and alignment sample",
                detail="QualityResult and AlignedFace frame_id/track_id mismatch",
            )
        if aligned.preprocessing_version != self._config.preprocessing_version:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Preprocessing version mismatch",
                detail=(
                    f"Expected {self._config.preprocessing_version}, "
                    f"got {aligned.preprocessing_version}"
                ),
            )
        if aligned.crop_bgr.shape != (112, 112, 3):
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Invalid aligned face dimensions",
                detail=f"Expected (112, 112, 3), got {aligned.crop_bgr.shape}",
            )

        raw_vec, model_ver = self._extractor.extract(aligned)
        norm_vec = self._validate_and_normalize_embedding(raw_vec, model_ver)

        try:
            self._check_duplicate_identity(norm_vec, sess.operator_id)
        except EnrollmentError as exc:
            if exc.reason_code == "ENR_002":
                sess.status = "FAILED"
                sess.clear_buffers()
            raise

        sess._embeddings.append(norm_vec)
        sess.samples_collected = len(sess._embeddings)
        sess.status = (
            "VALIDATED" if sess.samples_collected >= sess.samples_required else "CAPTURING"
        )
        return sess

    def complete_enrollment(self, enrollment_session_id: str) -> OperatorRecord:
        """Atomically persist templates, activate operator, and log SystemEvent."""
        sess = self._get_active_session(enrollment_session_id)
        op = self._operators.get_operator(sess.operator_id)
        if not op.consent_recorded:
            sess.status = "FAILED"
            sess.clear_buffers()
            raise EnrollmentError(
                reason_code="ENR_004",
                user_message="Operator consent missing or withdrawn",
                detail=f"Cannot complete enrollment for {sess.operator_id} without consent",
            )
        if sess.samples_collected < sess.samples_required:
            raise EnrollmentError(
                reason_code="ENR_003",
                user_message="Insufficient enrollment samples",
                detail=f"Collected {sess.samples_collected} < required {sess.samples_required}",
            )

        blobs = [vec.astype(np.float32).tobytes() for vec in sess._embeddings]
        now_iso = datetime.now(timezone.utc).isoformat()
        try:
            with self._db.transaction():
                self._templates.replace_templates_for_operator(
                    operator_id=sess.operator_id,
                    embeddings_bytes=blobs,
                    model_version=self._config.model_version,
                    preprocessing_version=self._config.preprocessing_version,
                )
                updated_op = self._operators.update_status(
                    operator_id=sess.operator_id,
                    new_status="Active",
                    enrolled_at=now_iso,
                )
                self._events.log_system_event(
                    component="MOD-ENR",
                    severity="INFO",
                    event_code="ENR_COMPLETED",
                    details=(
                        f"Completed enrollment for {sess.operator_id} "
                        f"with {len(blobs)} templates"
                    ),
                )
        except Exception as exc:
            sess.status = "FAILED"
            sess.clear_buffers()
            if isinstance(exc, (EnrollmentError, DatabaseError)):
                raise
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment persistence failed",
                detail="Atomic completion transaction rolled back",
            ) from exc

        sess.status = "COMPLETED"
        sess.clear_buffers()
        return updated_op

    def cancel_enrollment(self, enrollment_session_id: str) -> EnrollmentSessionState:
        """Cancel an active enrollment session and clear in-memory buffers."""
        sess = self._sessions.get(enrollment_session_id)
        if sess is None:
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment session not found",
                detail=f"Unknown enrollment_session_id: {enrollment_session_id}",
            )
        if sess.status in ("COMPLETED", "CANCELLED", "FAILED"):
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Enrollment session already closed",
                detail=f"Session {enrollment_session_id} is {sess.status}",
            )
        sess.status = "CANCELLED"
        sess.clear_buffers()
        self._events.log_system_event(
            component="MOD-ENR",
            severity="INFO",
            event_code="ENR_CANCELLED",
            details=f"Cancelled enrollment session {enrollment_session_id}",
        )
        return sess

    def set_status(self, operator_id: str, status: OperatorStatus) -> OperatorRecord:
        """Activate/deactivate an operator (Removed must use remove_operator)."""
        if status == "Removed":
            raise EnrollmentError(
                reason_code="ENR_001",
                user_message="Use remove_operator for permanent removal",
                detail="set_status cannot set Removed directly",
            )
        with self._db.transaction():
            op = self._operators.update_status(operator_id, status)
            self._events.log_system_event(
                component="MOD-ENR",
                severity="INFO",
                event_code="ENR_STATUS_CHANGED",
                details=f"Operator {operator_id} status set to {status}",
            )
        return op

    def withdraw_consent(
        self, operator_id: str, purge_templates: bool = False
    ) -> tuple[OperatorRecord, int]:
        """Withdraw consent, cancel active sessions, block future enrollment, log event."""
        for sess in self._sessions.values():
            if sess.operator_id == operator_id and sess.status in (
                "INIT",
                "CAPTURING",
                "VALIDATED",
            ):
                sess.status = "CANCELLED"
                sess.clear_buffers()

        with self._db.transaction():
            op, purged = self._operators.set_consent_withdrawn(
                operator_id=operator_id,
                purge_templates=purge_templates,
            )
            self._events.log_system_event(
                component="MOD-ENR",
                severity="WARNING",
                event_code="ENR_CONSENT_WITHDRAWN",
                details=f"Consent withdrawn for {operator_id}; purged_templates={purged}",
            )
        return op, purged

    def remove_operator(self, operator_id: str) -> int:
        """Atomically purge templates and mark operator permanently Removed."""
        for sess in self._sessions.values():
            if sess.operator_id == operator_id and sess.status in (
                "INIT",
                "CAPTURING",
                "VALIDATED",
            ):
                sess.status = "CANCELLED"
                sess.clear_buffers()

        with self._db.transaction():
            purged = self._operators.delete_templates_and_mark_removed(operator_id)
            self._events.log_system_event(
                component="MOD-ENR",
                severity="INFO",
                event_code="ENR_OPERATOR_REMOVED",
                details=f"Removed {operator_id}; purged_templates={purged}",
            )
        return purged
