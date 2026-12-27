"""PH-06 MOD-ENR EnrollmentService unit, negative, and privacy tests (TEST-UNIT-ENR-01)."""

import io
from pathlib import Path

import numpy as np
import pytest

from app.database import DatabaseError, EventRepo, OperatorRepo, SQLiteDatabase, TemplateRepo
from app.enrollment import EnrollmentConfig, EnrollmentError, EnrollmentService
from app.logging import configure_logging
from app.vision.alignment import AlignedFace
from app.vision.quality import QualityResult


class _StubExtractor:
    def __init__(self, vec: np.ndarray, model_version: str = "sface-env-a-provisional-v1") -> None:
        self.vec = vec
        self.model_version = model_version

    def extract(self, aligned: AlignedFace) -> tuple[np.ndarray, str]:
        return self.vec.copy(), self.model_version


class _FailingProtector:
    def protect(self, raw_bytes: bytes) -> bytes:
        raise RuntimeError("key unavailable")

    def unprotect(self, stored_bytes: bytes) -> bytes:
        raise RuntimeError("key unavailable")


def _good_qua(frame_id: str = "f-1", track_id: str = "t-1") -> QualityResult:
    return QualityResult(passed=True, frame_id=frame_id, track_id=track_id, reason_code=None)


def _good_aln(
    frame_id: str = "f-1",
    track_id: str = "t-1",
    version: str = "align_5pt_112_v1",
) -> AlignedFace:
    return AlignedFace(
        frame_id=frame_id,
        track_id=track_id,
        crop_bgr=np.zeros((112, 112, 3), dtype=np.uint8),
        preprocessing_version=version,
    )


def _unit_vec(seed: int, dim: int = 128) -> np.ndarray:
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(dim,)).astype(np.float32)
    return (v / np.linalg.norm(v)).astype(np.float32)


def test_consent_required_and_withdrawal_blocks_enrollment(tmp_path: Path) -> None:
    """Verify ENR_004 on missing consent and consent withdrawal blocking future enrollment."""
    db = SQLiteDatabase(str(tmp_path / "consent.db"))
    db.initialize()
    ext = _StubExtractor(_unit_vec(1))
    svc = EnrollmentService(
        db,
        OperatorRepo(db),
        TemplateRepo(db),
        EventRepo(db),
        ext,
        EnrollmentConfig(required_samples=2),
    )

    with pytest.raises(EnrollmentError) as exc_c:
        svc.create_operator("No Consent", consent_ack=False)
    assert exc_c.value.reason_code == "ENR_004"

    op = svc.create_operator("Alice", consent_ack=True)
    sess = svc.start_enrollment(op.operator_id)
    svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln())
    svc.capture_sample(sess.enrollment_session_id, _good_qua("f-2"), _good_aln("f-2"))
    op_active = svc.complete_enrollment(sess.enrollment_session_id)
    assert op_active.status == "Active"

    # Withdraw without purge -> preserves templates per default, blocks new enrollment
    op_w, purged = svc.withdraw_consent(op.operator_id, purge_templates=False)
    assert op_w.consent_recorded is False
    assert op_w.status == "Inactive"
    assert purged == 0
    with pytest.raises(EnrollmentError) as exc_w:
        svc.start_enrollment(op.operator_id)
    assert exc_w.value.reason_code == "ENR_004"

    # Explicit purge deletes templates
    _, purged2 = svc.withdraw_consent(op.operator_id, purge_templates=True)
    assert purged2 == 2
    db.close()


def test_duplicate_guard_and_reenrollment_self_exclusion_and_atomicity(tmp_path: Path) -> None:
    """Verify ENR_002 duplicate check, re-enrollment self-exclusion, and atomicity."""
    db = SQLiteDatabase(str(tmp_path / "dup.db"))
    db.initialize()
    v1 = _unit_vec(10)
    ext = _StubExtractor(v1)
    tpl_repo = TemplateRepo(db)
    svc = EnrollmentService(
        db,
        OperatorRepo(db),
        tpl_repo,
        EventRepo(db),
        ext,
        EnrollmentConfig(required_samples=2, duplicate_threshold=0.75),
    )

    op1 = svc.create_operator("Op One", consent_ack=True)
    s1 = svc.start_enrollment(op1.operator_id)
    svc.capture_sample(s1.enrollment_session_id, _good_qua(), _good_aln())
    svc.capture_sample(s1.enrollment_session_id, _good_qua("f-2"), _good_aln("f-2"))
    svc.complete_enrollment(s1.enrollment_session_id)

    # Different operator with identical vector -> ENR_002 duplicate
    op2 = svc.create_operator("Op Two", consent_ack=True)
    s2 = svc.start_enrollment(op2.operator_id)
    with pytest.raises(EnrollmentError) as exc_dup:
        svc.capture_sample(s2.enrollment_session_id, _good_qua(), _good_aln())
    assert exc_dup.value.reason_code == "ENR_002"

    # Same operator re-enrolling with same vector -> self-excluded, succeeds!
    s1_re = svc.start_enrollment(op1.operator_id)
    svc.capture_sample(s1_re.enrollment_session_id, _good_qua(), _good_aln())
    # Insufficient samples -> ENR_003 preserves existing templates & Active status
    with pytest.raises(EnrollmentError) as exc_insuff:
        svc.complete_enrollment(s1_re.enrollment_session_id)
    assert exc_insuff.value.reason_code == "ENR_003"
    assert len(tpl_repo.get_templates_for_operator(op1.operator_id)) == 2

    svc.capture_sample(s1_re.enrollment_session_id, _good_qua("f-2"), _good_aln("f-2"))
    assert svc.complete_enrollment(s1_re.enrollment_session_id).status == "Active"
    db.close()


def test_malformed_embeddings_cross_session_protector_failure_and_no_log_leaks(
    tmp_path: Path,
) -> None:
    """Verify malformed embeddings, version mismatch, cross-session, protector fail, & logs."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)

    db = SQLiteDatabase(str(tmp_path / "neg.db"))
    db.initialize()
    ext = _StubExtractor(_unit_vec(5))
    svc = EnrollmentService(
        db,
        OperatorRepo(db),
        TemplateRepo(db),
        EventRepo(db),
        ext,
        EnrollmentConfig(required_samples=1, embedding_dim=128),
    )
    op = svc.create_operator("Bob", consent_ack=True)
    sess = svc.start_enrollment(op.operator_id, vision_session_id="vis-1")

    # Cross-session rejection
    with pytest.raises(EnrollmentError):
        svc.capture_sample(
            sess.enrollment_session_id, _good_qua(), _good_aln(), vision_session_id="vis-2"
        )

    # Preprocessing version mismatch
    with pytest.raises(EnrollmentError):
        svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln(version="other_v9"))

    # Wrong dim, NaN, zero-norm, model mismatch
    ext.vec = np.ones((64,), dtype=np.float32)
    with pytest.raises(EnrollmentError):
        svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln())

    ext.vec = np.full((128,), np.nan, dtype=np.float32)
    with pytest.raises(EnrollmentError):
        svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln())

    ext.vec = np.zeros((128,), dtype=np.float32)
    with pytest.raises(EnrollmentError):
        svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln())

    ext.vec = _unit_vec(5)
    ext.model_version = "wrong-model"
    with pytest.raises(EnrollmentError):
        svc.capture_sample(sess.enrollment_session_id, _good_qua(), _good_aln())

    # Valid sample succeeds
    ext.model_version = "sface-env-a-provisional-v1"
    svc.capture_sample(
        sess.enrollment_session_id, _good_qua(), _good_aln(), vision_session_id="vis-1"
    )
    assert svc.complete_enrollment(sess.enrollment_session_id).status == "Active"

    # Failing TemplateProtector fails closed without corrupting operator
    svc_fail = EnrollmentService(
        db,
        OperatorRepo(db),
        TemplateRepo(db, protector=_FailingProtector()),
        EventRepo(db),
        ext,
        EnrollmentConfig(required_samples=1),
    )
    op2 = svc_fail.create_operator("Carol", consent_ack=True)
    s2 = svc_fail.start_enrollment(op2.operator_id)
    # _check_duplicate reads existing templates via failing protector -> fails closed
    with pytest.raises(DatabaseError):
        svc_fail.capture_sample(s2.enrollment_session_id, _good_qua(), _good_aln())

    assert "embedding" not in stream.getvalue().lower()
    assert "image_bgr" not in stream.getvalue().lower()
    db.close()
