"""PH-07 MOD-REC Face Recognition package."""

from app.recognition.backend import FakeRecognitionBackend, SFaceBackend
from app.recognition.contracts import (
    RecognitionBackend,
    RecognitionConfig,
    RecognitionError,
    RecognitionEvidence,
    RecognitionOutcome,
)
from app.recognition.matcher import IdentityMatcher
from app.recognition.service import FaceRecognizer
from app.recognition.validator import (
    validate_and_normalize_embedding,
    validate_stored_template_bytes,
)

__all__ = [
    "FaceRecognizer",
    "FakeRecognitionBackend",
    "IdentityMatcher",
    "RecognitionBackend",
    "RecognitionConfig",
    "RecognitionError",
    "RecognitionEvidence",
    "RecognitionOutcome",
    "SFaceBackend",
    "validate_and_normalize_embedding",
    "validate_stored_template_bytes",
]
