"""PH-06 SQLite WAL, pragmas, migrations, concurrency, and recovery tests (TEST-UNIT-DB-01)."""

import sqlite3
import threading
from pathlib import Path

import pytest

from app.database import MIGRATIONS, DatabaseError, SQLiteDatabase
from app.main import check_sqlite_health


def test_schema_pragmas_and_health_compatibility(tmp_path: Path) -> None:
    """Verify DB-level WAL, per-conn FULL/FK/busy_timeout, 6 tables, and check_sqlite_health."""
    db_file = tmp_path / "fg_test.db"
    db = SQLiteDatabase(str(db_file), busy_timeout_ms=3000)
    db.initialize()
    assert db.is_initialized is True

    with db.read_connection() as conn:
        tables = {
            r[0]
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall()
        }
        assert {
            "operators",
            "face_templates",
            "authentication_events",
            "system_events",
            "admin_users",
            "schema_migrations",
        }.issubset(tables)
        assert str(conn.execute("PRAGMA journal_mode;").fetchone()[0]).lower() == "wal"
        assert int(conn.execute("PRAGMA synchronous;").fetchone()[0]) == 2
        assert int(conn.execute("PRAGMA foreign_keys;").fetchone()[0]) == 1
        assert int(conn.execute("PRAGMA busy_timeout;").fetchone()[0]) == 3000

    assert check_sqlite_health(str(db_file), timeout_s=1.0) is True
    assert db.close() is True
    assert db.is_initialized is False


def test_concurrent_initialization_and_idempotency(tmp_path: Path) -> None:
    """Verify concurrent threads calling initialize() succeed idempotently."""
    db_file = tmp_path / "concurrent.db"
    db = SQLiteDatabase(str(db_file), busy_timeout_ms=5000)
    errors: list[Exception] = []

    def _worker() -> None:
        try:
            db.initialize()
        except Exception as exc:  # pragma: no cover
            errors.append(exc)

    threads = [threading.Thread(target=_worker) for _ in range(6)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == []
    with db.read_connection() as conn:
        versions = [
            int(r[0]) for r in conn.execute("SELECT version FROM schema_migrations;").fetchall()
        ]
        assert versions == [1]
    db.close()


def test_migration_interruption_recovery_and_unsupported_version(tmp_path: Path) -> None:
    """Verify failed migration rolls back atomically and recovers; future version -> DB_002."""
    db_file = tmp_path / "mig.db"
    broken_migs = [
        MIGRATIONS[0],
        (2, ["CREATE TABLE good_tmp (id INTEGER PRIMARY KEY);", "INVALID SQL SYNTAX HERE;"]),
    ]
    db_broken = SQLiteDatabase(str(db_file), migrations=broken_migs)
    with pytest.raises(DatabaseError) as exc_mig:
        db_broken.initialize()
    assert exc_mig.value.reason_code == "DB_001"

    # Next clean initialization recovers cleanly without resetting DB
    repaired_migs = [
        MIGRATIONS[0],
        (2, ["CREATE TABLE good_tmp (id INTEGER PRIMARY KEY);"]),
    ]
    db_ok = SQLiteDatabase(str(db_file), migrations=repaired_migs)
    db_ok.initialize()
    with db_ok.read_connection() as conn:
        versions = [
            int(r[0]) for r in conn.execute("SELECT version FROM schema_migrations;").fetchall()
        ]
        assert versions == [1, 2]
    db_ok.close()

    # Opening a schema v2 DB with code supporting only v1 fails closed with DB_002
    db_old = SQLiteDatabase(str(db_file))
    with pytest.raises(DatabaseError) as exc_ver:
        db_old.initialize()
    assert exc_ver.value.reason_code == "DB_002"


def test_corrupted_db_fails_closed_and_is_never_recreated(tmp_path: Path) -> None:
    """Verify corrupted DB raises DB_002 and is NOT overwritten or recreated."""
    db_file = tmp_path / "corrupt.db"
    raw_corrupt = b"not-a-valid-sqlite-database-file" * 10
    db_file.write_bytes(raw_corrupt)

    db = SQLiteDatabase(str(db_file))
    with pytest.raises(DatabaseError) as exc_info:
        db.initialize()
    assert exc_info.value.reason_code == "DB_002"
    assert db_file.read_bytes() == raw_corrupt


def test_nested_savepoint_and_write_lock_timeout(tmp_path: Path) -> None:
    """Verify nested SAVEPOINT rollback does not commit outer tx, and lock contention -> DB_001."""
    db_file = tmp_path / "tx.db"
    db = SQLiteDatabase(str(db_file), busy_timeout_ms=100)
    db.initialize()

    with db.transaction() as conn:
        conn.execute("""
            INSERT INTO system_events
                (event_id, timestamp, component, severity, event_code, details)
            VALUES ('e1', '2026-01-01T00:00:00Z', 'MOD-REPO', 'INFO', 'OUTER', 'ok');
            """)
        with pytest.raises(RuntimeError):
            with db.transaction() as inner:
                inner.execute("""
                    INSERT INTO system_events
                        (event_id, timestamp, component, severity, event_code, details)
                    VALUES ('e2', '2026-01-01T00:00:00Z', 'MOD-REPO', 'INFO', 'INNER', 'fail');
                    """)
                raise RuntimeError("inner abort")
        # Outer transaction still uncommitted and intact; e2 rolled back
        count_e1 = conn.execute(
            "SELECT COUNT(*) FROM system_events WHERE event_id='e1';"
        ).fetchone()[0]
        count_e2 = conn.execute(
            "SELECT COUNT(*) FROM system_events WHERE event_id='e2';"
        ).fetchone()[0]
        assert count_e1 == 1 and count_e2 == 0

    # Competing external write lock triggers DB_001 and busy checkpoint returns False
    ext = sqlite3.connect(str(db_file), timeout=0.05, isolation_level=None)
    ext.execute("BEGIN IMMEDIATE;")
    try:
        with pytest.raises(DatabaseError) as exc_lock:
            with db.transaction():
                pass
        assert exc_lock.value.reason_code == "DB_001"
    finally:
        ext.execute("ROLLBACK;")
        ext.close()

    with db.transaction():
        assert db.checkpoint_wal() is False
    assert db.close() is True
