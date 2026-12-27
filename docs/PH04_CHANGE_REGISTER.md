# ForkliftGuard — PH-04 Change Register

| File | Change | Reason | Decision / Req | Impact |
|---|---|---|---|---|
| `app/vision/__init__.py`, `contracts.py`, `detection.py`, `tracking.py`, `pipeline.py` | Created `MOD-DET`, `MOD-TRK`, `TrackingResult`, `VisionPipeline` | Implement `PH-04` face detection & session-bound tracking | `FR-003`, `FR-024`, `FG-DEC-004` | Zero `PH-05`+ or hardware/GPIO code |
| `app/config.py` | Added optional provisional `detector_*` and `tracking_*` fields | Allow `AppSettings` configuration without hardcoding production calibration | `FG-DEC-012`, `FG-DEC-015` | `PH-02`/`PH-03` defaults preserved |
| `tests/test_detection.py`, `test_tracking.py`, `test_vision_integration.py` | Created 18 hardware-independent `PH-04` tests | Verify `TEST-UNIT-DET-01`, `TEST-AI-001`, `TEST-UNIT-TRK-01`, `TEST-AI-002a/b`, `TEST-INT-012` | `TESTING_AND_VALIDATION.md` | `18 / 18` passed (`75 / 75` total) |
| `docs/PH04_*.md`, `docs/PHASE_AUTHORIZATION_REGISTER.md` | Created 10 `PH-04` docs; updated `PH-04` row | Complete `PH-04` governance, audit & verification | `AGENTS.md` Sec 16 | Six frozen governing docs **100% untouched** |
