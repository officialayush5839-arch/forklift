# ForkliftGuard — PH-08 PAD Algorithm Assessment (`AGENT-04`)

**Document ID:** `FG-PH08-ALG-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

| Candidate Approach | Required Input | Dependencies | Compute Cost | Failure Modes & Sensitivity | Spoof Resistance | Suitable for `Env A` Prototype? |
|---|---|---|---|---|---|---|
| **1. Passive RGB PAD ONNX (`MiniFASNetV2` primary / `MiniFASNetV1SE` alt)** | `80x80x3` face+context crops from original `FramePacket` + `FaceDetection.bbox` (`2.7x` V2 / `4.0x` V1SE—variant-specific, distinct from PH-05 `112x112` aligned crop) | `cv2.dnn.readNetFromONNX` (verified in OpenCV `5.1.0`) or `onnxruntime` | Low–Moderate CPU (~5–20 ms/frame) | Sensitive to extreme dim lighting & unseen OLED screens; variant preprocessing/output indices differ | Detects print, phone, tablet, and many video replays via texture/context cues | **YES — Primary Recommended Candidate (`FG-DEC-014`)** |
| **2. Blink-Only / Landmark Motion** | 5-pt landmarks over time | `MOD-DET` only | Very low | **Trivially defeated** by video replay & photo-with-cutout; explicitly **PROHIBITED** by `PRD.md` & `DECISIONS.md` | Unacceptable | **NO (PROHIBITED)** |
| **3. Texture / Reflection Heuristics (LBP + Color)** | Grayscale/YCrCb/HSV ROI | OpenCV + NumPy | Very low (< 2 ms) | High false-reject across cabin lighting & camera sensors | Weak against high-DPI prints & OLED screens | **NO (Fallback baseline only if no ONNX model available)** |
| **4. Active Challenge-Response** (random head turn) | Landmarks + monotonic timer | `MOD-DET`, UI prompt | Low | Adds operator start delay; still vulnerable to real-time puppetry if unpaired with passive PAD; not required by `TECH` Sec 5.7 | Moderate against static photos only | **DEFERRED (Not in canonical `PH-08` scope)** |
