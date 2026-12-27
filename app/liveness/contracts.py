"""Contracts, configuration, and errors for MOD-LIV (PH-08)."""

from dataclasses import dataclass
from typing import Literal, Protocol, runtime_checkable

import numpy as np
from pydantic import BaseModel, Field, field_validator

from app.camera.contracts import FramePacket
from app.exceptions import ForkliftGuardError
from app.vision.contracts import FaceDetection

LivenessOutcome = Literal[
    "LIVE_CANDIDATE",
    "SPOOF_SUSPECTED",
    "INCONCLUSIVE",
    "INSUFFICIENT_EVIDENCE",
    "ERROR",
]


class LivenessError(ForkliftGuardError):
    """Typed liveness/PAD error carrying canonical LIV_001–LIV_004 codes."""


class LivenessConfig(BaseModel):
    """Validated MOD-LIV configuration (provisional Env A defaults; FG-DEC-018 OPEN)."""

    model_path: str | None = None
    sha256: str | None = None
    threshold: float = Field(default=0.50, gt=0.0, lt=1.0)
    inconclusive_margin: float = Field(default=0.05, ge=0.0, lt=0.5)
    min_frames: int = Field(default=3, ge=1)
    max_evidence_age_ms: int = Field(default=2000, ge=1)
    bbox_scale: float = Field(default=2.7, ge=1.0)
    input_size: tuple[int, int] = (80, 80)
    live_class_index: int = Field(default=1, ge=0, le=2)
    model_version: str = "minifasnet-v2-env-a-provisional-v1"

    @field_validator("model_version")
    @classmethod
    def _validate_version(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("model_version must not be blank")
        return value.strip()


@dataclass(slots=True)
class LivenessInput:
    """Multi-frame sequence bound to one opaque session_id and continuous track_id."""

    session_id: str
    track_id: str
    frames: list[FramePacket]
    detections: list[FaceDetection]


@dataclass(slots=True)
class LivenessEvidence:
    """PAD evaluation result produced by MOD-LIV (never identity auth or start auth)."""

    session_id: str
    track_id: str
    frame_ids: list[str]
    is_live: bool
    confidence: float
    reason_code: str
    model_version: str
    outcome: LivenessOutcome = "INSUFFICIENT_EVIDENCE"
    duration_ms: float = 0.0


@runtime_checkable
class LivenessBackend(Protocol):
    """Backend protocol for passive RGB PAD inference on 80x80 face+context crops."""

    def load(self, model_path: str) -> None: ...
    def is_ready(self) -> bool: ...
    def predict_live_prob(self, context_crop_bgr: np.ndarray) -> float: ...
    def close(self) -> None: ...
