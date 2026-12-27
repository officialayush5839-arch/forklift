# ForkliftGuard — PH-04 Real YuNet Model & Live Webcam Validation Report

**Date:** `2026-12-27` (`2026-12-26T19:01:39Z` live webcam run)  
**Phase:** `PH-04` — Face Detection (`MOD-DET`) and Face Tracking (`MOD-TRK`) (`Environment A`)  
**Verdict:** **`FULL VALIDATION PASS`** *(All mandatory `PH-04` real-model and physical webcam scenarios—including 0-face, 1-face, 2-simultaneous-face `MULTI_FACE_ABORTED`, `TRK_003` lockout, explicit reset recovery, `LOST` expiration, `CHANGED` geometric discontinuity, and cleanup—**PASSED** on the user's physical laptop webcam; optional `TEST D` 3+ faces remains `NOT RUN`)*

---

## 1. Environment & Model Provenance
- **Camera:** Index `0`, `640x480`, accessed via `CameraService` (`CameraManager`)
- **Model:** `models/face_detection_yunet_2023mar.onnx` (`232,589` bytes, Apache-2.0, OpenCV Zoo)
- **SHA-256:** `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`
- **Detector Config:** `conf_threshold=0.6`, `nms_threshold=0.3`, `input_size=(320, 320)`, `model_version="yunet-env-a"` (provisional `Env A`)
- **Tracker Config:** `iou_threshold=0.3`, `max_lost_frames=3`, `min_track_frames=1` (provisional `Env A`)

---

## 2. Physical Webcam Interactive Session Evidence (`588` Frames)
*(Executed by the project owner via `scripts/validate_ph04_live_webcam.py`; all scenarios occurred continuously within the initial session slot without pressing `N`)*

- **Frames Processed:** `588` (`0` read failures, `avg_latency_ms = 42.4 ms`)
- **Face Count Histogram:** `0` faces: `281` frames | `1` face: `206` frames | `2` faces: `2` frames (`max_faces_seen = 2`)
- **Status Counts:** `ACTIVE`: `234` | `LOST`: `250` | `CHANGED`: `3` | `MULTI_FACE_ABORTED`: `2`
- **Lockout & Reset:** `lockout_errors_observed = 99` (`TRK_003` held after abort); `resets_executed = 1` (`live-val-002` clean recovery)
- **Observed Transitions:** `ACTIVE -> LOST -> ACTIVE -> LOST -> ACTIVE -> LOST -> ACTIVE -> MULTI_FACE_ABORTED -> LOST -> ACTIVE -> CHANGED -> ACTIVE -> CHANGED -> MULTI_FACE_ABORTED`
- **Cleanup:** `cleanup_camera_online = false`, `cleanup_detector_ready = false`

| Scenario | Description | Observed Evidence | Status |
|---|---|---|---|
| `TEST A` | Zero visible faces | `281` 0-face frames; `LOST` (`TRK_001`) transitions | **`PASS`** |
| `TEST B` | One visible face | `206` 1-face frames; `ACTIVE` geometric `track_id` | **`PASS`** |
| `TEST C` | Two simultaneous faces | `2` simultaneous faces detected (`face_count = 2`); `MULTI_FACE_ABORTED` (`TRK_003`) triggered | **`PASS`** |
| `TEST D` | More than two faces (Optional) | `max_faces_seen = 2` (3+ participants not present) | **`NOT RUN`** |
| `TEST E` | Temporary disappearance & recovery | `ACTIVE -> LOST -> ACTIVE` transitions observed | **`PASS`** |
| `TEST F` | Track expiration (`> max_lost_frames=3`) | `Face track lost beyond tolerance` (`3` times, `250` `LOST` frames) | **`PASS`** |
| `TEST G` | Geometric track discontinuity | `Tracked face changed; prior evidence invalidated` (`3` `CHANGED` events; geometric IoU only, not biometric identity) | **`PASS`** |
| `TEST H` | Multi-face lockout & reset recovery | `99` `TRK_003` lockout errors observed; explicit `R` reset (`live-val-002`) recovered cleanly | **`PASS`** |

---

## 3. Regression & Static Analysis
- `pytest -v`: **`75 passed`** (`11` PH-01 + `33` PH-02 + `13` PH-03 + `18` PH-04)
- `ruff check .`: **`0` errors** | `black --check .`: **`0` changes** | `pip check`: **No broken requirements**
- **Six Frozen Governing Docs:** **UNCHANGED** (`0` modifications)
