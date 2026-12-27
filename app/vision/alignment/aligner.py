"""MOD-ALN FaceAligner implementation using LMEDS 4-DOF similarity transform (PH-05)."""

import math
import time

import cv2
import numpy as np

from app.camera.contracts import FramePacket
from app.config import AppSettings
from app.logging import get_logger
from app.vision.alignment.contracts import (
    CANONICAL_5PT_112,
    AlignedFace,
    AlignmentConfig,
    AlignmentError,
)
from app.vision.contracts import FaceDetection


class FaceAligner:
    """Produces deterministic 112x112 BGR crops aligned to canonical 5-pt coordinates."""

    def __init__(
        self,
        config: AlignmentConfig | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or AlignmentConfig()
        self._logger = get_logger("MOD-ALN", software_version=software_version)

    @classmethod
    def from_settings(cls, settings: AppSettings) -> "FaceAligner":
        """Build FaceAligner from single-source AppSettings."""
        cfg = AlignmentConfig(
            preprocessing_version=settings.alignment_version,
            min_eye_distance_px=settings.quality_min_eye_distance_px,
        )
        return cls(config=cfg, software_version=settings.app_version)

    def align(
        self,
        frame: FramePacket,
        detection: FaceDetection,
        track_id: str,
    ) -> AlignedFace:
        """Estimate forward similarity transform src -> dst and warp without mutating inputs."""
        t0 = time.perf_counter()
        if not track_id or not track_id.strip():
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Invalid track identifier",
                detail="track_id must not be blank",
            )
        if (
            frame.capture_status != "OK"
            or frame.image_bgr is None
            or not isinstance(frame.image_bgr, np.ndarray)
            or frame.image_bgr.ndim != 3
            or frame.image_bgr.shape[2] != 3
            or frame.image_bgr.dtype != np.uint8
            or frame.image_bgr.size == 0
        ):
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Invalid source frame for alignment",
                detail="Frame failed BGR uint8 validation",
            )

        lm = np.asarray(detection.landmarks_5pt, dtype=np.float32)
        if lm.shape != (5, 2) or not np.isfinite(lm).all():
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Degenerate face landmarks",
                detail="landmarks_5pt must be finite with shape (5, 2)",
            )

        img_h, img_w = int(frame.image_bgr.shape[0]), int(frame.image_bgr.shape[1])
        if (
            (lm[:, 0] < 0).any()
            or (lm[:, 0] > img_w).any()
            or (lm[:, 1] < 0).any()
            or (lm[:, 1] > img_h).any()
        ):
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Landmarks out of frame bounds",
                detail="landmarks_5pt exceed source frame dimensions",
            )

        dx = float(lm[1, 0] - lm[0, 0])
        dy = float(lm[1, 1] - lm[0, 1])
        eye_dist = math.hypot(dx, dy)
        if dx <= 0.0 or eye_dist < self._config.min_eye_distance_px:
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Degenerate or reversed eye landmarks",
                detail="Eye landmarks are coincident, too close, or horizontally reversed",
            )

        dst_pts = self._scaled_canonical_points()
        matrix, inliers = cv2.estimateAffinePartial2D(lm, dst_pts, method=cv2.LMEDS)
        if matrix is None or matrix.shape != (2, 3) or not np.isfinite(matrix).all():
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Affine estimation failed",
                detail="estimateAffinePartial2D returned invalid matrix",
            )

        if (
            inliers is None
            or inliers.shape[0] != 5
            or int(inliers.sum()) < self._config.min_inliers
        ):
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Insufficient landmark inliers",
                detail="LMEDS inlier count below configured minimum",
            )

        scale = math.hypot(float(matrix[0, 0]), float(matrix[0, 1]))
        det_2x2 = float(matrix[0, 0] * matrix[1, 1] - matrix[0, 1] * matrix[1, 0])
        if det_2x2 <= 1e-6 or not (self._config.min_scale <= scale <= self._config.max_scale):
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Degenerate affine scale or reflection",
                detail=f"Invalid similarity transform scale={scale:.4f}, det={det_2x2:.6f}",
            )

        max_err = self._compute_max_reprojection_error(lm, dst_pts, matrix)
        if not math.isfinite(max_err) or max_err > self._config.max_reprojection_error_px:
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Landmark reprojection error exceeded threshold",
                detail=f"Max reprojection error {max_err:.2f}px exceeds limit",
            )

        out_w, out_h = self._config.output_size
        crop = cv2.warpAffine(
            frame.image_bgr,
            matrix,
            (out_w, out_h),
            flags=cv2.INTER_LINEAR,
            borderMode=cv2.BORDER_REFLECT_101,
        )
        if (
            crop is None
            or crop.shape != (out_h, out_w, 3)
            or crop.dtype != np.uint8
            or crop.size == 0
            or not np.isfinite(crop).all()
        ):
            raise AlignmentError(
                reason_code="ALN_001",
                user_message="Alignment warp produced invalid output",
                detail="warpAffine output failed shape/dtype/finiteness check",
            )

        return AlignedFace(
            frame_id=frame.frame_id,
            track_id=track_id,
            crop_bgr=crop,
            preprocessing_version=self._config.preprocessing_version,
            max_reprojection_error_px=max_err,
            duration_ms=(time.perf_counter() - t0) * 1000.0,
        )

    def _scaled_canonical_points(self) -> np.ndarray:
        out_w, out_h = self._config.output_size
        if (out_w, out_h) == (112, 112):
            return CANONICAL_5PT_112.copy()
        scale_xy = np.array([out_w / 112.0, out_h / 112.0], dtype=np.float32)
        return (CANONICAL_5PT_112 * scale_xy).astype(np.float32)

    @staticmethod
    def _compute_max_reprojection_error(
        src_pts: np.ndarray,
        dst_pts: np.ndarray,
        matrix: np.ndarray,
    ) -> float:
        ones = np.ones((src_pts.shape[0], 1), dtype=np.float64)
        hom = np.hstack([src_pts.astype(np.float64), ones])
        projected = hom @ matrix.T
        diffs = projected - dst_pts.astype(np.float64)
        dists = np.hypot(diffs[:, 0], diffs[:, 1])
        return float(dists.max())
