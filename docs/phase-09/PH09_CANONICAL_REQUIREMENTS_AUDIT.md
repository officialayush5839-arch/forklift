# ForkliftGuard — PH-09 Canonical Requirements Audit (`AGENT-01`)

**Document ID:** `FG-PH09-REQ-001`  
**Phase:** `PH-09` — Authentication Session and Deterministic Authorization Engine (`MOD-AUTH`, `MOD-SESS`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`

---

## 1. Canonical Scope (`IMPLEMENTATION_PLAN.md` Phase 9, `TECH` Sec 5.10–5.11)
- **`MOD-SESS` (`app/sessions/`):** UUIDv4 `session_id`, monotonic lifecycle, `session.max_wait_s` verification timeout (`DENIED`), `auth.ttl_seconds` unused authorization expiry (`EXPIRED` **only** on unused `AUTHORIZED`), duplicate/concurrent session rejection (`SES_001`), replay prevention (`SES_003`), evidence invalidation, and cleanup.
- **`MOD-AUTH` (`app/authentication/`):** Deterministic 11-state FSM, 13-condition evaluation (`forklift_running == NOT_RUNNING`, system & controller health OK, valid active session, continuous `track_id` & `QualityResult`, $K$-of-$N$ `RecognitionEvidence` on same `track_id`, `Active` operator status via `OperatorRepo`, `LivenessEvidence` on same `(session_id, track_id, current_frame_id)`), `AuthorizationDecision`, and `AuthenticationEvents` persistence via `EventRepo`.
- **Canonical Error Codes:** `AUT_001` (operator inactive), `AUT_002` (authorization denied), `AUT_003` (authorization expired), `AUT_004` (verification timeout), `SES_001` (duplicate session), `SES_002` (verification timeout), `SES_003` (session replay attempt).

## 2. Requirements & Gate C Blocking Dependency
- **In-Scope Requirements:** `FR-007` ($K$-of-$N$ consistent frames), `FR-010` (deny-by-default 11-state FSM), `FR-011` (`AUTHORIZED` -> `EXPIRED` only if unused; verification timeout -> `DENIED`), `FR-023` (max ignition wait), `FR-024` (same-track binding), `SAFETY-001`–`007`, `FG-SAFE-007`, `FG-SAFE-010`.
- **Gate C Blocking Dependency (`PH09-BLK-01`):** `IMPLEMENTATION_PLAN.md` lists `Gate C (PH-07, PH-08)` as prerequisite. Both `PH-07` and `PH-08` currently hold `PARTIAL VALIDATION PASS` (biometric ROC/EER and physical webcam PAD trials deferred). `PH-09` requires either `Gate C` completion OR an explicit owner staged-prototype waiver before implementation.
- **Strictly Deferred:** `MOD-HAL` / `SimulatorAdapter` (`PH-10`), `api/` / `dashboard/` (`PH-11`), RPi/GPIO/vehicle control (`PH-14`–`PH-18`).
