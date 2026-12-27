# ForkliftGuard — PH-06 Scope and Dependency Audit (Revised)

**Document ID:** `FG-PH06-SCOPE-001`  
**Phase:** `PH-06` — Operator Enrollment and Biometric Database  
**Date:** `2026-12-27`  
**Author:** `AGENT-01` (Phase Governance Auditor) & `AGENT-03` (System Architect)

---

## 1. Resolution of Critical Pre-Execution Scope Gate

The initial PH-06 prompt referenced an earlier informal mapping (`PH-06: MOD-ALN`) alongside `PH-05: MOD-QUA and MOD-ALN`. Inspection of the six frozen governing documents resolves this unambiguously:

- **`IMPLEMENTATION_PLAN.md` (Section 7, Phase 6):** Defines `PH-06` as **Operator Enrollment and Biometric Database** (`MOD-ENR`, `MOD-REPO`, `database/`).
- **`TECHNICAL_SPECIFICATION.md` (Sections 5.8, 5.9, 9):** Defines `MOD-ENR` (`EnrollmentService`), `MOD-REPO` (`OperatorRepo`, `TemplateRepo`), and the 6-table SQLite WAL schema.
- **`TESTING_AND_VALIDATION.md` (Section 6, Phase 6):** Defines `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01`, `TEST-UNIT-DB-01`, `TEST-INT-002`, and `TEST-INT-006`.
- **`PHASE_AUTHORIZATION_REGISTER.md`:** Lists `PH-06` as `Operator Enrollment and Biometric Database` with prerequisites `PH-02` and `PH-05`.

**Conclusion:** There is **no** canonical scope conflict. `MOD-ALN` (`FaceAligner`, `CANONICAL_5PT_112`) was completed in `PH-05`; `PH-06` consumes `MOD-QUA` + `MOD-ALN` and implements `database/`, `MOD-REPO`, and `MOD-ENR` in `Environment A` only, while keeping `MOD-REC` (`PH-07`) strictly deferred.

---

## 2. Canonical Scope & Dependency Table

| Item | Canonical Definition | Existing Implementation | PH-06 Action |
|---|---|---|---|
| **Phase Objective** | SQLite WAL schema, ordered migrations, unbounded operator lifecycle, permanent non-reusable IDs (`IMPLEMENTATION_PLAN.md` Phase 6) | `database/`, `MOD-REPO`, `MOD-ENR` do not exist yet (`check_sqlite_health` exists in `app/main.py`) | Implement `database/`, `MOD-REPO`, `MOD-ENR`; preserve `check_sqlite_health` compatibility |
| **Modules** | `database/`, `MOD-REPO`, `MOD-ENR` | `app/vision/` has `PH-04`/`PH-05` | Implement `app/database/` and `app/enrollment/`; **do not** duplicate `MOD-ALN` |
| **Requirements** | `FR-005`, `FR-015`, `FR-017`, `SAFETY-006` | `PH-05` satisfies `FR-007`, `FR-008` | Implement & test `FR-005`, `FR-015`, `FR-017`, `SAFETY-006` |
| **Consumed Interfaces** | `MOD-QUA` (`QualityResult`), `MOD-ALN` (`AlignedFace`, `preprocessing_version`), `AppSettings`, `MOD-MON`, `check_sqlite_health` | Implemented in `PH-02` & `PH-05` | Consume via `VisionPipeline` & `EmbeddingExtractorProtocol` (interface only) |
| **Deferred Modules** | `MOD-REC` (`PH-07`), `MOD-LIV` (`PH-08`), `MOD-AUTH`/`MOD-SESS` (`PH-09`), `api/`/`dashboard/` (`PH-11`) | Not implemented | **Defer strictly**; define `EmbeddingExtractorProtocol` only (zero SFace/recognition code) |
| **Decisions** | `FG-DEC-003`, `FG-DEC-010`, `FG-DEC-025`, `FG-DEC-026` (`OPEN`), `FG-DEC-027` (`OPEN`) | Logged in `DECISIONS.md` | Preserve `OPEN` status; use provisional `Env A` defaults |
| **Dependencies** | `PH-02` (`VERIFIED`), `PH-05` (`FULL VALIDATION PASS`) | Both verified (`88 passed`) | Remains in `/plan` mode until explicit human owner approval |
