# ForkliftGuard — PH-03 Task Breakdown

**Phase:** `PH-03` — Camera Management and Frame Acquisition (`MOD-CAM`, `Environment A`)  
**Sources:** [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (`v1.0.4`, Phase 3), [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (`v1.0.4`, Sec 5.1, Sec 11), [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) (`v1.0.5`)

| Task ID | Description | Requirements / Decisions | Safety Rules | Dependencies | Target Files |
|---|---|---|---|---|---|
| `PH03-T01` | Inspect specs & verify `opencv-python-headless` compatibility on Python `3.14.6` | `TECH` Sec 3 & 5.1, `FG-DEC-001` | `SAFETY-014` | `PH-02` | `requirements.txt` |
| `PH03-T02` | Define `MOD-CAM` contracts (`CameraConfig`, `FramePacket`, `CameraHealth`, `CameraSource`, `CameraError`) | `FR-001`, `FR-002`, `TECH` Sec 5.1 | `SAFETY-006`, `SAFETY-009` | `PH03-T01` | `app/camera/contracts.py` |
| `PH03-T03` | Implement `OpenCVCameraSource` and deterministic `FakeCameraSource` | `TECH` Sec 5.1, `FG-DEC-001` | `SAFETY-006` | `PH03-T02` | `app/camera/sources.py` |
| `PH03-T04` | Implement `CameraManager` (`open`, `read_frame`, `get_health`, `close`, `reconnect`, stale/corrupt/disconnect detection) | `FR-001`, `FR-002`, `TECH` Sec 5.1 | `SAFETY-006`, `SAFETY-015` | `PH03-T02`, `PH03-T03` | `app/camera/manager.py`, `app/camera/__init__.py` |
| `PH03-T05` | Integrate optional `camera_*` fields in `AppSettings` and `MOD-MON` logging | `TECH` Sec 10, Sec 12 | `SAFETY-014` | `PH02`, `PH03-T04` | `app/config.py` |
| `PH03-T06` | Implement & run `TEST-UNIT-CAM-01`, `TEST-INT-011`, `TEST-REC-001`, `TEST-ACC-013` (cam layer), privacy & failure tests | `REQ-FUNC-001`, `TESTING_AND_VALIDATION.md` | `SAFETY-001`–`015` | `PH03-T04`, `PH03-T05` | `tests/test_camera.py` |
| `PH03-T07` | Run `PH-01`/`PH-02` regression, `ruff`, `black`, `pip check`, `AGENT-12` audit & `AGENT-13` verification | `AGENTS.md` Sec 16 | `SAFETY-014`, `SAFETY-015` | `PH03-T06` | `docs/PH03_*.md` |
