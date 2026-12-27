# ForkliftGuard — PH-07 Canonical Requirements Audit (`AGENT-01`, Revised)

**Document ID:** `FG-PH07-REQ-001`  
**Phase:** `PH-07` — Face Recognition and Identity Matching (`MOD-REC`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`

---

- **Scope:** `MOD-REC` (`app/recognition/`) per `IMPLEMENTATION_PLAN.md` Phase 7, `TECHNICAL_SPECIFICATION.md` Sec 5.6, and `TESTING_AND_VALIDATION.md` Phase 7.
- **Requirements:** `FR-006`, `FR-008`, `NFR-015`, `SAFETY-006`, `SAFETY-007`.
- **Domain Separation:** `MOD-REC` produces `RecognitionEvidence` (`MATCH_CANDIDATE`, `INACTIVE_MATCH`, `UNKNOWN`, `AMBIGUOUS`) and canonical `REC_001`–`REC_004` errors only. Authentication denial codes (`AUT_001`) and start-control logic remain strictly deferred to `PH-09` (`MOD-AUTH`).
- **Deferred:** `MOD-LIV` (`PH-08`), `MOD-AUTH`/`MOD-SESS` & `FR-007` $K$-of-$N$ (`PH-09`), `MOD-HAL` (`PH-10`), `api/`/`dashboard/` (`PH-11`).
