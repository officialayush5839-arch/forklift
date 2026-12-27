"""SFace and deterministic fake recognition backends for MOD-REC (PH-07)."""

from __future__ import annotations

from collections.abc import Sequence

import cv2
import numpy as np

from app.recognition.contracts import RecognitionError


class SFaceBackend:
    """OpenCV FaceRecognizerSF offline CPU backend (FG-DEC-013 PROPOSED)."""

    def __init__(self) -> None:
        self._recognizer: object | None = None

    def load(self, model_path: str) -> None:
        if not hasattr(cv2, "FaceRecognizerSF"):
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Face recognition backend unavailable",
                detail="OpenCV build does not expose cv2.FaceRecognizerSF",
            )
        try:
            rec = cv2.FaceRecognizerSF.create(model_path, "")
            if rec is None:
                raise RuntimeError("FaceRecognizerSF.create returned None")
            self._recognizer = rec
        except Exception as exc:
            self._recognizer = None
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model initialization failed",
                detail="Failed to initialize SFace backend",
            ) from exc

    def is_ready(self) -> bool:
        return self._recognizer is not None

    def extract_raw(self, crop_bgr: np.ndarray) -> np.ndarray:
        if self._recognizer is None:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model not loaded",
                detail="SFaceBackend is not initialized",
            )
        try:
            feat = self._recognizer.feature(crop_bgr)  # type: ignore[attr-defined]
        except Exception as exc:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Feature extraction failed",
                detail="SFace feature() raised an exception",
            ) from exc
        if feat is None:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Feature extraction failed",
                detail="SFace feature() returned None",
            )
        return np.asarray(feat).reshape(-1)

    def close(self) -> None:
        self._recognizer = None


class FakeRecognitionBackend:
    """Deterministic fake backend for hardware/model-independent PH-07 unit tests."""

    def __init__(
        self,
        outputs: Sequence[np.ndarray | Exception] = (),
        fail_on_load: bool = False,
    ) -> None:
        self._outputs = list(outputs)
        self._fail_on_load = fail_on_load
        self._ready = False
        self._index = 0
        self.close_calls = 0

    def load(self, model_path: str) -> None:
        if self._fail_on_load:
            self._ready = False
            raise RuntimeError("Simulated recognition backend load failure")
        self._ready = True

    def is_ready(self) -> bool:
        return self._ready

    def extract_raw(self, crop_bgr: np.ndarray) -> np.ndarray:
        if not self._ready:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="Recognition model not loaded",
                detail="FakeRecognitionBackend is not loaded",
            )
        if not self._outputs:
            raise RecognitionError(
                reason_code="REC_003",
                user_message="No fake outputs configured",
                detail="FakeRecognitionBackend outputs empty",
            )
        item = self._outputs[min(self._index, len(self._outputs) - 1)]
        self._index += 1
        if isinstance(item, Exception):
            raise item
        return item

    def close(self) -> None:
        self.close_calls += 1
        self._ready = False
