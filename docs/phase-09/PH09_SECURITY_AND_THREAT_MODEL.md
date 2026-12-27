# ForkliftGuard — PH-09 Security and Threat Model (`AGENT-05`)

**Document ID:** `FG-PH09-SEC-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

- **Replay & Evidence Substitution:** Blocked by UUIDv4 `session_id`, monotonic `created_ns` / `expires_ns`, `(session_id, track_id, current_frame_id)` binding key non-reuse (`SES_003` / `LIV_003`), and clearing volatile buffers on terminal transitions.
- **Cross-Session & Cross-Track Contamination:** `MOD-AUTH` resets its $K$-of-$N$ window immediately on any `track_id` change, `session_id` change, `LOST`, `CHANGED`, or `MULTI_FACE_ABORTED`.
- **Concurrency & Race Conditions:** `threading.RLock()` serializes `SessionManager` and `AuthOrchestrator` state transitions so concurrent start requests (`SES_001`) or simultaneous timeout/success ticks cannot double-authorize.
- **Retry Abuse & Lockout:** Configurable `auth_cooldown_s` / `max_consecutive_failures` lockout policy (provisional `Env A` defaults) prevents rapid-fire retry bypasses.
- **Clock Manipulation & Wall-Clock Jumps:** All elapsed timeouts (`max_wait_s`, `ttl_seconds`, `cooldown_s`) use `time.monotonic_ns()` exclusively; UTC ISO-8601 wall-clock is used only for audit log display.
- **Operator Deactivation Mid-Session:** Condition 10 re-queries `OperatorRepo.get_operator(operator_id)` from SQLite immediately before granting `AUTHORIZED`, catching mid-session deactivation (`AUT_001`).
- **Atomic Event Persistence:** Failure to persist `AuthenticationEvents` fails closed (`ERROR`), never returning `AUTHORIZED`.
