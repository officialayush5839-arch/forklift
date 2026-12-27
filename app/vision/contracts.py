"""Data contracts, errors, and backend protocols for MOD-DET and MOD-TRK (PH-04)."""

from dataclasses import dataclass, field
from typing import Literal, Protocol, runtime_checkable

import numpy as np
from pydantic import BaseModel, Field, field_validator

from app.exceptions import ForkliftGuardError

TrackStatus = Literal["ACTIVE", "LOST", "CHANGED", "MULTI_FACE_ABORTED"]


class DetectorError(ForkliftGuardError):
    """Typed face-detector error carrying canonical DET_001–DET_004 codes."""


class TrackerError(ForkliftGuardError):
    """Typed face-tracker error carrying canonical TRK_001–TRK_003 codes."""


class DetectorConfig(BaseModel):
    """Validated MOD-DET configuration (Environment A provisional defaults; FG-DEC-012)."""

    model_path: str | None = None
    sha256: str | None = None
    # Provisional Env A defaults (NOT production-calibrated; FG-DEC-012 remains PROPOSED)
    conf_threshold: float = Field(default=0.6, gt=0.0, le=1.0)
    nms_threshold: float = Field(default=0.3, gt=0.0, le=1.0)
    input_size: tuple[int, int] = (320, 320)
    model_version: str = "yunet-env-a"

    @field_validator("input_size")
    @classmethod
    def _validate_input_size(cls, value: tuple[int, int]) -> tuple[int, int]:
        if value[0] <= 0 or value[1] <= 0:
            raise ValueError("input_size dimensions must be > 0")
        return value

    @field_validator("model_version")
    @classmethod
    def _validate_model_version(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("model_version must not be blank")
        return value.strip()


class TrackerConfig(BaseModel):
    """Validated MOD-TRK configuration (Environment A provisional defaults; FG-DEC-015)."""

    # Provisional Env A defaults (NOT production-calibrated; FG-DEC-015 remains OPEN)
    iou_threshold: float = Field(default=0.3, gt=0.0, lt=1.0)
    max_lost_frames: int = Field(default=3, ge=0)
    min_track_frames: int = Field(default=1, ge=1)


@dataclass(slots=True)
class FaceDetection:
    """Single validated face detection with 5-point landmarks."""

    bbox: tuple[int, int, int, int]  # (x, y, w, h)
    landmarks_5pt: np.ndarray  # shape (5, 2), float32
    confidence: float
    model_version: str


@dataclass(slots=True)
class DetectionResult:
    """Structured MOD-DET output for a single FramePacket."""

    frame_id: str
    detections: list[FaceDetection]
    face_count: int
    inference_ms: float


@dataclass(slots=True)
class TrackState:
    """Lifecycle state for an individual face track within a session."""

    track_id: str
    session_id: str
    status: TrackStatus
    detection: FaceDetection | None
    consecutive_frames: int
    lost_frames: int
    frame_ids: list[str]
    first_seen_ns: int
    last_seen_ns: int
    error_code: str | None = None


@dataclass(slots=True)
class TrackingResult:
    """Session-level MOD-TRK output separating active and invalidated track evidence."""

    session_id: str
    frame_id: str
    session_status: TrackStatus
    active_track: TrackState | None
    invalidated_tracks: list[TrackState] = field(default_factory=list)
    evidence_valid: bool = False
    error_code: str | None = None


@runtime_checkable
class DetectorBackend(Protocol):
    """Swappable face-detection backend (YuNet ONNX or deterministic test fake)."""

    def load(
        self,
        model_path: str,
        input_size: tuple[int, int],
        conf_threshold: float,
        nms_threshold: float,
    ) -> None: ...

    def is_ready(self) -> bool: ...

    def detect(
        self, image_bgr: np.ndarray
    ) -> list[tuple[tuple[int, int, int, int], np.ndarray, float]]: ...

    def close(self) -> None: ...
