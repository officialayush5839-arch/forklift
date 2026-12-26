"""MOD-CAM Camera Acquisition package (PH-03). Importing does not open hardware."""

from app.camera.contracts import (
    CameraConfig,
    CameraError,
    CameraHealth,
    CameraSource,
    CaptureStatus,
)
from app.camera.contracts import FramePacket as FramePacket
from app.camera.manager import CameraManager
from app.camera.manager import CameraService as CameraService
from app.camera.sources import FakeCameraSource, OpenCVCameraSource

__all__ = [
    "CameraConfig",
    "CameraError",
    "CameraHealth",
    "CameraManager",
    "CameraService",
    "CameraSource",
    "CaptureStatus",
    "FakeCameraSource",
    "OpenCVCameraSource",
]
