"""Contracts, configuration, and errors for MOD-REC (PH-07)."""

from dataclasses import dataclass
from typing import Literal, Protocol, runtime_checkable

import numpy as np
from pydantic import BaseModel, Field, field_validator

from app.exceptions import ForkliftGuardError

RecognitionOutcome = Literal[
    "MATCH_CANDIDATE",
    "UNKNOWN",
    "AMBIGUOUS",
    "INACTIVE_MATCH",
]


class RecognitionError(ForkliftGuardError):
    """Typed recognition error carrying canonical REC_001–REC_004 codes."""


class RecognitionConfig(BaseModel):
    """Validated MOD-REC configuration (provisional Env A defaults; FG-DEC-017 OPEN)."""

    model_path: str | None = None
    sha256: str | None = None
    similarity_threshold: float = Field(default=0.40, ge=-1.0, le=1.0)
    margin_threshold: float = Field(default=0.08, ge=0.0, le=2.0)
    embedding_dim: int = Field(default=128, ge=1)
    model_version: str = "sface-env-a-provisional-v1"
    preprocessing_version: str = "align_5pt_112_v1"

    @field_validator("model_version", "preprocessing_version")
    @classmethod
    def _validate_versions(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("version string must not be blank")
        return value.strip()


@dataclass(slots=True)
class RecognitionEvidence:
    """Identity matching evidence produced by MOD-REC (never authorization)."""

    session_id: str
    track_id: str
    frame_id: str
    candidate_operator_id: str | None
    candidate_status: str | None
    best_score: float
    second_best_score: float
    margin: float
    outcome: RecognitionOutcome
    model_version: str
    reason_code: str | None = None
    duration_ms: float = 0.0


@runtime_checkable
class RecognitionBackend(Protocol):
    """Backend protocol for offline feature extraction from 112x112 BGR crops."""

    def load(self, model_path: str) -> None: ...
    def is_ready(self) -> bool: ...
    def extract_raw(self, crop_bgr: np.ndarray) -> np.ndarray: ...
    def close(self) -> None: ...
