"""Bounded thread-safe per-session/per-track temporal window buffer for MOD-LIV (PH-08)."""

from __future__ import annotations

import threading
from collections import deque

from app.camera.contracts import FramePacket
from app.liveness.contracts import LivenessInput
from app.vision.contracts import FaceDetection, TrackingResult
from app.vision.pipeline import VisionStepOutput


class TemporalLivenessBuffer:
    """Thread-safe volatile ring buffer clearing on track loss, swap, abort, or reset."""

    def __init__(self, max_frames: int = 5) -> None:
        if max_frames < 1:
            raise ValueError("max_frames must be >= 1")
        self._max_frames = max_frames
        self._lock = threading.RLock()
        self._session_id: str | None = None
        self._track_id: str | None = None
        self._frames: deque[FramePacket] = deque(maxlen=max_frames)
        self._detections: deque[FaceDetection] = deque(maxlen=max_frames)

    def clear(self) -> None:
        with self._lock:
            self._session_id = None
            self._track_id = None
            self._frames.clear()
            self._detections.clear()

    def push_step(self, step: VisionStepOutput) -> LivenessInput | None:
        """Ingest a VisionPipeline step; clear on invalid/lost/changed track."""
        if step.tracking is None:
            self.clear()
            return None
        return self.push(step.frame, step.tracking)

    def push(self, frame: FramePacket, tracking: TrackingResult) -> LivenessInput | None:
        """Ingest validated FramePacket + ACTIVE TrackingResult; return LivenessInput snapshot."""
        with self._lock:
            if (
                not tracking.evidence_valid
                or tracking.session_status != "ACTIVE"
                or tracking.active_track is None
                or tracking.active_track.lost_frames != 0
                or tracking.active_track.detection is None
                or not tracking.active_track.frame_ids
                or tracking.active_track.frame_ids[-1] != frame.frame_id
                or (frame.session_id is not None and frame.session_id != tracking.session_id)
            ):
                self.clear()
                return None

            track = tracking.active_track
            if self._session_id != tracking.session_id or self._track_id != track.track_id:
                self.clear()
                self._session_id = tracking.session_id
                self._track_id = track.track_id

            self._frames.append(frame)
            self._detections.append(track.detection)
            return LivenessInput(
                session_id=self._session_id,
                track_id=self._track_id,
                frames=list(self._frames),
                detections=list(self._detections),
            )
