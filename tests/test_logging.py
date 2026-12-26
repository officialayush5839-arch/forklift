"""PH-02 MOD-MON structured logging and secret/biometric redaction tests (TEST-UNIT-LOG-01)."""

import io
import json
import logging

import pytest

from app.logging import REDACTED, StructuredJsonFormatter, configure_logging, get_logger


class _SecretObject:
    def __str__(self) -> str:
        return "CustomObj password=secret_in_str"


class _BrokenStrObject:
    def __str__(self) -> str:
        raise RuntimeError("boom with token=never_leak_this")


def test_structured_json_fields_and_redaction() -> None:
    """Verify structured fields and recursive redaction of secrets and biometric data."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)
    logger = get_logger("MOD-TEST", software_version="0.1.0")

    logger.info(
        "Auth attempt token=supersecret123 Bearer abc.def.ghi",
        extra={
            "event_type": "AuthEvent",
            "reason_code": "AUT_002",
            "PaSsWoRd": "hunter2",
            "X-Api-Key": "ak_live_9999",
            "nested": [
                {"Face_Embedding": [0.12, -0.34, 0.56]},
                {"raw_image": b"\xff\xd8\xff\xe0"},
            ],
            "template": "biometric_blob_data",
            "custom_obj": _SecretObject(),
            "safe_operator_id": "OP-001",
        },
    )

    line = stream.getvalue().strip()
    record = json.loads(line)
    assert "event_id" in record
    assert "timestamp" in record
    assert record["component"] == "MOD-TEST"
    assert record["event_type"] == "AuthEvent"
    assert record["severity"] == "INFO"
    assert record["reason_code"] == "AUT_002"
    assert record["software_version"] == "0.1.0"

    for leaked in (
        "supersecret123",
        "abc.def.ghi",
        "hunter2",
        "ak_live_9999",
        "0.12",
        "secret_in_str",
    ):
        assert leaked not in line
    assert "biometric_blob_data" not in line
    assert record["metadata"]["PaSsWoRd"] == REDACTED
    assert record["metadata"]["X-Api-Key"] == REDACTED
    assert record["metadata"]["nested"][0]["Face_Embedding"] == REDACTED
    assert record["metadata"]["nested"][1]["raw_image"] == REDACTED
    assert record["metadata"]["template"] == REDACTED
    assert REDACTED in record["metadata"]["custom_obj"]
    assert record["metadata"]["safe_operator_id"] == "OP-001"


@pytest.mark.parametrize(
    ("msg_fmt", "args", "secret_text"),
    [
        ("Failed handling %s", ("Bearer topsecret_bearer_token",), "topsecret_bearer_token"),
        ("Dict args %(password)s", {"password": "dict_secret_pw"}, "dict_secret_pw"),
        ("Header AUTHORIZATION: Bearer hdr_tok_99", (), "hdr_tok_99"),
        ("Vector EMBEDDING=[0.99,0.88] TEMPLATE=raw_tpl", (), "raw_tpl"),
    ],
)
def test_args_and_chained_exception_redaction(msg_fmt: str, args: object, secret_text: str) -> None:
    """Verify record.args (tuple/dict), inline patterns, and chained exceptions are redacted."""
    stream = io.StringIO()
    configure_logging(level="ERROR", software_version="0.1.0", stream=stream)
    logger = get_logger("MOD-SEC", software_version="0.1.0")

    jwt = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NSJ9.signaturepart"
    try:
        try:
            raise ValueError(f"Inner failure with password=secret_pw and jwt={jwt}")
        except ValueError as inner:
            raise RuntimeError("Outer failure frame_bytes=b'rawbytes' embedding=[1,2,3]") from inner
    except RuntimeError:
        if args:
            logger.exception(msg_fmt, args)
        else:
            logger.exception(msg_fmt)

    output = stream.getvalue()
    for leaked in ("secret_pw", "signaturepart", "rawbytes", secret_text):
        assert leaked not in output
    record = json.loads(output.strip())
    assert "exception" in record
    assert REDACTED in record["exception"]


def test_fallback_formatter_and_broken_object_never_leak() -> None:
    """Verify StructuredJsonFormatter redacts exc_info and handles broken objects safely."""
    stream = io.StringIO()
    raw_logger = logging.getLogger("forkliftguard.fallback_test")
    raw_logger.handlers.clear()
    raw_logger.propagate = False
    handler = logging.StreamHandler(stream)
    handler.setFormatter(StructuredJsonFormatter())
    raw_logger.addHandler(handler)

    try:
        raise RuntimeError("Fallback error with api_key=my_secret_key")
    except RuntimeError:
        raw_logger.exception("Fallback log password=my_pw", extra={"bad": _BrokenStrObject()})

    output = stream.getvalue()
    assert "my_secret_key" not in output
    assert "my_pw" not in output
    assert "never_leak_this" not in output
    parsed = json.loads(output.strip())
    assert REDACTED in parsed["message"] or parsed["reason_code"] == "LOG_FMT_ERR"
