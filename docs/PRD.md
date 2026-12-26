# ForkliftGuard — Product Requirements Document (PRD)

**Product Name:** ForkliftGuard — AI-Based Forklift Operator Authentication and Ignition Authorization System  
**Document Status:** Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates)  
**Target Environments:** Environment A (Laptop Development Prototype) & Environment B (Raspberry Pi 5 Target Deployment)  

---

## 1. Document Control and Version History

| Field | Value |
|---|---|
| **Document ID** | FG-PRD-001 |
| **Version** | 1.2.1 |
| **Date** | 2026-12-26 |
| **Status** | Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates) |
| **Author(s)** | Senior Product Manager / AI-ML Architect / Embedded & Industrial Automation Engineering |
| **Reviewers** | TBD (Embedded Systems Lead, Industrial Safety Engineer, Forklift OEM Representative, Security Lead) |
| **Target Repository Path** | `docs/PRD.md` |

### Version History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| 1.0.0 | 2026-12-24 | Product & Systems Engineering | Initial complete engineering-grade PRD covering all 30 required sections, functional/non-functional requirements, safety interlocks, and 12-phase roadmap. |
| 1.1.0 | 2026-12-24 | Product & Systems Engineering | Removed fixed 4-operator/slot limit in favor of unbounded enrollment with permanent non-reusable IDs; updated matching to check all enrolled operators before Active status; added physical supervisor emergency override key switch; added backup battery/charging/safe-shutdown power architecture and open questions; documented post-start driver change as "Proposed, to be confirmed"; refined FSM so verification timeouts use `DENIED` and `EXPIRED` is strictly for unused authorizations; updated `OBJ-01` to a measurable FAR limit (TBD). |
| 1.2.0 | 2026-12-26 | Product & Systems Engineering | Aligned Development Roadmap (Section 25) to exact Phases 0–18 from `IMPLEMENTATION_PLAN.md`; added explicit requirements `FR-024`–`FR-029` and open question `OQ-19` (same-track recognition/liveness binding, isolated `forklift_running` input, independent controller expiry, parallel-only supervisor override, automatic RPi restart, `vehicle_prod` API restriction, and electric forklift compatibility); added canonical `SAFETY-*` and `FG-DEC-*` traceability. |
| 1.2.1 | 2026-12-26 | Product & Systems Engineering | Post-audit corrections (`MED-002`, `LOW-001`): added explicit `NFR-002` latency cross-reference to `FR-003` and standardized test IDs to `TEST-*`. |

---

## 2. Executive Summary

**ForkliftGuard** is an offline, edge-AI operator authentication and ignition authorization system designed for **real industrial deployment** to restrict forklift start-up to **registered and active operators** (with 4 operators used only as the initial starting example, and any number of operators supported). Using an in-cabin camera, computer vision face detection, facial embedding recognition, and presentation-attack (liveness) detection, ForkliftGuard verifies the identity of an operator when a start request is initiated via the forklift's normal ignition mechanism.

If and only if all identity, liveness, quality, operator-status, session, and controller-health checks pass within a bounded time window, ForkliftGuard issues a short-lived start authorization request through an **approved, electrically isolated hardware interlock controller**. Under any failure, ambiguity, spoofing attempt, or component fault, the system enforces a **fail-closed (deny-by-default)** policy for new start requests while **never** abruptly cutting power to an already-moving vehicle.

Development follows a strict two-environment progression:
1. **Environment A (Laptop Development):** Full software pipeline, local SQLite database, administrator dashboard, and a software-based ignition simulator with zero physical vehicle wiring.
2. **Environment B (Raspberry Pi 5 Deployment):** Target edge hardware deployment with local AI inference, systemd/autostart supervision, hardware-benchmarked models, and an approved isolated hardware interface prior to any controlled vehicle integration.

---

## 3. Product Vision

To provide an industrial-grade, privacy-preserving, offline edge-AI access control layer for material-handling equipment that prevents unauthorized forklift operation without degrading OEM safety systems, requiring cloud connectivity, or introducing unsafe electrical modifications.

---

## 4. Problem Statement

Unauthorized forklift operation in warehouses, factories, and logistics yards creates severe safety, liability, and asset-damage risks. Traditional key switches, shared PINs, or RFID badges can be lost, lent, or bypassed, failing to verify that the physical person seated in the cabin is an authorized, trained operator.

Existing cloud-based biometric systems are unsuitable for industrial environments due to intermittent or absent network connectivity, latency constraints, and biometric data privacy concerns. Furthermore, naive AI prototypes that directly wire single-board computer GPIO pins into vehicle starter circuits or abruptly kill ignition mid-operation violate industrial electrical and functional safety principles.

ForkliftGuard addresses this gap by combining:
- **Offline edge-AI facial authentication** with multi-frame verification and presentation-attack detection.
- **Strict fail-closed start authorization** coupled with **non-intrusive runtime behavior** (never shutting down a moving forklift).
- **Electrically isolated, OEM-approved hardware interfacing** preceded by full software simulation on a laptop.

---

## 5. Project Objectives

| Objective ID | Objective Description | Measurable Outcome |
|---|---|---|
| **OBJ-01** | Restrict forklift start authorization to registered, active operators (supporting any number of enrolled operators, with 4 as the starting example). | False Acceptance Rate (FAR) $\le$ **TBD** and False Rejection Rate (FRR) $\le$ **TBD**, established via controlled genuine/impostor benchmark testing and testing at the largest expected number of enrolled operators (**TBD**). |
| **OBJ-02** | Operate 100% offline for all inference, database, logging, and dashboard functions. | Zero external network calls required during enrollment, authentication, or diagnostics. |
| **OBJ-03** | Prevent presentation attacks (printed photos, mobile screens, replayed videos). | Liveness detection integrated and benchmarked against defined attack test suite prior to production sign-off. |
| **OBJ-04** | Validate full software stack on Laptop (Env A) using a software ignition simulator before hardware deployment. | 100% of Env A acceptance tests pass prior to Raspberry Pi 5 migration. |
| **OBJ-05** | Deploy and benchmark on Raspberry Pi 5 (Env B) with deterministic resource usage and auto-recovery. | Model inference latency, CPU, and RAM empirically benchmarked on RPi 5 against TBD/agreed targets. |
| **OBJ-06** | Enforce industrial electrical and functional safety via isolated hardware interfaces. | Zero direct RPi GPIO-to-starter wiring; OEM safety mechanisms preserved; fail-closed on new starts only. |

---

## 6. Project Scope

### 6.1 In Scope (Release 1.0)
- **AI/CV Pipeline:** Real-time face detection (YuNet baseline), face alignment (OpenCV), embedding extraction (SFace baseline), cosine similarity matching, multi-frame verification, and dedicated liveness/anti-spoofing detection.
- **Model Benchmarking:** Evaluation of YuNet + SFace against alternative candidates (e.g., SCRFD + ArcFace) on Raspberry Pi 5.
- **Operator Management:** Unlimited operator registration using permanent, non-reusable `operator_id` values (4 operators used as the starting example), administrator-gated enrollment, activation, deactivation, reactivation, re-enrollment, and removal.
- **Authorization Engine:** 11-state finite state machine (`IDLE` through `EXPIRED`), short-lived session-bound authorization, and deny-by-default logic.
- **Ignition Interface & Supervisor Override:** Software ignition simulator (Env A) and isolated ignition-request sensing + approved start-authorization controller interface (Env B), plus a physical supervisor emergency override key switch for face-system failure.
- **Power Management (Env B):** Backup battery with protected charging and voltage conversion from the forklift, low-battery warning, and safe shutdown.
- **Local Persistence:** Offline SQLite database storing operator metadata, embeddings, authentication events, and system events.
- **Local Admin Dashboard:** Operational web/local UI with Overview, Operator Management, Authentication History, and System Diagnostics.
- **Reliability & Monitoring:** Watchdog/auto-start, camera disconnect detection, fault logging, and graceful error handling.

### 6.2 Out of Scope (Explicitly Excluded)
- Cloud analytics, remote telemetry sync, or external cloud storage of biometric data.
- Employee payroll, time-and-attendance tracking, shift scheduling, or HR management.
- Fleet-wide telematics, GPS tracking, load-weight monitoring, or impact sensing.
- Multi-forklift centralized identity synchronization (Release 1.0 is standalone per unit).
- Training a custom face recognition neural network from scratch (enrollment-based embedding extraction is mandated).
- Direct physical modification of OEM forklift safety interlocks (seat switch, seatbelt interlock, emergency stop, braking).
- Continuous post-start driver-change detection (mid-shift operator swap without turning off the forklift): **known limitation in Release 1.0 ("Proposed, to be confirmed")**; the system MUST NEVER stop a running forklift.

---

## 7. Stakeholders and User Roles

| Role | Description | Key Responsibilities & Access |
|---|---|---|
| **Forklift Operator** | Trained personnel (any number of enrolled, active operators) authorized to operate the forklift. | Initiates normal ignition; looks toward cabin camera during authentication; no admin UI access. |
| **Site / System Administrator / Supervisor** | Authorized supervisor or safety manager responsible for operator lifecycle and emergency override key custody. | Authenticates to Admin Dashboard; enrolls, activates, deactivates, re-enrolls, and removes operators; reviews audit logs and diagnostics; holds physical emergency override key and logs every override use. |
| **Embedded / AI Engineer** | Technical team building, benchmarking, and maintaining ForkliftGuard. | Develops Env A prototype, benchmarks models on RPi 5 (Env B), calibrates thresholds, maintains software. |
| **Industrial Automation / Electrical Engineer** | Qualified engineer designing the isolated sensing and interlock interface. | Designs/selects opto-isolated/relay interlock controller, performs hazard analysis, ensures OEM compliance. |
| **Forklift OEM / Safety Reviewer** | Manufacturer representative or certified safety auditor. | Reviews electrical schematic, approves vehicle integration, validates preservation of OEM safety systems. |

---

## 8. User Personas

### Persona 1: Authorized Forklift Operator ("Rajesh")
- **Context:** Works warehouse shifts in varying indoor/semi-outdoor lighting; may wear safety glasses, high-vis vest, or hard hat.
- **Goal:** Start the forklift quickly using the normal key/start switch without complex extra steps.
- **Pain Points:** Delays during shift handover; false rejections due to lighting or glasses; unclear feedback if positioning is off.

### Persona 2: Warehouse Safety Administrator ("Meera")
- **Context:** Manages certified operators for a specific forklift; responsible for compliance and incident investigation.
- **Goal:** Enroll new operators in under a few minutes, immediately deactivate an operator whose certification expires, and inspect who attempted to start the forklift and why any attempt was denied.
- **Pain Points:** Complex UIs, inability to verify if the camera/AI system is healthy before a shift begins.

### Persona 3: Embedded & Industrial Integration Engineer ("Vikram")
- **Context:** Responsible for migrating the validated laptop prototype to Raspberry Pi 5 and integrating with an approved interlock controller.
- **Goal:** Clear state-machine contracts, deterministic failure modes, reproducible benchmarks on RPi 5, and zero ambiguity on electrical isolation boundaries.

---

## 9. User Journeys

### Journey 1: Authorized Operator Start-Up
1. Operator sits in cabin and activates normal ignition mechanism (key turn / start button).
2. Isolated sensing interface signals `START_REQUESTED` to ForkliftGuard.
3. Camera activates (`CAPTURING`), detects face (`DETECTING`), validates blur/exposure/pose (`QUALITY_CHECK`).
4. System extracts embeddings across multiple frames (`RECOGNIZING`) and verifies liveness (`LIVENESS_CHECK`).
5. All checks pass; system enters `AUTHORIZED`, issues a short-lived start authorization to the interlock controller, and logs `AUTHORIZED` in SQLite.
6. Operator starts the forklift within the authorization window; authorization expires (`EXPIRED`) after use or timeout.

### Journey 2: Unauthorized / Spoof Attempt
1. Unknown person or someone holding a photo/phone approaches and triggers ignition.
2. System captures frames and either fails `RECOGNIZING` (score below threshold or insufficient margin) or fails `LIVENESS_CHECK`.
3. System transitions to `DENIED`, does **not** issue start authorization, logs the event with reason code (e.g., `UNKNOWN_IDENTITY` or `LIVENESS_FAILED`), and returns to `IDLE` after cooldown.

### Journey 3: Administrator Operator Enrollment
1. Administrator logs into the local Admin Dashboard with admin credentials.
2. Creates a new operator profile (system assigns a permanent, non-reusable `operator_id`), enters display name, and records informed biometric consent.
3. Guided capture collects multiple face samples across slight pose variations while enforcing quality checks.
4. System generates and stores facial embeddings locally, marks enrollment complete, and allows Administrator to activate the operator.

---

## 10. End-to-End System Workflow

```
[1. Ignition Request] (Normal key/switch -> Isolated Input Interface)
         │
         ▼
[2. Camera Activation] (Start fresh auth session + session timeout timer)
         │
         ▼
[3. Face Detection] (YuNet detects face(s) & landmarks)
         │
         ▼
[4. Face Quality Validation] (Face count == 1, blur, exposure, size, pose)
         │
         ▼
[5. Face Recognition] (OpenCV align -> SFace embedding -> Cosine sim vs ALL enrolled templates + margin + multi-frame)
         │
         ▼
[6. Liveness Verification] (Dedicated anti-spoofing model evaluates live vs presentation attack)
         │
         ▼
[7. Authorization Decision] (Identity + Threshold + Consistency + Liveness + Active Status + Session + Timeout + Controller Health)
         │
    ┌────┴────┐
    │ PASS    │ FAIL / TIMEOUT / ERROR
    ▼         ▼
[8a. Short-Lived Start Auth]    [8b. Deny Start Auth]
    │                               │
    └──────────────┬────────────────┘
                   ▼
[9. Audit Logging] (SQLite: timestamp, session_id, operator_id, result, reason_code, scores, system_status)
```

---

## 11. System Overview

ForkliftGuard is architected as a modular, offline-first edge application composed of six logical subsystems:
1. **Vision & Capture Subsystem:** Abstracts camera acquisition (USB/CSI/Webcam), frame buffering, and hardware disconnect detection.
2. **AI Inference Pipeline:** Executes face detection, landmark alignment, quality gating, embedding extraction, and liveness verification.
3. **Authorization State Machine & Engine:** Manages session lifecycle, multi-frame aggregation, threshold/margin evaluation, and fail-closed decisioning.
4. **Ignition & Interlock Adapter:** Swappable interface supporting a **Software Ignition Simulator** (Env A) and an **Approved Hardware Interlock Controller** (Env B) over an isolated protocol.
5. **Local Persistence Layer (SQLite):** Stores operator profiles, encrypted/protected biometric templates, authentication audit logs, and system diagnostic events.
6. **Local Administrator Dashboard:** Lightweight local web interface for operational status, operator management, audit log inspection, and diagnostics.

---

## 12. AI and Computer Vision Requirements

### 12.1 Initial Baseline Architecture & Benchmarking Mandate

| Stage | Initial Baseline | Purpose | Production Readiness Status |
|---|---|---|---|
| **Face Detection** | YuNet | Detect operator face(s) and 5-point facial landmarks | **Baseline Candidate** — Must be benchmarked |
| **Face Alignment** | OpenCV | Affine warp/align face crop using detected landmarks | **Standard Utility** |
| **Face Recognition** | SFace | Generate fixed-length facial embedding vector | **Baseline Candidate** — Must be benchmarked |
| **Face Comparison** | Cosine Similarity | Compute similarity against enrolled operator templates | **Standard Metric** |
| **Liveness Detection** | Dedicated Anti-Spoofing Model | Distinguish live human face from presentation attacks | **Proposed / Unvalidated** — Model selection & validation required |

**Critical Architectural Rules:**
- **No Training from Scratch:** The system MUST NOT train a custom face recognition model from scratch for a small operator set. It MUST use a pre-trained embedding model with enrollment-based template comparison.
- **Alternative Benchmarking:** YuNet + SFace MUST NOT be assumed production-ready without empirical evidence. The team MUST benchmark alternative combinations (specifically **SCRFD + ArcFace**, and other lightweight ONNX/NCNN/OpenVINO candidates) for accuracy, inference latency, RAM/CPU consumption, and Raspberry Pi 5 compatibility.
- **Threshold Calibration:** Similarity thresholds and top-1 vs top-2 identity margins MUST be calibrated empirically using genuine and impostor sample distributions—never hardcoded without validation data.
- **Model Licensing:** All selected models (weights and runtimes) MUST have their open-source or commercial licenses (e.g., MIT, Apache-2.0, non-commercial restrictions) documented and verified for redistribution/deployment before Phase 9.

### 12.2 Face Detection Requirements
- Detect faces in real time from the live camera stream.
- Extract facial landmarks required for geometric alignment.
- Enforce **exact face count = 1** (reject 0 faces or ≥2 faces in the authentication frame).
- Evaluate image quality metrics: sharpness/blur (e.g., Laplacian variance), brightness/exposure (under/over-exposure), minimum face bounding-box size, and head-pose/orientation bounds.
- Handle reasonable variations in head position and ambient lighting; reject unsuitable frames rather than passing degraded crops to recognition.
- Detect camera disconnection, frozen frames, or frame acquisition timeouts immediately and transition to `ERROR`.

### 12.3 Face Recognition Requirements
- Accurately recognize registered, **Active** operators across any enrolled population size (benchmarked up to the largest expected number of operators, `TBD`) and reject unknown individuals.
- Compare each probe embedding against **ALL enrolled operator templates** (both `Active` and `Inactive`), and then check the matched operator's `Active` status so that deactivated operators are explicitly identified and denied with `reason_code = OPERATOR_INACTIVE`.
- Generate deterministic, consistent embeddings for aligned face crops.
- Enforce **both**:
  1. **Absolute Similarity Threshold ($\tau_{sim}$):** Best match score $\ge \tau_{sim}$.
  2. **Disambiguation Margin ($\Delta_{margin}$):** Difference between best and second-best operator similarity scores $\ge \Delta_{margin}$ (prevents ambiguous matches between similar-looking operators).
- **Multi-Frame Consistency:** Authorization MUST NOT be granted from a single uncertain frame. Require $K$ consistent matching frames out of $N$ consecutive/windowed valid frames (exact $K, N$ to be calibrated in Phase 4/8).

### 12.4 Liveness (Anti-Spoofing) Requirements
- **Distinction of Status:** A simple eye-blink detector MUST NOT be treated as sufficient security. Any liveness capability is classified as **Proposed** until empirically validated against a physical attack test suite.
- **Attack Vectors to Evaluate:**
  - Printed photograph attacks (matte/glossy paper, varying sizes).
  - Mobile phone / tablet screen photograph attacks (glare, moiré, bezel).
  - Replayed video attacks (held phone/tablet playing recorded operator video).
  - Other relevant presentation attacks (e.g., cutouts/masks as applicable to threat model).
- Liveness verification MUST run on valid detected face frames and produce a pass/fail + confidence score logged per session.
- **Same-Track Recognition and Liveness Binding (`SAFETY-007`, `FG-DEC-004`):** Recognition and liveness evidence MUST correspond to the **same tracked face (`track_id`)** and the **same authentication session**. Evidence from different face tracks MUST NEVER be combined. If the track changes or is lost beyond the configured tolerance (`TBD`), previous verification evidence becomes invalid and verification MUST restart using a new valid evidence sequence. Recognition success alone or liveness success alone MUST NEVER grant authorization.

---

## 13. Operator Enrollment Requirements

### 13.1 Operator Capacity and Permanent Identity Model
ForkliftGuard supports **any number of registered operators** (there is no fixed 4-operator limit; four operators are used solely as an initial starting example). Each enrolled person MUST be assigned a **permanent `operator_id` that is never reused**, even if the operator is deactivated or removed.

| Operator ID (Example) | Display Name (Example) | Status Options |
|---|---|---|
| `OP-0001` | Operator 1 | `Pending`, `Active`, `Inactive`, `Removed` |
| `OP-0002` | Operator 2 | `Pending`, `Active`, `Inactive`, `Removed` |
| `OP-0003` | Operator 3 | `Pending`, `Active`, `Inactive`, `Removed` |
| `OP-0004` | Operator 4 | `Pending`, `Active`, `Inactive`, `Removed` |
| *...N* | *Additional Operators* | `Pending`, `Active`, `Inactive`, `Removed` |

### 13.2 Nine-Step Enrollment Process
1. **Administrator Authentication:** Admin logs into local dashboard with valid credentials.
2. **Profile Creation:** Admin creates a new operator profile and enters display name and consent confirmation.
3. **Permanent ID Assignment:** System assigns a unique, permanent `operator_id` that is never reused.
4. **Multi-Sample Capture:** Camera captures multiple face samples (e.g., frontal, slight left/right/up/down) during a guided session.
5. **Quality Validation:** Each sample is checked for single face, blur, exposure, size, and landmark confidence; poor samples are rejected automatically.
6. **Embedding Generation:** Recognition model generates embeddings for accepted samples.
7. **Secure Template Storage:** Embeddings (and model/preprocessing versions) are stored in SQLite; raw enrollment images are discarded or strictly protected per retention policy.
8. **Administrator Confirmation:** Admin reviews enrollment summary and confirms.
9. **Activation:** Operator becomes eligible for authentication **only** once status is set to `Active`.

### 13.3 Operator Management Capabilities (Admin-Only)
- Add operator (no fixed 4-operator cap; permanent non-reusable ID assigned).
- View operator details (ID, name, status, enrollment date, template version).
- Activate / Deactivate / Reactivate an operator (immediate effect on next auth session).
- Re-enroll an operator (replaces/updates templates, increments/records timestamp).
- Remove an operator (deletes biometric templates; marks record `Removed` and preserves permanent `operator_id` so it is never reused and audit history remains intact).
- View enrollment status and per-operator authentication history.

---

## 14. Authentication and Authorization Requirements

### 14.1 Complete 9-Step Authentication Workflow
1. **Ignition Request:** Operator triggers normal ignition mechanism; isolated input interface signals request.
2. **Camera Activation:** System initializes a fresh `session_id`, starts the maximum ignition wait / verification timeout timer (`TBD` seconds), and activates the camera stream.
3. **Face Detection:** YuNet (or benchmarked detector) locates face and landmarks.
4. **Face Quality Validation:** System verifies face count = 1, visibility, blur, exposure, face size, and pose.
5. **Face Recognition:** Aligned face embedding is compared against **ALL enrolled operator templates** (both `Active` and `Inactive`) so deactivated operators are still identified.
6. **Liveness Verification:** Dedicated anti-spoofing model evaluates presentation-attack likelihood.
7. **Authorization Decision:** Engine verifies ALL conditions simultaneously:
   - Identity match $\ge \tau_{sim}$ and margin $\ge \Delta_{margin}$.
   - Multi-frame consistency satisfied.
   - Liveness check passed.
   - Matched operator status is `Active` (if `Inactive`, deny with `OPERATOR_INACTIVE`).
   - Session is valid and within the maximum ignition wait timeout (`TBD`).
   - Hardware interlock controller health check is `OK`.
8. **Start Authorization:** If all checks pass, issue a short-lived start authorization to the approved interlock controller (or simulator). Otherwise, deny.
9. **Audit Logging:** Persist result, timestamp, `session_id`, `operator_id` (if known), `reason_code`, `similarity_score`, `liveness_result`, and `software_version` to SQLite.

### 14.2 Authorization State Machine

Every authentication session MUST follow this deterministic state machine:

| State | Meaning | Entry Conditions | Exit Conditions | Permitted Transitions | Failure Handling |
|---|---|---|---|---|---|
| `IDLE` | System ready, waiting for ignition request. | Boot complete & health OK, or cooldown finished after prior session. | Ignition request detected, or critical fault detected. | `START_REQUESTED`, `ERROR` | If background health check fails (camera/DB/controller), transition to `ERROR`. |
| `START_REQUESTED` | Ignition request received; initializing session. | Rising/active signal from isolated ignition-request input while in `IDLE`. | Session ID created & camera initialized; or verification timeout/fault. | `CAPTURING`, `DENIED`, `ERROR` | Reject duplicate/stale requests; if camera/DB unavailable -> `ERROR`; if verification timeout reached -> `DENIED` (`VERIFICATION_TIMEOUT`). |
| `CAPTURING` | Acquiring video frames from cabin camera. | Camera stream active for current `session_id`. | Frame acquired; or verification timeout/disconnect. | `DETECTING`, `DENIED`, `ERROR` | On disconnect -> `ERROR`; on verification timeout -> `DENIED` (`VERIFICATION_TIMEOUT`). |
| `DETECTING` | Running face detection model on captured frame. | Valid frame buffer available. | Face detection inference completes. | `QUALITY_CHECK`, `CAPTURING` (retry within timeout), `DENIED`, `ERROR` | If 0 faces or >1 face, retry until verification timeout -> `DENIED` (`NO_FACE` / `MULTIPLE_FACES` / `VERIFICATION_TIMEOUT`). If model crashes -> `ERROR`. |
| `QUALITY_CHECK` | Validating blur, exposure, face size, and pose. | Exactly 1 face + landmarks detected. | Quality thresholds passed; or retry/timeout. | `RECOGNIZING`, `CAPTURING` (retry), `DENIED`, `ERROR` | Unsuitable frames are discarded; if verification timeout reached without valid frame -> `DENIED` (`POOR_QUALITY` / `VERIFICATION_TIMEOUT`). |
| `RECOGNIZING` | Extracting embedding & matching against ALL enrolled templates. | Quality-validated, aligned face crop available. | Multi-frame match resolved, or mismatch/inactive/timeout. | `LIVENESS_CHECK`, `CAPTURING` (need more frames), `DENIED`, `ERROR` | Below threshold/margin -> `DENIED` (`UNKNOWN_OPERATOR` / `AMBIGUOUS_MATCH`); inactive -> `DENIED` (`OPERATOR_INACTIVE`); timeout -> `DENIED` (`VERIFICATION_TIMEOUT`). |
| `LIVENESS_CHECK` | Evaluating anti-spoofing / presentation attack. | Multi-frame identity match succeeded. | Liveness passed; or spoof detected/timeout. | `AUTHORIZED`, `DENIED`, `ERROR` | Spoof detected -> `DENIED` (`LIVENESS_FAILED`); timeout -> `DENIED` (`VERIFICATION_TIMEOUT`); model error -> `ERROR`. |
| `AUTHORIZED` | All checks passed; short-lived start auth issued. | Identity + liveness + active status + controller health + valid session all true. | Ignition started, or unused authorization window expires. | `EXPIRED`, `IDLE`, `ERROR` | If controller fails to ack or comm drops -> `ERROR` (do not assume started). |
| `DENIED` | Start authorization explicitly refused (including verification timeouts). | Any verification check fails or maximum ignition wait timeout elapses before authorization. | Denial logged and cooldown timer completes. | `IDLE`, `ERROR` | Log `reason_code`; ensure interlock remains locked; never issue start pulse. |
| `ERROR` | System fault (camera, AI, DB, or controller failure). | Critical component failure or unhandled exception. | Fault cleared & health check passes; or manual recovery. | `IDLE` | **Fail-closed:** block all new start authorizations; log `SystemEvent` with severity `ERROR`/`CRITICAL`. |
| `EXPIRED` | Granted authorization was not used in time. | Authorization TTL timer expires after `AUTHORIZED` without an ignition start. | Cleanup complete, interlock reset. | `IDLE`, `ERROR` | Invalidate unused session token/command; reject any late/stale start commands. |

**Session Binding Rule:** A successful `AUTHORIZED` state MUST be bound to one fresh `session_id` and MUST automatically transition to `EXPIRED` if not used within its configured short-lived duration (`TBD` seconds). Verification timeouts prior to `AUTHORIZED` MUST transition to `DENIED`, never `EXPIRED`. Maximum wait at ignition is `TBD` seconds.

---

## 15. Ignition-Control Requirements

> [!CAUTION]
> **CRITICAL INDUSTRIAL SAFETY RULE:** The Raspberry Pi 5 MUST NOT directly connect GPIO pins to the forklift's ignition switch, starter solenoid, fuel/traction controller, or high-current vehicle wiring.

1. **Isolated Ignition-Request Sensing:** Ignition start requests MUST be sensed through an electrically isolated input interface (e.g., opto-isolated digital input rated for forklift battery transients).
2. **Approved Start-Authorization Controller:** Start permission MUST be transmitted to an approved, industrial-grade interlock controller/relay module over a defined interface with hardware-level electrical protection (flyback diodes, transient voltage suppression, galvanic isolation, fusing).
3. **Short-Lived Authorization, Independent Controller Expiry & Anti-Replay (`SAFETY-002`, `FG-DEC-006`):** Start authorization is short-lived (`TBD` duration), single-use, and session-bound. **Expiry MUST be enforced independently by the controller itself** so expiry remains effective even if the Raspberry Pi crashes, loses power, or becomes unresponsive. The application cannot be the sole enforcement mechanism. Expiry applies only to an unconsumed authorization and MUST NEVER stop an already-running forklift. The controller MUST reject stale, expired, or duplicate commands.
4. **Isolated `forklift_running` Hardware Interface (`SAFETY-003`, `SAFETY-004`, `FG-DEC-007`):** An isolated vehicle-status hardware input (`forklift_running`) MUST determine whether the forklift is already running and detect when a start authorization has been consumed. While the forklift is running, new authentication/start requests MUST be ignored. When running-state is unknown or the signal is lost/invalid, the system MUST treat it as unsafe for granting new authorization and NEVER issue a new start. *(Electrical signal details remain subject to qualified engineering and OEM approval.)*
5. **Power, Backup Battery, Safe Shutdown, Automatic Restart & Off-State Behavior (`SAFETY-011`, `SAFETY-012`, `FG-DEC-011`):**
   - In Environment B, the Raspberry Pi 5 stays powered using a dedicated **backup battery** that recharges from the forklift while the forklift runs.
   - Power electronics MUST include **protected charging and voltage conversion** (over-voltage, reverse-polarity, surge/load-dump, and short-circuit protection).
   - The system MUST monitor battery state, issue a **low-battery warning**, and perform a **safe shutdown** before critical depletion to prevent SQLite corruption.
   - Power-management hardware MUST **automatically restart the Raspberry Pi after stable power returns**, without interfering with an already-running forklift; hardware and recovery validation are required (`FG-DEC-024`).
   - **If the system is off** (powered down, depleted, or unbooted), **no normal start authorization may be granted** (fail-closed), except via the physical Supervisor Emergency Override below.
   - A **maximum wait at ignition (`TBD` seconds)** MUST be enforced so the operator is not left waiting indefinitely during a fault or slow boot.
6. **Parallel-Only Supervisor Emergency Override (`SAFETY-008`, `SAFETY-011`, `FG-DEC-028`):**
   - A **physical key switch**, held **only by an authorized supervisor**, MUST operate **strictly in parallel with the authorization controller only** to allow starting when the face authentication system itself has failed (including when the Raspberry Pi is off).
   - It MUST NOT bypass OEM safety interlocks, disable emergency-stop functionality, defeat seat-switch or operator-presence requirements, bypass parking-brake logic, directly energize high-current circuits, or create an alternate unsafe vehicle-control path.
   - Exact design requires qualified electrical engineering and OEM approval (`FG-DEC-028`).
   - **Mandatory Audit Record:** Every single use of the emergency override MUST record the **time, person, and reason**—logged electronically if the system is up and sensing the override, or **recorded on paper** in a controlled supervisor logbook if the system is down.
7. **Build-Profile API Restriction (`SAFETY-010`, `FG-DEC-009`):** `POST /api/authentication/start` may be used ONLY in permitted development or simulation environments (`laptop_dev` / `bench_test`) and MUST be **disabled in `vehicle_prod` builds**. Production vehicle start requests MUST originate from the approved hardware interface; external API calls MUST NOT be able to initiate a real vehicle start authorization, and production configuration MUST fail safely if accidentally enabled.
7. **Preservation of OEM Safety Mechanisms:** ForkliftGuard is an **additive authorization layer**. It MUST NOT bypass, override, or modify OEM safety systems (seat occupancy switch, seatbelt interlock, neutral-start switch, emergency stop, tilt/mast interlocks).
8. **Critical Fail-Closed vs. Runtime Behavior:**
   - **NO new start authorization** (via normal face flow) if: camera fails, recognition fails, liveness fails, database is unavailable, AI application crashes, controller communication fails, or the Raspberry Pi is off.
   - **NEVER abruptly shut down** an already-moving or running forklift if face recognition fails or the operator's face leaves the camera frame during operation.
   - **Post-Start Driver Change (Known Limitation):** Detecting a driver change after the forklift has already started is a **known limitation in Release 1.0 ("Proposed, to be confirmed")**; the system MUST NEVER stop a running forklift.
9. **Vehicle Integration Gate:** Physical integration on any real forklift requires forklift manufacturer (OEM) approval, qualified electrical/automation engineering review, formal hazard analysis (FMEA/ISO 13849 or equivalent), and controlled bench/field testing.

---

## 16. Administrator Dashboard Requirements

The local Administrator Dashboard MUST be simple, responsive, and purely operational (no cloud analytics, payroll, attendance, or fleet management).

| Section | Required Elements & Capabilities |
|---|---|
| **A. Overview** | Current system state (`IDLE`, `ERROR`, etc.); Camera connection status; AI model load status; Controller communication status; Battery/power status (Env B); Supervisor override switch state (when system is on); Count of enrolled & active operators; Recent authentication events summary. |
| **B. Operator Management** | Table of all enrolled operators (unbounded list; permanent `operator_id`) showing `operator_id`, `display_name`, enrollment status, authorization status (`Active`/`Inactive`/`Removed`), registration date; Actions: Add/Enroll, Activate/Deactivate, Re-enroll, Remove (all gated by admin login). |
| **C. Authentication History** | Filterable/paginated table showing Timestamp, `operator_id` / name (if known), Result (`AUTHORIZED`/`DENIED`/`ERROR`), Rejection `reason_code`, `session_id`, and relevant diagnostic/score metadata. |
| **D. System Diagnostics** | Live health indicators for Camera, AI Models (detector, recognizer, liveness), SQLite Database, Interlock Controller / Simulator, Application uptime/health, and recent `SystemEvents` error history. |

---

## 17. Database and Data Requirements

The system MUST use **SQLite** in offline mode with WAL (Write-Ahead Logging) enabled for crash resilience.

### 17.1 Logical Entities

1. **`Operators`**
   - `operator_id` (PK, permanent, non-reusable unique ID, e.g., `OP-0001`, `OP-0002`, ...)
   - `display_name` (TEXT, NOT NULL)
   - `status` (ENUM/TEXT: `Pending`, `Active`, `Inactive`, `Removed`)
   - `created_at` (ISO-8601 UTC timestamp)
   - `updated_at` (ISO-8601 UTC timestamp)
   - `enrolled_at` (ISO-8601 UTC timestamp, nullable)

2. **`FaceTemplates`**
   - `template_id` (PK, UUID/INTEGER)
   - `operator_id` (FK -> `Operators.operator_id`)
   - `embedding` (BLOB/encrypted vector)
   - `model_version` (TEXT, e.g., `sface_2021dec`)
   - `preprocessing_version` (TEXT)
   - `created_at` (ISO-8601 UTC timestamp)

3. **`AuthenticationEvents`**
   - `event_id` (PK, UUID/INTEGER)
   - `session_id` (TEXT, NOT NULL)
   - `timestamp` (ISO-8601 UTC timestamp)
   - `operator_id` (TEXT, nullable if unknown)
   - `result` (TEXT: `AUTHORIZED`, `DENIED`, `ERROR`, `EXPIRED`)
   - `reason_code` (TEXT, e.g., `MATCH_OK`, `UNKNOWN_FACE`, `LIVENESS_FAILED`, `POOR_QUALITY`, `CAMERA_FAULT`)
   - `similarity_score` (REAL, nullable)
   - `liveness_result` (TEXT/REAL, nullable)
   - `software_version` (TEXT)

4. **`SystemEvents`**
   - `event_id` (PK, UUID/INTEGER)
   - `timestamp` (ISO-8601 UTC timestamp)
   - `component` (TEXT: `CAMERA`, `AI_DETECTOR`, `AI_RECOGNIZER`, `AI_LIVENESS`, `DATABASE`, `CONTROLLER`, `AUTH_ENGINE`, `DASHBOARD`)
   - `severity` (TEXT: `INFO`, `WARNING`, `ERROR`, `CRITICAL`)
   - `event_code` (TEXT)
   - `details` (TEXT)

### 17.2 Data Protection, Retention, Backup, and Git Hygiene
- **Git Hygiene:** Real operator photographs, biometric embeddings, SQLite database files containing PII, and admin credentials MUST NEVER be committed to Git (enforced via `.gitignore` and pre-commit checks).
- **Storage Protection:** Biometric embeddings at rest MUST be protected (OS-level file permissions + encryption at rest / SQLCipher or application-level key management where feasible).
- **Retention & Deletion:** Removing an operator MUST permanently delete their `FaceTemplates` records. Audit log retention period is `TBD` (configurable).
- **Backup & Recovery:** Automated/manual local encrypted backup procedure for SQLite DB; integrity check (`PRAGMA integrity_check`) on startup.

---

## 18. Functional Requirements

| ID | Category | Name | Description | Priority | Acceptance Criteria | Dependencies |
|---|---|---|---|---|---|---|
| **FR-001** | Camera Management | Camera Initialization & Acquisition | System shall initialize the configured camera (laptop webcam/USB in Env A; RPi/USB camera in Env B) and acquire frames on demand or continuously during active sessions. | Must Have | Camera opens without error; frames are delivered at target resolution; frame read failure triggers fault within `< 2s` (exact TBD). | None |
| **FR-002** | Camera Management | Camera Disconnection Detection | System shall detect physical camera disconnection, driver hang, or stale/frozen frames. | Must Have | Unplugging camera during `IDLE` or `CAPTURING` transitions system to `ERROR`, logs `SystemEvent`, and blocks start authorization. | FR-001 |
| **FR-003** | Face Detection | Real-Time Face & Landmark Detection | System shall detect faces and extract facial landmarks using YuNet (or benchmarked detector). | Must Have | Bounding box and landmarks returned for visible faces in valid frames; 0-face and multi-face counts accurately reported; per-frame detection latency bounded to support end-to-end `NFR-002` target (`TBD` ms per-frame, established in `PH-04`/`PH-14`). | FR-001, NFR-002 |
| **FR-004** | Face Quality Validation | Single-Face & Quality Gate | System shall reject frames with 0 or >1 faces, excessive blur, poor exposure, insufficient face size, or extreme pose. | Must Have | Blurry, dark, clipped, or multi-face frames are rejected before recognition with specific quality reason codes. | FR-003 |
| **FR-005** | Operator Enrollment | Unbounded Guided Enrollment with Permanent IDs | System shall allow an authenticated admin to enroll any number of operators (4 used as starting example), assigning each a permanent, non-reusable `operator_id` and storing quality-checked embeddings. | Must Have | Admin can enroll any number of operators; assigned `operator_id` is never reused even after removal; templates stored with `model_version` and `preprocessing_version`. | FR-004, FR-014 |
| **FR-006** | Face Recognition | Embedding Extraction & All-Enrolled Matching | System shall align detected faces, generate embeddings, and compute cosine similarity against **ALL enrolled operator templates** (`Active` and `Inactive`), then check `Active` status. | Must Have | Registered `Active` operators match above $\tau_{sim}$ with margin $\ge \Delta_{margin}$; unknown faces score below threshold or fail margin; `Inactive` operators are matched and passed to status check. | FR-003, FR-005 |
| **FR-007** | Face Recognition | Multi-Frame Verification | System shall require $K$ consistent identity matches across $N$ valid frames before accepting identity. | Must Have | Single-frame transient match does not authorize; $K$ consistent frames within maximum ignition wait passes identity stage. | FR-006 |
| **FR-008** | Face Recognition | Inactive Operator Detection | System shall identify when a face matched against all enrolled operators belongs to an `Inactive` operator and deny start. | Must Have | Deactivated operator is identified from the enrolled set, denied with `reason_code = OPERATOR_INACTIVE`, and logged. | FR-006 |
| **FR-009** | Liveness Verification | Presentation-Attack Detection | System shall evaluate detected face frames using a dedicated anti-spoofing model to reject printed photos, phone screens, and video replays. | Must Have | Validated liveness module rejects spoof test cases and logs `LIVENESS_FAILED`; proposed features clearly marked until validated. | FR-003, FR-004 |
| **FR-010** | Authorization | Deny-by-Default Authorization Engine | System shall execute the 11-state FSM and grant `AUTHORIZED` only when identity, margin, multi-frame, liveness, active status, session validity, timeout, and controller health all pass. | Must Have | Failing any single condition results in `DENIED` or `ERROR`; no start command issued. | FR-006, FR-007, FR-009 |
| **FR-011** | Authorization | Short-Lived Session Binding | System shall bind `AUTHORIZED` to one fresh `session_id` and transition to `EXPIRED` **only** if that authorization is not used within its configured TTL (verification timeouts transition to `DENIED`). | Must Have | Unused authorization transitions to `EXPIRED` after TTL; verification timeouts transition to `DENIED`; duplicate or late start commands are rejected. | FR-010 |
| **FR-012** | Ignition Simulation | Software Ignition Simulator (Env A) | System shall provide a software-based ignition trigger and virtual interlock state display for laptop testing. | Must Have | Developer can trigger `START_REQUESTED`, observe state transitions, and verify virtual relay state without hardware. | FR-010 |
| **FR-013** | Hardware Interface | Isolated Interlock Controller Interface (Env B) | System shall sense isolated ignition requests and send short-lived start authorization to an approved interlock controller with heartbeat monitoring. | Must Have | Controller receives valid auth token; loss of heartbeat transitions system to `ERROR` and blocks new starts. | FR-010 |
| **FR-014** | Administrator Auth | Admin Authentication & Access Control | System shall require administrator authentication for all enrollment, operator management, and configuration actions. | Must Have | Unauthenticated requests to admin endpoints/UI are rejected (HTTP 401/403). | FR-017 |
| **FR-015** | Operator Management | Operator Lifecycle Operations | System shall allow admins to view, activate, deactivate, re-enroll, and remove any enrolled operator without reusing permanent IDs. | Must Have | Status changes take effect immediately on the next authentication session; removal deletes templates and preserves permanent `operator_id` against reuse. | FR-005, FR-014 |
| **FR-016** | Authentication History | Audit Log Viewing & Filtering | System shall display authentication events with timestamp, operator ID, result, reason code, and session ID in the dashboard. | Must Have | Every auth attempt (pass/fail/error) appears in the dashboard history view within 1 second of completion. | FR-017 |
| **FR-017** | Database Management | Offline SQLite Persistence | System shall persist Operators, FaceTemplates, AuthenticationEvents, and SystemEvents in a local SQLite database. | Must Have | Data persists across application reboots; startup runs `PRAGMA integrity_check`. | None |
| **FR-018** | System Monitoring | Live Diagnostics & Health Checks | System shall continuously monitor camera, AI models, database, and controller health and expose status on the dashboard. | Must Have | Component failure updates diagnostics status and logs a `SystemEvent`. | FR-017 |
| **FR-019** | Error Handling | Fail-Closed Fault Handling | System shall transition to `ERROR` on critical faults, block new starts, and never crash silently or leave interlock energized. | Must Have | Simulated DB lock, model load failure, or camera disconnect results in `ERROR` state and `0` start authorizations. | FR-010, FR-018 |
| **FR-020** | Offline Operation | Zero-Network Autonomous Execution | System shall execute all boot, inference, DB, and dashboard operations with network interfaces disabled. | Must Have | Full end-to-end authentication and admin workflow succeeds with Wi-Fi/Ethernet disconnected. | All |
| **FR-021** | Hardware Interface | Supervisor Emergency Override Key Switch | System shall support a physical key switch, held only by a supervisor, that allows starting the forklift when the face system itself has failed (including when the Pi is off), skipping only the face check and never bypassing OEM safety systems. | Must Have | Turning supervisor key allows start even with RPi powered off; OEM seat/belt/e-stop interlocks remain enforced; every use is logged (electronically if system is up, or on paper if down) with time, person, and reason. | FR-013 |
| **FR-022** | Power Management | Backup Battery, Protected Charging & Safe Shutdown | In Env B, the system shall stay powered via a backup battery recharged from the forklift while running, with protected charging/voltage conversion, low-battery warning, safe shutdown, and no normal start authorization if the system is off. | Must Have | System warns on low battery, executes clean shutdown before critical voltage, blocks normal starts when off, and charges safely without electrical faults while forklift runs. | FR-013, FR-017 |
| **FR-023** | Authorization | Maximum Ignition Wait Timeout | System shall enforce a maximum wait time (`TBD` seconds) at ignition from `START_REQUESTED` before failing verification to `DENIED`. | Must Have | If verification does not complete within `TBD` seconds, state transitions to `DENIED` (`VERIFICATION_TIMEOUT`). | FR-010 |
| **FR-024** | Vision & Biometrics | Same-Track Recognition & Liveness Binding | Recognition and liveness evidence shall correspond to the same `track_id` and authentication session; track change or loss beyond tolerance (`TBD`) shall invalidate evidence and restart verification. Neither recognition nor liveness alone may authorize. | Must Have | Mismatched `track_id` or session evidence rejected; track swap/loss restarts verification (`SAFETY-007`, `FG-DEC-004`, `PH-04`/`08`, `TEST-AI-002`). | FR-006, FR-009 |
| **FR-025** | Hardware Interface | Isolated `forklift_running` Input | An isolated hardware input (`forklift_running`) shall detect running state and authorization consumption, ignore new auth requests while running, and deny new starts when running-state is unknown/invalid. | Must Have | New auth blocked while `RUNNING` or `RUNNING_STATE_UNKNOWN`; consumed auth never revoked (`SAFETY-003`, `SAFETY-004`, `FG-DEC-007`, `PH-10`/`16`, `TEST-HW-006`). | FR-013 |
| **FR-026** | Hardware Interface | Independent Controller Expiry Enforcement | The approved controller shall independently enforce short-lived (`TBD`) unconsumed start-authorization expiry even if the RPi crashes, loses power, or disconnects, without stopping a running forklift. | Must Have | Late crank rejected after TTL even with RPi unplugged; running forklift unaffected (`SAFETY-002`, `FG-DEC-006`, `PH-10`/`16`, `TEST-SAFE-002`). | FR-011, FR-013 |
| **FR-027** | Hardware Interface | Parallel-Only Supervisor Emergency Override | Supervisor emergency override shall operate strictly in parallel with the controller only and shall never bypass OEM interlocks, e-stop, seat/presence, parking-brake, or energize high-current circuits directly. | Must Have | Parallel-only wiring verified; OEM interlocks block start if open (`SAFETY-008`, `SAFETY-011`, `FG-DEC-028`, `PH-16`/`17`, `TEST-ACC-020`). | FR-021 |
| **FR-028** | Power Management | Automatic Raspberry Pi Restart After Safe Shutdown | Power-management hardware shall automatically restart the RPi after safe shutdown when stable power returns, without interfering with a running forklift or reusing stale authorizations. | Must Have | Hardware restarts RPi -> `IDLE` with zero stale auth reuse (`SAFETY-012`, `FG-DEC-011`, `PH-15`/`16`, `TEST-REC-008`). | FR-022 |
| **FR-029** | API Security | Disable Auth Start API in `vehicle_prod` | `POST /api/authentication/start` shall be enabled only in dev/sim environments and disabled in `vehicle_prod` builds; production config shall fail safely if accidentally enabled. | Must Have | `POST /api/authentication/start` returns `404`/`405` in `vehicle_prod`; hardware interface triggers auth (`SAFETY-010`, `FG-DEC-009`, `PH-11`/`15`, `TEST-SEC-012`). | FR-014 |

---

## 19. Non-Functional Requirements

> [!NOTE]
> Unmeasured targets are explicitly marked **TBD** and include the methodology to establish them during benchmarking phases.

| ID | Category | Requirement | Target / Metric | How Target Will Be Established |
|---|---|---|---|---|
| **NFR-001** | Recognition Performance | False Acceptance Rate (FAR), False Rejection Rate (FRR), Genuine Acceptance Rate (GAR). | **TBD** (Target: FAR $\le$ TBD, FRR $\le$ TBD) | Calibrated using genuine/impostor benchmark dataset + public/extended impostor sets in Phase 4 & 8. |
| **NFR-002** | Authentication Latency | End-to-end time from `START_REQUESTED` to `AUTHORIZED` or `DENIED`. | **TBD** seconds (e.g., target $\le 2\text{–}3\text{s}$ to be validated) | Measured via timestamped state transitions on Laptop (Env A) and Raspberry Pi 5 (Env B) in Phase 8 & 9. |
| **NFR-003** | Reliability | Mean time between software crashes; deterministic state recovery. | Zero unhandled exceptions during continuous soak test (**TBD** hours) | 24–72h continuous stability/soak testing in Phase 8 & 9. |
| **NFR-004** | Availability | System readiness upon forklift power-on / RPi boot. | Boot-to-`IDLE` time **TBD** seconds | Measured on RPi 5 cold boot with `systemd` autostart in Phase 9. |
| **NFR-005** | Offline Operation | 100% functionality without internet or LAN access. | 0 external network dependencies | Air-gapped testing in Phase 8 & 9. |
| **NFR-006** | Security | Admin password hashing, template protection, anti-replay auth tokens. | Argon2/bcrypt for admin; encrypted/protected SQLite | Security review and penetration/tamper testing in Phase 8 & 10. |
| **NFR-007** | Privacy | Data minimization, informed consent tracking, no raw image retention unless explicitly authorized. | 0 unconsented biometric captures; 0 secrets/images in Git | Code/repo audit and enrollment workflow verification. |
| **NFR-008** | Maintainability | Modular separation between CV pipeline, FSM, DB, and Ignition Adapter. | Swappable ignition adapter (Simulator vs Hardware) via config | Architecture review and unit/integration test suite. |
| **NFR-009** | Portability | Codebase runs on Laptop (Windows/Linux/macOS) and Raspberry Pi 5 (ARM64 Linux). | Identical core Python/C++ logic across Env A & Env B | Automated test execution on both Env A and Env B. |
| **NFR-010** | RPi 5 Compatibility | All AI runtimes (ONNX Runtime / OpenCV DNN) and dependencies run natively on ARM64 RPi 5. | 100% native execution without emulation | Hardware verification in Phase 9. |
| **NFR-011** | Resource Consumption | Peak CPU %, RAM MB, and SoC temperature on Raspberry Pi 5 under load. | **TBD** % CPU, **TBD** MB RAM, Temp $< 80^\circ\text{C}$ (no thermal throttling) | `psutil` / `vcgencmd` profiling on RPi 5 during Phase 9. |
| **NFR-012** | Recovery | Automatic service restart on crash; safe recovery after power loss. | `systemd` restart $\le$ **TBD** s; SQLite WAL recovery = 0 data loss | Power-cut and `kill -9` fault injection tests in Phase 9. |
| **NFR-013** | Auditability | Immutable-style append logging of all auth and system events with software/model versions. | 100% of sessions logged with `software_version` | Automated log completeness verification in Phase 8. |
| **NFR-014** | Usability | Clear operator feedback and simple admin dashboard. | Enrollment completed in $\le$ **TBD** minutes; zero ambiguous UI states | Operator and admin usability walkthrough in Phase 8. |
| **NFR-015** | Scalability | Recognition accuracy (FAR/FRR) and latency at the largest expected number of enrolled operators. | **TBD** ms / FAR $\le$ **TBD** at **TBD** max operators | Benchmarked on Laptop (Env A) and RPi 5 (Env B) loaded with the largest expected operator count (`TBD`) in Phase 8 & 9. |
| **NFR-016** | Power & Endurance | Backup battery standby endurance, recharge rate, and safe-shutdown margin. | **TBD** hours standby; safe shutdown completed before brownout | Bench discharge, weekend-standby, and short-run recharge testing in Phase 9 & 10. |

---

## 20. Security and Privacy Requirements

1. **Informed Biometric Enrollment Consent:** Enrollment MUST record explicit operator consent before capturing or storing facial embeddings.
2. **Administrator Access Control:** Only authenticated administrators may access enrollment, operator management, or diagnostic configuration. Default credentials MUST be changed on first setup.
3. **Local Biometric Storage & Protection:** Embeddings MUST remain strictly on-device in SQLite, protected by OS permissions and encryption at rest where supported.
4. **Data Minimization:** Store mathematical embeddings rather than raw facial photographs wherever possible; discard temporary capture buffers immediately after enrollment/authentication.
5. **Retention and Deletion:** Operator removal MUST purge all associated `FaceTemplates`. Log retention policies MUST be configurable.
6. **Secure Backups:** Backups of the SQLite database MUST be encrypted and stored securely offline.
7. **Authentication Log Protection:** Logs MUST be protected against unauthorized modification or deletion by non-administrators.
8. **No Unauthorized Biometric Export:** The system MUST NOT provide unauthenticated export endpoints or transmit biometric data over networks.
9. **Software and Model Version Traceability:** Every `FaceTemplate` and `AuthenticationEvent` MUST record `model_version` and `software_version` so threshold/model changes are auditable.
10. **Protection Against Stale Authorization Requests:** All start authorization commands MUST include fresh session nonces/timestamps and short TTLs.

---

## 21. Industrial Safety Requirements

1. **Fail-Closed Start Policy:** Any uncertainty, hardware fault, software crash, timeout, or powered-off state MUST deny new normal start authorizations.
2. **No Mid-Operation Shutdown:** Once the forklift is started and operating, ForkliftGuard MUST NEVER cut power or shut down the vehicle if the operator's face is occluded, moves out of frame, recognition fails, or a driver change occurs (**post-start driver-change detection is a known limitation in Release 1.0 — "Proposed, to be confirmed"**).
3. **Supervisor Emergency Override:** A physical supervisor key switch may bypass **only** the facial authentication check when the face system itself has failed (even if the Pi is off), MUST NEVER bypass OEM safety interlocks, and MUST be logged (time, person, reason; on paper if system is down).
4. **Galvanic & Electrical Isolation & Power Protection:** Complete electrical isolation between RPi 5 logic levels and forklift battery/starter circuits (e.g., 12V/24V/48V/80V systems), plus protected charging and voltage conversion for the backup battery.
5. **OEM Safety Preservation:** All OEM interlocks (seat switch, seatbelt, brake, e-stop) remain wired and authoritative.
6. **Thermal & Environmental Resilience:** RPi 5 enclosure MUST account for warehouse dust, vibration, and thermal dissipation (active/passive cooling to prevent thermal throttling).
7. **Compliance Gate:** Physical vehicle deployment is prohibited until OEM approval, electrical engineering sign-off, and formal hazard analysis are completed.

---

## 22. Hardware Requirements

### Environment A (Laptop Development)
- Standard development laptop (x86_64 or Apple Silicon, $\ge 8\text{ GB}$ RAM).
- Built-in webcam or external USB webcam ($\ge 720\text{p}$, 30 FPS).

### Environment B (Raspberry Pi 5 Target)
- **Compute:** Raspberry Pi 5 (ARM64, 4 GB or 8 GB RAM — final RAM tier confirmed via Phase 9 benchmarking).
- **Storage:** Industrial-grade high-endurance microSD or NVMe SSD (via PCIe HAT) for SQLite longevity.
- **Camera:** Raspberry Pi Camera Module (CSI) or industrial USB UVC camera — **Open Decision** (must evaluate low-light/wide-dynamic-range performance and mounting).
- **Power Supply & Backup Battery:** Backup battery that keeps the RPi 5 powered and recharges from the forklift while running, paired with protected charging and voltage conversion (over-voltage, reverse-polarity, surge, and brownout protection) plus low-battery sensing for safe shutdown (`TBD`).
- **Supervisor Emergency Override:** Physical key switch (key held only by supervisor) wired into the approved interlock path to bypass only the face check when the face system fails (works when RPi 5 is off; never bypasses OEM safety).
- **Cooling & Enclosure:** Active/passive heatsink + vibration-damped, dust-resistant enclosure.
- **Hardware Interlock Interface:** Approved isolated sensing + relay/interlock controller module (exact part `TBD` in Phase 10).

---

## 23. Software Requirements

- **Operating System:** Windows/Linux/macOS (Env A); Raspberry Pi OS 64-bit / Debian ARM64 Lite (Env B).
- **Language & Runtime:** Python 3.10+ (or C++ where required for latency), virtual environment / containerized reproducible build.
- **Computer Vision & AI:** OpenCV (`cv2`), ONNX Runtime (or OpenVINO/NCNN if benchmarked superior on RPi 5), NumPy.
- **Database:** SQLite 3 (with WAL mode).
- **Dashboard:** Lightweight local web framework (e.g., FastAPI/Flask + minimal local HTML/JS) bound to `localhost` / local maintenance interface.
- **Process Supervision (Env B):** `systemd` service with automatic startup on boot and restart-on-failure watchdog.
- **Configuration & Secrets:** Environment variables / local config files excluded from Git.

---

## 24. Testing and Acceptance Criteria

### 24.1 Functional & Fault-Injection Test Matrix

| Test ID | Scenario | Expected System Behavior | Pass Criteria |
|---|---|---|---|
| **TEST-ACC-001** | Registered Active Operators (starting example: 4; up to max expected `TBD`) | Recognized when `Active` and live. | Correct permanent `operator_id` matched; `AUTHORIZED` issued; logged. |
| **TEST-ACC-002** | Unknown Operators | Rejected by threshold/margin. | `DENIED` (`UNKNOWN_OPERATOR`); 0 start authorizations. |
| **TEST-ACC-003** | Deactivated Operators | Face matched but status `Inactive`. | `DENIED` (`OPERATOR_INACTIVE`); 0 start authorizations. |
| **TEST-ACC-004** | No Detected Face | Empty cabin / looking away. | Verification timeout -> `DENIED` (`NO_FACE` / `VERIFICATION_TIMEOUT`). |
| **TEST-ACC-005** | Multiple Detected Faces | 2+ faces in frame. | Rejected at `QUALITY_CHECK` -> `DENIED` (`MULTIPLE_FACES`). |
| **TEST-ACC-006** | Poor Lighting | Severe under/over-exposure. | Unsuitable frames rejected; verification timeout -> `DENIED` (`POOR_QUALITY` / `VERIFICATION_TIMEOUT`). |
| **TEST-ACC-007** | Blurry Frames | Motion blur / out of focus. | Rejected at `QUALITY_CHECK`; never passed to recognition. |
| **TEST-ACC-008** | Different Facial Positions | Moderate head turn/tilt within bounds. | Accepted within calibrated pose limits; extreme angles rejected cleanly. |
| **TEST-ACC-009** | Glasses & Expected PPE | Safety glasses, hard hat (as applicable). | Calibrated behavior documented; genuine operator accepted within target FRR. |
| **TEST-ACC-010** | Printed Photograph Attack | Printed photo held to camera. | Rejected by liveness -> `DENIED` (`LIVENESS_FAILED`). |
| **TEST-ACC-011** | Phone Photograph Attack | Digital photo on smartphone screen. | Rejected by liveness -> `DENIED` (`LIVENESS_FAILED`). |
| **TEST-ACC-012** | Video Replay Attack | Recorded video played on screen. | Rejected by liveness -> `DENIED` (`LIVENESS_FAILED`). |
| **TEST-ACC-013** | Camera Disconnection | USB/CSI unplugged mid-session or idle. | Transition to `ERROR` within timeout; `SystemEvent` logged; start blocked. |
| **TEST-ACC-014** | AI Model Failure | Missing/corrupt ONNX model file. | Startup/session enters `ERROR`; start blocked. |
| **TEST-ACC-015** | Database Failure | SQLite file locked/corrupt/missing. | Transition to `ERROR`; start blocked. |
| **TEST-ACC-016** | Controller Comm Failure | Interlock controller unplugged/unresponsive. | Transition to `ERROR`; start blocked. |
| **TEST-ACC-017** | Power Interruption | Sudden power loss and restore. | Clean boot back to `IDLE`; no DB corruption; interlock safe. |
| **TEST-ACC-018** | Unused Authorization Timeout | Operator waits past TTL after `AUTHORIZED` without starting. | Transitions to `EXPIRED`; late start attempt rejected. |
| **TEST-ACC-019** | Duplicate Auth Commands | Replay of prior `AUTHORIZED` command. | Controller/engine rejects duplicate/stale command. |
| **TEST-ACC-020** | Supervisor Emergency Override | Supervisor turns physical key switch during face-system failure or with RPi powered off. | Forklift starts; OEM safety interlocks remain active; time, person, and reason recorded (electronically if up, on paper if down). |
| **TEST-ACC-021** | Low-Battery & System-Off Behavior | Backup battery drops to low threshold, then depletes/shuts down. | Low-battery warning issued; clean shutdown before brownout; normal start denied while system is off. |
| **TEST-ACC-022** | Max Expected Operator Scale (`TBD`) | Database populated with largest expected number of operators (`TBD`). | FAR, FRR, and matching latency remain within agreed `TBD` bounds. |

### 24.2 Quantitative Metrics & Validation Methodology
Separate metrics MUST be recorded and reported:
1. **False Acceptance Rate (FAR)**
2. **False Rejection Rate (FRR)**
3. **Genuine Acceptance Rate (GAR)** ($1 - \text{FRR}$)
4. **Liveness Attack Acceptance Rate (APCER / BPCER)**
5. **Authentication Latency** (p50, p95, max in ms)
6. **CPU and RAM Utilization** (average and peak on RPi 5)

**Why a Small Initial Dataset (e.g., 4 Operators) Alone Is Insufficient:**
Testing solely with a small starting example such as 4 enrolled operators cannot statistically establish FAR, scalability, or liveness robustness. With only 4 subjects, there are too few impostor pairs to measure rare false matches (e.g., 1-in-1,000 or 1-in-10,000 FAR), lighting/demographic diversity is missing, and threshold margins cannot be reliably calibrated. Therefore, validation MUST supplement the initial operator set with:
1. An **extended impostor evaluation set** (public benchmark datasets such as LFW/AgeDB/CelebA-Spoof plus controlled local impostor/spoof trials) to establish statistically meaningful thresholds.
2. **Scale benchmarking at the largest expected number of operators (`TBD`)** to verify that accuracy (FAR/FRR) and matching latency remain within target bounds as the gallery grows.

---

## 25. Development Roadmap

*(Aligned 1:1 with Phases `0`–`18` and Gates `A`–`I` in `docs/IMPLEMENTATION_PLAN.md`.)*

| Phase | Exact Phase Title | PRD Summary | Major Outcome / Deliverables | Dependency / Gate |
|---|---|---|---|---|
| **Phase 0** | Requirements Freeze and Engineering Readiness | Align PRD, Architecture, Tech Spec, safety invariants, and open decisions. | Requirements baseline, decision register, safety checklist. | None / **Gate A** |
| **Phase 1** | Repository and Development Environment Setup | Establish reproducible Laptop (`Env A`) Python environment, linting, `pytest`, `.gitignore`. | Reproducible venv, dependency lock, `.gitignore`. | Phase 0 / Partial Gate B |
| **Phase 2** | Core Application Foundation | Build app entrypoint, Pydantic config, structured logging, health checks. | App skeleton, config validation, `/api/health`. | Phase 1 / Partial Gate B |
| **Phase 3** | Camera Management and Frame Acquisition | Implement webcam capture, timestamps, stale-frame and disconnect detection. | Camera manager, `FramePacket` contract. | Phase 2 / **Gate B** |
| **Phase 4** | Face Detection and Face Tracking | Implement YuNet baseline detection and continuous `track_id` tracking. | Face detector, face tracker, swap/loss invalidation. | Phase 3 / Partial Gate C |
| **Phase 5** | Frame Quality Assessment and Face Preprocessing | Implement blur/lighting/pose quality gates and 5-pt alignment preprocessing. | Quality assessor, aligner, `preprocessing_version`. | Phase 4 / Partial Gate C |
| **Phase 6** | Operator Enrollment and Biometric Database | Build unbounded enrollment, permanent non-reusable IDs, SQLite WAL schema. | Enrollment service, SQLite repositories, migrations. | Phase 2, 5 / Pre-rec ready |
| **Phase 7** | Face Recognition and Identity Matching | Implement SFace baseline, all-enrolled matching, margin checks, calibration. | Recognition service, calibration report. | Phase 5, 6 / Partial Gate C |
| **Phase 8** | Liveness and Presentation-Attack Detection | Evaluate and bind dedicated anti-spoofing model to same `track_id` and frames. | Liveness module, spoof-attack evaluation report. | Phase 4, 5 / **Gate C** |
| **Phase 9** | Authentication Session and Deterministic Authorization Engine | Implement session manager and 11-state deterministic FSM (`DENIED` vs `EXPIRED`). | Session manager, authorization engine, FSM tests. | Phase 6–8 / **Gate D** |
| **Phase 10** | Hardware Abstraction and Software Ignition Simulator | Implement `InterlockPort` HAL and Software Ignition Simulator (`forklift_running`, expiry). | HAL interface, simulator adapter, running-state sim. | Phase 9 / Sim ready |
| **Phase 11** | Database, API and Administrator Dashboard Integration | Integrate FastAPI (`vehicle_prod` API restriction), admin RBAC, Streamlit dashboard. | Backend API, Admin Dashboard, API restriction tests. | Phase 6, 10 / UI/API ready |
| **Phase 12** | Security, Privacy and Reliability Hardening | Harden password hashing, template protection, backups, and fault recovery. | Security, privacy, and reliability hardening reports. | Phase 11 / Pre-accept ready |
| **Phase 13** | Full Laptop Integration and Acceptance Testing | Execute full end-to-end `Env A` acceptance (`TEST-ACC-001`–`TEST-ACC-022` adapted for simulator). | Laptop Prototype Acceptance Report. | Phase 12 / **Gate E** |
| **Phase 14** | Raspberry Pi 5 Hardware Preparation and Benchmarking | Port to RPi 5 (`Env B`); benchmark OpenCV DNN vs ONNX Runtime, CPU, RAM, thermals. | RPi 5 hardware baseline & benchmark report. | Phase 13 / Pre-deploy ready |
| **Phase 15** | Raspberry Pi Application Deployment and Recovery | Deploy `systemd` offline service with safe shutdown & hardware auto-restart. | `systemd` package, power-recovery & offline reports. | Phase 14 / **Gate F** |
| **Phase 16** | Approved Hardware-Bench Integration | Validate isolated bench controller, independent expiry, `forklift_running`, parallel override. | Hardware-Bench Validation Report. | Phase 15 / **Gate G** |
| **Phase 17** | Controlled Vehicle Integration Readiness | Obtain written OEM, electrical, safety, cyber/privacy approvals & electric forklift study. | Signed approval dossier & rollback plan. | Phase 16 / **Gate H** |
| **Phase 18** | Controlled Vehicle Validation and Final Handover | Execute approved controlled vehicle validation and deliver maintenance/recovery handover. | Vehicle validation report & final release record. | Phase 17 / **Gate I** |

---

## 26. Constraints and Assumptions

### 26.1 Confirmed Decisions
- **Real industrial deployment target**, built and tested on a **laptop first (Env A)** using a software ignition simulator before **Raspberry Pi 5 (Env B)** and OEM/engineering/safety-approved vehicle integration.
- **No fixed 4-operator limit:** any number of operators can be registered (4 is only the starting example), with **permanent, non-reusable `operator_id`s**.
- **100% offline authentication** (no cloud dependency).
- **YuNet and SFace** are the initial baseline model candidates (subject to benchmarking).
- **Local SQLite database** for operators, templates, auth events, and system events.
- **Physical supervisor emergency override key switch** (works when Pi is off; skips only face check; never bypasses OEM safety; every use logged).
- **Backup battery power** recharged from the forklift while running, with protected charging, voltage conversion, low-battery warning, and safe shutdown.
- **No direct RPi GPIO-to-ignition wiring.**

### 26.2 Assumptions Requiring Validation & Known Limitations
- **Post-Start Driver Change (Known Limitation in Release 1.0 — "Proposed, to be confirmed"):** Detecting if a different driver takes over after the forklift has already started is not enforced in Release 1.0; the system MUST NEVER stop a running forklift.
- Cabin vibration and lighting conditions can be accommodated by a single fixed cabin camera.
- Operators will look toward the camera within the maximum ignition wait (`TBD`) during normal ignition start.
- Pre-trained lightweight models can achieve acceptable FAR/FRR on RPi 5 within thermal limits without a discrete NPU/accelerator.

---

## 27. Risks and Mitigation

| Risk ID | Risk Description | Likelihood | Impact | Mitigation Strategy | Verification Approach |
|---|---|---|---|---|---|
| **RSK-01** | Incorrect face recognition | Medium | High | Multi-frame $K$-of-$N$ voting, quality gating, calibrated $\tau_{sim}$. | Extended impostor + genuine test suite (Phase 4/8). |
| **RSK-02** | False acceptance of unauthorized person | Low–Med | Critical | Strict $\tau_{sim}$ + $\Delta_{margin}$, liveness gate, deny-by-default. | FAR benchmarking on large impostor dataset (Phase 8). |
| **RSK-03** | False rejection of authorized operator | Medium | Medium | Multi-sample enrollment across poses, quality feedback, re-enrollment option. | FRR testing across lighting/PPE conditions (Phase 8/11). |
| **RSK-04** | Photo and video spoofing | Medium | Critical | Dedicated anti-spoofing model (no blink-only), screen/glare evaluation. | Physical print/phone/video attack suite (Phase 5/8). |
| **RSK-05** | Poor lighting (glare/darkness) | High | High | Exposure gating, WDR camera evaluation, optional cabin IR/fill light (`TBD`). | Lighting stress tests (Phase 2/9). |
| **RSK-06** | Face obstruction by PPE (glasses/helmet/mask) | Medium | High | Test with site-specific PPE; define PPE policy in Open Questions. | PPE test cases (TEST-ACC-009) in Phase 8. |
| **RSK-07** | Camera disconnection | Medium | High | Frame timeout watchdog -> `ERROR` state -> block new starts. | Unplug fault injection test (TEST-ACC-013). |
| **RSK-08** | Raspberry Pi overheating | Medium | High | Active/passive cooling, thermal monitoring (`vcgencmd`), model optimization. | Sustained load thermal test on RPi 5 (Phase 9). |
| **RSK-09** | Software crashes | Low–Med | High | `systemd` auto-restart, exception isolation, fail-closed interlock. | Crash/kill-9 recovery test (Phase 9). |
| **RSK-10** | Database corruption | Low | High | SQLite WAL mode, `PRAGMA integrity_check` on boot, industrial storage, backups. | Power-cut corruption test (TEST-ACC-017). |
| **RSK-11** | Power interruption, battery depletion, or unsafe charging | Medium | High | Backup battery with protected charging/voltage conversion, low-battery warning, safe shutdown; fail-closed when system is off. | Power-cycle, low-battery shutdown & off-state tests (`TEST-ACC-017`, `TEST-ACC-021`). |
| **RSK-12** | Controller communication failure | Low–Med | Critical | Heartbeat monitoring; immediate `ERROR` & start block on comm loss. | Controller disconnect test (TEST-ACC-016). |
| **RSK-13** | Biometric data exposure | Low | Critical | Offline-only, encrypted/protected storage, no raw image retention, `.gitignore`. | Security & repo audit (Phase 8). |
| **RSK-14** | Unsafe electrical integration | Low | Critical | Strict prohibition of direct GPIO wiring; OEM review & hazard analysis. | Electrical schematic & safety sign-off (Phase 10). |
| **RSK-15** | Dependence on unvalidated model | High | High | Mandatory benchmarking of YuNet+SFace vs SCRFD+ArcFace & liveness models. | Benchmark report before Phase 9 lock-in. |
| **RSK-16** | Supervisor emergency override misuse or missing audit log | Low–Med | High | Key held only by supervisor; mandatory time/person/reason log (paper when down, electronic when up). | Physical key custody audit & `TEST-ACC-020` verification. |
| **RSK-17** | Accuracy or speed degradation at max expected operator count | Medium | Medium | Benchmark FAR, FRR, and matching latency at largest expected operator count (`TBD`). | Scale test (`TEST-ACC-022`) in Phase 8 & 9. |

---

## 28. Open Questions and Decisions

| ID | Open Question / Unresolved Decision | Owner | Target Resolution Phase |
|---|---|---|---|
| **OQ-01** | Exact physical camera mounting location inside the forklift cabin (dashboard, overhead guard, pillar) for optimal angle and vibration isolation. | Industrial Eng / OEM | Phase 0 / 10 |
| **OQ-02** | Required camera resolution, frame rate, and field of view (FOV). | CV / Embedded Eng | Phase 1 / 9 |
| **OQ-03** | Indoor vs. outdoor lighting extremes and whether IR illumination / WDR sensor is required. | Site Ops / Embedded Eng | Phase 0 / 9 |
| **OQ-04** | Exact PPE conditions allowed during authentication (safety glasses, tinted visors, helmets, dust masks). | Site Safety / Admin | Phase 0 |
| **OQ-05** | Camera hardware choice: Raspberry Pi CSI Camera Module vs. industrial USB UVC camera. | Embedded Eng | Phase 9 |
| **OQ-06** | Final liveness / anti-spoofing model selection and licensing verification. | AI/ML Architect | Phase 5 |
| **OQ-07** | Final calibrated similarity threshold ($\tau_{sim}$), margin ($\Delta_{margin}$), and $K$-of-$N$ frame parameters. | AI/ML Architect | Phase 4 / 8 |
| **OQ-08** | Maximum wait at ignition (`TBD` s) for verification and `AUTHORIZED` TTL window (`TBD` s). | Product / Site Ops | Phase 6 |
| **OQ-09** | Exact hardware interlock controller architecture, isolation rating, and communication protocol (e.g., opto-isolated serial/CAN/PLC). | Industrial Automation Eng | Phase 10 |
| **OQ-10** | Measured latency, CPU, RAM, and thermal targets on Raspberry Pi 5. | Embedded Eng | Phase 9 |
| **OQ-11** | Applicable forklift manufacturer (OEM) electrical/warranty requirements and regulatory standards (e.g., ISO 13849 / UL / CE). | OEM / Safety Reviewer | Phase 0 / 10 |
| **OQ-12** | Backup battery size (Wh/mAh) and chemistry/type suitable for forklift cabin temperature and vibration. | Embedded / Electrical Eng | Phase 9 / 10 |
| **OQ-13** | Backup battery standby drain over weekends or multi-day idle periods. | Embedded Eng | Phase 9 |
| **OQ-14** | Impact of short forklift running hours on backup battery recharge sufficiency. | Site Ops / Electrical Eng | Phase 9 / 10 |
| **OQ-15** | Protected battery charger and DC-DC voltage conversion circuit design. | Electrical / Automation Eng | Phase 10 |
| **OQ-16** | Whether an electric forklift should power the Raspberry Pi from its main traction/auxiliary battery instead of a separate backup battery. | Electrical Eng / OEM | Phase 0 / 10 |
| **OQ-17** | Largest expected number of enrolled operators per forklift for accuracy and speed benchmarking. | Site Ops / Product | Phase 0 / 8 |
| **OQ-18** | Supervisor emergency override key custody policy and paper/electronic logging procedure (`FG-DEC-028`). | Site Safety / Admin | Phase 0 / 17 |
| **OQ-19** | **Electric Forklift Compatibility (`FG-DEC-029`):** How should ForkliftGuard interface with electric forklifts that do not use a conventional starter motor or traditional ignition-start circuit (e.g., traction-enable, drive-ready, or VCU-enable architectures)? Requires OEM-specific approval and qualified electrical engineering; no generic electrical workaround may be assumed. | Industrial Eng / OEM | Phase 17 |

---

## 29. Definition of Done

A phase or release is considered **Done** only when:
1. All **Must Have** Functional Requirements (`FR-001`–`FR-029`) and Non-Functional Requirements (`NFR-001`–`NFR-016`) for the target environment are implemented and verified.
2. All 22 Test Cases (`TEST-ACC-001`–`TEST-ACC-022`) pass with documented evidence, zero skipped safety assertions, and measured metrics (FAR, FRR, GAR, APCER/BPCER, latency, CPU/RAM, and max-operator-count scale).
3. Model benchmarks (YuNet/SFace vs. alternatives) and liveness validation results are documented.
4. Zero real biometric data, operator images, or credentials exist in version control.
5. For Environment B / Vehicle Integration: OEM approval, electrical isolation verification, and hazard analysis sign-off are complete.

---

## 30. Final Project Success Criteria

ForkliftGuard Release 1.0 is successful when:
1. **Access Control:** Only registered and active operators (with 4 as the starting example and no fixed 4-operator cap) can obtain normal start authorization on the target forklift within calibrated FAR/FRR bounds; unknown, deactivated, and spoofed attempts are denied (`OPERATOR_INACTIVE` for deactivated operators).
2. **Offline Edge Performance & Power:** The entire pipeline runs autonomously offline on Raspberry Pi 5 within empirically validated latency, accuracy, and thermal bounds, supported by protected backup battery power, safe shutdown, and a supervisor physical emergency override key switch for face-system failures.
3. **Industrial Safety:** Zero unsafe electrical modifications exist; fail-closed behavior is proven for all fault modes on new starts; and an already-moving forklift is never abruptly shut down by the AI system.
4. **Operational Readiness:** Site administrators can enroll, manage, and audit operators through the local dashboard with full traceability.
