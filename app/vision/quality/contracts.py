"""Contracts, provisional config, and errors for MOD-QUA (PH-05)."""

from dataclasses import dataclass, field

from pydantic import BaseModel, Field, model_validator

from app.exceptions import ForkliftGuardError


class QualityError(ForkliftGuardError):
    """Typed face-quality error carrying canonical QUA_001–QUA_004 codes."""


class QualityConfig(BaseModel):
    """Validated MOD-QUA configuration (provisional Env A defaults; FG-DEC-016 OPEN)."""

    config_version: str = "qua-env-a-provisional-v1"
    min_face_px: int = Field(default=60, ge=1)
    min_blur_var: float = Field(default=80.0, gt=0.0)
    min_brightness: float = Field(default=40.0, ge=0.0, le=255.0)
    max_brightness: float = Field(default=220.0, ge=0.0, le=255.0)
    min_contrast: float = Field(default=15.0, ge=0.0)
    max_roll_deg: float = Field(default=25.0, gt=0.0, lt=90.0)
    max_yaw_asymmetry: float = Field(default=0.45, gt=0.0, lt=2.0)
    min_eye_distance_px: float = Field(default=5.0, gt=0.0)

    @model_validator(mode="after")
    def _check_brightness_bounds(self) -> "QualityConfig":
        if self.min_brightness >= self.max_brightness:
            raise ValueError("min_brightness must be strictly less than max_brightness")
        return self


@dataclass(slots=True)
class QualityResult:
    """Structured MOD-QUA evaluation output (never stores raw face images)."""

    passed: bool
    frame_id: str
    track_id: str
    reason_code: str | None
    rejection_reasons: list[str] = field(default_factory=list)
    blur_score: float = 0.0
    brightness: float = 0.0
    contrast: float = 0.0
    face_size_px: int = 0
    pose_ok: bool = False
    duration_ms: float = 0.0
    config_version: str = "qua-env-a-provisional-v1"
