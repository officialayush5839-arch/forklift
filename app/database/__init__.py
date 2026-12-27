"""PH-06 SQLite WAL persistence and MOD-REPO package."""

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
from app.database.db import MIGRATIONS, SUPPORTED_SCHEMA_VERSION, SQLiteDatabase
from app.database.repositories import EventRepo, OperatorRepo, TemplateRepo

__all__ = [
    "AuthEventRecord",
    "AuthResultType",
    "DatabaseError",
    "EnvAPassthroughTemplateProtector",
    "EventRepo",
    "EventSeverity",
    "FaceTemplateRecord",
    "MIGRATIONS",
    "OperatorRecord",
    "OperatorRepo",
    "OperatorStatus",
    "SUPPORTED_SCHEMA_VERSION",
    "SQLiteDatabase",
    "SystemEventRecord",
    "TemplateRepo",
]
