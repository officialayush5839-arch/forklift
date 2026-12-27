# ForkliftGuard — PH-06 Test Strategy (Final Approved)

**Document ID:** `FG-PH06-TSTRAT-001`  
**Phase:** `PH-06`  
**Date:** `2026-12-27`

---

## Canonical Test ID Mapping

| Canonical Test ID | Test File | Covered Scenarios |
|---|---|---|
| `TEST-UNIT-DB-01` | `tests/database/test_database.py` | DB-level `WAL` verification at `initialize()`, per-connection `FULL`/`foreign_keys=ON`/`busy_timeout`, `wal_checkpoint(TRUNCATE)` busy vs clean return, concurrent `initialize()`, write lock contention (`DB_001`), interrupted migration rollback & recovery on next `initialize()`, unsupported future schema version (`DB_002`), corrupted DB (`DB_002`, never recreated), nested `SAVEPOINT` rollback without committing outer tx, `check_sqlite_health` compatibility. |
| `TEST-UNIT-REPO-01` | `tests/database/test_repositories.py` | Unbounded operators (`25` > 4), `Pending`/`Active`/`Inactive`/`Removed` transitions, terminal & idempotent `Removed`, permanent ID non-reuse, atomic template purge on `Removed`, `get_all_enrolled_templates()` retaining `Active`+`Inactive`, version mismatch counting, `EventRepo` logging. |
| `TEST-UNIT-ENR-01` | `tests/enrollment/test_enrollment_service.py` | Consent required (`ENR_004`), `withdraw_consent()` blocking further enrollment & preserving/purging templates per flag, `TemplateProtectorProtocol` fail-closed on exception, embedding dim/dtype/NaN/zero-norm/version-mismatch rejection, L2 normalization, cosine boundary & re-enrollment self-exclusion (`ENR_002`), failed re-enrollment preserving old templates/status, cross-session/cross-operator sample rejection, atomic completion rollback, zero raw-image/embedding logging. |
| `TEST-INT-002` | `tests/enrollment/test_ph06_integration.py` | Real `VisionPipeline` (`FakeCameraSource` + `FakeDetectorBackend` + `FaceTracker` + `QualityAssessor` + `FaceAligner`) -> `EnrollmentService` -> SQLite persistence with `preprocessing_version="align_5pt_112_v1"`. |
| `TEST-INT-006` | `tests/enrollment/test_ph06_integration.py` | Multi-operator persistence across `SQLiteDatabase` close/reopen, rollback on injected DB failure, and `check_sqlite_health()` returning `True` on WAL DB. |
| Physical Webcam | `NOT APPLICABLE` | `MOD-CAM`/`MOD-DET`/`MOD-QUA`/`MOD-ALN` physically validated in `PH-05`; `MOD-REC` deferred to `PH-07`. |
