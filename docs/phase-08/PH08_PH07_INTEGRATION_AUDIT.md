# ForkliftGuard — PH-07 Integration Audit (`AGENT-02`)

**Document ID:** `FG-PH08-INT-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Inspected Upstream Contracts (`PH-04`–`PH-07`)
- **`app/camera/contracts.py` (`PH-03`):** `FramePacket(frame_id, session_id, timestamp_ns, image_bgr, width, height, capture_status)`.
- **`app/vision/contracts.py` (`PH-04`):** `FaceDetection(bbox, landmarks_5pt, confidence, model_version)` and `TrackingResult(session_id, frame_id, session_status, active_track, evidence_valid)`.
- **`app/vision/pipeline.py` (`PH-04`/`05`):** `VisionStepOutput(frame, detection, tracking, quality, aligned)`.
- **`app/recognition/contracts.py` (`PH-07`):** `RecognitionEvidence(session_id, track_id, frame_id, candidate_operator_id, candidate_status, best_score, second_best_score, margin, outcome, model_version, reason_code)`.

## 2. Same-Track & Same-Frame Binding Risks Identified
1. **Stale-Frame / Replay Risk:** A temporal window must enforce strictly increasing `timestamp_ns`, unique `frame_id`s (no duplicate frame replay), and bounded age (`max_evidence_age_ms`).
2. **Cross-Session / Cross-Track Risk:** Every `FramePacket` and `FaceDetection` in `LivenessInput` must be ingested from an `ACTIVE` `TrackingResult` matching `liveness_input.session_id` and `track_id`; when paired with `RecognitionEvidence`, `(session_id, track_id)` and `rec_ev.frame_id == current_frame_id == liveness_evidence.frame_ids[-1]` must match (`LIV_003` otherwise).
3. **No Upstream Modification Required:** `MOD-LIV` can consume `FramePacket`, `FaceDetection`, `TrackingResult`, `QualityResult`, and optionally verify parity against `RecognitionEvidence` without altering `PH-04`–`PH-07` APIs.
