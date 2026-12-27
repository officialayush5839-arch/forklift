"""MiniFASNetV2 cv2.dnn backend and face-plus-context crop extraction (PH-08)."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np

from app.liveness.contracts import LivenessError


def extract_face_context_crop(
    image_bgr: np.ndarray,
    bbox: tuple[int, int, int, int],
    scale: float = 2.7,
    output_size: tuple[int, int] = (80, 80),
) -> np.ndarray:
    """Derive 80x80 face+context BGR crop from original frame & bbox (distinct from PH-05 align)."""
    img_h, img_w = int(image_bgr.shape[0]), int(image_bgr.shape[1])
    x, y, w, h = bbox
    if w <= 0 or h <= 0 or img_w <= 0 or img_h <= 0:
        raise LivenessError(
            reason_code="LIV_002",
            user_message="Invalid dimensions for liveness context crop",
            detail="Frame or bbox dimensions must be positive",
        )

    eff_scale = min(scale, (img_w - 1) / float(w), (img_h - 1) / float(h))
    eff_scale = max(1.0, eff_scale)

    cx = x + w / 2.0
    cy = y + h / 2.0
    new_w = w * eff_scale
    new_h = h * eff_scale

    x1 = max(0, int(round(cx - new_w / 2.0)))
    y1 = max(0, int(round(cy - new_h / 2.0)))
    x2 = min(img_w - 1, int(round(cx + new_w / 2.0)))
    y2 = min(img_h - 1, int(round(cy + new_h / 2.0)))

    crop = image_bgr[y1 : y2 + 1, x1 : x2 + 1]
    if crop.size == 0:
        raise LivenessError(
            reason_code="LIV_002",
            user_message="Empty liveness context crop",
            detail="Computed context crop is empty",
        )
    return cv2.resize(crop, output_size, interpolation=cv2.INTER_LINEAR)


class MiniFASNetBackend:
    """Offline MiniFASNetV2 ONNX backend via OpenCV DNN (cv2.dnn.readNetFromONNX)."""

    def __init__(self, live_class_index: int = 1) -> None:
        self._live_class_index = live_class_index
        self._net: cv2.dnn.Net | None = None

    def load(self, model_path: str) -> None:
        try:
            net = cv2.dnn.readNetFromONNX(model_path)
            if net is None:
                raise RuntimeError("readNetFromONNX returned None")
            net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
            net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)
            self._net = net
        except Exception as exc:
            self._net = None
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model initialization failed",
                detail="Failed to initialize MiniFASNet ONNX via OpenCV DNN",
            ) from exc

    def is_ready(self) -> bool:
        return self._net is not None

    def predict_live_prob(self, context_crop_bgr: np.ndarray) -> float:
        if self._net is None:
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model not loaded",
                detail="MiniFASNetBackend is not initialized",
            )
        try:
            # NCHW float32 BGR [0, 255] matching MiniFASNetV2 PyTorch/ONNX preprocessing
            blob = np.transpose(context_crop_bgr.astype(np.float32), (2, 0, 1))[None, ...]
            self._net.setInput(blob)
            logits = np.asarray(self._net.forward(), dtype=np.float64).reshape(-1)
        except Exception as exc:
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness inference failed",
                detail="MiniFASNet forward pass raised an exception",
            ) from exc

        if logits.shape != (3,) or not np.isfinite(logits).all():
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Invalid liveness model output",
                detail=f"Expected finite (3,) logits, got {logits.shape}",
            )
        shifted = logits - np.max(logits)
        probs = np.exp(shifted) / np.sum(np.exp(shifted))
        live_prob = float(probs[self._live_class_index])
        if not np.isfinite(live_prob) or not (0.0 <= live_prob <= 1.0):
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Invalid liveness probability",
                detail="Computed probability out of [0.0, 1.0]",
            )
        return live_prob

    def close(self) -> None:
        self._net = None


class FakeLivenessBackend:
    """Deterministic fake backend for hardware/model-independent PH-08 unit tests."""

    def __init__(
        self,
        scores: Sequence[float | Exception] = (),
        fail_on_load: bool = False,
    ) -> None:
        self._scores = list(scores)
        self._fail_on_load = fail_on_load
        self._ready = False
        self._index = 0
        self.close_calls = 0

    def load(self, model_path: str) -> None:
        if self._fail_on_load:
            self._ready = False
            raise RuntimeError("Simulated liveness backend load failure")
        self._ready = True

    def is_ready(self) -> bool:
        return self._ready

    def predict_live_prob(self, context_crop_bgr: np.ndarray) -> float:
        if not self._ready:
            raise LivenessError(
                reason_code="LIV_004",
                user_message="Liveness model not loaded",
                detail="FakeLivenessBackend is not loaded",
            )
        if not self._scores:
            raise LivenessError(
                reason_code="LIV_004",
                user_message="No fake liveness scores configured",
                detail="FakeLivenessBackend scores empty",
            )
        item = self._scores[min(self._index, len(self._scores) - 1)]
        self._index += 1
        if isinstance(item, Exception):
            raise item
        return float(item)

    def close(self) -> None:
        self.close_calls += 1
        self._ready = False
