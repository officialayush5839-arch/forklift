# ForkliftGuard — PH-08 Execution Plan (`AGENT-09`)

**Document ID:** `FG-PH08-PLAN-001`  
**Phase:** `PH-08` — Liveness & Presentation-Attack Detection (`MOD-LIV`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`  
**Status:** `AWAITING HUMAN OWNER APPROVAL (PLANNING ONLY)`

---

## Dependency-Ordered Task Sequence (Post-Approval Only)

| Task ID | Objective | Files | Dependencies | Safety Constraints | Tests |
|---|---|---|---|---|---|
| `PH08-T01` | Contracts & `AppSettings` liveness config | `app/liveness/contracts.py`, `app/config.py` | `PH-07` | Provisional thresholds clearly marked | `TEST-UNIT-LIV-01` |
| `PH08-T02` | Input & temporal sequence validator | `app/liveness/validator.py` | `PH08-T01` | Enforce monotonic timestamps, no duplicates | `TEST-UNIT-LIV-01` |
| `PH08-T03` | `TemporalLivenessBuffer` | `app/liveness/temporal.py` | `PH08-T02` | Auto-clear on track swap/loss/reset | `TEST-UNIT-LIV-01` |
| `PH08-T04` | PAD ONNX backend + `FakeLivenessBackend` | `app/liveness/backend.py` | `PH08-T01`, owner model approval | SHA-256 verified before load; `LIV_004` fail-closed | `TEST-UNIT-LIV-01` |
| `PH08-T05` | `LivenessDetector` service & binding check | `app/liveness/service.py`, `__init__.py` | `PH08-T02`–`T04` | Same-`track_id`/frame binding with `MOD-REC` | `TEST-INT-003` |
| `PH08-T06` | Unit, adversarial & integration tests | `tests/liveness/test_liveness.py`, `test_ph08_integration.py` | `PH08-T05` | No `PH-09` auth/HAL imports | `TEST-UNIT-LIV-01`, `TEST-INT-003` |
| `PH08-T07` | Controlled physical webcam PAD validation | `scripts/validate_ph08_live_webcam.py` | `PH08-T06` + camera permission | Zero raw images saved | `TEST-LIVE-001`–`012`, `TEST-SEC-001`–`003` |
| `PH08-T08` | Performance & resource benchmark | Benchmark run | `PH08-T06` | No invented targets | `PH08` perf report |
| `PH08-T09` | Independent adversarial audit | `AGENT-10` | `PH08-T06`–`T08` | Independent verification | Audit report |
| `PH08-T10` | Closure & Gate C readiness | `docs/phase-08/*` | `PH08-T09` | Frozen docs untouched | Full regression (`104+`) |
