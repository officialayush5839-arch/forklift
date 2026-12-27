"""Embedding and persisted template validation for MOD-REC (PH-07)."""

from __future__ import annotations

import numpy as np

from app.database.contracts import DatabaseError
from app.recognition.contracts import RecognitionError


def validate_and_normalize_embedding(raw_vec: np.ndarray, expected_dim: int) -> np.ndarray:
    """Validate 1D floating embedding, reject non-finite/zero-norm, return L2-unit float32."""
    if not isinstance(raw_vec, np.ndarray) or not np.issubdtype(raw_vec.dtype, np.floating):
        raise RecognitionError(
            reason_code="REC_003",
            user_message="Malformed embedding vector",
            detail="Embedding must be a floating-point numpy.ndarray",
        )
    vec = np.asarray(raw_vec, dtype=np.float32)
    if vec.ndim != 1 or vec.shape[0] != expected_dim:
        raise RecognitionError(
            reason_code="REC_003",
            user_message="Invalid embedding dimensions",
            detail=f"Expected ({expected_dim},), got {vec.shape}",
        )
    if not np.isfinite(vec).all():
        raise RecognitionError(
            reason_code="REC_003",
            user_message="Non-finite embedding values",
            detail="Embedding contains NaN or Inf",
        )
    norm = float(np.linalg.norm(vec))
    if not np.isfinite(norm) or norm <= 1e-6:
        raise RecognitionError(
            reason_code="REC_003",
            user_message="Zero-norm embedding rejected",
            detail="Embedding L2 norm must be > 1e-6",
        )
    return (vec / norm).astype(np.float32)


def validate_stored_template_bytes(raw_bytes: bytes, expected_dim: int) -> np.ndarray:
    """Validate unprotected template bytes from TemplateRepo and return L2-unit float32."""
    if not isinstance(raw_bytes, (bytes, bytearray)) or len(raw_bytes) != expected_dim * 4:
        raise DatabaseError(
            reason_code="DB_002",
            user_message="Corrupt stored template",
            detail=f"Expected {expected_dim * 4} float32 bytes",
        )
    vec = np.frombuffer(raw_bytes, dtype=np.float32).copy()
    if not np.isfinite(vec).all():
        raise DatabaseError(
            reason_code="DB_002",
            user_message="Corrupt stored template",
            detail="Stored template contains NaN or Inf",
        )
    norm = float(np.linalg.norm(vec))
    if not np.isfinite(norm) or norm <= 1e-6:
        raise DatabaseError(
            reason_code="DB_002",
            user_message="Corrupt stored template",
            detail="Stored template L2 norm <= 1e-6",
        )
    return (vec / norm).astype(np.float32)
