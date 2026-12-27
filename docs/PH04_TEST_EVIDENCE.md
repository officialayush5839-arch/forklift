# ForkliftGuard — PH-04 Test Evidence

**Phase:** `PH-04` — Face Detection (`MOD-DET`) and Face Tracking (`MOD-TRK`)  
**Execution Date:** `2026-12-27`  
**Environment:** Windows, Python `3.14.6` (`.venv`), `pytest 9.2.0`, `ruff 0.17.8`, `black 26.12.0`, `opencv-python-headless 5.1.0.95`

| Test / Check ID | File | Cases | Actual Result | Status |
|---|---|---:|---|---|
| `TEST-UNIT-DET-01`, `TEST-AI-001` | [test_detection.py](../tests/test_detection.py) | 11 | `11 passed` (SHA-256, mutation, cleanup, 0/1/2 faces, invalid bboxes/landmarks/conf, unhealthy frame, no raw logs) | **`PASS`** |
| `TEST-UNIT-TRK-01`, `TEST-AI-002a`, `TEST-AI-002b` | [test_tracking.py](../tests/test_tracking.py) | 5 | `5 passed` (gradual motion, tolerance recovery, `max_lost_frames=0`, post-expiry rotation, face swap, `MULTI_FACE_ABORTED` lockout, out-of-order timestamps) | **`PASS`** |
| `TEST-INT-012` (Synthetic Pipeline) | [test_vision_integration.py](../tests/test_vision_integration.py) | 2 | `2 passed` (`FakeCameraSource -> CameraService -> FaceDetector -> FaceTracker` + error propagation + `close()`) | **`PASS`** |
| `PH-01` + `PH-02` + `PH-03` Regression | `test_env_smoke.py` (11), `test_config.py` (18), `test_logging.py` (6), `test_app_health.py` (9), `test_camera.py` (13) | 57 | `57 passed` (**`75` total passed in `4.65s`**) | **`PASS`** |
| `PH04-CHK-RUFF` / `BLACK` / `PIP` | Repo-wide | — | `ruff check .`, `black --check .`, `pip check` all exit `0` | **`PASS`** |
| `TEST-INT-012` (Physical Webcam) / `TEST-AI-001` (Real YuNet) | `CameraService` + `YuNetDetectorBackend` + `FaceTracker` (`models/face_detection_yunet_2023mar.onnx`) | `588` live frames (`640x480`) | `281` 0-face, `206` 1-face, `2` 2-face (`MULTI_FACE_ABORTED`, `99` `TRK_003` lockouts, `1` reset, `3` `CHANGED`, `250` `LOST`, `avg 42.4 ms`); `TEST D` (3+ faces) `NOT RUN` — see [PH04_REAL_MODEL_VALIDATION_REPORT.md](PH04_REAL_MODEL_VALIDATION_REPORT.md) | **`PASS`** (`TEST D` `NOT RUN`) |
| `TEST-AI-002c` (`MOD-AUTH` Cross-Track) | — | — | Deferred to `PH-09` | **`NOT RUN` (Deferred)** |
