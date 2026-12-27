# ForkliftGuard

**AI-Based Forklift Operator Authentication and Ignition Authorization System**

---

## Table of Contents

1. [Project Title and Introduction](#section-1--project-title-and-introduction)
2. [Project Status and Safety Notice](#section-2--project-status-and-safety-notice)
3. [Key Features](#section-3--key-features)
4. [How ForkliftGuard Works](#section-4--how-forkliftguard-works)
5. [System Architecture Overview](#section-5--system-architecture-overview)
6. [Technology Stack](#section-6--technology-stack)
7. [Deployment Environments](#section-7--deployment-environments)
8. [Project Repository Structure](#section-8--project-repository-structure)
9. [Documentation Guide](#section-9--documentation-guide)
10. [Getting Started](#section-10--getting-started)
11. [Development Workflow](#section-11--development-workflow)
12. [Testing and Validation](#section-12--testing-and-validation)
13. [Safety Engineering Principles](#section-13--safety-engineering-principles)
14. [Security and Privacy](#section-14--security-and-privacy)
15. [Limitations and Known Open Decisions](#section-15--limitations-and-known-open-decisions)
16. [Project Roadmap](#section-16--project-roadmap)
17. [Contribution and Agent Guidelines](#section-17--contribution-and-agent-guidelines)
18. [Troubleshooting](#section-18--troubleshooting)
19. [License and Project Ownership](#section-19--license-and-project-ownership)
20. [Contact and Project Information](#section-20--contact-and-project-information)

---

## Section 1 — Project Title and Introduction

**ForkliftGuard** is an offline, edge-AI operator authentication and ignition start-authorization system designed for industrial forklifts. It addresses the operational and safety risk of unauthorized forklift use where physical keys, PINs, or badges can be shared, lost, or bypassed.

When an operator initiates a new start request, ForkliftGuard uses an in-cabin camera and a multi-stage computer vision pipeline (face detection, continuous face tracking, frame quality gating, alignment, facial embedding recognition, and presentation-attack liveness detection) to verify whether the person is an enrolled, active operator. A **deterministic Authorization Engine** evaluates that biometric evidence alongside vehicle running-state and system health, then requests a short-lived start permission through an **approved, electrically isolated interlock controller**.

ForkliftGuard is designed for **100% offline edge operation** on Raspberry Pi 5 (following initial development and simulation on a laptop) so that warehouse network outages cannot disrupt authentication and biometric templates remain strictly local.

**Scope Boundary:** ForkliftGuard is an additive operator-authentication and start-authorization layer. It is **not** a replacement for the forklift's OEM safety systems, and it does not make a forklift intrinsically safe or prevent every possible unauthorized operation.

---

## Section 2 — Project Status and Safety Notice

### Current Repository Status: **Documentation Baseline (Pre-Implementation, `PH-00`)**
- **Documentation:** Complete engineering documentation suite (`PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`, `DECISIONS.md`, and `AGENTS.md`) is present in draft/provisional status awaiting formal **Gate A** (`PH-00`) review and sign-off (`0 APPROVED` decisions).
- **Python Implementation:** **Not started** (`0` `.py` files).
- **Executable Software Tests:** **Not implemented** (`TEST-*` cases are planned specifications only; `pytest` execution has **not been performed**).
- **Hardware & Vehicle Validation:** **Pending** (`Env B`/`Env C`/`Env D` hardware, power-management, and OEM decisions remain `OPEN`/`BLOCKED`).

> [!CAUTION]
> **INDUSTRIAL SAFETY NOTICE**
> - The software development environment (`Environment A`) is **not** an approved vehicle installation, and laptop simulation does **not** demonstrate real vehicle safety.
> - **Raspberry Pi GPIO pins MUST NEVER directly switch high-current starter or ignition circuits.**
> - **The controller gates new start permission only.** Authentication-system failure, controller communication loss, or authorization expiry **must never** stop an already-running forklift.
> - All OEM safety interlocks (emergency stop, seat switch, operator-presence, parking-brake, neutral-start) **must remain operational** in the vehicle safety circuit.
> - Hardware integration requires qualified electrical engineering review; vehicle integration requires formal OEM approval and industrial safety review.
> - **No physical vehicle modification may occur based solely on this repository or README.**

---

## Section 3 — Key Features

*(All features below reflect documented design specifications; none are implemented yet.)*

### Operator Authentication
- Camera-based face detection (`Planned` — YuNet candidate)
- Continuous session-bound face tracking (`Planned` — `MOD-TRK`)
- Frame quality assessment: blur, brightness, size, pose, occlusion (`Planned`)
- Landmark-based face alignment and preprocessing (`Planned`)
- Unbounded operator enrollment with permanent, non-reusable IDs (`Planned`)
- Facial embedding recognition against all enrolled operators (`Planned` — SFace candidate)
- Dedicated liveness and presentation-attack detection (`Proposed` / `Pending validation`)
- Active-status enforcement and session-bound evidence (`Planned`)

### Authorization
- Deterministic 11-state authorization state machine (`Planned`)
- Single-use, short-lived start permission (`Planned`)
- Controller-enforced expiry independent of the Raspberry Pi (`Pending validation`)
- `DENIED` on verification failure or timeout; `EXPIRED` strictly for unused grants (`Planned`)
- Isolated `forklift_running` state awareness (`Proposed` / `Pending validation`)

### Administration
- Operator management: add, activate, deactivate, reactivate, re-enroll, remove (`Planned`)
- Guided enrollment workflow with consent tracking (`Planned`)
- Authentication history and denial-reason visibility (`Planned`)
- System health, diagnostics, and local audit logging (`Planned`)

### Edge Deployment
- Offline-first local execution (`Planned`)
- Laptop development with Software Ignition Simulator (`Planned`)
- Raspberry Pi 5 edge deployment (`Planned` / `Pending validation`)
- Local SQLite database in WAL mode (`Planned`)
- Power-management safe shutdown and hardware-driven automatic restart (`Proposed` / `Pending validation`)

---

## Section 4 — How ForkliftGuard Works

1. A new start request is detected through the approved isolated hardware interface (or software simulator in `Env A`).
2. The system checks the isolated `forklift_running` state.
3. If the forklift is already `RUNNING` or `RUNNING_STATE_UNKNOWN`, a new authorization is **not** issued.
4. The camera captures video frames.
5. Face detection identifies candidate faces and 5-point landmarks.
6. Face tracking associates observations under a continuous `track_id`.
7. Frame quality is assessed (blur, exposure, face size, pose, single-face count).
8. The tracked face is aligned and preprocessed.
9. Recognition compares the probe embedding against **all** enrolled operators (`Active` and `Inactive`).
10. Liveness analysis evaluates presentation-attack risk using evidence bound to the **same `track_id` and corresponding frames** from the current session.
11. The deterministic Authorization Engine evaluates all mandatory conditions.
12. If authorized, the isolated controller receives a bounded, single-use start permission.
13. The controller independently enforces authorization expiry (even if the Pi crashes or disconnects).
14. Once consumed (`forklift_running == RUNNING`), the authorization is not revoked during running operation.
15. The system records the authentication and authorization event in the local SQLite database.

*Note: Detection, recognition, and liveness are separate operations. If the tracked face changes or is lost beyond configured tolerance (`TBD`), prior verification evidence is invalidated and verification restarts.*

```mermaid
flowchart LR
    IGN["Isolated Start Request"] --> RUN["forklift_running Check"]
    RUN -->|"RUNNING or UNKNOWN"| BLOCK["Do Not Issue Auth (Never Stop Running)"]
    RUN -->|"NOT_RUNNING"| CAM["Camera Capture"]
    CAM --> DET["Face Detection"]
    DET --> TRK["Face Tracking (track_id)"]
    TRK -->|"Track Changed / Lost"| RESTART["Invalidate Evidence & Restart"]
    TRK --> QUA["Quality Gate & Alignment"]
    QUA --> REC["Recognition (All Enrolled)"]
    TRK --> LIV["Liveness (Same track_id & Frames)"]
    REC --> AUTH["Deterministic Auth Engine"]
    LIV --> AUTH
    AUTH -->|"All Checks Pass"| CTRL["Isolated Interlock Controller (Independent TTL)"]
    AUTH -->|"Fail / Timeout"| DENY["DENIED / ERROR"]
    AUTH --> AUD["Audit & Monitoring (SQLite)"]
    CTRL --> OEM["OEM Safety Interlocks & Ignition"]
```

---

## Section 5 — System Architecture Overview

| Component | Responsibility |
|---|---|
| `Camera Manager` (`MOD-CAM`) | Camera discovery, initialization, frame acquisition, disconnect detection |
| `Face Detector` (`MOD-DET`) | Detect face candidates and 5-point landmarks |
| `Face Tracker` (`MOD-TRK`) | Maintain continuous `track_id` across frames; detect swap/loss |
| `Quality Assessment` (`MOD-QUA`) | Reject blurry, poorly lit, undersized, or multi-face frames |
| `Face Preprocessing` (`MOD-ALN`) | 5-point landmark affine alignment and normalization |
| `Enrollment Manager` (`MOD-ENR`) | Capture multi-sample enrollment and manage operator lifecycle |
| `Recognition Engine` (`MOD-REC`) | Extract embeddings and compare against all enrolled operators |
| `Liveness Engine` (`MOD-LIV`) | Detect presentation attacks on the same `track_id` and frames |
| `Session Manager` (`MOD-SESS`) | Maintain unique `session_id`, timeouts, and replay protection |
| `Authorization Engine` (`MOD-AUTH`) | Execute 11-state deterministic FSM and evaluate all 13 conditions |
| `Hardware Abstraction Layer` (`MOD-HAL`) | Abstract simulator, bench, and production interlock controllers |
| `Running-State Monitor` | Read/debounce isolated `forklift_running` vehicle status |
| `Database Layer` (`MOD-REPO`) | Persist operators, templates, auth events, and system events in SQLite |
| `API Layer` (`api/`) | Expose local FastAPI endpoints (`POST /api/authentication/start` disabled in `vehicle_prod`) |
| `Admin Dashboard` (`dashboard/`) | Streamlit local UI for operator management, history, and diagnostics |
| `Audit and Monitoring` (`MOD-MON`) | Structured event logging, health checks, and redacted diagnostics |

```mermaid
flowchart TB
    subgraph SW["ForkliftGuard Software (Raspberry Pi 5 / Laptop)"]
        CAM["Camera Manager"] --> VIS["Vision: Detect -> Track -> Quality -> Align"]
        VIS --> REC["Recognition Engine"]
        VIS --> LIV["Liveness Engine (Same track_id)"]
        REC --> AUTH["Deterministic Auth Engine (11-State FSM)"]
        LIV --> AUTH
        SESS["Session Manager"] --> AUTH
        API["FastAPI + Admin Dashboard"] <--> AUTH
        AUTH --> DB["SQLite (WAL) & Audit"]
        AUTH <--> HAL["Hardware Abstraction Layer (HAL)"]
    end

    subgraph HW["Isolated Vehicle / Bench Hardware"]
        RUN["Isolated forklift_running Input"] -->|"Vehicle Status"| HAL
        HAL -->|"Start Permission + Independent TTL"| CTRL["Approved Isolated Controller"]
        KEY["Supervisor Key Switch (Parallel to Controller Only)"] --> OEM["OEM Safety Interlocks (Seat, Belt, E-Stop, Neutral)"]
        CTRL --> OEM
    end
```

---

## Section 6 — Technology Stack

*(All technologies below are planned or candidate selections; none are implemented or benchmarked on RPi 5 yet.)*

| Layer | Technology | Role | Status |
|---|---|---|---|
| **Language** | Python 3.10+ | Core application & orchestration | Planned (Selected for prototype) |
| **Computer Vision** | OpenCV | Capture, alignment, quality metrics, DNN | Planned (Selected for prototype) |
| **Face Detection** | YuNet | Face & 5-point landmark detection | Candidate (Benchmark vs. SCRFD) |
| **Face Recognition** | SFace | Facial embedding extraction | Candidate (Benchmark vs. ArcFace) |
| **Liveness Detection** | Dedicated anti-spoofing ONNX model | Presentation-attack detection | Proposed / `TBD` after evaluation |
| **Face Tracking** | `MOD-TRK` (IoU / landmark association) | Continuous `track_id` tracking | Planned / `TBD` algorithm |
| **Inference Runtime** | ONNX Runtime / OpenCV DNN | Local x86_64 & ARM64 inference | Candidate (Benchmark on RPi 5) |
| **Backend API** | FastAPI + Pydantic v2 | Local REST API & schema validation | Planned (Selected for prototype) |
| **Database** | SQLite 3 (WAL mode) | Offline relational & event storage | Planned (Selected for target) |
| **Admin Dashboard** | Streamlit | Local operational UI | Planned (Selected for prototype) |
| **Testing** | `pytest` | Unit, integration, security, fault tests | Planned (Selected for prototype) |
| **Dev Hardware** | Standard Laptop + Webcam | Environment A prototyping | Planned |
| **Target Hardware** | Raspberry Pi 5 (ARM64) | Environment B edge compute | Planned (Pending benchmarking) |
| **Target OS & Init** | Raspberry Pi OS 64-bit + `systemd` | Edge OS & service supervision | Candidate |

---

## Section 7 — Deployment Environments

| Aspect | Environment A — Laptop Development | Environment B — Raspberry Pi 5 Edge |
|---|---|---|
| **Compute & OS** | Laptop (Windows/Linux/macOS), Python 3.10+ | Raspberry Pi 5 (ARM64), Raspberry Pi OS 64-bit |
| **Camera** | Built-in or USB webcam | CSI or industrial USB camera *(selection `TBD`)* |
| **AI Inference** | Local OpenCV / ONNX Runtime | Local ARM64 runtime *(OpenCV DNN vs. ONNX Runtime `TBD`)* |
| **Database & UI** | Local SQLite, FastAPI, Streamlit | Local SQLite (industrial storage), FastAPI, local maintenance UI |
| **Ignition Interface** | Software Ignition Simulator (`SimulatorAdapter`) | Approved isolated controller + `forklift_running` input *(hardware `TBD`)* |
| **Power & Recovery** | Laptop power | Backup battery, protected charging, safe shutdown, hardware auto-restart *(hardware `TBD`)* |
| **External Auth API** | `POST /api/authentication/start` enabled | Disabled in `vehicle_prod` builds |
| **Safety Scope** | **Software simulation only; does NOT prove real hardware safety** | **Bench (`Env C`) & OEM/Safety-approved Vehicle (`Env D`) validation required** |

---

## Section 8 — Project Repository Structure

### Existing Repository Files
```text
forklift/
├── .env.example
├── .gitignore                       # Excludes generated output, local models, databases, biometrics, and secrets
├── AGENTS.md                        # Agent governance and safety rules (v1.0.5)
├── README.md                        # Project overview and navigation entry point
├── pyproject.toml
├── requirements.txt
├── app/                             # Implemented Environment A software modules
│   ├── camera/
│   ├── database/
│   ├── enrollment/
│   ├── liveness/
│   ├── recognition/
│   └── vision/                      # Detection, tracking, quality, alignment, pipeline
├── data/                            # Local runtime data; contents ignored
├── deployment/                     # Deployment placeholder; hardware deployment remains gated
├── models/                          # .gitkeep tracked; local model weights ignored
├── scripts/                         # Webcam validation scripts for PH-04, PH-05, and PH-08
├── tests/                           # Unit and integration tests for implemented modules
└── docs/                            # Governing docs, phase records, and audit history
    ├── PRD.md                       # Product Requirements Document (v1.2.1)
    ├── SYSTEM_ARCHITECTURE.md       # System Architecture Document (v1.1.4-provisional)
    ├── TECHNICAL_SPECIFICATION.md   # Technical Specification (v1.0.4)
    ├── IMPLEMENTATION_PLAN.md       # 19-phase execution roadmap (v1.0.4)
    ├── TESTING_AND_VALIDATION.md    # Testing and validation strategy (v1.0.5)
    ├── DECISIONS.md                 # Decision Register (v1.0.6)
    ├── GATE_A_REVIEW_PACKAGE.md
    ├── GATE_A_APPROVAL_PACKAGE.md
    ├── MASTER_APPROVAL_REGISTER.md
    ├── PHASE_AUTHORIZATION_REGISTER.md
    ├── APPROVAL_WORKFLOW.md
    ├── APPROVAL_REGISTER_AUDIT.md
    ├── APPROVAL_REGISTER_CHANGELOG.md
    ├── PH00_CHANGE_REGISTER.md
    ├── PH00_EXECUTION_REPORT.md
    ├── PH00_FINAL_VERIFICATION.md
    ├── PHASE_AUTHORIZATION_REGISTER.md
    ├── phase-07/                    # PH-07 design, evidence, and review records
    ├── phase-08/                    # PH-08 design, evidence, and review records
    ├── phase-09/                    # PH-09 planning and design records
    ├── phases/                      # PH-05 and PH-06 phase records
    └── audits/
        ├── FINAL_DOCUMENTATION_AUDIT.md
        ├── POST_AUDIT_CORRECTION_REPORT.md
        └── POST_CORRECTION_VERIFICATION_AUDIT.md
```


---

## Section 9 — Documentation Guide

| Document | Purpose | Intended Reader |
|---|---|---|
| [docs/PRD.md](docs/PRD.md) | Product requirements, functional/non-functional specs, and scope | Product, engineering, and safety |
| [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) | Component boundaries, state machine, hardware/safety architecture | Architects and developers |
| [docs/TECHNICAL_SPECIFICATION.md](docs/TECHNICAL_SPECIFICATION.md) | Module contracts, schemas, APIs, DB, error codes, and config | Developers and hardware engineers |
| [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) | 19-phase sequence, tasks, agent ownership, and exit gates | Project team and orchestrator |
| [docs/TESTING_AND_VALIDATION.md](docs/TESTING_AND_VALIDATION.md) | Testing levels, safety invariants, and acceptance gates | QA and verification reviewers |
| [docs/DECISIONS.md](docs/DECISIONS.md) | Established, proposed, open, and blocked engineering decisions | All engineering and safety roles |
| [docs/MASTER_APPROVAL_REGISTER.md](docs/MASTER_APPROVAL_REGISTER.md) | Master 7-column approval ledger (`87` governance, decision, safety, and phase records; `0 APPROVED`) | Approvers and auditors |
| [docs/GATE_A_APPROVAL_PACKAGE.md](docs/GATE_A_APPROVAL_PACKAGE.md) | Formal 20-row Gate A (`PH-00`) human approval checklist (`PENDING HUMAN APPROVAL`) | Gate A human reviewers |
| [docs/PHASE_AUTHORIZATION_REGISTER.md](docs/PHASE_AUTHORIZATION_REGISTER.md) | Phase entry/exit authorization matrix for `PH-00`–`PH-18` (`PH-01`–`18` not authorized) | Program & safety authorities |
| [docs/APPROVAL_WORKFLOW.md](docs/APPROVAL_WORKFLOW.md) | Standard human approval workflow and `APR-*` sign-off template | All approvers and reviewers |
| [docs/APPROVAL_REGISTER_AUDIT.md](docs/APPROVAL_REGISTER_AUDIT.md) | Independent adversarial audit of the approval & phase-authorization suite | Governance & release auditors |
| [docs/APPROVAL_REGISTER_CHANGELOG.md](docs/APPROVAL_REGISTER_CHANGELOG.md) | Dated append-only history of approval register updates | Governance & release auditors |
| [AGENTS.md](AGENTS.md) | Agent roles, module ownership, handoff format, and safety rules | Contributors and coding agents |

---

## Section 10 — Getting Started

### Prerequisites (Planned for Environment A)
- Python 3.10 or newer
- Git
- Webcam (built-in or USB)
- Windows, Linux, or macOS development machine

### Clone the Repository
```bash
git clone https://github.com/officialayush5839-arch/forklift.git
cd forklift
```

### Virtual Environment, Dependencies, Configuration, Models & Run Commands
- **Status:** **Pending Phase 1–2 implementation.**
- `requirements.txt`, `pyproject.toml`, `.env.example`, model download/verification manifests, and application entrypoints (`app/main.py`, FastAPI server, Streamlit dashboard, and `pytest` suite) do not exist in the repository yet.
- Setup, configuration, model acquisition, and runtime commands will be documented here once Phases 1–11 are implemented and verified.

---

## Section 11 — Development Workflow

All contributors and coding agents MUST follow the 11-step workflow governed by [AGENTS.md](AGENTS.md):
1. Read relevant sections of [docs/PRD.md](docs/PRD.md), [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md), and [docs/TECHNICAL_SPECIFICATION.md](docs/TECHNICAL_SPECIFICATION.md).
2. Review [AGENTS.md](AGENTS.md) rules and safety invariants (`SAFETY-001`–`SAFETY-015`).
3. Check applicable decisions in [docs/DECISIONS.md](docs/DECISIONS.md) (`FG-DEC-*`).
4. Identify the active implementation phase (`PH-00`–`PH-18`) and assigned module.
5. Respect module ownership boundaries and interface contracts (`IF-01`–`IF-14`).
6. Implement only the assigned scope.
7. Add or update unit, integration, negative, and safety tests.
8. Run relevant validation and capture execution evidence.
9. Submit structured handoff for independent code/adversarial review (`Agent 7`).
10. Update documentation only through authorized change control when behavior or decisions change.
11. Obtain required phase exit gate approval (`Gate A`–`Gate I`) before advancing.

*Coding agents must never silently modify approved architecture or safety requirements.*

---

## Section 12 — Testing and Validation

ForkliftGuard's verification strategy is defined in [docs/TESTING_AND_VALIDATION.md](docs/TESTING_AND_VALIDATION.md) and separates four validation tiers:
1. **Software & Unit/Integration Tests (`Env A`):** Unit contracts (`TEST-UNIT-*`), module integration (`TEST-INT-*`), computer vision detection/tracking/quality, recognition FAR/FRR/GAR calibration on extended impostor datasets, presentation-attack liveness (`TEST-LIVE-*`), 11-state FSM transitions (`TEST-AUTH-*`), API/RBAC/dashboard, SQLite WAL & recovery, offline operation, and software fault injection.
2. **Simulated Hardware Tests (`Env A`):** Software ignition simulator (`SimulatorAdapter`) verifying `forklift_running` state transitions and fail-closed logic without physical hardware.
3. **Raspberry Pi & Physical Bench Tests (`Env B` / `Env C`):** ARM64 runtime benchmarking (OpenCV DNN vs. ONNX Runtime, CPU/RAM/thermals), `systemd` crash recovery, power-management safe shutdown and hardware auto-restart, electrical isolation, and controller-enforced expiry.
4. **Controlled Vehicle Validation (`Env D`):** Permitted **only** after `Gate H` formal OEM, electrical engineering, and industrial safety approvals.

*No test results or performance benchmarks exist yet; no unverified metrics are claimed.*

---

## Section 13 — Safety Engineering Principles

1. **The controller gates new start permission only.**
2. **Authentication-system failure, comm loss, or expiry must never stop an already-running forklift.**
3. **Controller expiry is independently enforced** without relying on continuous Raspberry Pi operation.
4. **Unknown running-state (`RUNNING_STATE_UNKNOWN`) must never grant a new authorization.**
5. **A consumed authorization must not be revoked during running operation.**
6. **Raspberry Pi GPIO must never directly switch high-current starter or ignition circuits.**
7. **OEM safety interlocks must remain intact and operational in the vehicle safety circuit.**
8. **Supervisor emergency override must operate in parallel with the controller only and must not bypass OEM safety systems.**
9. **Fail-closed applies to new start permission only, never to forklift operation already in progress.**
10. **Vehicle integration requires qualified electrical engineering, industrial safety review, and OEM approvals.**

ForkliftGuard is an additive authorization layer and must never interfere with the forklift's existing safe operating functions.

---

## Section 14 — Security and Privacy

- **Local Biometric Processing & Storage:** Facial embeddings are processed and stored strictly offline in SQLite (`PRAGMA journal_mode=WAL;`, `PRAGMA synchronous=FULL;`) with restricted OS file permissions and encryption-at-rest options (`FG-DEC-026`, open).
- **Consent, Retention & Lifecycle:** Enrollment requires recorded consent; permanent `operator_id`s are never reused; deactivation blocks access (`OPERATOR_INACTIVE`); removal purges `face_templates`; raw camera frames are discarded by default (`FG-DEC-027`, open).
- **Access Control & API Hardening:** Local admin RBAC (Argon2id/bcrypt), SHA-256 model integrity checks, secret-redacted audit/system logging, and `POST /api/authentication/start` disabled in `vehicle_prod` builds (`FG-DEC-009`).
- *No legal compliance or security certification is claimed without formal assessment.*

---

## Section 15 — Limitations and Known Open Decisions

Tracked in [docs/DECISIONS.md](docs/DECISIONS.md) (no unresolved item is presented as completed):

| Item | Status |
|---|---|
| Face detector (`YuNet` vs. `SCRFD`) & recognizer (`SFace` vs. `ArcFace`) final selection | `Proposed` (requires RPi 5 benchmark) |
| Dedicated liveness model selection & PAD threshold calibration | `Open` |
| Recognition thresholds ($\tau_{sim}$, $\Delta_{margin}$), FAR/FRR targets & max operator capacity | `Open` |
| Camera model (CSI vs. USB), resolution/FOV & cabin mounting position | `Open` |
| Inference runtime on RPi 5 (`OpenCV DNN` vs. `ONNX Runtime`) & thermal/latency limits | `Open` |
| Approved controller hardware, protocol & independent expiry mechanism | `Blocked` (pending OEM/electrical specs) |
| Isolated `forklift_running` signal interface & debounce specification | `Blocked` (pending OEM schematic) |
| Power-management hardware, auto-restart mechanism & backup battery design | `Open` |
| Electric forklift start-permission architecture | `Blocked` (pending OEM study) |
| Supervisor emergency override electrical & audit implementation | `Blocked` (pending OEM/safety sign-off) |
| Post-start operator-change handling (`Proposed, to be confirmed` known limitation in v1.0) | `Deferred` |
| Biometric retention/deletion policy & template encryption mechanism | `Open` |
| Hardware & OEM approvals for controlled vehicle integration | `Blocked` (`Gate H`) |

---

## Section 16 — Project Roadmap

The 19-phase execution sequence is defined in [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md). All implementation phases (`PH-00`–`PH-18`) are currently **`NOT_STARTED`**.

| Milestone | Mapped Phases | Gate | Status |
|---|---|---|---|
| **Engineering readiness** | `PH-00`: Requirements Freeze and Engineering Readiness | Gate A | `NOT_STARTED` |
| **Laptop software foundation** | `PH-01`–`PH-03`: Repo Setup, App Foundation, Camera Manager | Gate B | `NOT_STARTED` |
| **Vision and biometric pipeline** | `PH-04`–`PH-08`: Detection & Tracking, Quality & Preprocessing, Enrollment & DB, Recognition, Liveness | Gate C | `NOT_STARTED` |
| **Authentication and authorization** | `PH-09`: Auth Session and Deterministic Authorization Engine | Gate D | `NOT_STARTED` |
| **Dashboard and system integration** | `PH-10`–`PH-12`: HAL & Simulator, DB/API/Dashboard, Security & Reliability Hardening | — | `NOT_STARTED` |
| **Laptop validation** | `PH-13`: Full Laptop Integration and Acceptance Testing | Gate E | `NOT_STARTED` |
| **Raspberry Pi deployment** | `PH-14`–`PH-15`: RPi 5 Prep & Benchmarking, RPi App Deployment & Recovery | Gate F | `NOT_STARTED` |
| **Hardware bench validation** | `PH-16`: Approved Hardware-Bench Integration | Gate G | `NOT_STARTED` |
| **Controlled vehicle integration readiness** | `PH-17`: Controlled Vehicle Integration Readiness | Gate H | `NOT_STARTED` |
| **Controlled vehicle validation and handover** | `PH-18`: Controlled Vehicle Validation and Final Handover | Gate I | `NOT_STARTED` |

```mermaid
flowchart LR
    A["Env A: Laptop Prototype (PH-00 to PH-13)"] -->|"Gate E"| B["Env B: RPi 5 Deployment (PH-14 to PH-15)"]
    B -->|"Gate F"| C["Env C: Approved Hardware Bench (PH-16)"]
    C -->|"Gate G + Gate H (OEM & Safety Approvals)"| D["Env D: Controlled Vehicle Validation (PH-17 to PH-18)"]
```

---

## Section 17 — Contribution and Agent Guidelines

Contributors and AI coding agents must follow [AGENTS.md](AGENTS.md):
- Respect assigned module ownership and avoid overlapping edits.
- Preserve existing interfaces (`IF-01`–`IF-14`) unless changes are reviewed and approved.
- Write unit, negative, and safety tests for all behavior changes; document actual test evidence.
- Never weaken safety invariants or add unjustified dependencies.
- Update [docs/DECISIONS.md](docs/DECISIONS.md) when architectural choices change.
- Escalate safety-critical uncertainties immediately and never claim completion without exit-gate evidence.

---

## Section 18 — Troubleshooting

*(Operational troubleshooting procedures below reflect the planned system design; exact diagnostic commands will be added after implementation.)*

| Issue Category | Likely Cause | Diagnostic Step | Safe Response |
|---|---|---|---|
| **Camera unavailable / disconnected** | Unplugged USB/CSI cable, permission, or driver issue | Check camera diagnostics in Admin Dashboard | System enters `ERROR` and blocks new starts; reconnect camera |
| **Model files missing / init failure** | Missing ONNX file or SHA-256 checksum mismatch | Verify model path & checksum manifest | System fails closed (`ERROR`); restore verified model files |
| **Database init / corruption** | File permissions, lock contention, or power-cut damage | Check SQLite `PRAGMA integrity_check` | System blocks new starts; restore from encrypted offline backup |
| **Backend / Dashboard connection failure** | Service stopped or port conflict | Check local service/systemd status | Restart service; no start permission granted while down |
| **RPi resource / thermal limits** | Insufficient cooling or unoptimized runtime | Monitor CPU, RAM, and SoC temperature | Review Phase 14 benchmark config and enclosure cooling |
| **Controller comm / `forklift_running` fault** | Disconnected isolated bus or invalid running signal | Inspect controller & `forklift_running` diagnostics | System blocks new starts (`ERROR`/`RUNNING_STATE_UNKNOWN`); **never bypass OEM interlocks or manually energize vehicle circuits** |
| **Unexpected shutdown / recovery** | Low backup battery or power interruption | Inspect power-mgmt & boot logs | Wait for hardware auto-restart on stable power; fresh start request required |

---

## Section 19 — License and Project Ownership

No `LICENSE` file exists in this repository, and **no software license or reuse permission has yet been granted**. Licensing, copyright ownership, and distribution terms remain unresolved (`OPEN` decision `FG-DEC-036` in [docs/DECISIONS.md](docs/DECISIONS.md)), pending formal selection by the Project Owner / Legal & Institutional Authority. No open-source license, ownership claim, or institutional/OEM approval should be assumed.

---

## Section 20 — Contact and Project Information

- **Repository:** `https://github.com/officialayush5839-arch/forklift.git`
- **Maintainer / Organization Contact Details:** Pending project publication.
