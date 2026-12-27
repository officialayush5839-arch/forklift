# ForkliftGuard — PH-04 Real-Model Pre-Validation Audit

**Date:** `2026-12-27`  
**Phase:** `PH-04` Real-World Software Validation (`Environment A`)  
**Scope:** Validation-only audit of actual source interfaces, `.venv` dependencies, and model availability.

---

## 1. Files & Interfaces Inspected
- **PH-04 Vision (`app/vision/`):**
  - `FaceDetector.load(model_path: str, sha256: str) -> None` (`app/vision/detection.py`): validates 64-hex SHA-256 via `compute_file_sha256()` before calling `YuNetDetectorBackend.load(...)`.
  - `DetectorConfig` (`app/vision/contracts.py`): `model_path`, `sha256`, `conf_threshold=0.6`, `nms_threshold=0.3`, `input_size=(320, 320)`, `model_version="yunet-env-a"`.
  - `TrackerConfig` (`app/vision/contracts.py`): `iou_threshold=0.3`, `max_lost_frames=3`, `min_track_frames=1`.
  - `YuNetDetectorBackend` (`app/vision/detection.py`): calls `cv2.FaceDetectorYN.create(model=..., config="", input_size=..., score_threshold=..., nms_threshold=..., top_k=5000)` and `detect(image_bgr)`.
  - `VisionPipeline` (`app/vision/pipeline.py`): `VisionPipeline(camera: CameraService, detector: FaceDetector, tracker: FaceTracker)`.
- **PH-03 Camera (`app/camera/`):**
  - `CameraService = CameraManager` (`app/camera/manager.py`): `open()`, `read_frame(session_id)`, `get_health()`, `reconnect()`, `close()`.
  - `FramePacket` (`app/camera/contracts.py`): `frame_id`, `session_id`, `timestamp_ns`, `image_bgr`, `camera_id`, `width`, `height`, `capture_status`.
- **Error Codes:** `CAM_001`–`004`, `DET_001`–`004`, `TRK_001`–`003`.

---

## 2. Environment & Model Availability
- **Python:** `3.14.6` (`.venv`)
- **OpenCV:** `opencv-python-headless==5.1.0.95` (`cv2.FaceDetectorYN.create` available)
- **NumPy:** `2.5.5` (`pip check` exit `0`)
- **`models/` Directory:** Contains `.gitkeep` only — **no `.onnx` model file is currently provisioned**.
- **Physical Webcam:** Not yet activated (requires explicit user awareness/authorization per Step 6).

---

## 3. Identified Blockers & Exact Validation Procedure
1. **Model Provisioning (`BLK-VAL-01`):** Official OpenCV Zoo YuNet ONNX model (`face_detection_yunet_2023mar.onnx`, Apache-2.0) must be provisioned into `models/` and its SHA-256 recorded.
2. **Test Image & Physical Webcam Authorization (`BLK-VAL-02`):** Step 4–5 require a consenting/properly licensed test face image; Step 6–7 require user authorization to activate the laptop webcam via `CameraService`.
3. **Validation Sequence:** Step 2 (OpenCV/NumPy check) -> Step 3 (YuNet ONNX download + SHA-256 + negative integrity tests) -> Step 4–5 (real YuNet inference smoke & matrix) -> Step 6–7 (live webcam + real-frame tracking, if authorized) -> Step 8–9 (reliability & latency measurement) -> Step 10–12 (regression, report, independent audit).
