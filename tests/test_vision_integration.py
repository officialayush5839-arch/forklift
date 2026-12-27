"""PH-04 end-to-end MOD-CAM -> MOD-DET -> MOD-TRK integration tests (TEST-INT-012)."""

import hashlib
from pathlib import Path

import numpy as np
import pytest

from app.camera import CameraConfig, CameraService, FakeCameraSource
from app.vision import (
    DetectorConfig,
    DetectorError,
    FaceDetector,
    FaceTracker,
    FakeDetectorBackend,
    TrackerConfig,
    TrackerError,
    VisionPipeline,
)


def _frame(seed: int) -> np.ndarray:
    img = np.zeros((120, 160, 3), dtype=np.uint8)
    img[..., 0] = seed % 255
    return img


def _lm(x: int = 20, y: int = 20) -> np.ndarray:
    return np.array(
        [
            [x + 5.0, y + 5.0],
            [x + 15.0, y + 5.0],
            [x + 10.0, y + 10.0],
            [x + 6.0, y + 15.0],
            [x + 14.0, y + 15.0],
        ],
        dtype=np.float32,
    )


def _make_model(tmp_path: Path) -> tuple[str, str]:
    data = b"integration-yunet-model"
    p = tmp_path / "yunet.onnx"
    p.write_bytes(data)
    return str(p), hashlib.sha256(data).hexdigest()


def test_pipeline_continuous_track_and_swap_invalidation(tmp_path: Path) -> None:
    """Verify FakeCameraSource -> CameraService -> FaceDetector -> FaceTracker flow."""
    model_path, sha = _make_model(tmp_path)
    cam_src = FakeCameraSource(
        frames=[(True, _frame(1)), (True, _frame(2)), (True, _frame(3)), (False, None)]
    )
    cam = CameraService(CameraConfig(), source=cam_src)
    det_backend = FakeDetectorBackend(
        outputs=[
            [((20, 20, 40, 40), _lm(20, 20), 0.94)],
            [((22, 21, 40, 40), _lm(22, 21), 0.95)],
            [((100, 60, 40, 40), _lm(100, 60), 0.91)],  # Face swap
        ]
    )
    det = FaceDetector(DetectorConfig(), backend=det_backend)
    trk = FaceTracker(TrackerConfig(iou_threshold=0.3, max_lost_frames=2))
    pipeline = VisionPipeline(camera=cam, detector=det, tracker=trk)

    cam.open()
    det.load(model_path, sha)
    pipeline.start_session("int-sess-1")

    s1 = pipeline.step("int-sess-1")
    s2 = pipeline.step("int-sess-1")
    assert s1.tracking is not None and s2.tracking is not None
    assert s1.tracking.active_track is not None
    assert s2.tracking.active_track is not None
    assert s1.tracking.active_track.track_id == s2.tracking.active_track.track_id

    # Swap invalidates old track
    s3 = pipeline.step("int-sess-1")
    assert s3.tracking is not None
    assert s3.tracking.session_status == "CHANGED"
    assert s3.tracking.evidence_valid is False
    assert s3.tracking.error_code == "TRK_002"

    # Camera disconnect propagates cleanly without invoking detector
    s4 = pipeline.step("int-sess-1")
    assert s4.frame.capture_status == "MISSING"
    assert s4.detection is None
    assert s4.tracking is None

    pipeline.close()
    assert cam.get_health().online is False
    assert det.is_ready() is False


def test_pipeline_propagates_detector_and_multiface_errors(tmp_path: Path) -> None:
    """Verify detector failure and multi-face lockout propagate through VisionPipeline."""
    model_path, sha = _make_model(tmp_path)
    cam_src = FakeCameraSource(frames=[(True, _frame(1)), (True, _frame(2)), (True, _frame(3))])
    cam = CameraService(CameraConfig(), source=cam_src)
    det_backend = FakeDetectorBackend(
        outputs=[
            [((10, 10, 30, 30), _lm(10, 10), 0.9), ((80, 10, 30, 30), _lm(80, 10), 0.9)],
            [((10, 10, 30, 30), _lm(10, 10), 0.9)],
            RuntimeError("inference crash"),
        ]
    )
    det = FaceDetector(DetectorConfig(), backend=det_backend)
    trk = FaceTracker(TrackerConfig())
    pipeline = VisionPipeline(camera=cam, detector=det, tracker=trk)

    cam.open()
    det.load(model_path, sha)
    pipeline.start_session("int-sess-2")

    s1 = pipeline.step("int-sess-2")
    assert s1.tracking is not None
    assert s1.tracking.session_status == "MULTI_FACE_ABORTED"

    with pytest.raises(TrackerError):
        pipeline.step("int-sess-2")

    trk.reset("int-sess-3")
    with pytest.raises(DetectorError) as exc_det:
        pipeline.step("int-sess-3")
    assert exc_det.value.reason_code == "DET_004"

    pipeline.close()
