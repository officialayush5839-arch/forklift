# ForkliftGuard — PH-05 Execution Plan (Revised v2)

**Date:** `2026-12-27`  
**Phase:** `PH-05` — Frame Quality Assessment (`MOD-QUA`) & Face Alignment (`MOD-ALN`)  
**Environment:** `Environment A` (Laptop Software Prototype, `APR-CHG-004`)  
**Status:** `/plan` Revision v2 — Awaiting Explicit Human Owner Approval

---

## 1. Scope & Architecture
Implement `MOD-QUA` and `MOD-ALN` strictly downstream of `MOD-DET` and `MOD-TRK` (`CameraService -> FaceDetector -> FaceTracker -> QualityAssessor -> FaceAligner`) without modifying the six frozen governing documents or introducing `PH-06`+ recognition, liveness, enrollment, or hardware logic.

---

## 2. Unambiguous Current-Frame Association Rule (Inspected PH-04 Contracts)
Inspection of `app/vision/tracking.py` (`FaceTracker.update`, line 239) confirms **`TrackState.frame_ids` is historical** (append-only `list[str]` across the track's lifetime). Therefore `frame.frame_id in track.frame_ids` is insufficient and could allow replaying an old frame.

Before `MOD-QUA` or `MOD-ALN` processes any frame:
1. `frame.capture_status == "OK"` and `frame.image_bgr` is a valid `uint8` `(H, W, 3)` BGR array.
2. `tracking.evidence_valid is True`, `tracking.session_status == "ACTIVE"`, `tracking.active_track is not None`.
3. `track = tracking.active_track` satisfies `track.status == "ACTIVE"`, `track.detection is not None`, and `track.lost_frames == 0`.
4. **Current-frame check:** `len(track.frame_ids) > 0`, `track.frame_ids[-1] == frame.frame_id`, and `tracking.frame_id == frame.frame_id`.
5. **Session check:** If `frame.session_id is not None`, `frame.session_id == tracking.session_id == track.session_id`.
6. **No arbitrary multi-track selection:** `TrackingResult` holds a single `active_track`; if `DetectionResult` is also supplied or checked, `face_count == 1` is required.
7. `MOD-ALN` receives the exact `track.detection` and `track.track_id` validated by `MOD-QUA` (`QualityResult.passed is True`, `QualityResult.frame_id == frame.frame_id`, `QualityResult.track_id == track.track_id`).

---

## 3. Exact `MOD-QUA` Metric Definitions & Provisional Thresholds (`FG-DEC-016` `OPEN`)

All ROI metrics operate on `roi_bgr = frame.image_bgr[y:y+h, x:x+w]` (strictly inside `[0, W] x [0, H]`, non-empty) converted via `gray = cv2.cvtColor(roi_bgr, cv2.COLOR_BGR2GRAY)` (`uint8`):

| Metric | Exact Mathematical Definition & Landmark Indices | Units | Valid Range | Provisional `Env A` Default | Boundary & Invalid-Input Rule | Error Code |
|---|---|---|---|---|---|---|
| **Face Size** | `min(w, h)` from `detection.bbox` | `px` | `>= 1` | `min_face_px = 60` | Pass if `>= min_face_px` | `QUA_004` |
| **Blur** | `float(cv2.Laplacian(gray, cv2.CV_64F).var())` | var | `> 0.0` | `min_blur_var = 80.0` | Pass if finite and `>= min_blur_var` | `QUA_002` |
| **Brightness** | `float(gray.mean())` | `[0, 255]` | `0 <= min < max <= 255` | `min=40.0`, `max=220.0` | Pass if `min <= mean <= max` | `QUA_003` |
| **Contrast** | `float(gray.std())` | `[0, 127.5]` | `>= 0.0` | `min_contrast = 15.0` | Pass if `>= min_contrast` | `QUA_003` |
| **2D Eye Roll** | `dx = landmarks_5pt[1,0] - landmarks_5pt[0,0]`, `dy = landmarks_5pt[1,1] - landmarks_5pt[0,1]`, `eye_dist = hypot(dx, dy)` | `deg` | `(0.0, 90.0)` | `max_roll_deg = 25.0` | Reject if `dx <= 0` (reversed) or `eye_dist < min_eye_distance_px` (`5.0`) or `abs(deg(atan2(dy, dx))) > max_roll_deg` | `QUA_004` |
| **2D Yaw Asym.** | `eye_mid_x = 0.5 * (landmarks_5pt[0,0] + landmarks_5pt[1,0])`; `yaw_asym = abs(landmarks_5pt[2,0] - eye_mid_x) / eye_dist` | ratio | `(0.0, 2.0)` | `max_yaw_asymmetry = 0.45` | Reject if `dx <= 0` or `eye_dist < min_eye_distance_px` (`5.0`) or non-finite or `yaw_asym > max_yaw_asymmetry`. **2D geometric heuristic only, NOT 3D yaw estimation.** | `QUA_004` |

*(All defaults above are explicitly **provisional `Env A` defaults**, not production-calibrated; `FG-DEC-016` remains `OPEN`.)*

---

## 4. Exact YuNet-to-Canonical Landmark Mapping & Transformation Validation (`MOD-ALN`)

Inspection of `app/vision/detection.py` (`YuNetDetectorBackend.detect`, line 103) confirms `row[4:14].reshape(5, 2)` extracts YuNet's 5 landmarks in exact semantic order (`TECH` Sec 5.2):

| Source Index (`landmarks_5pt[i]`) | Semantic Landmark | Viewer-Space Position (Frontal) | Canonical `112x112` Target Coordinate |
|---|---|---|---|
| `0` | `right_eye` | Viewer's left eye (smaller `x`) | `(38.2946, 51.6963)` |
| `1` | `left_eye` | Viewer's right eye (larger `x`) | `(73.5318, 51.5014)` |
| `2` | `nose` | Nose tip (center) | `(56.0252, 71.7366)` |
| `3` | `right_mouth` | Viewer's left mouth corner | `(41.5493, 92.3655)` |
| `4` | `left_mouth` | Viewer's right mouth corner | `(70.7299, 92.2041)` |

*(Marked provisional `align_5pt_112_v1` until `PH-07` SFace/ArcFace recognition model compatibility is verified.)*

### Transformation & Validation Rules
1. **Direction & Estimation:** `M, inliers = cv2.estimateAffinePartial2D(src_pts, dst_pts, method=cv2.LMEDS)` estimates the forward 4-DOF similarity matrix `M` (`2x3` `float64`) mapping **source landmarks -> canonical `112x112` template coordinates** (`dst = M @ [src_x, src_y, 1]^T`).
2. **Pre-Checks:** Finite `(5, 2)` landmarks within frame bounds, `dx > 0`, `eye_dist >= min_eye_distance_px` (`5.0 px`).
3. **Matrix & Inlier Checks:** `M is not None`, `M.shape == (2, 3)`, `np.isfinite(M).all()`, `inliers is not None and inliers.shape[0] == 5 and int(inliers.sum()) >= 3`, `scale = hypot(M[0, 0], M[0, 1])` within `[min_scale=0.05, max_scale=20.0]` (provisional), `det_2x2 = M[0,0]*M[1,1] - M[0,1]*M[1,0] > 1e-6` (rejects reflection/collapse).
4. **Reprojection Error Check:** Compute `err_i = hypot((M[0,0]*sx + M[0,1]*sy + M[0,2]) - dx, (M[1,0]*sx + M[1,1]*sy + M[1,2]) - dy)` across all 5 landmarks; reject with `AlignmentError("ALN_001")` if `max(err_i) > max_reprojection_error_px` (provisional `12.0 px` for `112x112`). This ensures swapped eyes/mouth, mirrored landmarks, or distorted transforms cannot pass merely because `det_2x2` and `scale` are positive.
5. **Warp:** `cv2.warpAffine(frame.image_bgr, M, (112, 112), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)` (forward mapping, no `WARP_INVERSE_MAP`). Validate `(112, 112, 3)` `uint8`, non-empty, finite. **Zero silent fallback to unaligned crops.**

---

## 5. `FrameValidator` Alias, Pipeline Compatibility & Configuration
- **`FrameValidator = QualityAssessor`** retained in `app/vision/quality/` solely for `IMPLEMENTATION_PLAN.md` Phase 5 naming parity.
- **`VisionPipeline(camera, detector, tracker, quality=None, aligner=None)`** preserves `PH-04` behavior when `None`; clears downstream outputs on `LOST`, `CHANGED`, `MULTI_FACE_ABORTED`, `reset()`, or session change.
- **`AppSettings`** holds single-source `FG_*` provisional fields with `QualityAssessor.from_settings(settings)` and `FaceAligner.from_settings(settings)`.

---

## 6. Expanded Test Matrix (`TEST-UNIT-QUA-01`, `TEST-AI-003`, `TEST-UNIT-ALN-01`, `TEST-INT-013`)
- **`tests/vision/test_quality.py` (`TEST-UNIT-QUA-01`, `TEST-AI-003`):** All 6 metric boundaries, reversed/coincident eyes (`dx <= 0`, `eye_dist < 5.0`), historical `frame_id` replay (`f1` when `track.frame_ids == ["f1", "f2"]`), mismatched `frame_id`/`session_id`, `lost_frames > 0`, `LOST`/`CHANGED`/`MULTI_FACE_ABORTED` rejection, determinism, invalid config.
- **`tests/vision/test_alignment.py` (`TEST-UNIT-ALN-01`):** Known-coordinate landmark mapping, swapped eyes/mouth, horizontal mirroring, excessive reprojection error (`ALN_001`), invalid inlier mask, reflection (`det <= 0`), extreme scale, non-finite/coincident landmarks, input immutability, determinism.
- **`tests/vision/test_ph05_integration.py` (`TEST-INT-013`):** `Detection -> Tracking -> Quality -> Alignment`, quality rejection blocks alignment, historical frame replay blocked, `LOST`/`CHANGED`/`MULTI_FACE_ABORTED`/reset isolation, PH-04 backward compatibility (`quality=None, aligner=None`).
