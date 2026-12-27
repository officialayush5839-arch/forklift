# ForkliftGuard — PH-08 Privacy and Security Review (`AGENT-06`)

**Document ID:** `FG-PH08-SEC-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

- **Raw-Frame & Buffer Hygiene:** `TemporalLivenessBuffer` retains only the bounded `min_frames` window in volatile memory and calls `.clear()` on `reset()`, `close()`, track `CHANGED`/`LOST`/`MULTI_FACE_ABORTED`, or session change. Zero raw images or spoof frames are written to disk by default.
- **Logging Redaction:** Structured logs record `is_live`, `confidence`, `reason_code`, `model_version`, and `track_id` only; raw frames and pixel buffers are never logged or placed in exception messages.
- **Model Integrity & Fail-Closed:** Local ONNX load requires SHA-256 verification before activation (`LIV_004` on mismatch). Only `LIVE_CANDIDATE` permits `is_live=True` (provisional PAD candidate only, never identity auth or start authorization). `SPOOF_SUSPECTED`, `INCONCLUSIVE`, `INSUFFICIENT_EVIDENCE`, and `ERROR` all fail closed (`is_live=False` or `LivenessError`).
- **Replay & Contamination Prevention:** Duplicate `frame_id`s, non-monotonic `timestamp_ns`, expired evidence age, and cross-session/cross-track inputs are rejected (`LIV_002` / `LIV_003`).
- **No Unverified Encryption Claims:** `FG-DEC-026` and `FG-DEC-027` remain `OPEN`.
