# ForkliftGuard — PH-06 Performance & Resource Report

**Document ID:** `FG-PH06-PERF-001`  
**Phase:** `PH-06`  
**Date:** `2026-12-27`

---

Measured on Windows `Env A` (`.venv` Python `3.14.6`, SQLite WAL mode):

| Operation | Measured Latency | Notes |
|---|---|---|
| `SQLiteDatabase.initialize()` (schema v1 + WAL + `integrity_check`) | `17.730 ms` | Single-shot startup |
| `EnrollmentService.capture_sample()` (mean over 3 samples) | `6.159 ms` | Includes L2 validation & duplicate scan |
| `EnrollmentService.complete_enrollment()` (atomic 3-template tx + event) | `14.448 ms` | `BEGIN IMMEDIATE ... COMMIT` |
| `SQLiteDatabase.close()` (`wal_checkpoint(TRUNCATE)`) | `6.218 ms` | `wal_checkpoint_ok=True` |

No formal numeric latency threshold exists for `PH-06` in the frozen docs; values are recorded as baseline `Env A` evidence.
