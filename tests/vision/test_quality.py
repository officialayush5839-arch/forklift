"""PH-05 MOD-QUA unit, boundary, and association tests (TEST-UNIT-QUA-01, TEST-AI-003)."""

import cv2
import numpy as np
import pytest

from app.camera.contracts import FramePacket
from app.config import load_settings
from app.vision.contracts import DetectionResult, FaceDetection, TrackingResult, TrackState
from app.vision.quality import FrameValidator, QualityAssessor, QualityConfig


def _sharp_textured_frame(
    frame_id: str = "f-1",
    session_id: str = "s-1",
    brightness: int = 128,
) -> FramePacket:
    rng = np.random.default_rng(42)
    noise = rng.integers(-45, 46, size=(200, 200, 3), dtype=np.int16)
    img = np.clip(brightness + noise, 0, 255).astype(np.uint8)
    # Add high-frequency checkerboard inside face ROI for high Laplacian variance
    for r in range(40, 140, 4):
        for c in range(40, 140, 4):
            if ((r + c) // 4) % 2 == 0:
                img[r : r + 2, c : c + 2] = np.clip(brightness + 70, 0, 255)
            else:
                img[r : r + 2, c : c + 2] = np.clip(brightness - 70, 0, 255)
    return FramePacket(
        frame_id=frame_id,
        session_id=session_id,
        timestamp_ns=1000,
        image_bgr=img,
        camera_id="cam-0",
        width=200,
        height=200,
        capture_status="OK",
    )


def _frontal_landmarks(
    rx: float = 65.0,
    ry: float = 75.0,
    lx: float = 115.0,
    ly: float = 75.0,
    nx: float = 90.0,
    ny: float = 95.0,
) -> np.ndarray:
    return np.array(
        [[rx, ry], [lx, ly], [nx, ny], [70.0, 118.0], [110.0, 118.0]],
        dtype=np.float32,
    )


def _active_track(
    frame_id: str = "f-1",
    session_id: str = "s-1",
    bbox: tuple[int, int, int, int] = (40, 40, 100, 100),
    landmarks: np.ndarray | None = None,
    frame_ids: list[str] | None = None,
    lost_frames: int = 0,
    status: str = "ACTIVE",
) -> TrackState:
    det = FaceDetection(
        bbox=bbox,
        landmarks_5pt=landmarks if landmarks is not None else _frontal_landmarks(),
        confidence=0.95,
        model_version="yunet-env-a",
    )
    return TrackState(
        track_id="trk-1",
        session_id=session_id,
        status=status,  # type: ignore[arg-type]
        detection=det,
        consecutive_frames=1,
        lost_frames=lost_frames,
        frame_ids=frame_ids if frame_ids is not None else [frame_id],
        first_seen_ns=1000,
        last_seen_ns=1000,
    )


def test_valid_high_quality_face_passes_and_is_deterministic() -> None:
    """Verify valid frontal sharp face passes and repeated runs are identical."""
    assert FrameValidator is QualityAssessor
    assessor = QualityAssessor.from_settings(load_settings())
    frame = _sharp_textured_frame()
    track = _active_track()
    trk_res = TrackingResult(
        session_id="s-1",
        frame_id="f-1",
        session_status="ACTIVE",
        active_track=track,
        evidence_valid=True,
    )
    r1 = assessor.assess_tracking(frame, trk_res)
    r2 = assessor.assess_tracking(frame, trk_res)
    assert r1.passed is True
    assert r1.reason_code is None
    assert r1.face_size_px == 100
    assert r1.pose_ok is True
    assert r1.blur_score == r2.blur_score
    assert r1.brightness == r2.brightness


def test_quality_rejects_small_blurry_dark_bright_and_low_contrast() -> None:
    """Verify QUA_002, QUA_003, and QUA_004 rejections on synthetic degraded frames."""
    assessor = QualityAssessor(QualityConfig())

    # Too small -> QUA_004
    r_small = assessor.assess(
        _sharp_textured_frame(),
        _active_track(bbox=(40, 40, 40, 40), landmarks=_frontal_landmarks(50, 55, 70, 55, 60, 65)),
    )
    assert r_small.passed is False
    assert r_small.reason_code == "QUA_004"

    # Blurry (macro-contrasted image blurred with Gaussian -> QUA_002, not QUA_003)
    blur_frame = _sharp_textured_frame()
    assert blur_frame.image_bgr is not None
    blur_base = np.full((200, 200, 3), 85, dtype=np.uint8)
    blur_base[:, 100:] = 175
    blur_frame.image_bgr = cv2.GaussianBlur(blur_base, (21, 21), 10.0)
    r_blur = assessor.assess(blur_frame, _active_track())
    assert r_blur.passed is False
    assert r_blur.reason_code == "QUA_002"

    # Underexposed & overexposed -> QUA_003
    r_dark = assessor.assess(_sharp_textured_frame(brightness=10), _active_track())
    assert r_dark.passed is False
    assert r_dark.reason_code == "QUA_003"

    r_bright = assessor.assess(_sharp_textured_frame(brightness=245), _active_track())
    assert r_bright.passed is False
    assert r_bright.reason_code == "QUA_003"

    # Low contrast flat gray -> QUA_003
    flat_img = np.full((200, 200, 3), 120, dtype=np.uint8)
    flat_pkt = FramePacket("f-1", "s-1", 1000, flat_img, "cam-0", 200, 200, "OK")
    r_flat = assessor.assess(flat_pkt, _active_track())
    assert r_flat.passed is False
    assert r_flat.reason_code == "QUA_003"


def test_pose_roll_yaw_asymmetry_and_reversed_eyes_rejected() -> None:
    """Verify 2D roll, 2D yaw asymmetry, coincident eyes, and reversed eyes fail QUA_004."""
    assessor = QualityAssessor(QualityConfig(max_roll_deg=20.0, max_yaw_asymmetry=0.4))
    frame = _sharp_textured_frame()

    # Excessive roll (~45 deg)
    r_roll = assessor.assess(
        frame,
        _active_track(landmarks=_frontal_landmarks(65, 65, 105, 105, 85, 95)),
    )
    assert r_roll.passed is False and r_roll.reason_code == "QUA_004"

    # Excessive yaw asymmetry (nose far right of eye midpoint)
    r_yaw = assessor.assess(
        frame,
        _active_track(landmarks=_frontal_landmarks(65, 75, 115, 75, 120, 95)),
    )
    assert r_yaw.passed is False and r_yaw.reason_code == "QUA_004"

    # Reversed eyes (dx <= 0)
    r_rev = assessor.assess(
        frame,
        _active_track(landmarks=_frontal_landmarks(115, 75, 65, 75, 90, 95)),
    )
    assert r_rev.passed is False and r_rev.reason_code == "QUA_004"


def test_historical_frame_replay_mismatched_session_and_inactive_tracks_rejected() -> None:
    """Verify historical frame_id replay, mismatched session, and lost/aborted tracks fail."""
    assessor = QualityAssessor(QualityConfig())
    frame_old = _sharp_textured_frame(frame_id="f-1", session_id="s-1")

    # Historical frame_ids=["f-1", "f-2"] when current frame is f-1 -> MUST FAIL QUA_001
    track_hist = _active_track(frame_id="f-2", frame_ids=["f-1", "f-2"])
    trk_res = TrackingResult(
        session_id="s-1",
        frame_id="f-2",
        session_status="ACTIVE",
        active_track=track_hist,
        evidence_valid=True,
    )
    r_replay = assessor.assess_tracking(frame_old, trk_res)
    assert r_replay.passed is False
    assert r_replay.reason_code == "QUA_001"

    # lost_frames > 0 -> rejected
    r_lost_tol = assessor.assess(frame_old, _active_track(frame_id="f-1", lost_frames=1))
    assert r_lost_tol.passed is False and r_lost_tol.reason_code == "QUA_001"

    # Mismatched session_id -> rejected
    r_sess = assessor.assess_tracking(
        _sharp_textured_frame(frame_id="f-1", session_id="other-sess"),
        TrackingResult("s-1", "f-1", "ACTIVE", _active_track("f-1", "s-1"), evidence_valid=True),
    )
    assert r_sess.passed is False and r_sess.reason_code == "QUA_001"

    # Multiple detections in DetectionResult -> rejected
    det_multi = DetectionResult(
        frame_id="f-1",
        detections=[_active_track().detection, _active_track().detection],  # type: ignore[list-item]
        face_count=2,
        inference_ms=1.0,
    )
    r_multi = assessor.assess_tracking(
        frame_old,
        TrackingResult("s-1", "f-1", "ACTIVE", _active_track("f-1", "s-1"), evidence_valid=True),
        detection_res=det_multi,
    )
    assert r_multi.passed is False and r_multi.reason_code == "QUA_001"


def test_quality_config_invalid_bounds() -> None:
    """Verify QualityConfig rejects invalid brightness/threshold bounds."""
    with pytest.raises(ValueError):
        QualityConfig(min_brightness=200.0, max_brightness=100.0)
    with pytest.raises(ValueError):
        QualityConfig(min_face_px=0)


def test_yaw_asymmetry_exact_boundary_and_near_zero_denominator() -> None:
    """Audit B: verify exact yaw_asymmetry threshold boundary and near-zero eye distance."""
    from app.vision.quality.metrics import compute_2d_pose_geometry

    # Eyes at x=60 and x=110 -> eye_dist=50, midpoint=85. max_yaw_asymmetry=0.35 -> 0.35*50=17.5
    assessor = QualityAssessor(QualityConfig(max_yaw_asymmetry=0.35))
    frame = _sharp_textured_frame()

    # Exact boundary: nx = 85 + 17.5 = 102.5 -> yaw_asym == 0.35 -> passes (strictly > rejects)
    lm_exact = _frontal_landmarks(60.0, 75.0, 110.0, 75.0, 102.5, 95.0)
    ok_exact, _, yaw_exact = compute_2d_pose_geometry(lm_exact, 5.0)
    assert ok_exact is True and yaw_exact == pytest.approx(0.35, abs=1e-6)
    r_exact = assessor.assess(frame, _active_track(landmarks=lm_exact))
    assert r_exact.passed is True
    assert r_exact.pose_ok is True

    # Just over boundary: nx = 102.6 -> yaw_asym = 0.352 > 0.35 -> QUA_004
    lm_over = _frontal_landmarks(60.0, 75.0, 110.0, 75.0, 102.6, 95.0)
    r_over = assessor.assess(frame, _active_track(landmarks=lm_over))
    assert r_over.passed is False
    assert r_over.reason_code == "QUA_004"

    # Near-zero denominator (eye_dist < min_eye_distance_px=5.0) -> geometry invalid
    lm_tiny = _frontal_landmarks(80.0, 75.0, 82.0, 75.0, 81.0, 80.0)
    ok, _, _ = compute_2d_pose_geometry(lm_tiny, min_eye_distance_px=5.0)
    assert ok is False
    r_tiny = assessor.assess(frame, _active_track(landmarks=lm_tiny))
    assert r_tiny.passed is False and r_tiny.reason_code == "QUA_004"

    # Invalid image dtype (float32 with NaN) -> QUA_001
    bad_frame = FramePacket(
        frame_id="f-nan",
        session_id="s-1",
        timestamp_ns=1000,
        image_bgr=np.full((200, 200, 3), np.nan, dtype=np.float32),  # type: ignore[arg-type]
        camera_id="cam-0",
        width=200,
        height=200,
        capture_status="OK",
    )
    r_bad = assessor.assess(bad_frame, _active_track(frame_id="f-nan"))
    assert r_bad.passed is False and r_bad.reason_code == "QUA_001"
    with pytest.raises(ValueError):
        QualityConfig(min_blur_var=0.0)
