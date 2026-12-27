# ForkliftGuard — PH-07 Model and Backend Assessment (`AGENT-04`, Revised)

**Document ID:** `FG-PH07-MOD-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

## 1. Candidate Comparison (`FG-DEC-013` — Remains `PROPOSED`)

| Attribute | Option A: OpenCV SFace (`face_recognition_sface_2021dec.onnx`) | Option B: ArcFace MobileFaceNet / ResNet ONNX |
|---|---|---|
| **Provenance** | OpenCV Zoo (`opencv/opencv_zoo`, `models/face_recognition_sface/face_recognition_sface_2021dec.onnx`) | InsightFace / ONNX Model Zoo |
| **License & Redistribution** | OpenCV Zoo Apache-2.0 (verify exact `LICENSE` notice at provisioning before redistribution) | Varies by checkpoint (some non-commercial) |
| **Filename & Expected Size** | `face_recognition_sface_2021dec.onnx` (~36.9–38.7 MB) | Varies (~16–166 MB) |
| **Verified SHA-256** | **`PENDING VERIFICATION`** *(Do not invent checksum without downloading verified artifact)* | `PENDING VERIFICATION` |
| **OpenCV / CPU Compatibility** | `cv2.FaceRecognizerSF.create(model_path, "")` verified in OpenCV `5.1.0` (`HAS_SFACE=True`); CPU-compatible (`DNN_BACKEND_OPENCV`, `DNN_TARGET_CPU`), zero new deps | Requires `onnxruntime` or manual DNN preprocessing |
| **Input / Output Contract** | Input: `112x112x3` BGR `uint8` (`CANONICAL_5PT_112` parity); Output: `128-D float32` via `.feature()` | Input: `112x112x3` RGB normalized; Output: `512-D float32` |
| **Offline Init & Cleanup** | Local file only (no runtime network); SHA-256 verified before `create()`; partial-init cleanup + idempotent `close()` | Local file + SHA-256 |
| **Update & Compatibility Policy** | Templates tagged with `(model_version, preprocessing_version)`; mismatch triggers `REC_004` / `REENROLL_REQUIRED` via `TemplateRepo.count_mismatched_templates()` | Same |

**Recommendation (Pending Owner Approval):** Propose **SFace (`face_recognition_sface_2021dec.onnx`)** via `cv2.FaceRecognizerSF` for `Env A`, keeping `FG-DEC-013` **`PROPOSED`**. Zero models were downloaded during planning.
