# ForkliftGuard — PH-05 Requirements & Safety Traceability Matrix

**Document ID:** `FG-PH05-TRACE-001`  
**Phase:** `PH-05`  
**Date:** `2026-12-27`

---

| Requirement / Rule / Decision | Source Reference | Implementation Location | Test ID / Evidence | Status |
|---|---|---|---|---|
| `FR-007` (Quality rejection) | `PRD.md`, `TECH` Sec `5.4` | `app/vision/quality/assessor.py`, `metrics.py` | `TEST-UNIT-QUA-01`, `TEST-AI-003` | `VERIFIED` |
| `FR-008` (5-pt face alignment `112x112`) | `PRD.md`, `TECH` Sec `5.5` | `app/vision/alignment/aligner.py`, `contracts.py` | `TEST-UNIT-ALN-01`, `TEST-INT-013` | `VERIFIED` |
| `SAFETY-006` (Fail closed on invalid/poor frame) | `AGENTS.md` | `QualityAssessor`, `FaceAligner`, `VisionPipeline` | `test_quality.py`, `test_alignment.py`, `test_ph05_integration.py` | `VERIFIED` |
| `SAFETY-007` (Bind to current `track_id` & session) | `AGENTS.md` | `QualityAssessor.assess_tracking()`, `assess()` | `test_historical_frame_replay_mismatched_session_and_inactive_tracks_rejected` | `VERIFIED` |
| `FG-DEC-003` (Alignment & preprocessing) | `DECISIONS.md` | `CANONICAL_5PT_112`, `align_5pt_112_v1` | `TEST-UNIT-ALN-01` (provisional until PH-07 model check) | `VERIFIED (ENV A)` |
| `FG-DEC-016` (Quality thresholds) | `DECISIONS.md` | `QualityConfig`, `AppSettings.quality_*` | Remains `OPEN`; `Env A` provisional defaults validated | `OPEN (PROVISIONAL)` |
