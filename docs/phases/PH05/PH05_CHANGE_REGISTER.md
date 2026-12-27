# ForkliftGuard — PH-05 Change Register

**Phase:** `PH-05` — Frame Quality Assessment (`MOD-QUA`) & Face Alignment (`MOD-ALN`)  
**Frozen Governing Documents:** `PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`, `DECISIONS.md` — **100% UNTOUCHED**.

| Item ID | Category | Description & Proposed Provisional Choice | Affected Req / Decision | Owner Approval Status |
|---|---|---|---|---|
| `PH05-AMB-01` | Unresolved Calibration (`FG-DEC-016`) | `TECH` Sec 5.4 leaves `min_blur_var`, `min_brightness`, `max_brightness`, `min_face_px`, `max_yaw_deg` as `TBD`. Provisional `Env A` defaults (`60px`, `80.0`, `40–220`, `15.0`, `25°`, `0.45`, `min_eye_distance_px=5.0`) proposed. | `FR-004`, `FG-DEC-016` (`OPEN`) | `OPEN` (Provisional `Env A` only; not production-calibrated) |
| `PH05-AMB-02` | Alignment Template (`MOD-ALN`) | `TECH` Sec 5.5 cites *"canonical ArcFace/SFace reference points"* (`112x112`) without listing numeric coordinates. Explicit 1-to-1 YuNet-to-`112x112` mapping (`align_5pt_112_v1`) proposed. | `TECH` Sec 5.5, `PH-07` (`MOD-REC`) | Provisional pending `PH-07` recognition parity verification |
| `PH05-AMB-03` | Naming Alias (`FrameValidator`) | `IMPLEMENTATION_PLAN.md` names `FrameValidator` while `TECH` Sec 5.4 names `QualityAssessor`. Alias `FrameValidator = QualityAssessor` proposed for compatibility. | `PLAN` Phase 5, `TECH` Sec 5.4 | Provisional `Env A` compatibility alias |
| `PH05-AMB-04` | Transform Validation Bounds | `TECH` Sec 5.5 does not specify `max_reprojection_error_px` or `scale` bounds for `estimateAffinePartial2D`. Provisional `max_reprojection_error_px=12.0`, `scale in [0.05, 20.0]`, `inliers >= 3` proposed. | `TECH` Sec 5.5 (`ALN_001`) | Provisional `Env A` validation bounds |
