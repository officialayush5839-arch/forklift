# ForkliftGuard — PH-09 Failure and Recovery Design (`AGENT-04` / `AGENT-05`)

**Document ID:** `FG-PH09-FAIL-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

| Failure Mode | Deterministic Decision | Reason Code | Session State | Audit Behavior | Recovery Condition |
|---|---|---|---|---|---|
| Camera disconnect / `CAM_002` | `ERROR` | `CAM_002` | `ERROR` | `SystemEvent` + `AuthEvent(ERROR)` | Camera reconnect + fresh `IDLE -> START_REQUESTED` |
| Tracker `LOST` / `CHANGED` / `MULTI_FACE_ABORTED` | Continue within `max_wait_s` or `DENIED` | `TRK_001`–`003` | Clear $K$-of-$N$ window | On terminal timeout/deny | Fresh continuous `ACTIVE` track |
| Quality / Alignment fail | Ignore frame; `DENIED` at timeout | `QUA_*` / `ALN_001` | Stay in `QUALITY_CHECK` / `CAPTURING` | On timeout | Valid frame within `max_wait_s` |
| Recognition / PAD fault | `ERROR` | `REC_003` / `LIV_004` | `ERROR` | `AuthEvent(ERROR)` | Module healthy + fresh session |
| DB lock / corruption / persistence fail | `ERROR` | `DB_001` / `DB_002` | `ERROR` | Best-effort `SystemEvent` | DB healthy + fresh session |
| Verification timeout (`> max_wait_s`) | `DENIED` *(never `EXPIRED`)* | `AUT_004` / `SES_002` | `DENIED` | `AuthEvent(DENIED)` | Fresh start request |
| Unused `AUTHORIZED` TTL elapsed | `EXPIRED` | `AUT_003` | `EXPIRED` | `AuthEvent(EXPIRED)` | Fresh start request |
| `forklift_running == RUNNING` or `UNKNOWN` (while `IDLE` or in-progress) | Block new start / abort in-progress session (`DENIED`); **never** stop, interrupt, reset, or interfere with running forklift | `RUN_001` / `RUN_002` | `IDLE` *(or `DENIED` -> `IDLE` if in-progress)* | `SystemEvent` (if `IDLE`) / `AuthEvent(DENIED)` (if in-progress) | `forklift_running == NOT_RUNNING` |
| Process crash / restart | All volatile sessions discarded | N/A | `IDLE` | Prior events intact in WAL | Fresh start request |
