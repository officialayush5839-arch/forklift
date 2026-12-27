# ForkliftGuard — PH-09 Deterministic Authentication Policy (`AGENT-03`, Revised)

**Document ID:** `FG-PH09-POL-001`  
**Phase:** `PH-09` (`MOD-AUTH`)  
**Date:** `2026-12-27`

---

## 1. Frozen $K$-of-$N$ Policy (`FR-007`, Provisional `FG-DEC-033` `OPEN`)
- **Valid Recognition Result Criteria:** `RecognitionEvidence.outcome == "MATCH_CANDIDATE"`, `candidate_operator_id` is non-`None` and consistent across the $K$ observations in the window (if a different `operator_id` appears, the prior window is cleared), `similarity_score >= tau_sim` and `margin >= delta_margin` (enforced by `MOD-REC`), and `model_version` / `preprocessing_version` match the active runtime configuration.
- **Handling of Non-Match Recognition Outcomes:**
  - `INACTIVE_MATCH`: **Immediate `DENIED` (`AUT_001`)** — terminates session and logs `AuthEvent(DENIED)`; never retries into another match.
  - `AMBIGUOUS`: **Immediate `DENIED` (`REC_002`)** — fails closed on biometric ambiguity and logs `AuthEvent(DENIED)`.
  - `UNKNOWN`: Does **not** increment $K$; session remains `RECOGNIZING` / `PENDING` within `max_wait_s` until $K$ matching observations accumulate or `max_wait_s` expires (`DENIED`, `REC_001` / `AUT_004`).
- **Handling of Liveness Outcomes:**
  - `LIVE_CANDIDATE` (`is_live=True`): Qualifies the observation for the $K$-of-$N$ window when bound to the same `(session_id, track_id, frame_id)`.
  - `SPOOF_SUSPECTED`: **Immediate `DENIED` (`LIV_001`)** — terminates session, clears window, logs `AuthEvent(DENIED)`.
  - `ERROR`: **Immediate `ERROR` (`LIV_004`)** — fails closed, clears window, logs `AuthEvent(ERROR)`.
  - `INCONCLUSIVE` / `INSUFFICIENT_EVIDENCE` (`LIV_002`): Does **not** increment $K$ and does **not** authorize; session remains in `LIVENESS_CHECK` (`PENDING`) within `max_wait_s` until `LIVE_CANDIDATE` is obtained or `max_wait_s` expires (`DENIED`, `AUT_004`).
- **No Evidence Reuse Across Observations:** **Strictly prohibited.** Every observation in the $K$-of-$N$ window MUST have a strictly increasing, unique `frame_id` (`frame_id > last_accepted_frame_id`), monotonic `timestamp_ns`, and a fresh unconsumed `(recognition, liveness)` pair bound to that exact `(session_id, track_id, frame_id)`. Reusing prior recognition or liveness evidence across observations or sessions is rejected (`SES_003` / `LIV_002`).
- **Track Change / Loss Behavior:** Any `track_id` change (`CHANGED`), `LOST`, or `MULTI_FACE_ABORTED` **clears the entire $K$-of-$N$ observation window** (invalidating all prior track-bound evidence) **without** terminating the active `AuthSession` while `elapsed <= max_wait_s`; the session returns to `CAPTURING` (`PENDING`) to acquire a fresh continuous `ACTIVE` track within the remaining `max_wait_s` budget.
- **Stale Observation Pruning:** Bounded by **both** frame count (`deque(maxlen=N)`, provisional `N = 5`) and elapsed monotonic age (`now_ns - obs.timestamp_ns <= max_observation_age_ms`, provisional `2000 ms`, pruned before counting).
- **Fewer Than $K$ Observations:** FSM remains in `RECOGNIZING`/`LIVENESS_CHECK` with `AuthDecisionOutcome = "PENDING"` (never `AUTHORIZED`) until $K = 3$ matching `ACTIVE` + `MATCH_CANDIDATE` + `LIVE_CANDIDATE` observations for the **same `operator_id` on the same `track_id`** accumulate, or `session.max_wait_s` (`10.0s`, provisional `FG-DEC-019`) expires (`DENIED` / `AUT_004`).

## 1A. Timeout Outcome Traceability (`TECHNICAL_SPECIFICATION.md` & `TESTING_AND_VALIDATION.md`)
- `max_wait_s = 10.0s` (provisional `FG-DEC-019` `OPEN`) -> `DENIED` (`AUT_004` / `SES_002`) is **mandated by the frozen governing specifications**, not an ad-hoc choice:
  - `TECHNICAL_SPECIFICATION.md` Sec 5.10 (`AUT_003` = authorization expired, `AUT_004` = verification timeout) and Sec 5.11 (`MOD-SESS`: `enforce session.max_wait_s (TBD -> DENIED)`, `SES_002` = verification timeout, `enforce auth.ttl_seconds (TBD -> EXPIRED if unused)`, `Timeouts -> DENIED; unused auth TTL -> EXPIRED`).
  - `SYSTEM_ARCHITECTURE.md` Sec 8 (`FR-023` timeout -> `DENIED` vs `FR-011` unused `AUTHORIZED` TTL -> `EXPIRED`).
  - `TESTING_AND_VALIDATION.md` & `IMPLEMENTATION_PLAN.md` Phase 9 (`TEST-UNIT-AUTH-01`, `TEST-UNIT-SESS-01`: `DENIED` on verification timeout, `EXPIRED` only on unused `AUTHORIZED`).

## 2. Deterministic 13-Condition Evaluation Order
1. `forklift_running == "NOT_RUNNING"` (block new starts if `RUNNING` or `RUNNING_STATE_UNKNOWN`).
2. System health OK (camera, detector, recognizer, liveness, DB ready).
3. Controller health OK (via injected health provider; zero hardware commands).
4. Valid active `AuthSession` (`session_id` matches, not cancelled, not consumed, not expired).
5. Monotonic elapsed wait `<= session.max_wait_s` (else `DENIED` / `AUT_004` + `SES_002`).
6. Continuous `ACTIVE` `TrackingResult` (`evidence_valid=True`, `lost_frames == 0`).
7. `QualityResult.passed is True` on current `(frame_id, track_id)`.
8. Current `RecognitionEvidence` bound to `(session_id, track_id, current_frame_id)`.
9. Frozen $K$-of-$N$ (`3`-of-`5` within `2000 ms`) consistent `MATCH_CANDIDATE` on **same `track_id` & `operator_id`**.
10. Authoritative `OperatorRepo.get_operator(operator_id).status == "Active"` (`Inactive` -> `DENIED` `AUT_001`; `Pending`/`Removed` -> `DENIED` `AUT_002`).
11. `LivenessEvidence.outcome == "LIVE_CANDIDATE"` (`is_live=True`) on **same `(session_id, track_id, current_frame_id)`** via `verify_binding()`.
12. Freshness & non-reuse verified (not previously consumed).
13. Atomic `AuthenticationEvents` persistence succeeds via `EventRepo.log_auth_event()` (DB failure -> `ERROR`).

## 3. Complete Policy Decision Table (Separated State / Outcome / Reason)

| Recognition | Liveness | Operator Status | System / Track / Freshness | FSM State | Decision Outcome | Reason Code | Persist Event? |
|---|---|---|---|---|---|---|---|
| `MATCH_CANDIDATE` ($K$-of-$N$) | `LIVE_CANDIDATE` | `Active` | All OK | `AUTHORIZED` | `AUTHORIZED` *(decision only)* | `AUTH_OK` | Yes |
| `MATCH_CANDIDATE` (`< K` obs) | Any | `Active` | OK | `RECOGNIZING` | `PENDING` | `AWAITING_K_OF_N` | No |
| `UNKNOWN` | Any | N/A | `elapsed <= max_wait_s` | `RECOGNIZING` -> `DENIED` at timeout | `PENDING` -> `DENIED` | `REC_001` / `AUT_004` | On terminal |
| `AMBIGUOUS` | `LIVE_CANDIDATE` | N/A | OK | `DENIED` | `DENIED` | `REC_002` | Yes |
| `MATCH_CANDIDATE` | `SPOOF_SUSPECTED` | `Active` | OK | `DENIED` | `DENIED` | `LIV_001` | Yes |
| `MATCH_CANDIDATE` | `INCONCLUSIVE` / `INSUFFICIENT_EVIDENCE` | `Active` | OK | `LIVENESS_CHECK` -> `DENIED` at timeout | `PENDING` -> `DENIED` | `LIV_002` / `AUT_004` | On terminal |
| `MATCH_CANDIDATE` | `ERROR` | `Active` | PAD fault | `ERROR` | `ERROR` | `LIV_004` | Yes |
| `INACTIVE_MATCH` / `MATCH_CANDIDATE` | `LIVE_CANDIDATE` | `Inactive` | OK | `DENIED` | `DENIED` | `AUT_001` | Yes |
| `MATCH_CANDIDATE` | `LIVE_CANDIDATE` | `Removed` / `Pending` | OK | `DENIED` | `DENIED` | `AUT_002` | Yes |
| Stale / Cross-session / Cross-track | Any | Any | Mismatch | `DENIED` | `DENIED` | `LIV_003` / `SES_003` | Yes |
| Any | Any | Any | DB / Model fault | `ERROR` | `ERROR` | `DB_001`/`002` / `REC_003` | Best-effort |
| Verification timeout | Any | Any | `elapsed > max_wait_s` | `DENIED` | `DENIED` | `AUT_004` | Yes |
| Unused `AUTHORIZED` TTL elapsed | N/A | N/A | `now > expires_ns` | `EXPIRED` | `EXPIRED` | `AUT_003` | Yes |
