# ForkliftGuard — PH-08 Architecture (`AGENT-05`, Revised)

**Document ID:** `FG-PH08-ARCH-001`  
**Phase:** `PH-08` (`MOD-LIV`)  
**Date:** `2026-12-27`

---

## Proposed `app/liveness/` Module Separation
1. `app/liveness/contracts.py`: `LivenessError` (`LIV_001`–`LIV_004`), `LivenessOutcome` (`LIVE_CANDIDATE`, `SPOOF_SUSPECTED`, `INCONCLUSIVE`, `INSUFFICIENT_EVIDENCE`, `ERROR`), `LivenessConfig`, `LivenessInput`, `LivenessEvidence`, `LivenessBackend` protocol.
2. `app/liveness/validator.py`: Input & temporal sequence validator (frame dimensions/dtype/finite check, monotonic `timestamp_ns`, duplicate `frame_id` rejection, max evidence age, `(session_id, track_id)` consistency -> `LIV_003` / `LIV_002`).
3. `app/liveness/temporal.py`: `TemporalLivenessBuffer` (bounded per-session/per-track ring buffer ingesting `VisionStepOutput` / `TrackingResult`, auto-clearing on `CHANGED`, `LOST`, `MULTI_FACE_ABORTED`, session change, or `reset()`, and tracking consumed binding keys to block reuse).
4. `app/liveness/backend.py`: `MiniFASNetBackend` (derives face+context crop from **original full `FramePacket.image_bgr`** + **`FaceDetection.bbox`** with variant-specific bbox scale—distinct from `PH-05` `112x112` `AlignedFace`—runs `cv2.dnn.readNetFromONNX` with SHA-256 verification and `close()`) + `FakeLivenessBackend`.
5. `app/liveness/service.py`: `LivenessDetector` (`load()`, `evaluate(LivenessInput) -> LivenessEvidence`, `verify_binding(rec_ev, liv_ev, current_frame_id, tracking_result)`, `reset()`, `close()`).
6. `app/liveness/__init__.py`: Public exports.
