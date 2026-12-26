"""FastAPI application foundation, lifecycle, and /api/health endpoint (PH-02)."""

import sqlite3
import threading
from contextlib import asynccontextmanager
from pathlib import Path

import anyio
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import AppSettings, load_settings
from app.interfaces import DatabaseHealthHook
from app.logging import configure_logging, get_logger


def check_sqlite_health(db_path: str, timeout_s: float = 1.0) -> bool:
    """Perform a non-creating, read-only, bounded SQLite health check.

    Distinguishes a missing database (returns False without creating a file)
    from an existing unreadable/corrupted/locked database (returns False).
    """
    path = Path(db_path)
    if not path.is_file():
        return False

    conn: sqlite3.Connection | None = None
    try:
        resolved_uri = f"{path.resolve().as_uri()}?mode=ro"
        conn = sqlite3.connect(resolved_uri, uri=True, timeout=timeout_s)
        busy_ms = max(1, int(timeout_s * 1000))
        conn.execute(f"PRAGMA busy_timeout = {busy_ms};")
        row = conn.execute("SELECT 1;").fetchone()
        return row is not None and row[0] == 1
    except (sqlite3.Error, OSError, ValueError):
        return False
    finally:
        if conn is not None:
            try:
                conn.close()
            except sqlite3.Error:
                pass


def create_app(
    settings: AppSettings | None = None,
    db_health_hook: DatabaseHealthHook | None = None,
) -> FastAPI:
    """Create and validate the ForkliftGuard FastAPI application (fail-closed on bad config)."""
    resolved_settings = settings if settings is not None else load_settings()
    configure_logging(
        level=resolved_settings.log_level,
        software_version=resolved_settings.app_version,
    )
    logger = get_logger("MOD-APP", software_version=resolved_settings.app_version)
    health_hook: DatabaseHealthHook = db_health_hook or check_sqlite_health
    # Bound concurrent health-check worker threads so abandoned timed-out threads
    # cannot accumulate unboundedly under repeated /api/health requests.
    health_thread_gate = threading.Semaphore(2)

    @asynccontextmanager
    async def lifespan(_app: FastAPI):
        logger.info(
            "Application startup initialized",
            extra={
                "event_type": "SystemEvent",
                "build_profile": resolved_settings.build_profile,
            },
        )
        yield
        logger.info(
            "Application shutdown complete",
            extra={"event_type": "SystemEvent"},
        )

    app = FastAPI(
        title="ForkliftGuard API",
        version=resolved_settings.app_version,
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings

    @app.exception_handler(Exception)
    async def _unhandled_exception_handler(_request: Request, exc: Exception) -> JSONResponse:
        logger.error(
            "Unhandled application exception",
            exc_info=exc,
            extra={"event_type": "SystemEvent", "reason_code": "APP_500"},
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "reason_code": "APP_500"},
        )

    @app.get("/api/health")
    async def get_health() -> JSONResponse:
        db_ok = False
        acquired = health_thread_gate.acquire(blocking=False)
        if not acquired:
            logger.warning(
                "Database health check rejected due to in-flight timeout",
                extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
            )
            return JSONResponse(
                status_code=503,
                content={
                    "status": "error",
                    "db_ok": False,
                    "version": resolved_settings.app_version,
                    "reason_code": "DB_001",
                },
            )

        def _guarded_health_hook(db_path: str, timeout_s: float) -> bool:
            try:
                return health_hook(db_path, timeout_s)
            finally:
                health_thread_gate.release()

        try:
            # Note: abandon_on_cancel=True cancels the awaiting coroutine at
            # timeout_s without forcibly killing the OS thread; SQLite's own
            # timeout/PRAGMA busy_timeout bounds the underlying thread, and
            # health_thread_gate prevents unbounded thread accumulation.
            with anyio.fail_after(resolved_settings.health_timeout_s):
                db_ok = await anyio.to_thread.run_sync(
                    _guarded_health_hook,
                    resolved_settings.db_path,
                    resolved_settings.health_timeout_s,
                    abandon_on_cancel=True,
                )
        except TimeoutError:
            logger.error(
                "Database health check timed out",
                extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
            )
            db_ok = False
        except Exception as exc:
            logger.error(
                "Database health check failed",
                exc_info=exc,
                extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
            )
            db_ok = False

        if db_ok:
            return JSONResponse(
                status_code=200,
                content={
                    "status": "ok",
                    "db_ok": True,
                    "version": resolved_settings.app_version,
                },
            )
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "db_ok": False,
                "version": resolved_settings.app_version,
                "reason_code": "DB_001",
            },
        )

    return app
