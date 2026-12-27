"""Contracts, canonical 112x112 5-pt template, and errors for MOD-ALN (PH-05)."""

from dataclasses import dataclass

import numpy as np
from pydantic import BaseModel, Field, field_validator, model_validator

from app.exceptions import ForkliftGuardError

# Provisional InsightFace/ArcFace/SFace 112x112 canonical 5-point coordinates
# matching YuNet landmarks_5pt order:
# [0: right_eye, 1: left_eye, 2: nose, 3: right_mouth, 4: left_mouth]
CANONICAL_5PT_112: np.ndarray = np.array(
    [
        [38.2946, 51.6963],
        [73.5318, 51.5014],
        [56.0252, 71.7366],
        [41.5493, 92.3655],
        [70.7299, 92.2041],
    ],
    dtype=np.float32,
)


class AlignmentError(ForkliftGuardError):
    """Typed alignment error carrying canonical ALN_001 code."""


class AlignmentConfig(BaseModel):
    """Validated MOD-ALN configuration (provisional until PH-07 parity check)."""

    output_size: tuple[int, int] = (112, 112)
    preprocessing_version: str = "align_5pt_112_v1"
    min_eye_distance_px: float = Field(default=5.0, gt=0.0)
    min_scale: float = Field(default=0.05, gt=0.0)
    max_scale: float = Field(default=20.0, gt=0.0)
    max_reprojection_error_px: float = Field(default=12.0, gt=0.0)
    min_inliers: int = Field(default=3, ge=2, le=5)

    @field_validator("output_size")
    @classmethod
    def _validate_output_size(cls, value: tuple[int, int]) -> tuple[int, int]:
        if value[0] <= 0 or value[1] <= 0:
            raise ValueError("output_size dimensions must be > 0")
        return value

    @field_validator("preprocessing_version")
    @classmethod
    def _validate_version(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("preprocessing_version must not be blank")
        return value.strip()

    @model_validator(mode="after")
    def _validate_scale_bounds(self) -> "AlignmentConfig":
        if self.min_scale >= self.max_scale:
            raise ValueError("min_scale must be strictly less than max_scale")
        return self


@dataclass(slots=True)
class AlignedFace:
    """Standardized aligned BGR face crop produced by MOD-ALN."""

    frame_id: str
    track_id: str
    crop_bgr: np.ndarray  # (H, W, 3) uint8
    preprocessing_version: str
    max_reprojection_error_px: float = 0.0
    duration_ms: float = 0.0
