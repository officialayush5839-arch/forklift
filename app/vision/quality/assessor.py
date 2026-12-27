"""MOD-QUA QualityAssessor (FrameValidator) implementation (PH-05)."""

import math
import time

import cv2
import numpy as np

from app.camera.contracts import FramePacket
from app.config import AppSettings
from app.logging import get_logger
from app.vision.contracts import DetectionResult, TrackingResult, TrackState
from app.vision.quality.contracts import QualityConfig, QualityResult
from app.vision.quality.metrics import (
    compute_2d_pose_geometry,
    compute_blur_laplacian,
    compute_brightness_contrast,
)


class QualityAssessor:
    """Evaluates face-crop suitability strictly after MOD-DET and MOD-TRK."""

    def __init__(
        self,
        config: QualityConfig | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or QualityConfig()
        self._logger = get_logger("MOD-QUA", software_version=software_version)

    @classmethod
    def from_settings(cls, settings: AppSettings) -> "QualityAssessor":
        """Build QualityAssessor from single-source AppSettings."""
        cfg = QualityConfig(
            min_face_px=settings.quality_min_face_px,
            min_blur_var=settings.quality_min_blur_var,
            min_brightness=settings.quality_min_brightness,
            max_brightness=settings.quality_max_brightness,
            min_contrast=settings.quality_min_contrast,
            max_roll_deg=settings.quality_max_roll_deg,
            max_yaw_asymmetry=settings.quality_max_yaw_asymmetry,
            min_eye_distance_px=settings.quality_min_eye_distance_px,
        )
        return cls(config=cfg, software_version=settings.app_version)

    def assess_tracking(
        self,
        frame: FramePacket,
        tracking: TrackingResult,
        detection_res: DetectionResult | None = None,
    ) -> QualityResult:
        """Validate strict current-frame detection-track-frame association and assess quality."""
        t0 = time.perf_counter()
        if detection_res is not None and (
            detection_res.frame_id != frame.frame_id or detection_res.face_count != 1
        ):
            return self._fail(
                frame.frame_id,
                tracking.active_track.track_id if tracking.active_track else "",
                "QUA_001",
                ["detection_frame_or_count_mismatch"],
                t0,
            )

        if (
            not tracking.evidence_valid
            or tracking.session_status != "ACTIVE"
            or tracking.active_track is None
        ):
            return self._fail(
                frame.frame_id,
                tracking.active_track.track_id if tracking.active_track else "",
                "QUA_001",
                [f"invalid_tracking_state:{tracking.session_status}"],
                t0,
            )

        track = tracking.active_track
        if tracking.frame_id != frame.frame_id:
            return self._fail(
                frame.frame_id,
                track.track_id,
                "QUA_001",
                ["tracking_frame_id_mismatch"],
                t0,
            )
        if frame.session_id is not None and (
            frame.session_id != tracking.session_id or frame.session_id != track.session_id
        ):
            return self._fail(
                frame.frame_id,
                track.track_id,
                "QUA_001",
                ["session_id_mismatch"],
                t0,
            )
        return self.assess(frame, track)

    def assess(self, frame: FramePacket, track: TrackState) -> QualityResult:
        """Assess quality of an ACTIVE TrackState bound to the current FramePacket."""
        t0 = time.perf_counter()
        if (
            frame.capture_status != "OK"
            or frame.image_bgr is None
            or not isinstance(frame.image_bgr, np.ndarray)
            or frame.image_bgr.ndim != 3
            or frame.image_bgr.shape[2] != 3
            or frame.image_bgr.dtype != np.uint8
            or frame.image_bgr.size == 0
        ):
            return self._fail(frame.frame_id, track.track_id, "QUA_001", ["invalid_frame"], t0)

        if (
            track.status != "ACTIVE"
            or track.detection is None
            or track.lost_frames != 0
            or not track.frame_ids
            or track.frame_ids[-1] != frame.frame_id
        ):
            return self._fail(
                frame.frame_id, track.track_id, "QUA_001", ["stale_or_inactive_track"], t0
            )

        det = track.detection
        x, y, w, h = det.bbox
        img_h, img_w = int(frame.image_bgr.shape[0]), int(frame.image_bgr.shape[1])
        if x < 0 or y < 0 or w <= 0 or h <= 0 or (x + w) > img_w or (y + h) > img_h:
            return self._fail(frame.frame_id, track.track_id, "QUA_004", ["bbox_out_of_bounds"], t0)

        face_size_px = min(w, h)
        roi_bgr = frame.image_bgr[y : y + h, x : x + w]
        if roi_bgr.size == 0:
            return self._fail(frame.frame_id, track.track_id, "QUA_004", ["empty_roi"], t0)

        gray = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY)
        blur_score = compute_blur_laplacian(gray)
        brightness, contrast = compute_brightness_contrast(gray)
        if not (
            math.isfinite(blur_score) and math.isfinite(brightness) and math.isfinite(contrast)
        ):
            return self._fail(frame.frame_id, track.track_id, "QUA_001", ["non_finite_metrics"], t0)

        geom_ok, roll_deg, yaw_asym = compute_2d_pose_geometry(
            det.landmarks_5pt,
            self._config.min_eye_distance_px,
        )
        lm = det.landmarks_5pt
        lm_in_bounds = bool(
            geom_ok
            and (lm[:, 0] >= 0).all()
            and (lm[:, 0] <= img_w).all()
            and (lm[:, 1] >= 0).all()
            and (lm[:, 1] <= img_h).all()
        )
        pose_ok = bool(
            lm_in_bounds
            and abs(roll_deg) <= self._config.max_roll_deg
            and yaw_asym <= self._config.max_yaw_asymmetry
        )

        reasons: list[str] = []
        primary_code: str | None = None

        if face_size_px < self._config.min_face_px:
            reasons.append("face_too_small")
            primary_code = primary_code or "QUA_004"
        if not pose_ok:
            reasons.append("pose_or_landmarks_out_of_bounds")
            primary_code = primary_code or "QUA_004"
        if brightness < self._config.min_brightness or brightness > self._config.max_brightness:
            reasons.append("brightness_out_of_range")
            primary_code = primary_code or "QUA_003"
        if contrast < self._config.min_contrast:
            reasons.append("contrast_too_low")
            primary_code = primary_code or "QUA_003"
        if blur_score < self._config.min_blur_var:
            reasons.append("blur_below_threshold")
            primary_code = primary_code or "QUA_002"

        passed = len(reasons) == 0
        duration_ms = (time.perf_counter() - t0) * 1000.0
        return QualityResult(
            passed=passed,
            frame_id=frame.frame_id,
            track_id=track.track_id,
            reason_code=primary_code,
            rejection_reasons=reasons,
            blur_score=blur_score,
            brightness=brightness,
            contrast=contrast,
            face_size_px=face_size_px,
            pose_ok=pose_ok,
            duration_ms=duration_ms,
            config_version=self._config.config_version,
        )

    def _fail(
        self,
        frame_id: str,
        track_id: str,
        reason_code: str,
        reasons: list[str],
        t0: float,
    ) -> QualityResult:
        return QualityResult(
            passed=False,
            frame_id=frame_id,
            track_id=track_id,
            reason_code=reason_code,
            rejection_reasons=reasons,
            duration_ms=(time.perf_counter() - t0) * 1000.0,
            config_version=self._config.config_version,
        )


FrameValidator = QualityAssessor
