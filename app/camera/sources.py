"""Camera source implementations: OpenCV VideoCapture and deterministic FakeCameraSource."""

from collections.abc import Callable, Sequence
from typing import Any

import numpy as np

from app.camera.contracts import CameraError


class OpenCVCameraSource:
    """Physical laptop camera source backed by OpenCV VideoCapture (lazy cv2 import)."""

    def __init__(self, source: int | str) -> None:
        self._source = source
        self._cap: Any = None

    def open(self) -> None:
        if self._cap is not None and self.is_opened():
            return
        import cv2  # Lazy import so module import never touches camera drivers

        cap: Any = None
        try:
            cap = cv2.VideoCapture(self._source)
            if cap is None or not cap.isOpened():
                if cap is not None:
                    cap.release()
                raise CameraError(
                    reason_code="CAM_001",
                    user_message="Camera unavailable",
                    detail=f"Failed to open camera source {self._source!r}",
                )
            self._cap = cap
        except CameraError:
            raise
        except Exception as exc:
            if cap is not None:
                try:
                    cap.release()
                except Exception:
                    pass
            raise CameraError(
                reason_code="CAM_001",
                user_message="Camera unavailable",
                detail="Unexpected error opening camera source",
            ) from exc

    def is_opened(self) -> bool:
        return self._cap is not None and bool(self._cap.isOpened())

    def read(self) -> tuple[bool, np.ndarray | None]:
        if not self.is_opened():
            return False, None
        ok, frame = self._cap.read()
        return bool(ok), frame

    def set_property(self, prop_id: int, value: float) -> bool:
        if not self.is_opened():
            return False
        return bool(self._cap.set(prop_id, value))

    def release(self) -> None:
        cap = self._cap
        self._cap = None
        if cap is not None:
            cap.release()


class FakeCameraSource:
    """Deterministic fake camera source for hardware-independent PH-03 tests."""

    def __init__(
        self,
        frames: Sequence[tuple[bool, np.ndarray | None] | Exception] = (),
        fail_on_open: bool = False,
        fail_on_release: bool = False,
        on_read: Callable[[], None] | None = None,
    ) -> None:
        self._frames = list(frames)
        self._fail_on_open = fail_on_open
        self._fail_on_release = fail_on_release
        self._on_read = on_read
        self._opened = False
        self._index = 0
        self.open_calls = 0
        self.release_calls = 0
        self.properties_set: list[tuple[int, float]] = []

    def open(self) -> None:
        self.open_calls += 1
        if self._fail_on_open:
            raise CameraError(
                reason_code="CAM_001",
                user_message="Camera unavailable",
                detail="FakeCameraSource configured to fail on open",
            )
        self._opened = True

    def is_opened(self) -> bool:
        return self._opened

    def read(self) -> tuple[bool, np.ndarray | None]:
        if not self._opened:
            return False, None
        if self._on_read is not None:
            self._on_read()
        if self._index >= len(self._frames):
            return False, None
        item = self._frames[self._index]
        self._index += 1
        if isinstance(item, Exception):
            raise item
        return item

    def set_property(self, prop_id: int, value: float) -> bool:
        if not self._opened:
            return False
        self.properties_set.append((prop_id, value))
        return True

    def release(self) -> None:
        self.release_calls += 1
        self._opened = False
        if self._fail_on_release:
            raise RuntimeError("Simulated release failure")
