# ForkliftGuard — PH-05 Baseline Inspection Report

**Date:** `2026-12-27`  
**Phase:** `PH-05` — Frame Quality Assessment (`MOD-QUA`) and Face Alignment & Preprocessing (`MOD-ALN`)  
**Stage:** Stage 0 (Read-Only Discovery — Zero Application Code Modified)

---

## 1. Repository & Git Baseline
- **Branch:** `master`
- **HEAD Commit:** `6ad336f63e99b78d1f3070e47583c8f6941595a3`
- **Working-Tree Status:** Contains preserved `PH-01`–`PH-04` implementation, tests, `models/face_detection_yunet_2023mar.onnx` (`232,589` bytes, SHA-256 `8F2383E4DD3CFBB4553EA8718107FC0423210DC964F9F4280604804ED2552FA4`), `scripts/validate_ph04_live_webcam.py`, and `docs/PH04_*` reports.
- **Six Frozen Governing Documents:** `PRD.md` (`1.2.1`), `SYSTEM_ARCHITECTURE.md` (`1.1.4-provisional`), `TECHNICAL_SPECIFICATION.md` (`1.0.4`), `IMPLEMENTATION_PLAN.md` (`1.0.4`), `TESTING_AND_VALIDATION.md` (`1.0.5`), `DECISIONS.md` (`1.0.6`) — **all untouched**.

## 2. Verified PH-04 Runtime Contracts
- **`FramePacket` (`app/camera/contracts.py`):** `frame_id`, `session_id`, `timestamp_ns`, `image_bgr` (`uint8` HxWx3 BGR), `camera_id`, `width`, `height`, `capture_status`.
- **`FaceDetection` (`app/vision/contracts.py`):** `bbox: tuple[int, int, int, int]` (`x, y, w, h`), `landmarks_5pt: np.ndarray` (`(5, 2)` float32: `right_eye, left_eye, nose, right_mouth, left_mouth`), `confidence: float`, `model_version: str`.
- **`TrackState` / `TrackingResult` (`app/vision/contracts.py`):** `TrackingResult(session_id, frame_id, session_status, active_track, invalidated_tracks, evidence_valid, error_code)`.
- **`VisionPipeline` (`app/vision/pipeline.py`):** Coordinates `CameraService -> FaceDetector -> FaceTracker`.

## 3. Environment, Dependencies & Tests Verified
- **Python:** `3.14.6` (`.venv`), `opencv-python-headless==5.1.0.95`, `numpy==2.5.5`, `pydantic==2.14.4`, `pytest==9.2.0`, `ruff==0.17.8`, `black==26.12.0` (`pip check` exit `0`). No new dependencies required for `PH-05`.
- **Existing Test Suite:** `75` passing tests (`11` PH-01 + `33` PH-02 + `13` PH-03 + `18` PH-04).
- **PH-04 Validation Evidence:** Preserved both the earlier partial report (`PH04_REAL_MODEL_VALIDATION_REPORT.md` v1, 30 frames) and the `588`-frame physical webcam closure (`TEST A`–`C`, `E`–`H` `PASS`; `TEST D` 3+ `NOT RUN`).

## 4. Explicit PH-05 Scope Confirmation
- **In Scope:** `MOD-QUA` (`QualityConfig`, `QualityResult`, `QualityAssessor` / `FrameValidator`, `QUA_001`–`004`) and `MOD-ALN` (`AlignmentConfig`, `AlignedFace`, `FaceAligner`, `ALN_001`), integrated into `VisionPipeline` (`Detection -> Tracking -> Quality -> Alignment`).
- **Out of Scope / Deferred:** `MOD-REC` (`PH-07`), `MOD-LIV` (`PH-08`), `MOD-AUTH` (`PH-09`), `MOD-ENR`/`MOD-REPO` (`PH-06`), hardware/GPIO/vehicle control (`PH-14`–`PH-18`).
- **Unresolved Decision:** `FG-DEC-016` (`OPEN`) — `Env A` quality thresholds must be configurable and explicitly marked provisional.
