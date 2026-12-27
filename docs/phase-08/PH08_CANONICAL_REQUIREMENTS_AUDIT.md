# ForkliftGuard — PH-08 Canonical Requirements Audit (`AGENT-01`)

**Document ID:** `FG-PH08-REQ-001`  
**Phase:** `PH-08` — Liveness and Presentation-Attack Detection (`MOD-LIV`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`

---

## 1. Canonical Scope Extracted from Frozen Governing Documents
- **`IMPLEMENTATION_PLAN.md` (Phase 8):** Evaluate candidate dedicated anti-spoofing ONNX models (blink-only prohibited); implement `MOD-LIV` multi-frame inference bound strictly to `(session_id, track_id, frame_ids)` matching `MOD-REC`; reject track/session mismatches (`LIV_003`), insufficient evidence (`LIV_002`), and model faults (`LIV_004`); prepare physical spoof-test protocol (printed photos, phone photos, replay videos) and measure APCER/BPCER (`Gate C`).
- **`TECHNICAL_SPECIFICATION.md` (Section 5.7):**
  - Input: `LivenessInput(session_id: str, track_id: str, frames: list[FramePacket], detections: list[FaceDetection])`
  - Output: `LivenessEvidence(session_id: str, track_id: str, frame_ids: list[str], is_live: bool, confidence: float, reason_code: str, model_version: str)`
  - Public Interface: `evaluate(liveness_input: LivenessInput) -> LivenessEvidence`
  - Canonical Error Codes: `LIV_001` (liveness rejected / spoof detected), `LIV_002` (insufficient liveness evidence), `LIV_003` (track/session mismatch), `LIV_004` (model fault).
- **`TESTING_AND_VALIDATION.md` (Phase 8):** `TEST-UNIT-LIV-01`, `TEST-INT-003` (same-`track_id`/same-frame binding with `MOD-REC`), `TEST-LIVE-001`–`012`, `TEST-SEC-001`–`003`, `TEST-ACC-010`–`012`.

## 2. Requirements, Dependencies & Deferrals
- **In-Scope Requirements:** `FR-009` (PAD rejecting print/phone/video), `FR-024` (same-track recognition & liveness binding), `SAFETY-006`, `SAFETY-007`.
- **Prerequisites Verified:** `PH-04` (`MOD-DET`, `MOD-TRK`), `PH-05` (`MOD-QUA`, `MOD-ALN`), `PH-07` (`MOD-REC` — `PARTIAL VALIDATION PASS` for `Env A` software/runtime).
- **Explicitly Deferred:** `MOD-AUTH`/`MOD-SESS` (`PH-09`), `MOD-HAL` (`PH-10`), `api/`/`dashboard/` (`PH-11`), RPi/vehicle integration (`PH-14`–`PH-18`).
- **Unresolved Decisions:** `FG-DEC-014` (`OPEN` — PAD model selection), `FG-DEC-018` (`OPEN` — PAD threshold & `min_frames`), `FG-DEC-019` (`OPEN` — RPi inference runtime).
