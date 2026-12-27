"""Fail-closed Pydantic BaseSettings configuration for ForkliftGuard (PH-02)."""

from typing import Any, Literal

from pydantic import ValidationError, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.exceptions import ConfigValidationError

BuildProfile = Literal["laptop_dev", "bench_test", "vehicle_prod"]
LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class AppSettings(BaseSettings):
    """Application startup configuration validated fail-closed via Pydantic BaseSettings."""

    model_config = SettingsConfigDict(
        env_prefix="FG_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    build_profile: BuildProfile = "laptop_dev"
    enable_simulator: bool = True
    allow_dev_api: bool = True
    debug: bool = False
    db_path: str = "./data/fg.db"
    models_dir: str = "./models"
    camera_source: int | str = 0
    camera_width: int | None = None
    camera_height: int | None = None
    camera_fps: int | None = None
    camera_read_timeout_ms: int = 1000
    camera_stale_frame_limit: int = 3
    # Provisional Env A detector & tracking defaults (FG-DEC-012 / FG-DEC-015)
    detector_conf_threshold: float = 0.6
    detector_nms_threshold: float = 0.3
    tracking_iou_threshold: float = 0.3
    tracking_max_lost_frames: int = 3
    # Provisional Env A quality & alignment defaults (FG-DEC-016 OPEN)
    quality_min_face_px: int = 60
    quality_min_blur_var: float = 80.0
    quality_min_brightness: float = 40.0
    quality_max_brightness: float = 220.0
    quality_min_contrast: float = 15.0
    quality_max_roll_deg: float = 25.0
    quality_max_yaw_asymmetry: float = 0.45
    quality_min_eye_distance_px: float = 5.0
    alignment_version: str = "align_5pt_112_v1"
    # Provisional Env A database & enrollment defaults (FG-DEC-026/027 OPEN)
    db_busy_timeout_ms: int = 5000
    enrollment_required_samples: int = 3
    enrollment_max_samples: int = 10
    enrollment_duplicate_threshold: float = 0.75
    enrollment_session_timeout_s: float = 300.0
    enrollment_embedding_dim: int = 128
    enrollment_model_version: str = "sface-env-a-provisional-v1"
    # Provisional Env A recognition defaults (FG-DEC-013 PROPOSED, FG-DEC-017 OPEN)
    recognition_model_path: str | None = None
    recognition_model_sha256: str | None = None
    recognition_similarity_threshold: float = 0.40
    recognition_margin_threshold: float = 0.08
    recognition_embedding_dim: int = 128
    recognition_model_version: str = "sface-env-a-provisional-v1"
    # Provisional Env A liveness / PAD defaults (FG-DEC-014 / FG-DEC-018 OPEN)
    liveness_model_path: str | None = None
    liveness_model_sha256: str | None = None
    liveness_threshold: float = 0.50
    liveness_inconclusive_margin: float = 0.05
    liveness_min_frames: int = 3
    liveness_max_evidence_age_ms: int = 2000
    liveness_bbox_scale: float = 2.7
    liveness_model_version: str = "minifasnet-v2-env-a-provisional-v1"
    log_level: LogLevel = "INFO"
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    app_version: str = "0.1.0"
    health_timeout_s: float = 1.0

    @field_validator("db_path", "models_dir", "api_host", "app_version")
    @classmethod
    def _reject_blank_strings(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("Configuration path/string must not be empty or whitespace-only")
        return value.strip()

    @field_validator("api_port")
    @classmethod
    def _validate_port(cls, value: int) -> int:
        if not (1 <= value <= 65535):
            raise ValueError("api_port must be between 1 and 65535")
        return value

    @field_validator("health_timeout_s")
    @classmethod
    def _validate_timeout(cls, value: float) -> float:
        if value <= 0:
            raise ValueError("health_timeout_s must be greater than 0")
        return value

    @field_validator("camera_width", "camera_height", "camera_fps")
    @classmethod
    def _validate_optional_camera_dim(cls, value: int | None) -> int | None:
        if value is not None and value <= 0:
            raise ValueError("optional camera dimension/fps must be > 0 when set")
        return value

    @field_validator("camera_read_timeout_ms")
    @classmethod
    def _validate_cam_timeout(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("camera_read_timeout_ms must be > 0")
        return value

    @field_validator("camera_stale_frame_limit")
    @classmethod
    def _validate_stale_limit(cls, value: int) -> int:
        if value < 2:
            raise ValueError("camera_stale_frame_limit must be >= 2")
        return value

    @field_validator("detector_conf_threshold", "detector_nms_threshold")
    @classmethod
    def _validate_detector_probs(cls, value: float) -> float:
        if not (0.0 < value <= 1.0):
            raise ValueError("detector thresholds must be in (0.0, 1.0]")
        return value

    @field_validator("tracking_iou_threshold")
    @classmethod
    def _validate_iou(cls, value: float) -> float:
        if not (0.0 < value < 1.0):
            raise ValueError("tracking_iou_threshold must be in (0.0, 1.0)")
        return value

    @field_validator("tracking_max_lost_frames")
    @classmethod
    def _validate_lost_frames(cls, value: int) -> int:
        if value < 0:
            raise ValueError("tracking_max_lost_frames must be >= 0")
        return value

    @field_validator("quality_min_face_px")
    @classmethod
    def _validate_min_face_px(cls, value: int) -> int:
        if value < 1:
            raise ValueError("quality_min_face_px must be >= 1")
        return value

    @field_validator("quality_min_blur_var", "quality_min_eye_distance_px")
    @classmethod
    def _validate_positive_quality_floats(cls, value: float) -> float:
        if value <= 0.0:
            raise ValueError("quality threshold must be > 0")
        return value

    @field_validator("quality_min_contrast")
    @classmethod
    def _validate_min_contrast(cls, value: float) -> float:
        if value < 0.0:
            raise ValueError("quality_min_contrast must be >= 0")
        return value

    @field_validator("quality_min_brightness", "quality_max_brightness")
    @classmethod
    def _validate_brightness_range(cls, value: float) -> float:
        if not (0.0 <= value <= 255.0):
            raise ValueError("brightness bounds must be in [0.0, 255.0]")
        return value

    @field_validator("quality_max_roll_deg")
    @classmethod
    def _validate_max_roll(cls, value: float) -> float:
        if not (0.0 < value < 90.0):
            raise ValueError("quality_max_roll_deg must be in (0.0, 90.0)")
        return value

    @field_validator("quality_max_yaw_asymmetry")
    @classmethod
    def _validate_yaw_asym(cls, value: float) -> float:
        if not (0.0 < value < 2.0):
            raise ValueError("quality_max_yaw_asymmetry must be in (0.0, 2.0)")
        return value

    @field_validator(
        "alignment_version",
        "enrollment_model_version",
        "recognition_model_version",
        "liveness_model_version",
    )
    @classmethod
    def _validate_alignment_version(cls, value: str) -> str:
        if not value or not value.strip():
            raise ValueError("version string must not be blank")
        return value.strip()

    @field_validator(
        "db_busy_timeout_ms",
        "enrollment_required_samples",
        "enrollment_max_samples",
        "enrollment_embedding_dim",
        "recognition_embedding_dim",
        "liveness_min_frames",
        "liveness_max_evidence_age_ms",
    )
    @classmethod
    def _validate_positive_ints(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("configuration integer must be > 0")
        return value

    @field_validator("liveness_threshold")
    @classmethod
    def _validate_liveness_threshold(cls, value: float) -> float:
        if not (0.0 < value < 1.0):
            raise ValueError("liveness_threshold must be in (0.0, 1.0)")
        return value

    @field_validator("liveness_inconclusive_margin")
    @classmethod
    def _validate_liveness_margin(cls, value: float) -> float:
        if not (0.0 <= value < 0.5):
            raise ValueError("liveness_inconclusive_margin must be in [0.0, 0.5)")
        return value

    @field_validator("liveness_bbox_scale")
    @classmethod
    def _validate_liveness_scale(cls, value: float) -> float:
        if value < 1.0:
            raise ValueError("liveness_bbox_scale must be >= 1.0")
        return value

    @field_validator("recognition_similarity_threshold")
    @classmethod
    def _validate_rec_sim(cls, value: float) -> float:
        if not (-1.0 <= value <= 1.0):
            raise ValueError("recognition_similarity_threshold must be in [-1.0, 1.0]")
        return value

    @field_validator("recognition_margin_threshold")
    @classmethod
    def _validate_rec_margin(cls, value: float) -> float:
        if not (0.0 <= value <= 2.0):
            raise ValueError("recognition_margin_threshold must be in [0.0, 2.0]")
        return value

    @field_validator("enrollment_session_timeout_s")
    @classmethod
    def _validate_enrollment_timeout(cls, value: float) -> float:
        if value <= 0.0:
            raise ValueError("enrollment_session_timeout_s must be > 0")
        return value

    @field_validator("enrollment_duplicate_threshold")
    @classmethod
    def _validate_duplicate_threshold(cls, value: float) -> float:
        if not (0.0 < value <= 1.0):
            raise ValueError("enrollment_duplicate_threshold must be in (0.0, 1.0]")
        return value

    @model_validator(mode="after")
    def _validate_enrollment_sample_bounds(self) -> "AppSettings":
        if self.enrollment_required_samples > self.enrollment_max_samples:
            raise ValueError("enrollment_required_samples must be <= enrollment_max_samples")
        return self

    @model_validator(mode="after")
    def _validate_quality_brightness_pair(self) -> "AppSettings":
        if self.quality_min_brightness >= self.quality_max_brightness:
            raise ValueError("quality_min_brightness must be < quality_max_brightness")
        return self

    @model_validator(mode="after")
    def _enforce_vehicle_prod_safety(self) -> "AppSettings":
        if self.build_profile == "vehicle_prod":
            if self.enable_simulator:
                raise ValueError("vehicle_prod cannot enable simulator mode")
            if self.allow_dev_api:
                raise ValueError("vehicle_prod cannot enable dev authentication API")
            if self.debug:
                raise ValueError("vehicle_prod cannot run with debug=True")
        return self


def load_settings(**overrides: Any) -> AppSettings:
    """Load and validate AppSettings standalone, raising ConfigValidationError on failure."""
    try:
        return AppSettings(**overrides)
    except ValidationError as exc:
        raise ConfigValidationError(f"Configuration validation failed: {exc}") from exc
