# ForkliftGuard — PH-07 Requirements Traceability Matrix (`AGENT-09`, Revised)

**Document ID:** `FG-PH07-TRACE-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

| Requirement ID | Canonical Source | Requirement | Planned Component | Test ID | Acceptance Criterion | Required Evidence | Status |
|---|---|---|---|---|---|---|---|
| `FR-006` | `PRD.md` Sec 18 | Embedding extraction & all-enrolled matching (`Active`+`Inactive`) | `SFaceBackend`, `IdentityMatcher`, `FaceRecognizer` | `TEST-UNIT-REC-01`, `TEST-AI-004`, `TEST-ACC-001`–`002` | `Active` matches >= $\tau_{sim}$ with margin >= $\Delta_{margin}$; unknown/ambiguous rejected | Unit/integration & ROC/EER logs | `PLANNED` |
| `FR-008` | `PRD.md` Sec 18 | Identify `Inactive` candidate | `IdentityMatcher`, `FaceRecognizer` | `TEST-UNIT-REC-01`, `TEST-ACC-003` | `Inactive` candidate returns `INACTIVE_MATCH` (never filtered out) | Inactive match test logs | `PLANNED` |
| `NFR-015` | `PRD.md` Sec 19 | Scalability at max enrolled count | `IdentityMatcher` | `TEST-ACC-022` | Latency & accuracy measured at 100+ operators | Scale benchmark log | `PLANNED` |
| `SAFETY-006` | `AGENTS.md` Sec 9 | Fail closed on model/DB/template/version faults | `SFaceBackend`, `validator.py`, `FaceRecognizer` | `TEST-UNIT-REC-01` | Faults raise `REC_003`/`REC_004`/`DB_001`/`DB_002`; zero false matches | Fault-injection test logs | `PLANNED` |
| `SAFETY-007` | `AGENTS.md` Sec 9 | Bind evidence to `(session_id, track_id, frame_id)` | `FaceRecognizer.recognize_step()` | `TEST-AI-004` | Mismatched/unpassed frames rejected | Step-association test logs | `PLANNED` |
| `FG-DEC-013` | `DECISIONS.md` | SFace vs ArcFace selection | `SFaceBackend` | Real-model eval | Checksum & provenance verified at provisioning | `PROPOSED` | `OPEN` |
| `FG-DEC-017` | `DECISIONS.md` | $\tau_{sim}$ & $\Delta_{margin}$ calibration | `IdentityMatcher` | Biometric eval | Subject-disjoint ROC/EER calibration | `OPEN` | `OPEN` |
