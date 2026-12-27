# ForkliftGuard — PH-05 Real Model & Physical Webcam Validation Report

**Document ID:** `FG-PH05-VAL-001`  
**Phase:** `PH-05`  
**Date:** `2026-12-27`  
**Camera:** Physical Laptop Webcam (`device_index=0`, `640x480`)  
**Model:** `models/face_detection_yunet_2023mar.onnx` (SHA-256 `8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4`)  
**Raw Evidence File:** [ph05_live_webcam_evidence.json](ph05_live_webcam_evidence.json) (`2,095` total frames, `0` read failures, `0` detection errors, `cleanup_camera_online=false`, `cleanup_detector_ready=false`)  
**Validation Verdict:** **`OPTION A — FULL VALIDATION PASS`**

---

## Mandatory Physical Webcam Scenarios (`PH05-CAM-01` through `PH05-CAM-05`)

| Test ID | Date/Time (UTC) | Frames | Detections | Quality Pass / Fail | Alignment Pass / Fail | Key Measurements & Notes | Latency (Mean / P95 / Max ms) | Verdict |
|---|---|---|---|---|---|---|---|---|
| `PH05-CAM-01` | `2026-12-27T09:01:50Z` | `950` | `933` | `192` / `741` (`QUA_002`: `735`, `QUA_004`: `6`) | `192` / `0` | `ACTIVE`: `944`, `LOST`: `6`; `blur_score` mean `59.612`, max `120.975` | `49.902` / `70.996` / `407.124` | `PASS` |
| `PH05-CAM-02` | `2026-12-27T09:08:54Z` | `203` | `203` | `69` / `134` (`QUA_002`: `133`, `QUA_004`: `1`) | `69` / `0` | `brightness` `[85.710, 116.081]`, `contrast` `[27.956, 44.263]` | `51.444` / `71.400` / `459.113` | `PASS` |
| `PH05-CAM-03` | `2026-12-27T09:08:54Z` | `171` | `171` | `168` / `3` (`QUA_002`: `3`) | `168` / `0` | `blur_score` `[77.182, 113.330]`, mean `99.791`; blur rejected & recovered | `49.323` / `68.463` / `78.166` | `PASS` |
| `PH05-CAM-04` | `2026-12-27T09:08:54Z` | `330` | `330` | `301` / `29` (`QUA_002`: `27`, `QUA_004`: `2`) | `277` / `24` (`ALN_001`: `24`) | `roll_deg` `[-3.955, 10.067]`, `yaw_asymmetry` `[0.0, 0.456]`; pose `ALN_001` gated | `49.927` / `70.785` / `82.020` | `PASS` |
| `PH05-CAM-05` | `2026-12-27T09:08:54Z` | `441` | `441` | `362` / `79` (`QUA_002`: `77`, `QUA_004`: `2`) | `362` / `0` | `resets`: `1`, `samples_marked`: `2`; clean session reset & recovery | `49.843` / `70.527` / `82.205` | `PASS` |

> Note: No raw webcam frames or identifiable face images were persisted.
