# ForkliftGuard — PH-08 Requirements Traceability Matrix (`AGENT-09`)

**Document ID:** `FG-PH08-TRACE-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

| Requirement ID | Canonical Source | Requirement | Planned Component | Test ID | Acceptance Criterion | Status |
|---|---|---|---|---|---|---|
| `FR-009` | `PRD.md` Sec 18 | Dedicated PAD rejecting print/phone/video (no blink-only) | `MiniFASNetBackend`, `LivenessDetector` | `TEST-UNIT-LIV-01`, `TEST-LIVE-001`–`012`, `TEST-SEC-001`–`003`, `TEST-ACC-010`–`012` | Spoofs rejected (`is_live=False`, `LIV_001`) | `PLANNED` |
| `FR-024` | `PRD.md` Sec 18 | Same-`track_id` & current-frame binding with `MOD-REC` | `validator.py`, `verify_binding()` | `TEST-INT-003`, `TEST-UNIT-LIV-01` | Exact `(session_id, track_id, current_frame_id)` + non-reuse + `ACTIVE` track -> `LIV_003` on mismatch | `PLANNED` |
| `SAFETY-006` | `AGENTS.md` Sec 9 | Model/input/temporal/inconclusive fault fails closed | `LivenessDetector`, `backend.py` | `TEST-UNIT-LIV-01` | Only `LIVE_CANDIDATE` permits `is_live=True`; `SPOOF_SUSPECTED`/`INCONCLUSIVE`/`INSUFFICIENT_EVIDENCE`/`ERROR` fail closed | `PLANNED` |
| `SAFETY-007` | `AGENTS.md` Sec 9 | Track swap/loss invalidates liveness evidence | `TemporalLivenessBuffer`, `verify_binding()` | `TEST-INT-003` | Track change clears buffer & raises `LIV_003` | `PLANNED` |
| `FG-DEC-014` | `DECISIONS.md` | Dedicated PAD model selection | `MiniFASNetBackend` | Physical spoof suite | APCER/BPCER measured | `OPEN` |
| `FG-DEC-018` | `DECISIONS.md` | Liveness threshold & `min_frames` | `LivenessConfig` | Calibration split | Provisional `Env A` only | `OPEN` |
