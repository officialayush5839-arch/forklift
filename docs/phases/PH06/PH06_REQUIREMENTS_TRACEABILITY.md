# ForkliftGuard — PH-06 Requirements Traceability Matrix

**Document ID:** `FG-PH06-TRACE-001`  
**Phase:** `PH-06`  
**Date:** `2026-12-27`

---

| Requirement / Decision / Safety ID | Architecture / Implementation | Test ID & Evidence | Verdict |
|---|---|---|---|
| `FR-005` (Unbounded enrollment, permanent non-reusable IDs, version tags) | `app/enrollment/service.py`, `app/database/repositories.py` | `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01` (`99 passed`) | `VERIFIED` |
| `FR-015` (Operator lifecycle: view, activate, deactivate, re-enroll, remove) | `EnrollmentService`, `OperatorRepo` | `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01` | `VERIFIED` |
| `FR-017` (Offline SQLite persistence, WAL, `PRAGMA integrity_check`) | `app/database/db.py` (`SQLiteDatabase`) | `TEST-UNIT-DB-01`, `TEST-INT-006` | `VERIFIED` |
| `SAFETY-006` (DB corruption/unavailable/version fault fails closed) | `DatabaseError` (`DB_001`, `DB_002`), `TemplateProtectorProtocol` | `TEST-UNIT-DB-01`, `TEST-UNIT-ENR-01` | `VERIFIED` |
| `FG-DEC-010` (Consent `== 1`, withdrawal, template purge, raw frames discarded) | `EnrollmentService`, `OperatorRepo`, `TemplateRepo` | `TEST-UNIT-ENR-01`, `TEST-INT-002` | `VERIFIED` |
| `FG-DEC-025` / `FG-DEC-026` / `FG-DEC-027` | Preserved `PROPOSED`/`OPEN` | `PH06_CHANGE_REGISTER.md` | `OPEN` |
