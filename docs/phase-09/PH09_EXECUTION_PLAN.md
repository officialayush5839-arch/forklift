# ForkliftGuard — PH-09 Execution Plan (`AGENT-09`)

**Document ID:** `FG-PH09-PLAN-001`  
**Phase:** `PH-09` — Authentication Session and Deterministic Authorization Engine (`MOD-SESS`, `MOD-AUTH`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`  
**Status:** `BLOCKED ON GATE C / AWAITING OWNER DECISION`

---

## Dependency-Ordered Tasks (Post-Authorization Only)

| Task ID | Module | Objective | Planned Files | Dependencies | Safety Invariants | Tests |
|---|---|---|---|---|---|---|
| `PH09-T01` | Config/Contracts | `AuthFSMState`, `AuthSession`, `AuthorizationDecision`, `AuthError`, `SessionError`, `AppSettings` provisional `auth_*` / `session_*` | `app/sessions/contracts.py`, `app/authentication/contracts.py`, `app/config.py` | Gate C / owner waiver | `SAFETY-001`, `006` | `TEST-UNIT-SESS-01`, `TEST-UNIT-AUTH-01` |
| `PH09-T02` | `MOD-SESS` | `SessionManager` (UUIDv4, monotonic TTL/wait, `RLock`, `SES_001`–`003`) | `app/sessions/manager.py`, `__init__.py` | `PH09-T01` | `SAFETY-002`, `005` | `TEST-UNIT-SESS-01` |
| `PH09-T03` | `MOD-AUTH` | Evidence validator & deterministic 13-condition policy | `app/authentication/validator.py`, `policy.py` | `PH09-T01` | `SAFETY-003`–`007` | `TEST-AUTH-001`–`011` |
| `PH09-T04` | `MOD-AUTH` | 11-state `AuthOrchestrator` + `EventRepo.log_auth_event()` persistence | `app/authentication/orchestrator.py`, `__init__.py` | `PH09-T02`, `T03` | `SAFETY-001`–`007` | `TEST-INT-014` |
| `PH09-T05` | Testing | Unit, integration, security, concurrency & regression tests | `tests/sessions/test_sessions.py`, `tests/authentication/test_auth.py`, `test_ph09_integration.py` | `PH09-T04` | All 10 invariants | `TEST-UNIT-*`, `TEST-INT-014` |
| `PH09-T06` | Performance | Timed `create_session`, `on_frame_evidence`, `log_auth_event` benchmark | Benchmark script | `PH09-T05` | No invented targets | Perf report |
| `PH09-T07` | Audit & Closure | `AGENT-10` independent audit + `docs/phase-09/` closure | `docs/phase-09/*` | `PH09-T05`, `T06` | Frozen docs untouched | `108+` regression |
