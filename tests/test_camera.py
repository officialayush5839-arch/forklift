"""PH-03 MOD-CAM unit, integration, recovery, and privacy tests.

Covers TEST-UNIT-CAM-01, TEST-INT-011 (deterministic fake), TEST-REC-001, and
TEST-ACC-013 (camera disconnect layer) without requiring physical camera hardware.
"""

import io
import json

import numpy as np
import pytest

from app.camera import (
    CameraConfig,
    CameraError,
    CameraManager,
    CameraService,
    FakeCameraSource,
    OpenCVCameraSource,
)
from app.config import load_settings
from app.logging import configure_logging


def _bgr_frame(seed: int, height: int = 24, width: int = 32) -> np.ndarray:
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[..., 0] = seed % 255
    frame[..., 1] = (seed * 3) % 255
    return frame


def test_camera_config_validation() -> None:
    """Verify CameraConfig rejects blank IDs, negative index, and non-positive limits."""
    cfg = CameraConfig(source=0)
    assert cfg.width is None
    assert cfg.height is None
    assert cfg.fps is None

    with pytest.raises(ValueError):
        CameraConfig(camera_id="   ")
    with pytest.raises(ValueError):
        CameraConfig(source=-1)
    with pytest.raises(ValueError):
        CameraConfig(source=True)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        CameraConfig(width=0)
    with pytest.raises(ValueError):
        CameraConfig(stale_frame_limit=1)


def test_open_valid_and_repeated_close_idempotent() -> None:
    """Verify open(), property application only when set, and repeated close() safety."""
    source = FakeCameraSource(frames=[(True, _bgr_frame(1)), (True, _bgr_frame(2))])
    mgr = CameraManager(CameraConfig(source=0, width=640, height=480), source=source)

    mgr.open()
    assert mgr.get_health().online is True
    assert source.properties_set == [(3, 640.0), (4, 480.0)]

    p1 = mgr.read_frame(session_id="sess-1")
    assert p1.capture_status == "OK"
    assert p1.session_id == "sess-1"
    assert p1.width == 32
    assert p1.height == 24
    assert p1.timestamp_ns > 0

    mgr.close()
    mgr.close()
    assert mgr.get_health().online is False
    assert source.release_calls == 2


def test_open_failure_releases_and_sets_cam_001() -> None:
    """Verify failed open() raises CameraError(CAM_001) and keeps health offline."""
    source = FakeCameraSource(fail_on_open=True)
    mgr = CameraManager(CameraConfig(source=0), source=source)

    with pytest.raises(CameraError) as exc_info:
        mgr.open()
    assert exc_info.value.reason_code == "CAM_001"
    health = mgr.get_health()
    assert health.online is False
    assert health.error_code == "CAM_001"
    assert source.release_calls == 1


@pytest.mark.parametrize(
    "bad_frame",
    [
        np.array([], dtype=np.uint8),
        np.zeros((10, 10), dtype=np.uint8),
        np.zeros((10, 10, 4), dtype=np.uint8),
        np.zeros((10, 10, 3), dtype=np.float32),
    ],
)
def test_corrupted_or_malformed_frames_rejected(bad_frame: np.ndarray) -> None:
    """Verify malformed frames yield CORRUPTED (CAM_004) with image_bgr=None."""
    source = FakeCameraSource(frames=[(True, bad_frame)])
    mgr = CameraManager(CameraConfig(), source=source)
    mgr.open()

    pkt = mgr.read_frame()
    assert pkt.capture_status == "CORRUPTED"
    assert pkt.image_bgr is None
    health = mgr.get_health()
    assert health.online is False
    assert health.error_code == "CAM_004"


def test_stale_frozen_frames_detected_cam_003() -> None:
    """Verify identical consecutive frames trigger STALE (CAM_003) at stale_frame_limit."""
    frozen = _bgr_frame(7)
    source = FakeCameraSource(
        frames=[(True, frozen.copy()), (True, frozen.copy()), (True, frozen.copy())]
    )
    mgr = CameraManager(CameraConfig(stale_frame_limit=3), source=source)
    mgr.open()

    assert mgr.read_frame().capture_status == "OK"
    assert mgr.read_frame().capture_status == "OK"
    p3 = mgr.read_frame()
    assert p3.capture_status == "STALE"
    assert p3.image_bgr is None
    assert mgr.get_health().online is False
    assert mgr.get_health().error_code == "CAM_003"


def test_disconnect_exception_and_reconnect_recovery_test_rec_001() -> None:
    """Verify disconnect (CAM_002), read exception, and reconnect() recovery (TEST-REC-001)."""
    source = FakeCameraSource(
        frames=[
            (True, _bgr_frame(1)),
            (False, None),
        ]
    )
    mgr = CameraManager(CameraConfig(), source=source)
    mgr.open()
    assert mgr.read_frame().capture_status == "OK"

    # Simulated USB disconnect -> CAM_002 -> offline
    p_disc = mgr.read_frame()
    assert p_disc.capture_status == "MISSING"
    assert p_disc.image_bgr is None
    assert mgr.get_health().online is False
    assert mgr.get_health().error_code == "CAM_002"

    # Reconnect with fresh frames
    source._frames = [(True, _bgr_frame(2))]
    source._index = 0
    assert mgr.reconnect() is True
    assert mgr.get_health().online is True
    assert mgr.read_frame().capture_status == "OK"

    # Unexpected read exception -> CAM_002 -> safe release
    source._frames = [RuntimeError("USB I/O error")]
    source._index = 0
    p_err = mgr.read_frame()
    assert p_err.capture_status == "MISSING"
    assert mgr.get_health().error_code == "CAM_002"


def test_cleanup_exception_does_not_crash_close() -> None:
    """Verify release() exceptions are caught and logged safely during close()."""
    source = FakeCameraSource(frames=[(True, _bgr_frame(1))], fail_on_release=True)
    mgr = CameraManager(CameraConfig(), source=source)
    mgr.open()
    mgr.close()
    assert mgr.get_health().online is False


def test_from_settings_integration_and_no_raw_frame_in_logs() -> None:
    """Verify AppSettings integration, lazy hardware open, and zero raw frame bytes in logs."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)

    settings = load_settings(camera_source=0, camera_stale_frame_limit=2)
    source = FakeCameraSource(frames=[(True, _bgr_frame(42))])
    mgr = CameraManager.from_settings(settings, source=source)
    # Construction must not open hardware
    assert source.open_calls == 0

    mgr.open()
    pkt = mgr.read_frame(session_id="s-123")
    assert pkt.capture_status == "OK"
    mgr.close()

    logs = stream.getvalue()
    assert "image_bgr" not in logs
    for line in logs.strip().splitlines():
        parsed = json.loads(line)
        assert "timestamp" in parsed
        assert parsed["component"] == "MOD-CAM"


def test_opencv_source_construction_does_not_open_camera() -> None:
    """Verify OpenCVCameraSource instantiation does not touch physical camera drivers."""
    src = OpenCVCameraSource(source=0)
    assert src.is_opened() is False
    src.release()


def test_camera_service_alias_and_public_contract() -> None:
    """Verify CameraService alias and documented MOD-CAM public methods exist."""
    assert CameraService is CameraManager
    for method in ("open", "read_frame", "get_health", "close"):
        assert callable(getattr(CameraService, method))
