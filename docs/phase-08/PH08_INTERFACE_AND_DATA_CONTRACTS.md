# ForkliftGuard — PH-08 Interface and Data Contracts (`AGENT-05`, Revised)

**Document ID:** `FG-PH08-IF-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

## 1. Canonical Contracts (`TECHNICAL_SPECIFICATION.md` Sec 5.7)
- **`LivenessInput`:** `session_id: str`, `track_id: str`, `frames: list[FramePacket]`, `detections: list[FaceDetection]` *(populated via `TemporalLivenessBuffer` from validated `ACTIVE` `TrackingResult` steps so every frame/detection is bound to `track_id` without modifying `FramePacket` or `FaceDetection`)*.
- **`LivenessEvidence`:** `session_id: str`, `track_id: str`, `frame_ids: list[str]`, `is_live: bool`, `confidence: float`, `outcome: LivenessOutcome`, `reason_code: str`, `model_version: str`, `duration_ms: float = 0.0`.

## 2. Explicit Liveness Decision Contract (5 Distinct Outcomes)

| `LivenessOutcome` | `is_live` Permitted? | Canonical `reason_code` | Condition & Semantics |
|---|---|---|---|
| `LIVE_CANDIDATE` | `True` *(ONLY here)* | `"LIVE_PASS"` | Provisional PAD candidate only (`score >= threshold`, `>= min_frames`, all tracking/temporal/binding checks pass). Never represents identity auth or forklift start authorization. |
| `SPOOF_SUSPECTED` | `False` | `"LIV_001"` | Model indicates presentation attack (`score < threshold`). |
| `INCONCLUSIVE` | `False` | `"LIV_002"` | Ambiguous/borderline PAD score or inconsistent multi-frame variance; fails closed. |
| `INSUFFICIENT_EVIDENCE` | `False` | `"LIV_002"` | `< min_frames`, expired/stale sequence, duplicate frames, or poor upstream quality; fails closed. |
| `ERROR` | `False` | `"LIV_003"` or `"LIV_004"` | Track/session/frame mismatch (`LIV_003`), model/inference fault (`LIV_004`), invalid input, or failed binding; fails closed. |

- **Fail-Closed Rule:** `is_live=True` is **strictly forbidden** for `SPOOF_SUSPECTED`, `INCONCLUSIVE`, `INSUFFICIENT_EVIDENCE`, and `ERROR`.
- **Configuration (`LivenessConfig` / `AppSettings`):** `liveness_model_path`, `liveness_model_sha256`, `liveness_threshold` (provisional `0.50`, `FG-DEC-018 OPEN`), `liveness_min_frames` (provisional `3`), `liveness_max_evidence_age_ms` (provisional `2000`), `liveness_model_version`.
