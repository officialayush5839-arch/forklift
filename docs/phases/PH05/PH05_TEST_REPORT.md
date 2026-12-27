# ForkliftGuard — PH-05 Test Execution Report

**Document ID:** `FG-PH05-TEST-001`  
**Phase:** `PH-05`  
**Date:** `2026-12-27`  
**Python Environment:** `.venv` Python `3.14.6` (Windows)

---

## 1. Automated Static Checks & Full Test Suite

| Check / Suite | Command | Result | Evidence / Scope |
|---|---|---|---|
| Formatting | `.\.venv\Scripts\python.exe -m black --check .` | `PASS` (exit `0`) | `37 files would be left unchanged` |
| Linting | `.\.venv\Scripts\python.exe -m ruff check .` | `PASS` (exit `0`) | `All checks passed!` |
| Dependency Integrity | `.\.venv\Scripts\python.exe -m pip check` | `PASS` (exit `0`) | `No broken requirements found` |
| Full Pytest Suite | `.\.venv\Scripts\python.exe -m pytest -q` | `PASS` (`88 passed, 0 failed`) | `76` PH-01–PH-04 (`75` baseline + `1` YuNet clamping regression) + `12` PH-05 tests |

---

## 2. PH-05 & Defect-Regression Tests (`13` Added/Updated Tests)

| Test File | Test Function | Mapped Test ID | Outcome |
|---|---|---|---|
| `tests/test_detection.py` | `test_yunet_backend_clamps_out_of_bounds_bbox` | `TEST-UNIT-DET-01` (defect fix) | `PASS` |
| `tests/vision/test_quality.py` | `test_valid_high_quality_face_passes_and_is_deterministic` | `TEST-UNIT-QUA-01` | `PASS` |
| `tests/vision/test_quality.py` | `test_quality_rejects_small_blurry_dark_bright_and_low_contrast` | `TEST-UNIT-QUA-01`, `TEST-AI-003` | `PASS` |
| `tests/vision/test_quality.py` | `test_pose_roll_yaw_asymmetry_and_reversed_eyes_rejected` | `TEST-UNIT-QUA-01`, `TEST-AI-003` | `PASS` |
| `tests/vision/test_quality.py` | `test_historical_frame_replay_mismatched_session_and_inactive_tracks_rejected` | `TEST-UNIT-QUA-01` | `PASS` |
| `tests/vision/test_quality.py` | `test_quality_config_invalid_bounds` | `TEST-UNIT-QUA-01` | `PASS` |
| `tests/vision/test_quality.py` | `test_yaw_asymmetry_exact_boundary_and_near_zero_denominator` | `TEST-UNIT-QUA-01` (Audit B) | `PASS` |
| `tests/vision/test_alignment.py` | `test_alignment_deterministic_112x112_and_immutability` | `TEST-UNIT-ALN-01` | `PASS` |
| `tests/vision/test_alignment.py` | `test_alignment_rejects_swapped_eyes_swapped_mouth_and_mirroring` | `TEST-UNIT-ALN-01` | `PASS` |
| `tests/vision/test_alignment.py` | `test_alignment_rejects_degenerate_non_finite_and_extreme_scale` | `TEST-UNIT-ALN-01` | `PASS` |
| `tests/vision/test_alignment.py` | `test_alignment_rejects_excessive_reprojection_error_and_invalid_inliers` | `TEST-UNIT-ALN-01` (Audit C) | `PASS` |
| `tests/vision/test_ph05_integration.py` | `test_pipeline_quality_gate_blocks_blurry_frame_and_aligns_sharp_frame` | `TEST-INT-013` | `PASS` |
| `tests/vision/test_ph05_integration.py` | `test_pipeline_backward_compatible_without_ph05_components` | `TEST-INT-013` | `PASS` |
