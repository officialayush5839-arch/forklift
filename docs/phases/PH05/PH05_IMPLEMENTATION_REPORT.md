# ForkliftGuard — PH-05 Implementation Report

**Document ID:** `FG-PH05-IMPL-001`  
**Phase:** `PH-05` — Frame Quality Assessment (`MOD-QUA`) and Face Alignment & Preprocessing (`MOD-ALN`)  
**Environment:** `Env A` — Windows Laptop Prototype  
**Date:** `2026-12-27`  
**Baseline Commit:** `6ad336f63e99b78d1f3070e47583c8f6941595a3` (`master`)

---

## 1. Implemented Files

| File | Role | Primary Owner |
|---|---|---|
| `app/vision/quality/contracts.py` | `QualityError`, `QualityConfig` (provisional `FG-DEC-016`), `QualityResult` | AGENT-03 |
| `app/vision/quality/metrics.py` | `compute_blur_laplacian`, `compute_brightness_contrast`, `compute_2d_pose_geometry` | AGENT-03 |
| `app/vision/quality/assessor.py` | `QualityAssessor` (`assess_tracking`, `assess`, `from_settings`) + `FrameValidator = QualityAssessor` | AGENT-03 |
| `app/vision/quality/__init__.py` | `MOD-QUA` public exports | AGENT-03 |
| `app/vision/alignment/contracts.py` | `CANONICAL_5PT_112`, `AlignmentError`, `AlignmentConfig`, `AlignedFace` | AGENT-04 |
| `app/vision/alignment/aligner.py` | `FaceAligner` (`align`, `from_settings`) with LMEDS 4-DOF similarity transform + geometry validation | AGENT-04 |
| `app/vision/alignment/__init__.py` | `MOD-ALN` public exports | AGENT-04 |
| `app/vision/pipeline.py` | Extended `VisionStepOutput` (`quality`, `aligned`) & `VisionPipeline(..., quality=None, aligner=None)` | AGENT-01 |
| `app/vision/__init__.py` | Re-exported `MOD-QUA` and `MOD-ALN` public APIs | AGENT-01 |
| `app/config.py` | Added provisional `FG_*` `quality_*` and `alignment_version` fields + validators | AGENT-05 |

---

## 2. Key Design & Safety Properties

1. **Current-Frame & Session Association (`MOD-QUA`):**
   - `QualityAssessor.assess_tracking(frame, tracking, detection_result=None)` enforces `tracking.evidence_valid`, `tracking.session_status == "ACTIVE"`, `tracking.active_track is not None`, `tracking.frame_id == frame.frame_id`, `track.lost_frames == 0`, `track.frame_ids[-1] == frame.frame_id`, and session consistency (`frame.session_id`).
   - Historical `track.frame_ids[:-1]` frames are rejected (`QUA_001`).
2. **Quality Metrics & Error Codes (`MOD-QUA`):**
   - `QUA_004`: Face size (`min(w, h) < min_face_size_px`), out-of-bounds bbox/landmarks, or invalid eye distance (`< min_eye_distance_px` or reversed `right_eye[0] >= left_eye[0]`).
   - `QUA_002`: Laplacian variance blur score (`< min_blur_score`).
   - `QUA_003`: Mean brightness outside `[min_brightness, max_brightness]` or grayscale std contrast (`< min_contrast_std`).
   - `QUA_004`: 2D roll angle (`|roll_deg| > max_roll_deg`) or 2D yaw asymmetry heuristic (`yaw_asymmetry > max_yaw_asymmetry`).
3. **Alignment (`MOD-ALN`):**
   - Maps YuNet 5-point landmarks `[right_eye, left_eye, nose, right_mouth, left_mouth]` 1-to-1 to provisional `CANONICAL_5PT_112` (`112x112`, `align_5pt_112_v1`).
   - Uses `cv2.estimateAffinePartial2D(..., method=cv2.LMEDS)` and validates: finite 2x3 matrix, `inliers >= min_inliers` (`4`), positive determinant (`det > 0`, no reflection), isotropic scale in `[min_scale, max_scale]`, rotation within `max_rotation_deg`, and max reprojection error `<= max_reprojection_error_px` (`6.0`).
   - Applies `cv2.warpAffine(..., flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)`. Zero fallback to unaligned crop on failure (`ALN_001`).
4. **Pipeline Gating & Backward Compatibility:**
   - `VisionPipeline` preserves PH-04 behavior when `quality=None, aligner=None`.
   - When configured, `aligner` executes **only** when `quality.passed is True`. On `LOST`, `CHANGED`, `MULTI_FACE_ABORTED`, or `QUA_*` rejection, `aligned` is `None`.
5. **Scope Boundaries:**
   - Six frozen governing documents (`PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`, `DECISIONS.md`) were **not** modified.
   - Zero `PH-06`+ (`MOD-REC`, `MOD-LIV`, `MOD-ENR`, `MOD-REPO`, `MOD-AUTH`, `MOD-HAL`) code was added.
