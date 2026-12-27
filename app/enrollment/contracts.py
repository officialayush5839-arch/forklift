"""Contracts, configuration, and errors for MOD-ENR (PH-06)."""

from dataclasses import dataclass, field
from typing import Literal

import numpy as np
from pydantic import BaseModel, Field, field_validator, model_validator

from app.exceptions import ForkliftGuardError

EnrollmentStatus = Literal["INIT", "CAPTURING", "VALIDATED", "COMPLETED", "CANCELLED", "FAILED"]


class EnrollmentError(ForkliftGuardError):
    """Typed enrollment error carrying canonical ENR_001–ENR_004 codes."""


class EnrollmentConfig(BaseModel):
    """Validated MOD-ENR configuration (provisional Env A defaults)."""

    required_samples: int = Field(default=3, ge=1)
    max_samples: int = Field(default=10, ge=1)
    duplicate_threshold: float = Field(default=0.75, gt=0.0, le=1.0)
    session_timeout_s: float = Field(default=300.0, gt=0.0)
    embedding_dim: int = Field(default=128, ge=1)
    model_version: str = "sface-env-a-provisional-v1"
    preprocessing_version: str = "align_5pt_112_v1"

    @field_validator("model_version", "preprocessing_version")
    @classmethod
    def _validate_versions(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("version string must not be blank")
        return value.strip()

    @model_validator(mode="after")
    def _validate_sample_bounds(self) -> "EnrollmentConfig":
        if self.required_samples > self.max_samples:
            raise ValueError("required_samples must be <= max_samples")
        return self


@dataclass(slots=True)
class EnrollmentSessionState:
    """Isolated per-session enrollment state (in-memory buffers cleared on exit)."""

    enrollment_session_id: str
    operator_id: str
    vision_session_id: str | None
    status: EnrollmentStatus
    samples_collected: int
    samples_required: int
    created_ns: int
    _embeddings: list[np.ndarray] = field(default_factory=list, repr=False)

    def clear_buffers(self) -> None:
        self._embeddings.clear()
