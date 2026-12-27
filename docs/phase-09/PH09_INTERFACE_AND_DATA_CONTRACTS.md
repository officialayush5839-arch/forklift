# ForkliftGuard — PH-09 Interface and Data Contracts (`AGENT-03` / `AGENT-04`, Revised)

**Document ID:** `FG-PH09-IF-001`  
**Phase:** `PH-09` (`MOD-SESS`, `MOD-AUTH`)  
**Date:** `2026-12-27`

---

## 1. Strict Separation of Enums (No Overloaded Enum)
1. **Session / FSM Lifecycle State (`AuthFSMState` — 11 canonical states):**
   `Literal["IDLE","START_REQUESTED","CAPTURING","DETECTING","QUALITY_CHECK","RECOGNIZING","LIVENESS_CHECK","AUTHORIZED","DENIED","EXPIRED","ERROR"]`
2. **Authentication Decision Outcome (`AuthDecisionOutcome`):**
   `Literal["PENDING","AUTHORIZED","DENIED","ERROR","EXPIRED"]` (`PENDING` while in-flight; terminal values match `AuthenticationEvents`).
3. **Authentication Reason Code (`str`):**
   Canonical codes (`AUTH_OK`, `AUTH_CANCELLED`, `AUT_001`–`AUT_004`, `SES_001`–`003`, `REC_001`–`004`, `LIV_001`–`004`, `DB_001`–`002`, `RUN_001`–`002`).

## 2. `app/sessions/` (`MOD-SESS`) & `app/authentication/` (`MOD-AUTH`)
- `SessionError(ForkliftGuardError)`: `SES_001`, `SES_002`, `SES_003`.
- `AuthSession`: `session_id: str`, `state: AuthFSMState`, `created_ns: int`, `auth_granted_ns: int | None`, `expires_ns: int | None`, `consumed: bool`, `cancelled: bool`.
- `SessionManager`: `create_session(running_state)`, `mark_authorized(session_id, ttl_s)`, `mark_consumed(session_id)`, `invalidate_evidence(session_id)`, `is_verification_timed_out(session_id)`, `is_auth_expired(session_id)`, `close_session(session_id, outcome)`.
- `AuthError(ForkliftGuardError)`: `AUT_001`–`AUT_004`.
- `AuthorizationDecision`: `decision_id: str`, `session_id: str`, `operator_id: str | None`, `decision: AuthDecisionOutcome`, `fsm_state: AuthFSMState`, `reason_code: str`, `track_id: str | None`, `policy_version: str`, `model_versions: dict[str, str]`, `created_at: datetime`, `expires_at: datetime | None`.
- `RunningStateProvider` / `ControllerHealthProvider`: Protocol boundaries only (`MOD-HAL` deferred to `PH-10`).
- `AuthOrchestrator`: `on_start_request()`, `on_frame_evidence(...)`, `on_running_state_change()`, `tick()`, `get_fsm_state()`.
