# ForkliftGuard — PH-08 Presentation-Attack Threat Model (`AGENT-03`)

**Document ID:** `FG-PH08-THREAT-001`  
**Phase:** `PH-08` (`MOD-LIV`)  
**Date:** `2026-12-27`

---

| Attack Category | Attacker Capability | Sensor / Input | Proposed Detection Signal | Expected System Response | Known Limitations | Required Test | Residual Risk |
|---|---|---|---|---|---|---|---|
| **Printed Photo** (`2D` static paper) | High-res color print of enrolled operator | RGB webcam frames (`640x480`) | Passive RGB PAD texture/moire/depth cues + multi-frame score | `is_live=False`, `LIV_001` | Matte/high-DPI prints in ideal lighting can lower passive separation | `TEST-LIVE-002` / `TEST-SEC-001` | Medium (mitigated by calibration) |
| **Phone Photo** (`2D` backlit screen) | Smartphone displaying still photo | RGB webcam frames | Passive RGB PAD screen-bezel/specular/moire + multi-frame | `is_live=False`, `LIV_001` | OLED low-glare displays reduce screen artifacts | `TEST-LIVE-003` / `TEST-SEC-002` | Medium |
| **Tablet / Monitor Photo** | Large high-DPI display | RGB webcam frames | Passive RGB PAD context-crop + texture cues | `is_live=False`, `LIV_001` | Large screens may fill frame beyond face+context crop | `TEST-LIVE-004` | Medium |
| **Video Replay** (phone/tablet playing recorded video) | Recorded clip with natural blinks & head motion | RGB webcam frames | Multi-frame RGB PAD texture/screen artifacts *(blink-only explicitly banned)* | `is_live=False`, `LIV_001` | High-res OLED video replay without screen bezel visible is hard for RGB-only PAD | `TEST-LIVE-005` / `TEST-SEC-003` | High for RGB-only without active/depth IR |
| **Camera Frame Injection / Duplicate Replay** | Software/driver replaying identical frames | `FramePacket` timestamps & `frame_id` | Monotonic `timestamp_ns`, unique `frame_id`, `CAM_003` stale check | `LIV_003` / `LIV_002` | OS-level virtual camera requires hardware/OS trust | `TEST-UNIT-LIV-01` | Low–Medium in `Env A` |
| **Track Swap Mid-Session** | Spoof or impostor swapped onto track | `(session_id, track_id, frame_ids)` | Strict `MOD-TRK` `track_id` & `frame_id` binding with `MOD-REC` | `LIV_003` (invalidate & restart) | Relies on `MOD-TRK` `CHANGED` / `LOST` continuity | `TEST-INT-003` / `TEST-LIVE-009`–`012` | Low |
| **Partial Occlusion / Low Light** | PPE, hand, dim cabin | `QualityResult` + RGB frames | Reject poor quality upstream (`MOD-QUA`); insufficient frames -> `LIV_002` | `is_live=False`, `LIV_002` | Extreme darkness degrades RGB texture cues | `TEST-LIVE-008` | Medium (fail-closed) |
| **3D Silicone Mask / Deepfake** | Sophisticated 3D mask or real-time deepfake | Single RGB camera only | **Out of sensor capability** for single RGB camera | Documented sensor limitation; cannot claim reliable detection | Single 2D RGB camera lacks depth/IR/thermal | N/A (documented limitation) | High (requires IR/depth hardware upgrade) |

- **Distinction of Outcomes:** `LIVE_CANDIDATE` (`is_live=True`), `SPOOF_SUSPECTED` (`is_live=False`, `LIV_001`), `INCONCLUSIVE` (`is_live=False`, `LIV_002`), `INSUFFICIENT_EVIDENCE` (`is_live=False`, `LIV_002`), and `ERROR` (`is_live=False`, `LIV_003` track/session/frame mismatch or `LIV_004` model fault). Failed/inconclusive checks **never** convert to `is_live=True`.
