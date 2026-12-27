# ForkliftGuard — PH-09 Test Strategy (`AGENT-07`)

**Document ID:** `FG-PH09-TSTRAT-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

## 1. `MOD-SESS` Unit Tests (`TEST-UNIT-SESS-01`)
- Unique UUIDv4 `session_id` generation, single active session enforcement (`SES_001`), all 11 canonical `AuthFSMState` states (`SYSTEM_ARCHITECTURE.md` Sec 8), valid & forbidden FSM transitions, verification timeout (`SES_002` -> `DENIED`), unused `AUTHORIZED` TTL (`EXPIRED`), replay prevention (`SES_003`), `AUTHORIZED -> IDLE` on consumption without stopping a running forklift, cancellation, reset, cleanup, monotonic clock usage, thread-safe concurrent access.

## 2. `MOD-AUTH` Unit Tests (`TEST-UNIT-AUTH-01`, `TEST-AUTH-001`–`011`)
- Separation of `AuthFSMState`, `AuthDecisionOutcome`, and reason codes (`str`).
- All 13 deterministic conditions (`FR-007`).
- Frozen $K$-of-$N$ policy (`K=3`, `N=5`, `max_observation_age_ms=2000`, `max_wait_s=10.0s`): valid `MATCH_CANDIDATE` criteria (consistent `operator_id`, `model_version`, threshold/margin), immediate `DENIED` on `INACTIVE_MATCH` (`AUT_001`), `AMBIGUOUS` (`REC_002`), and `SPOOF_SUSPECTED` (`LIV_001`), immediate `ERROR` on `LIV_004`, non-terminal `PENDING` on `UNKNOWN`/`INCONCLUSIVE`/`INSUFFICIENT_EVIDENCE` until `max_wait_s` (`DENIED` `AUT_004`), strict no-evidence-reuse across observations (`SES_003`), window clearing without session termination on `track_id` change/`LOST`/`MULTI_FACE_ABORTED`, monotonic age pruning, and `< K` staying `RECOGNIZING`/`PENDING`.
- Mid-session `forklift_running` transition to `RUNNING` / `RUNNING_STATE_UNKNOWN` aborts in-progress session (`DENIED`, `RUN_001`/`RUN_002`) without ever stopping, interrupting, resetting, or interfering with an already-running forklift.
- Valid `Active` operator with $K$-of-$N$ `MATCH_CANDIDATE` + `LIVE_CANDIDATE` -> `AUTHORIZED` (decision only; zero HW calls).
- `UNKNOWN`, `AMBIGUOUS`, `INACTIVE_MATCH` (`AUT_001`), `Removed`/`Pending`, `SPOOF_SUSPECTED` (`LIV_001`), `INCONCLUSIVE`/`INSUFFICIENT_EVIDENCE`, `ERROR` (`LIV_004`), stale/cross-session/cross-track evidence, DB outage/persistence failure (`DB_001`/`002`), mid-session operator deactivation, `RUNNING`/`RUNNING_STATE_UNKNOWN` blocking new auth in `IDLE` (`running_locked` guard) without stopping running forklift.

## 3. Integration & Security Tests (`TEST-INT-014`, `TEST-INT-001`, `TEST-INT-005`, `TEST-SAFE-006/007`)
- End-to-end `MOD-TRK -> MOD-QUA/MOD-ALN -> MOD-REC -> MOD-LIV -> MOD-AUTH -> MOD-SESS` + SQLite `AuthenticationEvents` persistence.
- Track switch, session expiration, camera disconnect, DB outage, concurrent start requests, retry/cooldown abuse, exception injection, zero raw images/embeddings in `AuthenticationEvents` or logs.
- **Regression:** Full `pytest -q` (`108` existing tests), `black --check .`, `ruff check .`, `pip check`.
