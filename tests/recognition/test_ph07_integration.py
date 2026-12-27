"""PH-07 real SFace + PH-05 + PH-06 integration & gallery scale tests (TEST-AI-004, TEST-ACC-*)."""

from pathlib import Path

import cv2
import numpy as np
import pytest

from app.database import DatabaseError, EventRepo, OperatorRepo, SQLiteDatabase, TemplateRepo
from app.enrollment import EnrollmentConfig, EnrollmentService
from app.recognition import FaceRecognizer, RecognitionConfig, RecognitionError, SFaceBackend
from app.vision.alignment import AlignedFace
from app.vision.detection import compute_file_sha256
from app.vision.quality import QualityResult

SFACE_MODEL = Path("models/face_recognition_sface_2021dec.onnx")
SFACE_SHA256 = "0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79"


def _synthetic_aligned_face(seed: int) -> AlignedFace:
    """Create a deterministic 112x112 BGR portrait-like pattern for real SFace inference."""
    img = np.full((112, 112, 3), 120, dtype=np.uint8)
    rng = np.random.default_rng(seed)
    dx = int(rng.integers(-6, 7))
    cv2.ellipse(img, (56 + dx, 56), (34, 44), 0, 0, 360, (190, 170, 150), -1)
    cv2.circle(img, (40 + dx, 46), 5, (30, 30, 30), -1)
    cv2.circle(img, (72 + dx, 46), 5, (30, 30, 30), -1)
    cv2.ellipse(img, (56 + dx, 84), (14, 5), 0, 0, 180, (70, 50, 50), 2)
    noise = rng.integers(-8, 9, size=img.shape, dtype=np.int16)
    img = np.clip(img.astype(np.int16) + noise, 0, 255).astype(np.uint8)
    return AlignedFace(
        frame_id=f"f-{seed}",
        track_id="trk-1",
        crop_bgr=img,
        preprocessing_version="align_5pt_112_v1",
    )


def test_real_sface_enrollment_to_recognition_and_scale(tmp_path: Path) -> None:
    """Verify real SFace ONNX: PH-05 AlignedFace -> PH-06 Enrollment -> PH-07 100-op matching."""
    assert SFACE_MODEL.is_file(), "SFace model must be provisioned in models/"
    assert compute_file_sha256(SFACE_MODEL) == SFACE_SHA256

    rec = FaceRecognizer(
        config=RecognitionConfig(
            model_path=str(SFACE_MODEL),
            sha256=SFACE_SHA256,
            similarity_threshold=0.40,
            margin_threshold=0.05,
        ),
        backend=SFaceBackend(),
    )
    rec.load(str(SFACE_MODEL), SFACE_SHA256)
    assert rec.is_ready() is True

    db = SQLiteDatabase(str(tmp_path / "ph07_int.db"))
    db.initialize()
    ops = OperatorRepo(db)
    tpls = TemplateRepo(db)
    events = EventRepo(db)
    svc = EnrollmentService(
        db, ops, tpls, events, extractor=rec, config=EnrollmentConfig(required_samples=1)
    )

    # Enroll 1 real-SFace operator + 100 synthetic-vector operators (TEST-ACC-022 scale)
    op_main = svc.create_operator("Primary Operator", consent_ack=True)
    sess = svc.start_enrollment(op_main.operator_id)
    aligned_a = _synthetic_aligned_face(1)
    svc.capture_sample(
        sess.enrollment_session_id,
        QualityResult(passed=True, frame_id=aligned_a.frame_id, track_id="trk-1", reason_code=None),
        aligned_a,
    )
    svc.complete_enrollment(sess.enrollment_session_id)

    rng = np.random.default_rng(999)
    for i in range(100):
        op_i = ops.create_operator(f"Scale Op {i}", consent_recorded=True)
        ops.update_status(op_i.operator_id, "Active")
        v = rng.normal(size=(128,)).astype(np.float32)
        v = (v / np.linalg.norm(v)).astype(np.float32)
        tpls.add_templates(
            op_i.operator_id, [v.tobytes()], "sface-env-a-provisional-v1", "align_5pt_112_v1"
        )

    gallery = tpls.get_all_enrolled_templates("sface-env-a-provisional-v1", "align_5pt_112_v1")
    assert len(gallery) == 101

    # Same aligned face -> MATCH_CANDIDATE
    probe = rec.extract_embedding(aligned_a)
    ev = rec.evaluate(probe, gallery, "trk-1", "s-1", aligned_a.frame_id)
    assert ev.outcome == "MATCH_CANDIDATE"
    assert ev.candidate_operator_id == op_main.operator_id
    assert ev.best_score == pytest.approx(1.0, abs=1e-4)

    # Deactivate operator -> INACTIVE_MATCH (never MATCH_CANDIDATE)
    svc.set_status(op_main.operator_id, "Inactive")
    gallery_inact = tpls.get_all_enrolled_templates(
        "sface-env-a-provisional-v1", "align_5pt_112_v1"
    )
    ev_inact = rec.evaluate(probe, gallery_inact, "trk-1", "s-2", aligned_a.frame_id)
    assert ev_inact.outcome == "INACTIVE_MATCH"
    assert ev_inact.candidate_operator_id == op_main.operator_id

    # Remove operator -> templates purged, excluded from gallery
    svc.remove_operator(op_main.operator_id)
    gallery_rem = tpls.get_all_enrolled_templates("sface-env-a-provisional-v1", "align_5pt_112_v1")
    assert len(gallery_rem) == 100

    # Version mismatch count -> REC_004 when incompatible templates exist and 0 compatible
    assert tpls.count_mismatched_templates("sface-v2", "align_5pt_112_v1") == 100

    rec.close()
    assert rec.is_ready() is False
    db.close()


def test_protection_failure_and_db_failure_fail_closed(tmp_path: Path) -> None:
    """Verify TemplateProtector failure raises DB_002 fail-closed and never produces a match."""

    class _BadProtector:
        def protect(self, raw_bytes: bytes) -> bytes:
            return raw_bytes

        def unprotect(self, stored_bytes: bytes) -> bytes:
            raise RuntimeError("decryption failure")

    db = SQLiteDatabase(str(tmp_path / "fail.db"))
    db.initialize()
    ops = OperatorRepo(db)
    op = ops.create_operator("Op", consent_recorded=True)
    ops.update_status(op.operator_id, "Active")
    v = np.ones((128,), dtype=np.float32) / np.sqrt(128.0)
    TemplateRepo(db).add_templates(
        op.operator_id, [v.tobytes()], "sface-env-a-provisional-v1", "align_5pt_112_v1"
    )

    bad_tpl_repo = TemplateRepo(db, protector=_BadProtector())
    with pytest.raises(DatabaseError) as exc_db:
        bad_tpl_repo.get_all_enrolled_templates("sface-env-a-provisional-v1", "align_5pt_112_v1")
    assert exc_db.value.reason_code == "DB_002"

    # Unloaded recognizer fails closed with REC_003
    rec = FaceRecognizer(backend=SFaceBackend())
    with pytest.raises(RecognitionError) as exc_rec:
        rec.extract_embedding(_synthetic_aligned_face(2))
    assert exc_rec.value.reason_code == "REC_003"
    db.close()
