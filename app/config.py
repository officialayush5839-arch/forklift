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
