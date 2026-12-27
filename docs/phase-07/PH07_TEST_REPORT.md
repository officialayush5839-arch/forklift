# ForkliftGuard — PH-07 Test & Benchmark Report

**Document ID:** `FG-PH07-TEST-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

## 1. Automated Verification Summary
- `.\.venv\Scripts\python.exe -m pytest -q`: **`104 passed, 0 failed`** (`99` PH-01–PH-06 regression + `5` new PH-07 tests, exit `0`)
- `.\.venv\Scripts\python.exe -m black --check .`: **`59 files would be left unchanged`** (exit `0`)
- `.\.venv\Scripts\python.exe -m ruff check .`: **`All checks passed!`** (exit `0`)
- `.\.venv\Scripts\python.exe -m pip check`: **`No broken requirements found`** (exit `0`)

## 2. Real SFace Runtime Benchmark (`models/face_recognition_sface_2021dec.onnx`)
- `load_ms`: `280.69 ms`
- `cold_extract_ms`: `71.44 ms`
- `warm_extract_ms` (`100` iterations): mean `7.210 ms`, median `7.214 ms`, P95 `7.928 ms`, max `9.431 ms`
- `match_ms_by_gallery` (`100` iterations):
  - `1` op: mean `0.027 ms`, P95 `0.030 ms`
  - `10` ops: mean `0.134 ms`, P95 `0.143 ms`
  - `50` ops: mean `0.874 ms`, P95 `1.595 ms`
  - `100` ops: mean `1.900 ms`, P95 `3.387 ms`
- `close_ms`: `7.201 ms`, `ready_after_close=False`

## 3. Biometric Accuracy Evaluation (`FAR`, `FRR`, `ROC/AUC`, `EER`) — `NOT RUN / DEFERRED`
- **Status:** **`NOT RUN / DEFERRED`** *(Biometric accuracy has NOT been validated in `PH-07`)*
- **Metrics Pending:** Genuine vs. impostor similarity distributions, `FAR`, `FRR`, `ROC` curve, `AUC`, `EER`, 95% confidence intervals, and lighting/pose/quality accuracy sweeps.
- **Reason & Dataset Limitation:** Only synthetic 112x112 patterns were used for `Env A` functional & 100-operator scale testing (`TEST-ACC-022`). No licensed human subject-disjoint evaluation dataset is present in the repository.
- **Next Gate:** Must be executed with a licensed, subject-disjoint human dataset before closing `FG-DEC-017` (`OPEN`) at `Gate C` / `PH-14`.
