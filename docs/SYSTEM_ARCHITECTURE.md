# ForkliftGuard — System Architecture Document

**Document ID:** `FG-ARCH-001`  
**Project Name:** ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System  
**Version:** 1.1.4-provisional
**Status:** Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates)  

---

## SECTION 1 — Document Control

| Field | Value |
|---|---|
| **Document ID** | `FG-ARCH-001` |
| **Document Title** | ForkliftGuard System Architecture Document |
| **Project Name** | ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System |
| **Version** | `1.1.4-provisional` |
| **Creation Date** | `2026-12-24` |
| **Document Status** | Provisional (Draft for Architecture & Safety Review) |
| **Authoring Roles** | Principal Software Architect; Senior AI/ML & CV Architect; Embedded Systems Architect; Raspberry Pi & Edge Computing Engineer; Industrial Automation & Control Systems Engineer; Cybersecurity Architect; Database Architect; Senior Technical Documentation Engineer; Independent Architecture Reviewer |
| **Reviewers** | TBD (Embedded Lead, Industrial Safety Engineer, Forklift OEM Representative, Cybersecurity Lead) |
| **Source Document** | [docs/PRD.md](PRD.md) (v1.2.1); [docs/DECISIONS.md](DECISIONS.md) (v1.0.6) |
| **Approval Status** | **Unapproved — Provisional until reviewed and signed off by Engineering, Safety, and OEM authorities** |

### Version History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `1.0.0-provisional` | `2026-12-24` | Multidisciplinary Architecture Team | Initial complete 32-section System Architecture Document derived from `docs/PRD.md` v1.1.0. |
| `1.1.0-provisional` | `2026-12-24` | Multidisciplinary Architecture Team | Targeted revision: clarified controller start-permission-only role and pre-start vs. consumption vs. running phases; added isolated `forklift_running` input and 5 running-state states; mandated independent controller-side expiry enforcement; added face tracking and same-track/same-frame binding for recognition and liveness; added power-management auto-restart after safe shutdown; disabled `POST /api/authentication/start` in vehicle/production builds; corrected supervisor override diagram/architecture to sit strictly in parallel with the controller while keeping all OEM safety interlocks in circuit. |
| `1.1.1-provisional` | `2026-12-26` | Principal Systems Architect | Standardized SQLite `PRAGMA synchronous=FULL;` durability; mapped Section 27 ADRs to canonical `FG-DEC-*` IDs; replaced `file:///` link with relative link; added `FR-024`–`FR-029` traceability. |
| `1.1.2-provisional` | `2026-12-26` | Principal Systems Architect | Post-audit corrections (`MED-001`, `LOW-001`): added `consent_recorded`, `track_id`, and `SCHEMA_MIGRATIONS` to Section 10.1 ER diagram to match `TECHNICAL_SPECIFICATION.md` Section 9; standardized test IDs to `TEST-*`. |
| `1.1.3-provisional` | `2026-12-26` | Principal Systems Architect | Synchronized Document Control source references to `PRD.md` v1.2.1 and `DECISIONS.md` v1.0.3. |
| `1.1.4-provisional` | `2026-12-26` | Principal Integrator (`Agent 0`) | Corrected the Section 31 safety-rule count to the authoritative 15 and synchronized the decision-register reference to v1.0.6. |

---

## SECTION 2 — Architecture Executive Summary

ForkliftGuard is an offline-first, edge-AI operator authentication and ignition authorization system designed for industrial deployment on material-handling forklifts. When an operator triggers the forklift's normal ignition mechanism, ForkliftGuard captures video frames from an in-cabin camera, validates image quality, detects and aligns a single face, generates facial embeddings, compares the probe against **all enrolled operators** (both `Active` and `Inactive`), verifies liveness against presentation attacks, and passes structured evidence to a **deterministic Authorization Engine**.

If and only if all mandatory identity, status, liveness, quality, face-tracking, session, system-health, `forklift_running == NOT_RUNNING`, and controller-health checks pass within a bounded ignition wait window (`TBD`), the Authorization Engine issues a single-use, session-bound start authorization with a bounded validity period through a **Hardware Abstraction Layer (HAL)** to an **isolated, approved interlock controller**, which **independently enforces expiry**. The controller **only gates new start permission** and never acts as a running-engine shutdown mechanism. Any failure, ambiguity, spoof attempt, timeout, `RUNNING_STATE_UNKNOWN`, or system fault results in a **fail-closed (`DENIED` or `ERROR`)** outcome for new starts while **never** interrupting an already-running forklift.

The architecture is structured as a **modular monolith** in Python to avoid unnecessary distributed complexity while enforcing strict module boundaries:
- **AI produces evidence; deterministic code makes authorization decisions.**
- **Two-environment parity across three build profiles:** Laptop development build, hardware-bench/test build, and vehicle/production build (where `POST /api/authentication/start` is disabled so authentication originates solely from the isolated hardware ignition-request interface).
- **Physical Supervisor Emergency Override:** A supervisor-held physical key switch wired strictly **in parallel with the approved controller only** allows starting when the face system has failed (even when the Raspberry Pi is off), skipping only the face check while all OEM safety interlocks remain in the vehicle safety circuit.

---

## SECTION 3 — Architecture Goals and Principles

| Principle | Architectural Rationale |
|---|---|
| **Offline-First Operation** | Industrial warehouses and yards lack guaranteed connectivity; zero cloud dependencies eliminate network latency, outage risk, and external biometric exposure. |
| **Local Biometric Processing** | All face detection, alignment, embedding extraction, liveness checks, and SQLite template storage occur strictly on-device. |
| **Modular Monolith Design** | Keeps deployment simple on Raspberry Pi 5 (single process/service boundary, zero broker/orchestrator overhead) while maintaining clean internal interfaces. |
| **Separation of AI & Authorization** | AI models output probabilistic scores and quality metrics; a deterministic finite state machine (FSM) and rule evaluator make the final start/deny decision. |
| **Deterministic Authorization** | Every session follows an explicit 11-state FSM with defined entry/exit conditions, bounded timeouts, and auditable reason codes. |
| **Fail-Closed Startup Authorization** | Any missing condition, camera fault, model error, DB lock, controller timeout, or powered-off state denies new normal starts. |
| **No Unsafe Interruption of Running Forklift** | Post-start recognition loss, camera occlusion, or driver change (`Proposed, to be confirmed` limitation in v1.0) MUST NEVER cut power to a moving forklift. |
| **Hardware Abstraction** | Isolates the core application from whether ignition is driven by a laptop simulator, bench controller, or OEM-approved production interlock. |
| **Secure Local Storage** | Protects biometric templates and audit logs via OS permissions, encryption-at-rest options, WAL journaling, and strict Git exclusion. |
| **Testability** | Enables 100% of business logic, FSM, API, and fault-injection tests to run on a laptop without physical vehicle wiring. |
| **Observability and Auditability** | Every authentication attempt, denial reason, system fault, and admin action is persisted with `session_id`, `software_version`, and `model_version`. |
| **Raspberry Pi 5 Compatibility** | Selects lightweight runtimes (OpenCV / ONNX Runtime) and enforces thermal, CPU, RAM, and backup-power safeguards for ARM64 edge execution. |
| **Maintainability** | Clear layer boundaries allow swapping detectors (e.g., YuNet to SCRFD), recognizers (SFace to ArcFace), cameras, or controllers without rewriting core logic. |

---

## SECTION 4 — System Context Diagram

```mermaid
flowchart LR
    OP["Forklift Operator (External Actor)"]
    ADMIN["Site Administrator / Supervisor (External Actor)"]
    CAM["Cabin Camera (Physical Hardware)"]
    IGN["Isolated Ignition Request Input (Safety-Critical Interface)"]
    RUN["Isolated forklift_running Input (Vehicle Status Interface)"]
    CTRL["Approved Isolated Interlock Controller (Start Permission Only)"]
    KEY["Supervisor Emergency Override Key Switch (Parallel to Controller Only)"]
    OEM["Forklift OEM Safety Interlocks & Ignition/Starter Circuit (Seat, Belt, E-Stop, Neutral)"]
    BAT["Backup Battery, Protected Charger & Auto-Restart Power Mgmt (Hardware)"]

    subgraph FG["ForkliftGuard Application (Software System)"]
        APP["Core Auth & Vision Engine"]
        AI["Local AI Pipeline (Detect, Track, Quality, Align, Recognize, Liveness)"]
        DB["Local SQLite Database"]
        DASH["Local Admin Dashboard (Streamlit / FastAPI)"]
    end

    OP -->|"Presents face"| CAM
    OP -->|"Turns normal ignition key"| IGN
    ADMIN -->|"Manages operators & logs"| DASH
    ADMIN -->|"Holds physical key (emergency only)"| KEY

    CAM -->|"Video frames"| APP
    IGN -->|"Isolated start request signal"| APP
    RUN -->|"Isolated forklift_running status"| APP
    APP <-->|"Inference & tracked evidence"| AI
    APP <-->|"Templates & audit logs"| DB
    DASH <-->|"Admin API & diagnostics"| APP
    BAT -->|"Regulated power, low-batt & auto-restart"| APP

    APP -->|"Single-use auth + bounded TTL (HAL)"| CTRL
    CTRL -->|"Start permission path"| OEM
    KEY -->|"Parallel emergency path (skips ONLY face check)"| OEM
    OEM -.->|"All OEM safety interlocks remain in series/circuit"| OEM
```

**Diagram Explanation:**  
The context diagram separates **external actors** (Operator, Administrator/Supervisor), **physical hardware** (Camera, Backup Battery/Power Management, Isolated `forklift_running` Input, Approved Interlock Controller, Supervisor Key Switch, OEM Systems), and **ForkliftGuard software components**. The supervisor emergency override sits **strictly in parallel with the approved controller only**; both paths feed into the intact OEM vehicle safety interlocks, which remain in the circuit and authoritative at all times.

---

## SECTION 5 — High-Level System Architecture

```mermaid
flowchart TB
    L1["1. Hardware & Device Layer (RPi 5 / Laptop, Camera, Backup Battery, Isolated Controller, Override Key)"]
    L2["2. Camera & Input Layer (Camera Manager, Isolated Ignition-Request & forklift_running Readers, Power Monitor)"]
    L3["3. Computer Vision & AI Layer (Detector, Face Tracker, Quality Validator, Aligner, Recognizer, Liveness)"]
    L4["4. Enrollment & Identity Layer (Enrollment Manager, All-Enrolled Operator Matcher)"]
    L5["5. Authorization & Session Layer (11-State FSM, Authorization Engine, Session Manager)"]
    L6["6. Hardware Abstraction Layer (Controller Interface, Software Simulator, Production Adapter Boundary)"]
    L7["7. Application / API Layer (FastAPI Local Service, Auth Middleware, Input Validation)"]
    L8["8. Database & Persistence Layer (SQLite WAL, Repositories, Schema Migrations, Backup/Integrity)"]
    L9["9. Administrator Dashboard (Streamlit Local UI: Overview, Operators, History, Diagnostics)"]
    L10["10. Monitoring & Audit Layer (Structured Event Logger, Health Monitor, Watchdog/systemd)"]

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
    L6 --> L1
    L7 --> L4
    L7 --> L5
    L7 --> L8
    L9 --> L7
    L5 --> L8
    L2 --> L10
    L3 --> L10
    L5 --> L10
    L6 --> L10
    L10 --> L8
```

### Layer Responsibilities

1. **Hardware & Device Layer:** Physical compute (Laptop or RPi 5), camera sensor, backup battery/charger, isolated ignition sensing, approved interlock controller, and physical supervisor key switch.
2. **Camera & Input Layer:** Abstracts frame acquisition, disconnect detection, ignition-request signal debouncing, and low-battery/power-state events.
3. **Computer Vision & AI Layer:** Executes quality gating, face detection, landmark alignment, embedding extraction, and liveness inference.
4. **Enrollment & Identity Layer:** Manages unbounded operator registration with permanent non-reusable IDs and evaluates probe embeddings against **all** enrolled templates.
5. **Authorization & Session Layer:** Owns the deterministic 11-state FSM, session lifecycle, replay protection, and final start/deny decision.
6. **Hardware Abstraction Layer (HAL):** Presents a uniform controller contract to the Authorization Engine, isolating simulator vs. bench vs. production hardware adapters.
7. **Application / API Layer:** Exposes local authenticated FastAPI endpoints for enrollment, operator lifecycle, authentication control, and diagnostics.
8. **Database & Persistence Layer:** Manages SQLite (WAL mode), transactional repositories, schema versioning, integrity checks, and encrypted backup/export hygiene.
9. **Administrator Dashboard:** Lightweight local UI for operational status, operator management, audit history, and system diagnostics.
10. **Monitoring & Audit Layer:** Aggregates component health, records `AuthenticationEvents` and `SystemEvents`, and interfaces with `systemd` watchdogs in Environment B.

---

## SECTION 6 — Component Architecture

### 6.1 Camera Management
- **Purpose:** Reliable frame acquisition and camera health monitoring across Environment A (webcam/USB) and Environment B (CSI/USB UVC).
- **Responsibilities:** Device discovery, initialization, resolution/FPS configuration, frame capture, monotonic timestamping, frozen-frame/disconnect detection, resource cleanup.
- **Inputs:** Camera device config (`device_index`/`pipeline`, resolution, FPS, read timeout).
- **Outputs:** Timestamped `FramePacket(image_bgr, timestamp_ns, frame_id)` or `CameraHealthStatus`.
- **Internal Operations:** Opens capture handle, runs background or on-demand grab loop, checks frame hash/timestamp delta to detect frozen streams, releases handle cleanly on shutdown.
- **Dependencies:** OpenCV `VideoCapture` / Picamera2 (Env B candidate), Monitoring Layer.
- **Failure Conditions:** Device missing, permission denied, USB disconnect mid-stream, frozen frame timeout.
- **Error Handling:** Emits `CAMERA_DISCONNECTED` / `FRAME_TIMEOUT` to Monitoring and Authorization Engine -> immediate transition to `ERROR` (fail-closed).
- **Security Considerations:** No network streaming of raw video; frame buffers reside strictly in volatile memory.
- **Exposed Interfaces:** `CameraService.open()`, `read_frame()`, `get_health()`, `close()`.
- **Testing Requirements:** Mocked frame source unit tests; physical/simulated disconnect fault-injection (`TEST-ACC-013`).

### 6.2 Frame Validation and Quality Assessment
- **Purpose:** Gate out unsuitable frames before recognition or liveness inference.
- **Responsibilities:** Face count check (`== 1`), blur detection (Laplacian variance), brightness/exposure bounds, minimum face bounding-box size, head-pose/landmark geometry bounds.
- **Inputs:** Raw frame + detected face list & landmarks.
- **Outputs:** `QualityResult(passed: bool, reason_code: str, metrics: dict)`.
- **Internal Operations:** Rejects 0 faces (`NO_FACE`), >=2 faces (`MULTIPLE_FACES`), blurry/dark/overexposed/tiny/extreme-pose frames (`POOR_QUALITY`).
- **Dependencies:** OpenCV, NumPy.
- **Failure Conditions:** Invalid/empty image buffer, NaN metrics.
- **Error Handling:** Returns `passed=False` with explicit `reason_code`; never throws unhandled exceptions into FSM.
- **Security Considerations:** Prevents degraded frames from causing false matches.
- **Exposed Interfaces:** `FrameValidator.validate(frame, detections) -> QualityResult`.
- **Testing Requirements:** Synthetic blur, dark, overexposed, 0-face, and multi-face test suite (`TEST-ACC-004`–`TEST-ACC-008`).

### 6.3 Face Detection and Tracking
- **Purpose:** Locate human face(s), extract 5-point facial landmarks, and maintain continuous track identity across frames in a verification session.
- **Responsibilities:** Model loading, input resizing/preprocessing, YuNet inference (initial baseline), bounding-box + landmark extraction, confidence filtering, **face tracking and `track_id` assignment**, and **tracking-loss / track-change detection**.
- **Inputs:** `FramePacket`.
- **Outputs:** Tracked detections `TrackedFace(track_id, bbox, landmarks_5pt, confidence, frame_id)`.
- **Internal Operations:** Runs YuNet ONNX/OpenCV `FaceDetectorYN`, filters detections below `det_conf_threshold`, and associates detections across consecutive frames to a single active `track_id`. *If the tracked face changes or is lost beyond the configured tracking tolerance (`TBD`), current verification evidence MUST be invalidated and verification restarted.* *Note: YuNet is the initial baseline candidate; SCRFD must be benchmarked.*
- **Dependencies:** OpenCV DNN / ONNX Runtime, model file + SHA-256 manifest.
- **Failure Conditions:** Missing/corrupt model file, inference exception, track loss, track switch, multiple faces.
- **Error Handling:** Model load/runtime failure logs `AI_DETECTOR_FAULT` and forces FSM to `ERROR`. Track switch or tracking loss invalidates session evidence.
- **Security Considerations:** SHA-256 checksum verified on model load; prevents face-swap mid-session.
- **Exposed Interfaces:** `FaceDetector.detect_and_track(frame, session_id) -> TrackResult`.
- **Testing Requirements:** Model integrity test (`TEST-ACC-014`), track-continuity, track-switch, and track-loss tests.

### 6.4 Face Alignment and Preprocessing
- **Purpose:** Produce geometrically normalized face crops identical between enrollment and authentication.
- **Responsibilities:** 5-point landmark affine alignment, cropping, resizing to model input size (e.g., 112x112 for SFace), pixel normalization, input validation.
- **Inputs:** `FramePacket`, `FaceDetection`.
- **Outputs:** `AlignedFace(tensor_or_bgr, preprocessing_version)`.
- **Internal Operations:** Computes similarity transform from 5 landmarks to canonical reference points; tags output with `preprocessing_version`.
- **Dependencies:** OpenCV, NumPy.
- **Failure Conditions:** Degenerate/collinear landmarks.
- **Error Handling:** Rejects malformed crop as `POOR_QUALITY`.
- **Security Considerations:** Consistent `preprocessing_version` prevents silent template mismatch across updates.
- **Exposed Interfaces:** `FaceAligner.align(frame, detection) -> AlignedFace`.
- **Testing Requirements:** Deterministic output verification across identical inputs.

### 6.5 Face Recognition
- **Purpose:** Generate normalized facial embeddings and compute cosine similarity scores.
- **Responsibilities:** SFace (initial baseline) model loading, embedding extraction, L2 normalization, cosine similarity computation, `model_version` tagging.
- **Inputs:** `AlignedFace`, enrolled template gallery.
- **Outputs:** `ProbeEmbedding(vector, model_version, preprocessing_version)`.
- **Internal Operations:** Extracts 128-D (or model-specific) embedding, L2-normalizes, computes dot-product cosine similarity. *Thresholds are NEVER hardcoded as a production guarantee; they must be calibrated via genuine/impostor distributions.*
- **Dependencies:** OpenCV `FaceRecognizerSF` / ONNX Runtime, NumPy.
- **Failure Conditions:** Model missing/corrupt, vector dimension mismatch, `model_version` mismatch with stored templates.
- **Error Handling:** Emits `AI_RECOGNIZER_FAULT` -> `ERROR` state (fail-closed).
- **Security Considerations:** Embeddings kept in memory only for session duration; never logged in plaintext debug logs.
- **Exposed Interfaces:** `FaceRecognizer.extract(aligned_face) -> ProbeEmbedding`.
- **Testing Requirements:** Embedding consistency tests, SFace vs. ArcFace benchmarking, calibration tests.

### 6.6 Liveness and Presentation-Attack Detection
- **Purpose:** Distinguish a live human operator from printed photos, mobile phone displays, replayed videos, and other presentation attacks **on the same tracked face and corresponding frame sequence used for recognition**.
- **Responsibilities:** Multi-frame spoof analysis bound to `(session_id, track_id, frame_ids)`, anti-spoofing model inference, liveness confidence scoring, failure handling.
- **Inputs:** Corresponding sequence of `FramePacket` + `TrackedFace` crops sharing the **same `track_id` and `session_id`** as recognition.
- **Outputs:** `LivenessResult(track_id, frame_ids, is_live: bool, confidence: float, reason_code: str, model_version: str)`.
- **Internal Operations:** Evaluates texture/depth/moiré/temporal cues via a **dedicated anti-spoofing model** (e.g., MiniFASNet / Silent-Face-Anti-Spoofing ONNX candidate — *status: Proposed / requires evaluation*). Blink-only detection is explicitly prohibited as insufficient. **Never evaluates a different face/track than the one recognized, and never reuses evidence from a prior session.**
- **Dependencies:** ONNX Runtime / OpenCV DNN, NumPy.
- **Failure Conditions:** Model unavailable, inconclusive/low confidence, spoof detected, `track_id` mismatch.
- **Error Handling:** Spoof detected -> `DENIED` (`LIVENESS_FAILED`); `track_id` mismatch -> invalidate evidence & restart; model crash -> `ERROR`.
- **Security Considerations:** Must be validated against physical print, phone screen, and video replay attacks (`TEST-ACC-010`–`TEST-ACC-012`).
- **Exposed Interfaces:** `LivenessDetector.evaluate(frames, detections) -> LivenessResult`.
- **Testing Requirements:** APCER/BPCER evaluation on physical spoof suite.

### 6.7 Enrollment Management
- **Purpose:** Admin-gated registration and lifecycle management for an unbounded number of operators.
- **Responsibilities:** Operator creation with **permanent, non-reusable `operator_id`**, guided multi-sample capture, quality validation, embedding generation, duplicate-identity check, activation, deactivation, reactivation, re-enrollment, and removal.
- **Inputs:** Admin user context, display name, consent confirmation, camera frames.
- **Outputs:** Persisted `Operator` and `FaceTemplate` records.
- **Internal Operations:** Assigns monotonically increasing/UUID permanent `operator_id` (never reused even after removal; 4 operators is only the initial example, never a system cap). Checks new embeddings against existing enrolled operators to warn/prevent duplicate enrollment.
- **Dependencies:** Camera, FaceDetector, FrameValidator, FaceAligner, FaceRecognizer, Database.
- **Failure Conditions:** Insufficient quality samples, DB write failure, unauthenticated caller.
- **Error Handling:** Rolls back incomplete enrollment transaction; never leaves half-enrolled `Active` operator.
- **Security Considerations:** Admin-only; requires explicit consent flag; deletes `FaceTemplates` on operator removal.
- **Exposed Interfaces:** `EnrollmentService.start_session()`, `capture_sample()`, `complete()`, `set_status()`, `remove()`.
- **Testing Requirements:** Lifecycle tests (add, activate, deactivate, reactivate, re-enroll, remove, verify ID never reused).

### 6.8 Operator Matching and Identity Resolution
- **Purpose:** Evaluate a probe embedding against **ALL enrolled operators** and resolve identity without ambiguity.
- **Responsibilities:** Load all enrolled templates (`Active` and `Inactive`), aggregate multiple templates per operator (e.g., max or top-k mean), compute best operator score ($S_1$) and second-best operator score ($S_2$), apply $\tau_{sim}$ and margin $\Delta_{margin} = S_1 - S_2$, and check `Active` status.
- **Inputs:** `ProbeEmbedding`, full gallery of enrolled `FaceTemplates` + `Operators.status`.
- **Outputs:** `IdentityResolution(matched_operator_id, status, best_score, second_best_score, margin, outcome)`.
- **Internal Operations:** Never stops at an arbitrary first match. Evaluates every enrolled operator:
  1. If $S_1 < \tau_{sim}$ -> `UNKNOWN_OPERATOR`.
  2. Else if $(S_1 - S_2) < \Delta_{margin}$ -> `AMBIGUOUS_MATCH`.
  3. Else if matched operator `status != Active` -> `OPERATOR_INACTIVE` (an inactive operator MUST NEVER be authorized regardless of biometric score).
  4. Else -> `CANDIDATE_MATCH`.
- **Dependencies:** NumPy, Database Repository.
- **Failure Conditions:** Empty gallery, corrupted template vector, `model_version` mismatch.
- **Error Handling:** Empty active/enrolled gallery denies start (`NO_ENROLLED_OPERATORS`); version mismatch -> `ERROR`.
- **Security Considerations:** Prevents deactivated operators from slipping through; prevents lookalike ambiguity.
- **Exposed Interfaces:** `OperatorMatcher.resolve(probe_embedding) -> IdentityResolution`.
- **Testing Requirements:** Unknown, inactive (`TEST-ACC-003`), ambiguous pair, and max-expected-operator-count (`TEST-ACC-022`) tests.

### 6.9 Authorization Engine
- **Purpose:** Deterministic safety-critical decision maker that owns the 11-state FSM and integrates the `forklift_running` vehicle status.
- **Responsibilities:** Aggregates multi-frame evidence ($K$-of-$N$ consistent `CANDIDATE_MATCH` frames) and liveness evidence **strictly bound to the same `(session_id, track_id)`**, verifies `forklift_running == NOT_RUNNING`, verifies session validity and maximum ignition wait (`TBD`), verifies system & controller health, and commands HAL.
- **Inputs:** Ignition request event, `forklift_running` state, `QualityResult`, `IdentityResolution`, `LivenessResult`, `SystemHealth`, `ControllerHealth`.
- **Outputs:** State transition, HAL `authorize_start(session_id, ttl)` or deny, `AuthenticationEvent`.
- **Internal Operations:** Grants `AUTHORIZED` if and only if **all 13 mandatory conditions** hold simultaneously:
  1. `forklift_running` state is `NOT_RUNNING` (never `RUNNING` or `RUNNING_STATE_UNKNOWN`).
  2. Exactly 1 acceptable face with continuous `track_id` (no track switch or loss beyond tolerance).
  3. Valid camera state.
  4. Acceptable frame quality.
  5. Recognized identity ($\ge \tau_{sim}$).
  6. Sufficient best-vs-second-best margin ($\ge \Delta_{margin}$) across $K$-of-$N$ frames.
  7. Operator status is `Active`.
  8. Successful liveness check **on the same `track_id` and corresponding frame sequence**.
  9. Both recognition and liveness evidence validated for the current `session_id` (zero reuse from prior sessions).
  10. Valid, non-timed-out authentication session.
  11. Valid system health (models, DB, power).
  12. Valid controller health (heartbeat OK).
  13. No active critical fault.
  *(If an LLM were ever introduced in tooling, it is strictly prohibited from making or influencing authorization decisions. Once `forklift_running` transitions to `RUNNING`, authorization is consumed, never revoked mid-operation, and new verification/start authorizations are blocked while running.)*
- **Dependencies:** Session Manager, HAL, Monitoring/Audit, Database.
- **Failure Conditions:** Any check fails, timeout reached, or fault raised.
- **Error Handling:** Fail-closed (`DENIED` or `ERROR`); never grants authorization on exception.
- **Exposed Interfaces:** `AuthEngine.on_ignition_request()`, `process_frame()`, `tick()`, `get_state()`.
- **Testing Requirements:** Full 11-state FSM transition & fault-injection suite.

### 6.10 Session Management
- **Purpose:** Bind every authentication attempt and granted authorization to a unique, non-replayable session.
- **Responsibilities:** Create UUID `session_id`, track `created_at`, enforce maximum ignition wait timeout (`TBD` -> `DENIED`), enforce `AUTHORIZED` TTL (`TBD` -> `EXPIRED` if unused), reject duplicate/concurrent requests, and clean up ephemeral state.
- **Inputs:** Ignition request trigger, config timeouts.
- **Outputs:** `AuthSession(session_id, state, started_at, auth_granted_at, expires_at)`.
- **Dependencies:** Monotonic clock, Audit Logger.
- **Failure Conditions:** Clock skew, duplicate start trigger while session active.
- **Error Handling:** Duplicate triggers during active session are ignored/rejected; expired sessions cannot be replayed.
- **Exposed Interfaces:** `SessionManager.create()`, `is_verification_timed_out()`, `is_auth_expired()`, `close()`.
- **Testing Requirements:** Timeout boundary tests (`TEST-ACC-018`, `TEST-ACC-019`, `FR-023`).

### 6.11 Hardware Abstraction Layer (HAL)
- **Purpose:** Decouple Authorization Engine from physical ignition/interlock hardware and `forklift_running` status sensing.
- **Responsibilities:** Expose uniform `InterlockController` interface; read/debounce isolated `forklift_running` status; monitor controller heartbeat/health; send single-use `authorize_start(session_id, ttl)` commands where the **controller independently enforces expiry**; await acknowledgement within timeout; report communication loss; enforce safe default (new starts locked, running engine never stopped).
- **Inputs:** Authorization command, health poll.
- **Outputs:** `ControllerAck(accepted: bool, reason: str)`, `ControllerHealth(online: bool, fault_code: str)`.
- **Internal Operations:** Selects adapter via config: `SimulatorAdapter` (mandatory for Laptop Env A), `BenchAdapter` (RPi bench), or `ProductionAdapter` (OEM-approved isolated controller).
- **Dependencies:** Config, Monitoring.
- **Failure Conditions:** Serial/bus disconnect, ack timeout, controller internal fault.
- **Error Handling:** Returns unhealthy/nack -> Authorization Engine enters `ERROR` and blocks new starts.
- **Exposed Interfaces:** `InterlockPort.request_start(session_id, ttl_s)`, `check_health()`, `revoke(session_id)`.
- **Testing Requirements:** Simulator unit tests; mock controller timeout/disconnect tests (`TEST-ACC-016`).

### 6.12 Ignition Simulator
- **Purpose:** Provide a safe, software-only ignition and interlock simulation for Environment A (Laptop) and Environment B bench testing without vehicle wiring.
- **Responsibilities:** Simulate ignition key trigger (`START_REQUESTED`), display virtual interlock state (`LOCKED` / `AUTHORIZED` / `EXPIRED` / `ERROR`), simulate controller faults/timeouts, and log all simulator events.
- **Inputs:** User/test trigger, HAL commands.
- **Outputs:** Simulated ignition request, virtual relay state, acknowledgements.
- **Security/Safety:** Explicitly isolated from any real vehicle wiring.
- **Exposed Interfaces:** Implements `InterlockPort` + simulator control API/UI hooks.
- **Testing Requirements:** End-to-end Env A automated test harness (`TEST-ACC-001`–`TEST-ACC-022`).

### 6.13 Administrator Dashboard
- **Purpose:** Simple, local operational UI (Streamlit) for authorized administrators.
- **Responsibilities:** Display Overview (system state, camera, AI models, controller, battery/power, override switch state when Pi on, enrolled/active operator count), Operator Management (add, activate/deactivate, re-enroll, remove), Authentication History (filterable events & denial reasons), and System Diagnostics.
- **Inputs:** Admin credentials, UI actions, FastAPI responses.
- **Outputs:** Authenticated API calls to FastAPI backend.
- **Dependencies:** FastAPI local service.
- **Failure Conditions:** Backend unreachable, session expired.
- **Error Handling:** Displays clear offline/fault banner; never exposes bypass controls.
- **Security Considerations:** Requires admin login; no unauthenticated operator/template mutations; no cloud telemetry.
- **Testing Requirements:** UI/API integration tests for auth gating and CRUD flows.

### 6.14 Database and Persistence
- **Purpose:** Reliable, offline-first local storage in SQLite (WAL mode).
- **Responsibilities:** Connection pooling/locking, Repository pattern (`OperatorRepo`, `TemplateRepo`, `EventRepo`, `AdminRepo`), schema migrations, transactions, `PRAGMA integrity_check` on startup, corruption recovery, backup/export controls, access control.
- **Inputs:** Domain entities and query filters.
- **Outputs:** Validated records or `DatabaseFault`.
- **Failure Conditions:** Disk full, file locked, corrupted DB file.
- **Error Handling:** Raises `DatabaseFault` -> FSM enters `ERROR` (fail-closed).
- **Security Considerations:** Raw biometric images are NOT stored indefinitely by default; embeddings protected via OS permissions and optional SQLCipher/encryption at rest.
- **Testing Requirements:** Transaction rollback, power-cut WAL recovery (`TEST-ACC-017`), and corruption-handling tests (`TEST-ACC-015`).

### 6.15 Monitoring and Audit Logging
- **Purpose:** Provide complete traceability and health visibility without leaking secrets or raw biometrics.
- **Responsibilities:** Persist `AuthenticationEvents` (with `session_id`, `operator_id`, `result`, `reason_code`, scores, `software_version`, `model_version`) and `SystemEvents` (camera/model/controller/power/DB faults, admin actions, enrollment changes).
- **Inputs:** Structured events from all modules.
- **Outputs:** SQLite event rows + rotating local text logs.
- **Security Considerations:** Strictly redacts passwords, tokens, and raw biometric vectors/images from text logs.
- **Testing Requirements:** Verify every auth attempt and fault produces an auditable record.

---

## SECTION 7 — End-to-End Data Flow

### Workflow A: Authorized Operator

```mermaid
sequenceDiagram
    actor OP as Operator
    participant IGN as Ignition Input
    participant AUTH as Auth Engine & Session
    participant CAM as Camera Manager
    participant AI as CV/AI Pipeline
    participant MATCH as Operator Matcher
    participant LIVE as Liveness Detector
    participant HAL as HAL / Controller
    participant DB as SQLite / Audit

    OP->>IGN: Triggers normal ignition
    IGN->>AUTH: START_REQUESTED (verified forklift_running == NOT_RUNNING)
    AUTH->>AUTH: Create fresh session_id & start max wait timer
    AUTH->>CAM: Activate & capture frame
    CAM-->>AUTH: FramePacket (frame_id)
    AUTH->>AI: 1. Detect face (YuNet) & 2. Track face (assign track_id)
    AUTH->>AI: 3. Quality check & 4. Align face (same track_id)
    AI-->>AUTH: 1 valid tracked face + AlignedFace (track_id, frame_id)
    AUTH->>AI: 5. Generate embedding (SFace) on tracked face
    AI-->>AUTH: ProbeEmbedding (track_id, frame_id)
    AUTH->>MATCH: Compare against ALL enrolled templates
    MATCH-->>AUTH: Best match >= tau, margin >= delta, status == Active
    AUTH->>LIVE: 6. Evaluate liveness on SAME track_id & corresponding frames
    LIVE-->>AUTH: is_live == true (track_id, frame_ids)
    AUTH->>AUTH: 7. Evidence validation & 8. Verify all 13 conditions + controller health OK
    AUTH->>HAL: authorize_start(session_id, ttl) [single-use]
    HAL-->>AUTH: Ack (AUTHORIZED; controller independently enforces ttl)
    AUTH->>DB: Log AuthenticationEvent (AUTHORIZED)
```

### Workflow B: Unknown Operator

```mermaid
sequenceDiagram
    actor OP as Unknown Person
    participant AUTH as Auth Engine
    participant AI as CV/AI Pipeline
    participant MATCH as Operator Matcher
    participant DB as SQLite / Audit

    OP->>AUTH: Triggers ignition -> CAPTURING -> DETECTING -> QUALITY_CHECK
    AUTH->>AI: Generate ProbeEmbedding
    AI-->>AUTH: ProbeEmbedding
    AUTH->>MATCH: Compare against ALL enrolled templates
    MATCH-->>AUTH: Best score < tau_sim (or margin < delta) -> UNKNOWN_OPERATOR
    AUTH->>AUTH: Transition to DENIED (no HAL start command)
    AUTH->>DB: Log AuthenticationEvent (DENIED, UNKNOWN_OPERATOR)
```

### Workflow C: Inactive Operator

```mermaid
sequenceDiagram
    actor OP as Deactivated Operator
    participant AUTH as Auth Engine
    participant MATCH as Operator Matcher
    participant DB as SQLite / Audit

    OP->>AUTH: Triggers ignition -> Valid face & embedding
    AUTH->>MATCH: Compare against ALL enrolled templates (Active + Inactive)
    MATCH-->>AUTH: Strong biometric match (OP-0002), status == Inactive
    AUTH->>AUTH: Transition to DENIED (OPERATOR_INACTIVE)
    AUTH->>DB: Log AuthenticationEvent (DENIED, OPERATOR_INACTIVE, OP-0002)
```

### Workflow D: Spoofing Attempt

```mermaid
sequenceDiagram
    actor ATT as Attacker (Photo/Phone/Video)
    participant AUTH as Auth Engine
    participant MATCH as Operator Matcher
    participant LIVE as Liveness Detector
    participant DB as SQLite / Audit

    ATT->>AUTH: Presents photo/screen at ignition (tracked as track_id)
    AUTH->>MATCH: Evaluates identity on track_id
    MATCH-->>AUTH: Candidate match (or unknown)
    AUTH->>LIVE: Evaluate liveness on SAME track_id & corresponding frames
    LIVE-->>AUTH: is_live == false (LIVENESS_FAILED)
    AUTH->>AUTH: Transition to DENIED (no HAL start command)
    AUTH->>DB: Log AuthenticationEvent (DENIED, LIVENESS_FAILED)
```

### Workflow E: Poor Image Quality

```mermaid
sequenceDiagram
    actor OP as Operator
    participant AUTH as Auth Engine
    participant CAM as Camera Manager
    participant VAL as Frame Validator
    participant DB as SQLite / Audit

    OP->>AUTH: Triggers ignition
    loop Within maximum ignition wait (TBD)
        AUTH->>CAM: Read frame
        CAM-->>AUTH: FramePacket
        AUTH->>VAL: Check blur, exposure, size, pose
        VAL-->>AUTH: Failed (POOR_QUALITY)
    end
    AUTH->>AUTH: Max wait reached -> Transition to DENIED
    AUTH->>DB: Log AuthenticationEvent (DENIED, POOR_QUALITY / VERIFICATION_TIMEOUT)
```

### Workflow F: Multiple Faces

```mermaid
sequenceDiagram
    actor OP as Operator + Bystander
    participant AUTH as Auth Engine
    participant DET as Face Detector
    participant VAL as Frame Validator
    participant DB as SQLite / Audit

    OP->>AUTH: Triggers ignition
    AUTH->>DET: Detect & track faces
    DET-->>AUTH: 2 faces detected
    AUTH->>VAL: Validate face count == 1
    VAL-->>AUTH: Rejected (MULTIPLE_FACES) - invalidate session evidence, never pick one
    AUTH->>AUTH: Transition to DENIED per approved multi-face policy
    AUTH->>DB: Log AuthenticationEvent (DENIED, MULTIPLE_FACES)
```

### Workflow G: Camera Failure

```mermaid
sequenceDiagram
    participant CAM as Camera Manager
    participant AUTH as Auth Engine
    participant HAL as Hardware Abstraction Layer
    participant DB as SQLite / Audit

    CAM->>AUTH: Camera disconnected / frame read fault
    AUTH->>AUTH: Transition to ERROR (fail-closed)
    AUTH->>DB: Log SystemEvent (CAMERA_DISCONNECTED)
    Note over AUTH,HAL: All new start requests blocked until camera recovers; running forklift never stopped
```

### Workflow H: Controller Failure

```mermaid
sequenceDiagram
    participant AUTH as Auth Engine
    participant HAL as Hardware Abstraction Layer
    participant CTRL as Interlock Controller
    participant DB as SQLite / Audit

    AUTH->>HAL: authorize_start(session_id, ttl)
    HAL->>CTRL: Send command
    CTRL--xHAL: Timeout / Nack / Comm loss
    HAL-->>AUTH: ControllerFault
    AUTH->>AUTH: Transition to ERROR (deny new start)
    AUTH->>DB: Log SystemEvent (CONTROLLER_FAULT) & AuthenticationEvent (ERROR)
```

### Workflow I: Expired Authorization

```mermaid
sequenceDiagram
    actor OP as Operator
    participant AUTH as Auth Engine
    participant HAL as Hardware Abstraction Layer
    participant DB as SQLite / Audit

    AUTH->>HAL: authorize_start(session_id, ttl)
    HAL-->>AUTH: Ack (AUTHORIZED; controller starts independent ttl timer)
    OP--xHAL: Does not crank/start within TTL (even if RPi crashes/disconnects)
    Note over HAL: Controller independently expires unused authorization & rejects late crank
    AUTH->>AUTH: Application TTL elapsed -> Transition to EXPIRED
    AUTH->>HAL: Revoke / invalidate session_id
    AUTH->>DB: Log AuthenticationEvent (EXPIRED)
    Note over OP,HAL: Late start attempt is rejected; requires fresh ignition request
```

### Workflow J: Supervisor Emergency Override

```mermaid
sequenceDiagram
    actor SUP as Supervisor (Key Holder)
    participant KEY as Physical Key Switch (Parallel to Controller Only)
    participant CTRL as Approved Interlock Controller
    participant OEM as OEM Safety Interlocks (Remain in Circuit)
    participant APP as ForkliftGuard (If Powered On)
    participant LOG as Paper Logbook / Electronic Audit

    Note over SUP,APP: Face system has failed or Raspberry Pi is off
    SUP->>KEY: Inserts & turns supervisor key (parallel start-permission path)
    Note over KEY,CTRL: Bypasses ONLY controller start-permission gate (does NOT bypass OEM safety)
    KEY->>OEM: Parallel start-permission signal -> passes through OEM safety circuit
    OEM-->>SUP: Forklift permitted to start ONLY if OEM seat/belt/e-stop/neutral pass
    opt ForkliftGuard is powered on and senses override line
        KEY-->>APP: Override active signal
        APP->>LOG: Electronic SystemEvent (OVERRIDE_USED)
    end
    SUP->>LOG: Mandatory record: Time, Person, Reason (on paper if system down)
```

*(Note: The supervisor emergency override sits strictly in parallel with the approved controller only and never bypasses, replaces, short-circuits, or removes any OEM safety interlock. Exact electrical implementation, authority, and behavior remain provisional and subject to qualified electrical engineering and OEM approval.)*

---

## SECTION 8 — Authorization State Machine

```mermaid
stateDiagram-v2
    [*] --> IDLE : Boot & Health OK
    IDLE --> START_REQUESTED : Ignition Request
    IDLE --> ERROR : Health Fault

    START_REQUESTED --> CAPTURING : Session Created & Cam Ready
    START_REQUESTED --> DENIED : Verification Timeout
    START_REQUESTED --> ERROR : Cam/DB/Controller Fault

    CAPTURING --> DETECTING : Frame Acquired
    CAPTURING --> DENIED : Verification Timeout
    CAPTURING --> ERROR : Cam Disconnect / Read Fault

    DETECTING --> QUALITY_CHECK : 1 Face Detected & Tracked
    DETECTING --> CAPTURING : 0 Faces / Track Lost (Invalidate Evidence & Retry)
    DETECTING --> DENIED : Multiple Faces / Verification Timeout
    DETECTING --> ERROR : Detector Fault

    QUALITY_CHECK --> RECOGNIZING : Quality Passed (Same track_id)
    QUALITY_CHECK --> CAPTURING : Poor Quality / Track Changed (Invalidate & Retry)
    QUALITY_CHECK --> DENIED : Verification Timeout

    RECOGNIZING --> LIVENESS_CHECK : K-of-N Active Match (Same track_id)
    RECOGNIZING --> CAPTURING : Need More Frames / Track Lost (Invalidate & Retry)
    RECOGNIZING --> DENIED : Unknown / Ambiguous / Inactive / Timeout
    RECOGNIZING --> ERROR : Recognizer Fault

    LIVENESS_CHECK --> AUTHORIZED : Live (Same track_id & frames) + All 13 Checks + Controller OK
    LIVENESS_CHECK --> DENIED : Spoof Detected / Track Mismatch / Timeout
    LIVENESS_CHECK --> ERROR : Liveness Fault

    AUTHORIZED --> IDLE : Consumed (forklift_running == RUNNING)
    AUTHORIZED --> EXPIRED : Unused Auth TTL Elapsed (App & Controller)
    AUTHORIZED --> ERROR : Controller Fault (Pre-Start Only)

    DENIED --> IDLE : Cooldown Complete
    DENIED --> ERROR : Critical Fault

    EXPIRED --> IDLE : Session Cleaned Up
    EXPIRED --> ERROR : Critical Fault

    ERROR --> IDLE : Fault Cleared & Health OK
```

### State Rules & Distinctions
- **`DENIED` vs. `EXPIRED`:** `DENIED` is used whenever verification fails (unknown face, inactive operator, spoof, poor quality, multiple faces) **or** the bounded verification time (maximum ignition wait `TBD`) is exceeded. `EXPIRED` is reserved **exclusively** for an `AUTHORIZED` grant that was not consumed before its validity TTL ended.
- **Fail-Closed:** `ERROR` never transitions to `AUTHORIZED`.
- **Session Binding:** Authorization is valid only for its associated `session_id`.
- **Running Forklift Invariant:** Once the forklift is running, no state transition in ForkliftGuard may cut power or stop the vehicle if camera/recognition status later changes.

### 8.1 Isolated `forklift_running` Vehicle-Status State Model

In addition to the authentication FSM, ForkliftGuard maintains a dedicated vehicle-running state driven by the electrically isolated `forklift_running` input:

| Vehicle State | Meaning | Behavior & Constraints |
|---|---|---|
| `NOT_RUNNING` | Isolated `forklift_running` signal confirms forklift is off/stopped (debounced). | Pre-start verification sessions (`START_REQUESTED`) are permitted. |
| `START_AUTHORIZATION_PENDING` | Verification session is actively evaluating operator identity & liveness. | New concurrent verification requests rejected; no start permission issued yet. |
| `START_AUTHORIZED` | Controller holds a single-use, bounded-TTL start permission. | Awaits crank/start consumption; controller independently enforces expiry if unused. |
| `RUNNING` | Isolated `forklift_running` confirms forklift has started/is operating. | Authorization is consumed and never revoked; **new verification sessions and duplicate start authorizations are prevented**; Pi/app/camera/DB failures MUST NEVER stop the forklift. |
| `RUNNING_STATE_UNKNOWN` | `forklift_running` signal is invalid, disconnected, oscillating, or unconfirmed (e.g., mid-debounce or sensor fault). | **Fail-closed for new starts:** do NOT issue new authorization, do NOT assume the forklift is stopped, do NOT send a shutdown command, and NEVER interrupt an already-running forklift. |

- **Signal Validation & Debounce:** Raw `forklift_running` transitions MUST be hardware/software debounced (`TBD` ms) and plausibility-checked against controller state to prevent transient noise from triggering false consumption or false locks.
- **Recovery After Restart:** On application or Raspberry Pi reboot, the system reads `forklift_running` first; if `RUNNING` or `RUNNING_STATE_UNKNOWN`, it remains blocked from issuing any new start authorization, while if `NOT_RUNNING`, it enters `IDLE` cleanly without reusing any prior session. *(Exact electrical signal details remain subject to professional engineering and OEM approval.)*

---

## SECTION 9 — AI/ML Architecture

### 9.1 Pipeline Overview (Mandatory 8-Step Sequence)
1. **Face Detection:** Detect face(s) and 5-point landmarks (`YuNet` initial baseline).
2. **Face Tracking & Track Identification:** Associate detections across frames under a continuous `track_id`. If the tracked face changes, restart verification; if the face is lost beyond configured tracking tolerance (`TBD`), invalidate current verification evidence and restart; if multiple faces appear, reject the current verification session per the approved multi-face policy.
3. **Frame Quality Assessment:** Gate blur, exposure, size, and pose on the tracked face.
4. **Face Alignment & Preprocessing:** Affine-align the tracked face crop using its 5 landmarks.
5. **Face Recognition:** Extract embedding (`SFace` initial baseline) and compare against **ALL enrolled operators** (`Active` and `Inactive`), then check `Active` status.
6. **Liveness Evaluation:** Run anti-spoofing on the **same `track_id` and corresponding frame sequence** from the same verification session (never recognize one person and approve liveness on another).
7. **Evidence Validation:** Confirm both recognition and liveness evidence belong to the current `session_id` and `track_id` (zero reuse from previous sessions).
8. **Deterministic Authorization Decision:** Pass validated evidence to the Authorization Engine (`AUTHORIZED` only if both recognition and liveness pass alongside all other mandatory checks).

### 9.2 Model Selection

| Function | Initial Candidate | Alternative Candidates to Benchmark | Status |
|---|---|---|---|
| **Face Detection** | YuNet | SCRFD, BlazeFace | Initial candidate — requires RPi 5 benchmarking |
| **Face Recognition** | SFace | ArcFace (MobileFaceNet / ResNet), GhostFaceNet | Initial candidate — requires RPi 5 benchmarking |
| **Face Alignment** | OpenCV 5-pt affine warp | Same | Standard utility |
| **Similarity** | NumPy cosine similarity | Same | Standard metric |
| **Liveness Detection** | Dedicated anti-spoofing model | Silent-Face-Anti-Spoofing / MiniFASNet / FeatherNet | **TBD** — requires evaluation & physical spoof testing |

### 9.3 Model Lifecycle
1. **Acquisition & Licensing:** Document and verify open-source/commercial licenses before Phase 9.
2. **Integrity Verification:** Verify SHA-256 checksums of all ONNX/model files on startup.
3. **Versioning:** Tag every `FaceTemplate` and `AuthenticationEvent` with `model_version` and `preprocessing_version`.
4. **Loading & Warm-Up:** Pre-load models at boot and run a dummy inference warm-up so first ignition request has no cold-start penalty.
5. **Failure Detection & Rollback:** Missing/corrupt models or inference exceptions trigger `ERROR` (fail-closed); model updates require re-enrollment or versioned migration with rollback capability.

### 9.4 Calibration & Metrics
Thresholds ($\tau_{sim}$, $\Delta_{margin}$, liveness threshold, $K$-of-$N$) MUST be calibrated using genuine and impostor distributions and reported separately for:
- **False Acceptance Rate (FAR)** — `TBD — requires validation`
- **False Rejection Rate (FRR)** — `TBD — requires validation`
- **Genuine Acceptance Rate (GAR)** — `TBD — requires validation`
- **Liveness Attack Acceptance (APCER / BPCER)** — `TBD — requires validation`
- **Processing Latency** — `TBD — requires validation`

*Note: Results from a small starting set (such as 4 operators) CANNOT establish production-grade biometric security. Validation MUST include an extended impostor/spoof dataset and benchmarking at the largest expected operator count (`TBD`).*

---

## SECTION 10 — Database Architecture

### 10.1 Entity-Relationship Diagram

```mermaid
erDiagram
    OPERATORS ||--o{ FACE_TEMPLATES : "has"
    OPERATORS ||--o{ AUTHENTICATION_EVENTS : "referenced_by"
    ADMIN_USERS ||--o{ SYSTEM_EVENTS : "triggers_admin_audit"

    OPERATORS {
        TEXT operator_id PK "Permanent, never reused"
        TEXT display_name
        TEXT status "Pending | Active | Inactive | Removed"
        INTEGER consent_recorded "Mandatory 1 before enrollment"
        TEXT created_at
        TEXT updated_at
        TEXT enrolled_at
    }

    FACE_TEMPLATES {
        TEXT template_id PK
        TEXT operator_id FK
        BLOB embedding "Sensitive biometric vector"
        TEXT model_version
        TEXT preprocessing_version
        TEXT created_at
    }

    AUTHENTICATION_EVENTS {
        TEXT event_id PK
        TEXT session_id
        TEXT timestamp
        TEXT operator_id "Nullable if unknown"
        TEXT result "AUTHORIZED | DENIED | ERROR | EXPIRED"
        TEXT reason_code
        REAL similarity_score
        TEXT liveness_result
        TEXT track_id "Session-bound face track ID"
        TEXT software_version
    }

    SYSTEM_EVENTS {
        TEXT event_id PK
        TEXT timestamp
        TEXT component
        TEXT severity "INFO | WARNING | ERROR | CRITICAL"
        TEXT event_code
        TEXT details
    }

    ADMIN_USERS {
        TEXT admin_id PK
        TEXT username UK
        TEXT password_hash "Argon2/bcrypt"
        TEXT role
        TEXT created_at
    }

    SCHEMA_MIGRATIONS {
        INTEGER version PK
        TEXT applied_at
    }
```

> [!NOTE]
> **Schema Alignment (`MED-001`):** `OPERATORS.consent_recorded` (`1` mandatory before enrollment capture), `AUTHENTICATION_EVENTS.track_id` (records the session-bound face track identifier per `SAFETY-007`), and `SCHEMA_MIGRATIONS` (tracks versioned SQLite upgrades) match the normative SQLite schema in `docs/TECHNICAL_SPECIFICATION.md` Section 9.

### 10.2 Storage, Retention, and Protection
- **Engine:** SQLite 3 in **WAL mode** (`PRAGMA journal_mode=WAL;`) with `PRAGMA synchronous=FULL;` (applied per SQLite connection for crash-safe durability), `PRAGMA foreign_keys=ON;`, and startup `PRAGMA integrity_check;`.
- **Permanent IDs:** `Operators.operator_id` is permanent and never reused. On removal, `status` becomes `Removed` and all associated `FaceTemplates` rows are permanently deleted.
- **Biometric Protection:** Embeddings are sensitive biometric data. Options include OS-level strict permissions (`0600` owned by service user), SQLCipher full-DB encryption, or application-level AES-GCM encryption of `embedding` blobs with a locally protected key.
- **Raw Images:** Raw enrollment/authentication frames are NOT stored indefinitely by default; ephemeral buffers are discarded immediately after feature extraction.
- **Backups:** Encrypted offline backups of the SQLite database; never committed to Git.

---

## SECTION 11 — API Architecture

All endpoints are **proposed local interfaces** served by FastAPI (`127.0.0.1` / local maintenance interface) and **do not** allow dashboard users to bypass the Authorization Engine. Admin endpoints require authenticated session/JWT (`Argon2`/`bcrypt` verified).

| Group | Method & Path | Purpose | Auth | Request / Response Summary |
|---|---|---|---|---|
| **Health** | `GET /api/health` | Liveness probe for service & DB | Local/Internal | `200 {status, db_ok, version}` or `503` |
| **Health** | `GET /api/system/status` | Full subsystem status (cam, AI, HAL, power, FSM) | Admin | `200 {fsm_state, camera, models, controller, battery, override}` |
| **Operators** | `GET /api/operators` | List all enrolled operators (unbounded) | Admin | `200 [OperatorSummary]` |
| **Operators** | `POST /api/operators` | Create operator profile (assigns permanent ID) | Admin | Req `{display_name, consent_ack}` -> `201 {operator_id, status}` |
| **Operators** | `GET /api/operators/{operator_id}` | Get operator details & enrollment status | Admin | `200 {operator, template_count}` / `404` |
| **Operators** | `PATCH /api/operators/{operator_id}` | Activate, deactivate, reactivate, or rename | Admin | Req `{status?, display_name?}` -> `200 {operator}` |
| **Operators** | `DELETE /api/operators/{operator_id}` | Remove operator & purge `FaceTemplates` | Admin | `200 {deleted_templates, status: "Removed"}` |
| **Enrollment** | `POST /api/enrollment/start` | Start guided capture session for `operator_id` | Admin | Req `{operator_id}` -> `201 {enrollment_session_id}` |
| **Enrollment** | `POST /api/enrollment/{session_id}/capture` | Capture & quality-check next face sample | Admin | `200 {accepted, quality_metrics, samples_collected}` |
| **Enrollment** | `POST /api/enrollment/{session_id}/complete` | Finalize templates & mark enrolled | Admin | `200 {operator_id, enrolled_at}` / `400` |
| **Auth** | `POST /api/authentication/start` | **Dev / Bench-Test Only:** Trigger simulated/manual auth session | Admin/Sim (**DISABLED in Vehicle/Prod**) | `202 {session_id, state}` in Dev/Bench; **omitted / `403`/`404` in Vehicle builds** |
| **Auth** | `GET /api/authentication/{session_id}` | Poll authentication session state & result | Admin/Sim | `200 {session_id, state, result, reason_code}` |
| **Auth** | `POST /api/authentication/{session_id}/cancel` | Cancel active authentication session | Admin/Sim | `200 {session_id, state: "DENIED"}` |
| **Events** | `GET /api/events` | Query `AuthenticationEvents` & `SystemEvents` | Admin | Query `{type, from, to, operator_id, limit, offset}` -> `200` |
| **Events** | `GET /api/events/{event_id}` | Inspect single event record | Admin | `200 {event}` / `404` |
| **Diagnostics** | `GET /api/diagnostics` | Detailed hardware, model checksums, DB integrity, logs | Admin | `200 {camera, models, db_integrity, hal, power}` |

### 11.1 Build Profile Restriction on `POST /api/authentication/start`
- **Laptop Development Build:** `POST /api/authentication/start` is enabled for developer testing with the Software Ignition Simulator.
- **Hardware-Bench / Test Build:** `POST /api/authentication/start` may be enabled only when explicitly compiled/configured for approved bench testing.
- **Vehicle / Production Build:** `POST /api/authentication/start` MUST be **disabled/omitted** at router registration so ordinary dashboard or API calls cannot initiate vehicle authentication. Vehicle authentication MUST originate exclusively from the approved isolated ignition/start-request hardware interface. Environment configuration MUST NOT provide an accidental production bypass to re-enable this route. Internal authentication services remain active for hardware-triggered sessions.

---

## SECTION 12 — Hardware Architecture

### 12.1 Raspberry Pi 5 (Target Edge Compute)
- **CPU:** Quad-core ARM Cortex-A76 (64-bit).
- **RAM:** 4 GB or 8 GB LPDDR4X (final tier confirmed via Phase 9 benchmarking).
- **Storage:** High-endurance industrial microSD or NVMe SSD (via PCIe HAT) to withstand continuous SQLite WAL writes and sudden power cycles.
- **Cooling:** Active PWM cooler / heavy-duty heatsink inside a dust-resistant, vibration-damped industrial enclosure to prevent thermal throttling.
- **Operating System:** Raspberry Pi OS 64-bit (Debian ARM64 Lite).
- **Camera & USB Connectivity:** Supports MIPI CSI-2 camera modules and USB 3.0/2.0 UVC cameras; final interface chosen after Phase 9 benchmarking.
- **Performance Constraints:** No discrete NPU on base RPi 5; all CV/AI inference runs on ARM64 CPU (NEON), making lightweight models and warm-up essential.

### 12.2 Camera Subsystem
- **Compatibility:** Must operate reliably with V4L2 / OpenCV or `libcamera`/`Picamera2` on ARM64. *No specific camera model is assumed before testing.*
- **Mounting & FOV:** Cabin mounting location (`OQ-01`) must frame the seated operator's face without obstructing operator sightlines or mast visibility.
- **Environmental Factors:** Must handle warehouse/outdoor lighting extremes, backlighting/glare, operator head movement, safety glasses, and helmets/PPE.

### 12.3 Power Architecture
- **Main Source & Regulated Conversion:** Draws power from the forklift electrical bus (when running) through an automotive/industrial-grade isolated DC-DC converter with surge, load-dump, over-voltage, and reverse-polarity protection.
- **Backup Battery & Protected Charging:** Keeps the Raspberry Pi 5 powered via a dedicated **backup battery** that recharges while the forklift runs, using a protected battery charger/BMS.
- **Low-Voltage Monitoring & Graceful Safe Shutdown:** Hardware voltage/fuel-gauge sensing triggers a low-battery warning and initiates a controlled OS/SQLite graceful shutdown before critical depletion.
- **Automatic Restart After Safe Shutdown:** Power-management hardware MUST be capable of **automatically restarting the Raspberry Pi after a safe shutdown** once stable power is available again. This restart mechanism MUST NOT depend solely on the crashed Raspberry Pi application.
- **Graceful Shutdown vs. Power Loss vs. Automatic Restart:**
  - *Graceful Shutdown:* Controlled OS halt + SQLite checkpoint before battery depletion.
  - *Sudden Power Loss:* Uncontrolled loss of supply; SQLite WAL protects committed transactions, and hardware interlock remains locked for new starts.
  - *Automatic Restart:* Power-management hardware re-applies/pulses boot power when stable supply returns; on reboot, `systemd` initializes the app, runs `PRAGMA integrity_check`, reads `forklift_running`, **never issues or reuses any prior start authorization**, and requires a fresh valid start request.
- **Off-State:** **If the system is off, no normal start authorization is granted.**

### 12.4 Controller, Override, and Electrical Separation
```
                       +--> [Approved Interlock Controller (Start Permission Only)] --+
[RPi 5 Application] ---|    (Independently enforces auth expiry; isolated bus)        |--> [OEM Safety Interlocks] --> [OEM Ignition/Starter]
[Supervisor Key Switch]+--> [Parallel Emergency Override Path (Skips Face Only)] -----+    (Seat, Belt, E-Stop, Neutral remain in circuit)

[Vehicle Status] ------(Isolated Interface: forklift_running)---> [RPi 5 Application]
```
- **Controller Role (Start Permission Only):** The approved controller **only grants or denies a new start permission**. It MUST NEVER act as a running-engine shutdown mechanism. Loss of RPi communication, RPi/app crash, auth timeout, authorization expiry, camera failure, DB failure, or AI model failure MUST NEVER interrupt an already-running forklift.
- **Pre-Start vs. Consumption vs. Running:**
  - *Pre-Start Authorization:* Controller holds a single-use, session-bound permission for the RPi-requested validity period (`TBD`), **independently enforcing expiry** even if the RPi crashes or loses power/comm.
  - *Authorization Consumption:* Detected via `forklift_running` transitioning to `RUNNING` (and/or crank completion); once consumed, the system MUST NOT revoke it.
  - *Running Operation:* While `forklift_running == RUNNING`, new verification sessions and duplicate start authorizations are prevented.
- **Supervisor Emergency Override (Parallel Only):** The physical supervisor key switch sits **strictly in parallel with the approved controller only**. It MUST NOT bypass, replace, short-circuit, or remove any OEM safety interlock; all OEM safety interlocks remain in the vehicle safety circuit. Exact electrical implementation, authority, and behavior remain subject to OEM approval and qualified industrial electrical engineering review.
- **Prohibition & No Pin-Level Wiring:** Raspberry Pi GPIO pins MUST NEVER directly switch a forklift starter solenoid, fuel valve, traction contactor, or high-current ignition circuit. No pin-level vehicle modification instructions are provided; all production integration requires qualified industrial/vehicle electrical engineers and OEM approval. *(Electric forklifts may not use conventional starter-motor architecture and are tracked as a separate open design question.)*

---

## SECTION 13 — Hardware Abstraction and Integration Architecture

```mermaid
flowchart LR
    AUTH["Authorization Engine"] -->|"InterlockPort.request_start(session_id, ttl)"| HAL["Hardware Abstraction Layer (HAL)"]
    HAL -->|"Env A: Laptop"| SIM1["Laptop Software Ignition Simulator"]
    HAL -->|"Env B: RPi Dev"| SIM2["RPi Software Simulator"]
    HAL -->|"Env B: Bench"| BENCH["Approved Hardware-Bench Controller"]
    HAL -->|"Env B: Vehicle"| PROD["Approved Production Interlock Controller"]
```

**Diagram Explanation:**  
The Authorization Engine depends **only** on the abstract `InterlockPort` contract. Hardware-specific protocols, serial framing, or simulator state never leak into AI or authorization modules. Passing the software simulator tests proves software logic correctness only; it does **not** prove production electrical safety.

### Controller Interface Contract
- `request_start(session_id: str, ttl_seconds: int) -> ControllerAck` *(single-use, session-bound; controller independently enforces `ttl_seconds`)*
- `read_forklift_running() -> ForkliftRunningState` *(`NOT_RUNNING` | `RUNNING` | `RUNNING_STATE_UNKNOWN`)*
- `check_health() -> ControllerHealth`
- `revoke(session_id: str) -> bool` *(pre-start only; never revokes after `RUNNING`)*
- **Application-Side vs. Controller-Side Expiry:** The application tracks session TTL for UI/FSM state (`EXPIRED`) and audit logging, while the controller **independently enforces** the hardware start-permission expiry without relying on continuous RPi operation.
- **Timeout & Fault Behavior:** Unacknowledged commands, timeouts, or heartbeat loss immediately return `ControllerFault`, forcing the Authorization Engine to `ERROR` (fail-closed for new starts only; never stops a running forklift).

---

## SECTION 14 — Security Architecture

### 14.1 Core Security Controls
- **Admin Authentication & RBAC:** Local admin accounts with Argon2/bcrypt password hashing, rate-limited login, and session expiry. Ordinary dashboard views cannot bypass the Authorization Engine.
- **Biometric Data Protection:** Embeddings stored locally with strict OS permissions (`0600`) and encryption-at-rest options; raw images discarded after processing.
- **Secrets & Config:** Credentials and keys stored outside Git (`.gitignore` + environment/protected config).
- **Model & Log Integrity:** SHA-256 verification of model files on boot; append-only audit logging; strict input validation on all FastAPI schemas.
- **OS Hardening (Env B):** Disable unused services/ports, firewall local dashboard/API, non-root service user, read-only/protected model directory.

### 14.2 Threat Model

| Threat | Impact | Mitigation |
|---|---|---|
| **Printed Photo Attack** | Unauthorized start | Dedicated anti-spoofing liveness model (`TEST-ACC-010`). |
| **Phone Display Attack** | Unauthorized start | Dedicated anti-spoofing model evaluating screen/moiré/glare (`TEST-ACC-011`). |
| **Video Replay Attack** | Unauthorized start | Multi-frame temporal + texture liveness analysis (`TEST-ACC-012`). |
| **Unauthorized Enrollment** | Rogue operator added | Admin authentication required; consent & audit event logged. |
| **Operator Account Manipulation** | Deactivated operator starts forklift | Admin-only RBAC; `OPERATOR_INACTIVE` enforced after all-enrolled match. |
| **Database Tampering** | Forged templates or logs | OS file permissions, encryption at rest, startup integrity check. |
| **Model Replacement** | Weakened/backdoored model | SHA-256 checksum verification before model load (`TEST-ACC-014`). |
| **Stale Authorization Reuse** | Replay of old start grant | Fresh `session_id`, short TTL -> `EXPIRED`, controller anti-replay (`TEST-ACC-018`, `TEST-ACC-019`). |
| **Controller Comm Attack** | Spoofed start pulse | Isolated physical bus, session-bound tokens, heartbeat monitoring. |
| **Physical Tampering** | Direct wiring bypass | Tamper-resistant enclosure, OEM-reviewed interlock, key-custody governance. |
| **Administrator Compromise** | Full system control | Strong password policy, forced default-credential change, audit trail. |

---

## SECTION 15 — Safety Architecture

### 15.1 Distinction of Domains
- **Application Security:** Protects software, APIs, and biometric data from unauthorized access or tampering.
- **Functional Safety:** Ensures ForkliftGuard's start-authorization logic fails safely (fail-closed on new starts, non-intrusive when running) under hardware or software faults.
- **OEM Vehicle Safety Systems:** Manufacturer-engineered systems (seat switch, seatbelt interlock, neutral-start, emergency stop, braking) that remain **100% intact and authoritative**.

### 15.2 Mandatory Safety Invariants
1. No new normal start authorization without **all** mandatory checks passing (including `forklift_running == NOT_RUNNING`).
2. Unknown operators are denied.
3. Inactive operators are denied (`OPERATOR_INACTIVE`).
4. Liveness failures are denied; recognition and liveness MUST evaluate the same tracked face and corresponding frames.
5. Camera, model, database, power, `RUNNING_STATE_UNKNOWN`, or controller failures do not grant new start authorization.
6. Raspberry Pi GPIO MUST NEVER directly control high-current vehicle circuits.
7. Existing OEM safety systems MUST remain intact in the vehicle safety circuit.
8. ForkliftGuard MUST NOT abruptly stop a running or moving forklift due to a post-start recognition failure, RPi/app crash, comm loss, auth expiry, or driver change (`Proposed, to be confirmed` limitation in v1.0).
9. Authorization MUST be single-use, fresh, session-bound, and short-lived, with expiry **independently enforced by the controller**.
10. A supervisor emergency override MUST sit in parallel with the controller only and MUST NOT defeat mandatory OEM safety controls.
11. Production hardware integration requires qualified engineering review, formal hazard analysis, and OEM/safety authority approvals.

*Note: ForkliftGuard does NOT claim any Safety Integrity Level (SIL) or Performance Level (PL) certification; formal safety classification requires an independent safety assessment.*

### 15.3 Fault, Power, Watchdog & Override Governance
- **Loss of Power / Safe Shutdown:** Low-battery warning triggers clean shutdown; when off, normal starts are blocked.
- **Watchdog & Recovery:** `systemd` restarts crashed services automatically into `IDLE` (never auto-authorizing on boot).
- **Emergency Override Governance:** Supervisor physical key switch skips **only** the face check when the face system fails (including when Pi is off) and requires logging time, person, and reason (on paper if system is down).

---

## SECTION 16 — Environment A: Laptop Architecture

```mermaid
flowchart TB
    subgraph LAPTOP["Laptop Development Environment (Env A)"]
        WEBCAM["Built-in / USB Webcam"] --> PY["Python Application (FastAPI + CV/AI + Auth FSM)"]
        PY --> MODELS["Local ONNX/OpenCV Models (YuNet, SFace, Liveness)"]
        PY --> SQLITE["Local SQLite DB (WAL)"]
        PY --> SIM["Software Ignition Simulator"]
        UI["Streamlit Admin Dashboard"] <-->|"localhost HTTP"| PY
        TEST["pytest Automated Suite"] --> PY
    end
```

**Explanation:** Developers run the entire vision, enrollment, matching, liveness, FSM, database, dashboard, and simulator stack on a standard laptop with zero physical vehicle wiring.

---

## SECTION 17 — Environment B: Raspberry Pi 5 Architecture

```mermaid
flowchart TB
    subgraph RPI["Raspberry Pi 5 Target Environment (Env B)"]
        CAM["CSI / USB UVC Camera"] --> SVC["systemd Service: ForkliftGuard App"]
        SVC --> RT["Local Inference Runtime (ONNX Runtime / OpenCV DNN)"]
        SVC --> DB["SQLite DB (Industrial Storage, WAL)"]
        SVC --> MON["Health Monitor & Watchdog"]
        SVC --> HAL["HAL Production Adapter"]
        ADMIN_UI["Local Admin Dashboard (Maintenance Access)"] <--> SVC
        BATT["Backup Battery + Protected Charger + Auto-Restart Power Mgmt"] -->|"Power, Low-Batt & Auto-Restart"| SVC
        RUN["Isolated forklift_running Input"] -->|"Vehicle Status"| SVC
    end
    HAL -->|"Isolated Bus (Start Permission + Independent TTL)"| CTRL["Approved Interlock Controller (Start Only)"]
    KEY["Supervisor Key Switch (Parallel to Controller Only)"] -->|"Parallel Start Path (Skips Face Only)"| OEM["OEM Safety Interlocks (Seat, Belt, E-Stop, Neutral) & Ignition"]
    CTRL -->|"Start Permission Path"| OEM
```

**Explanation:** On Raspberry Pi 5, ForkliftGuard runs headlessly under `systemd` with automatic startup and crash recovery, paired with power-management hardware capable of restarting the Pi after a safe shutdown when stable power returns (never reusing any prior start authorization). In vehicle builds, `POST /api/authentication/start` is disabled so authentication originates solely from the isolated hardware ignition-request interface. Final selection between **ONNX Runtime** and **OpenCV DNN**, CPU/RAM ceilings, inference latency, and thermal throttling behavior MUST be empirically benchmarked on actual RPi 5 hardware in Phase 9 (no performance claims are made prior to measurement).

---

## SECTION 18 — Technology Stack and Justification

| Layer | Candidate Technology | Purpose | Reason | Status |
|---|---|---|---|---|
| **Language** | Python 3.10+ | Core application & orchestration | Rapid CV/AI ecosystem, cross-platform Env A/B | Selected for initial prototype |
| **Vision** | OpenCV | Camera capture, alignment, quality checks | Industry-standard CV primitives | Selected for initial prototype |
| **Face Detection** | YuNet | Face & 5-pt landmark detection | Lightweight, OpenCV-native; benchmark vs SCRFD | Candidate — requires benchmarking |
| **Face Recognition** | SFace | Facial embedding extraction | Lightweight, pairs with YuNet; benchmark vs ArcFace | Candidate — requires benchmarking |
| **Math** | NumPy | Vector normalization & cosine similarity | Fast vectorized ops | Selected for initial prototype |
| **Inference Runtime** | ONNX Runtime / OpenCV DNN | Local model execution on x86 & ARM64 | Portable offline inference | Requires benchmarking on RPi 5 |
| **Liveness** | Dedicated Anti-Spoofing ONNX | Presentation-attack detection | Required beyond blink detection | Requires further evaluation |
| **API Backend** | FastAPI | Local REST API & OpenAPI validation | Typed schemas, async-ready, lightweight | Selected for initial prototype |
| **Dashboard** | Streamlit | Local operational Admin UI | Minimal boilerplate for internal ops UI | Selected for initial prototype |
| **Database** | SQLite 3 (WAL) | Offline relational + event persistence | Zero-server, ACID, embedded | Selected for target deployment |
| **Testing** | pytest | Unit, integration, fault-injection tests | Standard Python test framework | Selected for initial prototype |
| **Target OS / Init** | Raspberry Pi OS 64-bit + systemd | Edge OS & process supervision | Native RPi 5 support & watchdog restart | Candidate for target deployment |

---

## SECTION 19 — Proposed Repository Architecture

```text
ForkliftGuard/
├── docs/               # PRD.md and SYSTEM_ARCHITECTURE.md
├── app/
│   ├── main.py         # Application entrypoint & lifecycle wiring
│   ├── config.py       # Typed configuration & environment selection
│   ├── camera/         # Camera discovery, capture, disconnect detection
│   ├── vision/         # Quality validation, YuNet/detector, aligner, SFace/recognizer, liveness
│   ├── enrollment/     # Unbounded operator registration & lifecycle logic
│   ├── authorization/  # 11-state FSM, session manager, deterministic decision engine
│   ├── hardware/       # HAL interface, software simulator, production controller adapter
│   ├── database/       # SQLite connection, WAL setup, repositories, migrations
│   ├── api/            # FastAPI routers, schemas, admin auth middleware
│   ├── dashboard/      # Streamlit local administrator UI
│   └── monitoring/     # Health checks, audit/system event logging
├── models/             # Local model weights & SHA-256 manifests (detector, recognizer, liveness)
├── tests/              # unit/, integration/, vision/, security/, hardware_simulation/
├── scripts/            # Benchmarking, calibration, DB backup utilities
├── data/               # Runtime SQLite DB & local artifacts (gitignored)
├── deployment/         # raspberry_pi/ setup scripts & systemd/ unit files
├── requirements.txt
├── pyproject.toml
├── .env.example
├── .gitignore
└── README.md
```
*(Documentation only — none of these application directories or source files are created in this phase.)*

---

## SECTION 20 — Inter-Module Communication

```mermaid
flowchart TD
    DASH["dashboard"] --> API["api"]
    API --> ENR["enrollment"]
    API --> AUTH["authorization"]
    API --> DB["database"]
    API --> MON["monitoring"]
    ENR --> CAM["camera"]
    ENR --> VIS["vision"]
    ENR --> DB
    AUTH --> CAM
    AUTH --> VIS
    AUTH --> DB
    AUTH --> HAL["hardware (HAL)"]
    AUTH --> MON
    VIS --> MON
    CAM --> MON
    HAL --> MON
```

**Communication Rules:**
- **No Circular Dependencies:** Dependencies flow strictly downward toward `database`, `hardware`, and `monitoring`.
- **Synchronous vs. Asynchronous:** FastAPI handles HTTP requests asynchronously; CV/AI inference and camera frame loops run in dedicated worker/thread contexts so UI/health endpoints remain responsive.
- **Database & Event Access:** Only `database` repositories execute SQL; all modules emit structured events through `monitoring`.

---

## SECTION 21 — Error Handling and Fault Management

| Fault | Detection Mechanism | System Response | Auth Impact | Recovery Approach | Audit Event |
|---|---|---|---|---|---|
| **Camera disconnected** | Read failure / device missing | Transition to `ERROR` | Deny new starts | Reconnect + health check -> `IDLE` | `CAMERA_DISCONNECTED` |
| **No face detected** | Detector returns 0 | Retry until max wait -> `DENIED` | Deny start | Fresh ignition request | `NO_FACE` |
| **Multiple faces** | Detector returns >= 2 | Reject frame, retry -> `DENIED` | Deny start | Single operator in frame | `MULTIPLE_FACES` |
| **Poor image quality** | Blur/exposure/size/pose fail | Discard frame, retry -> `DENIED` | Deny start | Better lighting/position | `POOR_QUALITY` |
| **Recognition ambiguity** | Margin $< \Delta_{margin}$ | Transition to `DENIED` | Deny start | Retry / re-enroll | `AMBIGUOUS_MATCH` |
| **Unknown operator** | Score $< \tau_{sim}$ | Transition to `DENIED` | Deny start | Admin enrollment if authorized | `UNKNOWN_OPERATOR` |
| **Inactive operator** | Matched ID `status != Active` | Transition to `DENIED` | Deny start | Admin reactivation | `OPERATOR_INACTIVE` |
| **Liveness failure** | Anti-spoofing score < threshold | Transition to `DENIED` | Deny start | Live operator present | `LIVENESS_FAILED` |
| **AI model unavailable** | Missing file / SHA-256 mismatch | Transition to `ERROR` | Deny new starts | Restore verified model | `MODEL_FAULT` |
| **Database unavailable** | Connection/lock timeout | Transition to `ERROR` | Deny new starts | Restart / unlock DB | `DB_UNAVAILABLE` |
| **Database corruption** | `PRAGMA integrity_check` fails | Transition to `ERROR` | Deny new starts | Restore encrypted backup | `DB_CORRUPTION` |
| **Controller comm failure** | Heartbeat timeout / bus error | Transition to `ERROR` | Deny new starts | Restore controller link | `CONTROLLER_FAULT` |
| **Controller ack timeout** | No ack within deadline | Transition to `ERROR` | Deny new starts | Check controller & retry | `CONTROLLER_TIMEOUT` |
| **Power failure** | Sudden power loss | Hardware interlock stays locked | Deny new starts (until booted) | Clean boot -> `IDLE` (no stale auth) | `POWER_RESTORED` |
| **Low backup battery** | Voltage/fuel-gauge threshold | Warning -> graceful safe shutdown | Deny new starts once off | Power-mgmt hardware auto-restarts Pi on stable power -> fresh `IDLE` | `LOW_BATTERY_SHUTDOWN` |
| **Track lost / face changed** | Tracker loses `track_id` or detects swap | Invalidate current session evidence | Deny / restart verification | Fresh face capture in session | `TRACK_LOST` / `TRACK_CHANGED` |
| **Running state unknown** | `forklift_running` invalid/oscillating | Enter `RUNNING_STATE_UNKNOWN` | Deny new starts; never stop running forklift | Valid debounced signal restored | `RUNNING_STATE_UNKNOWN` |
| **Application crash** | Unhandled exception / watchdog | `systemd` restart -> `IDLE` | Deny during restart | Auto-recover to `IDLE` | `APP_CRASH_RESTART` |
| **Storage full** | Disk space threshold / write err | Log warning; fail-closed if DB fails | Deny if DB impacted | Log rotation / cleanup | `STORAGE_FULL` |

---

## SECTION 22 — Performance Architecture

| Dimension | Provisional Target | Measured Value | Measurement Method |
|---|---|---|---|
| **Frame Capture Latency** | `TBD — requires validation` | `TBD` | Monotonic timestamp delta in `CameraService` |
| **Face Detection Latency** | `TBD — requires validation` | `TBD` | Per-frame inference timer (Env A & RPi 5) |
| **Embedding Generation Latency** | `TBD — requires validation` | `TBD` | Per-crop inference timer (Env A & RPi 5) |
| **Recognition / Matching Latency** | `TBD — requires validation` | `TBD` | Gallery dot-product timer at max expected operator count (`TBD`) |
| **Liveness Latency** | `TBD — requires validation` | `TBD` | Multi-frame anti-spoofing inference timer |
| **Total Authentication Latency** | `TBD — requires validation` | `TBD` | `START_REQUESTED` to `AUTHORIZED`/`DENIED` timestamp delta |
| **Controller Ack Latency** | `TBD — requires validation` | `TBD` | HAL round-trip timer |
| **CPU & RAM Utilization** | `TBD — requires validation` | `TBD` | `psutil` profiling under load on RPi 5 |
| **SoC Temperature** | $< 80^\circ\text{C}$ (no throttling) | `TBD` | `vcgencmd measure_temp` during sustained RPi 5 soak test |
| **Startup Time (Boot to `IDLE`)** | `TBD — requires validation` | `TBD` | `systemd-analyze` + app ready timestamp |

---

## SECTION 23 — Scalability and Maintainability

- **Increasing Number of Operators & Multiple Templates:** The gallery matcher uses vectorized NumPy cosine similarity across all enrolled templates. Capacity limits (`NFR-015`) must be benchmarked at the largest expected operator count (`TBD`), including false-positive pressure as gallery size grows.
- **Model Replacement:** `FaceDetector`, `FaceRecognizer`, and `LivenessDetector` sit behind uniform Python interfaces; `FaceTemplates` stores `model_version` and `preprocessing_version` to force/guide re-enrollment on incompatible model upgrades.
- **Camera & Controller Replacement:** Isolated by `CameraService` and `InterlockPort` (HAL), preventing hardware-specific code from leaking into AI or FSM layers.
- **Database Schema Migration:** Versioned SQLite migrations executed safely on startup with pre-migration backup.
- **Audit-Log Growth:** Configurable retention/archival rotation prevents unbounded SQLite growth on edge storage.

---

## SECTION 24 — Privacy and Biometric Data Architecture

- **Data Minimization & Local-Only Processing:** No cloud transmission; only mathematical embeddings (not raw photos) are persisted by default.
- **Consent & Governance:** Enrollment requires recorded administrator confirmation of operator consent.
- **Raw Image & Embedding Retention:** Ephemeral capture frames are discarded immediately; embeddings remain until operator removal (`DELETE` purges `FaceTemplates` while preserving permanent `operator_id` non-reuse).
- **Deactivation vs. Deletion:** `Inactive` retains templates (denying access with `OPERATOR_INACTIVE`); `Removed` permanently deletes biometric templates.
- **Backup Protection & Admin Access:** Backups are encrypted offline; biometric data is excluded from Git and debug logs.
- **Breach Response & Legal Review:** Compromised devices require immediate key/credential rotation, template revocation, and jurisdiction-specific legal/biometric privacy review (e.g., GDPR, BIPA, or local labor/privacy laws).

---

## SECTION 25 — Deployment and Operations Architecture

| Aspect | Environment A (Laptop Development) | Environment B (Raspberry Pi 5 Target) |
|---|---|---|
| **Setup & Models** | Python venv, `pip install`, verified local ONNX models | Reproducible ARM64 image, SHA-256 verified models |
| **Database Init** | Local `./data/forkliftguard.db` (WAL) | Industrial storage `/var/lib/forkliftguard/db.sqlite` (WAL) |
| **Startup** | Manual CLI / IDE launch (`uvicorn` + `streamlit`) | `systemd` service auto-start on boot + crash watchdog |
| **Health & Logs** | Console + local rotating log + Dashboard | `journald` / rotating file + `SystemEvents` + Dashboard |
| **Updates & Rollback** | Git pull + `pytest` | Signed/versioned release bundle + previous-version rollback |
| **Backups & Maintenance** | Manual script | Scheduled/manual encrypted offline backup + `PRAGMA integrity_check` |

---

## SECTION 26 — Testing Architecture

### 26.1 Testing Layers
1. **Unit Testing:** Individual modules (`FrameValidator`, `OperatorMatcher`, `SessionManager`, FSM transitions).
2. **Integration Testing:** End-to-end pipeline with mocked camera and `SimulatorAdapter`.
3. **AI Model Testing:** YuNet/SFace/Liveness inference determinism and checksum verification.
4. **Recognition Calibration Testing:** Genuine vs. impostor score distributions for $\tau_{sim}$ and $\Delta_{margin}$, including max-expected-operator-count (`TEST-ACC-022`).
5. **Liveness Attack Testing:** Physical printed photo, phone screen, and video replay suites (`TEST-ACC-010`–`TEST-ACC-012`).
6. **API Testing:** FastAPI schema validation, RBAC, error codes, and **tests proving `POST /api/authentication/start` is disabled/unavailable in vehicle/production builds** (with no env-config bypass).
7. **Database Testing:** WAL concurrency, power-cut recovery, **post-restart DB integrity**, and corruption handling.
8. **Security Testing:** Unauthenticated access, replay attacks, and log redaction.
9. **Fault-Injection Testing:** Camera disconnect, missing model, DB lock, controller timeout, low battery, **`RUNNING_STATE_UNKNOWN` fail-closed**, **face track loss/swap invalidation**, and **power-mgmt auto-restart with zero stale auth reuse** (`TEST-ACC-013`–`TEST-ACC-017`, `TEST-ACC-021`).
10. **Hardware Simulation:** Full Env A software ignition simulator suite.
11. **Raspberry Pi Benchmarking:** Latency, CPU, RAM, thermal, and `systemd` recovery on RPi 5.
12. **Approved Hardware-Bench Testing:** Physical bench validation with isolated interlock controller and supervisor key switch (`TEST-ACC-020`).
13. **Controlled Vehicle Validation:** Only after formal OEM, electrical, and safety approvals.

### 26.2 Biometric Metrics & Safety Disclaimer
FAR, FRR, GAR ($1 - \text{FRR}$), and Liveness APCER/BPCER MUST be measured and reported separately. **Passing software tests does NOT establish industrial functional safety.**

---

## SECTION 27 — Architecture Decision Records (ADRs)

*(Canonical decision records are governed by `docs/DECISIONS.md` (`FG-DEC-*`); legacy `ADR-*` IDs are preserved in parentheses for historical traceability only.)*

| Canonical ID (Legacy) | Decision | Status | Reason | Alternatives | Consequences | Validation Needed |
|---|---|---|---|---|---|---|
| **`FG-DEC-002`** *(ADR-001)* | Offline-first edge architecture | `UNDER REVIEW` | Industrial sites lack reliable connectivity; privacy | Cloud API | Zero network dependency; local compute limits | Air-gapped Env A/B tests |
| **`FG-DEC-001`** *(ADR-002)* | Python 3.10+ modular monolith | `UNDER REVIEW` | Fast CV/AI integration; avoids microservice overhead | C++ monolith / microservices | Easy maintenance; monitor GIL/CPU on RPi 5 | RPi 5 latency benchmark |
| **`FG-DEC-001`** *(ADR-003)* | OpenCV as initial CV framework | `UNDER REVIEW` | Mature capture, alignment, DNN support | Pure ONNX + custom C++ | Fast prototyping | Verify ARM64 performance |
| **`FG-DEC-012`** *(ADR-004)* | YuNet as initial detector candidate | `PROPOSED` | Lightweight, 5-pt landmarks built-in | SCRFD, BlazeFace | Requires benchmarking vs SCRFD | Accuracy/speed on RPi 5 |
| **`FG-DEC-013`** *(ADR-005)* | SFace as initial recognizer candidate | `PROPOSED` | Lightweight embeddings; pairs with YuNet | ArcFace, GhostFaceNet | Requires calibration & vs-ArcFace benchmark | FAR/FRR at max operators |
| **`FG-DEC-014`** *(ADR-006)* | Dedicated liveness model (no blink-only) | `OPEN` | Blink-only is trivially spoofed | 3D/IR depth camera | Requires model selection & spoof suite | APCER/BPCER validation |
| **`FG-DEC-010`** *(ADR-007)* | SQLite (WAL, `synchronous=FULL`) as local database | `UNDER REVIEW` | Zero-server ACID embedded storage | PostgreSQL, DuckDB | Simple ops; requires backup/corruption guard | Power-cut WAL test |
| **`FG-DEC-009`** *(ADR-008)* | FastAPI as local API backend | `UNDER REVIEW` | Typed schemas, OpenAPI, clean separation | Flask, Django | Clean API boundary | API security/load test |
| **`FG-DEC-009`** *(ADR-009)* | Streamlit as initial Admin Dashboard | `UNDER REVIEW` | Rapid operational UI without frontend build | React/Vue SPA | Fast delivery; check RPi RAM overhead | RPi 5 memory profiling |
| **`FG-DEC-006`** *(ADR-010)* | Hardware Abstraction Layer (HAL) | `UNDER REVIEW` | Isolates simulator vs bench vs prod controller | Direct GPIO/serial in FSM | Clean safety boundary | Mock & bench tests |
| **`FG-DEC-001`** *(ADR-011)* | Software Ignition Simulator (Env A) | `UNDER REVIEW` | Enables safe laptop testing with zero wiring | Hardware-only testing | Safe parallel development | Full Env A test suite |
| **`FG-DEC-006`** *(ADR-012)* | Deterministic 11-state Auth Engine | `UNDER REVIEW` | AI provides evidence; deterministic rules decide | Pure ML threshold | Auditable, fail-closed decisions | FSM & fault-injection tests |
| **`FG-DEC-001`** *(ADR-013)* | Raspberry Pi 5 as target platform | `UNDER REVIEW` | Cost-effective ARM64 edge compute | Jetson Orin Nano, x86 IPC | No NPU; thermal/power must be engineered | Phase 9 RPi 5 benchmark |

---

## SECTION 28 — Architecture Risks and Mitigations

| Risk ID | Description | Likelihood | Impact | Severity | Mitigation | Validation Strategy | Owner |
|---|---|---|---|---|---|---|---|
| **AR-01** | False acceptance of unauthorized person | Low–Med | Critical | High | $\tau_{sim}$ + $\Delta_{margin}$, multi-frame voting, liveness | Extended impostor FAR benchmark | AI/ML Architect |
| **AR-02** | Photo/phone/video spoofing bypass | Medium | Critical | High | Dedicated anti-spoofing model; reject blink-only | Physical spoof test suite (`TEST-ACC-010`–`TEST-ACC-012`) | AI/ML Architect |
| **AR-03** | Camera disconnect / poor lighting | High | High | High | Disconnect watchdog -> `ERROR`; quality gate; WDR/IR eval | Unplug & lighting tests (`TEST-ACC-006`, `TEST-ACC-013`) | Embedded Eng |
| **AR-04** | Unsafe electrical / GPIO integration | Low | Critical | Critical | Strict prohibition on direct GPIO; isolated HAL + OEM review | Schematic & hazard analysis (Phase 10) | Industrial Eng |
| **AR-05** | Power interruption / battery depletion | Medium | High | High | Backup battery + protected charger + safe shutdown + off=deny | Power-cut & low-batt tests (`TEST-ACC-017`, `TEST-ACC-021`) | Embedded Eng |
| **AR-06** | Operator usability / high FRR delays | Medium | Medium | Medium | Multi-sample enrollment, clear feedback, max ignition wait `TBD` | Usability walkthrough & FRR testing | Product / AI |
| **AR-07** | Supervisor override misuse / unlogged | Low–Med | High | High | Physical key custody + mandatory time/person/reason log | Override audit & `TEST-ACC-020` | Site Safety |
| **AR-08** | RPi 5 thermal throttling / latency | Medium | High | High | Active cooling, model optimization, ONNX Runtime benchmarking | RPi 5 soak & thermal profiling | RPi Engineer |

---

## SECTION 29 — Open Technical Decisions

| Decision Needed | Why It Matters | Recommended Evaluation | Responsible Reviewer | Status |
|---|---|---|---|---|
| **Maximum supported operator capacity** | Governs matching latency & false-match risk | Benchmark gallery scaling in Phase 8/9 | Site Ops / AI Architect | `TBD` |
| **Camera model & mounting position** | Determines image quality, glare, & sightlines | Cabin ergonomics + WDR/IR camera trials | Industrial / Embedded Eng | `TBD` |
| **Face detector final selection** | Balances speed vs detection under PPE/angles | Benchmark YuNet vs SCRFD on RPi 5 | AI/ML Architect | `TBD` |
| **Recognition model final selection** | Balances FAR/FRR vs ARM64 latency | Benchmark SFace vs ArcFace on RPi 5 | AI/ML Architect | `TBD` |
| **Liveness model selection** | Critical defense against print/screen/video | Evaluate anti-spoofing ONNX models on spoof suite | AI/ML Architect | `TBD` |
| **FAR and FRR targets** | Defines acceptable security vs usability | Calibrate from genuine/impostor distributions | Product / Safety / AI | `TBD` |
| **Maximum wait at ignition (auth timeout)** | Prevents operator wait frustration on faults | Field timing & UX evaluation | Product / Site Ops | `TBD` |
| **Authorization validity duration (TTL)** | Limits window for unused `AUTHORIZED` state | Operational crank-time measurement | Product / Industrial Eng | `TBD` |
| **Controller communication protocol & independent expiry** | Ensures noise-immune isolated signaling & RPi-independent TTL enforcement | Evaluate opto-isolated serial/CAN/PLC with hardware timer | Industrial Automation Eng | `TBD` |
| **Approved controller model & electric vs. IC forklift architecture** | Electric forklifts may lack conventional starter-motor circuits; same controller interface cannot be assumed | Evaluate IC starter interlock vs. electric traction/enable interlock with OEMs | Industrial Eng / OEM | `TBD` |
| **Isolated `forklift_running` signal & debounce specification** | Accurately detects consumption & prevents running-state re-auth without false triggers | Define isolated vehicle-status tap & debounce ms with OEM | Industrial Eng / OEM | `TBD` |
| **Face tracking tolerance & track-loss timeout** | Prevents evidence reuse across face swaps while tolerating brief head motion | Calibrate tracking parameters during Phase 4/8 | AI/ML Architect | `TBD` |
| **Supervisor override electrical & audit behavior** | Ensures parallel-only bypass of face check with all OEM safety interlocks intact | OEM & electrical schematic review | Industrial Eng / OEM | `TBD` |
| **Power-management hardware, auto-restart mechanism, battery size/type, weekend drain, short runs, charger/protection, recovery, & electric-forklift main battery option** | Prevents DB corruption, ensures auto-restart after safe shutdown without RPi app dependency, & avoids dead batteries | Power budget, bench discharge, auto-restart & OEM battery review | Embedded / Electrical Eng | `TBD` |
| **Post-start operator-change behavior** | Known limitation in v1.0 ("Proposed, to be confirmed") | Assess if v2 needs seat-switch/idle re-auth | Product / Safety | `Proposed, to be confirmed` |
| **Raw image retention policy** | Balances privacy compliance vs debugging | Legal/privacy review | Cybersecurity / Legal | `TBD` |
| **Administrator authentication mechanism** | Protects local dashboard & enrollment | Argon2 + session timeout review | Cybersecurity Architect | `TBD` |
| **Raspberry Pi inference runtime** | Impacts CPU, RAM, and latency on ARM64 | Benchmark ONNX Runtime vs OpenCV DNN on RPi 5 | RPi Engineer | `TBD` |
| **Production OS hardening** | Protects edge device from local tampering | Read-only/hardened Debian checklist | Cybersecurity / RPi Eng | `TBD` |

---

## SECTION 30 — PRD Traceability Matrix

| PRD Requirement ID | Requirement Summary | Architecture Section | Responsible Module | Validation Method |
|---|---|---|---|---|
| **OBJ-01** | Restrict start to registered active operators (FAR/FRR `TBD`) | Sec 6.7–6.9, 9.4 | `enrollment`, `vision`, `authorization` | Genuine/impostor & max-scale tests (`TEST-ACC-001`, `TEST-ACC-022`) |
| **OBJ-02** | 100% offline operation | Sec 3, 16, 17 | All modules | Air-gapped Env A & B test |
| **OBJ-03** | Prevent presentation attacks | Sec 6.6, 9.2 | `vision` (Liveness) | Spoof test suite (`TEST-ACC-010`–`TEST-ACC-012`) |
| **OBJ-04** | Validate full stack on Laptop (Env A) | Sec 6.12, 16 | `hardware` (Simulator), `tests` | Full Env A test matrix |
| **OBJ-05** | Deploy & benchmark on RPi 5 (Env B) | Sec 17, 22 | `deployment`, `monitoring` | RPi 5 benchmark & soak test |
| **OBJ-06** | Enforce industrial electrical & functional safety | Sec 12.4, 15 | `hardware` (HAL), Interlock | Schematic, hazard analysis, OEM review |
| **FR-001** | Camera initialization & acquisition | Sec 6.1 | `camera` | Camera init & frame tests |
| **FR-002** | Camera disconnection detection | Sec 6.1, 21 | `camera`, `monitoring` | Disconnect fault injection (`TEST-ACC-013`) |
| **FR-003** | Real-time face & landmark detection | Sec 6.3, 9 | `vision` (Detector) | Detection unit & benchmark tests |
| **FR-004** | Single-face & quality validation gate | Sec 6.2 | `vision` (Validator) | `TEST-ACC-004`–`TEST-ACC-008` |
| **FR-005** | Unbounded guided enrollment with permanent IDs | Sec 6.7, 10 | `enrollment`, `database` | Enrollment & ID non-reuse tests |
| **FR-006** | Embedding extraction & all-enrolled matching | Sec 6.5, 6.8 | `vision`, `enrollment` | `TEST-ACC-001`, `TEST-ACC-002`, `TEST-ACC-003` |
| **FR-007** | Multi-frame verification ($K$-of-$N$) | Sec 6.9, 9.4 | `authorization` | Multi-frame consistency tests |
| **FR-008** | Inactive operator detection (`OPERATOR_INACTIVE`) | Sec 6.8, 7 (WF-C) | `enrollment`, `authorization` | `TEST-ACC-003` |
| **FR-009** | Presentation-attack (liveness) detection | Sec 6.6, 7 (WF-D) | `vision` (Liveness) | `TEST-ACC-010`–`TEST-ACC-012` |
| **FR-010** | Deny-by-default authorization engine | Sec 6.9, 8 | `authorization` | 11-state FSM & fault tests |
| **FR-011** | Short-lived session binding (`EXPIRED` only if unused) | Sec 6.10, 8 | `authorization` | `TEST-ACC-018`, `TEST-ACC-019` |
| **FR-012** | Software ignition simulator (Env A) | Sec 6.12, 13 | `hardware` (Simulator) | Env A simulation tests |
| **FR-013** | Isolated interlock controller interface (Env B) | Sec 6.11, 12.4, 13 | `hardware` (HAL) | `TEST-ACC-016`, bench test |
| **FR-014** | Admin authentication & access control | Sec 6.13, 11, 14 | `api`, `dashboard` | RBAC & auth security tests |
| **FR-015** | Operator lifecycle operations | Sec 6.7, 11 | `enrollment`, `api` | CRUD & ID non-reuse tests |
| **FR-016** | Audit log viewing & filtering | Sec 6.13, 6.15 | `dashboard`, `api`, `monitoring` | Dashboard log verification |
| **FR-017** | Offline SQLite persistence (WAL + integrity) | Sec 6.14, 10 | `database` | `TEST-ACC-015`, `TEST-ACC-017` |
| **FR-018** | Live diagnostics & health checks | Sec 6.13, 6.15 | `monitoring`, `api` | Diagnostics & fault tests |
| **FR-019** | Fail-closed fault handling | Sec 8, 15, 21 | `authorization`, `monitoring` | `TEST-ACC-013`–`TEST-ACC-017` |
| **FR-020** | Zero-network autonomous execution | Sec 3, 16, 17 | All modules | Air-gapped execution test |
| **FR-021** | Supervisor emergency override key switch | Sec 7 (WF-J), 12.4, 15 | `hardware`, OEM Interlock | `TEST-ACC-020` + paper/electronic log audit |
| **FR-022** | Backup battery, protected charging & safe shutdown | Sec 12.3, 15.3, 21 | `hardware`, `monitoring` | `TEST-ACC-017`, `TEST-ACC-021` |
| **FR-023** | Maximum ignition wait timeout (`TBD`) | Sec 6.10, 8 | `authorization` | Timeout -> `DENIED` test (`TEST-ACC-004`, `TEST-ACC-006`) |
| **FR-024** | Same-track recognition & liveness binding (`SAFETY-007`) | Sec 6.3, 6.6, 9.1 | `vision`, `authorization` | Track-swap/loss invalidation tests |
| **FR-025** | Isolated `forklift_running` input (`SAFETY-003`, `SAFETY-004`) | Sec 8.1, 12.4, 13 | `hardware`, `authorization` | Running-state & `UNKNOWN` tests |
| **FR-026** | Independent controller expiry enforcement (`SAFETY-002`) | Sec 6.11, 12.4, 13 | `hardware`, Controller | Bench independent TTL expiry test |
| **FR-027** | Parallel-only supervisor override (`SAFETY-008`, `SAFETY-011`) | Sec 7 (WF-J), 12.4, 15 | `hardware`, Override | `TEST-ACC-020` + OEM interlock check |
| **FR-028** | Automatic RPi restart after safe shutdown (`SAFETY-012`) | Sec 12.3, 15.3, 17 | `hardware`, `deployment` | Auto-restart & zero-stale-auth test |
| **FR-029** | Disable `POST /api/authentication/start` in `vehicle_prod` (`SAFETY-010`) | Sec 11.1, 17 | `api` | `vehicle_prod` `404`/`405` test |
| **NFR-001** | Recognition performance (FAR/FRR/GAR) | Sec 9.4, 26.2 | `vision` | Extended impostor & genuine benchmark |
| **NFR-002** | Authentication latency | Sec 22 | `vision`, `authorization`, `hardware` | Env A & RPi 5 latency profiling |
| **NFR-003** | Reliability (soak stability) | Sec 21, 25 | All modules | 24–72h soak test |
| **NFR-004** | Availability (boot-to-`IDLE`) | Sec 17, 22 | `deployment` (`systemd`) | Cold-boot timing on RPi 5 |
| **NFR-005** | Offline operation | Sec 3, 25 | All modules | Network-disabled verification |
| **NFR-006** | Security (hashing, templates, anti-replay) | Sec 14 | `api`, `database`, `authorization` | Security & tamper testing |
| **NFR-007** | Privacy (consent, minimization, Git hygiene) | Sec 24 | `enrollment`, `database` | Repo & privacy audit |
| **NFR-008** | Maintainability (modular separation) | Sec 5, 19, 20 | All modules | Architecture & unit tests |
| **NFR-009** | Portability (Env A & Env B parity) | Sec 16, 17, 18 | Core Python app | Cross-platform test run |
| **NFR-010** | RPi 5 ARM64 compatibility | Sec 17, 18 | `vision`, `deployment` | Native RPi 5 execution |
| **NFR-011** | Resource consumption (CPU, RAM, thermal) | Sec 17, 22 | `monitoring`, `vision` | RPi 5 `psutil` & `vcgencmd` profiling |
| **NFR-012** | Recovery (`systemd` restart & WAL) | Sec 15.3, 21, 25 | `deployment`, `database` | Crash & power-cut tests |
| **NFR-013** | Auditability (versioned logs) | Sec 6.15, 10 | `monitoring`, `database` | Event completeness audit |
| **NFR-014** | Usability (enrollment & dashboard) | Sec 6.13, 28 | `dashboard`, `enrollment` | Admin/operator walkthrough |
| **NFR-015** | Scalability at max expected operator count | Sec 23, 26.1 | `vision`, `enrollment` | `TEST-ACC-022` scale benchmark |
| **NFR-016** | Backup battery endurance & safe shutdown | Sec 12.3, 22 | `hardware`, `monitoring` | `TEST-ACC-021` & weekend drain test |

---

## SECTION 31 — Architecture Review Checklist

- [x] **Requirement coverage:** All `OBJ-01`–`OBJ-06`, `FR-001`–`FR-023`, and `NFR-001`–`NFR-016` mapped.
- [x] **Module boundaries:** 15 modules defined with clear inputs, outputs, and acyclic dependencies.
- [x] **AI pipeline:** YuNet/SFace identified as initial candidates; 8-step tracked pipeline binds recognition and liveness to the same `track_id` and frames; SCRFD/ArcFace & liveness benchmarking mandated.
- [x] **Database design:** SQLite WAL, permanent non-reusable IDs, template protection, and retention defined.
- [x] **API contracts:** Local FastAPI endpoints documented as proposed interfaces with RBAC; `POST /api/authentication/start` disabled in vehicle/production builds.
- [x] **Offline behavior:** Zero cloud dependencies across inference, storage, and dashboard.
- [x] **Security & Privacy:** 11-threat model, Argon2/bcrypt, SHA-256 model checks, data minimization.
- [x] **Safety:** 15 safety invariants, start-permission-only controller with independent expiry, isolated `forklift_running` input, fail-closed new starts, non-interruption of running forklift, parallel-only supervisor override with all OEM safety interlocks intact.
- [x] **Hardware abstraction:** Simulator separated from bench and OEM-approved production controllers; electric vs. IC forklift difference flagged.
- [x] **Raspberry Pi feasibility:** ARM64 runtime, thermal, storage, and backup-battery + power-mgmt auto-restart architecture addressed.
- [x] **Testing & Traceability:** 13 testing layers and full PRD traceability matrix included.
- [x] **Open decisions:** 17 unresolved technical decisions explicitly documented as `TBD` / `Proposed`.

---

## SECTION 32 — Final Architecture Readiness Assessment

- **Architecturally Defined:** Modular monolith structure, 11-state deterministic FSM (`DENIED` vs. `EXPIRED` semantics), 5-state `forklift_running` vehicle-status model, 8-step tracked AI pipeline (binding recognition and liveness to the same `track_id` and frames), all-enrolled matching before `Active` status check, unbounded permanent operator IDs, SQLite schema, build-profile-gated FastAPI/Streamlit interfaces (`POST /api/authentication/start` disabled in vehicle builds), HAL boundary with independent controller expiry, and parallel-only supervisor override invariants.
- **Provisionally Selected:** Python 3.10+, OpenCV, YuNet, SFace, ONNX Runtime / OpenCV DNN, FastAPI, Streamlit, and physical supervisor emergency override key switch concept.
- **Unresolved:** Maximum operator count, camera hardware/mounting, final detector/recognizer/liveness models, calibrated FAR/FRR/latency/timeout values, backup battery sizing/weekend drain/electric-forklift main-battery option, and approved interlock controller hardware.
- **Required Before Implementation:** Confirm Env A Python/OpenCV dependency versions and repository `.gitignore` rules.
- **Required Before Raspberry Pi Deployment:** Benchmark YuNet/SFace vs. SCRFD/ArcFace and liveness models on RPi 5, profile CPU/RAM/thermals, and validate backup battery & safe-shutdown behavior.
- **Required Before Vehicle Integration:** Qualified industrial/electrical engineering design, formal hazard analysis, OEM approval, and bench validation of the isolated controller and supervisor emergency override.

### Overall Architecture Status: **`READY WITH DOCUMENTED CONDITIONS`**
The architecture is ready for **Environment A (Laptop Prototype)** implementation using the Software Ignition Simulator, subject to the condition that no production accuracy/latency claims are assumed prior to benchmarking and **no physical forklift wiring or vehicle integration occurs** until Phase 9–10 hardware, safety, and OEM approvals are completed.
