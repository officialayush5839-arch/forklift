"""Typed domain exceptions for ForkliftGuard (PH-02 Core Application Foundation)."""


class ForkliftGuardError(Exception):
    """Base exception carrying a canonical error code and sanitized user message."""

    def __init__(self, reason_code: str, user_message: str, detail: str = "") -> None:
        self.reason_code = reason_code
        self.user_message = user_message
        self.detail = detail or user_message
        super().__init__(self.detail)


class ConfigValidationError(ForkliftGuardError):
    """Raised when startup configuration fails validation or violates safety/profile rules."""

    def __init__(self, detail: str) -> None:
        super().__init__(
            reason_code="CFG_001",
            user_message="Invalid application configuration",
            detail=detail,
        )


class DatabaseUnavailableError(ForkliftGuardError):
    """Raised when the local SQLite database is unavailable or fails health checks."""

    def __init__(self, detail: str = "Database unavailable") -> None:
        super().__init__(
            reason_code="DB_001",
            user_message="Database unavailable",
            detail=detail,
        )
