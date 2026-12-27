# ForkliftGuard — PH-07 Test Strategy & Biometric Evaluation Protocol (`AGENT-07`, Revised)

**Document ID:** `FG-PH07-TSTRAT-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

## 1. Mocked Unit Tests (`FakeRecognitionBackend` — `TEST-UNIT-REC-01`)
1. Model checksum mismatch (`REC_003`) & missing/corrupted model file (`REC_003`).
2. Model initialization failure & failed initialization cleanup (`close()` called, `is_ready() == False`).
3. Invalid inference output (wrong shape, wrong dtype, non-finite).
4. NaN, Inf, zero-vector, and wrong-dimension embeddings rejected (`REC_003`).
5. L2 normalization correctness on unnormalized vectors.
6. Version mismatches (`model_version` & `preprocessing_version` -> `REC_004`).
7. Empty template database (`UNKNOWN`, `REC_001`).
8. Equal-score candidates ($M = 0.0 < \Delta_{margin}$ -> `AMBIGUOUS`, `REC_002`).
9. Exact threshold boundary ($S_1 == \tau_{sim}$ passes; $S_1 < \tau_{sim}$ -> `UNKNOWN`).
10. Exact ambiguity boundary ($M == \Delta_{margin}$ passes; $M < \Delta_{margin}$ -> `AMBIGUOUS`).
11. Multiple templates per operator (max-similarity aggregation).
12. Inactive strongest candidate (`INACTIVE_MATCH`, no `AUT_001` emitted).
13. Database failure (`DB_001`/`DB_002` propagated fail-closed).
14. Template protection failure (`TemplateProtectorProtocol.unprotect` raises -> `DB_002`).
15. Zero biometric data (embeddings/raw images) in logs or exception messages.
16. Zero recognition-to-start-control (`MOD-HAL`/`MOD-AUTH`) dependency.

## 2. Real SFace Integration & Evaluation Protocol (Post-Approval, Separate from Unit Mocks)
- **Integration (`TEST-AI-004`, `TEST-ACC-001`–`003`, `TEST-ACC-022`):** Real `AlignedFace` -> `SFaceBackend` -> `TemplateRepo` -> `FaceRecognizer` across `100+` operators, `Inactive`, `Removed`, empty DB, and fault injection.
- **Biometric Evaluation Protocol:**
  - **Genuine & Impostor Pairs:** Construct all same-subject distinct-image pairs (genuine) and cross-subject pairs (impostor), strictly **subject-disjoint** between calibration and evaluation splits.
  - **Metrics:** FAR, FRR, ROC curve, AUC, EER, ambiguous-match rate, and 95% confidence intervals (Wilson/bootstrap where sample count permits).
  - **Conditions:** Evaluate across lighting, pose, and image-quality variations.
  - **Limitations:** Explicitly document dataset size/demographics; **never** claim production readiness from a small demonstration dataset.
