# ForkliftGuard — PH-08 Performance and Metrics Plan (`AGENT-08`, Revised)

**Document ID:** `FG-PH08-PERF-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Formal PAD Accuracy Evaluation Protocol (Separate from Initial Smoke Validation)
- **Bona Fide & Attack Collection:** Separate capture sessions for bona fide live subjects and each attack category (printed photo, phone photo, tablet/monitor photo, recorded video replay).
- **Subject-Disjoint & Session-Disjoint Splits:** Zero subject overlap and, where feasible, separate capture sessions/lighting between **threshold calibration** (`FG-DEC-018`) and **final evaluation**.
- **Metrics & Confidence Intervals:**
  - `APCER` (overall and per-attack-category: print, phone, tablet, video), `BPCER`, and `ACER = (APCER + BPCER) / 2`.
  - Report **95% Wilson score confidence intervals** alongside raw counts ($k / N$).
- **Dataset Size Justification & Limitations:** Justify sample size for desired CI width (e.g., $\ge 100$ trials per category for meaningful CI precision); never claim reliable PAD accuracy from `10`-trial smoke tests. Explicitly document cabin/indoor lighting, camera sensor, and demographic limitations.
- **Reproducibility & Privacy:** Record model SHA-256, variant, preprocessing config, and split manifest; discard raw imagery after feature/score extraction unless explicit consent is recorded.

## 2. Software Performance & Resource Metrics
- Measure: `load()` time, cold inference, warm per-frame PAD inference (`100` iterations after `5` warm-up frames), temporal window `evaluate()` latency, RSS memory delta, CPU %, `reset()`/`close()` cleanup.
- Report: Mean, median, P95, max latency (ms). No numeric target invented where frozen docs specify `TBD`.
