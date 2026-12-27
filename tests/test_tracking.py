"""PH-04 MOD-TRK unit tests (TEST-UNIT-TRK-01, TEST-AI-002a, TEST-AI-002b)."""

import numpy as np
import pytest

from app.vision import (
    DetectionResult,
    FaceDetection,
    FaceTracker,
    TrackerConfig,
    TrackerError,
)


def _det_res(
    frame_id: str,
    bboxes: list[tuple[int, int, int, int]],
) -> DetectionResult:
    lm = np.zeros((5, 2), dtype=np.float32)
    dets = [
        FaceDetection(bbox=b, landmarks_5pt=lm, confidence=0.95, model_version="yunet-env-a")
        for b in bboxes
    ]
    return DetectionResult(
        frame_id=frame_id,
        detections=dets,
        face_count=len(dets),
        inference_ms=1.0,
    )


def test_gradual_movement_and_temporary_loss_recovery() -> None:
    """Verify continuous track_id during gradual movement and brief loss within tolerance."""
    tracker = FaceTracker(TrackerConfig(iou_threshold=0.3, max_lost_frames=2))
    tracker.start_session("sess-1")

    r1 = tracker.update(_det_res("f1", [(100, 100, 50, 50)]), timestamp_ns=100)
    assert r1.session_status == "ACTIVE"
    assert r1.evidence_valid is True
    assert r1.active_track is not None
    t1 = r1.active_track.track_id

    # Gradual movement (high IoU)
    r2 = tracker.update(_det_res("f2", [(105, 102, 50, 50)]), timestamp_ns=200)
    assert r2.session_status == "ACTIVE"
    assert r2.active_track is not None
    assert r2.active_track.track_id == t1
    assert r2.active_track.consecutive_frames == 2

    # 2 missed frames within max_lost_frames=2 -> remains ACTIVE
    r3 = tracker.update(_det_res("f3", []), timestamp_ns=300)
    r4 = tracker.update(_det_res("f4", []), timestamp_ns=400)
    assert r3.session_status == "ACTIVE"
    assert r4.session_status == "ACTIVE"
    assert r4.active_track is not None
    assert r4.active_track.lost_frames == 2

    # Face recovers -> resets lost_frames and keeps same track_id
    r5 = tracker.update(_det_res("f5", [(106, 103, 50, 50)]), timestamp_ns=500)
    assert r5.session_status == "ACTIVE"
    assert r5.active_track is not None
    assert r5.active_track.track_id == t1
    assert r5.active_track.lost_frames == 0


def test_max_lost_frames_zero_and_post_expiration_recovery_test_ai_002b() -> None:
    """Verify max_lost_frames=0 expires immediately and post-expiration creates new track_id."""
    tracker = FaceTracker(TrackerConfig(iou_threshold=0.3, max_lost_frames=0))
    tracker.start_session("sess-2")

    r1 = tracker.update(_det_res("f1", [(10, 10, 40, 40)]), timestamp_ns=100)
    t1 = r1.active_track.track_id  # type: ignore[union-attr]

    # Immediate expiration on first 0-face frame
    r2 = tracker.update(_det_res("f2", []), timestamp_ns=200)
    assert r2.session_status == "LOST"
    assert r2.evidence_valid is False
    assert r2.error_code == "TRK_001"
    assert r2.active_track is None
    assert len(r2.invalidated_tracks) == 1
    assert r2.invalidated_tracks[0].track_id == t1
    assert r2.invalidated_tracks[0].frame_ids == []

    # Post-expiration recovery creates fresh track_id with zero inherited evidence
    r3 = tracker.update(_det_res("f3", [(10, 10, 40, 40)]), timestamp_ns=300)
    assert r3.session_status == "ACTIVE"
    assert r3.active_track is not None
    assert r3.active_track.track_id != t1
    assert r3.active_track.frame_ids == ["f3"]


def test_face_swap_invalidates_evidence_and_rotates_track_test_ai_002a() -> None:
    """Verify face swap (TRK_002) clears old track evidence and starts fresh track."""
    tracker = FaceTracker(TrackerConfig(iou_threshold=0.3, max_lost_frames=2))
    tracker.start_session("sess-swap")

    r1 = tracker.update(_det_res("f1", [(10, 10, 40, 40)]), timestamp_ns=100)
    r2 = tracker.update(_det_res("f2", [(12, 11, 40, 40)]), timestamp_ns=200)
    t1 = r2.active_track.track_id  # type: ignore[union-attr]
    assert r2.active_track.frame_ids == ["f1", "f2"]  # type: ignore[union-attr]

    # Disjoint face position -> IoU = 0.0 -> TRK_002 CHANGED
    r3 = tracker.update(_det_res("f3", [(200, 200, 40, 40)]), timestamp_ns=300)
    assert r3.session_status == "CHANGED"
    assert r3.evidence_valid is False
    assert r3.error_code == "TRK_002"
    assert len(r3.invalidated_tracks) == 1
    assert r3.invalidated_tracks[0].track_id == t1
    assert r3.invalidated_tracks[0].frame_ids == []
    assert r3.active_track is not None
    assert r3.active_track.track_id != t1
    assert r3.active_track.frame_ids == ["f3"]
    assert r1.session_id == "sess-swap"


def test_multi_face_abort_lockout_and_explicit_reset() -> None:
    """Verify >=2 faces triggers MULTI_FACE_ABORTED lockout until explicit reset."""
    tracker = FaceTracker(TrackerConfig())
    tracker.start_session("sess-mf")
    tracker.update(_det_res("f1", [(10, 10, 40, 40)]), timestamp_ns=100)

    r_abort = tracker.update(
        _det_res("f2", [(10, 10, 40, 40), (100, 10, 40, 40)]),
        timestamp_ns=200,
    )
    assert r_abort.session_status == "MULTI_FACE_ABORTED"
    assert r_abort.evidence_valid is False
    assert r_abort.error_code == "TRK_003"
    assert r_abort.active_track is None

    # Subsequent update is rejected until explicit reset/new session
    with pytest.raises(TrackerError) as exc_lock:
        tracker.update(_det_res("f3", [(10, 10, 40, 40)]), timestamp_ns=300)
    assert exc_lock.value.reason_code == "TRK_003"

    tracker.reset("sess-mf-2")
    r_fresh = tracker.update(_det_res("f4", [(10, 10, 40, 40)]), timestamp_ns=400)
    assert r_fresh.session_status == "ACTIVE"
    assert r_fresh.evidence_valid is True


def test_out_of_order_timestamps_and_repeated_session_init() -> None:
    """Verify out-of-order timestamps raise TrackerError and repeated start_session resets."""
    tracker = FaceTracker(TrackerConfig())
    with pytest.raises(TrackerError):
        tracker.update(_det_res("f1", []), timestamp_ns=100)
    with pytest.raises(TrackerError):
        tracker.start_session("   ")

    tracker.start_session("s1")
    tracker.update(_det_res("f1", [(10, 10, 30, 30)]), timestamp_ns=200)
    with pytest.raises(TrackerError):
        tracker.update(_det_res("f2", [(10, 10, 30, 30)]), timestamp_ns=150)

    tracker.start_session("s2")
    assert tracker.get_state() is None
