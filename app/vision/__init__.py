"""PH-04 Vision package (MOD-DET and MOD-TRK). Importing does not load models or hardware."""

from app.vision.alignment import (
    CANONICAL_5PT_112,
    AlignedFace,
    AlignmentConfig,
    AlignmentError,
    FaceAligner,
)
from app.vision.contracts import (
    DetectionResult,
    DetectorBackend,
    DetectorConfig,
    DetectorError,
    FaceDetection,
    TrackerConfig,
    TrackerError,
    TrackingResult,
    TrackState,
    TrackStatus,
)
from app.vision.detection import (
    FaceDetector,
    FakeDetectorBackend,
    YuNetDetectorBackend,
    compute_file_sha256,
)
from app.vision.pipeline import VisionPipeline, VisionStepOutput
from app.vision.quality import (
    FrameValidator,
    QualityAssessor,
    QualityConfig,
    QualityError,
    QualityResult,
)
from app.vision.tracking import FaceTracker, compute_bbox_iou

__all__ = [
    "AlignedFace",
    "AlignmentConfig",
    "AlignmentError",
    "CANONICAL_5PT_112",
    "DetectionResult",
    "DetectorBackend",
    "DetectorConfig",
    "DetectorError",
    "FaceAligner",
    "FaceDetection",
    "FaceDetector",
    "FaceTracker",
    "FakeDetectorBackend",
    "FrameValidator",
    "QualityAssessor",
    "QualityConfig",
    "QualityError",
    "QualityResult",
    "TrackState",
    "TrackStatus",
    "TrackerConfig",
    "TrackerError",
    "TrackingResult",
    "VisionPipeline",
    "VisionStepOutput",
    "YuNetDetectorBackend",
    "compute_bbox_iou",
    "compute_file_sha256",
]
