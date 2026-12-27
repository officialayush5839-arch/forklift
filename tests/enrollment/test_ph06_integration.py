"""PH-06 VisionPipeline -> EnrollmentService -> SQLite tests (TEST-INT-002, TEST-INT-006)."""

import hashlib
from pathlib import Path

import numpy as np

from app.camera import CameraConfig, CameraService, FakeCameraSource
from app.database import EventRepo, OperatorRepo, SQLiteDatabase, TemplateRepo
from app.enrollment import EnrollmentConfig, EnrollmentService
from app.main import check_sqlite_health
from app.vision import (
    CANONICAL_5PT_112,
    AlignedFace,
    DetectorConfig,
    FaceAligner,
    FaceDetector,
    FaceTracker,
    FakeDetectorBackend,
    QualityAssessor,
    QualityConfig,
    TrackerConfig,
    VisionPipeline,
)


class _DeterministicTestExtractor:
    """Test double implementing EmbeddingExtractorProtocol (MOD-REC deferred to PH-07)."""

    def extract(self, aligned: AlignedFace) -> tuple[np.ndarray, str]:
        flat = aligned.crop_bgr.astype(np.float32).reshape(-1)
        # Deterministic 128-d projection from aligned crop mean buckets
        buckets = flat[: 128 * 100].reshape(128, 100).mean(axis=1)
        norm = float(np.linalg.norm(buckets))
        return (buckets / max(norm, 1e-6)).astype(np.float32), "sface-env-a-provisional-v1"


def _sharp_frame(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.clip(125 + rng.integers(-40, 41, size=(200, 200, 3), dtype=np.int16), 0, 255).astype(
        np.uint8
    )
    for r in range(30, 150, 4):
        for c in range(30, 150, 4):
            img[r : r + 2, c : c + 2] = 200 if ((r + c) // 4) % 2 == 0 else 50
    return img


def test_vision_pipeline_to_enrollment_and_persistence_across_reopen(tmp_path: Path) -> None:
    """TEST-INT-002 & TEST-INT-006: VisionPipeline -> MOD-ENR -> SQLite WAL persistence."""
    model_file = tmp_path / "yunet.onnx"
    model_data = b"ph06-int-model"
    model_file.write_bytes(model_data)
    sha = hashlib.sha256(model_data).hexdigest()

    lm = (CANONICAL_5PT_112 + np.array([30.0, 30.0], dtype=np.float32)).astype(np.float32)
    cam = CameraService(
        CameraConfig(),
        source=FakeCameraSource(
            frames=[(True, _sharp_frame(1)), (True, _sharp_frame(2)), (True, _sharp_frame(3))]
        ),
    )
    det = FaceDetector(
        DetectorConfig(),
        backend=FakeDetectorBackend(
            outputs=[
                [((30, 30, 112, 112), lm, 0.95)],
                [((30, 30, 112, 112), lm, 0.95)],
                [((30, 30, 112, 112), lm, 0.95)],
            ]
        ),
    )
    pipeline = VisionPipeline(
        camera=cam,
        detector=det,
        tracker=FaceTracker(TrackerConfig()),
        quality=QualityAssessor(QualityConfig()),
        aligner=FaceAligner(),
    )

    db_path = tmp_path / "ph06_int.db"
    db = SQLiteDatabase(str(db_path))
    db.initialize()
    svc = EnrollmentService(
        db=db,
        operator_repo=OperatorRepo(db),
        template_repo=TemplateRepo(db),
        event_repo=EventRepo(db),
        extractor=_DeterministicTestExtractor(),
        config=EnrollmentConfig(required_samples=2),
    )

    cam.open()
    det.load(str(model_file), sha)
    pipeline.start_session("vis-enr-1")

    op = svc.create_operator("Integrated Operator", consent_ack=True)
    enr_sess = svc.start_enrollment(op.operator_id, vision_session_id="vis-enr-1")

    out1 = pipeline.step("vis-enr-1")
    out2 = pipeline.step("vis-enr-1")
    assert out1.quality is not None and out1.aligned is not None
    assert out2.quality is not None and out2.aligned is not None

    svc.capture_sample(
        enr_sess.enrollment_session_id,
        out1.quality,
        out1.aligned,
        vision_session_id="vis-enr-1",
    )
    svc.capture_sample(
        enr_sess.enrollment_session_id,
        out2.quality,
        out2.aligned,
        vision_session_id="vis-enr-1",
    )
    completed = svc.complete_enrollment(enr_sess.enrollment_session_id)
    assert completed.status == "Active"

    pipeline.close()
    assert db.close() is True

    # Reopen DB and verify persisted templates, WAL health, and audit events
    assert check_sqlite_health(str(db_path), timeout_s=1.0) is True
    db2 = SQLiteDatabase(str(db_path))
    db2.initialize()
    tpls = TemplateRepo(db2).get_all_enrolled_templates(
        "sface-env-a-provisional-v1", "align_5pt_112_v1"
    )
    assert len(tpls) == 2
    assert tpls[0].operator_id == op.operator_id
    assert len(EventRepo(db2).list_system_events(limit=10)) >= 2
    db2.close()
