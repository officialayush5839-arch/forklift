# ForkliftGuard — PH-04 Architecture Review (`AGENT-01`)

**Phase:** `PH-04` — Face Detection (`MOD-DET`) and Face Tracking (`MOD-TRK`) (`Environment A`)  
**Reviewer:** `AGENT-01` (Principal Systems Architect)  
**Verdict:** **`PASS — CONSISTENT WITH SYSTEM_ARCHITECTURE.md & TECHNICAL_SPECIFICATION.md`**

- **Module Boundaries:** `app/vision/` separates [contracts.py](../app/vision/contracts.py), [detection.py](../app/vision/detection.py), [tracking.py](../app/vision/tracking.py), and [pipeline.py](../app/vision/pipeline.py) (`CameraService -> FaceDetector -> FaceTracker`) with zero circular imports and zero `PH-05`+ quality/alignment/recognition/liveness logic.
- **PH-03 Integration:** Consumes `CameraService` (`CameraService = CameraManager`) and `FramePacket` without duplicating camera ownership or opening hardware on import.
- **Provisional Defaults (`FG-DEC-012`, `FG-DEC-015`):** `conf_threshold=0.6`, `nms_threshold=0.3`, `input_size=(320, 320)`, `iou_threshold=0.3`, `max_lost_frames=3` are explicitly marked as provisional `Env A` defaults; `FG-DEC-012` (`PROPOSED`) and `FG-DEC-015` (`OPEN`) remain unresolved pending `PH-14` RPi 5 benchmarks.
- **Geometric Continuity vs. Biometric Identity:** `FaceTracker` establishes **geometric bounding-box continuity** via IoU, **not** biometric identity. It cannot by itself guarantee that the same physical person remains in front of the camera if a replacement occurs seamlessly within the same box; biometric identity remains the responsibility of `MOD-REC` (`PH-07`) and `MOD-LIV` (`PH-08`).
- **Dependencies:** Reuses `opencv-python-headless==5.1.0.95` (`cv2.FaceDetectorYN` verified on Python `3.14.6`); zero new packages added.
