"""Module interface protocols for ForkliftGuard (prevents circular imports across phases)."""

from typing import TYPE_CHECKING, Any, Protocol, runtime_checkable

if TYPE_CHECKING:
    import numpy as np

    from app.vision.alignment.contracts import AlignedFace


@runtime_checkable
class DatabaseHealthHook(Protocol):
    """Synchronous database health-check contract.

    Executed off the FastAPI event loop via ``anyio.to_thread.run_sync`` with a
    bounded ``anyio.fail_after(timeout_s)`` guard. Note: ``anyio.fail_after``
    cancels the awaiting coroutine on timeout, so implementations MUST also
    bound their own underlying I/O (e.g., SQLite ``timeout`` and
    ``PRAGMA busy_timeout``) and release resources in a ``finally`` block.
    """

    def __call__(self, db_path: str, timeout_s: float = 1.0) -> bool:
        """Return True if the database is readable/healthy, False otherwise."""
        ...


@runtime_checkable
class LoggerProtocol(Protocol):
    """Minimal structured logger protocol for MOD-MON consumers."""

    def info(self, msg: str, *args: Any, **kwargs: Any) -> None: ...
    def warning(self, msg: str, *args: Any, **kwargs: Any) -> None: ...
    def error(self, msg: str, *args: Any, **kwargs: Any) -> None: ...
    def critical(self, msg: str, *args: Any, **kwargs: Any) -> None: ...


@runtime_checkable
class EmbeddingExtractorProtocol(Protocol):
    """Interface-only boundary for embedding extraction (MOD-REC deferred to PH-07)."""

    def extract(self, aligned: "AlignedFace") -> "tuple[np.ndarray, str]":
        """Return (embedding_vector, model_version) from a validated AlignedFace."""
        ...


@runtime_checkable
class TemplateProtectorProtocol(Protocol):
    """Boundary for biometric template protection at rest (FG-DEC-026 remains OPEN)."""

    def protect(self, raw_bytes: bytes) -> bytes:
        """Protect serialized embedding bytes prior to persistence; raise on failure."""
        ...

    def unprotect(self, stored_bytes: bytes) -> bytes:
        """Recover serialized embedding bytes from persisted blob; raise on failure."""
        ...
