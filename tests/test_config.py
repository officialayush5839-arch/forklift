"""PH-02 configuration validation unit tests (TEST-UNIT-CFG-01)."""

from pathlib import Path

import pytest

from app.config import AppSettings, load_settings
from app.exceptions import ConfigValidationError


def test_safe_defaults(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Verify safe laptop_dev defaults when no overrides are provided."""
    monkeypatch.chdir(tmp_path)
    for key in (
        "FG_BUILD_PROFILE",
        "FG_ENABLE_SIMULATOR",
        "FG_ALLOW_DEV_API",
        "FG_DEBUG",
        "FG_API_PORT",
    ):
        monkeypatch.delenv(key, raising=False)

    settings = load_settings()
    assert settings.build_profile == "laptop_dev"
    assert settings.enable_simulator is True
    assert settings.allow_dev_api is True
    assert settings.debug is False
    assert settings.api_port == 8000
    assert settings.api_host == "127.0.0.1"


def test_valid_bench_and_strict_vehicle_prod() -> None:
    """Verify bench_test and strict vehicle_prod configurations succeed."""
    bench = load_settings(build_profile="bench_test")
    assert bench.build_profile == "bench_test"

    prod = load_settings(
        build_profile="vehicle_prod",
        enable_simulator=False,
        allow_dev_api=False,
        debug=False,
    )
    assert prod.build_profile == "vehicle_prod"
    assert prod.enable_simulator is False
    assert prod.allow_dev_api is False


@pytest.mark.parametrize("port", [1, 65535])
def test_api_port_valid_boundaries(port: int) -> None:
    """Verify API port boundary values 1 and 65535 are accepted."""
    settings = load_settings(api_port=port)
    assert settings.api_port == port


@pytest.mark.parametrize("port", [0, -1, 65536])
def test_api_port_invalid_boundaries(port: int) -> None:
    """Verify out-of-range API ports are rejected."""
    with pytest.raises(ConfigValidationError):
        load_settings(api_port=port)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"build_profile": "vehicle_prod", "enable_simulator": True, "allow_dev_api": False},
        {"build_profile": "vehicle_prod", "enable_simulator": False, "allow_dev_api": True},
        {
            "build_profile": "vehicle_prod",
            "enable_simulator": False,
            "allow_dev_api": False,
            "debug": True,
        },
        {"build_profile": "invalid_profile"},
        {"log_level": "VERBOSE"},
        {"health_timeout_s": 0},
        {"db_path": "   "},
        {"models_dir": "\t\n"},
        {"api_host": "   "},
    ],
)
def test_invalid_or_unsafe_configs_rejected(kwargs: dict[str, object]) -> None:
    """Verify invalid values, whitespace paths, and unsafe vehicle_prod flags fail closed."""
    with pytest.raises(ConfigValidationError):
        load_settings(**kwargs)


def test_env_var_invalid_types_rejected(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Verify invalid environment variable values are rejected."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("FG_API_PORT", "not-a-number")
    with pytest.raises(ConfigValidationError):
        load_settings()

    monkeypatch.setenv("FG_API_PORT", "8000")
    monkeypatch.setenv("FG_BUILD_PROFILE", "unknown_env")
    with pytest.raises(ConfigValidationError):
        load_settings()


def test_dotenv_parsing_and_env_precedence(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Verify .env file is parsed and OS environment variables take precedence over .env."""
    env_file = tmp_path / ".env"
    env_file.write_text(
        "FG_BUILD_PROFILE=bench_test\nFG_API_PORT=9001\nFG_LOG_LEVEL=WARNING\n",
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("FG_BUILD_PROFILE", raising=False)
    monkeypatch.setenv("FG_API_PORT", "9090")

    settings = AppSettings()
    assert settings.build_profile == "bench_test"
    assert settings.log_level == "WARNING"
    assert settings.api_port == 9090
