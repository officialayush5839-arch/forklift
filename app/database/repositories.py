"""Repository implementations (MOD-REPO) for operators, templates, and audit events (PH-06)."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import datetime, timezone

from app.database.contracts import (
    AuthEventRecord,
    AuthResultType,
    DatabaseError,
    EnvAPassthroughTemplateProtector,
    EventSeverity,
    FaceTemplateRecord,
    OperatorRecord,
    OperatorStatus,
    SystemEventRecord,
)
from app.database.db import SQLiteDatabase
from app.interfaces import TemplateProtectorProtocol


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class OperatorRepo:
    """CRUD and lifecycle repository for permanent, non-reusable operators."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    @staticmethod
    def _row_to_operator(row: sqlite3.Row) -> OperatorRecord:
        return OperatorRecord(
            operator_id=str(row["operator_id"]),
            display_name=str(row["display_name"]),
            status=row["status"],
            consent_recorded=bool(row["consent_recorded"]),
            consent_timestamp=row["consent_timestamp"],
            consent_version=row["consent_version"],
            consent_purpose=row["consent_purpose"],
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
            enrolled_at=row["enrolled_at"],
        )

    def create_operator(
        self,
        display_name: str,
        consent_recorded: bool = False,
        consent_version: str | None = None,
        consent_purpose: str | None = None,
        consent_timestamp: str | None = None,
        operator_id: str | None = None,
    ) -> OperatorRecord:
        if not display_name or not display_name.strip():
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Invalid operator display name",
                detail="display_name must not be blank",
            )
        op_id = operator_id.strip() if operator_id else f"OP-{uuid.uuid4().hex[:12]}"
        now = _utc_now()
        c_ts = consent_timestamp or (now if consent_recorded else None)
        with self._db.transaction() as conn:
            existing = conn.execute(
                "SELECT operator_id FROM operators WHERE operator_id = ?;",
                (op_id,),
            ).fetchone()
            if existing is not None:
                raise DatabaseError(
                    reason_code="DB_001",
                    user_message="Operator ID already exists and cannot be reused",
                    detail=f"Duplicate operator_id: {op_id}",
                )
            conn.execute(
                """
                INSERT INTO operators (
                    operator_id, display_name, status, consent_recorded,
                    consent_timestamp, consent_version, consent_purpose,
                    created_at, updated_at, enrolled_at
                ) VALUES (?, ?, 'Pending', ?, ?, ?, ?, ?, ?, NULL);
                """,
                (
                    op_id,
                    display_name.strip(),
                    1 if consent_recorded else 0,
                    c_ts,
                    consent_version,
                    consent_purpose,
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (op_id,)
            ).fetchone()
        return self._row_to_operator(row)

    def get_operator(self, operator_id: str) -> OperatorRecord:
        with self._db.read_connection() as conn:
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
        if row is None:
            raise DatabaseError(
                reason_code="DB_003",
                user_message="Operator not found",
                detail=f"No operator with id {operator_id}",
            )
        return self._row_to_operator(row)

    def list_operators(self, status: OperatorStatus | None = None) -> list[OperatorRecord]:
        with self._db.read_connection() as conn:
            if status is None:
                rows = conn.execute("SELECT * FROM operators ORDER BY created_at ASC;").fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM operators WHERE status = ? ORDER BY created_at ASC;",
                    (status,),
                ).fetchall()
        return [self._row_to_operator(r) for r in rows]

    def update_status(
        self,
        operator_id: str,
        new_status: OperatorStatus,
        enrolled_at: str | None = None,
    ) -> OperatorRecord:
        now = _utc_now()
        with self._db.transaction() as conn:
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
            if row is None:
                raise DatabaseError(
                    reason_code="DB_003",
                    user_message="Operator not found",
                    detail=f"No operator with id {operator_id}",
                )
            current = str(row["status"])
            if current == "Removed" and new_status != "Removed":
                raise DatabaseError(
                    reason_code="DB_001",
                    user_message="Removed operator cannot be reactivated",
                    detail=f"Operator {operator_id} is permanently Removed",
                )
            effective_enrolled_at = enrolled_at if enrolled_at is not None else row["enrolled_at"]
            conn.execute(
                """
                UPDATE operators
                SET status = ?, updated_at = ?, enrolled_at = ?
                WHERE operator_id = ?;
                """,
                (new_status, now, effective_enrolled_at, operator_id),
            )
            updated = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
        return self._row_to_operator(updated)

    def set_consent_withdrawn(
        self, operator_id: str, purge_templates: bool = False
    ) -> tuple[OperatorRecord, int]:
        """Withdraw consent atomically; optionally purge templates when explicitly requested."""
        now = _utc_now()
        with self._db.transaction() as conn:
            row = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
            if row is None:
                raise DatabaseError(
                    reason_code="DB_003",
                    user_message="Operator not found",
                    detail=f"No operator with id {operator_id}",
                )
            deleted = 0
            if purge_templates:
                cur = conn.execute(
                    "DELETE FROM face_templates WHERE operator_id = ?;", (operator_id,)
                )
                deleted = int(cur.rowcount)

            next_status = "Removed" if row["status"] == "Removed" else "Inactive"
            conn.execute(
                """
                UPDATE operators
                SET consent_recorded = 0, status = ?, updated_at = ?
                WHERE operator_id = ?;
                """,
                (next_status, now, operator_id),
            )
            updated = conn.execute(
                "SELECT * FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
        return self._row_to_operator(updated), deleted

    def delete_templates_and_mark_removed(self, operator_id: str) -> int:
        """Atomically purge face_templates and mark operator Removed (idempotent)."""
        now = _utc_now()
        with self._db.transaction() as conn:
            row = conn.execute(
                "SELECT status FROM operators WHERE operator_id = ?;", (operator_id,)
            ).fetchone()
            if row is None:
                raise DatabaseError(
                    reason_code="DB_003",
                    user_message="Operator not found",
                    detail=f"No operator with id {operator_id}",
                )
            cur = conn.execute("DELETE FROM face_templates WHERE operator_id = ?;", (operator_id,))
            deleted_count = int(cur.rowcount)
            conn.execute(
                "UPDATE operators SET status = 'Removed', updated_at = ? WHERE operator_id = ?;",
                (now, operator_id),
            )
        return deleted_count


class TemplateRepo:
    """Repository for biometric templates using fail-closed TemplateProtectorProtocol."""

    def __init__(
        self,
        db: SQLiteDatabase,
        protector: TemplateProtectorProtocol | None = None,
    ) -> None:
        self._db = db
        self._protector: TemplateProtectorProtocol = protector or EnvAPassthroughTemplateProtector()

    def _protect(self, raw_bytes: bytes) -> bytes:
        try:
            protected = self._protector.protect(raw_bytes)
        except Exception as exc:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Template protection failed",
                detail="TemplateProtector.protect raised an exception",
            ) from exc
        if not isinstance(protected, (bytes, bytearray)) or len(protected) == 0:
            raise DatabaseError(
                reason_code="DB_001",
                user_message="Template protection failed",
                detail="TemplateProtector.protect returned empty or invalid bytes",
            )
        return bytes(protected)

    def _unprotect(self, stored_bytes: bytes) -> bytes:
        try:
            raw = self._protector.unprotect(stored_bytes)
        except Exception as exc:
            raise DatabaseError(
                reason_code="DB_002",
                user_message="Template unprotection failed",
                detail="TemplateProtector.unprotect raised an exception",
            ) from exc
        if not isinstance(raw, (bytes, bytearray)) or len(raw) == 0:
            raise DatabaseError(
                reason_code="DB_002",
                user_message="Template unprotection failed",
                detail="TemplateProtector.unprotect returned empty or invalid bytes",
            )
        return bytes(raw)

    def add_templates(
        self,
        operator_id: str,
        embeddings_bytes: list[bytes],
        model_version: str,
        preprocessing_version: str,
    ) -> list[str]:
        now = _utc_now()
        ids: list[str] = []
        with self._db.transaction() as conn:
            for raw in embeddings_bytes:
                tid = f"TPL-{uuid.uuid4().hex[:12]}"
                protected = self._protect(raw)
                conn.execute(
                    """
                    INSERT INTO face_templates (
                        template_id, operator_id, embedding,
                        model_version, preprocessing_version, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (tid, operator_id, protected, model_version, preprocessing_version, now),
                )
                ids.append(tid)
        return ids

    def replace_templates_for_operator(
        self,
        operator_id: str,
        embeddings_bytes: list[bytes],
        model_version: str,
        preprocessing_version: str,
    ) -> list[str]:
        """Atomically delete prior templates and insert replacement templates."""
        with self._db.transaction() as conn:
            conn.execute("DELETE FROM face_templates WHERE operator_id = ?;", (operator_id,))
            return self.add_templates(
                operator_id=operator_id,
                embeddings_bytes=embeddings_bytes,
                model_version=model_version,
                preprocessing_version=preprocessing_version,
            )

    def get_templates_for_operator(self, operator_id: str) -> list[FaceTemplateRecord]:
        with self._db.read_connection() as conn:
            rows = conn.execute(
                """
                SELECT ft.*, o.status AS operator_status
                FROM face_templates ft
                JOIN operators o ON o.operator_id = ft.operator_id
                WHERE ft.operator_id = ?
                ORDER BY ft.created_at ASC;
                """,
                (operator_id,),
            ).fetchall()
        return [
            FaceTemplateRecord(
                template_id=str(r["template_id"]),
                operator_id=str(r["operator_id"]),
                operator_status=r["operator_status"],
                embedding_bytes=self._unprotect(bytes(r["embedding"])),
                model_version=str(r["model_version"]),
                preprocessing_version=str(r["preprocessing_version"]),
                created_at=str(r["created_at"]),
            )
            for r in rows
        ]

    def get_all_enrolled_templates(
        self,
        model_version: str,
        preprocessing_version: str,
    ) -> list[FaceTemplateRecord]:
        """Retrieve ALL Active and Inactive templates matching model & preprocessing versions."""
        with self._db.read_connection() as conn:
            rows = conn.execute(
                """
                SELECT ft.*, o.status AS operator_status
                FROM face_templates ft
                JOIN operators o ON o.operator_id = ft.operator_id
                WHERE o.status IN ('Active', 'Inactive')
                  AND ft.model_version = ?
                  AND ft.preprocessing_version = ?
                ORDER BY ft.operator_id ASC, ft.created_at ASC;
                """,
                (model_version, preprocessing_version),
            ).fetchall()
        return [
            FaceTemplateRecord(
                template_id=str(r["template_id"]),
                operator_id=str(r["operator_id"]),
                operator_status=r["operator_status"],
                embedding_bytes=self._unprotect(bytes(r["embedding"])),
                model_version=str(r["model_version"]),
                preprocessing_version=str(r["preprocessing_version"]),
                created_at=str(r["created_at"]),
            )
            for r in rows
        ]

    def count_mismatched_templates(
        self,
        model_version: str,
        preprocessing_version: str,
    ) -> int:
        """Count Active/Inactive templates requiring re-enrollment due to version mismatch."""
        with self._db.read_connection() as conn:
            row = conn.execute(
                """
                SELECT COUNT(*)
                FROM face_templates ft
                JOIN operators o ON o.operator_id = ft.operator_id
                WHERE o.status IN ('Active', 'Inactive')
                  AND (ft.model_version != ? OR ft.preprocessing_version != ?);
                """,
                (model_version, preprocessing_version),
            ).fetchone()
        return int(row[0]) if row else 0


class EventRepo:
    """Append-only audit repository for SystemEvents and AuthenticationEvents."""

    def __init__(self, db: SQLiteDatabase) -> None:
        self._db = db

    def log_system_event(
        self,
        component: str,
        severity: EventSeverity,
        event_code: str,
        details: str,
    ) -> SystemEventRecord:
        eid = f"SYS-{uuid.uuid4().hex[:12]}"
        ts = _utc_now()
        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO system_events (
                    event_id, timestamp, component, severity, event_code, details
                ) VALUES (?, ?, ?, ?, ?, ?);
                """,
                (eid, ts, component, severity, event_code, details),
            )
        return SystemEventRecord(eid, ts, component, severity, event_code, details)

    def log_auth_event(
        self,
        session_id: str,
        operator_id: str | None,
        result: AuthResultType,
        reason_code: str,
        software_version: str,
        similarity_score: float | None = None,
        liveness_result: str | None = None,
        track_id: str | None = None,
    ) -> AuthEventRecord:
        eid = f"AUT-{uuid.uuid4().hex[:12]}"
        ts = _utc_now()
        with self._db.transaction() as conn:
            conn.execute(
                """
                INSERT INTO authentication_events (
                    event_id, session_id, timestamp, operator_id, result,
                    reason_code, similarity_score, liveness_result, track_id, software_version
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    eid,
                    session_id,
                    ts,
                    operator_id,
                    result,
                    reason_code,
                    similarity_score,
                    liveness_result,
                    track_id,
                    software_version,
                ),
            )
        return AuthEventRecord(
            eid,
            session_id,
            ts,
            operator_id,
            result,
            reason_code,
            similarity_score,
            liveness_result,
            track_id,
            software_version,
        )

    def list_system_events(self, limit: int = 100) -> list[SystemEventRecord]:
        with self._db.read_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM system_events ORDER BY timestamp DESC LIMIT ?;",
                (limit,),
            ).fetchall()
        return [
            SystemEventRecord(
                event_id=str(r["event_id"]),
                timestamp=str(r["timestamp"]),
                component=str(r["component"]),
                severity=r["severity"],
                event_code=str(r["event_code"]),
                details=str(r["details"]),
            )
            for r in rows
        ]
