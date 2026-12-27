# ForkliftGuard — PH-09 Requirements Traceability Matrix (`AGENT-09`)

**Document ID:** `FG-PH09-TRACE-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

| Requirement ID | Canonical Source | Requirement | Planned Component | Test ID | Acceptance Criterion | Status |
|---|---|---|---|---|---|---|
| `FR-007` | `PRD.md` Sec 18 | $K$ consistent matches across $N$ valid frames | `AuthOrchestrator` | `TEST-UNIT-AUTH-01` | Single transient frame does not authorize | `PLANNED` |
| `FR-010` | `PRD.md` Sec 18 | Deny-by-default 11-state FSM & 13 conditions | `AuthOrchestrator`, `policy.py` | `TEST-AUTH-001`–`011`, `TEST-INT-014` | Any failed condition -> `DENIED`/`ERROR` | `PLANNED` |
| `FR-011` | `PRD.md` Sec 18 | Short-lived session binding (`EXPIRED` only if unused `AUTHORIZED`) | `SessionManager` | `TEST-UNIT-SESS-01` | Verification timeout -> `DENIED`; unused TTL -> `EXPIRED` | `PLANNED` |
| `FR-023` | `PRD.md` Sec 18 | Max ignition wait timeout | `SessionManager`, `AuthOrchestrator` | `TEST-UNIT-SESS-01` | `elapsed > max_wait_s` -> `DENIED` (`AUT_004`) | `PLANNED` |
| `FR-024` | `PRD.md` Sec 18 | Same-track recognition + liveness binding | `AuthOrchestrator`, `LivenessDetector` | `TEST-SAFE-007`, `TEST-INT-014` | Cross-track/session rejected | `PLANNED` |
| `SAFETY-001`–`007` | `AGENTS.md` Sec 9 | Start permission only; never stop running; fail closed | `AuthOrchestrator`, `SessionManager` | `TEST-SAFE-006/007` | Zero running stops; faults never authorize | `PLANNED` |
