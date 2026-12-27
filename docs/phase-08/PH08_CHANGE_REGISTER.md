# ForkliftGuard — PH-08 Change & Ambiguity Register (`AGENT-09`)

**Document ID:** `FG-PH08-CHG-001`  
**Phase:** `PH-08`  
**Date:** `2026-12-27`

---

| ID | Topic | Frozen Doc Reference | Ambiguity / Risk | Disposition |
|---|---|---|---|---|
| `PH08-AMB-01` | `onnxruntime` vs `cv2.dnn` | `TECH` Sec `5.7`, `.venv` | `onnxruntime` is not installed (`HAS_ONNXRUNTIME=False`). | Verify MiniFASNet ONNX compatibility with `cv2.dnn.readNetFromONNX` before adding any new dependency. |
| `PH08-AMB-02` | `LIV_001`–`LIV_004` vs prompt `LIV_005` | `TECH` Sec `5.7` | Frozen `TECH` Sec `5.7` defines `LIV_001`–`LIV_004` (`LIV_003` covers track/session mismatch). | Preserve canonical `LIV_001`–`LIV_004`; use `LivenessOutcome` for sub-states without inventing `LIV_005`. |
| `PH08-AMB-03` | Uncommitted `PH-04`–`PH-07` Git baseline | Repository state | `PH-04`–`PH-07` files remain uncommitted on `master`. | Recommend owner-authorized baseline commit/tag before starting PH-08 implementation. |
