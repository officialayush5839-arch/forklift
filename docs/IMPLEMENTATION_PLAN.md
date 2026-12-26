# ForkliftGuard — Implementation Plan

**Document ID:** `FG-PLAN-001`  
**Project:** ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System  
**Document Version:** `1.0.4`
**Creation Date:** `2026-12-26`  
**Status:** Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates)  
**Implementation Authorization:** **NOT GRANTED** (Documentation-only phase)  

---

## SECTION 1 — Document Control

| Field | Value |
|---|---|
| **Document ID** | `FG-PLAN-001` |
| **Project Name** | ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System |
| **Document Version** | `1.0.4` |
| **Creation Date** | `2026-12-26` |
| **Status** | Draft — Engineering Review Required |
| **Source Documents** | [docs/PRD.md](PRD.md) (v1.2.1); [docs/SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional); [docs/TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (v1.0.4); [docs/DECISIONS.md](DECISIONS.md) (v1.0.6) |
| **Reviewers** | Principal Engineering Program Manager, Principal Software Architect, AI/ML Lead, Embedded/RPi Lead, Industrial Automation Lead, Cybersecurity Lead, QA Architect, Independent Adversarial Reviewer |
| **Approval Status** | **Unapproved — Pending Engineering Review & Explicit Implementation Authorization** |

### Version History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `1.0.0` | `2026-12-25` | Senior Engineering Program-Management & Planning Team | Initial complete 19-phase dependency-aware Implementation Plan derived from PRD v1.1.0, System Architecture v1.1.0-provisional, and Technical Specification v1.0.0. |
| `1.0.1` | `2026-12-26` | Principal Engineering Program Manager | Replaced `file:///` links with relative links; replaced legacy `DEC-*` references with canonical `FG-DEC-*` IDs; added SQLite `PRAGMA synchronous=FULL;` in `PH-06`; synchronized `SAFETY-001`–`SAFETY-015` references and `FR-024`–`FR-029` traceability. |
| `1.0.2` | `2026-12-26` | Principal Engineering Program Manager | Post-audit corrections (`HIGH-001`, `HIGH-003`, `LOW-001`): required documented Gate A approval checklist (`docs/DECISIONS.md`) in `PH-01` entry criteria, added reconciled hardware/power/OEM blocker table (`FG-DEC-022/023/024/028/029/035`), and standardized test IDs to `TEST-*`. |
| `1.0.3` | `2026-12-26` | Principal Engineering Program Manager | Synchronized Document Control and `PH-00` source references to `PRD` v1.2.1, `ARCH` v1.1.3-provisional, `TECH` v1.0.3, `T&V` v1.0.3, `DECISIONS` v1.0.3, and `AGENTS` v1.0.2; updated `PH-00` alignment task status. |
| `1.0.4` | `2026-12-26` | Principal Integrator (`Agent 0`) | Corrected stale PH-00 safety invariant counts to 15 and synchronized current governing-document versions. |

---

## SECTION 2 — Purpose and Scope

**Human Approval Rule:** Agent 0/Agent 8 and other agent labels identify coordination and review roles. AI agents may review and recommend; only named, authorized human reviewers may approve a gate or decision, with evidence recorded in the Gate A checklist or applicable gate record.

This Implementation Plan defines the exact execution sequence, module ownership, dependencies, multi-agent coordination rules, testing gates, and completion criteria required to build, benchmark, and validate ForkliftGuard.

- **Governed Work:** Software implementation (Environment A), Raspberry Pi 5 porting/benchmarking/deployment (Environment B), isolated hardware-bench validation (Environment C), and readiness/validation for controlled vehicle integration (Environment D).
- **Out of Scope:** Writing application code during this documentation phase, inventing unmeasured performance targets, or authorizing unapproved vehicle modifications.
- **Document Hierarchy:**
  1. `docs/PRD.md` (v1.1.0) defines product requirements (`OBJ-*`, `FR-*`, `NFR-*`).
  2. `docs/SYSTEM_ARCHITECTURE.md` (v1.1.0-provisional) defines system structure, safety invariants, and architectural decisions.
  3. `docs/TECHNICAL_SPECIFICATION.md` (v1.0.0) defines module-level technical contracts (`MOD-*`, `IF-*`, DB, API, error codes).
  4. `docs/IMPLEMENTATION_PLAN.md` (`FG-PLAN-001`) defines the order, ownership, and gates for building and validating the system.

**Source Document Contradictions & Prerequisites:**  
Minor alignment gaps exist between `PRD.md` v1.1.0 and `SYSTEM_ARCHITECTURE.md` v1.1.0-provisional / `TECHNICAL_SPECIFICATION.md` v1.0.0 (specifically: PRD v1.1.0 does not yet explicitly name `forklift_running`, `track_id` binding, power-management auto-restart, `POST /api/authentication/start` vehicle-build disablement, or electric forklift controller differences). These are tracked in **Phase 0** and **Gate A** as documentation alignment prerequisites without modifying source documents here.

---

## SECTION 3 — Project Development Strategy

- **Development Approach:** Incremental, dependency-driven delivery of a **Python modular monolith** (no microservices, message brokers, Kubernetes, cloud APIs, or LLM decision-making).
- **Test-First & Simulation-First:** Every module (`MOD-*`) must pass unit tests before integration. All initial authorization workflows run against the Software Ignition Simulator (`SimulatorAdapter`) before any physical hardware is touched.
- **Environment Progression:** `Environment A (Laptop)` → `Environment B (Raspberry Pi 5)` → `Environment C (Approved Hardware Bench)` → `Environment D (Controlled Vehicle Integration, conditional on formal OEM/safety/electrical approvals)`.
- **Hardware Isolation & Safety Gates:** AI produces evidence only; the deterministic Authorization Engine (`MOD-AUTH`) makes start/deny decisions. No new start is granted on fault (`fail-closed`), and no failure or expiry may stop an already-running forklift.
- **Evidence-Based Release Management:** No phase is marked `DONE` without passing its exit gate, required test evidence, and Independent Adversarial Reviewer sign-off.

---

## SECTION 4 — Project Scope and Deliverables

| Category | Deliverables |
|---|---|
| **Software** | Modular Python application (`MOD-CAM` through `MOD-AUTH`, `MOD-SESS`, `MOD-HAL`, `MOD-MON`), FastAPI backend with build-profile API gating, Pydantic configuration. |
| **AI/ML** | YuNet/SCRFD detection benchmark, `MOD-TRK` face tracker, `MOD-QUA` quality gate, `MOD-ALN` aligner, SFace/ArcFace recognition benchmark & calibration report, `MOD-LIV` anti-spoofing evaluation & attack report. |
| **Database** | SQLite 3 (WAL mode) schema, migrations, encrypted/protected `face_templates`, permanent non-reusable `operator_id` repositories, integrity & backup scripts. |
| **Dashboard** | Streamlit local Admin Dashboard (Overview, Operator Management, Auth History, Diagnostics). |
| **Testing** | `pytest` unit (`TEST-UNIT-*`), integration (`TEST-INT-*`), security (`TEST-SEC-*`), and fault-injection (`TEST-FAULT-*`) suites, plus `TEST-ACC-001`–`TEST-ACC-022` acceptance reports. |
| **Raspberry Pi Deployment** | ARM64 OS setup, OpenCV DNN vs. ONNX Runtime benchmark report, `systemd` service/watchdog, power-management safe shutdown & auto-restart validation. |
| **Hardware-Bench** | Isolated `InterlockPort` bench controller integration, `forklift_running` input validation, independent controller expiry & single-use proof, parallel override bench verification. |
| **Safety & OEM Review** | Electrical schematics, hazard analysis (FMEA/ISO 13849 or equivalent), electric vs. IC forklift assessment, OEM written approval, rollback/removal plan, final handover package. |

*Prototype completion (`Level 1`) and RPi bench completion (`Level 2`) are strictly distinct from approved production vehicle deployment (`Level 3`).*

---

## SECTION 5 — Development Environments

| Environment | Purpose & Components | Strict Boundaries |
|---|---|---|
| **Environment A — Laptop** | Windows/Linux/macOS, Python 3.10+, webcam, OpenCV/YuNet/SFace/Liveness, `MOD-TRK`, SQLite, FastAPI (`POST /api/authentication/start` enabled), Streamlit, Software Ignition Simulator, `pytest`. | **Zero physical forklift wiring permitted.** |
| **Environment B — Raspberry Pi 5** | RPi 5 (ARM64), CSI/USB camera, local inference runtime, SQLite on industrial storage, FastAPI, Dashboard, HAL, isolated controller & `forklift_running` inputs, backup battery + protected charger + auto-restart power mgmt, `systemd`. | Benchmarked on actual RPi 5 hardware before bench integration. |
| **Environment C — Approved Hardware Bench** | RPi 5 + approved bench controller over isolated bus; validates `forklift_running`, independent controller TTL expiry, single-use consumption, duplicate/stale rejection, power-loss/auto-restart, and controller recovery. | Does **not** authorize vehicle installation. |
| **Environment D — Controlled Vehicle Integration** | Conditional on formal **OEM approval**, **qualified electrical engineering review**, **industrial safety review**, approved integration procedure, controlled test conditions, and **rollback/removal plan**. | Never an automatic continuation of Environment C. |

---

## SECTION 6 — Implementation Philosophy

1. **Build Incrementally:** One logical capability per phase.
2. **Modular Monolith First:** Single Python codebase with strict module boundaries.
3. **Test Before Integration:** Unit tests pass before module wiring.
4. **Simulation Before Physical Hardware:** Software simulator validates FSM and HAL before bench hardware.
5. **Deterministic Safety Decisions:** AI outputs scores; `MOD-AUTH` decides; AI never touches hardware directly.
6. **Offline-First:** Zero internet, cloud, or LLM dependencies.
7. **Fail-Closed for New Starts:** Any fault or `RUNNING_STATE_UNKNOWN` denies new start permission.
8. **No Unsafe Shutdown Behavior:** Pi crash, app crash, camera/AI/DB failure, auth timeout, expiry, or post-consumption comm loss NEVER stops a running forklift.
9. **Hardware Abstraction:** Identical `MOD-AUTH` runs against simulator, bench, and production adapters.
10. **Evidence-Based Completion:** Exit gates and adversarial review required for `DONE`.

---

## SECTION 7 — Detailed Phase-Wise Implementation Roadmap

### PHASE 0 — Requirements Freeze and Engineering Readiness
1. **Phase ID:** `PH-00`
2. **Phase Name:** Requirements Freeze and Engineering Readiness
3. **Objective:** Ensure all requirements, architectural invariants, and technical contracts are aligned and unresolved decisions/conflicts are tracked before coding.
4. **Why Necessary:** Prevents building against contradictory or unverified assumptions.
5. **Prerequisites:** [docs/PRD.md](PRD.md) (v1.2.1), [docs/SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional), [docs/TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (v1.0.4), [docs/DECISIONS.md](DECISIONS.md) (v1.0.6), [docs/TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) (v1.0.5), and [AGENTS.md](../AGENTS.md) (v1.0.5).
6. **Detailed Tasks:**
   - [ ] Inspect PRD, System Architecture, Technical Specification, Decision Register, and Testing Strategy completely.
   - [ ] Verify requirement-to-module mapping (`OBJ-*`, `FR-*`, `NFR-*` -> `MOD-*`).
   - [ ] Review unresolved technical decisions (`FG-DEC-012`–`FG-DEC-036` in `docs/DECISIONS.md`: max operator capacity, camera model/mount, detector/recognizer/liveness models, $\tau_{sim}$, $\Delta_{margin}$, tracking tolerance, quality thresholds, auth timeout, auth TTL, controller model/protocol, `forklift_running` semantics, power-mgmt hardware, auto-restart behavior, admin auth, biometric retention, electric forklift interface, and repository license).
   - [ ] Confirm PRD-vs-Architecture alignment (`FR-024`–`FR-029`, `OQ-19`, `NFR-002` cross-reference, and Section 10.1 ER schema parity).
   - [ ] Confirm module boundaries, 4 development environments, prototype-vs-production boundaries, dev/test standards, biometric privacy rules, 15 safety invariants, acceptance-test ownership, and blocker register.
7. **Module Ownership:** All modules (`MOD-*` mapped).
8. **Agent Ownership:** Primary: `Agent 0`; Supporting: `Agents 1–7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** None (Entry Phase).
10. **Expected Deliverables:** Requirements baseline, Technical decision register, Module dependency map, Phase-entry checklist, Safety invariant checklist, Contradiction/gap log.
11. **Unit Tests:** N/A (Documentation/verification phase).
12. **Integration Tests:** N/A.
13. **Security & Safety Checks:** Verify all 15 safety invariants and biometric privacy rules are explicitly baselined.
14. **Acceptance Criteria:** Source documents inspected; conflicts & `FG-DEC-012`–`FG-DEC-035` recorded; no safety-critical assumption silently resolved.
15. **Exit Gate:** **Gate A — Documentation and Requirements Readiness**.
16. **Failure Conditions:** Unresolved contradiction blocking prototype start; missing safety invariant.
17. **Rollback / Recovery:** Hold implementation (`BLOCKED`) until Product Owner / Architect resolves contradiction.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 1 — Repository and Development Environment Setup
1. **Phase ID:** `PH-01`
2. **Phase Name:** Repository and Development Environment Setup
3. **Objective:** Establish a clean, reproducible laptop development environment (`Environment A`).
4. **Why Necessary:** Ensures consistent dependencies, linting, test execution, and strict `.gitignore` biometric/secret hygiene.
5. **Prerequisites:** Under the Project Owner's **Staged Human Approval Policy** (`2026-12-26`), `Environment A` software-only development (`PH-01`–`PH-13`, simulator-only behind `MOD-HAL`) is permitted to proceed while formal human Gate A sign-off (`FG-DEC-001`–`011` `APPROVED`, `GATE-REV-01`/`02` disposition) is deferred to hardware/vehicle stages (`PH-14`–`PH-18`), provided zero `PH-00` contradictions, all `SAFETY-001`–`015` software controls, and zero physical hardware modifications are maintained.
6. **Detailed Tasks:**
   - [ ] Inspect existing repository (`docs/`).
   - [ ] Confirm directory structure (`app/`, `models/`, `tests/`, `scripts/`, `data/`, `deployment/`).
   - [ ] Establish Python 3.10+ virtual environment and dependency pinning (`requirements.txt` / `pyproject.toml`).
   - [ ] Configure linting/formatting (`ruff`/`black`) and `pytest` runner.
   - [ ] Configure `.env.example`, `.gitignore` (excluding `*.db`, `*.sqlite*`, models/images/secrets), `data/` and `models/` conventions, logging conventions, and setup docs.
7. **Module Ownership:** Repository scaffold.
8. **Agent Ownership:** Primary: `Agent 0`; Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-00`.
10. **Expected Deliverables:** Reproducible Python venv, pinned dependencies, lint/test config, `.gitignore`, local setup guide.
11. **Unit Tests:** Smoke tests: Python starts, core packages import, `pytest` runs, config validation runs.
12. **Integration Tests:** Clean-environment reproducibility check.
13. **Security & Safety Checks:** Verify `.gitignore` blocks DBs, images, embeddings, and `.env` secrets from Git.
14. **Acceptance Criteria:** Clean laptop setup reproduces environment and passes smoke tests.
15. **Exit Gate:** Partial **Gate B** (completed with `PH-02` & `PH-03`).
16. **Failure Conditions:** Unpinned dependencies, failing test runner, missing `.gitignore` exclusions.
17. **Rollback / Recovery:** Revert scaffold commits and recreate clean venv.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 2 — Core Application Foundation
1. **Phase ID:** `PH-02`
2. **Phase Name:** Core Application Foundation
3. **Objective:** Build the base application skeleton, configuration validation, structured logging, health checks, and module interfaces.
4. **Why Necessary:** Establishes strict module boundaries and fail-closed startup validation before feature code.
5. **Prerequisites:** `PH-01`.
6. **Detailed Tasks:**
   - [ ] Implement `app/main.py` entrypoint and lifecycle hooks.
   - [ ] Implement Pydantic `BaseSettings` config loading (`build_profile`: `laptop_dev | bench_test | vehicle_prod`) rejecting invalid security-critical configs.
   - [ ] Establish dependency injection/service wiring, structured logging (`MOD-MON` with secret/biometric redaction), exception conventions, module interface protocols, DB init hooks, and `/api/health` foundation.
7. **Module Ownership:** `app/main.py`, `app/config.py`, `MOD-MON` (base).
8. **Agent Ownership:** Primary: `Agent 4`; Supporting: `Agent 0`, `Agent 5`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-01`.
10. **Expected Deliverables:** Application skeleton, Pydantic config contracts, structured logger, health-check foundation.
11. **Unit Tests:** `TEST-UNIT-LOG-01` (redaction), config validation (valid/invalid/prod-bypass rejection).
12. **Integration Tests:** App startup, graceful startup failure on bad config, `/api/health` response.
13. **Security & Safety Checks:** Verify `vehicle_prod` cannot be weakened by dev env vars; logs redact secrets.
14. **Acceptance Criteria:** Base app starts reliably, rejects invalid config, and exposes verifiable health status.
15. **Exit Gate:** Partial **Gate B**.
16. **Failure Conditions:** Circular module imports, unredacted logs, silent config errors.
17. **Rollback / Recovery:** Revert foundation module changes to last green commit.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 3 — Camera Management and Frame Acquisition
1. **Phase ID:** `PH-03`
2. **Phase Name:** Camera Management and Frame Acquisition
3. **Objective:** Implement reliable laptop webcam access, frame timestamping, and disconnect/stale-frame detection.
4. **Why Necessary:** AI and authorization depend on deterministic frame health and immediate fault detection.
5. **Prerequisites:** `PH-02`.
6. **Detailed Tasks:**
   - [ ] Implement `MOD-CAM`: camera discovery, initialization, resolution/FPS config, BGR frame capture, monotonic `timestamp_ns`, `FramePacket` contract.
   - [ ] Implement stale/frozen-frame detection, physical disconnect detection (`CAM_002`), reconnection logic, and clean resource release.
7. **Module Ownership:** `MOD-CAM`.
8. **Agent Ownership:** Primary: `Agent 1`; Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-02`.
10. **Expected Deliverables:** `CameraService`, `FramePacket` & `CameraHealth` contracts, camera diagnostic logging.
11. **Unit Tests:** `TEST-UNIT-CAM-01` (mocked valid, missing, stale, corrupted frames).
12. **Integration Tests:** Laptop webcam capture stability & simulated/physical disconnect (`TEST-ACC-013` camera layer).
13. **Security & Safety Checks:** Frames stay in volatile memory only; disconnect marks health unhealthy.
14. **Acceptance Criteria:** Stable repeated webcam capture; disconnect and stale frames reliably detected without AI models.
15. **Exit Gate:** **Gate B — Laptop Environment Readiness** (completes `PH-01`–`PH-03`).
16. **Failure Conditions:** Unhandled camera exceptions, memory leaks, missed disconnect detection.
17. **Rollback / Recovery:** Fall back to prior `MOD-CAM` tag; isolate driver issues.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 4 — Face Detection and Face Tracking
1. **Phase ID:** `PH-04`
2. **Phase Name:** Face Detection and Face Tracking
3. **Objective:** Detect faces/landmarks (YuNet baseline) and maintain continuous session-bound `track_id` identity across frames.
4. **Why Necessary:** Enforces pipeline order (`Detection -> Tracking -> Quality`) and prevents recognizing one face while passing liveness on another.
5. **Prerequisites:** Gate B (`PH-03`).
6. **Detailed Tasks:**
   - [ ] Evaluate YuNet baseline; implement `MOD-DET` with SHA-256 model verification, bounding boxes, and 5-point landmarks (`DET_001`–`DET_004`).
   - [ ] Implement `MOD-TRK`: `track_id` creation, IoU/landmark association, track continuity, track-loss (`TRK_001`), face-change (`TRK_002`) -> invalidate evidence & restart, multi-face abort (`TRK_003`), session binding, and track expiration.
7. **Module Ownership:** `MOD-DET`, `MOD-TRK`.
8. **Agent Ownership:** Primary: `Agent 1`; Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-03`.
10. **Expected Deliverables:** `FaceDetector`, `FaceTracker`, `DetectionResult` & `TrackState` contracts.
11. **Unit Tests:** `TEST-UNIT-DET-01`, `TEST-UNIT-TRK-01` (0/1/2 faces, movement, enter/leave, track swap, track loss, camera interruption).
12. **Integration Tests:** Live webcam multi-frame tracking continuity & swap invalidation.
13. **Security & Safety Checks:** SHA-256 model check enforced; track swap/loss invalidates prior evidence.
14. **Acceptance Criteria:** Reliably detects and maintains the same `track_id` across valid frames; rejects multi-face and face-swap sequences.
15. **Exit Gate:** Partial **Gate C**.
16. **Failure Conditions:** Quality assessment placed before detection; track swap not invalidating evidence.
17. **Rollback / Recovery:** Revert detector/tracker parameters to baseline; log `FG-DEC-015` calibration gap.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 5 — Frame Quality Assessment and Face Preprocessing
1. **Phase ID:** `PH-05`
2. **Phase Name:** Frame Quality Assessment and Face Preprocessing
3. **Objective:** Gate out unsuitable frames after detection/tracking and produce deterministic aligned crops.
4. **Why Necessary:** Prevents blurry, dark, occluded, or misaligned faces from degrading recognition or liveness.
5. **Prerequisites:** `PH-04`.
6. **Detailed Tasks:**
   - [ ] Implement `MOD-QUA`: blur (Laplacian variance), brightness bounds, minimum face pixel size, pose bounds, visibility/occlusion checks (`QUA_001`–`QUA_004`).
   - [ ] Implement `MOD-ALN`: 5-point landmark similarity transform, 112x112 crop, normalization, `preprocessing_version` tagging (`ALN_001`).
7. **Module Ownership:** `MOD-QUA`, `MOD-ALN`.
8. **Agent Ownership:** Primary: `Agent 1`; Supporting: `Agent 2`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-04`.
10. **Expected Deliverables:** `FrameValidator`, `FaceAligner`, `QualityResult` & `AlignedFace` contracts.
11. **Unit Tests:** `TEST-UNIT-QUA-01`, `TEST-UNIT-ALN-01` (blur, dark, bright, small face, pose, occlusion, valid image, deterministic alignment).
12. **Integration Tests:** Pipeline order `Detection -> Tracking -> Quality -> Alignment` verified on live/recorded streams.
13. **Security & Safety Checks:** Unsuitable frames discarded before recognition/liveness; `preprocessing_version` recorded.
14. **Acceptance Criteria:** Only quality-approved, consistently aligned crops proceed downstream.
15. **Exit Gate:** Partial **Gate C** (completed with `PH-07` & `PH-08`).
16. **Failure Conditions:** Quality running before detection; inconsistent alignment between enrollment and auth.
17. **Rollback / Recovery:** Adjust `TBD` quality thresholds in config and re-run `TEST-UNIT-QUA-01`.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 6 — Operator Enrollment and Biometric Database
1. **Phase ID:** `PH-06`
2. **Phase Name:** Operator Enrollment and Biometric Database
3. **Objective:** Implement SQLite (WAL) schema and complete unbounded operator enrollment lifecycle with permanent non-reusable IDs.
4. **Why Necessary:** Recognition and matching cannot be meaningfully tested without enrolled templates and local persistence.
5. **Prerequisites:** `PH-02`, `PH-05`.
6. **Detailed Tasks:**
   - [ ] Implement SQLite schema (`operators`, `face_templates`, `authentication_events`, `system_events`, `admin_users`, `schema_migrations`) with WAL mode (`PRAGMA journal_mode=WAL;`), `PRAGMA synchronous=FULL;` on every SQLite connection, `PRAGMA foreign_keys=ON`, and startup `PRAGMA integrity_check`.
   - [ ] Implement `MOD-REPO` & `MOD-ENR`: permanent non-reusable `operator_id` (no 4-operator limit; 4 is only an example), enrollment sessions, multi-sample quality-gated capture, embedding storage with `model_version` & `preprocessing_version`, duplicate check, completion, cancellation, re-enrollment, deactivation, reactivation, removal (purging `face_templates`), and model-version mismatch flagging.
7. **Module Ownership:** `MOD-ENR`, `MOD-REPO`, `database/`.
8. **Agent Ownership:** Primary: `Agent 2` (`MOD-ENR`), `Agent 5` (`database/`, `MOD-REPO`); Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-02`, `PH-05`.
10. **Expected Deliverables:** `EnrollmentService`, `OperatorRepo`, `TemplateRepo`, SQLite migrations, enrollment lifecycle.
11. **Unit Tests:** `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01`, `TEST-UNIT-DB-01` (valid/invalid/poor-quality/duplicate enrollment, re-enrollment, deactivate, reactivate, remove + ID non-reuse, multi-template, version mismatch, DB fault).
12. **Integration Tests:** `TEST-INT-002` (enrollment-to-preprocessing consistency), `TEST-INT-006` (DB transactions).
13. **Security & Safety Checks:** Consent required (`consent_recorded == 1`); templates encrypted/protected; raw images discarded; `Inactive` operators retained for `OPERATOR_INACTIVE` identification.
14. **Acceptance Criteria:** Operators can be enrolled (unbounded), managed, and retrieved reliably; removed IDs are never reused.
15. **Exit Gate:** Pre-recognition enrollment readiness.
16. **Failure Conditions:** Fixed 4-operator cap, reused `operator_id`, raw images retained indefinitely, unencrypted/unprotected DB.
17. **Rollback / Recovery:** Restore pre-migration SQLite backup; roll back migration script.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 7 — Face Recognition and Identity Matching
1. **Phase ID:** `PH-07`
2. **Phase Name:** Face Recognition and Identity Matching
3. **Objective:** Implement SFace embedding extraction, all-enrolled operator matching, margin checks, and calibration procedures.
4. **Why Necessary:** Produces calibrated identity evidence while explicitly rejecting unknown, inactive, and ambiguous matches.
5. **Prerequisites:** `PH-05`, `PH-06`.
6. **Detailed Tasks:**
   - [ ] Evaluate SFace baseline (with SHA-256 verification); implement `MOD-REC` L2-normalized embedding extraction and cosine similarity.
   - [ ] Retrieve templates for **all** enrolled operators (`Active` and `Inactive`), aggregate per-operator scores, rank best ($S_1$) and second-best ($S_2$), enforce $\tau_{sim}$ (`TBD`) and margin $\Delta_{margin}$ (`TBD`), flag `INACTIVE_MATCH` (`AUT_001`), and reject unknown/ambiguous matches (`REC_001`, `REC_002`).
   - [ ] Establish genuine/impostor calibration dataset (supplementing 4-person example with extended impostor set and max-operator-count scale test `TEST-ACC-022`).
7. **Module Ownership:** `MOD-REC`, `MOD-REPO` (matching query).
8. **Agent Ownership:** Primary: `Agent 2`; Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-05`, `PH-06`.
10. **Expected Deliverables:** `FaceRecognizer`, `RecognitionEvidence` contract, threshold config, calibration report template.
11. **Unit Tests:** `TEST-UNIT-REC-01` (genuine, unknown, similar-looking, inactive, multi-template, ambiguous, empty DB, DB unavailable, model unavailable).
12. **Integration Tests:** `TEST-INT-001` (recognition stage), `TEST-ACC-001`–`TEST-ACC-003`, `TEST-ACC-022`.
13. **Security & Safety Checks:** Returns evidence only (never authorization); inactive operators never authorized; no hardcoded unvalidated thresholds; separate FAR/FRR/GAR/accuracy/latency metrics reported.
14. **Acceptance Criteria:** Reproducible identity evidence; unknown, inactive, and ambiguous matches reliably rejected.
15. **Exit Gate:** Partial **Gate C**.
16. **Failure Conditions:** Filtering out `Inactive` operators before matching; claiming production security from a 4-person dataset alone.
17. **Rollback / Recovery:** Revert model/threshold config; mark `FG-DEC-013`/`FG-DEC-017` open.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 8 — Liveness and Presentation-Attack Detection
1. **Phase ID:** `PH-08`
2. **Phase Name:** Liveness and Presentation-Attack Detection
3. **Objective:** Evaluate, integrate, and bind a dedicated anti-spoofing model to the **same tracked face and corresponding frames** as recognition.
4. **Why Necessary:** Prevents printed photo, phone screen, and video replay attacks; enforces same-track anti-swap security.
5. **Prerequisites:** `PH-04`, `PH-05`.
6. **Detailed Tasks:**
   - [ ] Evaluate candidate dedicated anti-spoofing ONNX models (no blink-only detector); document provisional selection and license.
   - [ ] Implement `MOD-LIV`: multi-frame inference bound strictly to `(session_id, track_id, frame_ids)` matching `MOD-REC`; reject mismatched tracks/sessions (`LIV_003`); handle insufficient evidence (`LIV_002`), timeout, and model faults (`LIV_004`).
   - [ ] Prepare physical spoof-test dataset (printed photos, phone photos, replay videos) and measure APCER/BPCER.
7. **Module Ownership:** `MOD-LIV`.
8. **Agent Ownership:** Primary: `Agent 3`; Supporting: `Agent 1`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-04`, `PH-05`.
10. **Expected Deliverables:** `LivenessDetector`, `LivenessEvidence` contract, model evaluation report, spoof attack-test report.
11. **Unit Tests:** `TEST-UNIT-LIV-01` (same-track validation, `LIV_003` mismatch rejection, insufficient frames, model fault).
12. **Integration Tests:** `TEST-INT-003` (recognition + liveness same-`track_id`/same-frame enforcement; track-change invalidation).
13. **Security & Safety Checks:** Printed photo, phone photo, and video replay tested (`TEST-SEC-001`–`TEST-SEC-003`, `TEST-ACC-010`–`TEST-ACC-012`); never combine recognition from one person with liveness from another.
14. **Acceptance Criteria:** Liveness rejects tested spoofs and rejects any track/session mismatch.
15. **Exit Gate:** **Gate C — AI Pipeline Readiness** (completes `PH-04`–`PH-08`).
16. **Failure Conditions:** Blink-only liveness; mismatched track/frame evaluation; unvalidated spoof acceptance.
17. **Rollback / Recovery:** Hold Gate C (`NO-GO`); evaluate alternative anti-spoofing model (`FG-DEC-014`).
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 9 — Authentication Session and Deterministic Authorization Engine
1. **Phase ID:** `PH-09`
2. **Phase Name:** Authentication Session and Deterministic Authorization Engine
3. **Objective:** Combine all verified evidence into the deterministic 11-state FSM and session manager for new start permission.
4. **Why Necessary:** Enforces all 13 mandatory authorization conditions, `DENIED` vs. `EXPIRED` semantics, and fail-closed safety.
5. **Prerequisites:** Gate C (`PH-07`, `PH-08`).
6. **Detailed Tasks:**
   - [ ] Implement `MOD-SESS`: UUID `session_id`, lifecycle, max ignition wait (`DENIED` on timeout), `AUTHORIZED` TTL (`EXPIRED` only if unused), duplicate request prevention, evidence invalidation, replay prevention, cleanup.
   - [ ] Implement `MOD-AUTH`: 11-state FSM (`IDLE` through `EXPIRED`), deterministic evaluation of all 13 conditions (including `forklift_running == NOT_RUNNING`, same-`track_id` recognition + liveness, `Active` status, system & controller health), `AuthorizationDecision` contract, and audit event generation.
7. **Module Ownership:** `MOD-SESS`, `MOD-AUTH`.
8. **Agent Ownership:** Primary: `Agent 4`; Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-06`, `PH-07`, `PH-08`.
10. **Expected Deliverables:** `SessionManager`, `AuthEngine`, 11-state FSM, `AuthorizationDecision` contract, FSM test suite.
11. **Unit Tests:** `TEST-UNIT-AUTH-01`, `TEST-UNIT-SESS-01` (all 11 states, 13 conditions, `DENIED` on verification timeout, `EXPIRED` only on unused `AUTHORIZED`, no old-session reuse, `RUNNING` blocks new auth, faults never authorize).
12. **Integration Tests:** `TEST-INT-001`, `TEST-INT-005` (with mocked `forklift_running`).
13. **Security & Safety Checks:** No LLM/probabilistic decision-making; no failure grants start; no decision stops a running forklift.
14. **Acceptance Criteria:** Complete deterministic authorization works independently of real vehicle hardware.
15. **Exit Gate:** **Gate D — Authorization Readiness**.
16. **Failure Conditions:** Fail-open path; `EXPIRED` used for verification timeout; `Inactive` operator authorized.
17. **Rollback / Recovery:** Revert FSM/session changes; block Gate D until all 11 states pass `TEST-UNIT-AUTH-01`.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 10 — Hardware Abstraction and Software Ignition Simulator
1. **Phase ID:** `PH-10`
2. **Phase Name:** Hardware Abstraction and Software Ignition Simulator
3. **Objective:** Implement `MOD-HAL` (`InterlockPort`) and the Software Ignition Simulator to validate controller, expiry, and `forklift_running` flows on Laptop.
4. **Why Necessary:** Proves start-permission-only controller semantics, independent expiry, and running-state safety before touching hardware.
5. **Prerequisites:** Gate D (`PH-09`).
6. **Detailed Tasks:**
   - [ ] Implement `MOD-HAL` (`InterlockPort` contract): `request_start_authorization`, `read_controller_health`, `read_forklift_running`, `read_consumption_status`, `read_expiry_status`.
   - [ ] Implement `SimulatorAdapter`: simulate start requests, controller ack, independent controller-side expiry timer, single-use consumption (`NOT_RUNNING` -> `PENDING` -> `AUTHORIZED` -> `RUNNING`), `RUNNING_STATE_UNKNOWN`, duplicate/stale command rejection, controller fault/timeout, and Pi-comm-loss after consumption.
7. **Module Ownership:** `MOD-HAL`, `hardware/simulator.py`.
8. **Agent Ownership:** Primary: `Agent 6`; Supporting: `Agent 4`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-09`.
10. **Expected Deliverables:** `InterlockPort` interface, `SimulatorAdapter`, `forklift_running` 5-state simulator, controller fault tests.
11. **Unit Tests:** `TEST-UNIT-HAL-01`, `TEST-UNIT-RUN-01` (debounce, `RUNNING_STATE_UNKNOWN` fail-closed, independent expiry).
12. **Integration Tests:** `TEST-INT-004`, `TEST-INT-005`, `TEST-INT-007` (single start permitted, expired rejected, no reuse, Pi crash/comm loss after consumption does not stop running forklift, no new auth while `RUNNING` or `RUNNING_STATE_UNKNOWN`).
13. **Security & Safety Checks:** Verify zero physical wiring; verify controller never acts as a shutdown switch.
14. **Acceptance Criteria:** Full laptop authentication-to-simulated-start lifecycle operates end-to-end without hardware.
15. **Exit Gate:** Pre-dashboard simulation verification.
16. **Failure Conditions:** Simulator allows duplicate start, extends expiry on Pi fault, or stops simulated running forklift.
17. **Rollback / Recovery:** Fix `SimulatorAdapter`/`MOD-HAL` contract before proceeding to `PH-11`.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 11 — Database, API and Administrator Dashboard Integration
1. **Phase ID:** `PH-11`
2. **Phase Name:** Database, API and Administrator Dashboard Integration
3. **Objective:** Integrate FastAPI endpoints, admin RBAC, and the operational Streamlit dashboard with build-profile API restrictions.
4. **Why Necessary:** Provides operators/admins with local management and auditability while enforcing `vehicle_prod` API security.
5. **Prerequisites:** `PH-06`, `PH-10`.
6. **Detailed Tasks:**
   - [ ] Finalize `MOD-REPO` and implement FastAPI routes (`/api/health`, `/api/system/status`, `/api/operators*`, `/api/enrollment/*`, `/api/authentication/*`, `/api/events*`, `/api/diagnostics`) with Pydantic v2 schemas.
   - [ ] Implement admin authentication (Argon2id/bcrypt + JWT RBAC) and **router-level disablement of `POST /api/authentication/start` when `build_profile == "vehicle_prod"`** (no env bypass).
   - [ ] Implement Streamlit Dashboard: Overview (system, camera, AI, controller, `forklift_running`, power/override status), Operator Management, Auth History (with denial reasons), Diagnostics.
7. **Module Ownership:** `api/`, `dashboard/`, `MOD-REPO`.
8. **Agent Ownership:** Primary: `Agent 4` (`api/`), `Agent 5` (`dashboard/`, `MOD-REPO`); Supporting: `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-06`, `PH-10`.
10. **Expected Deliverables:** FastAPI backend, Streamlit dashboard, admin RBAC, build-profile API restriction tests.
11. **Unit Tests:** `TEST-UNIT-API-01` (Pydantic validation, RBAC, `vehicle_prod` router omits `POST /api/authentication/start`).
12. **Integration Tests:** `TEST-INT-008` (`POST /api/authentication/start` available in `laptop_dev`, unavailable/`404` in `vehicle_prod`), full dashboard CRUD & log viewing.
13. **Security & Safety Checks:** `TEST-SEC-004`, `TEST-SEC-011`, `TEST-SEC-012` (no dashboard bypass of hardware ignition trigger in `vehicle_prod`).
14. **Acceptance Criteria:** Admins manage operators and inspect diagnostics/logs offline without bypassing auth architecture.
15. **Exit Gate:** Pre-hardening integration complete.
16. **Failure Conditions:** `POST /api/authentication/start` reachable in `vehicle_prod`; unauthenticated admin endpoints.
17. **Rollback / Recovery:** Disable failing route/UI view; block `PH-12` until `TEST-SEC-012` passes.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 12 — Security, Privacy and Reliability Hardening
1. **Phase ID:** `PH-12`
2. **Phase Name:** Security, Privacy and Reliability Hardening
3. **Objective:** Harden the complete laptop application against security, privacy, and reliability defects before RPi 5 migration.
4. **Why Necessary:** Ensures zero critical security or biometric-privacy flaws are carried onto edge hardware.
5. **Prerequisites:** `PH-11`.
6. **Detailed Tasks:**
   - [ ] Audit Argon2id/bcrypt hashing, RBAC, template encryption/permissions, input validation, config validation, SHA-256 model checks, SQLite integrity & encrypted backup/restore, audit log redaction, dependency vulnerabilities (`pip-audit`), and file permissions.
   - [ ] Execute replay, status-manipulation, unauthorized enrollment, model-replacement, and DB-corruption recovery tests.
7. **Module Ownership:** Cross-cutting (`api/`, `database/`, `MOD-MON`, `MOD-AUTH`).
8. **Agent Ownership:** Primary: `Agent 5`; Supporting: `Agent 4`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-11`.
10. **Expected Deliverables:** Security review report, Privacy review report, Reliability/backup report, Remediation register.
11. **Unit Tests:** `TEST-UNIT-DB-01`, `TEST-UNIT-LOG-01` regression.
12. **Integration Tests:** `TEST-SEC-001`–`TEST-SEC-012`, `TEST-FAULT-004`–`TEST-FAULT-005` (DB recovery).
13. **Security & Safety Checks:** Zero plaintext passwords, zero raw biometrics in logs/Git, zero `vehicle_prod` API exposure.
14. **Acceptance Criteria:** Zero unresolved critical security/privacy defects; residual risks documented and approved.
15. **Exit Gate:** Pre-acceptance hardening complete.
16. **Failure Conditions:** Any open critical vulnerability, leaked biometric data, or unverified backup/restore.
17. **Rollback / Recovery:** Remediate defect and re-run `TEST-SEC-*` suite before `PH-13`.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 13 — Full Laptop Integration and Acceptance Testing
1. **Phase ID:** `PH-13`
2. **Phase Name:** Full Laptop Integration and Acceptance Testing
3. **Objective:** Prove the complete laptop prototype works end-to-end across all functional, AI, security, fault-injection, and recovery scenarios.
4. **Why Necessary:** Gates migration to Raspberry Pi 5 so hardware debugging is never mixed with basic software bugs.
5. **Prerequisites:** `PH-12`.
6. **Detailed Tasks:**
   - [ ] Execute complete end-to-end test suite on `laptop_dev`: enrollment -> recognition -> same-track liveness -> `MOD-AUTH` -> `SimulatorAdapter` -> `forklift_running` -> audit logging.
   - [ ] Execute `TEST-ACC-001`–`TEST-ACC-022` (adapted for Env A simulator), `TEST-INT-001`–`TEST-INT-008`, `TEST-SEC-001`–`TEST-SEC-012`, and `TEST-FAULT-001`–`TEST-FAULT-011`.
7. **Module Ownership:** Full system (`Env A`).
8. **Agent Ownership:** Primary: `Agent 7`; Supporting: `Agents 0–6`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-12`.
10. **Expected Deliverables:** Laptop Prototype Acceptance Test Report (functional, integration, AI/ML, security, privacy, fault-injection, performance, recovery).
11. **Unit Tests:** Full `TEST-UNIT-*` regression green.
12. **Integration Tests:** Full `TEST-INT-001`–`TEST-INT-008` green.
13. **Security & Safety Checks:** Verify same-track recognition/liveness, multi-face rejection, track-change invalidation, expiry, single-use, `RUNNING` protection, and no simulated shutdown after consumption.
14. **Acceptance Criteria:** 100% of Laptop Prototype Acceptance criteria pass. *(Passing on laptop does NOT prove RPi performance or vehicle safety.)*
15. **Exit Gate:** **Gate E — Laptop Prototype Acceptance**.
16. **Failure Conditions:** Any failed safety invariant, skipped test, or unlogged auth event.
17. **Rollback / Recovery:** Hold Gate E (`NO-GO`); fix defect in affected phase and re-run full regression.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 14 — Raspberry Pi 5 Hardware Preparation and Benchmarking
1. **Phase ID:** `PH-14`
2. **Phase Name:** Raspberry Pi 5 Hardware Preparation and Benchmarking
3. **Objective:** Port the validated application to Raspberry Pi 5 (`Environment B`) and empirically benchmark AI runtimes, memory, CPU, and thermals.
4. **Why Necessary:** Laptop benchmarks do not predict ARM64 RPi 5 latency or thermal throttling.
5. **Prerequisites:** Gate E (`PH-13`).
6. **Detailed Tasks:**
   - [ ] Confirm RPi 5 hardware tier (4/8 GB RAM), industrial storage, cooling, regulated power supply, and camera interface (CSI vs. USB).
   - [ ] Install Raspberry Pi OS 64-bit, Python venv, and OpenCV.
   - [ ] Benchmark YuNet (vs. SCRFD), SFace (vs. ArcFace), and selected liveness model comparing **OpenCV DNN vs. ONNX Runtime**; measure avg/P95 latency, CPU %, RAM MB, sustained SoC temperature, thermal throttling, max-operator-count scaling, and SQLite performance.
7. **Module Ownership:** `deployment/raspberry_pi/`, `MOD-DET`, `MOD-REC`, `MOD-LIV`.
8. **Agent Ownership:** Primary: `Agent 6`; Supporting: `Agent 1`, `Agent 2`, `Agent 3`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-13`.
10. **Expected Deliverables:** RPi 5 Hardware Baseline, Model Compatibility Report, Benchmark Report, Runtime Selection, Bottleneck Report.
11. **Unit Tests:** Native ARM64 `TEST-UNIT-*` execution.
12. **Integration Tests:** Sustained 30-min RPi 5 inference & DB soak test.
13. **Security & Safety Checks:** Verify SHA-256 model checks and zero thermal-throttling hang.
14. **Acceptance Criteria:** All required models run reliably on RPi 5 within agreed/documented thermal and latency bounds, or approved model adjustments recorded.
15. **Exit Gate:** Pre-service-deployment RPi benchmark sign-off.
16. **Failure Conditions:** Severe thermal throttling, OOM, or unacceptable latency on ARM64.
17. **Rollback / Recovery:** Switch inference runtime/model candidate (`FG-DEC-012`–`014`, `FG-DEC-019`) and re-benchmark.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 15 — Raspberry Pi Application Deployment and Recovery
1. **Phase ID:** `PH-15`
2. **Phase Name:** Raspberry Pi Application Deployment and Recovery
3. **Objective:** Deploy ForkliftGuard on RPi 5 as an offline `systemd` service with power-management safe shutdown and hardware-driven automatic restart.
4. **Why Necessary:** Ensures unattended edge reliability, DB integrity, and zero stale authorization after power loss or safe shutdown.
5. **Prerequisites:** `PH-14`.
6. **Detailed Tasks:**
   - [ ] Deploy app, verified models, SQLite on industrial storage, camera, FastAPI, dashboard access, `systemd` unit + watchdog, and structured logs.
   - [ ] Integrate `MOD-PWR` with power-management hardware: low-battery warning (`PWR_001`), graceful safe shutdown (`PWR_002`), and **hardware-driven automatic restart when stable power returns** (not depending on crashed app).
   - [ ] Verify reboot recovery: reconcile `forklift_running`, run `PRAGMA integrity_check`, check camera/models/controller health, **invalidate all old sessions, never reuse old authorizations**, and require a fresh valid start request.
7. **Module Ownership:** `MOD-PWR`, `deployment/service/`, `app/main.py`.
8. **Agent Ownership:** Primary: `Agent 6`; Supporting: `Agent 4`, `Agent 5`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-14`.
10. **Expected Deliverables:** `systemd` deployment package, Power-management & auto-restart validation report, Offline & cold-boot recovery report.
11. **Unit Tests:** `TEST-UNIT-PWR-01`.
12. **Integration Tests:** `TEST-INT-009`, `TEST-FAULT-006`, `TEST-FAULT-007`, `TEST-FAULT-012`, `TEST-FAULT-013` (repeated cold boots, power-cut WAL recovery, auto-restart after safe shutdown, zero stale auth reuse).
13. **Security & Safety Checks:** Network-disabled offline test; `vehicle_prod` API restriction verified on target OS.
14. **Acceptance Criteria:** RPi 5 runs autonomously offline and recovers cleanly from crashes, power loss, and safe shutdowns without reusing stale authorizations.
15. **Exit Gate:** **Gate F — Raspberry Pi Readiness**.
16. **Failure Conditions:** Auto-restart depends on crashed app; DB corruption on power cut; stale authorization survives reboot.
17. **Rollback / Recovery:** Roll back deployment bundle; hold Gate F (`NO-GO`) until `TEST-FAULT-012`/`TEST-FAULT-013` pass.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 16 — Approved Hardware-Bench Integration
1. **Phase ID:** `PH-16`
2. **Phase Name:** Approved Hardware-Bench Integration
3. **Objective:** Validate `MOD-HAL` against an approved physical interlock controller on an isolated engineering bench (`Environment C`).
4. **Why Necessary:** Proves electrical isolation, independent controller-side expiry, `forklift_running`, and parallel override before any vehicle contact.
5. **Prerequisites:** Gate F (`PH-15`), controller selected, qualified electrical engineering review, approved isolated interface & bench test procedure.
6. **Detailed Tasks:**
   - [ ] Validate isolated communication, start-request input, `request_start_authorization`, controller ack, **controller-side independent expiry**, single-use consumption, duplicate/stale command rejection, `forklift_running` input & `RUNNING_STATE_UNKNOWN` handling.
   - [ ] Validate Pi crash before consumption (expiry still enforced by controller), Pi crash after consumption (running state uninterrupted), controller comm loss/restart, parallel supervisor override (`TEST-ACC-020`), OEM interlock preservation at bench level, and power-mgmt auto-restart.
7. **Module Ownership:** `MOD-HAL` (`BenchAdapter` / `ProductionAdapter`).
8. **Agent Ownership:** Primary: `Agent 6`; Supporting: `Agent 4`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer`.
9. **Dependencies:** `PH-15`.
10. **Expected Deliverables:** Hardware-Bench Validation Report, Controller expiry & isolation proof, Parallel override bench log.
11. **Unit Tests:** `TEST-UNIT-HAL-01`, `TEST-UNIT-RUN-01` against hardware driver.
12. **Integration Tests:** `TEST-INT-004`, `TEST-INT-005`, `TEST-FAULT-008`–`TEST-FAULT-011` on physical bench.
13. **Security & Safety Checks:** Prove controller expiry and Pi failure NEVER interrupt a running forklift state; simulator tests do not substitute for bench electrical safety.
14. **Acceptance Criteria:** 100% of approved bench test cases pass.
15. **Exit Gate:** **Gate G — Hardware-Bench Approval**.
16. **Failure Conditions:** Controller depends on Pi for expiry; running state interrupted on Pi crash; unsafe GPIO wiring.
17. **Rollback / Recovery:** Disconnect bench controller; remediate firmware/interface and re-test.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 17 — Controlled Vehicle Integration Readiness
1. **Phase ID:** `PH-17`
2. **Phase Name:** Controlled Vehicle Integration Readiness
3. **Objective:** Complete all OEM, electrical, functional-safety, cybersecurity, and procedural approvals prior to touching any forklift (`Environment D` gate).
4. **Why Necessary:** Physical vehicle modification without OEM and qualified engineering sign-off is unsafe and prohibited.
5. **Prerequisites:** Gate G (`PH-16`), OEM interface docs, qualified electrical/safety/cyber/privacy reviews.
6. **Detailed Tasks:**
   - [ ] Review exact forklift model & OEM docs; confirm **electric vs. IC forklift** start-permission architecture (`FG-DEC-029`).
   - [ ] Confirm isolated `forklift_running` tap, OEM interlocks in circuit, parallel supervisor override design, failure/power-loss/restart behavior, vehicle test conditions, integration procedure, and **rollback/removal procedure**.
   - [ ] Obtain formal written sign-offs from OEM, Electrical Engineer, Industrial Safety Engineer, and Cybersecurity/Privacy leads.
7. **Module Ownership:** Integration & Safety Governance Package.
8. **Agent Ownership:** Primary: `Agent 0` & `Agent 6`; Supporting: `Agent 5`, `Agent 7`; Reviewer: `Independent Adversarial Reviewer` + External OEM/Safety Authorities.
9. **Dependencies:** `PH-16`.
10. **Expected Deliverables:** OEM-approved integration package, Electrical schematic sign-off, Hazard analysis, Approved vehicle test plan, Approved rollback/removal procedure.
11. **Unit Tests:** N/A (Approval & readiness gate).
12. **Integration Tests:** N/A (Bench already passed in `PH-16`).
13. **Security & Safety Checks:** Enforce zero direct RPi GPIO-to-starter wiring, zero OEM interlock bypass, zero abrupt running-forklift shutdown, `vehicle_prod` API disabled.
14. **Acceptance Criteria:** Formal written approvals exist for all prerequisites. *If approvals are unavailable, the project stops at Environment C (Hardware Bench).*
15. **Exit Gate:** **Gate H — Vehicle Integration Authorization**.
16. **Failure Conditions:** Missing OEM or safety approval; unresolved electric forklift interface.
17. **Rollback / Recovery:** Remain at Gate G (Hardware Bench) until approvals are obtained.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

### PHASE 18 — Controlled Vehicle Validation and Final Handover
1. **Phase ID:** `PH-18`
2. **Phase Name:** Controlled Vehicle Validation and Final Handover
3. **Objective:** Execute approved controlled vehicle validation tests and deliver final operational, maintenance, and recovery handover.
4. **Why Necessary:** Proves end-to-end compliance on the actual target forklift under controlled conditions before release.
5. **Prerequisites:** Gate H (`PH-17`) formal written authorization.
6. **Detailed Tasks:**
   - [ ] Follow approved integration procedure and pre-operation inspection.
   - [ ] Validate normal start permission, unauthorized/inactive/liveness denial, independent controller expiry, `forklift_running` behavior, comm loss, post-start failure non-interruption, power-mgmt auto-restart, parallel supervisor override under approved procedure, and OEM interlock preservation.
   - [ ] Resolve defects, record all test results, obtain final sign-offs, and prepare maintenance, deployment, and recovery documentation.
7. **Module Ownership:** Full Production System (`vehicle_prod`).
8. **Agent Ownership:** Primary: `Agent 0`, `Agent 6`, `Agent 7`; Supporting: `Agents 1–5`; Reviewer: `Independent Adversarial Reviewer` + OEM/Safety Sign-off.
9. **Dependencies:** `PH-17`.
10. **Expected Deliverables:** Validated application, Approved deployment config, Vehicle test reports, Model/Security/Safety reviews, OEM approval record, Maintenance & recovery runbooks, Final release record.
11. **Unit Tests:** Full regression archive.
12. **Integration Tests:** Controlled vehicle validation suite (Tier 3).
13. **Security & Safety Checks:** Verify all 15 safety invariants on the physical vehicle under controlled test conditions.
14. **Acceptance Criteria:** All controlled validation tests pass with zero unresolved critical defects and all formal sign-offs recorded.
15. **Exit Gate:** **Gate I — Final Release Approval**.
16. **Failure Conditions:** Any safety invariant violation, OEM interlock failure, or unresolved critical defect.
17. **Rollback / Recovery:** Execute approved Phase 17 rollback/removal procedure to restore forklift to OEM baseline.
18. **Estimated Effort:** `TBD — estimate after resource and hardware assessment`.

---

## SECTION 8 — Phase Dependency Graph

```mermaid
flowchart LR
    P0["PH-00: Req Freeze"] -->|"Gate A"| P1["PH-01: Repo & Env A"]
    P1 --> P2["PH-02: App Foundation"]
    P2 --> P3["PH-03: Camera Mgr"]
    P3 -->|"Gate B"| P4["PH-04: Detect & Track"]
    P4 --> P5["PH-05: Quality & Align"]
    P5 --> P6["PH-06: Enroll & DB"]
    P6 --> P7["PH-07: Recognition"]
    P5 --> P8["PH-08: Liveness"]
    P7 --> P9["PH-09: Auth & Session"]
    P8 -->|"Gate C"| P9
    P9 -->|"Gate D"| P10["PH-10: HAL & Simulator"]
    P10 --> P11["PH-11: API & Dashboard"]
    P11 --> P12["PH-12: Hardening"]
    P12 --> P13["PH-13: Laptop Accept"]
    P13 -->|"Gate E"| P14["PH-14: RPi 5 Benchmark"]
    P14 --> P15["PH-15: RPi Deploy & Pwr"]
    P15 -->|"Gate F"| P16["PH-16: Bench Integration"]
    P16 -->|"Gate G"| P17["PH-17: Vehicle Readiness"]
    P17 -->|"Gate H"| P18["PH-18: Vehicle Validation"]
    P18 -->|"Gate I"| DONE["Release"]
```

**Safe Parallel Workstreams (without violating blocking dependencies):**
- During `PH-01`–`PH-03`: SQLite schema review, Streamlit dashboard wireframes, security threat-model prep, and AI benchmark dataset curation.
- During `PH-06`–`PH-07`: `MOD-LIV` candidate model evaluation (`PH-08`) can begin once `PH-05` completes, converging at **Gate C**.
- During `PH-04`–`PH-09`: `Agent 7` prepares `TEST-UNIT-*`, `TEST-INT-*`, `TEST-SEC-*`, and `TEST-FAULT-*` test harnesses against agreed interfaces (`IF-01`–`IF-14`).

---

## SECTION 9 — Multi-Agent Engineering Execution Plan

| Agent Role | Core Responsibilities |
|---|---|
| **Agent 0 — Principal Integrator / Engineering Lead** | Owns architecture compliance, assigns module ownership, resolves interface conflicts, maintains phase tracker, enforces dependencies, prevents scope creep, approves phase exit evidence (never marks `DONE` without test evidence). |
| **Agent 1 — Camera & CV Engineer** | `MOD-CAM`, `MOD-DET`, `MOD-TRK`, `MOD-QUA`, `MOD-ALN`. |
| **Agent 2 — Recognition & Enrollment Engineer** | `MOD-ENR`, `MOD-REC`, cosine similarity, multi-template ranking, ambiguity handling, calibration. |
| **Agent 3 — Liveness & Anti-Spoofing Engineer** | `MOD-LIV`, presentation-attack datasets, multi-frame spoof inference, same-track/same-frame binding. |
| **Agent 4 — Backend & Authorization Engineer** | FastAPI `api/`, `MOD-SESS`, `MOD-AUTH` (11-state FSM), `vehicle_prod` API restriction, internal service wiring. |
| **Agent 5 — Database, Security & Dashboard Engineer** | SQLite `database/`, `MOD-REPO`, migrations, admin RBAC, privacy controls, `MOD-MON` audit logs, Streamlit `dashboard/`. |
| **Agent 6 — Embedded & Hardware Integration Engineer** | RPi 5 prep, `MOD-HAL`, `SimulatorAdapter` / `BenchAdapter` / `ProductionAdapter`, `forklift_running`, `MOD-PWR` + auto-restart, bench validation. |
| **Agent 7 — QA, Test Automation & Reliability Engineer** | `TEST-UNIT-*`, `TEST-INT-*`, `TEST-SEC-*`, `TEST-FAULT-*`, AI metrics (FAR/FRR/GAR/APCER), RPi benchmarking, regression & acceptance evidence. |
| **Independent Adversarial Reviewer** | Separate from implementation agents; audits deliverables for contradictions, unsafe auth paths, API exposure, same-track violations, `forklift_running` / controller expiry flaws, reboot recovery gaps; rejects incomplete phases. |

---

## SECTION 10 — Agent Coordination Rules

1. Agent 0 assigns ownership before work starts.
2. Every module has one primary owner.
3. Public interfaces (`IF-01`–`IF-14`) are agreed upon before dependent parallel work.
4. Agents must not independently redefine shared data contracts.
5. Agents must not modify files owned by another agent without coordination.
6. All integration work is reviewed by Agent 0.
7. Every phase must produce an associated test report.
8. Failed tests must be reported honestly.
9. No agent may weaken safety requirements to make a test pass.
10. The Independent Adversarial Reviewer verifies completed work independently.
11. Shared changes are integrated incrementally.
12. No phase may be marked `DONE` without exit-gate evidence.

| Module | Primary Agent | Supporting Agent | Reviewer |
|---|---|---|---|
| `MOD-CAM`, `MOD-DET`, `MOD-TRK`, `MOD-QUA`, `MOD-ALN` | Agent 1 | Agent 7 | Independent Adversarial Reviewer |
| `MOD-ENR`, `MOD-REC` | Agent 2 | Agent 1, Agent 5, Agent 7 | Independent Adversarial Reviewer |
| `MOD-LIV` | Agent 3 | Agent 1, Agent 7 | Independent Adversarial Reviewer |
| `MOD-AUTH`, `MOD-SESS`, `api/` | Agent 4 | Agent 0, Agent 7 | Independent Adversarial Reviewer |
| `MOD-REPO`, `database/`, `dashboard/`, `MOD-MON` | Agent 5 | Agent 4, Agent 7 | Independent Adversarial Reviewer |
| `MOD-HAL`, `MOD-PWR`, `deployment/` | Agent 6 | Agent 4, Agent 7 | Independent Adversarial Reviewer |
| `tests/` (`TEST-UNIT-*`, `TEST-INT-*`, `TEST-SEC-*`, `TEST-FAULT-*`) | Agent 7 | Agents 1–6 | Independent Adversarial Reviewer |

---

## SECTION 11 — Phase Gates and Release Control

Every gate requires explicit **`GO` / `NO-GO`** sign-off from `Agent 0` and the `Independent Adversarial Reviewer`.

| Gate | Trigger Point | Mandatory `GO` Criteria |
|---|---|---|
| **Gate A** | End of `PH-00` | PRD, Architecture, and Tech Spec inspected; contradictions recorded; safety invariants confirmed; **Gate A Approval Checklist (`docs/DECISIONS.md` Sec 13) prepared (`FG-DEC-001`–`011` `UNDER REVIEW`)**. *(Under the Project Owner's Staged Human Approval Policy, `Env A` software prototype `PH-01`–`PH-13` may proceed without prior human `APR-*` sign-off; formal human approval remains mandatory before `Env B/C/D` hardware, electrical, OEM, functional-safety, and vehicle-integration gates.)* |
| **Gate B** | End of `PH-03` | Reproducible laptop env; webcam operational; logging & `pytest` runner functional. |
| **Gate C** | End of `PH-08` | Detection, tracking, quality, recognition, and liveness work; same-track/same-frame evidence enforced. |
| **Gate D** | End of `PH-09` | Deterministic 11-state FSM validated; session binding works; inactive/unknown rejected; faults deny start. |
| **Gate E** | End of `PH-13` | Full laptop workflow, simulator, security, privacy, and `TEST-ACC-001`–`TEST-ACC-022` (Env A) pass. |
| **Gate F** | End of `PH-15` | RPi 5 models execute reliably; latency/thermals measured; offline operation & auto-restart recovery verified. |
| **Gate G** | End of `PH-16` | Approved bench controller isolated; independent expiry, `forklift_running`, faults & power recovery pass. |
| **Gate H** | End of `PH-17` | Written OEM, electrical engineering, industrial safety, security/privacy approvals, test & rollback plans signed. |
| **Gate I** | End of `PH-18` | Controlled vehicle validation passed; zero unresolved critical defects; handover docs & sign-offs complete. |

---

## SECTION 12 — Testing Strategy Across All Phases

- **Unit Testing (`TEST-UNIT-*`):** Individual module contracts (`MOD-CAM` through `MOD-PWR`) before integration.
- **Integration Testing (`TEST-INT-*`):** Cross-module contracts, same-`track_id` binding, build-profile API gating, reboot recovery.
- **AI/ML Testing:** Genuine recognition, unknown rejection, similar-looking identities, multi-template matching, ambiguity, liveness attacks, track swaps, poor-quality frames.
- **Security Testing (`TEST-SEC-*`):** Unauthorized enrollment, inactive operator manipulation, biometric exposure, model replacement, session/auth replay, unauthorized API access, `vehicle_prod` API exposure (`TEST-SEC-012`).
- **Fault-Injection Testing (`TEST-FAULT-*`):** Camera, AI model, DB, app crash, Pi crash, controller, `forklift_running`, power interruption, auto-restart failure, expired authorization.
- **Performance Testing:** Latency, CPU, RAM, SoC temperature, storage I/O, recovery time, sustained operation on RPi 5.
- **Industrial Validation:** Vehicle testing is strictly separate from software and bench testing; software tests NEVER prove industrial functional safety.

---

## SECTION 13 — Required Safety Invariants

Every phase MUST preserve all **20** invariants, verified by a mandatory safety regression suite after relevant changes:
1. No new start authorization without all mandatory checks passing.
2. Unknown operators are denied.
3. Inactive operators are denied.
4. Liveness failure is denied.
5. Recognition and liveness use the same tracked face and corresponding frames.
6. Face-track change or loss invalidates current verification evidence.
7. Controller only gates new start permission.
8. Controller expiry is enforced independently of the Raspberry Pi.
9. A consumed authorization is not revoked during running operation.
10. Raspberry Pi or application failure must never stop a running forklift.
11. New verification must not start while `forklift_running` is true.
12. Unknown running state (`RUNNING_STATE_UNKNOWN`) must not grant a new authorization.
13. Production authentication-start API (`POST /api/authentication/start`) is disabled.
14. Power-management hardware must restart the Pi after safe shutdown when stable power returns.
15. Old authorization must never be reused after reboot.
16. Raspberry Pi GPIO must never directly switch high-current vehicle circuits.
17. All OEM safety interlocks remain in the circuit.
18. Supervisor override is parallel with the controller only.
19. Electric forklift architecture remains a separate open design question (`FG-DEC-029`).
20. No actual vehicle integration without formal approvals (`Gate H`).

---

## SECTION 14 — Implementation Tracking and Status Management

- **Statuses:** `NOT_STARTED`, `READY`, `IN_PROGRESS`, `BLOCKED`, `IN_REVIEW`, `FAILED`, `DONE`, `DEFERRED`.
- **`DONE` Rule:** Marked `DONE` ONLY when implementation is complete, required tests pass, docs updated, code review complete, zero critical issues remain, and `Independent Adversarial Reviewer` approval is recorded.

| Phase ID | Phase Name | Dependencies | Owner | Status | Acceptance Evidence |
|---|---|---|---|---|---|
| `PH-00` | Requirements Freeze & Engineering Readiness | None | Agent 0 | `NOT_STARTED` | Gate A baseline & decision register |
| `PH-01` | Repository & Dev Environment Setup | `PH-00` | Agent 0 | `NOT_STARTED` | Reproducible venv & smoke tests |
| `PH-02` | Core Application Foundation | `PH-01` | Agent 4 | `NOT_STARTED` | Startup, config, health & log tests |
| `PH-03` | Camera Management & Frame Acquisition | `PH-02` | Agent 1 | `NOT_STARTED` | Gate B & `TEST-UNIT-CAM-01` |
| `PH-04` | Face Detection & Face Tracking | `PH-03` | Agent 1 | `NOT_STARTED` | `TEST-UNIT-DET-01`, `TEST-UNIT-TRK-01` |
| `PH-05` | Frame Quality & Face Preprocessing | `PH-04` | Agent 1 | `NOT_STARTED` | `TEST-UNIT-QUA-01`, `TEST-UNIT-ALN-01` |
| `PH-06` | Operator Enrollment & Biometric DB | `PH-02`, `PH-05` | Agent 2 / 5 | `NOT_STARTED` | `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01`, `TEST-UNIT-DB-01` |
| `PH-07` | Face Recognition & Identity Matching | `PH-05`, `PH-06` | Agent 2 | `NOT_STARTED` | `TEST-UNIT-REC-01` & calibration report |
| `PH-08` | Liveness & Presentation-Attack Detection | `PH-04`, `PH-05` | Agent 3 | `NOT_STARTED` | Gate C, `TEST-UNIT-LIV-01`, `TEST-INT-003`, spoof report |
| `PH-09` | Auth Session & Deterministic Auth Engine | `PH-06`–`PH-08` | Agent 4 | `NOT_STARTED` | Gate D, `TEST-UNIT-AUTH-01`, `TEST-UNIT-SESS-01` |
| `PH-10` | HAL & Software Ignition Simulator | `PH-09` | Agent 6 | `NOT_STARTED` | `TEST-UNIT-HAL-01`, `TEST-UNIT-RUN-01`, `TEST-INT-007` |
| `PH-11` | Database, API & Admin Dashboard | `PH-06`, `PH-10` | Agent 4 / 5 | `NOT_STARTED` | `TEST-UNIT-API-01`, `TEST-INT-008`, `TEST-SEC-012` |
| `PH-12` | Security, Privacy & Reliability Hardening | `PH-11` | Agent 5 | `NOT_STARTED` | `TEST-SEC-001`–`TEST-SEC-012`, security/privacy reports |
| `PH-13` | Full Laptop Integration & Acceptance | `PH-12` | Agent 7 | `NOT_STARTED` | Gate E & Laptop Acceptance Report |
| `PH-14` | RPi 5 Hardware Prep & Benchmarking | `PH-13` | Agent 6 | `NOT_STARTED` | RPi 5 Benchmark & Thermal Report |
| `PH-15` | RPi App Deployment & Recovery | `PH-14` | Agent 6 | `NOT_STARTED` | Gate F, `TEST-INT-009`, `TEST-FAULT-012`–`TEST-FAULT-013` |
| `PH-16` | Approved Hardware-Bench Integration | `PH-15` | Agent 6 | `NOT_STARTED` | Gate G & Bench Validation Report |
| `PH-17` | Controlled Vehicle Integration Readiness | `PH-16` | Agent 0 / 6 | `NOT_STARTED` | Gate H written OEM/safety approvals |
| `PH-18` | Controlled Vehicle Validation & Handover | `PH-17` | Agent 0 / 6 / 7 | `NOT_STARTED` | Gate I & Final Release Record |

---

## SECTION 15 — Bug, Blocker and Change Management

- **Bugs:** Assign unique `BUG-xxx` ID, severity, affected module, reproduction steps, owner; require a regression test and verified fix before closing.
- **Blockers:** Record `BLK-xxx`, affected phases, required decision/resource (`FG-DEC-*`), responsible role, and resolution criteria; transition blocked phase to `BLOCKED`.
  - **Reconciled Hardware, Power & OEM Blockers (`HIGH-003`):** `FG-DEC-022` (`BLOCKED`, `PH-16`/Gate G), `FG-DEC-023` (`BLOCKED`, `PH-16`/Gate G), `FG-DEC-028` (`BLOCKED`, `PH-16`/`17`/Gate H), `FG-DEC-029` (`BLOCKED`, `PH-17`/Gate H), and `FG-DEC-035` (`BLOCKED`, `PH-17`/Gate H) block `Env C`/`Env D`; `FG-DEC-024` (`OPEN`, `PH-15`/Gate F) blocks `Env B` Raspberry Pi power-management & auto-restart validation. None of these block `Env A` (`PH-01`–`PH-13`) once Gate A passes.
- **Architecture Changes:** Trace to source requirement, assess affected modules/docs and safety impact, obtain `Agent 0` + `Independent Adversarial Reviewer` sign-off, and update traceability.
- **Scope Changes:** No silent feature additions; require product justification, scope/technical/safety impact, and formal approval.

---

## SECTION 16 — Project Deliverables and Milestones

| Milestone | Expected Result | Required Phases | Acceptance Evidence | Effort Estimate |
|---|---|---|---|---|
| `M0` | Engineering readiness | `PH-00` | Requirements baseline & Gate A | `TBD — estimate after resource and hardware assessment` |
| `M1` | Development foundation | `PH-01`–`PH-02` | Environment & app startup tests | `TBD — estimate after resource and hardware assessment` |
| `M2` | Computer vision foundation | `PH-03`–`PH-05` | Detection, tracking & quality tests (Gate B) | `TBD — estimate after resource and hardware assessment` |
| `M3` | Operator identity system | `PH-06`–`PH-07` | Enrollment & recognition tests | `TBD — estimate after resource and hardware assessment` |
| `M4` | Liveness capability | `PH-08` | Presentation-attack evaluation (Gate C) | `TBD — estimate after resource and hardware assessment` |
| `M5` | Authorization system | `PH-09` | State-machine & decision tests (Gate D) | `TBD — estimate after resource and hardware assessment` |
| `M6` | Simulated ignition workflow | `PH-10`–`PH-11` | End-to-end simulator & API tests | `TBD — estimate after resource and hardware assessment` |
| `M7` | Hardened laptop prototype | `PH-12`–`PH-13` | Laptop acceptance report (Gate E) | `TBD — estimate after resource and hardware assessment` |
| `M8` | Raspberry Pi deployment | `PH-14`–`PH-15` | Benchmark & recovery reports (Gate F) | `TBD — estimate after resource and hardware assessment` |
| `M9` | Hardware-bench validation | `PH-16` | Controller & isolation validation (Gate G) | `TBD — estimate after resource and hardware assessment` |
| `M10` | Vehicle integration readiness | `PH-17` | Formal engineering approvals (Gate H) | `TBD — estimate after resource and hardware assessment` |
| `M11` | Controlled validation & handover | `PH-18` | Final validation & sign-offs (Gate I) | `TBD — estimate after resource and hardware assessment` |

---

## SECTION 17 — Risks and Mitigation

| Risk ID | Description | Likelihood | Impact | Severity | Affected Phases | Mitigation | Validation | Responsible Role |
|---|---|---|---|---|---|---|---|---|
| `PRSK-01` | Recognition false acceptance | Low–Med | Critical | High | `PH-07`, `13`, `18` | Calibrated $\tau_{sim}$ + $\Delta_{margin}$, $K$-of-$N$, liveness | Extended impostor FAR suite | Agent 2 |
| `PRSK-02` | Recognition false rejection | Medium | Medium | Medium | `PH-06`–`07`, `13`, `18` | Multi-sample enrollment, quality gate | FRR trials (`TEST-ACC-001`, `TEST-ACC-009`) | Agent 2 |
| `PRSK-03` | Liveness bypass | Medium | Critical | High | `PH-08`, `13`, `18` | Dedicated anti-spoofing bound to same `track_id` | `TEST-SEC-001`–`03` spoof suite | Agent 3 |
| `PRSK-04` | Face tracking instability | Medium | Medium | Medium | `PH-04`, `08`, `09` | Calibrated IoU & `max_lost_frames`; clean restart | `TEST-UNIT-TRK-01`, `TEST-INT-003` | Agent 1 |
| `PRSK-05` | Poor lighting | High | High | High | `PH-03`, `05`, `14` | Exposure gating, WDR/IR camera eval | `TEST-ACC-006` lighting tests | Agent 1 / 6 |
| `PRSK-06` | PPE interference | Medium | High | High | `PH-06`–`08`, `13` | Enroll & calibrate with site PPE | `TEST-ACC-009` PPE tests | Agent 2 |
| `PRSK-07` | Model incompatibility | Medium | High | High | `PH-06`, `14` | `model_version` tagging + SHA-256 checks | `TEST-UNIT-ENR-01`, `PH-14` | Agent 2 / 6 |
| `PRSK-08` | RPi thermal throttling | Medium | High | High | `PH-14`–`15` | Active cooling, thermal monitoring | RPi 5 soak test | Agent 6 |
| `PRSK-09` | Insufficient inference performance | Medium | High | High | `PH-14` | Benchmark YuNet/SFace vs SCRFD/ArcFace & ONNX RT | Phase 14 Benchmark Report | Agent 6 / 7 |
| `PRSK-10` | Database corruption | Low | High | High | `PH-06`, `12`, `15` | SQLite WAL, `integrity_check`, encrypted backups | `TEST-FAULT-005`, `TEST-ACC-017` | Agent 5 |
| `PRSK-11` | Controller protocol uncertainty | Medium | High | High | `PH-10`, `16`–`17` | `InterlockPort` HAL abstraction | `TEST-INT-004`, Gate G bench | Agent 6 |
| `PRSK-12` | Controller expiry failure | Low–Med | Critical | High | `PH-10`, `16` | Independent controller hardware timer | `TEST-FAULT-011`, `PH-16` | Agent 6 |
| `PRSK-13` | Running-state input failure | Low–Med | High | High | `PH-10`, `16`–`18` | `RUNNING_STATE_UNKNOWN` blocks new start | `TEST-FAULT-010` | Agent 6 |
| `PRSK-14` | Power-mgmt restart failure | Low–Med | High | High | `PH-15`–`16` | Hardware-driven restart independent of app | `TEST-FAULT-012`, `TEST-INT-009` | Agent 6 |
| `PRSK-15` | Electric forklift incompatibility | Medium | High | High | `PH-17`–`18` | Separate `FG-DEC-029` OEM interface study | Phase 17 OEM review | Agent 6 / 0 |
| `PRSK-16` | Unsafe override behavior | Low–Med | Critical | High | `PH-16`–`18` | Parallel-only key switch; OEM interlocks intact | `TEST-ACC-020` & schematic review | Agent 6 / Safety |
| `PRSK-17` | OEM integration delays | High | High | High | `PH-17`–`18` | Early Phase 0/17 OEM engagement; stop at Bench if unapproved | Gate H tracking | Agent 0 |
| `PRSK-18` | Biometric privacy issues | Low–Med | Critical | High | `PH-06`, `12`, `17` | Local-only, consent, purge on delete, no Git PII | `PH-12` privacy audit | Agent 5 |
| `PRSK-19` | Production API exposure | Low | Critical | High | `PH-11`–`12`, `15` | Router omits `POST /api/authentication/start` in `vehicle_prod` | `TEST-INT-008`, `TEST-SEC-012` | Agent 4 |
| `PRSK-20` | Inter-agent integration conflicts | Medium | Medium | Medium | All | Interface freeze (`IF-01`–`14`), `Agent 0` + Adversarial Review | Gate A–I reviews | Agent 0 |

---

## SECTION 18 — Project Completion Criteria

- **Level 1 — Laptop Prototype Complete (Gate E):** Full local auth workflow on `laptop_dev` (enrollment, recognition, same-track liveness, deterministic 11-state FSM, Software Ignition Simulator, Streamlit dashboard, SQLite, automated `TEST-UNIT-*`/`TEST-INT-*`/`TEST-SEC-*`/`TEST-FAULT-*`, security/privacy checks, fault handling). *Not production-ready.*
- **Level 2 — Raspberry Pi Hardware-Bench Complete (Gate G):** Stable RPi 5 `systemd` deployment, empirically benchmarked offline inference, backup battery + safe shutdown + hardware auto-restart, approved bench controller integration, `forklift_running` input, independent controller expiry, bench & recovery validation. *Not vehicle-deployment-ready.*
- **Level 3 — Approved Vehicle Deployment (Gate I):** Formal OEM approval, qualified electrical engineering & industrial safety reviews, approved controller & parallel-only override integration, preserved OEM interlocks, controlled vehicle validation, final sign-offs, and maintenance/recovery documentation.

---

## SECTION 19 — Document Consistency and Traceability

*(Phase IDs `PH-00`–`PH-18` and Test IDs `TEST-UNIT-*`/`TEST-INT-*`/`TEST-SEC-*`/`TEST-FAULT-*` are proposed execution/test identifiers mapped to actual PRD `OBJ-*`/`FR-*`/`NFR-*` and Tech Spec `MOD-*` IDs.)*

| PRD ID | Architecture Component | Tech Spec Module | Implementation Phase(s) | Test ID(s) | Gate |
|---|---|---|---|---|---|
| `OBJ-01` | Enrollment, Matcher, Auth | `MOD-ENR`, `MOD-REC`, `MOD-AUTH` | `PH-06`, `PH-07`, `PH-09`, `PH-13` | `TEST-UNIT-REC-01`, `TEST-INT-001`, `TEST-ACC-001`, `TEST-ACC-022` | Gate C, D, E |
| `OBJ-02` | Offline-first Edge | All `MOD-*` | `PH-01`–`PH-15` | `TEST-INT-001`, `TEST-INT-007` | Gate E, F |
| `OBJ-03` | Liveness Detector | `MOD-LIV` | `PH-08`, `PH-13` | `TEST-SEC-001`–`03`, `TEST-ACC-010`–`12` | Gate C, E |
| `OBJ-04` | Env A Laptop & Simulator | `MOD-HAL` (Sim) | `PH-01`–`PH-13` | `TEST-INT-007`, `TEST-ACC-001`–`22` | Gate E |
| `OBJ-05` | Env B RPi 5 | `MOD-DET`/`REC`/`LIV`/`PWR` | `PH-14`–`PH-15` | RPi Benchmark, `TEST-INT-009` | Gate F |
| `OBJ-06` | Industrial Safety & HAL | `MOD-HAL`, Interlock | `PH-10`, `PH-16`–`PH-18` | `TEST-FAULT-008`–`13`, Tier 2/3 | Gate G, H, I |
| `FR-001` | Camera Manager | `MOD-CAM` | `PH-03` | `TEST-UNIT-CAM-01` | Gate B |
| `FR-002` | Camera Disconnect | `MOD-CAM`, `MOD-MON` | `PH-03`, `PH-13` | `TEST-FAULT-001`, `TEST-ACC-013` | Gate B, E |
| `FR-003` | Face Detector | `MOD-DET` | `PH-04` | `TEST-UNIT-DET-01` | Gate C |
| `FR-004` | Quality Gate | `MOD-QUA` | `PH-05` | `TEST-UNIT-QUA-01`, `TEST-ACC-004`–`08` | Gate C |
| `FR-005` | Unbounded Enrollment | `MOD-ENR`, `MOD-REPO` | `PH-06` | `TEST-UNIT-ENR-01`, `TEST-INT-002` | Gate C |
| `FR-006` | All-Enrolled Matching | `MOD-REC`, `MOD-REPO` | `PH-07` | `TEST-UNIT-REC-01`, `TEST-INT-001` | Gate C |
| `FR-007` | Multi-Frame Auth | `MOD-AUTH` | `PH-09` | `TEST-UNIT-AUTH-01` | Gate D |
| `FR-008` | Inactive Operator Denial | `MOD-REPO`, `MOD-AUTH` | `PH-07`, `PH-09` | `TEST-SEC-005`, `TEST-ACC-003` | Gate C, D |
| `FR-009` | Liveness Detection | `MOD-LIV` | `PH-08` | `TEST-UNIT-LIV-01`, `TEST-INT-003` | Gate C |
| `FR-010` | Deterministic Auth Engine | `MOD-AUTH` | `PH-09` | `TEST-UNIT-AUTH-01` | Gate D |
| `FR-011` | Session Binding & `EXPIRED` | `MOD-SESS`, `MOD-HAL` | `PH-09`, `PH-10`, `PH-16` | `TEST-UNIT-SESS-01`, `TEST-FAULT-011`, `TEST-ACC-018` | Gate D, G |
| `FR-012` | Software Simulator | `MOD-HAL` (Sim) | `PH-10` | `TEST-INT-007` | Gate E |
| `FR-013` | Isolated Controller | `MOD-HAL` | `PH-10`, `PH-16`–`PH-18` | `TEST-INT-004`, `TEST-FAULT-008`–`09` | Gate G, H, I |
| `FR-014` | Admin RBAC | `API` | `PH-11`, `PH-12` | `TEST-UNIT-API-01`, `TEST-SEC-004`, `TEST-SEC-011` | Gate E |
| `FR-015` | Operator Lifecycle | `MOD-ENR`, `MOD-REPO` | `PH-06`, `PH-11` | `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01` | Gate E |
| `FR-016` | Audit Log Viewing | `API`, `MOD-MON` | `PH-11` | `TEST-UNIT-LOG-01` | Gate E |
| `FR-017` | SQLite WAL Persistence | `MOD-REPO`, `database/` | `PH-06`, `PH-12`, `PH-15` | `TEST-UNIT-DB-01`, `TEST-FAULT-004`–`05` | Gate E, F |
| `FR-018` | Diagnostics & Health | `API`, `MOD-MON` | `PH-02`, `PH-11` | `TEST-UNIT-LOG-01`, `TEST-INT-006` | Gate B, E |
| `FR-019` | Fail-Closed Faults | `MOD-AUTH`, `MOD-MON` | `PH-09`, `PH-13`, `PH-15` | `TEST-FAULT-001`–`13` | Gate D, E, F |
| `FR-020` | Zero-Network Execution | All | `PH-13`, `PH-15` | `TEST-INT-001` | Gate E, F |
| `FR-021` | Supervisor Override | `MOD-HAL`, Interlock | `PH-16`, `PH-17`, `PH-18` | `TEST-ACC-020` (Tier 2/3) | Gate G, H, I |
| `FR-022` | Backup Battery & Safe Shutdown | `MOD-PWR` | `PH-15`, `PH-16` | `TEST-UNIT-PWR-01`, `TEST-INT-009`, `TEST-FAULT-012`–`13` | Gate F, G |
| `FR-023` | Max Ignition Wait (`TBD`) | `MOD-SESS` | `PH-09` | `TEST-UNIT-SESS-01`, `TEST-ACC-004`, `TEST-ACC-006` | Gate D |
| `NFR-001`–`016` | Perf, Security, Privacy, Scale, Power | Cross-cutting | `PH-07`, `12`–`16` | `TEST-SEC-*`, `TEST-FAULT-*`, RPi Benchmarks | Gate E, F, G |
| `FR-024`–`FR-029` | `MOD-TRK`, `MOD-HAL`, `MOD-PWR`, `API` | `Sec 5.3`, `6.2`–`6.5`, `7`, `8` | `PH-04`, `08`–`11`, `15`–`18` | `TEST-UNIT-TRK-01`, `TEST-INT-003/05/08/09`, `TEST-SEC-012`, `TEST-FAULT-010`–`13` | Gate C, D, E, F, G, H, I |
