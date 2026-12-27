# ForkliftGuard — PH-06 Change & Ambiguity Register (Revised)

**Document ID:** `FG-PH06-CHG-001`  
**Phase:** `PH-06`  
**Date:** `2026-12-27`

---

| ID | Topic | Frozen Doc Reference | Ambiguity / Provisional Design | Disposition |
|---|---|---|---|---|
| `PH06-AMB-01` | `MOD-ENR` embedding extraction before `MOD-REC` (`PH-07`) | `TECH` Sec `5.8` vs `PLAN` Phase 6/7 | `MOD-ENR` requires embeddings during `capture_sample()`, while `MOD-REC` (SFace) is deferred to `PH-07`. | Define `EmbeddingExtractorProtocol` **only** in `app/interfaces.py` (`extract(AlignedFace) -> tuple[np.ndarray, str]`). Use deterministic test doubles in `PH-06`; wire `MOD-REC` in `PH-07`. |
| `PH06-AMB-02` | `FG-DEC-026` template encryption & key management | `DECISIONS.md` (`OPEN`), `TECH` Sec `9` | Specific at-rest encryption (SQLCipher vs AES-GCM) is `OPEN` until `PH-12`/`PH-14`. | Define `TemplateProtector` boundary (optional cipher hook; `Env A` stores L2-normalized `float32` bytes in `BLOB` with `.gitignore` exclusion, `0600` POSIX permission note, zero raw-image retention, zero embedding logging). Keep `FG-DEC-026` `OPEN`. |
| `PH06-AMB-03` | `enrollment.required_samples`, `max_samples`, `duplicate_threshold`, `session_timeout_s` | `TECH` Sec `5.8` (`TBD`) | Numeric enrollment parameters are `TBD` in frozen docs. | Add provisional `Env A` defaults in `AppSettings`: `enrollment_required_samples=3`, `enrollment_max_samples=10`, `enrollment_duplicate_threshold=0.75`, `enrollment_session_timeout_s=300.0`, `db_busy_timeout_ms=5000`. Clearly marked provisional. |
| `PH06-AMB-04` | `FG-DEC-027` consent metadata & retention policy | `DECISIONS.md` (`OPEN`), `PRD` Sec `20` | Exact retention days & legal consent text are `OPEN` until `PH-17`. | Store `consent_recorded`, `consent_timestamp`, `consent_version`, `consent_purpose` bound to `operator_id`; support `withdraw_consent()`; discard raw frames immediately; keep `FG-DEC-027` `OPEN`. |
| `PH06-AMB-05` | Corrupted DB & schema version mismatch handling | `TECH` Sec `9` (`DB_002`) | `TECH` Sec `9` specifies `PRAGMA integrity_check` failure -> `ERROR` (`DB_002`). | Fail closed with `DatabaseError("DB_002")` on integrity failure or unsupported future schema version. **Never** silently delete or recreate a corrupted DB. |
