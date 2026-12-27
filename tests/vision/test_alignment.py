"""PH-05 MOD-ALN unit and adversarial geometry tests (TEST-UNIT-ALN-01)."""

import math

import numpy as np
import pytest

from app.camera.contracts import FramePacket
from app.config import load_settings
from app.vision.alignment import CANONICAL_5PT_112, AlignmentConfig, AlignmentError, FaceAligner
from app.vision.contracts import FaceDetection


def _sample_frame(width: int = 200, height: int = 160) -> FramePacket:
    rng = np.random.default_rng(7)
    img = rng.integers(0, 256, size=(height, width, 3), dtype=np.uint8)
    return FramePacket(
        frame_id="f-aln-1",
        session_id="s-1",
        timestamp_ns=1000,
        image_bgr=img,
        camera_id="cam-0",
        width=width,
        height=height,
        capture_status="OK",
    )


def _canonical_like_detection() -> FaceDetection:
    # Translated + scaled canonical landmarks inside 200x160 frame
    lm = (CANONICAL_5PT_112 * 1.1 + np.array([30.0, 20.0], dtype=np.float32)).astype(np.float32)
    return FaceDetection(
        bbox=(30, 20, 120, 120),
        landmarks_5pt=lm,
        confidence=0.95,
        model_version="yunet-env-a",
    )


def test_alignment_deterministic_112x112_and_immutability() -> None:
    """Verify deterministic 112x112 uint8 BGR output and zero mutation of inputs."""
    aligner = FaceAligner.from_settings(load_settings())
    frame = _sample_frame()
    det = _canonical_like_detection()
    img_before = frame.image_bgr.tobytes()  # type: ignore[union-attr]
    lm_before = det.landmarks_5pt.tobytes()

    a1 = aligner.align(frame, det, track_id="trk-1")
    a2 = aligner.align(frame, det, track_id="trk-1")

    assert a1.crop_bgr.shape == (112, 112, 3)
    assert a1.crop_bgr.dtype == np.uint8
    assert a1.preprocessing_version == "align_5pt_112_v1"
    assert a1.max_reprojection_error_px < 1.0
    assert np.array_equal(a1.crop_bgr, a2.crop_bgr)
    assert frame.image_bgr.tobytes() == img_before  # type: ignore[union-attr]
    assert det.landmarks_5pt.tobytes() == lm_before


def test_alignment_rejects_swapped_eyes_swapped_mouth_and_mirroring() -> None:
    """Verify swapped eyes, swapped mouth, and horizontally mirrored landmarks fail ALN_001."""
    aligner = FaceAligner(AlignmentConfig())
    frame = _sample_frame()
    base = _canonical_like_detection().landmarks_5pt

    # 1. Swapped eyes (0 <-> 1) -> dx <= 0 -> ALN_001
    swapped_eyes = base.copy()
    swapped_eyes[[0, 1]] = swapped_eyes[[1, 0]]
    with pytest.raises(AlignmentError) as exc1:
        aligner.align(
            frame,
            FaceDetection((30, 20, 120, 120), swapped_eyes, 0.9, "v1"),
            "trk-1",
        )
    assert exc1.value.reason_code == "ALN_001"

    # 2. Swapped mouth corners (3 <-> 4) -> excessive reprojection error -> ALN_001
    swapped_mouth = base.copy()
    swapped_mouth[[3, 4]] = swapped_mouth[[4, 3]]
    with pytest.raises(AlignmentError) as exc2:
        aligner.align(
            frame,
            FaceDetection((30, 20, 120, 120), swapped_mouth, 0.9, "v1"),
            "trk-1",
        )
    assert exc2.value.reason_code == "ALN_001"

    # 3. Horizontal mirroring of all 5 landmarks -> ALN_001
    mirrored = base.copy()
    mirrored[:, 0] = 200.0 - mirrored[:, 0]
    with pytest.raises(AlignmentError) as exc3:
        aligner.align(
            frame,
            FaceDetection((30, 20, 120, 120), mirrored, 0.9, "v1"),
            "trk-1",
        )
    assert exc3.value.reason_code == "ALN_001"


def test_alignment_rejects_degenerate_non_finite_and_extreme_scale() -> None:
    """Verify coincident eyes, NaN landmarks, and extreme scale fail ALN_001."""
    aligner = FaceAligner(AlignmentConfig(min_scale=0.2, max_scale=5.0))
    frame = _sample_frame(400, 400)

    # Coincident eyes
    coincident = np.array([[50, 50], [50, 50], [50, 70], [40, 90], [60, 90]], dtype=np.float32)
    with pytest.raises(AlignmentError):
        aligner.align(frame, FaceDetection((10, 10, 100, 100), coincident, 0.9, "v1"), "trk-1")

    # Non-finite
    nan_lm = np.full((5, 2), math.nan, dtype=np.float32)
    with pytest.raises(AlignmentError):
        aligner.align(frame, FaceDetection((10, 10, 100, 100), nan_lm, 0.9, "v1"), "trk-1")

    # Extreme tiny scale (5px eye distance -> scale ~7x to reach 35px canonical -> > max_scale=5.0)
    tiny = (CANONICAL_5PT_112 * 0.145 + np.array([10.0, 10.0], dtype=np.float32)).astype(np.float32)
    with pytest.raises(AlignmentError):
        aligner.align(frame, FaceDetection((5, 5, 20, 20), tiny, 0.9, "v1"), "trk-1")


def test_alignment_rejects_excessive_reprojection_error_and_invalid_inliers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Audit C: verify excessive reprojection error and low LMEDS inlier mask rejection."""
    frame = _sample_frame(width=250, height=250)
    aligner = FaceAligner(AlignmentConfig(max_reprojection_error_px=2.0, min_inliers=4))

    # Shift nose/mouth far from rigid similarity geometry -> high reprojection error (> 2.0 px)
    skewed = (CANONICAL_5PT_112 + np.array([50.0, 50.0], dtype=np.float32)).astype(np.float32)
    skewed[2] = np.array([125.0, 140.0], dtype=np.float32)
    with pytest.raises(AlignmentError, match="reprojection"):
        aligner.align(frame, FaceDetection((40, 40, 120, 120), skewed, 0.95, "v1"), "trk-1")

    # Mock estimateAffinePartial2D returning too few inliers (< min_inliers=4)
    import cv2

    valid_lm = (CANONICAL_5PT_112 + np.array([50.0, 50.0], dtype=np.float32)).astype(np.float32)
    monkeypatch.setattr(
        cv2,
        "estimateAffinePartial2D",
        lambda *args, **kwargs: (
            np.array([[1.0, 0.0, -50.0], [0.0, 1.0, -50.0]], dtype=np.float64),
            np.array([[1], [1], [0], [0], [0]], dtype=np.uint8),
        ),
    )
    with pytest.raises(AlignmentError, match="inlier"):
        aligner.align(frame, FaceDetection((40, 40, 120, 120), valid_lm, 0.95, "v1"), "trk-1")
