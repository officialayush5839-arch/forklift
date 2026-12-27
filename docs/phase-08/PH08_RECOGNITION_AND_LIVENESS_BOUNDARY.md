# ForkliftGuard — PH-08 Recognition & Liveness Boundary (`AGENT-02` / `AGENT-05`, Revised)

**Document ID:** `FG-PH08-BOUND-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Strict Separation of Responsibilities
- `PH-07` (`MOD-REC`): *Whose face might this be?* -> `RecognitionEvidence`
- `PH-08` (`MOD-LIV`): *Does this presentation appear live?* -> `LivenessEvidence`
- `PH-09` (`MOD-AUTH`): *Are all 13 deterministic conditions satisfied to grant new start permission?*
- **Zero Authorization:** `MOD-LIV` never reads `forklift_running`, never calls `MOD-HAL`, and never emits `AUTHORIZED` / `DENIED`.

## 2. Opaque `session_id` Correlation (Zero `PH-09` `MOD-SESS` Dependency)
- `RecognitionEvidence` (`app/recognition/contracts.py`) and `TrackingResult` (`app/vision/contracts.py`) already expose `session_id: str`, `track_id: str` (via `active_track`), and `frame_id: str`. `MOD-LIV` treats `session_id` strictly as an opaque upstream correlation string and does **not** implement `MOD-SESS` (deferred to `PH-09`).

## 3. Strengthened Recognition-to-Liveness Evidence Binding (`FR-024`, `SAFETY-007`)
`verify_binding(rec_ev, liv_ev, current_frame_id, tracking_result, max_evidence_age_ms, consumed_keys)` enforces **all** of the following (never `frame_id in frame_ids` alone):
1. **Exact `session_id` equality:** `rec_ev.session_id == liv_ev.session_id == tracking_result.session_id`.
2. **Exact `track_id` equality:** `tracking_result.active_track is not None` and `rec_ev.track_id == liv_ev.track_id == tracking_result.active_track.track_id`.
3. **Designated Current-Frame Binding:** `rec_ev.frame_id == current_frame_id == tracking_result.frame_id` AND `current_frame_id == liv_ev.frame_ids[-1]` (the current evaluation frame at the head of the liveness window, not a historical frame).
4. **Upstream Tracking Validity:** `tracking_result.evidence_valid is True`, `tracking_result.session_status == "ACTIVE"`, `tracking_result.active_track.lost_frames == 0`, and `tracking_result.active_track.frame_ids[-1] == current_frame_id`.
5. **Freshness & Non-Reuse:** Liveness window timestamps are strictly monotonic, contain no duplicate `frame_id`s, age `<= max_evidence_age_ms`, and the `(session_id, track_id, current_frame_id)` binding key has not been previously consumed.
6. **Invalidation:** Any track change (`CHANGED`), loss (`LOST`), `MULTI_FACE_ABORTED`, session change, or binding failure invalidates the liveness evaluation (`LIV_003` / `LIV_002`, `is_live=False`).
