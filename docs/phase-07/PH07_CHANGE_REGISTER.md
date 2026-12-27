# ForkliftGuard — PH-07 Change & Ambiguity Register (`AGENT-09`)

**Document ID:** `FG-PH07-CHG-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

| ID | Topic | Frozen Doc Reference | Ambiguity / Provisional Design | Disposition |
|---|---|---|---|---|
| `PH07-AMB-01` | SFace model provisioning & SHA-256 | `TECH` Sec `5.6`, `DECISIONS.md` `FG-DEC-013` | `face_recognition_sface_2021dec.onnx` is not yet in `models/`. | Provision locally with verified SHA-256 only after owner approves PH-07 implementation. |
| `PH07-AMB-02` | Provisional $\tau_{sim}$ & $\Delta_{margin}$ | `TECH` Sec `5.6` (`TBD`), `FG-DEC-017` (`OPEN`) | Exact thresholds are `TBD` until calibration. | Use provisional `Env A` defaults (`0.40`, `0.08`) clearly labeled non-production. |
| `PH07-AMB-03` | Uncommitted `PH-04`–`PH-06` Git baseline | Repository state | `PH-04`–`PH-06` files are uncommitted on `master`. | Recommend owner-authorized recovery commit/tag before starting PH-07 implementation. |
