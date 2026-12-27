"""MOD-DET FaceDetector implementation with SHA-256 verification and strict output checks."""

import hashlib
import math
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from app.camera.contracts import FramePacket
from app.logging import get_logger
from app.vision.contracts import (
    DetectionResult,
    DetectorBackend,
    DetectorConfig,
    DetectorError,
    FaceDetection,
)

RawDetection = tuple[tuple[int, int, int, int], np.ndarray, float]


def compute_file_sha256(path: Path) -> str:
    """Compute lowercase SHA-256 hex digest of a local model file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


class YuNetDetectorBackend:
    """OpenCV FaceDetectorYN (YuNet ONNX) backend with lazy cv2 import."""

    def __init__(self) -> None:
        self._detector: Any = None
        self._input_size: tuple[int, int] = (320, 320)

    def load(
        self,
        model_path: str,
        input_size: tuple[int, int],
        conf_threshold: float,
        nms_threshold: float,
    ) -> None:
        import cv2

        detector: Any = None
        try:
            detector = cv2.FaceDetectorYN.create(
                model=model_path,
                config="",
                input_size=input_size,
                score_threshold=conf_threshold,
                nms_threshold=nms_threshold,
                top_k=5000,
            )
            if detector is None:
                raise DetectorError(
                    reason_code="DET_003",
                    user_message="Face detector initialization failed",
                    detail="cv2.FaceDetectorYN.create returned None",
                )
            self._detector = detector
            self._input_size = input_size
        except DetectorError:
            raise
        except Exception as exc:
            self._detector = None
            raise DetectorError(
                reason_code="DET_003",
                user_message="Face detector initialization failed",
                detail="Unexpected error initializing YuNet backend",
            ) from exc

    def is_ready(self) -> bool:
        return self._detector is not None

    def detect(self, image_bgr: np.ndarray) -> list[RawDetection]:
        if self._detector is None:
            raise DetectorError(
                reason_code="DET_003",
                user_message="Face detector not loaded",
                detail="YuNet backend is not initialized",
            )
        h, w = int(image_bgr.shape[0]), int(image_bgr.shape[1])
        if (w, h) != self._input_size:
            self._detector.setInputSize((w, h))
            self._input_size = (w, h)
        _ok, faces = self._detector.detect(image_bgr)
        if faces is None:
            return []
        results: list[RawDetection] = []
        for row in faces:
            x, y, bw, bh = (
                int(round(row[0])),
                int(round(row[1])),
                int(round(row[2])),
                int(round(row[3])),
            )
            # Clamp YuNet anchor-box predictions to valid frame bounds [0, w] x [0, h]
            x1 = max(0, x)
            y1 = max(0, y)
            x2 = min(w, x + bw)
            y2 = min(h, y + bh)
            cw = x2 - x1
            ch = y2 - y1
            if cw <= 0 or ch <= 0:
                continue
            landmarks = np.asarray(row[4:14], dtype=np.float32).reshape(5, 2)
            conf = float(row[14])
            results.append(((x1, y1, cw, ch), landmarks, conf))
        return results

    def close(self) -> None:
        self._detector = None


class FakeDetectorBackend:
    """Deterministic fake detector backend for hardware-independent PH-04 tests."""

    def __init__(
        self,
        outputs: Sequence[list[RawDetection] | Exception] = (),
        fail_on_load: bool = False,
        on_detect: Callable[[np.ndarray], None] | None = None,
    ) -> None:
        self._outputs = list(outputs)
        self._fail_on_load = fail_on_load
        self._on_detect = on_detect
        self._ready = False
        self._index = 0
        self.load_calls = 0
        self.close_calls = 0

    def load(
        self,
        model_path: str,
        input_size: tuple[int, int],
        conf_threshold: float,
        nms_threshold: float,
    ) -> None:
        self.load_calls += 1
        if self._fail_on_load:
            raise DetectorError(
                reason_code="DET_003",
                user_message="Face detector initialization failed",
                detail="FakeDetectorBackend configured to fail on load",
            )
        self._ready = True

    def is_ready(self) -> bool:
        return self._ready

    def detect(self, image_bgr: np.ndarray) -> list[RawDetection]:
        if not self._ready:
            raise DetectorError(
                reason_code="DET_003",
                user_message="Face detector not loaded",
                detail="FakeDetectorBackend is not loaded",
            )
        if self._on_detect is not None:
            self._on_detect(image_bgr)
        if self._index >= len(self._outputs):
            return []
        item = self._outputs[self._index]
        self._index += 1
        if isinstance(item, Exception):
            raise item
        return item

    def close(self) -> None:
        self.close_calls += 1
        self._ready = False


class FaceDetector:
    """MOD-DET face detector enforcing SHA-256 verification and strict output contracts."""

    def __init__(
        self,
        config: DetectorConfig | None = None,
        backend: DetectorBackend | None = None,
        software_version: str = "0.1.0",
    ) -> None:
        self._config = config or DetectorConfig()
        self._backend: DetectorBackend = backend or YuNetDetectorBackend()
        self._logger = get_logger("MOD-DET", software_version=software_version)

    def load(self, model_path: str, sha256: str) -> None:
        """Verify local model SHA-256 before activating backend (DET_003 on failure)."""
        if not model_path or not model_path.strip():
            raise DetectorError(
                reason_code="DET_003",
                user_message="Detector model unavailable",
                detail="model_path must not be blank",
            )
        expected_sha = sha256.strip().lower()
        if len(expected_sha) != 64 or any(c not in "0123456789abcdef" for c in expected_sha):
            raise DetectorError(
                reason_code="DET_003",
                user_message="Detector model checksum invalid",
                detail="Expected 64-character hexadecimal SHA-256 digest",
            )

        path = Path(model_path)
        if not path.is_file():
            self._logger.error(
                "Detector model file missing",
                extra={"event_type": "SystemEvent", "reason_code": "DET_003"},
            )
            raise DetectorError(
                reason_code="DET_003",
                user_message="Detector model unavailable",
                detail="Configured detector model file does not exist",
            )

        actual_sha = compute_file_sha256(path)
        if actual_sha != expected_sha:
            self._logger.error(
                "Detector model SHA-256 mismatch",
                extra={"event_type": "SystemEvent", "reason_code": "DET_003"},
            )
            raise DetectorError(
                reason_code="DET_003",
                user_message="Detector model integrity check failed",
                detail="Detector model SHA-256 digest mismatch",
            )

        try:
            self._backend.load(
                model_path=str(path),
                input_size=self._config.input_size,
                conf_threshold=self._config.conf_threshold,
                nms_threshold=self._config.nms_threshold,
            )
            if not self._backend.is_ready():
                raise DetectorError(
                    reason_code="DET_003",
                    user_message="Detector initialization failed",
                    detail="Backend reported not ready after load()",
                )
            self._logger.info(
                "Detector model loaded and SHA-256 verified",
                extra={
                    "event_type": "SystemEvent",
                    "model_version": self._config.model_version,
                },
            )
        except DetectorError:
            self.close()
            raise
        except Exception as exc:
            self.close()
            self._logger.error(
                "Detector backend load failed",
                exc_info=exc,
                extra={"event_type": "SystemEvent", "reason_code": "DET_003"},
            )
            raise DetectorError(
                reason_code="DET_003",
                user_message="Detector initialization failed",
                detail="Detector backend failed to initialize",
            ) from exc

    def is_ready(self) -> bool:
        return self._backend.is_ready()

    def detect(self, frame: FramePacket) -> DetectionResult:
        """Run face detection on a valid FramePacket without mutating frame.image_bgr."""
        if not self.is_ready():
            raise DetectorError(
                reason_code="DET_003",
                user_message="Face detector not ready",
                detail="FaceDetector.detect() called before successful load()",
            )
        if frame.capture_status != "OK" or frame.image_bgr is None:
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid camera frame",
                detail=f"Cannot detect on frame with capture_status={frame.capture_status}",
            )
        image = frame.image_bgr
        if (
            not isinstance(image, np.ndarray)
            or image.ndim != 3
            or image.shape[2] != 3
            or image.size == 0
            or image.dtype != np.uint8
        ):
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid camera frame",
                detail="Frame image_bgr failed BGR uint8 validation",
            )

        frame_h, frame_w = int(image.shape[0]), int(image.shape[1])
        read_view = image.view()
        read_view.flags.writeable = False

        t0 = time.perf_counter()
        try:
            raw_detections = self._backend.detect(read_view)
        except DetectorError:
            raise
        except Exception as exc:
            self._logger.error(
                "Detector inference exception",
                exc_info=exc,
                extra={"event_type": "SystemEvent", "reason_code": "DET_004"},
            )
            raise DetectorError(
                reason_code="DET_004",
                user_message="Face detection failed",
                detail="Detector inference raised an unexpected exception",
            ) from exc
        inference_ms = (time.perf_counter() - t0) * 1000.0

        validated: list[FaceDetection] = []
        for bbox, landmarks, conf in raw_detections:
            validated.append(
                self._validate_detection(
                    bbox=bbox,
                    landmarks=landmarks,
                    conf=conf,
                    frame_w=frame_w,
                    frame_h=frame_h,
                )
            )

        return DetectionResult(
            frame_id=frame.frame_id,
            detections=validated,
            face_count=len(validated),
            inference_ms=inference_ms,
        )

    def _validate_detection(
        self,
        bbox: tuple[int, int, int, int],
        landmarks: np.ndarray,
        conf: float,
        frame_w: int,
        frame_h: int,
    ) -> FaceDetection:
        if not math.isfinite(conf) or not (0.0 <= conf <= 1.0):
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid detector output",
                detail="Detection confidence must be finite and within [0.0, 1.0]",
            )
        x, y, w, h = bbox
        if not all(isinstance(v, int) for v in (x, y, w, h)):
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid detector output",
                detail="Bounding box coordinates must be integers",
            )
        if x < 0 or y < 0 or w <= 0 or h <= 0 or (x + w) > frame_w or (y + h) > frame_h:
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid detector output",
                detail="Bounding box out of frame bounds or non-positive",
            )
        lm = np.asarray(landmarks, dtype=np.float32)
        if lm.shape != (5, 2) or not np.isfinite(lm).all():
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid detector output",
                detail="Landmarks must be finite with shape (5, 2)",
            )
        if (
            (lm[:, 0] < 0).any()
            or (lm[:, 0] > frame_w).any()
            or (lm[:, 1] < 0).any()
            or (lm[:, 1] > frame_h).any()
        ):
            raise DetectorError(
                reason_code="DET_004",
                user_message="Invalid detector output",
                detail="Landmarks exceed frame bounds",
            )
        return FaceDetection(
            bbox=(x, y, w, h),
            landmarks_5pt=lm.copy(),
            confidence=float(conf),
            model_version=self._config.model_version,
        )

    def close(self) -> None:
        """Idempotent detector cleanup."""
        try:
            self._backend.close()
        except Exception as exc:
            self._logger.warning(
                "Exception during detector close",
                exc_info=exc,
                extra={"event_type": "SystemEvent"},
            )
