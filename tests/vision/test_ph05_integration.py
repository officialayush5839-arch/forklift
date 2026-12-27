"""PH-05 Detection -> Tracking -> Quality -> Alignment integration tests (TEST-INT-013)."""

import hashlib
from pathlib import Path

import cv2
import numpy as np

from app.camera import CameraConfig, CameraService, FakeCameraSource
from app.vision import (
    CANONICAL_5PT_112,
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


def _sharp_frame(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.clip(125 + rng.integers(-40, 41, size=(200, 200, 3), dtype=np.int16), 0, 255).astype(
        np.uint8
    )
    for r in range(30, 150, 4):
        for c in range(30, 150, 4):
            img[r : r + 2, c : c + 2] = 200 if ((r + c) // 4) % 2 == 0 else 50
    return img


def _make_model(tmp_path: Path) -> tuple[str, str]:
    data = b"ph05-integration-model"
    p = tmp_path / "yunet.onnx"
    p.write_bytes(data)
    return str(p), hashlib.sha256(data).hexdigest()


def test_pipeline_quality_gate_blocks_blurry_frame_and_aligns_sharp_frame(tmp_path: Path) -> None:
    """Verify Detection -> Tracking -> Quality -> Alignment gating and PH-04 compatibility."""
    model_path, sha = _make_model(tmp_path)
    sharp = _sharp_frame(1)
    blur_base = np.full((200, 200, 3), 85, dtype=np.uint8)
    blur_base[:, 100:] = 175
    blurry = cv2.GaussianBlur(blur_base, (21, 21), 10.0)

    lm = (CANONICAL_5PT_112 + np.array([30.0, 30.0], dtype=np.float32)).astype(np.float32)
    cam = CameraService(
        CameraConfig(), source=FakeCameraSource(frames=[(True, sharp), (True, blurry)])
    )
    det = FaceDetector(
        DetectorConfig(),
        backend=FakeDetectorBackend(
            outputs=[
                [((30, 30, 112, 112), lm, 0.95)],
                [((30, 30, 112, 112), lm, 0.95)],
            ]
        ),
    )
    trk = FaceTracker(TrackerConfig())
    qua = QualityAssessor(QualityConfig())
    aln = FaceAligner()

    pipeline = VisionPipeline(camera=cam, detector=det, tracker=trk, quality=qua, aligner=aln)
    cam.open()
    det.load(model_path, sha)
    pipeline.start_session("ph05-sess-1")

    # Frame 1: Sharp -> quality passes -> aligned 112x112 BGR produced
    out1 = pipeline.step("ph05-sess-1")
    assert out1.quality is not None and out1.quality.passed is True
    assert out1.aligned is not None and out1.aligned.crop_bgr.shape == (112, 112, 3)

    # Frame 2: Blurry -> quality rejects (QUA_002) -> alignment blocked (aligned is None)
    out2 = pipeline.step("ph05-sess-1")
    assert out2.quality is not None and out2.quality.passed is False
    assert out2.quality.reason_code == "QUA_002"
    assert out2.aligned is None

    pipeline.close()


def test_pipeline_backward_compatible_without_ph05_components(tmp_path: Path) -> None:
    """Verify VisionPipeline(camera, detector, tracker) retains PH-04 behavior when quality=None."""
    model_path, sha = _make_model(tmp_path)
    lm = (CANONICAL_5PT_112 + np.array([30.0, 30.0], dtype=np.float32)).astype(np.float32)
    cam = CameraService(CameraConfig(), source=FakeCameraSource(frames=[(True, _sharp_frame(3))]))
    det = FaceDetector(
        DetectorConfig(), backend=FakeDetectorBackend(outputs=[[((30, 30, 112, 112), lm, 0.95)]])
    )
    trk = FaceTracker(TrackerConfig())

    pipeline = VisionPipeline(camera=cam, detector=det, tracker=trk)
    cam.open()
    det.load(model_path, sha)
    pipeline.start_session("ph04-compat")

    out = pipeline.step("ph04-compat")
    assert out.tracking is not None and out.tracking.session_status == "ACTIVE"
    assert out.quality is None
    assert out.aligned is None
    pipeline.close()
