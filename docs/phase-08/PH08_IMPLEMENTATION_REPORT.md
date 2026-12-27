# ForkliftGuard — PH-08 Implementation Report (Updated)

**Document ID:** `FG-PH08-IMPL-001`  
**Phase:** `PH-08` — Liveness & Presentation-Attack Detection (`MOD-LIV`)  
**Environment:** `Env A` — Windows Laptop Prototype  
**Date:** `2026-12-27`

---

## 1. Files Created & Modified
- `app/config.py`: Added provisional `liveness_*` settings (`liveness_threshold=0.50`, `liveness_inconclusive_margin=0.05`, `liveness_min_frames=3`, `liveness_max_evidence_age_ms=2000`, `liveness_bbox_scale=2.7`, `liveness_model_version`).
- `app/liveness/`: `contracts.py`, `validator.py`, `temporal.py` (thread-safe `RLock` bounded `TemporalLivenessBuffer`), `backend.py`, `service.py`, `__init__.py`.

## 2. Model Provenance, Licensing & Preprocessing Verification
- **Artifact:** `models/2.7_80x80_MiniFASNetV2.onnx` (`1,743,581` bytes, SHA-256 `b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907`).
- **Provenance & Licensing:** Downloaded from `yakhyo/face-anti-spoofing` GitHub release (`MiniFASNetV2.onnx`), exported from Minivision `Silent-Face-Anti-Spoofing` (Apache-2.0 source repo; weight redistribution/notice must be confirmed before production bundling).
- **Preprocessing & Output Class Mapping:** `extract_face_context_crop()` extracts an `80x80` BGR `uint8` face+context crop from original `FramePacket.image_bgr` + `FaceDetection.bbox` (`scale=2.7`, distinct from `PH-05` `112x112` `AlignedFace`), transposed to NCHW `(1, 3, 80, 80)` `float32` `[0, 255]`, and softmaxed across `(1, 3)` logits (`live_class_index=1`).
- **Honesty Caveat:** The recorded SHA-256 verifies artifact byte identity, **not** real-world spoof-detection authenticity or correctness; physical webcam spoof trials are required to empirically validate `MiniFASNetV2` behavior.
