"""PH-04 MOD-DET unit tests (TEST-UNIT-DET-01, TEST-AI-001)."""

import hashlib
import io
import math
from pathlib import Path

import numpy as np
import pytest

from app.camera.contracts import FramePacket
from app.logging import configure_logging
from app.vision import (
    DetectorConfig,
    DetectorError,
    FaceDetector,
    FakeDetectorBackend,
)


def _valid_frame(frame_id: str = "f-1", width: int = 100, height: int = 100) -> FramePacket:
    img = np.full((height, width, 3), 120, dtype=np.uint8)
    return FramePacket(
        frame_id=frame_id,
        session_id="sess-1",
        timestamp_ns=1000,
        image_bgr=img,
        camera_id="cam-0",
        width=width,
        height=height,
        capture_status="OK",
    )


def _landmarks(x: int = 20, y: int = 20) -> np.ndarray:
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


def _write_dummy_model(tmp_path: Path, data: bytes = b"dummy-yunet-onnx") -> tuple[Path, str]:
    model_file = tmp_path / "yunet.onnx"
    model_file.write_bytes(data)
    return model_file, hashlib.sha256(data).hexdigest()


def test_detector_load_sha256_verification_and_mutation_rejection(tmp_path: Path) -> None:
    """Verify SHA-256 check succeeds for valid file and rejects missing/mutated models."""
    model_file, sha = _write_dummy_model(tmp_path)
    backend = FakeDetectorBackend()
    det = FaceDetector(backend=backend)

    det.load(str(model_file), sha)
    assert det.is_ready() is True
    det.close()
    assert det.is_ready() is False

    # Mutate file -> SHA-256 mismatch -> DET_003
    model_file.write_bytes(b"tampered-model-bytes")
    with pytest.raises(DetectorError) as exc_info:
        det.load(str(model_file), sha)
    assert exc_info.value.reason_code == "DET_003"
    assert det.is_ready() is False

    # Missing file -> DET_003
    with pytest.raises(DetectorError) as exc_miss:
        det.load(str(tmp_path / "missing.onnx"), sha)
    assert exc_miss.value.reason_code == "DET_003"


def test_detector_partial_init_failure_cleans_up(tmp_path: Path) -> None:
    """Verify backend load failure triggers close() cleanup and raises DET_003."""
    model_file, sha = _write_dummy_model(tmp_path)
    backend = FakeDetectorBackend(fail_on_load=True)
    det = FaceDetector(backend=backend)

    with pytest.raises(DetectorError) as exc_info:
        det.load(str(model_file), sha)
    assert exc_info.value.reason_code == "DET_003"
    assert backend.close_calls == 1
    assert det.is_ready() is False


def test_detect_zero_one_multi_faces_and_non_mutation(tmp_path: Path) -> None:
    """Verify 0/1/2-face outputs and that FramePacket.image_bgr is never mutated."""
    model_file, sha = _write_dummy_model(tmp_path)
    lm = _landmarks()
    backend = FakeDetectorBackend(
        outputs=[
            [],
            [((10, 10, 30, 30), lm, 0.95)],
            [((10, 10, 30, 30), lm, 0.92), ((60, 10, 30, 30), _landmarks(60, 10), 0.88)],
        ]
    )
    det = FaceDetector(config=DetectorConfig(), backend=backend)
    det.load(str(model_file), sha)

    frame = _valid_frame()
    before_bytes = frame.image_bgr.tobytes()  # type: ignore[union-attr]

    r0 = det.detect(frame)
    assert r0.face_count == 0
    assert r0.detections == []

    r1 = det.detect(frame)
    assert r1.face_count == 1
    assert r1.detections[0].bbox == (10, 10, 30, 30)
    assert r1.detections[0].confidence == pytest.approx(0.95)

    r2 = det.detect(frame)
    assert r2.face_count == 2
    assert frame.image_bgr.tobytes() == before_bytes  # type: ignore[union-attr]


@pytest.mark.parametrize(
    ("bad_bbox", "bad_lm", "bad_conf"),
    [
        ((-1, 10, 20, 20), _landmarks(), 0.9),
        ((10, 10, 0, 20), _landmarks(), 0.9),
        ((90, 10, 20, 20), _landmarks(), 0.9),
        ((10, 10, 20, 20), np.full((5, 2), math.nan, dtype=np.float32), 0.9),
        ((10, 10, 20, 20), _landmarks(), 1.2),
        ((10, 10, 20, 20), _landmarks(), -0.1),
        ((10, 10, 20, 20), _landmarks(), math.nan),
    ],
)
def test_invalid_detector_outputs_rejected(
    tmp_path: Path,
    bad_bbox: tuple[int, int, int, int],
    bad_lm: np.ndarray,
    bad_conf: float,
) -> None:
    """Verify negative/out-of-frame bboxes, non-finite landmarks, and bad confidences fail."""
    model_file, sha = _write_dummy_model(tmp_path)
    backend = FakeDetectorBackend(outputs=[[(bad_bbox, bad_lm, bad_conf)]])
    det = FaceDetector(backend=backend)
    det.load(str(model_file), sha)

    with pytest.raises(DetectorError) as exc_info:
        det.detect(_valid_frame())
    assert exc_info.value.reason_code == "DET_004"


def test_unhealthy_frame_inference_error_and_no_raw_image_logged(tmp_path: Path) -> None:
    """Verify unhealthy FramePacket, inference exception, and zero raw frames in logs."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)

    model_file, sha = _write_dummy_model(tmp_path)
    backend = FakeDetectorBackend(outputs=[RuntimeError("ONNX runtime error")])
    det = FaceDetector(backend=backend)
    det.load(str(model_file), sha)

    stale_frame = FramePacket(
        frame_id="f-stale",
        session_id="s-1",
        timestamp_ns=100,
        image_bgr=None,
        camera_id="cam-0",
        width=0,
        height=0,
        capture_status="STALE",
    )
    with pytest.raises(DetectorError) as exc_stale:
        det.detect(stale_frame)
    assert exc_stale.value.reason_code == "DET_004"

    with pytest.raises(DetectorError) as exc_inf:
        det.detect(_valid_frame())
    assert exc_inf.value.reason_code == "DET_004"
    assert "image_bgr" not in stream.getvalue()


def test_yunet_backend_clamps_out_of_bounds_bbox() -> None:
    """Verify YuNetDetectorBackend clamps anchor boxes extending outside frame bounds."""
    from app.vision.detection import YuNetDetectorBackend

    class _StubYuNet:
        def setInputSize(self, _size: tuple[int, int]) -> None:
            pass

        def detect(self, _img: np.ndarray) -> tuple[int, np.ndarray]:
            # Box extends above y=0 and past x=320: (-5, -4, 330, 50) -> clamped (0, 0, 320, 46)
            row = np.array(
                [
                    -5.0,
                    -4.0,
                    330.0,
                    50.0,
                    100.0,
                    15.0,
                    150.0,
                    15.0,
                    125.0,
                    25.0,
                    110.0,
                    35.0,
                    140.0,
                    35.0,
                    0.92,
                ],
                dtype=np.float32,
            )
            return 1, row.reshape(1, 15)

    backend = YuNetDetectorBackend()
    backend._detector = _StubYuNet()
    backend._input_size = (320, 240)
    raw = backend.detect(np.zeros((240, 320, 3), dtype=np.uint8))
    assert len(raw) == 1
    bbox, lm, conf = raw[0]
    assert bbox == (0, 0, 320, 46)
    assert lm.shape == (5, 2)
    assert conf == pytest.approx(0.92, abs=1e-5)
