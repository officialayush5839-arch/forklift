"""MOD-MON base structured JSON logger with case-insensitive secret/biometric redaction."""

import json
import logging
import re
import traceback
import uuid
from datetime import datetime, timezone
from typing import Any

REDACTED = "[REDACTED]"

_SENSITIVE_KEY_TOKENS = (
    "password",
    "passwd",
    "pwd",
    "secret",
    "token",
    "jwt",
    "api_key",
    "apikey",
    "authorization",
    "auth_header",
    "credential",
    "raw_image",
    "image_bytes",
    "frame_bytes",
    "embedding",
    "face_embedding",
    "template",
)

_INLINE_SECRET_PATTERNS = (
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9\-._~+/]+=*"),
    re.compile(r"(?i)\b(?:eyJ[A-Za-z0-9_-]+\.eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)\b"),
    re.compile(
        r"(?i)\b(password|passwd|pwd|secret|token|jwt|api_key|apikey|authorization)"
        r"\s*([=:])\s*(\"[^\"]*\"|'[^']*'|[^\s,;]+)"
    ),
    re.compile(
        r"(?i)\b(embedding|face_embedding|raw_image|image_bytes|frame_bytes|template)"
        r"\s*([=:])\s*(\[[^\]]*\]|b[\"'][^\"']*[\"']|[^\s,;]+)"
    ),
)

_RESERVED_LOG_RECORD_ATTRS = frozenset(logging.makeLogRecord({}).__dict__.keys()) | {
    "event_id",
    "component",
    "event_type",
    "reason_code",
    "software_version",
    "redacted_exception",
}


def _is_sensitive_key(key: str) -> bool:
    normalized = key.strip().lower().replace("-", "_")
    return any(tok in normalized for tok in _SENSITIVE_KEY_TOKENS)


def redact_text(text: str) -> str:
    """Redact inline secrets, JWTs, bearer tokens, and biometric markers from text."""
    result = text
    result = _INLINE_SECRET_PATTERNS[0].sub(f"Bearer {REDACTED}", result)
    result = _INLINE_SECRET_PATTERNS[1].sub(REDACTED, result)
    result = _INLINE_SECRET_PATTERNS[2].sub(rf"\1\2{REDACTED}", result)
    result = _INLINE_SECRET_PATTERNS[3].sub(rf"\1\2{REDACTED}", result)
    return result


def redact_value(value: Any, key_hint: str | None = None) -> Any:
    """Recursively redact sensitive keys/values across dicts, lists, tuples, bytes, and strings."""
    if key_hint is not None and _is_sensitive_key(key_hint):
        return REDACTED
    if isinstance(value, dict):
        return {str(k): redact_value(v, key_hint=str(k)) for k, v in value.items()}
    if isinstance(value, list):
        return [redact_value(item) for item in value]
    if isinstance(value, tuple):
        return [redact_value(item) for item in value]
    if isinstance(value, (bytes, bytearray, memoryview)):
        return REDACTED
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, BaseException):
        return redact_text(str(value))
    if isinstance(value, (type(None), bool, int, float)):
        return value
    return redact_text(str(value))


class RedactingFilter(logging.Filter):
    """Sanitize message, args, extras, and exception chains before formatting."""

    def __init__(self, software_version: str = "0.1.0", component: str = "MOD-MON") -> None:
        super().__init__()
        self.software_version = software_version
        self.component = component

    def filter(self, record: logging.LogRecord) -> bool:
        if record.args:
            if isinstance(record.args, dict):
                safe_args = {k: redact_value(v, key_hint=str(k)) for k, v in record.args.items()}
                record.msg = redact_text(str(record.msg)) % safe_args
            elif isinstance(record.args, tuple):
                safe_tuple = tuple(redact_value(a) for a in record.args)
                record.msg = redact_text(str(record.msg)) % safe_tuple
            else:
                record.msg = redact_text(str(record.msg)) % redact_value(record.args)
            record.args = None
        else:
            record.msg = redact_text(str(record.msg))

        if record.exc_info and record.exc_info[1] is not None:
            formatted_tb = "".join(traceback.format_exception(*record.exc_info))
            record.redacted_exception = redact_text(formatted_tb)
            record.exc_info = None
            record.exc_text = None

        for attr_name in list(record.__dict__.keys()):
            if attr_name not in _RESERVED_LOG_RECORD_ATTRS:
                record.__dict__[attr_name] = redact_value(
                    record.__dict__[attr_name], key_hint=attr_name
                )

        if not hasattr(record, "component"):
            record.component = self.component
        if not hasattr(record, "software_version"):
            record.software_version = self.software_version
        return True


class StructuredJsonFormatter(logging.Formatter):
    """Emit structured JSON log lines with zero unredacted traceback leakage."""

    def format(self, record: logging.LogRecord) -> str:
        # Ensure exc_info cannot be appended raw even if filter was bypassed.
        try:
            redacted_exc = getattr(record, "redacted_exception", None)
            if record.exc_info and record.exc_info[1] is not None:
                redacted_exc = redact_text("".join(traceback.format_exception(*record.exc_info)))
                record.exc_info = None
                record.exc_text = None

            metadata: dict[str, Any] = {}
            for attr_name, attr_val in record.__dict__.items():
                if attr_name not in _RESERVED_LOG_RECORD_ATTRS:
                    metadata[attr_name] = redact_value(attr_val, key_hint=attr_name)

            payload: dict[str, Any] = {
                "event_id": getattr(record, "event_id", str(uuid.uuid4())),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "component": getattr(record, "component", record.name),
                "event_type": getattr(record, "event_type", "SystemEvent"),
                "severity": record.levelname,
                "reason_code": getattr(record, "reason_code", None),
                "software_version": getattr(record, "software_version", "0.1.0"),
                "message": redact_text(record.getMessage()),
                "metadata": metadata,
            }
            if redacted_exc is not None:
                payload["exception"] = redacted_exc
            return json.dumps(payload, default=str)
        except Exception:
            fallback = {
                "event_id": str(getattr(record, "event_id", uuid.uuid4())),
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "component": str(getattr(record, "component", "MOD-MON")),
                "event_type": "SystemEvent",
                "severity": "ERROR",
                "reason_code": "LOG_FMT_ERR",
                "software_version": str(getattr(record, "software_version", "0.1.0")),
                "message": f"Log formatting failed {REDACTED}",
                "metadata": {},
            }
            return json.dumps(fallback)


def configure_logging(
    level: str = "INFO",
    software_version: str = "0.1.0",
    stream: Any = None,
) -> logging.Logger:
    """Configure the ForkliftGuard root logger with redaction and JSON formatting."""
    logger = logging.getLogger("forkliftguard")
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    logger.handlers.clear()
    logger.propagate = False

    handler = logging.StreamHandler(stream)
    handler.addFilter(RedactingFilter(software_version=software_version))
    handler.setFormatter(StructuredJsonFormatter())
    logger.addHandler(handler)
    return logger


class ForkliftLoggerAdapter(logging.LoggerAdapter[Any]):
    """LoggerAdapter that merges per-call extra metadata with component defaults."""

    def process(self, msg: Any, kwargs: Any) -> tuple[Any, Any]:
        merged_extra = dict(self.extra) if self.extra else {}
        call_extra = kwargs.get("extra")
        if isinstance(call_extra, dict):
            merged_extra.update(call_extra)
        kwargs["extra"] = merged_extra
        return msg, kwargs


def get_logger(component: str, software_version: str = "0.1.0") -> ForkliftLoggerAdapter:
    """Return a ForkliftLoggerAdapter tagged with component and software_version."""
    base = logging.getLogger("forkliftguard")
    return ForkliftLoggerAdapter(
        base,
        {"component": component, "software_version": software_version},
    )
