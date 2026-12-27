# ForkliftGuard — PH-08 Real-Camera Validation Plan (`AGENT-07`, Revised)

**Document ID:** `FG-PH08-CAMVAL-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Initial Engineering Smoke Validation ONLY (`>= 10` Attempts per Category)
**Classification:** **Initial Engineering Smoke Validation ONLY** — verifies end-to-end camera/pipeline wiring, latency, and gross spoof/live response. **Does NOT establish statistical PAD accuracy or production readiness.**
- **Device & Pipeline:** Physical laptop webcam (`device_index=0`, `640x480`) via `CameraService` -> `FaceDetector` -> `FaceTracker` -> `QualityAssessor` -> `FaceAligner` -> `FaceRecognizer` + `LivenessDetector`.
- **Scenarios (`>= 10` attempts each, normal & low indoor light):**
  1. Genuine live operator (frontal & slight natural movement).
  2. Printed color photograph of operator.
  3. Smartphone screen displaying still photo.
  4. Tablet/phone playing prerecorded video clip (non-blink passive PAD).
  5. Track swap / occlusion mid-sequence (`CHANGED` / `LOST` -> `LIV_003`).
- **Privacy & Evidence:** Zero raw face/spoof images persisted to disk; record numerical scores, failure codes (`LIV_001`–`004`), and latency JSON only.

## 2. Separate Formal PAD Accuracy Evaluation Protocol
*(See [PH08_PERFORMANCE_AND_METRICS_PLAN.md](PH08_PERFORMANCE_AND_METRICS_PLAN.md) Sec 1 for the full subject-disjoint & session-disjoint calibration/evaluation protocol, dataset size justification, APCER/BPCER/ACER, and 95% confidence intervals.)*
