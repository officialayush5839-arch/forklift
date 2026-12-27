"""Deterministic image-quality and 2D geometric pose heuristics for MOD-QUA (PH-05)."""

import math

import cv2
import numpy as np


def compute_blur_laplacian(gray_roi: np.ndarray) -> float:
    """Compute variance of the Laplacian on a grayscale ROI (higher = sharper)."""
    lap = cv2.Laplacian(gray_roi, cv2.CV_64F)
    return float(lap.var())


def compute_brightness_contrast(gray_roi: np.ndarray) -> tuple[float, float]:
    """Compute mean intensity [0, 255] and std-dev contrast on a grayscale ROI."""
    return float(gray_roi.mean()), float(gray_roi.std())


def compute_2d_pose_geometry(
    landmarks_5pt: np.ndarray,
    min_eye_distance_px: float,
) -> tuple[bool, float, float]:
    """Compute 2D eye-roll (deg) and 2D nose-eye horizontal asymmetry ratio.

    Explicitly a 2D geometric heuristic using YuNet landmarks [0: right_eye,
    1: left_eye, 2: nose], NOT 3D head pose estimation.
    Returns (geometry_valid, roll_deg, yaw_asymmetry).
    """
    if not isinstance(landmarks_5pt, np.ndarray) or landmarks_5pt.shape != (5, 2):
        return False, 0.0, 0.0
    if not np.isfinite(landmarks_5pt).all():
        return False, 0.0, 0.0

    rx, ry = float(landmarks_5pt[0, 0]), float(landmarks_5pt[0, 1])
    lx, ly = float(landmarks_5pt[1, 0]), float(landmarks_5pt[1, 1])
    nx = float(landmarks_5pt[2, 0])

    dx = lx - rx
    dy = ly - ry
    if dx <= 0.0:
        # Reversed or vertically stacked eye landmarks
        return False, 0.0, 0.0

    eye_dist = math.hypot(dx, dy)
    if not math.isfinite(eye_dist) or eye_dist < min_eye_distance_px:
        return False, 0.0, 0.0

    roll_deg = math.degrees(math.atan2(dy, dx))
    eye_mid_x = 0.5 * (rx + lx)
    yaw_asym = abs(nx - eye_mid_x) / eye_dist
    if not (math.isfinite(roll_deg) and math.isfinite(yaw_asym)):
        return False, 0.0, 0.0

    return True, roll_deg, yaw_asym
