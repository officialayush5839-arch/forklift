# ForkliftGuard — PH-09 Session State Machine (`AGENT-04`, Revised)

**Document ID:** `FG-PH09-SESS-001`  
**Phase:** `PH-09` (`MOD-SESS` + `MOD-AUTH` 11-State FSM)  
**Date:** `2026-12-27`

---

## 1. Exact 11 Canonical FSM States (`SYSTEM_ARCHITECTURE.md` Sec 8)
1. `IDLE`
2. `START_REQUESTED`
3. `CAPTURING`
4. `DETECTING`
5. `QUALITY_CHECK`
6. `RECOGNIZING`
7. `LIVENESS_CHECK`
8. `AUTHORIZED`
9. `DENIED`
10. `EXPIRED`
11. `ERROR`

*(Note: `RUNNING_LOCKED` and `COLLECTING_EVIDENCE` are **not** canonical FSM states in `SYSTEM_ARCHITECTURE.md` Sec 8 and are removed. **Explicit Running-State Guard Invariant:** A running or unknown forklift state (`RUNNING` or `RUNNING_STATE_UNKNOWN`) may block a new start authorization request, but must **never** stop, interrupt, reset, or otherwise interfere with an already-running forklift or its existing operation. When `forklift_running` is `RUNNING` or `RUNNING_STATE_UNKNOWN` while `IDLE`, the FSM remains in `IDLE` and rejects new start requests as a pure informational guard (`RUN_001` / `RUN_002`). If `forklift_running` transitions to `RUNNING` or `RUNNING_STATE_UNKNOWN` **while an authentication session is already in progress** (`START_REQUESTED` through `LIVENESS_CHECK`, before `AUTHORIZED`), the session is immediately aborted (`DENIED` -> `IDLE`, `reason_code = "RUN_001"` / `"RUN_002"`), volatile buffers are cleared, `AuthEvent(DENIED)` is logged, `AUTHORIZED` is never granted, and zero vehicle-control commands are emitted. When `AUTHORIZED` is consumed by `forklift_running == RUNNING`, it transitions `AUTHORIZED -> IDLE` and never stops a running forklift.)*

## 2. Valid & Forbidden Transitions (`SYSTEM_ARCHITECTURE.md` Sec 8)
- `IDLE -> START_REQUESTED`: only when `forklift_running == NOT_RUNNING` and no active session exists (`SES_001` otherwise). Generates UUIDv4 `session_id` + monotonic `created_ns`.
- `START_REQUESTED -> CAPTURING -> DETECTING -> QUALITY_CHECK -> RECOGNIZING -> LIVENESS_CHECK -> AUTHORIZED`: deterministic progression; `DET`/`QUA`/`REC` retry loops return to `CAPTURING` (clearing stale evidence) within `session.max_wait_s`.
- `START_REQUESTED | CAPTURING | DETECTING | QUALITY_CHECK | RECOGNIZING | LIVENESS_CHECK -> DENIED`: verification failure, spoof, `Inactive`, or verification timeout (`AUT_004` / `SES_002`). **Never transitions to `EXPIRED` on verification timeout.**
- `AUTHORIZED -> IDLE`: authorization consumed (`forklift_running == RUNNING`); consumed grant is never revoked or interrupted.
- `AUTHORIZED -> EXPIRED`: unused `AUTHORIZED` TTL elapses before consumption (`AUT_003`).
- `ANY -> ERROR`: critical DB/model/controller/system fault (`SAFETY-006`).
- `DENIED -> IDLE` (cooldown complete), `EXPIRED -> IDLE` (session cleaned up), `ERROR -> IDLE` (fault cleared & health OK).
- **Cancellation:** Explicit cancel before `AUTHORIZED` transitions active session to `DENIED` (`reason_code="AUTH_CANCELLED"`, sets `cancelled=True`) and clears volatile buffers.
- **Forbidden Transitions:** `DENIED`, `EXPIRED`, and `ERROR` can **never** transition directly to `AUTHORIZED` or `RECOGNIZING`/`LIVENESS_CHECK`; a fresh `IDLE -> START_REQUESTED` session is mandatory.

## 3. Concurrency, Persistence & Crash Recovery
- `SessionManager` protected by `threading.RLock()` (max 1 active session; `SES_001` on duplicate).
- Active `AuthSession` state is volatile in-memory; terminal outcomes (`AUTHORIZED`, `DENIED`, `ERROR`, `EXPIRED`) are persisted atomically to `AuthenticationEvents`. On restart, old sessions are discarded and cannot be replayed (`SES_003`).
