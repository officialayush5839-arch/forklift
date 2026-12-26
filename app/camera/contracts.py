"""Data contracts, errors, and source protocol for MOD-CAM (PH-03)."""

from dataclasses import dataclass
from typing import Literal, Protocol, runtime_checkable

import numpy as np
from pydantic import BaseModel, Field, field_validator

from app.exceptions import ForkliftGuardError

CaptureStatus = Literal["OK", "STALE", "MISSING", "CORRUPTED"]


class CameraError(ForkliftGuardError):
    """Typed camera error carrying canonical CAM_001–CAM_004 codes."""


class CameraConfig(BaseModel):
    """Validated MOD-CAM configuration (no arbitrary resolution/FPS defaults)."""

    camera_id: str = "cam-0"
    source: int | str = 0
    width: int | None = None
    height: int | None = None
    fps: int | None = None
    read_timeout_ms: int = Field(default=1000, gt=0)
    stale_frame_limit: int = Field(default=3, ge=2)
    reconnect_interval_ms: int = Field(default=500, ge=0)

    @field_validator("camera_id")
    @classmethod
    def _validate_camera_id(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("camera_id must not be blank")
        return value.strip()

    @field_validator("source", mode="before")
    @classmethod
    def _validate_source(cls, value: int | str) -> int | str:
        if isinstance(value, bool):
            raise ValueError("camera source must be an integer index or non-empty URI/path")
        if isinstance(value, int) and value < 0:
            raise ValueError("camera index must be >= 0")
        if isinstance(value, str) and not value.strip():
            raise ValueError("camera source string must not be blank")
        return value.strip() if isinstance(value, str) else value

    @field_validator("width", "height", "fps")
    @classmethod
    def _validate_optional_positive(cls, value: int | None) -> int | None:
        if value is not None and value <= 0:
            raise ValueError("optional camera dimension/fps must be > 0 when set")
        return value


@dataclass(slots=True)
class FramePacket:
    """Timestamped frame packet delivered by MOD-CAM to downstream consumers (PH-04+)."""

    frame_id: str
    session_id: str | None
    timestamp_ns: int
    image_bgr: np.ndarray | None
    camera_id: str
    width: int
    height: int
    capture_status: CaptureStatus


@dataclass(slots=True)
class CameraHealth:
    """Current MOD-CAM health state."""

    online: bool
    last_frame_ns: int
    error_code: str | None


@runtime_checkable
class CameraSource(Protocol):
    """Testable camera backend abstraction (physical VideoCapture or deterministic fake)."""

    def open(self) -> None: ...
    def is_opened(self) -> bool: ...
    def read(self) -> tuple[bool, np.ndarray | None]: ...
    def set_property(self, prop_id: int, value: float) -> bool: ...
    def release(self) -> None: ...
