"""MOD-TRK FaceTracker implementation enforcing session-bound track_id continuity."""

import time
import uuid

from app.logging import get_logger
from app.vision.contracts import (
    DetectionResult,
    TrackerConfig,
    TrackerError,
    TrackingResult,
    TrackState,
)


def compute_bbox_iou(
    box_a: tuple[int, int, int, int],
    box_b: tuple[int, int, int, int],
) -> float:
    """Compute Intersection-over-Union for two (x, y, w, h) bounding boxes."""
    ax, ay, aw, ah = box_a
    bx, by, bw, bh = box_b
    if aw <= 0 or ah <= 0 or bw <= 0 or bh <= 0:
        return 0.0

    inter_x1 = max(ax, bx)
    inter_y1 = max(ay, by)
    inter_x2 = min(ax + aw, bx + bw)
    inter_y2 = min(ay + ah, by + bh)

    inter_w = max(0, inter_x2 - inter_x1)
    inter_h = max(0, inter_y2 - inter_y1)
    inter_area = inter_w * inter_h
    if inter_area == 0:
        return 0.0

    union_area = (aw * ah) + (bw * bh) - inter_area
    return inter_area / union_area if union_area > 0 else 0.0


class FaceTracker:
    """Session-bound MOD-TRK tracker using geometric IoU continuity.

    Note: IoU-based tracking establishes geometric bounding-box continuity only,
    NOT biometric identity. Identity verification belongs to MOD-REC (PH-07)
    and MOD-LIV (PH-08).
    """

    def __init__(
        self,
        config: TrackerConfig | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or TrackerConfig()
        self._logger = get_logger("MOD-TRK", software_version=software_version)
        self._session_id: str | None = None
        self._active_track: TrackState | None = None
        self._invalidated_tracks: list[TrackState] = []
        self._locked_multi_face = False
        self._last_timestamp_ns: int | None = None
        self._last_result: TrackingResult | None = None

    def start_session(self, session_id: str) -> None:
        """Initialize a new tracking session, clearing any prior state or lockout."""
        if not session_id or not session_id.strip():
            raise TrackerError(
                reason_code="TRK_001",
                user_message="Invalid tracking session",
                detail="session_id must not be blank",
            )
        self._session_id = session_id.strip()
        self._active_track = None
        self._invalidated_tracks = []
        self._locked_multi_face = False
        self._last_timestamp_ns = None
        self._last_result = None

    def reset(self, session_id: str) -> None:
        """Reset tracking state for the given session_id."""
        if not session_id or not session_id.strip():
            raise TrackerError(
                reason_code="TRK_001",
                user_message="Invalid tracking session",
                detail="session_id must not be blank",
            )
        self.start_session(session_id)

    def get_state(self) -> TrackingResult | None:
        """Return the latest TrackingResult snapshot for the active session."""
        return self._last_result

    def update(
        self,
        detection_res: DetectionResult,
        timestamp_ns: int | None = None,
    ) -> TrackingResult:
        """Process a DetectionResult and return a structured TrackingResult."""
        if self._session_id is None:
            raise TrackerError(
                reason_code="TRK_001",
                user_message="Tracking session not started",
                detail="FaceTracker.update() called before start_session()",
            )
        if self._locked_multi_face:
            raise TrackerError(
                reason_code="TRK_003",
                user_message="Session aborted due to multiple faces",
                detail="Tracking session locked in MULTI_FACE_ABORTED until explicit reset",
            )
        if detection_res.face_count != len(detection_res.detections):
            raise TrackerError(
                reason_code="TRK_001",
                user_message="Invalid detection input",
                detail="DetectionResult.face_count does not match detections length",
            )

        now_ns = timestamp_ns if timestamp_ns is not None else time.monotonic_ns()
        if self._last_timestamp_ns is not None and now_ns < self._last_timestamp_ns:
            raise TrackerError(
                reason_code="TRK_001",
                user_message="Out-of-order frame timestamp",
                detail="Frame timestamp_ns decreased relative to previous tracked frame",
            )
        self._last_timestamp_ns = now_ns

        session_id = self._session_id
        frame_id = detection_res.frame_id

        # Case 1: Multiple faces -> permanent session lockout until explicit reset
        if detection_res.face_count >= 2:
            if self._active_track is not None:
                self._invalidate_active_track("MULTI_FACE_ABORTED", "TRK_003", now_ns)
            self._locked_multi_face = True
            self._logger.warning(
                "Multi-face track abort",
                extra={
                    "event_type": "SystemEvent",
                    "session_id": session_id,
                    "reason_code": "TRK_003",
                },
            )
            result = TrackingResult(
                session_id=session_id,
                frame_id=frame_id,
                session_status="MULTI_FACE_ABORTED",
                active_track=None,
                invalidated_tracks=list(self._invalidated_tracks),
                evidence_valid=False,
                error_code="TRK_003",
            )
            self._last_result = result
            return result

        # Case 2: Zero faces -> tolerance check (max_lost_frames=0 expires immediately)
        if detection_res.face_count == 0:
            if self._active_track is None:
                result = TrackingResult(
                    session_id=session_id,
                    frame_id=frame_id,
                    session_status="LOST",
                    active_track=None,
                    invalidated_tracks=list(self._invalidated_tracks),
                    evidence_valid=False,
                    error_code="TRK_001",
                )
                self._last_result = result
                return result

            next_lost = self._active_track.lost_frames + 1
            if next_lost <= self._config.max_lost_frames:
                self._active_track.lost_frames = next_lost
                self._active_track.last_seen_ns = now_ns
                result = TrackingResult(
                    session_id=session_id,
                    frame_id=frame_id,
                    session_status="ACTIVE",
                    active_track=self._active_track,
                    invalidated_tracks=list(self._invalidated_tracks),
                    evidence_valid=True,
                    error_code=None,
                )
                self._last_result = result
                return result

            self._invalidate_active_track("LOST", "TRK_001", now_ns)
            self._logger.warning(
                "Face track lost beyond tolerance",
                extra={
                    "event_type": "SystemEvent",
                    "session_id": session_id,
                    "reason_code": "TRK_001",
                },
            )
            result = TrackingResult(
                session_id=session_id,
                frame_id=frame_id,
                session_status="LOST",
                active_track=None,
                invalidated_tracks=list(self._invalidated_tracks),
                evidence_valid=False,
                error_code="TRK_001",
            )
            self._last_result = result
            return result

        # Case 3: Exactly one face detected
        det = detection_res.detections[0]
        if self._active_track is None or self._active_track.detection is None:
            new_track = TrackState(
                track_id=str(uuid.uuid4()),
                session_id=session_id,
                status="ACTIVE",
                detection=det,
                consecutive_frames=1,
                lost_frames=0,
                frame_ids=[frame_id],
                first_seen_ns=now_ns,
                last_seen_ns=now_ns,
                error_code=None,
            )
            self._active_track = new_track
            result = TrackingResult(
                session_id=session_id,
                frame_id=frame_id,
                session_status="ACTIVE",
                active_track=new_track,
                invalidated_tracks=list(self._invalidated_tracks),
                evidence_valid=True,
                error_code=None,
            )
            self._last_result = result
            return result

        iou = compute_bbox_iou(self._active_track.detection.bbox, det.bbox)
        if iou >= self._config.iou_threshold:
            self._active_track.detection = det
            self._active_track.consecutive_frames += 1
            self._active_track.lost_frames = 0
            self._active_track.last_seen_ns = now_ns
            self._active_track.frame_ids.append(frame_id)
            result = TrackingResult(
                session_id=session_id,
                frame_id=frame_id,
                session_status="ACTIVE",
                active_track=self._active_track,
                invalidated_tracks=list(self._invalidated_tracks),
                evidence_valid=True,
                error_code=None,
            )
            self._last_result = result
            return result

        # Face swap detected: invalidate old track and start fresh track with zero evidence
        old_id = self._active_track.track_id
        self._invalidate_active_track("CHANGED", "TRK_002", now_ns)
        replacement = TrackState(
            track_id=str(uuid.uuid4()),
            session_id=session_id,
            status="ACTIVE",
            detection=det,
            consecutive_frames=1,
            lost_frames=0,
            frame_ids=[frame_id],
            first_seen_ns=now_ns,
            last_seen_ns=now_ns,
            error_code=None,
        )
        self._active_track = replacement
        self._logger.warning(
            "Tracked face changed; prior evidence invalidated",
            extra={
                "event_type": "SystemEvent",
                "session_id": session_id,
                "old_track_id": old_id,
                "new_track_id": replacement.track_id,
                "reason_code": "TRK_002",
            },
        )
        result = TrackingResult(
            session_id=session_id,
            frame_id=frame_id,
            session_status="CHANGED",
            active_track=replacement,
            invalidated_tracks=list(self._invalidated_tracks),
            evidence_valid=False,
            error_code="TRK_002",
        )
        self._last_result = result
        return result

    def _invalidate_active_track(
        self,
        new_status: str,
        error_code: str,
        now_ns: int,
    ) -> None:
        if self._active_track is not None:
            old = self._active_track
            old.status = new_status  # type: ignore[assignment]
            old.error_code = error_code
            old.last_seen_ns = now_ns
            old.frame_ids = []  # Permanently clear buffered evidence
            self._invalidated_tracks.append(old)
            self._active_track = None
