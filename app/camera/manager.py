"""MOD-CAM CameraManager implementation (PH-03)."""

import hashlib
import threading
import time
import uuid

import numpy as np

from app.camera.contracts import (
    CameraConfig,
    CameraError,
    CameraHealth,
    CameraSource,
    FramePacket,
)
from app.camera.sources import OpenCVCameraSource
from app.config import AppSettings
from app.logging import get_logger

# Standard OpenCV VideoCapture property IDs (applied only when explicitly configured)
_CV_CAP_PROP_FRAME_WIDTH = 3
_CV_CAP_PROP_FRAME_HEIGHT = 4
_CV_CAP_PROP_FPS = 5


class CameraManager:
    """Manages camera initialization, frame validation, stale/disconnect detection, and cleanup."""

    def __init__(
        self,
        config: CameraConfig,
        source: CameraSource | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config
        self._source: CameraSource = source or OpenCVCameraSource(config.source)
        self._logger = get_logger("MOD-CAM", software_version=software_version)
        self._lock = threading.Lock()
        self._online = False
        self._last_frame_ns = 0
        self._error_code: str | None = None
        self._last_frame_hash: str | None = None
        self._identical_frame_count = 0

    @classmethod
    def from_settings(
        cls,
        settings: AppSettings,
        source: CameraSource | None = None,
    ) -> "CameraManager":
        """Build CameraManager from PH-02 AppSettings without opening hardware on construction."""
        cam_cfg = CameraConfig(
            source=settings.camera_source,
            width=settings.camera_width,
            height=settings.camera_height,
            fps=settings.camera_fps,
            read_timeout_ms=settings.camera_read_timeout_ms,
            stale_frame_limit=settings.camera_stale_frame_limit,
        )
        return cls(
            config=cam_cfg,
            source=source,
            software_version=settings.app_version,
        )

    def open(self) -> None:
        """Open configured camera source and apply only explicitly configured properties."""
        with self._lock:
            self._logger.info(
                "Camera initialization requested",
                extra={"event_type": "SystemEvent", "camera_id": self._config.camera_id},
            )
            try:
                self._source.open()
                if not self._source.is_opened():
                    raise CameraError(
                        reason_code="CAM_001",
                        user_message="Camera unavailable",
                        detail="Camera source reported closed after open()",
                    )
                if self._config.width is not None:
                    self._source.set_property(_CV_CAP_PROP_FRAME_WIDTH, float(self._config.width))
                if self._config.height is not None:
                    self._source.set_property(_CV_CAP_PROP_FRAME_HEIGHT, float(self._config.height))
                if self._config.fps is not None:
                    self._source.set_property(_CV_CAP_PROP_FPS, float(self._config.fps))

                self._online = True
                self._error_code = None
                self._last_frame_hash = None
                self._identical_frame_count = 0
                self._logger.info(
                    "Camera initialization succeeded",
                    extra={"event_type": "SystemEvent", "camera_id": self._config.camera_id},
                )
            except CameraError as exc:
                self._online = False
                self._error_code = exc.reason_code
                self._safe_release()
                self._logger.error(
                    "Camera initialization failed",
                    extra={
                        "event_type": "SystemEvent",
                        "camera_id": self._config.camera_id,
                        "reason_code": exc.reason_code,
                    },
                )
                raise
            except Exception as exc:
                self._online = False
                self._error_code = "CAM_001"
                self._safe_release()
                self._logger.error(
                    "Camera initialization failed unexpectedly",
                    exc_info=exc,
                    extra={
                        "event_type": "SystemEvent",
                        "camera_id": self._config.camera_id,
                        "reason_code": "CAM_001",
                    },
                )
                raise CameraError(
                    reason_code="CAM_001",
                    user_message="Camera unavailable",
                    detail="Camera initialization failed",
                ) from exc

    def read_frame(self, session_id: str | None = None) -> FramePacket:
        """Read and validate a BGR frame, detecting disconnects, corruption, and staleness."""
        with self._lock:
            now_ns = time.monotonic_ns()
            frame_id = str(uuid.uuid4())

            if not self._online or not self._source.is_opened():
                self._online = False
                self._error_code = "CAM_002"
                return FramePacket(
                    frame_id=frame_id,
                    session_id=session_id,
                    timestamp_ns=now_ns,
                    image_bgr=None,
                    camera_id=self._config.camera_id,
                    width=0,
                    height=0,
                    capture_status="MISSING",
                )

            try:
                ok, frame = self._source.read()
            except Exception as exc:
                self._mark_fault("CAM_002", "Camera read exception", exc=exc)
                self._safe_release()
                return FramePacket(
                    frame_id=frame_id,
                    session_id=session_id,
                    timestamp_ns=now_ns,
                    image_bgr=None,
                    camera_id=self._config.camera_id,
                    width=0,
                    height=0,
                    capture_status="MISSING",
                )

            if not ok or frame is None:
                self._mark_fault("CAM_002", "Camera disconnected or frame missing")
                self._safe_release()
                return FramePacket(
                    frame_id=frame_id,
                    session_id=session_id,
                    timestamp_ns=now_ns,
                    image_bgr=None,
                    camera_id=self._config.camera_id,
                    width=0,
                    height=0,
                    capture_status="MISSING",
                )

            if not self._is_valid_bgr_frame(frame):
                self._mark_fault("CAM_004", "Corrupted or malformed camera frame")
                return FramePacket(
                    frame_id=frame_id,
                    session_id=session_id,
                    timestamp_ns=now_ns,
                    image_bgr=None,
                    camera_id=self._config.camera_id,
                    width=0,
                    height=0,
                    capture_status="CORRUPTED",
                )

            height, width = int(frame.shape[0]), int(frame.shape[1])
            frame_hash = hashlib.blake2b(frame.tobytes(), digest_size=16).hexdigest()
            if frame_hash == self._last_frame_hash:
                self._identical_frame_count += 1
            else:
                self._last_frame_hash = frame_hash
                self._identical_frame_count = 1

            if self._identical_frame_count >= self._config.stale_frame_limit:
                self._mark_fault("CAM_003", "Stale or frozen camera stream detected")
                return FramePacket(
                    frame_id=frame_id,
                    session_id=session_id,
                    timestamp_ns=now_ns,
                    image_bgr=None,
                    camera_id=self._config.camera_id,
                    width=width,
                    height=height,
                    capture_status="STALE",
                )

            self._last_frame_ns = now_ns
            self._error_code = None
            return FramePacket(
                frame_id=frame_id,
                session_id=session_id,
                timestamp_ns=now_ns,
                image_bgr=frame,
                camera_id=self._config.camera_id,
                width=width,
                height=height,
                capture_status="OK",
            )

    def get_health(self) -> CameraHealth:
        """Return current CameraHealth snapshot."""
        with self._lock:
            return CameraHealth(
                online=self._online and self._source.is_opened(),
                last_frame_ns=self._last_frame_ns,
                error_code=self._error_code,
            )

    def reconnect(self) -> bool:
        """Attempt bounded close + reopen recovery; returns True if camera is online."""
        self.close()
        try:
            self.open()
            return True
        except CameraError:
            return False

    def close(self) -> None:
        """Idempotent resource release; safe to call repeatedly or after failures."""
        with self._lock:
            was_online = self._online or self._source.is_opened()
            self._online = False
            self._last_frame_hash = None
            self._identical_frame_count = 0
            self._safe_release()
            if was_online:
                self._logger.info(
                    "Camera resource release completed",
                    extra={"event_type": "SystemEvent", "camera_id": self._config.camera_id},
                )

    def _is_valid_bgr_frame(self, frame: object) -> bool:
        if not isinstance(frame, np.ndarray):
            return False
        if frame.ndim != 3 or frame.shape[2] != 3:
            return False
        if frame.size == 0 or frame.shape[0] <= 0 or frame.shape[1] <= 0:
            return False
        if frame.dtype != np.uint8:
            return False
        if not np.isfinite(frame).all():
            return False
        return True

    def _mark_fault(self, reason_code: str, msg: str, exc: Exception | None = None) -> None:
        self._online = False
        self._error_code = reason_code
        self._logger.error(
            msg,
            exc_info=exc,
            extra={
                "event_type": "SystemEvent",
                "camera_id": self._config.camera_id,
                "reason_code": reason_code,
            },
        )

    def _safe_release(self) -> None:
        try:
            self._source.release()
        except Exception as exc:
            self._logger.warning(
                "Exception during camera source release",
                exc_info=exc,
                extra={"event_type": "SystemEvent", "camera_id": self._config.camera_id},
            )


CameraService = CameraManager
