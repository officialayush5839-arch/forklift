"""Data contracts, errors, and Env A placeholder protector for database/ and MOD-REPO (PH-06)."""

from dataclasses import dataclass
from typing import Literal

from app.exceptions import ForkliftGuardError

OperatorStatus = Literal["Pending", "Active", "Inactive", "Removed"]
AuthResultType = Literal["AUTHORIZED", "DENIED", "ERROR", "EXPIRED"]
EventSeverity = Literal["INFO", "WARNING", "ERROR", "CRITICAL"]


class DatabaseError(ForkliftGuardError):
    """Typed database/repository error carrying canonical DB_001–DB_003 codes."""


@dataclass(slots=True)
class OperatorRecord:
    """Persisted operator record with permanent non-reusable operator_id."""

    operator_id: str
    display_name: str
    status: OperatorStatus
    consent_recorded: bool
    consent_timestamp: str | None
    consent_version: str | None
    consent_purpose: str | None
    created_at: str
    updated_at: str
    enrolled_at: str | None = None


@dataclass(slots=True)
class FaceTemplateRecord:
    """Persisted biometric template metadata and protected embedding bytes."""

    template_id: str
    operator_id: str
    operator_status: OperatorStatus
    embedding_bytes: bytes
    model_version: str
    preprocessing_version: str
    created_at: str


@dataclass(slots=True)
class SystemEventRecord:
    """Structured audit record stored in system_events."""

    event_id: str
    timestamp: str
    component: str
    severity: EventSeverity
    event_code: str
    details: str


@dataclass(slots=True)
class AuthEventRecord:
    """Structured authentication audit record stored in authentication_events."""

    event_id: str
    session_id: str
    timestamp: str
    operator_id: str | None
    result: AuthResultType
    reason_code: str
    similarity_score: float | None
    liveness_result: str | None
    track_id: str | None
    software_version: str


class EnvAPassthroughTemplateProtector:
    """Environment A placeholder protector (NOT encryption at rest; FG-DEC-026 OPEN)."""

    def protect(self, raw_bytes: bytes) -> bytes:
        if not isinstance(raw_bytes, (bytes, bytearray)) or len(raw_bytes) == 0:
            raise ValueError("Template bytes must be non-empty bytes")
        return bytes(raw_bytes)

    def unprotect(self, stored_bytes: bytes) -> bytes:
        if not isinstance(stored_bytes, (bytes, bytearray)) or len(stored_bytes) == 0:
            raise ValueError("Stored template bytes must be non-empty bytes")
        return bytes(stored_bytes)
