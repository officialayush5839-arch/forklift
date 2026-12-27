# ForkliftGuard — PH-08 Model and Dependency Assessment (`AGENT-04`, Revised)

**Document ID:** `FG-PH08-MOD-001`  
**Phase:** `PH-08` (`FG-DEC-014` Remains `OPEN`)  
**Date:** `2026-12-27`

---

## 1. Licensing, Provenance & Variant Specification (No Model Downloaded During Planning)
- **Source Repository License:** `minivision-technology/Silent-Face-Anti-Spoofing` is licensed under **Apache-2.0**.
- **Model-Weight License & Redistribution:** Exact weight-file license and any redistribution/attribution notices from the upstream release MUST be verified before bundling weights.
- **Selected Primary Variant:** **`MiniFASNetV2`** (primary candidate) with **`MiniFASNetV1SE`** as an alternative candidate. **Preprocessing and output semantics are NOT assumed identical between `MiniFASNetV2` and `MiniFASNetV1SE`** and must be verified per variant from the official inference code before activation.
- **ONNX Artifact Provenance & SHA-256 Procedure:** Official release or reproducible PyTorch-to-ONNX export verified locally; `compute_file_sha256()` checked before `cv2.dnn.readNetFromONNX()`. Checksum is **`PENDING VERIFICATION`** (no checksum invented; no model downloaded during planning).

## 2. Preprocessing, Face-Plus-Context Crop & Output Contract
- **Face-Plus-Context Crop Definition (Distinct from `PH-05` `AlignedFace`):**
  - `PH-05` `AlignedFace` (`112x112`) tightly aligns 5 facial landmarks and strips surrounding context.
  - `MOD-LIV` derives its `80x80` face+context crop directly from the **original full `FramePacket.image_bgr`** and **`FaceDetection.bbox`** using expanded square/context scaling (`2.7x` bbox scale for `MiniFASNetV2`, `4.0x` for `MiniFASNetV1SE`, clamped/zero-padded at frame borders and resized to `80x80`) so screen bezels, paper edges, and background moire remain visible.
- **Tensor Contract:** Input `(1, 3, 80, 80)` `float32` (exact `BGR` vs `RGB` channel order and `[0, 255]` vs normalized scaling verified per variant); Output `(1, 3)` softmax logits (exact class-index mapping for bona fide live vs spoof classes verified per variant before activation).
- **Runtime & Cleanup:** `.venv` has `opencv-python-headless==5.1.0` (`cv2.dnn.readNetFromONNX` with CPU `DNN_BACKEND_OPENCV` / `DNN_TARGET_CPU`) and `HAS_ONNXRUNTIME=False`. Verify `cv2.dnn` compatibility at provisioning; fail closed (`LIV_004`) on init/inference error with partial-init cleanup and idempotent `close()`.
