# ForkliftGuard — PH-04 Task Breakdown

**Phase:** `PH-04` — Face Detection (`MOD-DET`) and Face Tracking (`MOD-TRK`) (`Environment A`)  
**Sources:** [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (`v1.0.4`, Phase 4), [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (`v1.0.4`, Sec 5.2, Sec 5.3), [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) (`v1.0.5`)

| Task ID | Description | Requirements / Decisions | Safety Rules | Target Files |
|---|---|---|---|---|
| `PH04-T01` | Define `MOD-DET` / `MOD-TRK` contracts (`DetectorConfig`, `TrackerConfig`, `FaceDetection`, `DetectionResult`, `TrackState`, `TrackingResult`, `DetectorError`, `TrackerError`) | `FR-003`, `FR-024`, `FG-DEC-012`, `FG-DEC-015` | `SAFETY-006`, `SAFETY-007` | `app/vision/contracts.py` |
| `PH04-T02` | Implement `FaceDetector` (`MOD-DET`) with SHA-256 verification (`DET_003`), strict frame/output validation (`DET_004`), `YuNetDetectorBackend`, and `FakeDetectorBackend` | `FR-003`, `TECH` Sec 5.2 | `SAFETY-006`, `SAFETY-014` | `app/vision/detection.py` |
| `PH04-T03` | Implement `FaceTracker` (`MOD-TRK`) with `TrackingResult`, IoU association, `max_lost_frames` (`TRK_001`), face-swap invalidation (`TRK_002`), and `MULTI_FACE_ABORTED` lockout (`TRK_003`) | `FR-024`, `FG-DEC-004`, `FG-DEC-015`, `TECH` Sec 5.3 | `SAFETY-007`, `SAFETY-001` | `app/vision/tracking.py` |
| `PH04-T04` | Integrate `CameraService -> FaceDetector -> FaceTracker` (`VisionPipeline`) and provisional `AppSettings` fields | `TECH` Sec 5.1–5.3, `FG-DEC-009` | `SAFETY-006`, `SAFETY-007` | `app/vision/pipeline.py`, `app/vision/__init__.py`, `app/config.py` |
| `PH04-T05` | Implement & run `TEST-UNIT-DET-01`, `TEST-AI-001`, `TEST-UNIT-TRK-01`, `TEST-AI-002a/b`, `TEST-INT-012` | `TESTING_AND_VALIDATION.md` | `SAFETY-001`–`015` | `tests/test_detection.py`, `tests/test_tracking.py`, `tests/test_vision_integration.py` |
| `PH04-T06` | Run `PH-01`–`PH-03` regression, `ruff`, `black`, `pip check`, `AGENT-12` audit, `AGENT-13` verification & author `PH-04` docs | `AGENTS.md` Sec 16 | `SAFETY-014`, `SAFETY-015` | `docs/PH04_*.md` |
