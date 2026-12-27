"""SQLite WAL database engine, ordered atomic migrations, and transaction manager (PH-06)."""

from __future__ import annotations

import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from app.config import AppSettings
from app.database.contracts import DatabaseError
from app.logging import get_logger

SUPPORTED_SCHEMA_VERSION = 1

MIGRATIONS: list[tuple[int, list[str]]] = [
    (
        1,
        [
            """
            CREATE TABLE IF NOT EXISTS operators (
                operator_id TEXT PRIMARY KEY,
                display_name TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('Pending','Active','Inactive','Removed')),
                consent_recorded INTEGER NOT NULL DEFAULT 0,
                consent_timestamp TEXT NULL,
                consent_version TEXT NULL,
                consent_purpose TEXT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                enrolled_at TEXT NULL
            )
            """,
            "CREATE INDEX IF NOT EXISTS idx_operators_status ON operators(status)",
            """
            CREATE TABLE IF NOT EXISTS face_templates (
                template_id TEXT PRIMARY KEY,
                operator_id TEXT NOT NULL,
                embedding BLOB NOT NULL,
                model_version TEXT NOT NULL,
                preprocessing_version TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (operator_id) REFERENCES operators(operator_id) ON DELETE RESTRICT
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_face_templates_op_ver
            ON face_templates(operator_id, model_version)
            """,
            """
            CREATE TABLE IF NOT EXISTS authentication_events (
                event_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                operator_id TEXT NULL,
                result TEXT NOT NULL CHECK(result IN ('AUTHORIZED','DENIED','ERROR','EXPIRED')),
                reason_code TEXT NOT NULL,
                similarity_score REAL NULL,
                liveness_result TEXT NULL,
                track_id TEXT NULL,
                software_version TEXT NOT NULL
            )
            """,
            "CREATE INDEX IF NOT EXISTS idx_auth_events_ts ON authentication_events(timestamp)",
            "CREATE INDEX IF NOT EXISTS idx_auth_events_sess ON authentication_events(session_id)",
            "CREATE INDEX IF NOT EXISTS idx_auth_events_op ON authentication_events(operator_id)",
            """
            CREATE TABLE IF NOT EXISTS system_events (
                event_id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                component TEXT NOT NULL,
                severity TEXT NOT NULL CHECK(severity IN ('INFO','WARNING','ERROR','CRITICAL')),
                event_code TEXT NOT NULL,
                details TEXT NOT NULL
            )
            """,
            "CREATE INDEX IF NOT EXISTS idx_sys_events_ts ON system_events(timestamp)",
            "CREATE INDEX IF NOT EXISTS idx_sys_events_comp ON system_events(component)",
            """
            CREATE TABLE IF NOT EXISTS admin_users (
                admin_id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version INTEGER PRIMARY KEY,
                applied_at TEXT NOT NULL
            )
            """,
        ],
    )
]


class SQLiteDatabase:
    """Thread-safe SQLite WAL manager with atomic migrations and SAVEPOINT support."""

    def __init__(
        self,
        db_path: str,
        busy_timeout_ms: int = 5000,
        migrations: list[tuple[int, list[str]]] | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        if not db_path or not db_path.strip():
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database path invalid",
                detail="db_path must not be blank",
            )
        if busy_timeout_ms <= 0:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database timeout invalid",
                detail="busy_timeout_ms must be > 0",
            )
        self._db_path = Path(db_path.strip())
        self._busy_timeout_ms = busy_timeout_ms
        self._migrations = migrations if migrations is not None else MIGRATIONS
        self._max_supported_version = (
            max((ver for ver, _ in self._migrations), default=0)
            if migrations is not None
            else SUPPORTED_SCHEMA_VERSION
        )
        # Instance-lifetime RLock protecting initialize() and close()
        self._lifecycle_lock = threading.RLock()
        self._local = threading.local()
        self._active_tx_lock = threading.Lock()
        self._active_tx_count = 0
        self._initialized = False
        self._logger = get_logger("MOD-REPO", software_version=software_version)

    @classmethod
    def from_settings(cls, settings: AppSettings) -> SQLiteDatabase:
        return cls(
            db_path=settings.db_path,
            busy_timeout_ms=settings.db_busy_timeout_ms,
            software_version=settings.app_version,
        )

    @property
    def db_path(self) -> Path:
        return self._db_path

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    def _open_connection(self) -> sqlite3.Connection:
        try:
            conn = sqlite3.connect(
                str(self._db_path),
                timeout=self._busy_timeout_ms / 1000.0,
                isolation_level=None,
                check_same_thread=False,
            )
            conn.row_factory = sqlite3.Row
            self._configure_connection_pragmas(conn)
            return conn
        except DatabaseError:
            raise
        except sqlite3.DatabaseError as exc:
            raise self._classify_sqlite_error(exc, "Failed to open SQLite connection") from exc

    def _configure_connection_pragmas(self, conn: sqlite3.Connection) -> None:
        conn.execute(f"PRAGMA busy_timeout = {int(self._busy_timeout_ms)};")
        busy_val = conn.execute("PRAGMA busy_timeout;").fetchone()[0]
        if int(busy_val) != int(self._busy_timeout_ms):
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database pragma verification failed",
                detail=f"Expected busy_timeout={self._busy_timeout_ms}, got {busy_val}",
            )

        conn.execute("PRAGMA synchronous = FULL;")
        sync_val = conn.execute("PRAGMA synchronous;").fetchone()[0]
        # SQLite synchronous=FULL corresponds to integer 2
        if int(sync_val) != 2:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database pragma verification failed",
                detail=f"Expected synchronous=FULL (2), got {sync_val}",
            )

        conn.execute("PRAGMA foreign_keys = ON;")
        fk_val = conn.execute("PRAGMA foreign_keys;").fetchone()[0]
        if int(fk_val) != 1:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database pragma verification failed",
                detail=f"Expected foreign_keys=ON (1), got {fk_val}",
            )

    def _classify_sqlite_error(self, exc: sqlite3.Error, context: str) -> DatabaseError:
        msg = str(exc).lower()
        if any(
            tok in msg
            for tok in ("malformed", "not a database", "corrupt", "file is not a database")
        ):
            return DatabaseError(
                reason_code="DB_002",
                user_message="Database integrity error",
                detail=f"{context}: {exc}",
            )
        if isinstance(exc, sqlite3.OperationalError) and ("locked" in msg or "busy" in msg):
            return DatabaseError(
                reason_code="DB_001",
                user_message="Database temporarily locked",
                detail=f"{context}: {exc}",
            )
        return DatabaseError(
            reason_code="DB_001",
            user_message="Database operation failed",
            detail=f"{context}: {exc}",
        )

    def initialize(self) -> None:
        """Initialize WAL mode (DB-level), verify integrity_check, and run atomic migrations."""
        with self._lifecycle_lock:
            self._db_path.parent.mkdir(parents=True, exist_ok=True)
            conn = self._open_connection()
            try:
                # 1. Verify integrity before any mutation; never recreate corrupted DB
                row = conn.execute("PRAGMA integrity_check;").fetchone()
                integrity = str(row[0]).lower() if row else ""
                if integrity != "ok":
                    raise DatabaseError(
                        reason_code="DB_002",
                        user_message="Database integrity check failed",
                        detail=f"PRAGMA integrity_check returned: {integrity}",
                    )

                # 2. Database-level WAL setting configured and verified at initialization
                wal_row = conn.execute("PRAGMA journal_mode = WAL;").fetchone()
                wal_mode = str(wal_row[0]).lower() if wal_row else ""
                if wal_mode != "wal":
                    raise DatabaseError(
                        reason_code="DB_001",
                        user_message="Database WAL mode initialization failed",
                        detail=f"Expected journal_mode=wal, got {wal_mode}",
                    )

                # 3. Inspect existing schema_migrations if present
                applied_versions: set[int] = set()
                has_mig_table = conn.execute(
                    "SELECT name FROM sqlite_master "
                    "WHERE type='table' AND name='schema_migrations';"
                ).fetchone()
                if has_mig_table is not None:
                    rows = conn.execute("SELECT version FROM schema_migrations;").fetchall()
                    applied_versions = {int(r[0]) for r in rows}
                    if applied_versions and max(applied_versions) > self._max_supported_version:
                        raise DatabaseError(
                            reason_code="DB_002",
                            user_message="Unsupported database schema version",
                            detail=(
                                f"Found schema version {max(applied_versions)} > "
                                f"supported {self._max_supported_version}"
                            ),
                        )

                # 4. Execute each pending migration atomically inside BEGIN IMMEDIATE ... COMMIT
                now_iso = datetime.now(timezone.utc).isoformat()
                for version, statements in sorted(self._migrations, key=lambda x: x[0]):
                    if version in applied_versions:
                        continue
                    conn.execute("BEGIN IMMEDIATE;")
                    try:
                        for stmt in statements:
                            conn.execute(stmt)
                        conn.execute(
                            "INSERT INTO schema_migrations(version, applied_at) VALUES (?, ?);",
                            (version, now_iso),
                        )
                        conn.execute("COMMIT;")
                    except Exception:
                        try:
                            conn.execute("ROLLBACK;")
                        except sqlite3.Error:
                            pass
                        raise

                self._initialized = True
            except DatabaseError:
                raise
            except sqlite3.Error as exc:
                raise self._classify_sqlite_error(exc, "Database initialization failed") from exc
            finally:
                conn.close()

    @contextmanager
    def read_connection(self) -> Iterator[sqlite3.Connection]:
        """Provide a thread-safe connection (reusing active tx connection if inside transaction)."""
        if not self._initialized:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database not initialized",
                detail="Call initialize() before accessing database",
            )
        active_conn: sqlite3.Connection | None = getattr(self._local, "tx_conn", None)
        if active_conn is not None:
            yield active_conn
            return

        conn = self._open_connection()
        try:
            yield conn
        except sqlite3.Error as exc:
            raise self._classify_sqlite_error(exc, "Database read failed") from exc
        finally:
            conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Atomic write transaction with BEGIN IMMEDIATE and SAVEPOINT nesting."""
        if not self._initialized:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Database not initialized",
                detail="Call initialize() before starting transaction",
            )

        depth = int(getattr(self._local, "tx_depth", 0))
        if depth == 0:
            conn = self._open_connection()
            try:
                conn.execute("BEGIN IMMEDIATE;")
            except sqlite3.Error as exc:
                conn.close()
                raise self._classify_sqlite_error(exc, "Failed to acquire write lock") from exc

            self._local.tx_conn = conn
            self._local.tx_depth = 1
            with self._active_tx_lock:
                self._active_tx_count += 1
            try:
                yield conn
                conn.execute("COMMIT;")
            except DatabaseError:
                try:
                    conn.execute("ROLLBACK;")
                except sqlite3.Error:
                    pass
                raise
            except sqlite3.Error as exc:
                try:
                    conn.execute("ROLLBACK;")
                except sqlite3.Error:
                    pass
                raise self._classify_sqlite_error(exc, "Transaction failed") from exc
            except Exception:
                try:
                    conn.execute("ROLLBACK;")
                except sqlite3.Error:
                    pass
                raise
            finally:
                self._local.tx_conn = None
                self._local.tx_depth = 0
                with self._active_tx_lock:
                    self._active_tx_count -= 1
                conn.close()
            return

        # Nested transaction on same thread -> SAVEPOINT (never commits outer tx early)
        conn = getattr(self._local, "tx_conn", None)
        if conn is None:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Invalid transaction state",
                detail="Missing active transaction connection for nested savepoint",
            )
        sp_name = f"sp_{depth}"
        next_depth = depth + 1
        self._local.tx_depth = next_depth
        try:
            conn.execute(f"SAVEPOINT {sp_name};")
            yield conn
            conn.execute(f"RELEASE SAVEPOINT {sp_name};")
        except DatabaseError:
            try:
                conn.execute(f"ROLLBACK TO SAVEPOINT {sp_name};")
                conn.execute(f"RELEASE SAVEPOINT {sp_name};")
            except sqlite3.Error:
                pass
            raise
        except sqlite3.Error as exc:
            try:
                conn.execute(f"ROLLBACK TO SAVEPOINT {sp_name};")
                conn.execute(f"RELEASE SAVEPOINT {sp_name};")
            except sqlite3.Error:
                pass
            raise self._classify_sqlite_error(exc, "Nested savepoint failed") from exc
        except Exception:
            try:
                conn.execute(f"ROLLBACK TO SAVEPOINT {sp_name};")
                conn.execute(f"RELEASE SAVEPOINT {sp_name};")
            except sqlite3.Error:
                pass
            raise
        finally:
            self._local.tx_depth = depth

    def checkpoint_wal(self) -> bool:
        """Run wal_checkpoint(TRUNCATE) only when no transactions are active; False if busy."""
        with self._lifecycle_lock:
            if not self._initialized:
                return False
            with self._active_tx_lock:
                if self._active_tx_count > 0:
                    self._logger.warning(
                        "WAL checkpoint skipped: active transactions present",
                        extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
                    )
                    return False
            conn = self._open_connection()
            try:
                row = conn.execute("PRAGMA wal_checkpoint(TRUNCATE);").fetchone()
                busy = int(row[0]) if row else 1
                if busy != 0:
                    self._logger.warning(
                        "WAL checkpoint reported busy",
                        extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
                    )
                    return False
                return True
            except sqlite3.Error as exc:
                self._logger.warning(
                    "WAL checkpoint failed",
                    exc_info=exc,
                    extra={"event_type": "SystemEvent", "reason_code": "DB_001"},
                )
                return False
            finally:
                conn.close()

    def close(self) -> bool:
        """Safely checkpoint WAL when idle and mark database closed. Returns checkpoint status."""
        with self._lifecycle_lock:
            if not self._initialized:
                return True
            checkpointed = self.checkpoint_wal()
            self._initialized = False
            return checkpointed
