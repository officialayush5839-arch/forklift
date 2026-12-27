"""VisionPipeline integrating MOD-CAM -> MOD-DET -> MOD-TRK (-> MOD-QUA -> MOD-ALN)."""

from dataclasses import dataclass

from app.camera.contracts import FramePacket
from app.camera.manager import CameraService
from app.vision.alignment.aligner import FaceAligner
from app.vision.alignment.contracts import AlignedFace
from app.vision.contracts import DetectionResult, TrackingResult
from app.vision.detection import FaceDetector
from app.vision.quality.assessor import QualityAssessor
from app.vision.quality.contracts import QualityResult
from app.vision.tracking import FaceTracker


@dataclass(slots=True)
class VisionStepOutput:
    """Combined output for one VisionPipeline step."""

    frame: FramePacket
    detection: DetectionResult | None
    tracking: TrackingResult | None
    quality: QualityResult | None = None
    aligned: AlignedFace | None = None


class VisionPipeline:
    """Coordinates CameraService, FaceDetector, FaceTracker, and optional PH-05 stages."""

    def __init__(
        self,
        camera: CameraService,
        detector: FaceDetector,
        tracker: FaceTracker,
        quality: QualityAssessor | None = None,
        aligner: FaceAligner | None = None,
    ) -> None:
        self._camera = camera
        self._detector = detector
        self._tracker = tracker
        self._quality = quality
        self._aligner = aligner

    def start_session(self, session_id: str) -> None:
        self._tracker.start_session(session_id)

    def step(self, session_id: str) -> VisionStepOutput:
        """Read frame from MOD-CAM, run MOD-DET -> MOD-TRK -> optional MOD-QUA -> MOD-ALN."""
        frame = self._camera.read_frame(session_id=session_id)
        if frame.capture_status != "OK":
            return VisionStepOutput(frame=frame, detection=None, tracking=None)

        detection = self._detector.detect(frame)
        tracking = self._tracker.update(detection, timestamp_ns=frame.timestamp_ns)

        quality_res: QualityResult | None = None
        aligned_res: AlignedFace | None = None

        if (
            self._quality is not None
            and tracking.evidence_valid
            and tracking.session_status == "ACTIVE"
            and tracking.active_track is not None
            and tracking.active_track.lost_frames == 0
        ):
            quality_res = self._quality.assess_tracking(
                frame,
                tracking,
                detection_res=detection,
            )
            if (
                self._aligner is not None
                and quality_res.passed
                and tracking.active_track.detection is not None
            ):
                aligned_res = self._aligner.align(
                    frame,
                    tracking.active_track.detection,
                    tracking.active_track.track_id,
                )

        return VisionStepOutput(
            frame=frame,
            detection=detection,
            tracking=tracking,
            quality=quality_res,
            aligned=aligned_res,
        )

    def close(self) -> None:
        """Release camera and detector resources."""
        try:
            self._detector.close()
        finally:
            self._camera.close()
