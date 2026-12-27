# ForkliftGuard — PH-06 Execution Plan (Final Approved)

**Document ID:** `FG-PH06-PLAN-001`  
**Phase:** `PH-06` — Operator Enrollment and Biometric Database  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`  
**Status:** `APPROVED WITH 8 REFINEMENTS — EXECUTING STAGE 3`

---

## 1. Objective & In-Scope Modules
1. **`app/database/` (`SQLiteDatabase` + ordered migrations):** 6 canonical tables (`operators`, `face_templates`, `authentication_events`, `system_events`, `admin_users`, `schema_migrations`).
2. **`app/database/repositories.py` (`MOD-REPO`):** `OperatorRepo`, `TemplateRepo`, `EventRepo`.
3. **`app/enrollment/` (`MOD-ENR`):** `EnrollmentService` lifecycle, consent enforcement, embedding validation, cosine duplicate guard, atomic completion/re-enrollment.
4. **`app/interfaces.py` & `app/config.py`:** `EmbeddingExtractorProtocol`, `TemplateProtectorProtocol` (interfaces only), and provisional `AppSettings` DB/enrollment settings.

---

## 2. SQLite Lifecycle, Pragmas, Migrations & Concurrency (`database/` / `MOD-REPO`)
- **Database-Level vs Per-Connection Pragmas:**
  - `PRAGMA journal_mode=WAL;` is configured and verified (`== "wal"`) once at `initialize()` as a database-level setting.
  - `PRAGMA synchronous=FULL;`, `PRAGMA foreign_keys=ON;`, and `PRAGMA busy_timeout=<db_busy_timeout_ms>;` are applied and verified on **every** new connection.
- **Lock Ownership & Thread-Safety:**
  - `SQLiteDatabase` owns `_lifecycle_lock = threading.RLock()` (lifetime of the `SQLiteDatabase` instance) protecting `initialize()` and `close()`.
  - Connections and active transaction state (`_tx_conn`, `_tx_depth`) are tracked in `threading.local()` so threads never share an unsynchronized connection.
- **Transaction & Savepoint Policy:**
  - Outer `transaction()` executes `BEGIN IMMEDIATE` -> `COMMIT` on depth `0` exit (or `ROLLBACK` on exception). Lock contention raises `DatabaseError("DB_001")`.
  - Nested `transaction()` calls (`depth > 0`) use `SAVEPOINT sp_<depth>` / `RELEASE SAVEPOINT sp_<depth>` / `ROLLBACK TO SAVEPOINT sp_<depth>` so inner blocks never prematurely commit the outer transaction.
- **WAL Checkpointing:** `close()` runs `wal_checkpoint(TRUNCATE)` only after lifecycle lock acquisition when no active transactions remain; checks `(busy, log, checkpointed)` and returns `False` (never reporting a busy checkpoint as successful).
- **Ordered Atomic Migrations & Corruption Recovery:**
  - Each migration `(version, ddl_list)` executes atomically inside `BEGIN IMMEDIATE ... COMMIT` along with `INSERT INTO schema_migrations`. If interrupted/failed, SQLite rolls back both DDL and version insert so the next `initialize()` recovers cleanly without resetting the DB.
  - Unsupported future schema versions (`max_version > SUPPORTED_SCHEMA_VERSION`) and `PRAGMA integrity_check != "ok"` fail closed with `DatabaseError("DB_002")` — **never** silently recreating a corrupted DB.
- **PH-02 Compatibility:** Preserves `app.main.check_sqlite_health()` read-only (`?mode=ro`), non-creating checks.

---

## 3. Template Protection, Embedding Validation & Duplicate Guard (`MOD-ENR`)
- **`TemplateProtectorProtocol`:** `protect(raw_bytes: bytes) -> bytes` and `unprotect(stored_bytes: bytes) -> bytes`. `EnvAPassthroughTemplateProtector` is an `Env A` placeholder only (no encryption-at-rest claim while `FG-DEC-026` is `OPEN`). Any protection/unprotection failure fails closed (`DatabaseError("DB_001")` / `EnrollmentError("ENR_001")`).
- **Embedding Validation:** Single `embedding_dim` policy (default `128`, configurable), 1D floating `np.ndarray` (`float32`), finite values, `norm > 1e-6`, L2-normalized before duplicate comparison and persistence. Validates `model_version` and `preprocessing_version` match the active enrollment session; partially validated samples are never persisted.
- **Cosine Duplicate Guard (NOT Biometric Recognition):** $\text{clip}(\hat{u}\cdot\hat{v}, -1.0, 1.0)$ on L2-normalized vectors against `Active` and `Inactive` templates (excluding `current_operator_id` during re-enrollment). Provisional threshold `0.75` (`>=` -> `ENR_002`).

---

## 4. Consent, Operator Lifecycle & Atomic Re-Enrollment (`MOD-ENR`)
- **Consent Enforcement:** `create_operator` requires `consent_ack=True`, `consent_version`, and `consent_purpose` (`ENR_004` on missing/false/invalid). `withdraw_consent(operator_id, purge_templates: bool = False)` sets `consent_recorded=0`, transitions to `Inactive`, blocks future enrollment/re-enrollment (`ENR_004`), and only purges templates when explicitly requested (preserving `FG-DEC-026`/`027` `OPEN`).
- **Operator State Machine:** `Pending -> Active | Removed`, `Active <-> Inactive`, `Active | Inactive -> Removed` (`Removed` is terminal & idempotent; `OP-<uuid4>` permanent and never reused). `get_all_enrolled_templates()` retains both `Active` and `Inactive`.
- **Re-Enrollment Atomicity:** Existing templates remain intact until `complete_enrollment()` commits template replacement, `operators` update, and `SystemEvent` inside one `BEGIN IMMEDIATE ... COMMIT` transaction. Any failure rolls back and preserves prior templates and status.
