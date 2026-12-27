# ForkliftGuard — PH-08 Decision Register (`AGENT-09`)

**Document ID:** `FG-PH08-DEC-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

| Decision ID | Question | Options | Safety / Privacy / Compat Impact | Status |
|---|---|---|---|---|
| `FG-DEC-014` | Dedicated PAD model selection | Silent-Face-Anti-Spoofing (`MiniFASNetV2`/`V1SE` ONNX) vs FeatherNet vs multi-frame RGB texture | No blink-only allowed; single RGB camera cannot defeat 3D silicone masks | `OPEN` (Recommend MiniFASNet ONNX candidate) |
| `FG-DEC-018` | Liveness threshold & `min_frames` | Provisional `0.50` / `min_frames=3` vs calibrated operating point | Governs APCER vs BPCER | `OPEN` (Provisional `Env A` only) |
| `FG-DEC-019` | Inference runtime | `cv2.dnn.readNetFromONNX` (zero new deps) vs `onnxruntime` | Must run natively on RPi 5 ARM64 in `PH-14` | `OPEN` |
| `FG-DEC-026` / `027` | Template protection & retention | Preserved from `PH-06`/`PH-07` | No raw spoof images saved | `OPEN` |
