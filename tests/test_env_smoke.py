"""PH-01 environment, dependency, directory, and .gitignore smoke tests (TEST-UNIT-ENV-01)."""

import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


@pytest.mark.env
def test_python_version_floor() -> None:
    """Verify Python 3.10+ is active."""
    assert sys.version_info >= (3, 10), f"Expected Python >= 3.10, got {sys.version}"


@pytest.mark.env
def test_core_packages_importable() -> None:
    """Verify core PH-01 packages import cleanly without errors."""
    import fastapi  # noqa: F401
    import httpx  # noqa: F401
    import numpy  # noqa: F401
    import pydantic  # noqa: F401
    import pydantic_settings  # noqa: F401
    import pytest as _pytest  # noqa: F401
    import uvicorn  # noqa: F401


@pytest.mark.env
def test_required_directory_structure_exists() -> None:
    """Verify PH-01 directory scaffold exists."""
    for dirname in ("app", "models", "tests", "scripts", "data", "deployment", "docs"):
        target = REPO_ROOT / dirname
        assert target.is_dir(), f"Missing required directory: {dirname}"


@pytest.mark.env
def test_env_example_has_safe_defaults_and_no_secrets() -> None:
    """Verify .env.example exists, sets laptop_dev, and contains no real credentials."""
    env_example = REPO_ROOT / ".env.example"
    assert env_example.is_file(), "Missing .env.example"
    content = env_example.read_text(encoding="utf-8")
    assert "FG_BUILD_PROFILE=laptop_dev" in content
    assert "vehicle_prod" not in content
    for forbidden in ("BEGIN PRIVATE KEY", "sk-", "ghp_", "password="):
        assert forbidden not in content


@pytest.mark.env
@pytest.mark.parametrize(
    "sample_path",
    [
        "data/fg.db",
        "data/fg.db-wal",
        "data/fg.db-shm",
        "data/faces/operator_001.jpg",
        "data/embeddings/op_001.npy",
        ".env",
        "secrets.key",
    ],
)
def test_gitignore_blocks_sensitive_paths(sample_path: str) -> None:
    """Verify .gitignore excludes databases, biometric images/embeddings, and secrets."""
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", sample_path],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, f".gitignore does not ignore sensitive path: {sample_path}"
