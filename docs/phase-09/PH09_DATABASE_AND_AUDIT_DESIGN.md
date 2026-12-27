# ForkliftGuard — PH-09 Database and Audit Design (`AGENT-06`)

**Document ID:** `FG-PH09-DB-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

- **Reuse Existing PH-06 Schema (Zero Schema Changes):** `app/database/db.py` already defines `authentication_events(event_id, session_id, timestamp, operator_id, result, reason_code, similarity_score, liveness_result, track_id, software_version)` with `result IN ('AUTHORIZED','DENIED','ERROR','EXPIRED')`.
- **Reuse `EventRepo.log_auth_event()` (`app/database/repositories.py`):** Runs inside `SQLiteDatabase.transaction()` (`BEGIN IMMEDIATE ... COMMIT`).
- **Privacy & Redaction Rules:**
  - Never store raw frames, aligned crops, or embedding vectors in `authentication_events`.
  - Never store raw exception tracebacks in `reason_code`; map exceptions to canonical `AUT_*` / `DB_*` / `REC_*` / `LIV_*` codes.
  - Record `operator_id` only when legitimately resolved (or for `AUT_001` `Inactive` audit); `None` for `UNKNOWN` / `AMBIGUOUS` / faults.
- **Transaction Boundary:** `MOD-AUTH` persists the terminal `AuthorizationDecision` via `EventRepo.log_auth_event()` before returning `AUTHORIZED`; if `DatabaseError` occurs, decision transitions to `ERROR` (fail closed).
