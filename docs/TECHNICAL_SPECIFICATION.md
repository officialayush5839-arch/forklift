# ForkliftGuard — Technical Specification

**Document ID:** `FG-TECH-001`  
**Project:** ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System  
**Version:** `1.0.4`
**Status:** Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates)  

---

## SECTION 1 — Document Control

| Field | Value |
|---|---|
| **Document ID** | `FG-TECH-001` |
| **Document Name** | Technical Specification |
| **Project** | ForkliftGuard |
| **Version** | `1.0.4` |
| **Date** | `2026-12-26` |
| **Status** | Draft — Engineering Review Required |
| **Source PRD** | [docs/PRD.md](PRD.md) (v1.2.1) |
| **Source Architecture** | [docs/SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional) |
| **Source Decisions** | [docs/DECISIONS.md](DECISIONS.md) (v1.0.6) |
| **Document Owner** | Engineering Team |
| **Reviewers** | Software, AI/ML, Embedded, Safety, and Security Engineers |
| **Approval Status** | Unapproved — Pending Multidisciplinary Engineering, Safety, and OEM Review |

### Version History & Dependencies

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `1.0.0` | `2026-12-24` | Multidisciplinary Engineering Team | Initial complete implementation-level Technical Specification derived from `docs/PRD.md` v1.1.0 and `docs/SYSTEM_ARCHITECTURE.md` v1.1.0-provisional. |
| `1.0.1` | `2026-12-26` | Technical Documentation Lead | Standardized SQLite `PRAGMA synchronous=FULL;`; replaced legacy `DEC-*` references with canonical `FG-DEC-*` IDs; replaced `file:///` links with relative links; added `FR-024`–`FR-029` traceability. |
| `1.0.2` | `2026-12-26` | Technical Documentation Lead | Post-audit correction (`LOW-001`): standardized all test IDs (`UT-*`, `IT-*`, `ST-*`, `FT-*`, `TC-*`) to canonical `TEST-*` identifiers. |
| `1.0.3` | `2026-12-26` | Technical Documentation Lead | Synchronized Document Control source references to `PRD.md` v1.2.1, `SYSTEM_ARCHITECTURE.md` v1.1.3-provisional, and `DECISIONS.md` v1.0.3; updated conflict-handling note. |
| `1.0.4` | `2026-12-26` | Principal Integrator (`Agent 0`) | Synchronized source references to `SYSTEM_ARCHITECTURE.md` v1.1.4-provisional and `DECISIONS.md` v1.0.6. |

**Source Document Dependencies & Conflict Handling:**  
`docs/SYSTEM_ARCHITECTURE.md` (v1.1.4-provisional) is the primary technical design reference, and `docs/PRD.md` (v1.2.1) is the product-requirement source of truth. Earlier v1.1.0 alignment gaps were reconciled in `PRD.md` v1.2.0 (`FR-024`–`FR-029`, `OQ-19`), `PRD.md` v1.2.1 (`NFR-002`), and `SYSTEM_ARCHITECTURE.md` v1.1.2-provisional (`MED-001`); unresolved items remain flagged in Section 28.

---

## SECTION 2 — Purpose and Scope

This Technical Specification translates ForkliftGuard's product requirements and provisional system architecture into concrete, testable implementation contracts: module inputs/outputs, data structures, 8-step vision pipeline ordering, deterministic authorization rules, HAL/controller contracts, isolated `forklift_running` state handling, power-management restart recovery, SQLite schema, FastAPI contracts, configuration schemas, error codes, and test specifications.

- **In Scope:** All software modules (`5.1`–`5.11`), HAL/controller/power logical contracts (`6`–`7`), REST API (`8`), SQLite persistence (`9`), configuration (`10`), error/event schemas (`11`–`12`), security/privacy (`13`–`14`), performance/benchmarking (`15`–`16`), build profiles (`17`–`19`), and verification (`20`–`24`).
- **Out of Scope:** Application source code implementation, model training/downloading, physical pin-level vehicle wiring, and OEM safety certification claims.
- **Distinction of Statements:** Product requirements (`OBJ-*`, `FR-*`, `NFR-*`) and architectural invariants are mandatory; uncalibrated thresholds, hardware selections, and unmeasured latencies are explicitly marked `TBD`.

---

## SECTION 3 — System Technical Overview

ForkliftGuard executes as a local, offline Python modular monolith across three build profiles (`laptop_dev`, `bench_test`, `vehicle_prod`). Upon a valid start request (from the isolated hardware ignition-request input in vehicle/bench builds, or simulator/dev API in `laptop_dev`), and only when `forklift_running == NOT_RUNNING`, the system captures frames, detects faces (YuNet baseline), tracks a continuous `track_id`, validates frame quality, aligns the tracked face, generates embeddings (SFace baseline), compares against **all** enrolled operators (`Active` and `Inactive`), runs liveness on the **same `track_id` and corresponding frame sequence**, and evaluates all evidence in a deterministic Authorization Engine.

```mermaid
flowchart LR
    CAM["Camera Manager"] --> DET["Face Detector (YuNet)"]
    DET --> TRK["Face Tracker (track_id)"]
    TRK --> QUA["Quality Assessor"]
    QUA --> ALN["Face Aligner"]
    ALN --> REC["Face Recognizer (SFace)"]
    TRK --> LIV["Liveness Detector (Same track_id & frames)"]
    REC --> MATCH["Operator Matcher (All Enrolled)"]
    MATCH --> AUTH["Deterministic Auth Engine"]
    LIV --> AUTH
    RUN["forklift_running Monitor"] --> AUTH
    SESS["Session Manager"] --> AUTH
    AUTH <--> HAL["HAL / Interlock Controller (Independent TTL)"]
    AUTH --> DB["SQLite (WAL) & Audit Logger"]
```

---

## SECTION 4 — Technology Stack and Versions

| Component | Technology | Version | Purpose | Selection Status |
|---|---|---|---|---|
| **Runtime Language** | Python | `TBD — pin during implementation` (3.10+) | Core application & orchestration | Selected for prototype |
| **Computer Vision** | OpenCV (`opencv-python-headless` / `cv2`) | `TBD — pin during implementation` | Capture, alignment, quality metrics, DNN | Selected for prototype |
| **Face Detection** | YuNet ONNX | `TBD — pin during implementation` | Face & 5-pt landmark detection | Candidate — benchmark vs SCRFD |
| **Face Recognition** | SFace ONNX | `TBD — pin during implementation` | 128-D facial embeddings | Candidate — benchmark vs ArcFace |
| **Liveness Detection** | Dedicated Anti-Spoofing ONNX | `TBD — pin during implementation` | Print/screen/video spoof detection | Candidate — requires evaluation |
| **Numerical Ops** | NumPy | `TBD — pin during implementation` | L2 normalization & cosine similarity | Selected for prototype |
| **Inference Runtime** | ONNX Runtime / OpenCV DNN | `TBD — pin during implementation` | Local x86_64 & ARM64 inference | Candidate — benchmark on RPi 5 |
| **API Framework** | FastAPI + Uvicorn | `TBD — pin during implementation` | Local REST API & OpenAPI | Selected for prototype |
| **Data Validation** | Pydantic | `TBD — pin during implementation` (v2) | Typed request/response & config schemas | Selected for prototype |
| **Admin Dashboard** | Streamlit | `TBD — pin during implementation` | Local operational UI | Selected for prototype |
| **Database** | SQLite 3 (WAL mode) | `TBD — pin during implementation` | Offline ACID storage | Selected for target |
| **Testing** | pytest (+ httpx/pytest-asyncio) | `TBD — pin during implementation` | Unit, integration, security, fault tests | Selected for prototype |
| **Target OS / Init** | Raspberry Pi OS 64-bit + systemd | `TBD — pin during implementation` | Edge ARM64 OS & watchdog service | Candidate for target |

---

## SECTION 5 — Module-Level Technical Specifications

### SECTION 5.1 — Camera Manager (`MOD-CAM`)
1. **Module ID & Name:** `MOD-CAM` — Camera Manager
2. **Purpose:** Manage camera discovery, initialization, frame capture, health monitoring, and disconnect recovery.
3. **Responsibilities:** Discover/open configured camera; configure resolution/FPS; capture frames with monotonic timestamps; detect stale/frozen/missing frames; clean up handles. *(No specific camera model assumed.)*
4. **Dependencies:** OpenCV `VideoCapture` (or `Picamera2` adapter on RPi), `MOD-MON`, `MOD-CFG`.
5. **Input Data Structures:** `CameraConfig(camera_id: str, source: int | str, width: int, height: int, fps: int, read_timeout_ms: int, stale_frame_limit: int)`.
6. **Output Data Structures:**
   - `FramePacket`: `frame_id: str` (UUID/seq), `session_id: str | None`, `timestamp_ns: int`, `image_bgr: np.ndarray`, `camera_id: str`, `width: int`, `height: int`, `capture_status: Literal["OK","STALE","MISSING","CORRUPTED"]`.
   - `CameraHealth`: `online: bool`, `last_frame_ns: int`, `error_code: str | None`.
7. **Public Interfaces:** `open() -> None`, `read_frame(session_id: str | None) -> FramePacket`, `get_health() -> CameraHealth`, `close() -> None`.
8. **Internal Processing:** Opens device; reads BGR frame; verifies non-empty array, expected shape, and non-identical consecutive frame hash (detects frozen stream); assigns monotonic `timestamp_ns` and `frame_id`.
9. **Configuration Parameters:** `camera.source`, `camera.width` (`TBD`), `camera.height` (`TBD`), `camera.fps` (`TBD`), `camera.read_timeout_ms` (`TBD`), `camera.reconnect_interval_ms` (`TBD`).
10. **Error Codes:** `CAM_001` (init failure), `CAM_002` (disconnected), `CAM_003` (stale/frozen frame), `CAM_004` (corrupted frame).
11. **Failure Behavior:** Stale, missing, or corrupted frames set `capture_status != "OK"`, emit `CAM_002`/`003`/`004`, mark `CameraHealth.online = False`, and force `MOD-AUTH` to `ERROR` (fail-closed for new starts).
12. **Logging Requirements:** Log open/close, disconnects, and recovery events to `MOD-MON` (`SystemEvents`). Never log raw frame bytes.
13. **Security Requirements:** Keep frames in volatile memory only; no network video streaming.
14. **Unit Tests:** Mock `VideoCapture` returning valid, empty, frozen, and exception frames.
15. **Integration Tests:** Physical/simulated USB disconnect mid-session (`TEST-ACC-013`).

### SECTION 5.2 — Face Detection (`MOD-DET`)
1. **Module ID & Name:** `MOD-DET` — Face Detection
2. **Purpose:** Detect human faces and 5-point landmarks in captured frames (distinct from identity recognition).
3. **Responsibilities:** Load YuNet model (initial baseline) with SHA-256 verification; preprocess BGR frame; run inference; output standardized detections.
4. **Dependencies:** OpenCV `FaceDetectorYN` / ONNX Runtime, `MOD-MON`.
5. **Input Data Structures:** `FramePacket` (`capture_status == "OK"`).
6. **Output Data Structures:**
   - `FaceDetection`: `bbox: tuple[int, int, int, int]` (`x, y, w, h`), `landmarks_5pt: np.ndarray` (shape `(5, 2)` float32: right_eye, left_eye, nose, right_mouth, left_mouth), `confidence: float`, `model_version: str`.
   - `DetectionResult`: `frame_id: str`, `detections: list[FaceDetection]`, `face_count: int`, `inference_ms: float`.
7. **Public Interfaces:** `load(model_path: str, sha256: str) -> None`, `detect(frame: FramePacket) -> DetectionResult`, `is_ready() -> bool`.
8. **Internal Processing:** Resizes/pads input to configured detector dimensions; executes YuNet; filters by `det_conf_threshold` (`TBD`). No-face returns `face_count=0`; multiple faces returns `face_count >= 2`.
9. **Configuration Parameters:** `detector.model_path`, `detector.sha256`, `detector.conf_threshold` (`TBD`), `detector.nms_threshold` (`TBD`), `detector.input_size` (`TBD`).
10. **Error Codes:** `DET_001` (no face detected), `DET_002` (multiple faces detected), `DET_003` (model load/checksum failure), `DET_004` (inference failure).
11. **Failure Behavior:** Model load/inference failure transitions `MOD-AUTH` to `ERROR`.
12. **Logging Requirements:** Log model load, checksum status, and `DET_003`/`004` faults.
13. **Security Requirements:** Mandatory SHA-256 verification before model activation.
14. **Unit Tests:** Verify empty frame handling, 0-face, 1-face, 2-face outputs, and bad-checksum rejection.
15. **Integration Tests:** Benchmark YuNet vs. SCRFD on Env A & RPi 5.

### SECTION 5.3 — Face Tracking (`MOD-TRK`)
1. **Module ID & Name:** `MOD-TRK` — Face Tracking
2. **Purpose:** Maintain a continuous, verified face identity (`track_id`) across consecutive frames within a single authentication session so recognition and liveness operate on the **same tracked face and corresponding frames**.
3. **Responsibilities:** Create `track_id`; associate single-face detections across frames (IoU + landmark/centroid proximity); detect track continuity, track loss, track switching, and multi-face appearance; bind tracks strictly to `session_id`; expire tracks on session end.
4. **Dependencies:** `MOD-DET`, `MOD-MON`.
5. **Input Data Structures:** `DetectionResult`, `session_id: str`.
6. **Output Data Structures:**
   - `TrackState`: `track_id: str`, `session_id: str`, `status: Literal["ACTIVE","LOST","CHANGED","MULTI_FACE_ABORTED"]`, `detection: FaceDetection | None`, `consecutive_frames: int`, `lost_frames: int`, `frame_ids: list[str]`.
7. **Public Interfaces:** `start_session(session_id: str) -> None`, `update(detection_res: DetectionResult) -> TrackState`, `reset(session_id: str) -> None`.
8. **Internal Processing:**
   - On first 1-face frame: create `track_id`.
   - On subsequent 1-face frames: compute IoU/distance against active track. If within `tracking.iou_threshold` (`TBD`), update `track_id` and append `frame_id`. If outside threshold (face swapped/changed), set `status = "CHANGED"`, **invalidate all current verification evidence**, discard incompatible recognition/liveness results, and restart with a fresh `track_id`.
   - On 0-face frames: increment `lost_frames`; if `lost_frames > tracking.max_lost_frames` (`TBD`), set `status = "LOST"`, invalidate evidence, and restart.
   - On `>= 2` faces: set `status = "MULTI_FACE_ABORTED"`, invalidate current verification evidence, and reject per multi-face policy.
9. **Configuration Parameters:** `tracking.iou_threshold` (`TBD`), `tracking.max_lost_frames` (`TBD`), `tracking.min_track_frames` (`TBD`).
10. **Error Codes:** `TRK_001` (face track lost), `TRK_002` (tracked face changed), `TRK_003` (multi-face track abort).
11. **Failure Behavior:** Any `LOST`, `CHANGED`, or `MULTI_FACE_ABORTED` invalidates buffered recognition and liveness evidence immediately.
12. **Logging Requirements:** Log `TRK_001`–`003` with `session_id` and `track_id`.
13. **Security Requirements:** Prevents face-swap attacks between recognition and liveness frames.
14. **Unit Tests:** Synthetic sequence tests for continuous track, brief occlusion within tolerance, track loss, face swap, and sudden second face.
15. **Integration Tests:** End-to-end verification that recognition + liveness reject mismatched `track_id`s.

### SECTION 5.4 — Frame Quality Assessment (`MOD-QUA`)
1. **Module ID & Name:** `MOD-QUA` — Frame Quality Assessment
2. **Purpose:** Gate out blurry, poorly lit, occluded, undersized, or extreme-pose frames **after** detection and tracking, **before** alignment, recognition, and liveness.
3. **Responsibilities:** Validate `face_count == 1`; compute Laplacian variance (blur); check mean/histogram brightness; check bbox pixel dimensions; estimate yaw/pitch/roll from 5-pt landmarks; check landmark visibility/occlusion.
4. **Dependencies:** OpenCV, NumPy.
5. **Input Data Structures:** `FramePacket`, `TrackState` (`status == "ACTIVE"`).
6. **Output Data Structures:** `QualityResult`: `passed: bool`, `frame_id: str`, `track_id: str`, `reason_code: str | None`, `blur_score: float`, `brightness: float`, `face_size_px: int`, `pose_ok: bool`.
7. **Public Interfaces:** `assess(frame: FramePacket, track: TrackState) -> QualityResult`.
8. **Internal Processing:** Evaluates checks in order; fails fast on any threshold violation (`TBD`). Pipeline order MUST remain: `1. Detection -> 2. Tracking -> 3. Quality -> 4. Alignment -> 5. Recognition -> 6. Liveness`.
9. **Configuration Parameters:** `quality.min_blur_var` (`TBD`), `quality.min_brightness` (`TBD`), `quality.max_brightness` (`TBD`), `quality.min_face_px` (`TBD`), `quality.max_yaw_deg` (`TBD`).
10. **Error Codes:** `QUA_001` (image quality insufficient), `QUA_002` (blurry), `QUA_003` (exposure out of range), `QUA_004` (face too small/occluded/pose).
11. **Failure Behavior:** Unsuitable frames are discarded (`passed = False`); session retries within `session.max_wait_s` (`TBD`) until timeout -> `DENIED`.
12. **Logging Requirements:** Log quality rejection metrics in debug/audit diagnostics (no raw frames).
13. **Security Requirements:** Prevents low-entropy frames from causing false matches.
14. **Unit Tests:** Synthetic dark, bright, Gaussian-blurred, tiny-bbox, and extreme-pose tests.
15. **Integration Tests:** `TEST-ACC-006`, `TEST-ACC-007`, `TEST-ACC-008`.

### SECTION 5.5 — Face Alignment and Preprocessing (`MOD-ALN`)
1. **Module ID & Name:** `MOD-ALN` — Face Alignment and Preprocessing
2. **Purpose:** Produce standardized, affine-aligned face crops identical across enrollment and authentication.
3. **Responsibilities:** Extract 5-pt landmarks; compute similarity transform to canonical 112x112 coordinates; warp/crop; validate output tensor; tag `preprocessing_version`.
4. **Dependencies:** OpenCV, NumPy.
5. **Input Data Structures:** `FramePacket`, `FaceDetection`.
6. **Output Data Structures:** `AlignedFace`: `frame_id: str`, `track_id: str`, `crop_bgr: np.ndarray` (`112x112x3 uint8`), `preprocessing_version: str`.
7. **Public Interfaces:** `align(frame: FramePacket, detection: FaceDetection, track_id: str) -> AlignedFace`.
8. **Internal Processing:** `cv2.estimateAffinePartial2D` + `cv2.warpAffine` to canonical ArcFace/SFace reference points; identical function called by both `MOD-ENR` and recognition pipeline.
9. **Configuration Parameters:** `alignment.output_size` (`112x112` for SFace), `alignment.preprocessing_version` (e.g., `"align_5pt_112_v1"`).
10. **Error Codes:** `ALN_001` (degenerate landmarks / warp failure).
11. **Failure Behavior:** Rejects frame as unusable; retries next frame.
12. **Logging Requirements:** Record `preprocessing_version` in templates and diagnostics.
13. **Security Requirements:** Prevents silent embedding incompatibility by persisting `preprocessing_version`.
14. **Unit Tests:** Deterministic crop verification and degenerate-landmark handling.
15. **Integration Tests:** Enrollment-to-recognition preprocessing parity test.

### SECTION 5.6 — Face Recognition (`MOD-REC`)
1. **Module ID & Name:** `MOD-REC` — Face Recognition
2. **Purpose:** Generate L2-normalized embeddings (SFace initial baseline) and return **evidence** (never authorization).
3. **Responsibilities:** Load SFace model with SHA-256 check; extract 128-D float32 embedding; L2-normalize; compute cosine similarity against gallery; compute best ($S_1$), second-best ($S_2$), margin ($S_1 - S_2$), and ambiguity rejection.
4. **Dependencies:** OpenCV `FaceRecognizerSF` / ONNX Runtime, NumPy, `MOD-MON`.
5. **Input Data Structures:** `AlignedFace`, gallery of `OperatorTemplates`.
6. **Output Data Structures:** `RecognitionEvidence`: `session_id: str`, `track_id: str`, `frame_id: str`, `candidate_operator_id: str | None`, `candidate_status: str | None`, `best_score: float`, `second_best_score: float`, `margin: float`, `outcome: Literal["MATCH_CANDIDATE","UNKNOWN","AMBIGUOUS","INACTIVE_MATCH"]`, `model_version: str`.
7. **Public Interfaces:** `extract_embedding(aligned: AlignedFace) -> np.ndarray`, `evaluate(embedding: np.ndarray, gallery: list[OperatorTemplates], track_id: str, session_id: str, frame_id: str) -> RecognitionEvidence`.
8. **Internal Processing:** L2-normalizes probe vector; computes dot product against all templates of **all** enrolled operators (`Active` and `Inactive`); aggregates per-operator score (max across operator's templates); ranks $S_1, S_2$; checks $S_1 \ge \tau_{sim}$ (`TBD`) and $(S_1 - S_2) \ge \Delta_{margin}$ (`TBD`); checks `Active` status.
9. **Configuration Parameters:** `recognition.model_path`, `recognition.sha256`, `recognition.similarity_threshold` (`TBD`), `recognition.margin_threshold` (`TBD`).
10. **Error Codes:** `REC_001` (unknown operator), `REC_002` (ambiguous identity), `REC_003` (model fault), `REC_004` (version mismatch).
11. **Failure Behavior:** Model/version fault -> `ERROR`; unknown/ambiguous -> `RecognitionEvidence` with negative outcome.
12. **Logging Requirements:** Log `outcome`, `best_score`, `margin`, `model_version`; **never log raw embedding vectors**.
13. **Security Requirements:** Thresholds MUST NOT be hardcoded as production guarantees; calibrated empirically.
14. **Unit Tests:** Cosine similarity math, L2 normalization, $S_1 - S_2$ margin rejection, inactive-match flagging.
15. **Integration Tests:** SFace vs. ArcFace benchmarking and `TEST-ACC-001`–`TEST-ACC-003`, `TEST-ACC-022`.

### SECTION 5.7 — Liveness and Presentation-Attack Detection (`MOD-LIV`)
1. **Module ID & Name:** `MOD-LIV` — Liveness and Presentation-Attack Detection
2. **Purpose:** Evaluate whether the **same tracked face and corresponding frame sequence** used by recognition belongs to a live human rather than a printed photo, phone display, or replay video.
3. **Responsibilities:** Validate `session_id` and `track_id` match recognition; execute dedicated anti-spoofing ONNX model across multi-frame sequence; output liveness confidence and pass/fail. *(Blink-only detection is prohibited; model selection is `TBD`.)*
4. **Dependencies:** ONNX Runtime / OpenCV DNN, NumPy, `MOD-MON`.
5. **Input Data Structures:** `LivenessInput`: `session_id: str`, `track_id: str`, `frames: list[FramePacket]`, `detections: list[FaceDetection]`.
6. **Output Data Structures:** `LivenessEvidence`: `session_id: str`, `track_id: str`, `frame_ids: list[str]`, `is_live: bool`, `confidence: float`, `reason_code: str`, `model_version: str`.
7. **Public Interfaces:** `evaluate(liveness_input: LivenessInput) -> LivenessEvidence`.
8. **Internal Processing:** Verifies all frames share the exact `session_id` and `track_id`; extracts face+context crops; runs anti-spoofing model; aggregates multi-frame scores against `liveness.threshold` (`TBD`). Rejects any evidence from a mismatched track or prior session.
9. **Configuration Parameters:** `liveness.model_path` (`TBD`), `liveness.sha256` (`TBD`), `liveness.threshold` (`TBD`), `liveness.min_frames` (`TBD`).
10. **Error Codes:** `LIV_001` (liveness rejected / spoof detected), `LIV_002` (insufficient liveness evidence), `LIV_003` (track/session mismatch), `LIV_004` (model fault).
11. **Failure Behavior:** `LIV_001`/`002` -> `DENIED`; `LIV_003` -> invalidate & restart; `LIV_004` -> `ERROR`.
12. **Logging Requirements:** Log `is_live`, `confidence`, `reason_code`, `model_version`, `track_id`.
13. **Security Requirements:** Must be validated against physical print, phone screen, and video replay attacks (`TEST-ACC-010`–`TEST-ACC-012`).
14. **Unit Tests:** Track-mismatch rejection, insufficient-frame handling, model fault handling.
15. **Integration Tests:** Physical spoof attack test suite.

### SECTION 5.8 — Enrollment Service (`MOD-ENR`)
1. **Module ID & Name:** `MOD-ENR` — Enrollment Service
2. **Purpose:** Admin-gated registration and lifecycle management for an **unbounded** number of operators with permanent, non-reusable IDs.
3. **Responsibilities:** Create operator (`OP-xxxx` / UUID, never reused); manage enrollment sessions (`INIT` -> `CAPTURING` -> `VALIDATED` -> `COMPLETED` | `CANCELLED` | `FAILED`); capture multiple quality-gated samples; generate embeddings; check duplicate identities; support re-enrollment, deactivation, reactivation, and removal.
4. **Dependencies:** `MOD-CAM`, `MOD-DET`, `MOD-QUA`, `MOD-ALN`, `MOD-REC`, `MOD-REPO`, `MOD-MON`.
5. **Input Data Structures:** `CreateOperatorRequest(display_name, consent_ack)`, `EnrollmentCaptureRequest(enrollment_session_id)`.
6. **Output Data Structures:** `OperatorRecord`, `EnrollmentSessionState(enrollment_session_id, operator_id, status, samples_collected, samples_required)`.
7. **Public Interfaces:** `create_operator()`, `start_enrollment()`, `capture_sample()`, `complete_enrollment()`, `cancel_enrollment()`, `set_status()`, `remove_operator()`.
8. **Internal Processing:** Runs `Detection -> Quality -> Alignment -> Embedding` on each sample; checks similarity against existing operators for duplicates (`TBD` warning/block); stores templates with `model_version` and `preprocessing_version` atomically. On model-version upgrade, flags incompatible templates as `REENROLL_REQUIRED`.
9. **Configuration Parameters:** `enrollment.required_samples` (`TBD`), `enrollment.duplicate_threshold` (`TBD`).
10. **Error Codes:** `ENR_001` (invalid state), `ENR_002` (duplicate identity), `ENR_003` (insufficient samples), `ENR_004` (consent missing).
11. **Failure Behavior:** Rolls back transaction on failure; never activates an unverified operator.
12. **Logging Requirements:** Log all enrollment creations, completions, cancellations, status changes, and removals to `SystemEvents`.
13. **Security Requirements:** Admin authentication required; deletes `FaceTemplates` on operator removal while keeping `Operators.status = "Removed"` so `operator_id` is never reused.
14. **Unit Tests:** Lifecycle state machine, duplicate detection, ID non-reuse after removal.
15. **Integration Tests:** Full enrollment-to-authentication flow.

### SECTION 5.9 — Operator Repository and Identity Matching (`MOD-REPO`)
1. **Module ID & Name:** `MOD-REPO` — Operator Repository and Identity Matching
2. **Purpose:** Persist/retrieve operators and templates and execute all-enrolled candidate ranking.
3. **Responsibilities:** CRUD for `Operators` and `FaceTemplates`; retrieve **all** enrolled templates (`Active` and `Inactive`) matching current `model_version` and `preprocessing_version`; pass gallery to `MOD-REC` for ranking; enforce `Active` check.
4. **Dependencies:** SQLite persistence layer (`Section 9`), `MOD-REC`.
5. **Input Data Structures:** `operator_id`, `OperatorFilter`, `ProbeEmbedding`.
6. **Output Data Structures:** `OperatorRecord`, `list[OperatorTemplates]`, `RecognitionEvidence`.
7. **Public Interfaces:** `create_operator()`, `get_operator()`, `list_operators()`, `update_status()`, `delete_templates_and_mark_removed()`, `get_all_enrolled_templates(model_version, preprocessing_version)`.
8. **Internal Processing:** Queries SQLite in transactions; never filters out `Inactive` operators prior to similarity matching so deactivated operators are explicitly caught and denied with `AUT_001` (`OPERATOR_INACTIVE`).
9. **Configuration Parameters:** `db.path`, `db.encryption_enabled`.
10. **Error Codes:** `DB_001` (unavailable), `DB_002` (integrity/corruption), `DB_003` (not found).
11. **Failure Behavior:** Raises `DatabaseError` -> `MOD-AUTH` enters `ERROR` (fail-closed).
12. **Logging Requirements:** Log schema/DB faults; never log embedding blobs.
13. **Security Requirements:** Parameterized SQL only; template encryption at rest.
14. **Unit Tests:** Repository CRUD, `Inactive` operator retrieval, permanent ID non-reuse.
15. **Integration Tests:** Multi-operator ranking & `TEST-ACC-003` inactive operator denial.

### SECTION 5.10 — Authorization Engine (`MOD-AUTH`)
1. **Module ID & Name:** `MOD-AUTH` — Authorization Engine
2. **Purpose:** Deterministic 11-state FSM and decision engine that evaluates AI evidence and system/vehicle state to grant or deny **new start permission only**.
3. **Responsibilities:** Enforce 13 mandatory authorization conditions; verify `forklift_running == NOT_RUNNING`; bind recognition and liveness to the same `(session_id, track_id)`; enforce idempotency and decision ordering; command `MOD-HAL`; log `AuthorizationDecision`.
4. **Dependencies:** `MOD-SESS`, `MOD-HAL`, `MOD-REPO`, `MOD-MON`.
5. **Input Data Structures:** `IgnitionRequestEvent`, `ForkliftRunningState`, `TrackState`, `QualityResult`, `RecognitionEvidence`, `LivenessEvidence`, `SystemHealth`, `ControllerHealth`.
6. **Output Data Structures:**
   - `AuthorizationDecision`: `decision_id: str`, `session_id: str`, `operator_id: str | None`, `decision: Literal["AUTHORIZED","DENIED","ERROR"]`, `reason_code: str`, `recognition_evidence: RecognitionEvidence | None`, `liveness_evidence: LivenessEvidence | None`, `track_id: str | None`, `created_at: datetime`, `expires_at: datetime | None`.
7. **Public Interfaces:** `on_start_request()`, `on_frame_evidence()`, `on_running_state_change()`, `tick()`, `get_fsm_state()`.
8. **Internal Processing:** Evaluates in deterministic order: (1) `forklift_running == NOT_RUNNING`, (2) system & controller health OK, (3) valid active session within max ignition wait, (4) continuous `track_id` & quality OK, (5) $K$-of-$N$ recognition match on `track_id`, (6) `Active` operator status, (7) liveness pass on **same `track_id` & frames**. Never delegates decisions to an LLM or probabilistic model.
9. **Configuration Parameters:** `auth.required_consistent_frames_k` (`TBD`), `auth.window_frames_n` (`TBD`), `auth.ttl_seconds` (`TBD`).
10. **Error Codes:** `AUT_001` (operator inactive), `AUT_002` (authorization denied), `AUT_003` (authorization expired), `AUT_004` (verification timeout).
11. **Failure Behavior:** Any failed check -> `DENIED`; any system/hardware fault -> `ERROR`. Never revokes consumed authorization or stops a running forklift.
12. **Logging Requirements:** Persist `AuthorizationDecision` to `AuthenticationEvents` for every session.
13. **Security Requirements:** Hardware interface callable **only** by `MOD-AUTH`.
14. **Unit Tests:** All 11 FSM states, 13 conditions, track-mismatch denial, running-state block.
15. **Integration Tests:** Full pipeline & fault-injection matrix (`TEST-ACC-001`–`TEST-ACC-022`).

### SECTION 5.11 — Session Manager (`MOD-SESS`)
1. **Module ID & Name:** `MOD-SESS` — Session Manager
2. **Purpose:** Manage unique, single-use, non-replayable authentication sessions.
3. **Responsibilities:** Create UUID `session_id`; track monotonic timestamps; enforce `session.max_wait_s` (`TBD` -> `DENIED`); enforce `auth.ttl_seconds` (`TBD` -> `EXPIRED` if unused); prevent duplicate/concurrent sessions; invalidate evidence on track loss/reset; clean up expired sessions.
4. **Dependencies:** Monotonic clock, `MOD-MON`.
5. **Input Data Structures:** `start_request_source: Literal["HARDWARE","DEV_API","SIMULATOR"]`, `ForkliftRunningState`.
6. **Output Data Structures:** `AuthSession`: `session_id: str`, `state: str`, `created_ns: int`, `auth_granted_ns: int | None`, `expires_ns: int | None`, `consumed: bool`.
7. **Public Interfaces:** `create_session()`, `mark_authorized(ttl_s)`, `mark_consumed()`, `invalidate_evidence()`, `is_verification_timed_out()`, `is_auth_expired()`, `close_session()`.
8. **Internal Processing:** Rejects new session creation if `forklift_running != NOT_RUNNING` or if a session is already active; binds every `AuthorizationDecision` to exactly one fresh `session_id`.
9. **Configuration Parameters:** `session.max_wait_s` (`TBD`), `session.cooldown_s` (`TBD`).
10. **Error Codes:** `SES_001` (duplicate session), `SES_002` (verification timeout), `SES_003` (session replay attempt).
11. **Failure Behavior:** Timeouts -> `DENIED`; unused auth TTL -> `EXPIRED`.
12. **Logging Requirements:** Log session start, timeout, expiry, and consumption.
13. **Security Requirements:** Cryptographically random UUIDv4 `session_id`; zero reuse across reboots.
14. **Unit Tests:** Concurrent request rejection, timeout vs. expiry distinction, replay rejection.
15. **Integration Tests:** `TEST-ACC-018`, `TEST-ACC-019`, `FR-023`.

---

## SECTION 6 — Hardware and Controller Technical Specification

### SECTION 6.1 — Hardware Abstraction Interface (`MOD-HAL`)
`InterlockPort` is the sole software boundary between `MOD-AUTH` and physical or simulated ignition hardware. The actual physical bus protocol remains `TBD` pending hardware selection and OEM approval.

| Logical Operation | Input | Output | Timeout Behavior | Errors |
|---|---|---|---|---|
| `read_controller_health()` | None | `ControllerHealth(online, fault_code, clock_ok)` | `CTL_003` -> `ERROR` | `CTL_001` |
| `read_forklift_running()` | None | `ForkliftRunningReading(state, raw_valid, age_ms)` | `RUN_002` -> `RUNNING_STATE_UNKNOWN` | `RUN_002` |
| `poll_start_request()` | None | `StartRequestEvent(session_hint, ts_ns) \| None` | Non-blocking / poll | `CTL_001` |
| `request_start_authorization(req)` | `StartAuthRequest(auth_id, session_id, ttl_s)` | `ControllerAck(accepted, reason_code)` | `CTL_003` -> `ERROR` | `CTL_001`, `CTL_003` |
| `read_consumption_status(auth_id)` | `auth_id: str` | `ConsumptionStatus(consumed, expired, active)` | `CTL_003` | `CTL_001`, `CTL_002` |
| `read_expiry_status(auth_id)` | `auth_id: str` | `ExpiryStatus(expired, remaining_ms)` | `CTL_003` | `CTL_002` |

### SECTION 6.2 — Controller Authorization Contract
**Core Invariant:** **The approved controller gates ONLY new start permission. It MUST NEVER act as a running-engine shutdown controller.**
- **Request & Identifiers:** Each request carries a unique `auth_id` (UUID) and `session_id` plus a bounded validity period `ttl_s` (`TBD`) calculated by the RPi.
- **Independent Expiry Enforcement:** The controller MUST run its own local hardware/firmware timer to enforce `ttl_s` independently of the Raspberry Pi. Pi crash, power loss, or communication loss MUST NOT extend `ttl_s`.
- **Single-Use Consumption & Anti-Replay:** Once consumed by a start, `auth_id` is marked used; duplicate, stale, or replayed `auth_id`/`session_id` commands MUST be rejected (`CTL_004`).
- **Running Protection:** Once consumed and the forklift is running, authorization expiry MUST NOT interrupt running operation.
- **Controller Restart:** On controller power-on/reset, all prior unconsumed authorizations are cleared; default state is start-permission locked. *(Controller model, protocol, and electrical design remain `TBD`.)*

### SECTION 6.3 — Forklift Running Input (`forklift_running`)
- **Source:** Approved, electrically isolated vehicle-status interface (signal details subject to engineering & OEM approval).
- **Logical States:**
  - `NOT_RUNNING`: Debounced signal confirms forklift is stopped; pre-start verification permitted.
  - `START_AUTHORIZATION_PENDING`: Verification active for a fresh start request.
  - `START_AUTHORIZED`: Controller holds valid single-use start permission awaiting crank/consumption.
  - `RUNNING`: Debounced signal confirms forklift is running; authorization is **consumed**.
  - `RUNNING_STATE_UNKNOWN`: Signal invalid, disconnected, oscillating, or mid-debounce.
- **Debounce & Validation:** Raw transitions MUST be debounced (`running_state.debounce_ms`, `TBD`) and checked for stale/invalid readings (`running_state.max_age_ms`, `TBD`).
- **Mandatory Behavior While `RUNNING`:** Ignore new verification requests; do NOT create new authentication sessions; do NOT issue duplicate start authorizations; do NOT revoke consumed authorization; NEVER issue a shutdown command.
- **Mandatory Behavior While `RUNNING_STATE_UNKNOWN`:** Do NOT issue new start authorization; do NOT assume forklift is stopped; do NOT send a shutdown command; NEVER interrupt an already-running forklift.

### SECTION 6.4 — Controller and Pi Failure Behavior

| Failure Scenario | Unused Auth Impact | Consumed / Running Impact | System Response |
|---|---|---|---|
| **Pi crash before authorization** | No auth issued | N/A (not running) | `systemd` restarts to `IDLE`; fresh start required |
| **Pi crash after auth, before consumption** | Controller independently expires auth at `ttl_s` | N/A (not running) | No extended validity; reboot invalidates old session |
| **Pi crash after consumption** | N/A (already consumed) | **Zero interruption to running forklift** | Pi restarts safely, reads `forklift_running == RUNNING`, blocks new auth |
| **Controller communication loss** | New starts blocked (`ERROR`) | **Zero interruption to running forklift** | Log `CTL_001`; recover when heartbeat returns |
| **Controller restart** | Unconsumed auth cleared on controller | OEM circuit keeps running (if already running) | Re-sync state via `read_forklift_running()` |
| **Controller clock/timebase fault** | Controller rejects/denies new auth | **Zero interruption to running forklift** | `CTL_005` fault -> fail-closed for new starts |
| **Running-state input loss** | Enters `RUNNING_STATE_UNKNOWN`; new starts blocked | **Zero interruption to running forklift** | Log `RUN_002`; never assume stopped |
| **Running-state input inconsistency** | Enters `RUNNING_STATE_UNKNOWN`; new starts blocked | **Zero interruption to running forklift** | Debounce/fault log `RUN_002` |
| **Authorization expiry** | Controller & app expire unused `auth_id` -> `EXPIRED` | **No effect on already-running forklift** | Log `AUT_003` / `CTL_002`; require fresh start request |

### SECTION 6.5 — Supervisor Override
- **Topology:** Physical key switch wired **strictly in parallel with the approved controller only**.
- **Safety Boundary:** All OEM safety interlocks (seat, seatbelt, neutral-start, e-stop) remain in the vehicle safety circuit. The override MUST NOT bypass, replace, short-circuit, or remove any OEM safety interlock and MUST NOT become an undocumented fail-open path.
- **Auditability:** When the RPi is powered on and senses the override line, it logs `SYS_OVERRIDE_USED` (`SystemEvents`); when the system is down, supervisor paper logging (time, person, reason) is mandatory. Exact electrical implementation, authority, and governance remain `TBD` pending OEM and qualified electrical engineering approval.

### SECTION 6.6 — Electric Forklift Design Question
Electric forklifts may not use a conventional starter-motor/solenoid circuit (instead using traction-enable, key-switch logic, or CAN-bus VCU enable). Therefore, an internal-combustion starter-interlock controller design **MUST NOT** be assumed reusable unchanged. Investigating the OEM-approved start-enable, traction-enable, or operator-enable interface for electric forklifts is an explicit unresolved design decision (`FG-DEC-029`).

---

## SECTION 7 — Power Management Technical Specification (`MOD-PWR`)

- **Supply & Protection:** Forklift bus input -> automotive/industrial isolated DC-DC converter -> protected charger/BMS -> backup battery -> regulated 5V RPi 5 supply.
- **Monitoring & Graceful Shutdown:** Hardware fuel-gauge/voltage monitor detects low battery -> emits `PWR_001` warning -> initiates graceful OS/SQLite shutdown (`PWR_002`) before brownout.
- **Mandatory Automatic Restart:** Power-management hardware MUST be capable of **automatically restarting the Raspberry Pi after a safe shutdown** when stable forklift power is available again, **without depending on the crashed RPi application**. *(Exact power-management hardware and circuit design remain `TBD`.)*

### Distinction of Power Events
1. **Graceful Shutdown:** Controlled OS halt + SQLite WAL checkpoint triggered by low-battery threshold.
2. **Abrupt Power Loss:** Immediate power drop; WAL protects committed DB state; controller keeps new starts locked.
3. **Power Restoration:** Forklift supply returns above stable threshold (`TBD`).
4. **Automatic Pi Restart:** Power-management hardware pulses/restores boot power to RPi 5 after safe shutdown.
5. **Application Recovery:** On boot, `systemd` launches ForkliftGuard -> checks `PRAGMA integrity_check` -> verifies camera, models, and controller health -> reads `forklift_running` -> **invalidates all old sessions and never reuses old authorizations** -> enters `IDLE` (if `NOT_RUNNING`) and requires a fresh valid start request.

---

## SECTION 8 — API Technical Specification

Backend: **FastAPI + Pydantic v2** bound to `127.0.0.1` / local maintenance interface.

### Build-Profile Route Restriction (`POST /api/authentication/start`)
- **`laptop_dev` & `bench_test`:** `POST /api/authentication/start` is registered for simulator/bench testing.
- **`vehicle_prod`:** `POST /api/authentication/start` **MUST NOT be registered** on the FastAPI router (returns `404`/`405`). Vehicle authentication MUST originate exclusively from the approved hardware start-request interface. **No environment variable or config flag may re-enable this route when `build_profile == "vehicle_prod"`.** Internal `MOD-AUTH` services remain active for hardware-triggered sessions.

| Method & Path | Purpose | Auth | Request / Response | Errors |
|---|---|---|---|---|
| `GET /api/health` | Service & DB liveness | None (local) | `200 {status, db_ok, version}` | `503` (`DB_001`) |
| `GET /api/system/status` | Subsystem health, `forklift_running`, FSM, power | Admin JWT | `200 SystemStatusResponse` | `401`, `403` |
| `GET /api/operators` | List all enrolled operators | Admin JWT | `200 list[OperatorResponse]` | `401` |
| `POST /api/operators` | Create operator (permanent ID) | Admin JWT | `CreateOperatorReq` -> `201 OperatorResponse` | `400`, `401` |
| `GET /api/operators/{operator_id}` | Get operator details | Admin JWT | `200 OperatorResponse` | `404` (`DB_003`) |
| `PATCH /api/operators/{operator_id}` | Activate/deactivate/reactivate/rename | Admin JWT | `PatchOperatorReq` -> `200 OperatorResponse` | `400`, `404` |
| `DELETE /api/operators/{operator_id}` | Mark `Removed` & purge `FaceTemplates` | Admin JWT | `200 {deleted_templates}` | `404` |
| `POST /api/enrollment/start` | Start enrollment capture session | Admin JWT | `{operator_id}` -> `201 {enrollment_session_id}` | `400`, `404` |
| `POST /api/enrollment/{session_id}/capture` | Capture & quality-gate sample | Admin JWT | `200 {accepted, samples_collected, reason_code}` | `400`, `404` |
| `POST /api/enrollment/{session_id}/complete` | Finalize enrollment & templates | Admin JWT | `200 OperatorResponse` | `400` (`ENR_003`) |
| `POST /api/authentication/start` | **Dev/Bench ONLY:** Trigger auth session | Admin/Sim | `202 {session_id, state}` (**DISABLED in `vehicle_prod`**) | `403`/`404` (prod), `409` |
| `GET /api/authentication/{session_id}` | Poll session status & decision | Admin/Sim | `200 {session_id, state, decision, reason_code}` | `404` |
| `POST /api/authentication/{session_id}/cancel` | Cancel active session -> `DENIED` | Admin/Sim | `200 {session_id, state}` | `404`, `409` |
| `GET /api/events` | Query `AuthenticationEvents` / `SystemEvents` | Admin JWT | Query filters -> `200 {items, total}` | `400`, `401` |
| `GET /api/events/{event_id}` | Get single event | Admin JWT | `200 EventResponse` | `404` |
| `GET /api/diagnostics` | Model checksums, DB integrity, HAL, power | Admin JWT | `200 DiagnosticsResponse` | `401`, `500` |

---

## SECTION 9 — Database Technical Specification

Engine: **SQLite 3** (`PRAGMA journal_mode=WAL;`, `PRAGMA synchronous=FULL;`, `PRAGMA foreign_keys=ON;` — applied explicitly on every SQLite connection for crash-safe durability).

### Core & Supporting Tables

1. **`operators`**: `operator_id TEXT PK` (permanent, never reused), `display_name TEXT NOT NULL`, `status TEXT NOT NULL CHECK(status IN ('Pending','Active','Inactive','Removed'))`, `consent_recorded INTEGER NOT NULL DEFAULT 0`, `created_at TEXT NOT NULL`, `updated_at TEXT NOT NULL`, `enrolled_at TEXT NULL`. Index on `status`.
2. **`face_templates`**: `template_id TEXT PK`, `operator_id TEXT NOT NULL FK -> operators(operator_id)`, `embedding BLOB NOT NULL` (encrypted/protected vector), `model_version TEXT NOT NULL`, `preprocessing_version TEXT NOT NULL`, `created_at TEXT NOT NULL`. Index on `(operator_id, model_version)`.
3. **`authentication_events`**: `event_id TEXT PK`, `session_id TEXT NOT NULL`, `timestamp TEXT NOT NULL`, `operator_id TEXT NULL`, `result TEXT NOT NULL CHECK(result IN ('AUTHORIZED','DENIED','ERROR','EXPIRED'))`, `reason_code TEXT NOT NULL`, `similarity_score REAL NULL`, `liveness_result TEXT NULL`, `track_id TEXT NULL`, `software_version TEXT NOT NULL`. Indexes on `timestamp`, `session_id`, `operator_id`.
4. **`system_events`**: `event_id TEXT PK`, `timestamp TEXT NOT NULL`, `component TEXT NOT NULL`, `severity TEXT NOT NULL CHECK(severity IN ('INFO','WARNING','ERROR','CRITICAL'))`, `event_code TEXT NOT NULL`, `details TEXT NOT NULL`. Indexes on `timestamp`, `component`.
5. **`admin_users`** *(required for local RBAC)*: `admin_id TEXT PK`, `username TEXT UNIQUE NOT NULL`, `password_hash TEXT NOT NULL` (Argon2id/bcrypt), `role TEXT NOT NULL`, `created_at TEXT NOT NULL`.
6. **`schema_migrations`** *(required for safe upgrades)*: `version INTEGER PK`, `applied_at TEXT NOT NULL`.

- **Transactions, Backups & Corruption:** All multi-row writes use explicit `BEGIN IMMEDIATE ... COMMIT` transactions. Startup runs `PRAGMA integrity_check`; failure transitions to `ERROR` (`DB_002`). Offline backups are encrypted; raw images and plaintext passwords are never stored.

---

## SECTION 10 — Configuration Specification

Validated at startup via Pydantic `BaseSettings`. Invalid security-critical values (e.g., `build_profile == "vehicle_prod"` with dev flags) cause immediate startup failure.

| Setting | Type | Default | Allowed Range | Environment | Description |
|---|---|---|---|---|---|
| `app.build_profile` | `str` | `"laptop_dev"` | `laptop_dev \| bench_test \| vehicle_prod` | All | Controls HAL adapter & disables auth-start API in `vehicle_prod` |
| `camera.source` | `int \| str` | `0` | Valid device/URI | All | Camera index or path |
| `camera.read_timeout_ms` | `int` | `TBD` | `> 0` | All | Max wait per frame read |
| `tracking.iou_threshold` | `float` | `TBD` | `(0.0, 1.0)` | All | Minimum IoU to maintain `track_id` |
| `tracking.max_lost_frames` | `int` | `TBD` | `>= 0` | All | Max consecutive lost frames before evidence invalidation |
| `quality.min_blur_var` | `float` | `TBD` | `> 0` | All | Minimum Laplacian variance |
| `recognition.similarity_threshold` | `float` | `TBD` | `(0.0, 1.0]` | All | Calibrated $\tau_{sim}$ |
| `recognition.margin_threshold` | `float` | `TBD` | `[0.0, 1.0]` | All | Calibrated $\Delta_{margin}$ |
| `liveness.threshold` | `float` | `TBD` | `(0.0, 1.0)` | All | Calibrated anti-spoofing threshold |
| `session.max_wait_s` | `float` | `TBD` | `> 0` | All | Max ignition wait before `DENIED` |
| `auth.ttl_seconds` | `int` | `TBD` | `> 0` | All | Short-lived start permission TTL (enforced by controller) |
| `running_state.debounce_ms` | `int` | `TBD` | `>= 0` | Bench/Prod | `forklift_running` debounce window |
| `power.low_battery_mv` | `int` | `TBD` | `> 0` | Env B | Triggers `PWR_001` & safe shutdown |
| `db.path` | `str` | `"./data/fg.db"` | Writable path | All | SQLite database file path |

---

## SECTION 11 — Error Codes

| Code | Meaning | Severity | Detection | Response & User Message | Audit Event | Recovery |
|---|---|---|---|---|---|---|
| `CAM_001` | Camera init failure | `CRITICAL` | `open()` fails | `ERROR` / "Camera unavailable" | `SystemEvent` | Reconnect & health check |
| `CAM_002` | Camera disconnected | `CRITICAL` | Read fails | `ERROR` / "Camera disconnected" | `SystemEvent` | Reconnect -> `IDLE` |
| `DET_001` | Face not detected | `INFO` | `face_count == 0` | Retry -> `DENIED` / "Face not visible" | `AuthEvent` | Fresh ignition request |
| `TRK_001` | Face track lost | `WARNING` | `lost_frames > max` | Invalidate evidence & restart | `SystemEvent` | Fresh capture in session |
| `TRK_002` | Tracked face changed | `WARNING` | IoU/ID mismatch | Invalidate evidence & restart | `SystemEvent` | Fresh capture in session |
| `QUA_001` | Image quality insufficient | `INFO` | Blur/exposure/pose fail | Discard frame, retry -> `DENIED` | `AuthEvent` | Adjust position/lighting |
| `REC_001` | Unknown operator | `INFO` | $S_1 < \tau_{sim}$ | `DENIED` / "Operator not recognized" | `AuthEvent` | Admin enrollment |
| `REC_002` | Ambiguous identity | `WARNING` | $S_1 - S_2 < \Delta_{margin}$ | `DENIED` / "Identity ambiguous" | `AuthEvent` | Retry / re-enroll |
| `LIV_001` | Liveness rejected | `WARNING` | Spoof detected | `DENIED` / "Liveness check failed" | `AuthEvent` | Live operator present |
| `LIV_002` | Insufficient liveness evidence | `INFO` | Too few valid frames | `DENIED` / "Hold still for check" | `AuthEvent` | Retry fresh session |
| `AUT_001` | Operator inactive | `WARNING` | `status != Active` | `DENIED` / "Operator inactive" | `AuthEvent` | Admin reactivation |
| `AUT_002` | Authorization denied | `INFO` | Check failed | `DENIED` / "Start denied" | `AuthEvent` | Fresh ignition request |
| `AUT_003` | Authorization expired | `INFO` | Unused TTL elapsed | `EXPIRED` / "Start window expired" | `AuthEvent` | Fresh ignition request |
| `CTL_001` | Controller unavailable | `CRITICAL` | Heartbeat lost | `ERROR` / "Controller fault" | `SystemEvent` | Restore link -> `IDLE` |
| `CTL_002` | Controller auth expired | `INFO` | Controller timer expired | Reject late crank | `AuthEvent` | Fresh ignition request |
| `CTL_003` | Controller ack timeout | `ERROR` | Ack deadline missed | `ERROR` / "Controller timeout" | `SystemEvent` | Check controller health |
| `RUN_001` | Forklift already running | `INFO` | `forklift_running == RUNNING` | Ignore verification / block dup | `SystemEvent` | Wait until `NOT_RUNNING` |
| `RUN_002` | Running state unknown | `ERROR` | Invalid/stale signal | `RUNNING_STATE_UNKNOWN` (block new start) | `SystemEvent` | Restore valid signal |
| `DB_001` | Database unavailable | `CRITICAL` | SQLite open/lock fail | `ERROR` / "Database unavailable" | `SystemEvent` | Restart / unlock DB |
| `PWR_001` | Low battery warning | `WARNING` | Voltage <= threshold | Log warning, prepare shutdown | `SystemEvent` | Recharge from forklift |
| `PWR_002` | Safe shutdown initiated | `CRITICAL` | Critical battery | Checkpoint DB & halt OS | `SystemEvent` | Auto-restart on stable power |

---

## SECTION 12 — Event Logging

Every `AuthenticationEvent` and `SystemEvent` MUST include: `event_id` (UUID), `timestamp` (ISO-8601 UTC), `session_id` (if applicable), `component`, `event_type`, `severity`, `reason_code`, `operator_id` (if known), `software_version`, `model_version`, and safe diagnostic metadata.
**Strict Redaction Rules:** Passwords, JWT/API secrets, raw camera images, and full biometric embedding vectors MUST NEVER be written to text logs or unencrypted event details.

---

## SECTION 13 — Security Controls

- **Admin Auth & RBAC:** Argon2id/bcrypt password hashing, account lockout/rate-limiting on login, short-lived signed session tokens, mandatory default-credential rotation.
- **API & Input Protection:** Pydantic strict schema validation, `127.0.0.1` binding, and build-profile enforcement disabling `POST /api/authentication/start` in `vehicle_prod`.
- **Session & Replay Prevention:** Cryptographic UUIDv4 `session_id` and `auth_id`; single-use consumption; independent controller-side expiry enforcement.
- **Storage, Model & Update Integrity:** `0600` DB permissions + encryption-at-rest options; SHA-256 verification of all model weights at boot; signed/verified release bundles for Env B updates; append-only audit log semantics.
- **Physical Access:** Tamper-resistant RPi enclosure, protected storage, and physical key custody for supervisor override.

| Threat | Technical Control |
|---|---|
| **Unauthorized enrollment** | Admin JWT required on `/api/operators` and `/api/enrollment/*`; `SystemEvent` logged |
| **Operator deactivation bypass** | Gallery includes `Inactive` operators; `MOD-AUTH` enforces `status == Active` (`AUT_001`) |
| **Biometric spoofing** | Dedicated anti-spoofing model bound to same `track_id` & frames (`MOD-LIV`) |
| **Database modification** | OS file permissions, encryption at rest, startup `PRAGMA integrity_check` |
| **Model replacement** | Boot-time SHA-256 manifest verification (`DET_003`, `REC_003`) |
| **Session / Authorization replay** | Single-use `auth_id` + `session_id`, independent controller TTL (`CTL_002`, `CTL_004`) |
| **Controller comm attacks** | Isolated physical bus, session-bound tokens, heartbeat check (`CTL_001`) |
| **Unauthorized override** | Parallel-only supervisor key switch; OEM interlocks intact; mandatory audit log |
| **Administrator compromise** | Strong password hashing, RBAC, audit trail of all admin mutations |

---

## SECTION 14 — Biometric Privacy

- **Consent & Minimization:** `consent_recorded == 1` mandatory before enrollment capture; only L2-normalized embeddings stored (no raw photos retained by default).
- **Local-Only Inference:** Zero cloud APIs or telemetry exports.
- **Deactivation vs. Deletion:** `Inactive` preserves templates while blocking access; `Removed` permanently deletes `face_templates` rows while retaining `operator_id` to prevent reuse.
- **Backup, Access & Breach Response:** Encrypted offline backups; non-root DB access; breach response requires immediate credential rotation, template purge/re-enrollment, and jurisdiction-specific legal review (`FG-DEC-027` raw image/log retention remains `TBD`).

---

## SECTION 15 — Performance Requirements

| Category | PRD Target | Proposed Engineering Target | Measured Result |
|---|---|---|---|
| Camera initialization time | `TBD` (`NFR-004`) | `TBD — requires validation` | `TBD` |
| Frame capture latency | `TBD` | `TBD — requires validation` | `TBD` |
| Face detection latency | `TBD` | `TBD — requires validation` | `TBD` |
| Face tracking latency | `TBD` | `TBD — requires validation` | `TBD` |
| Quality assessment latency | `TBD` | `TBD — requires validation` | `TBD` |
| Embedding generation latency | `TBD` | `TBD — requires validation` | `TBD` |
| Recognition / matching latency | `TBD` (`NFR-015`) | `TBD — requires validation` (at max operators) | `TBD` |
| Liveness latency | `TBD` | `TBD — requires validation` | `TBD` |
| End-to-end auth latency | `TBD` (`NFR-002`) | `TBD — requires validation` | `TBD` |
| Controller ack latency | `TBD` | `TBD — requires validation` | `TBD` |
| Memory (RAM) & CPU usage | `TBD` (`NFR-011`) | `TBD — requires validation` | `TBD` |
| SoC temperature | `< 80°C` (`NFR-011`) | `< 80°C` (no thermal throttling) | `TBD` |
| Startup time (boot to `IDLE`) | `TBD` (`NFR-004`) | `TBD — requires validation` | `TBD` |
| Recovery time (`systemd` / restart) | `TBD` (`NFR-012`) | `TBD — requires validation` | `TBD` |

---

## SECTION 16 — Raspberry Pi Benchmarking

*Laptop performance does NOT predict Raspberry Pi 5 ARM64 performance.* Phase 9 MUST execute a controlled benchmark on actual Raspberry Pi 5 hardware comparing **OpenCV DNN** vs. **ONNX Runtime** (evaluating thread-count pinning and ARM64 NEON execution providers where justified):
- **Metrics:** Average latency, P95 latency, CPU %, peak RAM MB, SoC temperature (`vcgencmd measure_temp`), sustained 30-minute soak performance, model load time, and cold-boot-to-`IDLE` time.
- **Dataset & Conditions:** Standardized test video/frame corpus + synthetic gallery scaled to the largest expected operator count (`TBD`), under representative enclosure thermal conditions.

---

## SECTION 17 — Laptop Development Build (`laptop_dev`)

- **Setup:** Python 3.10+ venv, pinned `requirements.txt`, local webcam (`source=0`), local SQLite (`./data/fg.db`), local verified ONNX models.
- **Services:** FastAPI (`uvicorn`) + Streamlit dashboard + `SimulatorAdapter` (Software Ignition Simulator).
- **API Availability:** `POST /api/authentication/start` is **enabled** for developer and `pytest` testing.
- **Safety Rule:** **Zero physical forklift wiring is permitted in `laptop_dev`.**

---

## SECTION 18 — Hardware-Bench/Test Build (`bench_test`)

- **Setup:** Raspberry Pi 5 (ARM64 OS), target CSI/USB camera, local SQLite on industrial storage, benchmarked inference runtime, `BenchAdapter` (HAL).
- **Scope:** Validates physical bench controller communication, `forklift_running` simulated/bench signals, independent controller expiry, backup battery charging/safe-shutdown/auto-restart, and hardware diagnostics.
- **Boundary:** Strictly isolated bench testing; **not** a vehicle deployment.

---

## SECTION 19 — Vehicle/Production Build (`vehicle_prod`)

- **Setup:** Production config (`build_profile = "vehicle_prod"`), `systemd` autostart + watchdog, `ProductionAdapter` (HAL), isolated `forklift_running` input, power-management auto-restart hardware.
- **Restricted API:** `POST /api/authentication/start` is **omitted/disabled**; authentication originates solely from the approved hardware ignition/start-request interface.
- **Recovery & Audit:** Safe boot reconciliation (`forklift_running`, DB integrity, invalidation of old sessions/auths), local audit logging, and authenticated admin access.
- **Approval Gate:** Subject to OEM approval and qualified industrial electrical engineering review. **No wiring or starter-circuit modification instructions are provided.**

---

## SECTION 20 — Unit Testing (`TEST-UNIT-*`, proposed IDs)

- `TEST-UNIT-CAM-01`: Camera init, frame packet fields, stale/corrupt frame detection (`MOD-CAM`).
- `TEST-UNIT-DET-01`: YuNet load, SHA-256 verification, 0/1/2-face outputs (`MOD-DET`).
- `TEST-UNIT-TRK-01`: `track_id` creation, continuity, track loss (`TRK_001`), face swap (`TRK_002`), multi-face abort (`TRK_003`).
- `TEST-UNIT-QUA-01`: Blur, brightness, size, pose rejection (`MOD-QUA`).
- `TEST-UNIT-ALN-01`: 5-pt alignment determinism and `preprocessing_version` tagging (`MOD-ALN`).
- `TEST-UNIT-REC-01`: L2 norm, cosine similarity, $S_1 - S_2$ margin rejection, `Inactive` flagging (`MOD-REC`).
- `TEST-UNIT-LIV-01`: Same-track/frame validation, `LIV_003` mismatch rejection, spoof failure (`MOD-LIV`).
- `TEST-UNIT-ENR-01`: Permanent non-reusable IDs, duplicate check, removal template purge (`MOD-ENR`).
- `TEST-UNIT-REPO-01`: SQLite CRUD, all-enrolled query, transaction rollback (`MOD-REPO`).
- `TEST-UNIT-AUTH-01`: All 13 conditions, 11 FSM states, `DENIED` vs `EXPIRED`, `RUNNING` block (`MOD-AUTH`).
- `TEST-UNIT-SESS-01`: Unique session binding, max wait timeout, duplicate prevention (`MOD-SESS`).
- `TEST-UNIT-HAL-01`: `InterlockPort` ack, timeout, independent expiry contract (`MOD-HAL`).
- `TEST-UNIT-RUN-01`: `forklift_running` debounce, `RUNNING_STATE_UNKNOWN` fail-closed (`MOD-HAL`).
- `TEST-UNIT-DB-01`: WAL mode, `PRAGMA integrity_check`, corruption error handling.
- `TEST-UNIT-API-01`: Pydantic validation, RBAC, router build-profile gating.
- `TEST-UNIT-LOG-01`: Structured event fields & secret/biometric redaction.
- `TEST-UNIT-PWR-01`: Low-battery warning, graceful shutdown trigger, post-reboot stale-auth clear (`MOD-PWR`).

---

## SECTION 21 — Integration Testing (`TEST-INT-*`, proposed IDs)

- `TEST-INT-001`: Full 8-step authentication pipeline (`laptop_dev` simulator).
- `TEST-INT-002`: Enrollment-to-recognition preprocessing & `model_version` consistency.
- `TEST-INT-003`: Recognition & liveness same-`track_id`/same-frame enforcement (reject mismatched tracks).
- `TEST-INT-004`: `MOD-AUTH` to `MOD-HAL` start request, ack, and independent expiry.
- `TEST-INT-005`: `forklift_running` state transitions (`NOT_RUNNING` -> `PENDING` -> `AUTHORIZED` -> `RUNNING`).
- `TEST-INT-006`: Database persistence & `MOD-AUTH` fail-closed on DB lock.
- `TEST-INT-007`: Software ignition simulator end-to-end flows (`TEST-ACC-001`–`TEST-ACC-022`).
- `TEST-INT-008`: Build-profile API restriction (`POST /api/authentication/start` enabled in `laptop_dev`, **disabled/`404` in `vehicle_prod`**).
- `TEST-INT-009`: Power-management safe shutdown, auto-restart, DB integrity check, and fresh-session recovery.

---

## SECTION 22 — Security Testing (`TEST-SEC-*`, proposed IDs)

- `TEST-SEC-001`–`TEST-SEC-003`: Printed photo, phone display, and video replay attacks (`TEST-ACC-010`–`TEST-ACC-012`).
- `TEST-SEC-004`: Unauthorized enrollment & unauthenticated admin API calls.
- `TEST-SEC-005`: Inactive operator biometric match denial (`OPERATOR_INACTIVE`, `TEST-ACC-003`).
- `TEST-SEC-006`: Ambiguous identity margin rejection (`REC_002`).
- `TEST-SEC-007`–`TEST-SEC-009`: Session replay, stale authorization, and duplicate authorization command rejection (`TEST-ACC-018`, `TEST-ACC-019`).
- `TEST-SEC-010`: Controller communication loss fail-closed (`TEST-ACC-016`).
- `TEST-SEC-011`: Unauthorized API requests & SQL/schema injection attempts.
- `TEST-SEC-012`: **Production API exposure test:** verify `POST /api/authentication/start` is unreachable in `vehicle_prod` even if dev env vars are set.

---

## SECTION 23 — Fault-Injection Testing (`TEST-FAULT-*`, proposed IDs)

- `TEST-FAULT-001`: Camera disconnection mid-session (`TEST-ACC-013`).
- `TEST-FAULT-002`–`TEST-FAULT-003`: Model load checksum failure & runtime inference crash (`TEST-ACC-014`).
- `TEST-FAULT-004`–`TEST-FAULT-005`: Database unavailable/locked & database corruption (`TEST-ACC-015`).
- `TEST-FAULT-006`–`TEST-FAULT-007`: Pi process crash (`kill -9` -> `systemd` restart) & abrupt Pi power interruption (`TEST-ACC-017`).
- `TEST-FAULT-008`–`TEST-FAULT-009`: Controller disconnection & acknowledgement timeout (`TEST-ACC-016`).
- `TEST-FAULT-010`: `forklift_running` signal loss -> `RUNNING_STATE_UNKNOWN` (new starts blocked; running forklift uninterrupted).
- `TEST-FAULT-011`: Authorization expiry on controller while Pi is disconnected/crashed.
- `TEST-FAULT-012`: Power-management auto-restart failure simulation & recovery verification (`TEST-ACC-021`).
- `TEST-FAULT-013`: Reboot with prior `AUTHORIZED` session data -> verify zero stale authorization reuse.
- **Mandatory Assertion:** Across `TEST-FAULT-001`–`TEST-FAULT-013`, verify **zero** Pi, app, camera, DB, or controller faults interrupt an already-running forklift.

---

## SECTION 24 — Hardware and Vehicle Validation

Validation is strictly staged across three separated tiers:
1. **Tier 1 — Laptop Simulation (`laptop_dev`):** Full software, FSM, API, and fault-injection verification with zero vehicle wiring.
2. **Tier 2 — Hardware-Bench Validation (`bench_test`):** RPi 5 benchmarking, camera/lighting trials, isolated `forklift_running` bench signals, independent controller expiry, parallel supervisor override (`TEST-ACC-020`), and power-management auto-restart.
3. **Tier 3 — Controlled Vehicle Validation (`vehicle_prod`):** Executed **only** under an approved OEM, electrical engineering, and industrial safety integration plan. **Passing software tests does NOT establish functional safety certification.**

---

## SECTION 25 — Inter-Module Interface Registry

| Interface ID | Source Module | Destination Module | Operation | Input | Output | Failure Behavior |
|---|---|---|---|---|---|---|
| `IF-01` | `MOD-AUTH` / `MOD-ENR` | `MOD-CAM` | `read_frame()` | `session_id` | `FramePacket` | `CAM_002`–`004` -> `ERROR` |
| `IF-02` | `MOD-AUTH` / `MOD-ENR` | `MOD-DET` | `detect()` | `FramePacket` | `DetectionResult` | `DET_003`–`004` -> `ERROR` |
| `IF-03` | `MOD-AUTH` | `MOD-TRK` | `update()` | `DetectionResult` | `TrackState` | `TRK_001`–`003` -> invalidate & restart |
| `IF-04` | `MOD-AUTH` / `MOD-ENR` | `MOD-QUA` | `assess()` | `FramePacket, TrackState` | `QualityResult` | `QUA_001`–`004` -> discard/retry |
| `IF-05` | `MOD-AUTH` / `MOD-ENR` | `MOD-ALN` | `align()` | `FramePacket, FaceDetection` | `AlignedFace` | `ALN_001` -> discard frame |
| `IF-06` | `MOD-AUTH` / `MOD-ENR` | `MOD-REC` | `extract_embedding()` | `AlignedFace` | `np.ndarray` | `REC_003` -> `ERROR` |
| `IF-07` | `MOD-AUTH` | `MOD-REC` | `evaluate()` | `embedding, gallery, track_id` | `RecognitionEvidence` | `REC_001`–`002`, `AUT_001` -> `DENIED` |
| `IF-08` | `MOD-AUTH` | `MOD-LIV` | `evaluate()` | `LivenessInput(session, track, frames)` | `LivenessEvidence` | `LIV_001`–`003` -> `DENIED`/restart |
| `IF-09` | `MOD-ENR` / `MOD-AUTH` | `MOD-REPO` | `get_all_enrolled_templates()` | `model_version, preproc_ver` | `list[OperatorTemplates]` | `DB_001`–`002` -> `ERROR` |
| `IF-10` | `MOD-AUTH` | `MOD-SESS` | `create_session()` / `tick()` | `source, running_state` | `AuthSession` | `SES_001`–`003` -> reject/`DENIED` |
| `IF-11` | `MOD-AUTH` | `MOD-HAL` | `request_start_authorization()` | `StartAuthRequest(auth_id, ttl)` | `ControllerAck` | `CTL_001`, `CTL_003` -> `ERROR` |
| `IF-12` | `MOD-AUTH` | `MOD-HAL` | `read_forklift_running()` | None | `ForkliftRunningReading` | `RUN_002` -> `RUNNING_STATE_UNKNOWN` |
| `IF-13` | `MOD-PWR` | `MOD-AUTH` / OS | `on_low_battery()` | `voltage_mv` | `PWR_001` / `PWR_002` | Graceful shutdown; auto-restart on restore |
| `IF-14` | `API` / `All` | `MOD-MON` | `log_event()` | `AuthEvent \| SystemEvent` | Persisted row | Fallback rotating log; DB err -> `ERROR` |

---

## SECTION 26 — State and Lifecycle Registry

| Entity / Subsystem | Lifecycle States |
|---|---|
| **Operator** | `Pending`, `Active`, `Inactive`, `Removed` |
| **Enrollment** | `INIT`, `CAPTURING`, `VALIDATED`, `COMPLETED`, `CANCELLED`, `FAILED` |
| **Face Track** | `ACTIVE`, `LOST`, `CHANGED`, `MULTI_FACE_ABORTED` |
| **Authentication Session (FSM)** | `IDLE`, `START_REQUESTED`, `CAPTURING`, `DETECTING`, `QUALITY_CHECK`, `RECOGNIZING`, `LIVENESS_CHECK`, `AUTHORIZED`, `DENIED`, `ERROR`, `EXPIRED` |
| **Authorization (App)** | `PENDING`, `GRANTED`, `CONSUMED`, `DENIED`, `EXPIRED` |
| **Controller Authorization** | `LOCKED`, `GRANTED_ACTIVE`, `CONSUMED_RUNNING`, `EXPIRED_LOCKED`, `FAULT_LOCKED` |
| **Forklift Running State** | `NOT_RUNNING`, `START_AUTHORIZATION_PENDING`, `START_AUTHORIZED`, `RUNNING`, `RUNNING_STATE_UNKNOWN` |
| **Application Health** | `INITIALIZING`, `HEALTHY`, `DEGRADED_WARNING`, `FAULT_ERROR` |
| **Power-Management State** | `NORMAL_AC_CHARGING`, `ON_BACKUP_BATTERY`, `LOW_BATTERY_WARNING`, `GRACEFUL_SHUTDOWN`, `OFF_WAITING_RESTART`, `REBOOT_RECOVERING` |

---

## SECTION 27 — Requirement Traceability

*(Test IDs `TEST-UNIT-*`, `TEST-INT-*`, `TEST-SEC-*`, `TEST-FAULT-*` are proposed technical test identifiers mapped to PRD `TEST-ACC-*` and Architecture sections.)*

| Requirement ID | Requirement | Technical Section | Module | Test ID (Proposed / PRD) |
|---|---|---|---|---|
| **OBJ-01** | Restrict start to registered active operators (`TBD` FAR/FRR) | Sec 5.6, 5.8–5.10 | `MOD-ENR`, `MOD-REC`, `MOD-AUTH` | `TEST-UNIT-REC-01`, `TEST-INT-001`, `TEST-ACC-001`, `TEST-ACC-022` |
| **OBJ-02** | 100% offline operation | Sec 3, 9, 17–19 | All | `TEST-INT-001`, `TEST-INT-007` |
| **OBJ-03** | Prevent presentation attacks | Sec 5.7 | `MOD-LIV` | `TEST-SEC-001`–`TEST-SEC-003`, `TEST-ACC-010`–`TEST-ACC-012` |
| **OBJ-04** | Validate full stack on Laptop (Env A) | Sec 17, 20–23 | `MOD-HAL` (Simulator) | `TEST-INT-007`, `TEST-ACC-001`–`TEST-ACC-022` |
| **OBJ-05** | Deploy & benchmark on RPi 5 (Env B) | Sec 16, 18, 19 | `MOD-DET`, `MOD-REC`, `MOD-LIV` | Tier 2 RPi Benchmark |
| **OBJ-06** | Industrial electrical & functional safety | Sec 6.1–6.6 | `MOD-HAL`, Interlock | `TEST-FAULT-008`–`TEST-FAULT-013`, Tier 2/3 |
| **FR-001** | Camera initialization & acquisition | Sec 5.1 | `MOD-CAM` | `TEST-UNIT-CAM-01` |
| **FR-002** | Camera disconnection detection | Sec 5.1, 11 | `MOD-CAM`, `MOD-MON` | `TEST-FAULT-001`, `TEST-ACC-013` |
| **FR-003** | Real-time face & landmark detection | Sec 5.2 | `MOD-DET` | `TEST-UNIT-DET-01` |
| **FR-004** | Single-face & quality validation gate | Sec 5.4 | `MOD-QUA` | `TEST-UNIT-QUA-01`, `TEST-ACC-004`–`TEST-ACC-008` |
| **FR-005** | Unbounded guided enrollment + permanent IDs | Sec 5.8, 9 | `MOD-ENR`, `MOD-REPO` | `TEST-UNIT-ENR-01`, `TEST-INT-002` |
| **FR-006** | Embedding extraction & all-enrolled matching | Sec 5.6, 5.9 | `MOD-REC`, `MOD-REPO` | `TEST-UNIT-REC-01`, `TEST-INT-001` |
| **FR-007** | Multi-frame verification ($K$-of-$N$) | Sec 5.10 | `MOD-AUTH` | `TEST-UNIT-AUTH-01` |
| **FR-008** | Inactive operator detection (`OPERATOR_INACTIVE`) | Sec 5.6, 5.9, 5.10 | `MOD-REPO`, `MOD-AUTH` | `TEST-SEC-005`, `TEST-ACC-003` |
| **FR-009** | Presentation-attack (liveness) detection | Sec 5.7 | `MOD-LIV` | `TEST-UNIT-LIV-01`, `TEST-INT-003`, `TEST-SEC-001`–`03` |
| **FR-010** | Deny-by-default deterministic authorization | Sec 5.10 | `MOD-AUTH` | `TEST-UNIT-AUTH-01` |
| **FR-011** | Short-lived session binding (`EXPIRED` if unused) | Sec 5.11, 6.2 | `MOD-SESS`, `MOD-HAL` | `TEST-UNIT-SESS-01`, `TEST-FAULT-011`, `TEST-ACC-018` |
| **FR-012** | Software ignition simulator (Env A) | Sec 17 | `MOD-HAL` (Simulator) | `TEST-INT-007` |
| **FR-013** | Isolated interlock controller interface (Env B) | Sec 6.1, 6.2 | `MOD-HAL` | `TEST-INT-004`, `TEST-FAULT-008`–`TEST-FAULT-009` |
| **FR-014** | Admin authentication & access control | Sec 8, 13 | `API` | `TEST-UNIT-API-01`, `TEST-SEC-004`, `TEST-SEC-011` |
| **FR-015** | Operator lifecycle operations | Sec 5.8, 5.9 | `MOD-ENR`, `MOD-REPO` | `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01` |
| **FR-016** | Audit log viewing & filtering | Sec 8, 12 | `API`, `MOD-MON` | `TEST-UNIT-LOG-01` |
| **FR-017** | Offline SQLite persistence (WAL + integrity) | Sec 9 | `MOD-REPO` | `TEST-UNIT-DB-01`, `TEST-FAULT-004`–`TEST-FAULT-005` |
| **FR-018** | Live diagnostics & health checks | Sec 8, 12 | `API`, `MOD-MON` | `TEST-UNIT-LOG-01`, `TEST-INT-006` |
| **FR-019** | Fail-closed fault handling | Sec 5.10, 11 | `MOD-AUTH`, `MOD-MON` | `TEST-FAULT-001`–`TEST-FAULT-013` |
| **FR-020** | Zero-network autonomous execution | Sec 3, 17–19 | All | `TEST-INT-001` |
| **FR-021** | Supervisor emergency override key switch | Sec 6.5 | `MOD-HAL`, Interlock | `TEST-ACC-020` (Tier 2/3) |
| **FR-022** | Backup battery, protected charging & safe shutdown | Sec 7 | `MOD-PWR` | `TEST-UNIT-PWR-01`, `TEST-INT-009`, `TEST-FAULT-012`–`13` |
| **FR-023** | Maximum ignition wait timeout (`TBD`) | Sec 5.11, 10 | `MOD-SESS` | `TEST-UNIT-SESS-01`, `TEST-ACC-004`, `TEST-ACC-006` |
| **FR-024** | Same-track recognition & liveness binding (`SAFETY-007`) | Sec 5.3, 5.7, 5.10 | `MOD-TRK`, `MOD-LIV`, `MOD-AUTH` | `TEST-UNIT-TRK-01`, `TEST-INT-003` |
| **FR-025** | Isolated `forklift_running` input (`SAFETY-003`, `SAFETY-004`) | Sec 6.3 | `MOD-HAL`, `MOD-AUTH` | `TEST-UNIT-RUN-01`, `TEST-INT-005`, `TEST-FAULT-010` |
| **FR-026** | Independent controller expiry enforcement (`SAFETY-002`) | Sec 6.2 | `MOD-HAL`, Controller | `TEST-FAULT-011`, `TEST-INT-004` |
| **FR-027** | Parallel-only supervisor override (`SAFETY-008`, `SAFETY-011`) | Sec 6.5 | `MOD-HAL`, Override | `TEST-ACC-020` |
| **FR-028** | Automatic RPi restart after safe shutdown (`SAFETY-012`) | Sec 7 | `MOD-PWR` | `TEST-UNIT-PWR-01`, `TEST-INT-009`, `TEST-FAULT-012`–`13` |
| **FR-029** | Disable `POST /api/authentication/start` in `vehicle_prod` (`SAFETY-010`) | Sec 8, 19 | `API` | `TEST-UNIT-API-01`, `TEST-INT-008`, `TEST-SEC-012` |
| **NFR-001**–**016** | Performance, latency, reliability, offline, security, privacy, portability, RPi, scale, power | Sec 9, 13–19 | All | `TEST-SEC-*`, `TEST-FAULT-*`, Tier 2 Benchmarks |
| **ARCH-TRK** | Same-track/same-frame recognition + liveness (`SYSTEM_ARCHITECTURE` v1.1) | Sec 5.3, 5.7, 5.10 | `MOD-TRK`, `MOD-LIV`, `MOD-AUTH` | `TEST-UNIT-TRK-01`, `TEST-INT-003` |
| **ARCH-RUN** | Isolated `forklift_running` & 5-state model (`SYSTEM_ARCHITECTURE` v1.1) | Sec 6.3 | `MOD-HAL`, `MOD-AUTH` | `TEST-UNIT-RUN-01`, `TEST-INT-005`, `TEST-FAULT-010` |
| **ARCH-API** | `POST /api/authentication/start` disabled in vehicle builds (`SYSTEM_ARCHITECTURE` v1.1) | Sec 8, 19 | `API` | `TEST-UNIT-API-01`, `TEST-INT-008`, `TEST-SEC-012` |

---

## SECTION 28 — Unresolved Technical Decisions

*(All unresolved decisions below reference canonical `FG-DEC-*` IDs from `docs/DECISIONS.md`.)*

| Decision ID | Decision Required | Technical Impact | Recommended Evaluation | Responsible Role | Status |
|---|---|---|---|---|---|
| `FG-DEC-032` | Maximum supported operator capacity | Gallery matching latency & FAR pressure | Benchmark scaling in Phase 8/9 | Site Ops / AI | `OPEN` |
| `FG-DEC-020` | Final camera model & mounting position | Image quality, low-light, sightlines, vibration | Bench & cabin ergonomics + OEM review | Embedded / OEM | `OPEN` |
| `FG-DEC-012` | Final face detector | Detection accuracy & RPi 5 ms | Benchmark YuNet vs SCRFD | AI/ML Eng | `PROPOSED` |
| `FG-DEC-013` | Final recognition model | FAR/FRR & embedding latency | Benchmark SFace vs ArcFace | AI/ML Eng | `PROPOSED` |
| `FG-DEC-014` | Final liveness model | Spoof resistance & ARM64 latency | Evaluate ONNX models on spoof suite | AI/ML Eng | `OPEN` |
| `FG-DEC-017` | Recognition threshold ($\tau_{sim}$) & margin ($\Delta_{margin}$) | False accept vs false reject & lookalike separation | Calibrate via genuine/impostor curves at max count | Biometric / AI | `OPEN` |
| `FG-DEC-015` | Tracking tolerance (`iou`, `max_lost_frames`) | Track stability vs swap sensitivity | Evaluate on jitter/occlusion clips | CV Eng | `OPEN` |
| `FG-DEC-016` | Frame quality thresholds | Blur/exposure/pose gating strictness | Lighting & PPE calibration | CV Eng | `OPEN` |
| `FG-DEC-033` | Authentication timeout (`max_wait_s`) & validity (`ttl_s`) | Operator wait time & crank window | Usability & operational crank timing | Product / Ops | `OPEN` |
| `FG-DEC-022` | Controller model, timebase & independent expiry | Industrial isolation & RPi-free TTL enforcement | Vendor/OEM selection & hardware timer spec | Industrial / Embedded | `BLOCKED` |
| `FG-DEC-021` | Controller communication protocol | Noise-immune HAL signaling | Opto-isolated serial/CAN/PLC eval | Industrial Eng | `OPEN` |
| `FG-DEC-023` | Running-state (`forklift_running`) signal semantics | Accurate consumption & debounce | Isolated vehicle-status tap & debounce | Industrial / OEM | `BLOCKED` |
| `FG-DEC-029` | Electric forklift start-permission architecture | Traction/VCU enable differs from IC starter | Separate OEM electrical study | Industrial / OEM | `BLOCKED` |
| `FG-DEC-028` | Supervisor override implementation | Parallel-only bypass + auditability | OEM & safety schematic review | Industrial / OEM | `BLOCKED` |
| `FG-DEC-024` | Power-mgmt hardware, auto-restart & backup battery | Safe shutdown & auto-restart without crashed app | Industrial UPS/BMS & discharge tests | Embedded / Elec | `OPEN` |
| `FG-DEC-027` | Raw image & biometric retention | Privacy compliance vs diagnostics | Legal/privacy review | Security / Legal | `OPEN` |
| `FG-DEC-031` | Admin authentication & production OS hardening | Local RBAC & physical/local tamper resistance | Security & hardened Debian ARM64 checklist | Cybersecurity / RPi | `PROPOSED` |
| `FG-DEC-019` | Raspberry Pi inference runtime | CPU, RAM, latency on ARM64 | Benchmark OpenCV DNN vs ONNX Runtime | RPi Engineer | `OPEN` |

---

## SECTION 29 — Technical Risk Register

| Risk ID | Description | Prob. | Impact | Severity | Mitigation | Validation | Owner |
|---|---|---|---|---|---|---|---|
| `TRSK-01` | AI false acceptance | Low–Med | Critical | High | Calibrated $\tau_{sim}$ + $\Delta_{margin}$, $K$-of-$N$, liveness | Extended impostor FAR suite | AI/ML Eng |
| `TRSK-02` | AI false rejection | Medium | Medium | Medium | Multi-sample enrollment, quality feedback | FRR lighting/PPE trials | AI/ML Eng |
| `TRSK-03` | Liveness bypass | Medium | Critical | High | Dedicated anti-spoofing bound to same `track_id` | Physical print/screen/video suite | AI/ML Eng |
| `TRSK-04` | Face tracking instability | Medium | Medium | Medium | Calibrated IoU & `max_lost_frames`; clean restart | `TEST-UNIT-TRK-01`, `TEST-INT-003` | CV Eng |
| `TRSK-05` | Poor lighting | High | High | High | Exposure gate, WDR/IR camera eval | `TEST-ACC-006` lighting stress | Embedded Eng |
| `TRSK-06` | PPE recognition issues | Medium | High | High | Enroll & calibrate with site PPE | `TEST-ACC-009` PPE tests | AI/ML Eng |
| `TRSK-07` | Large operator DB performance | Low–Med | Medium | Medium | Vectorized NumPy + scale benchmark | `TEST-ACC-022` max-scale test | Backend / AI |
| `TRSK-08` | RPi thermal throttling | Medium | High | High | Active cooling, thermal monitoring | RPi 5 sustained soak | RPi Eng |
| `TRSK-09` | Camera failure | Medium | High | High | Frame/disconnect watchdog -> `ERROR` | `TEST-FAULT-001` (`TEST-ACC-013`) | Embedded Eng |
| `TRSK-10` | Database corruption | Low | High | High | SQLite WAL, `integrity_check`, backups | `TEST-FAULT-005`, `TEST-ACC-017` | DB Architect |
| `TRSK-11` | Controller comm failure | Low–Med | Critical | High | Heartbeat -> `ERROR` (never stop running) | `TEST-FAULT-008`–`09` | Industrial Eng |
| `TRSK-12` | Running-state input failure | Low–Med | High | High | `RUNNING_STATE_UNKNOWN` blocks new start | `TEST-FAULT-010` | Industrial Eng |
| `TRSK-13` | Power failure | Medium | High | High | Protected DC-DC + backup battery + WAL | `TEST-FAULT-007`, `TEST-ACC-017` | Embedded Eng |
| `TRSK-14` | Automatic restart failure | Low–Med | High | High | Hardware-driven restart independent of app | `TEST-FAULT-012` (`TEST-ACC-021`) | Embedded Eng |
| `TRSK-15` | Electric forklift incompatibility | Medium | High | High | Separate `FG-DEC-029` OEM interface study | OEM engineering review | Industrial Eng |
| `TRSK-16` | Unauthorized override | Low–Med | High | High | Supervisor-only physical key + mandatory log | `TEST-ACC-020` & audit | Site Safety |
| `TRSK-17` | Production API exposure | Low | Critical | High | Router omits `POST /api/authentication/start` | `TEST-INT-008`, `TEST-SEC-012` | Backend / Sec |

---

## SECTION 30 — Technical Specification Review Checklist

- [x] Every architecture module (`5.1`–`5.11`) has a complete technical contract.
- [x] Every critical interface (`IF-01`–`IF-14`) has defined inputs, outputs, and failure behaviors.
- [x] Data schemas (`Section 9`) and configuration (`Section 10`) are consistent.
- [x] API contracts enforce `POST /api/authentication/start` disablement in `vehicle_prod`.
- [x] Recognition and liveness use the same `track_id` and corresponding frame sequence.
- [x] Pipeline ordering is strictly `Detection -> Tracking -> Quality -> Alignment -> Recognition -> Liveness -> Evidence Validation -> Decision`.
- [x] Authorization is deterministic; inactive operators are rejected (`AUT_001`).
- [x] `forklift_running` 5-state logic and `RUNNING_STATE_UNKNOWN` fail-closed behavior are defined.
- [x] Controller expiry is independently enforced without RPi dependency.
- [x] No failure can stop an already-running forklift.
- [x] Power-management hardware auto-restart after safe shutdown and zero stale auth on reboot are documented.
- [x] OEM interlocks remain in circuit; supervisor override is parallel to controller only.
- [x] Electric forklift start-permission architecture remains an explicit open decision (`FG-DEC-029`).
- [x] Zero fabricated benchmark results or unsupported safety certification claims exist; all unresolved items are marked `TBD` and mapped.

---

## SECTION 31 — Final Technical Readiness Assessment

- **Fully Specified:** Module boundaries (`MOD-CAM` through `MOD-AUTH`, `MOD-SESS`, `MOD-PWR`), 8-step tracked AI pipeline, deterministic 13-condition authorization rules, 11-state FSM + 5-state `forklift_running` model, SQLite WAL schema, FastAPI build-profile routing, error code taxonomy, and Laptop `laptop_dev` test contracts.
- **Provisionally Specified:** HAL `InterlockPort` contract, independent controller expiry contract, power-management auto-restart lifecycle, and YuNet/SFace/ONNX Runtime selections (pending RPi 5 benchmarking).
- **Not Yet Specified (`TBD`):** Camera hardware/mounting, final AI/liveness models, calibrated thresholds ($\tau_{sim}, \Delta_{margin}$, tracking, quality, timeouts), controller hardware/protocol, `forklift_running` electrical signal, electric forklift interface, backup battery/auto-restart hardware, and OS hardening.
- **Prototype Readiness:** Developers can safely begin **Environment A (`laptop_dev`)** software implementation using the Software Ignition Simulator with zero physical vehicle wiring.
- **Raspberry Pi Readiness:** Requires Phase 9 ARM64 benchmarking (OpenCV DNN vs. ONNX Runtime, thermal/RAM profiling, max-operator-count scaling) and power-management bench validation.
- **Vehicle Integration Readiness:** Requires qualified industrial/electrical engineering design, formal hazard analysis, OEM approval for IC/electric variants, and physical bench sign-off.

### Overall Technical Readiness Status: **`READY WITH DOCUMENTED CONDITIONS`**
Ready for **Environment A (Laptop Prototype)** software implementation only, subject to zero vehicle wiring and completion of all `TBD` calibrations, RPi 5 benchmarks, and OEM/safety approvals prior to physical deployment.
