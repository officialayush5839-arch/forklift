"""PH-08 MOD-LIV Liveness and Presentation-Attack Detection package."""

from app.liveness.backend import (
    FakeLivenessBackend,
    MiniFASNetBackend,
    extract_face_context_crop,
)
from app.liveness.contracts import (
    LivenessBackend,
    LivenessConfig,
    LivenessError,
    LivenessEvidence,
    LivenessInput,
    LivenessOutcome,
)
from app.liveness.service import LivenessDetector
from app.liveness.temporal import TemporalLivenessBuffer
from app.liveness.validator import validate_liveness_input, verify_recognition_liveness_binding

__all__ = [
    "FakeLivenessBackend",
    "LivenessBackend",
    "LivenessConfig",
    "LivenessDetector",
    "LivenessError",
    "LivenessEvidence",
    "LivenessInput",
    "LivenessOutcome",
    "MiniFASNetBackend",
    "TemporalLivenessBuffer",
    "extract_face_context_crop",
    "validate_liveness_input",
    "verify_recognition_liveness_binding",
]
