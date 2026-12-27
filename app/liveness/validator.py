"""Input, temporal sequence, and recognition-binding validation for MOD-LIV (PH-08)."""

from __future__ import annotations

import numpy as np

from app.liveness.contracts import LivenessError, LivenessEvidence, LivenessInput
from app.recognition.contracts import RecognitionEvidence
from app.vision.contracts import TrackingResult


def validate_liveness_input(
    liveness_input: LivenessInput,
    min_frames: int,
    max_evidence_age_ms: int,
) -> None:
    """Validate frame/detection integrity, monotonic timestamps, and session consistency."""
    if not liveness_input.session_id or not liveness_input.session_id.strip():
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Invalid liveness session",
            detail="session_id must not be blank",
        )
    if not liveness_input.track_id or not liveness_input.track_id.strip():
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Invalid liveness track",
            detail="track_id must not be blank",
        )
    if len(liveness_input.frames) != len(liveness_input.detections):
        raise LivenessError(
            reason_code="LIV_002",
            user_message="Mismatched frames and detections",
            detail="frames and detections length mismatch",
        )
    if len(liveness_input.frames) < min_frames:
        raise LivenessError(
            reason_code="LIV_002",
            user_message="Insufficient temporal liveness evidence",
            detail=f"Received {len(liveness_input.frames)} < min_frames={min_frames}",
        )

    seen_frame_ids: set[str] = set()
    prev_ts: int | None = None
    for frame, det in zip(liveness_input.frames, liveness_input.detections, strict=True):
        if frame.session_id is not None and frame.session_id != liveness_input.session_id:
            raise LivenessError(
                reason_code="LIV_003",
                user_message="Cross-session frame rejected",
                detail="FramePacket.session_id does not match LivenessInput.session_id",
            )
        if not frame.frame_id or frame.frame_id in seen_frame_ids:
            raise LivenessError(
                reason_code="LIV_002",
                user_message="Duplicate or missing frame_id",
                detail="Duplicate or blank frame_id in liveness sequence",
            )
        seen_frame_ids.add(frame.frame_id)

        if (
            frame.capture_status != "OK"
            or frame.image_bgr is None
            or not isinstance(frame.image_bgr, np.ndarray)
            or frame.image_bgr.ndim != 3
            or frame.image_bgr.shape[2] != 3
            or frame.image_bgr.dtype != np.uint8
            or frame.image_bgr.size == 0
        ):
            raise LivenessError(
                reason_code="LIV_002",
                user_message="Invalid frame in liveness window",
                detail="Frame failed BGR uint8 validation",
            )
        if prev_ts is not None and frame.timestamp_ns <= prev_ts:
            raise LivenessError(
                reason_code="LIV_002",
                user_message="Non-monotonic liveness timestamps",
                detail="Timestamps must be strictly increasing",
            )
        prev_ts = frame.timestamp_ns

        x, y, w, h = det.bbox
        if w <= 0 or h <= 0 or x < 0 or y < 0:
            raise LivenessError(
                reason_code="LIV_002",
                user_message="Invalid face bounding box",
                detail="Detection bbox must be positive and non-negative",
            )

    age_ms = (liveness_input.frames[-1].timestamp_ns - liveness_input.frames[0].timestamp_ns) / 1e6
    if age_ms > float(max_evidence_age_ms):
        raise LivenessError(
            reason_code="LIV_002",
            user_message="Liveness temporal window expired",
            detail=f"Window span {age_ms:.1f}ms > max_evidence_age_ms={max_evidence_age_ms}",
        )


def verify_recognition_liveness_binding(
    recognition: RecognitionEvidence,
    liveness: LivenessEvidence,
    current_frame_id: str,
    tracking: TrackingResult,
    consumed_keys: set[tuple[str, str, str]],
    record_consumption: bool = True,
) -> None:
    """Enforce exact (session_id, track_id, current_frame_id), ACTIVE tracking, and non-reuse."""
    if (
        not tracking.evidence_valid
        or tracking.session_status != "ACTIVE"
        or tracking.active_track is None
        or tracking.active_track.lost_frames != 0
        or not tracking.active_track.frame_ids
        or tracking.active_track.frame_ids[-1] != current_frame_id
        or tracking.frame_id != current_frame_id
    ):
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Upstream tracking invalid for liveness binding",
            detail="TrackingResult is not ACTIVE on current_frame_id",
        )

    if (
        recognition.session_id != liveness.session_id
        or recognition.session_id != tracking.session_id
    ):
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Session mismatch between recognition and liveness",
            detail="session_id mismatch across tracking, recognition, and liveness",
        )

    if (
        recognition.track_id != liveness.track_id
        or recognition.track_id != tracking.active_track.track_id
    ):
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Track mismatch between recognition and liveness",
            detail="track_id mismatch across tracking, recognition, and liveness",
        )

    if (
        not liveness.frame_ids
        or recognition.frame_id != current_frame_id
        or liveness.frame_ids[-1] != current_frame_id
    ):
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Stale or mismatched evaluation frame",
            detail="Recognition and head of liveness window must match current_frame_id",
        )

    key = (recognition.session_id, recognition.track_id, current_frame_id)
    if key in consumed_keys:
        raise LivenessError(
            reason_code="LIV_003",
            user_message="Previously consumed evidence cannot be reused",
            detail="Duplicate binding key reuse rejected",
        )
    if record_consumption:
        consumed_keys.add(key)
