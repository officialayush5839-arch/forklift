# ForkliftGuard — PH-08 Test & Benchmark Report (Updated)

**Document ID:** `FG-PH08-TEST-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Automated Verification Summary
- `.\.venv\Scripts\python.exe -m pytest -q`: **`108 passed, 0 failed`** (`104` PH-01–PH-07 regression + `4` PH-08 unit/integration tests, exit `0`)
- `.\.venv\Scripts\python.exe -m black --check .`: exit `0`
- `.\.venv\Scripts\python.exe -m ruff check .`: exit `0`
- `.\.venv\Scripts\python.exe -m pip check`: exit `0`

## 2. Real `MiniFASNetV2` Runtime Benchmark
- `load_ms`: `25.79 ms`, `cold_3frame_ms`: `3.40 ms`, `warm_3frame_ms`: mean `2.526 ms` / P95 `2.948 ms`, `close_ms`: `0.662 ms` (`ready_after_close=False`).

## 3. Outstanding Physical & PAD Accuracy Validation (`NOT RUN / DEFERRED`)

| Validation Item | Status |
|---|---|
| Physical genuine-subject webcam trials (`TEST-LIVE-001`) | `NOT RUN` |
| Printed-photo attack trials (`TEST-LIVE-002` / `TEST-SEC-001`) | `NOT RUN` |
| Phone/tablet screen-photo trials (`TEST-LIVE-003`/`004` / `TEST-SEC-002`) | `NOT RUN` |
| Video-replay attack trials (`TEST-LIVE-005` / `TEST-SEC-003`) | `NOT RUN` |
| Formal `APCER` / `BPCER` / `ACER` evaluation | `DEFERRED` |
| Empirical spoof-resistance assessment | `NOT ESTABLISHED` |
