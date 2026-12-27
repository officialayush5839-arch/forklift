# ForkliftGuard — PH-08 Test Strategy (`AGENT-07`, Revised)

**Document ID:** `FG-PH08-TSTRAT-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Mocked Unit Tests (`FakeLivenessBackend` — `TEST-UNIT-LIV-01`)
- **Decision Contract (5 Outcomes):** `LIVE_CANDIDATE` (`is_live=True` only here), `SPOOF_SUSPECTED` (`LIV_001`, `is_live=False`), `INCONCLUSIVE` (`LIV_002`, `is_live=False`), `INSUFFICIENT_EVIDENCE` (`LIV_002`, `is_live=False`), `ERROR` (`LIV_003`/`LIV_004`, `is_live=False`).
- **Invalid Input & Sequence:** Wrong image dims/dtype, empty frame, non-finite values, missing landmarks, poor quality, insufficient sequence length (`< min_frames`), duplicate `frame_id`s, out-of-order `timestamp_ns`, expired evidence age (`LIV_002`).
- **Strengthened Evidence Binding (`verify_binding`):**
  - Stale recognition evidence (`rec_ev.frame_id != current_frame_id` or `!= liv_ev.frame_ids[-1]`) -> `LIV_003`.
  - Frame mismatch, track mismatch (`rec_ev.track_id != liv_ev.track_id`), session mismatch (`rec_ev.session_id != liv_ev.session_id`) -> `LIV_003`.
  - Invalid upstream `TrackingResult` (`LOST`, `CHANGED`, `MULTI_FACE_ABORTED`, `evidence_valid=False`) -> `LIV_003`.
  - Evidence reuse (re-submitting an already-consumed `(session_id, track_id, current_frame_id)` tuple) -> `LIV_003`.
- **Model & Crop Preprocessing:** Variant-specific `MiniFASNetV2` (`2.7x`) vs `MiniFASNetV1SE` (`4.0x`) face+context crop derivation from original `FramePacket` + `FaceDetection.bbox` (distinct from `PH-05` `112x112` `AlignedFace`), missing/corrupt ONNX (`LIV_004`), SHA-256 mismatch (`LIV_004`), partial init cleanup, invalid model output / inference exception (`LIV_004`), `reset()`, idempotent `close()`, concurrent invocation.

## 2. Presentation Attack & Integration Tests (`TEST-INT-003`, `TEST-LIVE-001`–`012`, `TEST-SEC-001`–`003`, `TEST-ACC-010`–`012`)
- **Integration (`TEST-INT-003`):** `PH-04` (`MOD-DET`/`MOD-TRK`) + `PH-05` (`MOD-QUA`/`MOD-ALN`) + `PH-07` (`MOD-REC`) + `PH-08` (`MOD-LIV`): verify strengthened current-frame `(session_id, track_id, current_frame_id)` binding and track-swap invalidation (`LIV_003`).
- **Physical Spoof Categories (Aligned to `TESTING_AND_VALIDATION.md` Sec 8; Initial Smoke vs Formal Accuracy Eval Separated):**
  - `TEST-LIVE-001`: Genuine live operator (`is_live == True`)
  - `TEST-LIVE-002` / `TEST-SEC-001`: Printed photograph
  - `TEST-LIVE-003` / `TEST-SEC-002`: Smartphone screen photo
  - `TEST-LIVE-004`: Tablet/monitor screen photo
  - `TEST-LIVE-005` / `TEST-SEC-003`: Recorded video replay
  - `TEST-LIVE-006`: Other screen-based / cutout attacks
  - `TEST-LIVE-007`: Model unavailable / timeout (`LIV_004`)
  - `TEST-LIVE-008`: Low-confidence / insufficient evidence (`LIV_002`, partial occlusion, low light)
  - `TEST-LIVE-009`–`012`: `MOD-REC` + `MOD-LIV` combinations, track swap (`CHANGED`), and frame replay (`LIV_003`)
- **Regression:** Full `pytest -q` (currently `104 passed`), `black --check .`, `ruff check .`, `pip check`.
