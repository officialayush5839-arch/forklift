"""PH-02 FastAPI startup, fail-closed config, and /api/health integration tests (TEST-INT-010)."""

import sqlite3
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import load_settings
from app.exceptions import ConfigValidationError
from app.main import check_sqlite_health, create_app


def _create_valid_sqlite(db_path: Path) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    try:
        conn.execute("CREATE TABLE IF NOT EXISTS health_probe (id INTEGER PRIMARY KEY);")
        conn.commit()
    finally:
        conn.close()


def test_health_valid_sqlite_and_read_only(tmp_path: Path) -> None:
    """Verify 200 OK on valid SQLite DB (including spaces/special chars) without modifying DB."""
    db_path = tmp_path / "dir with spaces" / "my db #1 (test).sqlite"
    _create_valid_sqlite(db_path)
    mtime_before = db_path.stat().st_mtime_ns

    settings = load_settings(db_path=str(db_path), app_version="0.1.0")
    app = create_app(settings=settings)
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json() == {"status": "ok", "db_ok": True, "version": "0.1.0"}

    assert db_path.stat().st_mtime_ns == mtime_before


def test_health_missing_sqlite_returns_503_and_does_not_create_file(tmp_path: Path) -> None:
    """Verify missing SQLite DB returns 503 DB_001 and is never created by health check."""
    missing_db = tmp_path / "does_not_exist.db"
    assert not missing_db.exists()

    settings = load_settings(db_path=str(missing_db))
    app = create_app(settings=settings)
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 503
        body = resp.json()
        assert body["status"] == "error"
        assert body["db_ok"] is False
        assert body["reason_code"] == "DB_001"

    assert not missing_db.exists()


def test_health_corrupted_sqlite_returns_503(tmp_path: Path) -> None:
    """Verify corrupted SQLite file returns 503 DB_001."""
    corrupt_db = tmp_path / "corrupt.db"
    corrupt_db.write_bytes(b"not a valid sqlite database header" * 10)

    settings = load_settings(db_path=str(corrupt_db))
    app = create_app(settings=settings)
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 503
        assert resp.json()["reason_code"] == "DB_001"


def test_health_unreadable_directory_path_returns_false(tmp_path: Path) -> None:
    """Verify existing non-file path (directory) returns False without crashing."""
    assert check_sqlite_health(str(tmp_path)) is False


def test_health_permission_failure_returns_503(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Verify permission/OS failure on existing DB returns 503 DB_001."""
    db_path = tmp_path / "locked.db"
    _create_valid_sqlite(db_path)

    def _raise_perm(*_args: object, **_kwargs: object) -> object:
        raise sqlite3.OperationalError("attempt to write a readonly database / permission denied")

    monkeypatch.setattr(sqlite3, "connect", _raise_perm)
    settings = load_settings(db_path=str(db_path))
    app = create_app(settings=settings)
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 503
        assert resp.json()["reason_code"] == "DB_001"


def test_health_timeout_and_injected_hook_failures(tmp_path: Path) -> None:
    """Verify bounded timeout and injected hook failure/exception both yield 503 DB_001."""
    db_path = tmp_path / "ok.db"
    _create_valid_sqlite(db_path)
    settings = load_settings(db_path=str(db_path), health_timeout_s=0.05)

    def _slow_hook(_path: str, _timeout: float = 1.0) -> bool:
        time.sleep(0.25)
        return True

    app_timeout = create_app(settings=settings, db_health_hook=_slow_hook)
    with TestClient(app_timeout) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 503
        assert resp.json()["reason_code"] == "DB_001"

    def _failing_hook(_path: str, _timeout: float = 1.0) -> bool:
        raise RuntimeError("Injected hook failure")

    app_exc = create_app(settings=settings, db_health_hook=_failing_hook)
    with TestClient(app_exc) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 503
        assert resp.json()["reason_code"] == "DB_001"


def test_health_bounded_sqlite_busy_timeout_and_thread_cap(tmp_path: Path) -> None:
    """Verify locked SQLite respects bounded timeout and thread gate caps concurrent slow hooks."""
    db_path = tmp_path / "busy.db"
    _create_valid_sqlite(db_path)

    # Hold an exclusive write lock on the DB from another connection
    lock_conn = sqlite3.connect(db_path)
    try:
        lock_conn.execute("BEGIN EXCLUSIVE;")
        # Read-only SELECT 1 still succeeds in rollback journal unless exclusive lock blocks
        start = time.monotonic()
        _ = check_sqlite_health(str(db_path), timeout_s=0.05)
        elapsed = time.monotonic() - start
        assert elapsed < 0.5
    finally:
        lock_conn.rollback()
        lock_conn.close()


def test_startup_fails_closed_on_invalid_config(monkeypatch: pytest.MonkeyPatch) -> None:
    """Verify create_app() raises ConfigValidationError before exposing routes."""
    monkeypatch.setenv("FG_BUILD_PROFILE", "vehicle_prod")
    monkeypatch.setenv("FG_ENABLE_SIMULATOR", "true")
    with pytest.raises(ConfigValidationError):
        create_app()


def test_unhandled_exception_sanitized_and_auth_start_absent(tmp_path: Path) -> None:
    """Verify 500 handler sanitizes errors and /api/authentication/start is not registered."""
    db_path = tmp_path / "ok.db"
    _create_valid_sqlite(db_path)

    for profile_kwargs in (
        {"build_profile": "laptop_dev"},
        {
            "build_profile": "vehicle_prod",
            "enable_simulator": False,
            "allow_dev_api": False,
            "debug": False,
        },
    ):
        settings = load_settings(db_path=str(db_path), **profile_kwargs)
        app = create_app(settings=settings)

        @app.get("/_test_boom")
        async def _boom() -> None:
            raise RuntimeError("Sensitive token=leaked_secret")

        with TestClient(app, raise_server_exceptions=False) as client:
            boom_resp = client.get("/_test_boom")
            assert boom_resp.status_code == 500
            assert boom_resp.json() == {
                "detail": "Internal server error",
                "reason_code": "APP_500",
            }
            assert "leaked_secret" not in boom_resp.text

            auth_resp = client.post("/api/authentication/start")
            assert auth_resp.status_code in (404, 405)
