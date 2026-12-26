# ForkliftGuard — Architecture Decision Records & Engineering Decision Register

| Field | Value |
|---|---|
| **Document ID** | `FG-DECISIONS` |
| **Project** | ForkliftGuard |
| **Document Type** | Architecture Decision Records and Engineering Decision Register |
| **Version** | `1.0.6` |
| **Status** | Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates) |
| **Created Date** | `2026-12-25` |
| **Last Updated** | `2026-12-26` |
| **Document Owner** | Principal Systems Architect |
| **Approval Authority** | Named human Project Owner / Engineering Lead and applicable qualified Safety, Electrical, Privacy, Legal, and OEM authorities; AI agents may review and recommend only. |

This register records: (1) established baseline architectural/engineering decisions from project documentation, (2) accepted/proposed engineering trade-offs, (3) proposed decisions awaiting approval, (4) open engineering questions, (5) safety-critical decisions requiring specialist approval, and (6) decisions that must be revisited when assumptions change. **A decision is NOT approved merely because it appears in this document; formal approval requires explicit status (`APPROVED`) and documented approval evidence.**

---

## Section 1 — Document Control

| Version | Date | Author | Status | Summary |
|---|---|---|---|---|
| `1.0.0` | `2026-12-25` | Principal Systems Architect | Draft — Pending Engineering Review | Initial consolidated ADR and Engineering Decision Register (`FG-DEC-001`–`FG-DEC-035`, `FG-SAFE-001`–`FG-SAFE-010`). |
| `1.0.1` | `2026-12-26` | Principal Systems Architect | Draft — Pending Engineering Review | Replaced `local file URL` links with relative links; aligned `SAFETY-001`–`SAFETY-015` and `TEST-SAFE-*` references with `AGENTS.md` and `TESTING_AND_VALIDATION.md`; updated Section 12 consistency status for `PRD.md` v1.2.0 and `README.md`. |
| `1.0.2` | `2026-12-26` | Principal Systems Architect | Draft — Pending Engineering Review | Post-audit corrections (`HIGH-001`, `HIGH-003`, `LOW-001`, `LOW-002`): added Gate A approval checklist, reconciled `FG-DEC-024` (`OPEN`, `PH-15`) vs. `BLOCKED` hardware/OEM decisions (`FG-DEC-022/023/028/029/035`), added `FG-DEC-036` (Licensing, `OPEN`), and standardized test IDs to `TEST-*`. |
| `1.0.3` | `2026-12-26` | Principal Systems Architect | Draft — Pending Engineering Review | Upgraded Section 13 Gate A checklist with per-document review rows and explicit required approval evidence; synchronized Document Control references; removed stale `README.md` missing note in Section 12. |
| `1.0.4` | `2026-12-26` | Principal Integrator (`Agent 0`) | Draft — Pending Engineering Review | Added a named human approver field (`TBD` for every row) and clarified that AI agents may review but only named people may approve. |
| `1.0.5` | `2026-12-26` | Principal Integrator (`Agent 0`) | Draft — Pending Engineering Review | Recorded Ayush and Vipul as the named human approvers for the Gate A checklist; approval statuses and evidence remain pending. |
| `1.0.6` | `2026-12-26` | Principal Integrator (`Agent 0`) | Draft — Pending Engineering Review | Clarified that AI agents may review but only qualified, named human authorities may approve; synchronized current document versions. |

- **Scope & Intended Audience:** All ForkliftGuard software, AI/ML, embedded, hardware, QA, cybersecurity, and safety/OEM reviewers.
- **Related Documentation:** [PRD.md](PRD.md) (v1.2.1), [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional), [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (v1.0.4), [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (v1.0.4), [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) (v1.0.5), [AGENTS.md](../AGENTS.md) (v1.0.5), and [README.md](../README.md).
- **Update & Review Policy:** Updated under `AGENTS.md` Section 12 change control; safety-critical decisions require independent specialist review.

---

## Section 2 — Purpose and Decision Governance

Formal engineering decision tracking prevents silent assumptions, cross-module contradictions, and unsafe shortcuts across multi-agent development. While `PRD.md` defines *what* the system must do, `SYSTEM_ARCHITECTURE.md` defines *structure*, `TECHNICAL_SPECIFICATION.md` defines *contracts*, `IMPLEMENTATION_PLAN.md` defines *sequence*, and `TESTING_AND_VALIDATION.md` defines *verification*, this register tracks *which choices are settled, proposed, open, or blocked* and *who holds authority to approve them*.

- **Who Can Propose:** Any engineering agent or specialist (`Agent 0`–`Agent 8`).
- **Who Reviews:** Domain specialists plus `Agent 7` (Independent Adversarial Verification Engineer) for safety/security-critical items.
- **Approval Authority:** AI agents may review and recommend, but only named, appropriately authorized human reviewers may approve documents and decisions. Required specialist, institutional, OEM, electrical, safety, privacy, or legal authorities remain mandatory where identified. The names Ayush and Vipul are recorded in the Gate A checklist, but their qualification and authority for each listed specialist role have not been evidenced; affected rows remain pending.
- **Staged Human Approval Timing Policy (`2026-12-26`):** Per Project Owner direction, formal human `APR-*` sign-off is deferred for `Environment A` software-only prototype phases (`PH-01`–`PH-13`, simulator-only behind `MOD-HAL`), which may proceed without prior human approval records provided all `SAFETY-001`–`015` software controls and zero-hardware boundaries are preserved. Formal human approval from verified specialist/external authorities remains **strictly mandatory** before `Environment B/C/D` hardware, electrical, OEM, functional-safety, and vehicle-integration stages (`PH-14`–`PH-18`, Gates F–I, `FG-DEC-022`/`023`/`024`/`028`/`029`/`035`, `FG-SAFE-001`–`010`). Deferring approval timing does **not** mark any decision `APPROVED` or resolve `OPEN`/`BLOCKED` items.
- **Rejected / Superseded / Reopened Decisions:** Rejected decisions remain logged for audit; superseded decisions are marked `SUPERSEDED` and linked to their replacement; reopened decisions create a new revision or superseding record.

### Decision Statuses

| Status | Meaning |
|---|---|
| `PROPOSED` | A decision has been suggested but not approved. |
| `UNDER REVIEW` | Engineering review is in progress. |
| `APPROVED` | Authorized reviewers have accepted the decision. |
| `REJECTED` | The proposed decision has been rejected. |
| `DEFERRED` | Decision is intentionally postponed. |
| `OPEN` | No final decision has been made. |
| `SUPERSEDED` | A newer approved decision replaces it. |
| `BLOCKED` | A decision cannot be completed until an external dependency is resolved. |

### Decision Categories
`Architecture` | `Software` | `AI/ML` | `Computer Vision` | `Biometric Security` | `Embedded Systems` | `Hardware` | `Industrial Safety` | `Cybersecurity` | `Database` | `Privacy` | `Deployment` | `Testing and Validation` | `Operations`

---

## Section 3 — Decision Record Format

Full decision records in Sections 4 and 5 use this standard schema. Compact tables are summaries and do not replace required approval evidence or full review records:
- **Decision ID** | **Title** | **Category** | **Priority** | **Status** | **Date proposed** | **Date approved** | **Decision owner** | **Reviewers** | **Approval authority** | **Context** | **Problem statement** | **Options considered** | **Decision** | **Rationale** | **Consequences** | **Safety implications** | **Security and privacy implications** | **Affected components** | **Related requirements** | **Related documents** | **Validation method** | **Dependencies** | **Revisit conditions** | **Approval evidence**

*(For all records not yet formally signed off, Approval evidence states: `No final decision has been approved.`)*

---

## Section 4 — Established Project Decisions

*(Note: The decisions below are established as baseline project constraints/rules across the draft/provisional source documents. Because all source documents are currently `Draft` or `Provisional` awaiting Gate A and specialist sign-offs, these records are marked `UNDER REVIEW` rather than `APPROVED` until formal review evidence is recorded.)*

### 4.1 Product and Deployment Strategy

- **Decision ID:** `FG-DEC-001` | **Title:** Staged Two-Target Deployment (Laptop Prototype -> RPi 5 -> Bench -> Vehicle) | **Category:** Deployment | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 0` | **Reviewers:** `Agent 7`, `Agent 8`, OEM/Safety | **Approval authority:** Engineering Lead + OEM/Safety (for Env D)
  - **Context:** Direct vehicle prototyping is unsafe and hard to debug. | **Problem statement:** How to sequence software, edge hardware, and vehicle validation safely.
  - **Options considered:** Direct RPi/vehicle build vs. staged Env A (Laptop + webcam + software ignition simulator) -> Env B (RPi 5) -> Env C (Hardware Bench) -> Env D (Conditional Vehicle).
  - **Decision:** Develop and validate on Laptop (`Env A`) first, then port/benchmark on RPi 5 (`Env B`), validate on isolated Hardware Bench (`Env C`), and gate Vehicle Integration (`Env D`) on formal OEM, electrical, and industrial safety approvals.
  - **Rationale:** Isolates software bugs from ARM64/hardware/vehicle risks. | **Consequences:** Prohibits physical vehicle wiring in Env A–C.
  - **Safety implications:** Prevents premature vehicle modification. | **Security/privacy:** Local-only offline execution in all environments.
  - **Affected components:** All (`MOD-*`, `deployment/`) | **Related reqs:** `OBJ-02`, `OBJ-04`, `OBJ-05`, `OBJ-06` | **Related docs:** `PRD.md` Sec 3, 26.1; `SYSTEM_ARCHITECTURE.md` Sec 2, 16, 17; `IMPLEMENTATION_PLAN.md` Sec 5.
  - **Validation method:** Gates E, F, G, H, I | **Dependencies:** None | **Revisit conditions:** Change in target edge hardware | **Approval evidence:** `No final decision has been approved.`

- **Decision ID:** `FG-DEC-002` | **Title:** 100% Offline-First Local Operation | **Category:** Architecture | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** Principal Architect | **Reviewers:** `Agent 7`, Cybersecurity | **Approval authority:** Engineering Lead
  - **Context:** Warehouses/yards lack reliable internet; biometrics are sensitive. | **Problem statement:** Should authentication depend on cloud APIs?
  - **Options considered:** Cloud-assisted vs. 100% offline local inference and SQLite storage.
  - **Decision:** All inference, enrollment, matching, authorization, DB, and dashboard functions operate 100% offline.
  - **Rationale:** Eliminates network outage/latency risks and external biometric exposure. | **Consequences:** Compute constrained to RPi 5 edge resources.
  - **Safety implications:** Network loss cannot block or fail authentication. | **Security/privacy:** Biometrics never leave the device.
  - **Affected components:** All | **Related reqs:** `OBJ-02`, `FR-020`, `NFR-005` | **Related docs:** `PRD.md` Sec 2; `SYSTEM_ARCHITECTURE.md` Sec 3, 27 (`ADR-001`).
  - **Validation method:** Air-gapped `TEST-SYS-010` | **Dependencies:** `FG-DEC-001` | **Revisit conditions:** Future fleet-sync requirement | **Approval evidence:** `No final decision has been approved.`

### 4.2 Authentication Architecture

- **Decision ID:** `FG-DEC-003` | **Title:** Staged Vision Pipeline with Separate Detection vs. Recognition & Unbounded Permanent Operator IDs | **Category:** Computer Vision | **Priority:** HIGH | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 2` | **Reviewers:** `Agent 3`, `Agent 7` | **Approval authority:** Engineering Lead
  - **Context:** Early drafts used a 4-slot model; real deployments need unbounded enrollment and strict pipeline ordering. | **Problem statement:** How to structure vision stages and operator identity capacity.
  - **Options considered:** Fixed 4-slot gallery vs. unbounded enrollment with permanent non-reusable `operator_id`s and separated pipeline stages (`Detection -> Tracking -> Quality -> Alignment -> Recognition -> Liveness`).
  - **Decision:** Support any number of operators (4 is only an initial example) with permanent non-reusable IDs, multiple enrollment samples, and evaluation against **all** enrolled operators (`Active` and `Inactive`). Detection is strictly separate from identity recognition.
  - **Rationale:** Prevents ID reuse collisions and ensures deactivated operators are caught with `OPERATOR_INACTIVE`. | **Consequences:** Must benchmark scaling at max expected operator count (`TBD`).
  - **Safety/Security/Privacy:** Inactive operators cannot be authorized; templates purged on removal while ID remains retired.
  - **Affected components:** `MOD-DET`, `MOD-TRK`, `MOD-QUA`, `MOD-ALN`, `MOD-REC`, `MOD-ENR`, `MOD-REPO` | **Related reqs:** `FR-003`–`FR-008`, `FR-015`, `NFR-015` | **Related docs:** `PRD.md` v1.1 Sec 12–13; `SYSTEM_ARCHITECTURE.md` Sec 6.3–6.8; `TECHNICAL_SPECIFICATION.md` Sec 5.2–5.9.
  - **Validation method:** `TEST-AI-001`–`004`, `TEST-ACC-001`–`03`, `TEST-ACC-022` | **Dependencies:** `FG-DEC-004` | **Revisit conditions:** Max capacity limit exceeded | **Approval evidence:** `No final decision has been approved.`

- **Decision ID:** `FG-DEC-004` | **Title:** Same-Track, Same-Frame Binding for Recognition and Liveness | **Category:** Biometric Security | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 2` / `Agent 3` | **Reviewers:** `Agent 7` | **Approval authority:** Engineering Lead + Safety Reviewer
  - **Context:** Running recognition and liveness on decoupled frames risks face-swap spoofing. | **Problem statement:** How to bind recognition and liveness to the same physical person.
  - **Options considered:** Independent frame evaluation vs. continuous `track_id` binding across the same verification session.
  - **Decision:** Recognition and liveness MUST evaluate the same `track_id` and corresponding frame sequence within the active `session_id`; track change or loss beyond tolerance (`TBD`) invalidates current evidence and restarts verification.
  - **Rationale:** Prevents recognizing an authorized person and passing liveness on an attacker. | **Consequences:** Requires `MOD-TRK` before `MOD-QUA`/`MOD-REC`/`MOD-LIV`.
  - **Safety/Security/Privacy:** Closes cross-person/cross-session evidence mixing.
  - **Affected components:** `MOD-TRK`, `MOD-REC`, `MOD-LIV`, `MOD-AUTH` | **Related reqs:** `ARCH-TRK`, `SAFETY-007` | **Related docs:** `SYSTEM_ARCHITECTURE.md` Sec 6.3, 6.6, 9.1; `TECHNICAL_SPECIFICATION.md` Sec 5.3, 5.7.
  - **Validation method:** `TEST-AI-002a/b/c`, `TEST-INT-003` | **Dependencies:** `FG-DEC-003` | **Revisit conditions:** Multi-camera upgrade | **Approval evidence:** `No final decision has been approved.`

### 4.3 AI/ML Model Strategy

- **Decision ID:** `FG-DEC-005` | **Title:** YuNet + SFace as Candidate Baselines (Not Production-Approved) & Dedicated Anti-Spoofing | **Category:** AI/ML | **Priority:** HIGH | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 3` | **Reviewers:** `Agent 7` | **Approval authority:** AI/ML Lead + Engineering Lead
  - **Context:** Lightweight edge models are needed without training from scratch for a small operator set. | **Problem statement:** Which initial model architecture and liveness policy to adopt.
  - **Options considered:** Custom-trained classifier vs. pre-trained enrollment embeddings (YuNet/SFace candidates benchmarked vs. SCRFD/ArcFace) + dedicated anti-spoofing (no blink-only).
  - **Decision:** Use YuNet and SFace as candidate baselines only; require dedicated PAD model (blink-only prohibited); require empirical calibration of thresholds, tracking of `model_version` & `preprocessing_version`, separate evaluation of FAR/FRR/GAR/PAD/latency, and extended impostor datasets (4-person set is insufficient).
  - **Rationale:** Prevents unvalidated security claims. | **Consequences:** Final models remain open until Phase 7/8/14 benchmarks.
  - **Safety/Security/Privacy:** Prohibits hardcoded uncalibrated production thresholds.
  - **Affected components:** `MOD-DET`, `MOD-REC`, `MOD-LIV`, `face_templates` | **Related reqs:** `OBJ-03`, `FR-006`, `FR-009`, `NFR-001` | **Related docs:** `PRD.md` Sec 12, 24.2; `SYSTEM_ARCHITECTURE.md` Sec 9.2–9.4.
  - **Validation method:** `TEST-AI-004`, `TEST-LIVE-*`, Phase 14 benchmark | **Dependencies:** `FG-DEC-001` | **Revisit conditions:** Benchmark failure on RPi 5 | **Approval evidence:** `No final decision has been approved.`

### 4.4 Controller and Authorization Strategy

- **Decision ID:** `FG-DEC-006` | **Title:** Start-Permission-Only Controller, Independent Expiry & Strict `DENIED` vs. `EXPIRED` FSM | **Category:** Industrial Safety | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 4` / `Agent 0` | **Reviewers:** `Agent 7`, Industrial Safety Eng | **Approval authority:** Industrial Safety + Electrical Eng + OEM
  - **Context:** Auth failures must never stop a moving forklift, and RPi crashes must not extend start windows. | **Problem statement:** Define controller boundary, expiry enforcement, and FSM terminal states.
  - **Options considered:** RPi-managed expiry / GPIO relay vs. isolated controller gating new start permission only, independently enforcing TTL, never revoking consumed auth, with `DENIED` for verification failures/timeouts and `EXPIRED` solely for unused `AUTHORIZED` grants.
  - **Decision:** Controller gates new start permission only, independently enforces expiry without RPi dependency, and never stops a running forklift; RPi GPIO never switches high-current circuits.
  - **Rationale:** Separates start access control from runtime vehicle safety. | **Consequences:** Requires hardware timer/logic in controller.
  - **Safety/Security/Privacy:** Enforces `SAFETY-001`, `002`, `005`, `009`.
  - **Affected components:** `MOD-AUTH`, `MOD-SESS`, `MOD-HAL`, Controller | **Related reqs:** `FR-010`, `FR-011`, `FR-013`, `SAFETY-001/002/005/009` | **Related docs:** `SYSTEM_ARCHITECTURE.md` Sec 8, 12.4, 15; `TECHNICAL_SPECIFICATION.md` Sec 6.2.
  - **Validation method:** `TEST-AUTH-*`, `TEST-SAFE-001/002/009/012` | **Dependencies:** `FG-DEC-007` | **Revisit conditions:** Controller hardware change | **Approval evidence:** `No final decision has been approved.`

### 4.5 Forklift Running-State Strategy

- **Decision ID:** `FG-DEC-007` | **Title:** Isolated `forklift_running` Input & 5-State Running Model | **Category:** Industrial Safety | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 4` | **Reviewers:** `Agent 7`, Industrial/Electrical Eng | **Approval authority:** Industrial Safety + Electrical Eng + OEM
  - **Context:** System must know when auth is consumed and block re-verification while running. | **Problem statement:** How to sense and handle vehicle running state safely.
  - **Options considered:** Inferring from auth timer vs. isolated `forklift_running` input (`NOT_RUNNING`, `START_AUTHORIZATION_PENDING`, `START_AUTHORIZED`, `RUNNING`, `RUNNING_STATE_UNKNOWN`).
  - **Decision:** Require isolated `forklift_running` input; ignore new verification while `RUNNING`; fail closed (never grant new start, never stop running forklift) on `RUNNING_STATE_UNKNOWN`; validate independently of AI pipeline.
  - **Rationale:** Prevents duplicate starts or mid-run verification interference. | **Consequences:** Electrical tap requires OEM approval.
  - **Safety/Security/Privacy:** Enforces `SAFETY-003`, `004`.
  - **Affected components:** `MOD-HAL`, `MOD-AUTH`, `MOD-SESS` | **Related reqs:** `ARCH-RUN`, `SAFETY-003`, `SAFETY-004` | **Related docs:** `SYSTEM_ARCHITECTURE.md` Sec 8.1; `TECHNICAL_SPECIFICATION.md` Sec 6.3.
  - **Validation method:** `TEST-HW-006`, `TEST-SAFE-003/004` | **Dependencies:** OEM signal spec | **Revisit conditions:** Electric vs. IC forklift differences | **Approval evidence:** `No final decision has been approved.`

### 4.6 Industrial Safety Strategy

- **Decision ID:** `FG-DEC-008` | **Title:** Preservation of OEM Interlocks, Parallel-Only Override & Fail-Closed New Starts | **Category:** Industrial Safety | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 0` / Safety Lead | **Reviewers:** `Agent 7`, `Agent 8`, OEM | **Approval authority:** Industrial Safety + OEM
  - **Context:** ForkliftGuard is an additive layer on industrial equipment. | **Problem statement:** How to ensure OEM safety and emergency recovery without creating a safety bypass.
  - **Options considered:** Series/bypass wiring vs. keeping all OEM interlocks intact in circuit, placing supervisor override strictly in parallel with controller only, and failing closed for new starts only.
  - **Decision:** Never bypass OEM interlocks (e-stop, seat, presence, brake); supervisor override sits in parallel with controller only; fail-closed applies to new starts only; vehicle integration requires formal approvals.
  - **Rationale:** Preserves OEM functional safety baseline. | **Consequences:** Vehicle testing blocked until Gate H approvals.
  - **Safety/Security/Privacy:** Enforces `SAFETY-006`, `008`, `011`, `013`.
  - **Affected components:** `MOD-HAL`, Interlock, Override | **Related reqs:** `OBJ-06`, `FR-021`, `FR-027`, `SAFETY-006`, `SAFETY-008`, `SAFETY-011` | **Related docs:** `PRD.md` Sec 15, 21; `SYSTEM_ARCHITECTURE.md` Sec 12.4, 15.
  - **Validation method:** `TEST-SAFE-006`, `TEST-SAFE-008`, `TEST-SAFE-011`, Gate H | **Dependencies:** `FG-DEC-006` | **Revisit conditions:** OEM schematic change | **Approval evidence:** `No final decision has been approved.`

### 4.7 API and Application Strategy

- **Decision ID:** `FG-DEC-009` | **Title:** Deterministic Authorization & Disabled `POST /api/authentication/start` in Vehicle Builds | **Category:** Cybersecurity | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 1` / `Agent 5` | **Reviewers:** `Agent 7`, Cybersecurity | **Approval authority:** Engineering Lead + Cybersecurity
  - **Context:** Software API triggers are needed for laptop testing but dangerous in production vehicles. | **Problem statement:** How to prevent dashboard/API bypass of hardware start triggers and non-deterministic decisions.
  - **Options considered:** Single build with feature flag vs. router-level disablement of `POST /api/authentication/start` in `vehicle_prod` (no env bypass) + deterministic `MOD-AUTH` (no LLM decisions).
  - **Decision:** `laptop_dev` enables simulator/auth API; `vehicle_prod` disables `POST /api/authentication/start` so auth originates only from hardware; authorization is strictly deterministic; dashboard is operational only.
  - **Rationale:** Eliminates remote/UI ignition trigger surface in vehicles. | **Consequences:** Requires build-profile tests (`TEST-SEC-012`).
  - **Safety/Security/Privacy:** Enforces `SAFETY-010`.
  - **Affected components:** `api/`, `dashboard/`, `MOD-AUTH` | **Related reqs:** `ARCH-API`, `SAFETY-010` | **Related docs:** `SYSTEM_ARCHITECTURE.md` Sec 11.1; `TECHNICAL_SPECIFICATION.md` Sec 8.
  - **Validation method:** `TEST-SEC-012`, `TEST-INT-008` | **Dependencies:** `FG-DEC-001` | **Revisit conditions:** Maintenance mode redesign | **Approval evidence:** `No final decision has been approved.`

### 4.8 Data and Privacy Strategy

- **Decision ID:** `FG-DEC-010` | **Title:** Local Biometric Storage, Consent, Template Purge & Minimal Raw-Image Retention | **Category:** Privacy | **Priority:** HIGH | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 5` | **Reviewers:** `Agent 7`, Privacy/Legal | **Approval authority:** Engineering Lead + Privacy/Legal
  - **Context:** Facial embeddings are sensitive biometric data. | **Problem statement:** How to store, protect, retain, and delete biometric and audit records offline.
  - **Options considered:** Plaintext raw image archive vs. local SQLite WAL with restricted access, encryption at rest where practical, consent flag, template purge on delete, encrypted backups, and discarding raw frames by default.
  - **Decision:** Store embeddings locally (not raw photos indefinitely), enforce admin RBAC and consent recording, delete `face_templates` on operator removal, keep audit history, and protect backups. *(Specific encryption algorithm, retention period, and legal compliance remain open.)*
  - **Rationale:** Minimizes biometric exposure risk. | **Consequences:** Legal/retention policy (`FG-DEC-027`) still needed.
  - **Safety/Security/Privacy:** Prevents PII in Git/logs.
  - **Affected components:** `database/`, `MOD-REPO`, `MOD-ENR`, `MOD-MON` | **Related reqs:** `FR-014`–`017`, `NFR-006`, `NFR-007` | **Related docs:** `PRD.md` Sec 17, 20; `TECHNICAL_SPECIFICATION.md` Sec 9, 14.
  - **Validation method:** `TEST-UNIT-DB-01`, `PH-12` privacy audit | **Dependencies:** `FG-DEC-002` | **Revisit conditions:** Jurisdiction legal review | **Approval evidence:** `No final decision has been approved.`

### 4.9 Power and Recovery Strategy

- **Decision ID:** `FG-DEC-011` | **Title:** Protected Safe Shutdown & Hardware-Driven Automatic Pi Restart | **Category:** Embedded Systems | **Priority:** CRITICAL | **Status:** `UNDER REVIEW` | **Date proposed:** `2026-12-25` | **Date approved:** N/A
  - **Decision owner:** `Agent 4` | **Reviewers:** `Agent 7`, Electrical Eng | **Approval authority:** Embedded Lead + Electrical/Safety Eng
  - **Context:** Backup battery depletion or power loss must not corrupt SQLite or leave the Pi permanently off. | **Problem statement:** How to shut down safely and recover unattended without reusing stale authorizations.
  - **Options considered:** Application-only watchdog vs. power-management hardware supporting safe shutdown and automatic Pi restart on stable power return.
  - **Decision:** Power-management hardware must support safe shutdown and automatic RPi restart when stable power returns (not relying solely on crashed app); shutdown/restart must never interrupt a running forklift or reuse stale authorizations. *(Exact power-mgmt hardware remains open.)*
  - **Rationale:** Ensures unattended edge recovery and DB integrity. | **Consequences:** Requires hardware bench validation (`PH-15`/`16`).
  - **Safety/Security/Privacy:** Enforces `SAFETY-012`, `005`.
  - **Affected components:** `MOD-PWR`, `deployment/`, `MOD-AUTH` | **Related reqs:** `FR-022`, `FR-028`, `NFR-012`, `NFR-016`, `SAFETY-012` | **Related docs:** `PRD.md` Sec 15, 22; `SYSTEM_ARCHITECTURE.md` Sec 12.3; `TECHNICAL_SPECIFICATION.md` Sec 7.
  - **Validation method:** `TEST-REC-008`, `TEST-SAFE-012`, `TEST-FAULT-012`, `TEST-FAULT-013` | **Dependencies:** `FG-DEC-024` | **Revisit conditions:** Power hardware selection | **Approval evidence:** `No final decision has been approved.`

---

## Section 5 — Proposed and Pending Architecture Decisions

*(Each item below is currently `PROPOSED`, `OPEN`, `DEFERRED`, or `BLOCKED`. No winner is selected prematurely without validation evidence. Approval evidence for all items below: `No final decision has been approved.`)*

1. **`FG-DEC-012` — Face Detector Selection** (`Computer Vision`, `PROPOSED`): Known: YuNet is the initial baseline (`PRD.md` Sec 4; `SYSTEM_ARCHITECTURE.md` Sec 9.2). Options: YuNet ONNX vs. SCRFD vs. BlazeFace. Trade-offs: YuNet is OpenCV-native and lightweight; SCRFD may improve small/angled/PPE detection at higher compute. Evidence: RPi 5 latency & detection rate benchmark (`PH-14`). Reviewers: `Agent 2`, `Agent 7`.
2. **`FG-DEC-013` — Face Recognition Model Selection** (`AI/ML`, `PROPOSED`): Known: SFace is the initial baseline (`PRD.md` Sec 4). Options: SFace vs. ArcFace (MobileFaceNet/ResNet) vs. GhostFaceNet. Trade-offs: SFace pairs with YuNet; ArcFace may yield stronger FAR/FRR separation at larger gallery sizes. Evidence: Extended impostor ROC/DET + RPi 5 latency (`PH-07`, `PH-14`). Reviewers: `Agent 3`, `Agent 7`.
3. **`FG-DEC-014` — Liveness Model Selection** (`Biometric Security`, `OPEN`): Known: Dedicated PAD model required (no blink-only; `PRD.md` Sec 12.4). Options: Silent-Face-Anti-Spoofing / MiniFASNet vs. FeatherNet vs. multi-frame texture+motion ONNX. Trade-offs: Lightweight RGB models risk screen-glare false accepts; heavier models increase RPi latency. Evidence: Physical print/phone/tablet/video APCER/BPCER suite (`PH-08`). Reviewers: `Agent 3`, `Agent 7`, Cybersecurity.
4. **`FG-DEC-015` — Face Tracking Algorithm** (`Computer Vision`, `OPEN`): Known: `MOD-TRK` must maintain continuous `track_id` and invalidate on swap/loss (`TECHNICAL_SPECIFICATION.md` Sec 5.3). Options: IoU + 5-pt landmark distance vs. Kalman/SORT tracker. Trade-offs: Simple IoU is fast but sensitive to sudden head motion; Kalman adds smoothing. Evidence: `TEST-AI-002` jitter/occlusion/swap clips (`PH-04`). Reviewers: `Agent 2`, `Agent 7`.
5. **`FG-DEC-016` — Face Quality Thresholds** (`Computer Vision`, `OPEN`): Known: Must gate blur, brightness, face size, pose, occlusion (`TECHNICAL_SPECIFICATION.md` Sec 5.4). Options: Calibrated Laplacian variance, histogram bounds, yaw/pitch/roll angles. Trade-offs: Overly strict rejects genuine operators in dim cabins; overly loose passes degraded crops. Evidence: Lighting/PPE quality sweep (`PH-05`). Reviewers: `Agent 2`, `Agent 3`.
6. **`FG-DEC-017` — Recognition Threshold ($\tau_{sim}$) & Margin ($\Delta_{margin}$) Calibration** (`Biometric Security`, `OPEN`): Known: Requires empirical calibration with extended impostors (`PRD.md` Sec 24.2). Options: ROC/DET operating point tuned to agreed FAR/FRR limits. Trade-offs: Lower FAR increases FRR and start delays. Evidence: Calibration report at max expected operator count (`PH-07`, `TEST-ACC-022`). Reviewers: `Agent 3`, `Agent 7`, Safety.
7. **`FG-DEC-018` — Liveness Threshold & PAD Coverage Calibration** (`Biometric Security`, `OPEN`): Known: Must cover print, phone, tablet, video replay (`TESTING_AND_VALIDATION.md` Sec 8). Options: Single-frame vs. multi-frame aggregated score threshold. Trade-offs: Multi-frame improves spoof rejection but adds latency. Evidence: Physical attack suite APCER/BPCER (`PH-08`). Reviewers: `Agent 3`, `Agent 7`.
8. **`FG-DEC-019` — Raspberry Pi Inference Optimization Strategy** (`Embedded Systems`, `OPEN`): Known: RPi 5 has ARM64 Cortex-A76 without discrete NPU (`SYSTEM_ARCHITECTURE.md` Sec 12.1). Options: OpenCV DNN vs. ONNX Runtime (thread-pinned / quantized). Trade-offs: Runtime overhead, memory footprint, and thermal throttling differ on ARM64. Evidence: `PH-14` RPi 5 benchmark & 30-min soak (`TEST-PERF-001`). Reviewers: `Agent 4`, `Agent 6`.
9. **`FG-DEC-020` — Camera Selection & Mounting Constraints** (`Hardware`, `OPEN`): Known: Must handle cabin vibration, lighting extremes, PPE, and sightlines (`PRD.md` `OQ-01`–`05`). Options: RPi CSI Camera Module vs. industrial USB UVC (WDR/IR). Trade-offs: CSI has low latency/short cable; USB offers ruggedized housings/longer routing. Evidence: Cabin ergonomics + lighting trials (`PH-14`, OEM review). Reviewers: `Agent 4`, Industrial/OEM.
10. **`FG-DEC-021` — Controller Communication Protocol** (`Hardware`, `OPEN`): Known: Must be electrically isolated and support single-use, session-bound tokens (`TECHNICAL_SPECIFICATION.md` Sec 6.1–6.2). Options: Opto-isolated UART/RS-485 vs. CAN bus vs. isolated PLC discrete/serial. Trade-offs: Noise immunity, latency, and OEM compatibility. Evidence: `PH-16` bench comm & fault-injection tests. Reviewers: `Agent 4`, Industrial/Electrical Eng.
11. **`FG-DEC-022` — Controller Hardware Selection & Independent Expiry Mechanism** (`Hardware`, `BLOCKED`): Known: Must gate start permission only and enforce TTL independently of RPi (`SAFETY-001`, `SAFETY-002`). Options: Dedicated safety/interlock relay controller with hardware/MCU timer vs. industrial PLC. Trade-offs: Cost, certification pedigree, and independent timebase reliability. Blocked on: OEM/Electrical interface requirements. Evidence: `PH-16` bench timer proof. Reviewers: `Agent 4`, Electrical/Safety Eng, OEM.
12. **`FG-DEC-023` — Isolated `forklift_running` Signal Interface** (`Hardware`, `BLOCKED`): Known: Must distinguish `NOT_RUNNING`, `RUNNING`, and `RUNNING_STATE_UNKNOWN` (`TECHNICAL_SPECIFICATION.md` Sec 6.3). Options: Opto-isolated alternator/ignition/VCU-run sense with hardware/software debounce. Trade-offs: IC engine vs. electric traction signals differ. Blocked on: OEM vehicle schematic. Evidence: `PH-16` bench & `PH-18` vehicle tests. Reviewers: `Agent 4`, Electrical Eng, OEM.
13. **`FG-DEC-024` — Power-Management Hardware & Backup Battery Design** (`Embedded Systems`, `OPEN`): Known: Must support protected charging, low-batt warning, safe shutdown, and **hardware-driven automatic restart** (`TECHNICAL_SPECIFICATION.md` Sec 7). Options: Industrial UPS/BMS HAT with RTC/voltage-supervisor restart vs. custom automotive power supervisor; separate backup battery vs. electric-forklift main battery option. Trade-offs: Weekend standby drain, short run recharge, temperature tolerance. Evidence: `PH-15`/`16` discharge & `TEST-FAULT-012` tests. Reviewers: `Agent 4`, Electrical Eng.
14. **`FG-DEC-025` — Database Backup & Recovery Strategy** (`Database`, `PROPOSED`): Known: SQLite WAL mode with startup `PRAGMA integrity_check` (`TECHNICAL_SPECIFICATION.md` Sec 9). Options: Local encrypted archive via admin trigger / scheduled cron to removable/protected partition. Trade-offs: Operational simplicity vs. key management. Evidence: `TEST-UNIT-DB-01`, `TEST-FAULT-005` corruption restore test (`PH-12`). Reviewers: `Agent 5`, `Agent 6`.
15. **`FG-DEC-026` — Biometric Template Encryption & Key Management** (`Cybersecurity`, `OPEN`): Known: Embeddings must be protected at rest (`PRD.md` Sec 17.2). Options: SQLCipher full-DB encryption vs. application-level AES-GCM per-blob encryption + OS `0600` permissions. Trade-offs: SQLCipher adds native build dependency on ARM64; app-level AES-GCM is pure Python/cryptography. Evidence: Security review & RPi 5 build verification (`PH-12`, `PH-14`). Reviewers: `Agent 5`, Cybersecurity.
16. **`FG-DEC-027` — Operator Consent, Raw Image & Log Retention Policy** (`Privacy`, `OPEN`): Known: Consent mandatory; raw images discarded by default (`PRD.md` Sec 20). Options: Configurable log retention (e.g., 90/180/365 days) and strict zero-raw-image retention. Trade-offs: Auditability vs. storage limits and local privacy laws. Evidence: Legal/privacy review (`PH-00`/`PH-17`). Reviewers: `Agent 5`, Privacy/Legal.
17. **`FG-DEC-028` — Supervisor Emergency Override Implementation** (`Industrial Safety`, `BLOCKED`): Known: Physical key switch parallel with controller only; skips face check only; OEM interlocks intact (`SAFETY-008`, `SAFETY-011`). Options: Key-switch parallel relay contact with isolated auxiliary sense line to RPi + paper logbook. Trade-offs: Key custody discipline vs. operational availability. Blocked on: OEM & electrical safety sign-off. Evidence: Schematic review & `TEST-ACC-020` (`PH-16`/`17`). Reviewers: `Agent 4`, `Agent 7`, Safety, OEM.
18. **`FG-DEC-029` — Electric Forklift Compatibility** (`Hardware`, `BLOCKED`): Known: Electric forklifts may lack starter-motor circuits (`TECHNICAL_SPECIFICATION.md` Sec 6.6). Options: Traction-enable / VCU-enable / seat-controller-series interlock (OEM-defined). Trade-offs: Cannot reuse IC starter-interlock assumptions. Blocked on: Target electric forklift OEM documentation. Evidence: Separate OEM electrical study (`PH-17`). Reviewers: `Agent 4`, Electrical Eng, OEM.
19. **`FG-DEC-030` — Post-Start Operator Change Handling** (`Operations`, `DEFERRED`): Known: Marked `"Proposed, to be confirmed"` known limitation in v1.0 (`PRD.md` Sec 6.2, 26.2); must never stop a running forklift. Options: Defer to v2 (e.g., re-auth only when seat switch cycles & vehicle is stationary/braked). Trade-offs: Complexity and safety risk if misapplied mid-shift. Evidence: Risk & safety policy review (`PH-17`). Reviewers: `Agent 0`, Safety, Product.
20. **`FG-DEC-031` — Production API Exposure, Admin Auth & OS Hardening** (`Cybersecurity`, `PROPOSED`): Known: `POST /api/authentication/start` disabled in `vehicle_prod`; Argon2id/bcrypt admin auth (`TECHNICAL_SPECIFICATION.md` Sec 8, 13). Options: Localhost-only binding + maintenance VLAN/USB-gadget + read-only/hardened Debian ARM64. Trade-offs: Serviceability vs. physical/local attack surface. Evidence: `TEST-SEC-012` & OS hardening audit (`PH-12`, `PH-15`). Reviewers: `Agent 1`, `Agent 5`, Cybersecurity.

---

## Section 6 — Open Engineering Decisions Register

| Decision ID | Decision Area | Open Question | Why It Matters | Required Evidence | Owner Role | Priority | Status | Blocking Phase |
|---|---|---|---|---|---|---|---|---|
| `FG-DEC-012` | AI/CV | Which final face detector (YuNet vs. SCRFD) meets RPi 5 accuracy & speed? | Governs detection rate & latency | RPi 5 benchmark | `Agent 2` | HIGH | `PROPOSED` | `PH-14` |
| `FG-DEC-013` | AI/CV | Which final recognition model (SFace vs. ArcFace) meets FAR/FRR & speed? | Governs identity accuracy | ROC/DET + RPi benchmark | `Agent 3` | HIGH | `PROPOSED` | `PH-14` |
| `FG-DEC-014` | Biometrics | Which dedicated liveness model & PAD test set are acceptable? | Prevents photo/phone/video spoofs | APCER/BPCER report | `Agent 3` | CRITICAL | `OPEN` | `PH-08` |
| `FG-DEC-015` | AI/CV | What face tracking algorithm & tolerance (`iou`, `max_lost_frames`) apply? | Balances stability vs. anti-swap | Tracking test clips | `Agent 2` | HIGH | `OPEN` | `PH-04` |
| `FG-DEC-016` | AI/CV | What exact frame quality thresholds (blur, brightness, size, pose) apply? | Prevents poor-frame false matches | Lighting/PPE sweep | `Agent 2` | MEDIUM | `OPEN` | `PH-05` |
| `FG-DEC-017` | Biometrics | What are the required biometric FAR/FRR targets and calibrated $\tau_{sim}, \Delta_{margin}$? | Defines security vs. usability | Extended impostor calibration | `Agent 3` | CRITICAL | `OPEN` | `PH-07` / Gate C |
| `FG-DEC-018` | Biometrics | What liveness acceptance threshold & multi-frame count apply? | Governs PAD false rejects/accepts | Spoof suite calibration | `Agent 3` | HIGH | `OPEN` | `PH-08` / Gate C |
| `FG-DEC-019` | Embedded | Which inference runtime (OpenCV DNN vs. ONNX Runtime) is optimal on RPi 5? | Governs CPU, RAM, & thermals | `PH-14` RPi benchmark | `Agent 4` | HIGH | `OPEN` | `PH-14` |
| `FG-DEC-020` | Hardware | Which camera model (CSI vs. USB) and cabin mounting position will be used? | Governs FOV, glare, & sightlines | Cabin & lighting trials | `Agent 4` | HIGH | `OPEN` | `PH-14` / `PH-17` |
| `FG-DEC-021` | Hardware | Which isolated controller communication protocol (UART/CAN/PLC) is used? | Ensures noise-immune signaling | Bench comm tests | `Agent 4` | CRITICAL | `OPEN` | `PH-16` |
| `FG-DEC-022` | Hardware | What is the approved controller architecture & independent expiry mechanism? | Guarantees expiry if Pi crashes | Schematic & bench timer proof | `Agent 4` | CRITICAL | `BLOCKED` | `PH-16` / Gate G |
| `FG-DEC-023` | Hardware | How is `forklift_running` sensed, debounced, and electrically isolated? | Detects consumption & blocks re-auth | OEM schematic & HIL test | `Agent 4` | CRITICAL | `BLOCKED` | `PH-16` / Gate G |
| `FG-DEC-024` | Power | What power-mgmt hardware, battery size/type, weekend drain & auto-restart design apply? | Prevents DB corruption & dead Pi | Bench discharge & `TEST-FAULT-012` | `Agent 4` | CRITICAL | `OPEN` | `PH-15` / Gate F |
| `FG-DEC-025` | Database | What encrypted backup & restore procedure is required? | Enables recovery after corruption | `TEST-FAULT-005` restore test | `Agent 5` | MEDIUM | `PROPOSED` | `PH-12` |
| `FG-DEC-026` | Security | Which template encryption-at-rest mechanism (SQLCipher vs. AES-GCM) is used? | Protects biometric templates | Security & ARM64 build test | `Agent 5` | HIGH | `OPEN` | `PH-12` |
| `FG-DEC-027` | Privacy | What biometric retention, raw-image, and deletion policy applies? | Legal & privacy compliance | Legal/privacy review | `Agent 5` | HIGH | `OPEN` | `PH-00` / `PH-17` |
| `FG-DEC-028` | Safety | What is the approved supervisor emergency override design & log procedure? | Parallel bypass without OEM defeat | OEM/safety schematic review | `Agent 4` | CRITICAL | `BLOCKED` | `PH-16` / Gate H |
| `FG-DEC-029` | Hardware | How will electric forklifts without a conventional starter motor be handled? | Electric vs. IC interface differs | OEM electrical study | `Agent 4` | CRITICAL | `BLOCKED` | `PH-17` / Gate H |
| `FG-DEC-030` | Operations | Is post-start driver-change detection in scope for future releases? | Known v1.0 limitation | Risk & policy sign-off | `Agent 0` | MEDIUM | `DEFERRED` | `PH-17` |
| `FG-DEC-031` | Security | What admin auth session lifetime & production OS hardening baseline apply? | Protects edge device locally | `TEST-SEC-012` & hardening audit | `Agent 5` | HIGH | `PROPOSED` | `PH-12` / `PH-15` |
| `FG-DEC-032` | Scalability | What is the maximum supported number of enrolled operators per forklift? | Governs matching latency & FAR | Scale benchmark (`TEST-ACC-022`) | `Agent 0` | HIGH | `OPEN` | `PH-07` / `PH-14` |
| `FG-DEC-033` | Timing | What are the maximum ignition wait timeout and `AUTHORIZED` TTL duration? | Balances crank window & UX | Timing & bench validation | `Agent 0` | HIGH | `OPEN` | `PH-09` / `PH-16` |
| `FG-DEC-034` | Safety | What happens if the camera becomes unavailable after start auth is consumed? | Must never stop running forklift | `SAFETY-001/012` & `TEST-FAULT-001` | `Agent 4` | HIGH | `UNDER REVIEW` | `PH-10` / `PH-16` |
| `FG-DEC-035` | Governance | What exact hardware and OEM approvals are required before vehicle integration? | Legal/safety gate for Env D | Signed Gate H dossier | `Agent 0` | CRITICAL | `BLOCKED` | `PH-17` / Gate H |
| `FG-DEC-036` | Governance / Legal | What software license, copyright ownership, and distribution/reuse terms govern this repository? | Distribution and reuse permissions remain unresolved while no `LICENSE` file exists | Written license selection & approved `LICENSE` file | Project Owner / Legal & Institutional Authority | MEDIUM | `OPEN` | `PH-00` / Pre-Release (`LOW-002`) |

---

## Section 7 — Safety-Critical Decision Register

*(No functional safety certification, SIL, or PL compliance is claimed without formal independent assessment and documented evidence.)*

| Safety Decision ID | Hazard / Unsafe Condition | Existing Safeguard | Required Engineering Evidence | Responsible Approval Authority | Validation Requirement | Current Status |
|---|---|---|---|---|---|---|
| `FG-SAFE-001` | Running forklift stopped by auth/Pi/camera/AI failure | Start-permission-only controller (`FG-DEC-006`) | Schematic + bench fault trace (`SAFETY-001/005`) | Industrial Safety + OEM | `TEST-SAFE-001`, `TEST-SAFE-005` | `UNDER REVIEW` |
| `FG-SAFE-002` | Pi crash extends unused start authorization indefinitely | Independent controller TTL timer (`FG-DEC-022`) | Controller timer spec + bench proof (`SAFETY-002`) | Electrical Eng + Safety | `TEST-SAFE-002` | `BLOCKED` |
| `FG-SAFE-003` | Unknown running state grants new start authorization | `RUNNING_STATE_UNKNOWN` fails closed (`FG-DEC-007`) | Signal-loss bench & FSM trace (`SAFETY-004`) | Industrial Safety + `Agent 7` | `TEST-SAFE-004` | `BLOCKED` |
| `FG-SAFE-004` | RPi GPIO directly switches high-current starter/ignition | Isolated HAL + approved controller (`FG-DEC-006`) | BOM, schematic & static code check (`SAFETY-009`) | Qualified Electrical Eng | `TEST-SAFE-009` | `UNDER REVIEW` |
| `FG-SAFE-005` | OEM interlocks (seat, belt, e-stop, brake) bypassed | OEM safety circuit kept intact (`FG-DEC-008`) | Vehicle/bench schematic & interlock test (`SAFETY-008`) | OEM + Industrial Safety | `TEST-SAFE-008` | `BLOCKED` |
| `FG-SAFE-006` | Supervisor override defeats OEM safety interlocks | Parallel with controller only (`FG-DEC-028`) | Override schematic + key-custody SOP (`SAFETY-011`) | OEM + Industrial Safety | `TEST-SAFE-011`, `TEST-ACC-020` | `BLOCKED` |
| `FG-SAFE-007` | Fail-closed misapplied to stop a running forklift | Fail-closed applies to new starts only (`FG-DEC-008`) | FSM + bench fault injection (`SAFETY-001/006`) | Industrial Safety + `Agent 7` | `TEST-SAFE-001`, `TEST-SAFE-006` | `UNDER REVIEW` |
| `FG-SAFE-008` | Unapproved vehicle modification / integration | Mandatory Gate H written approvals (`FG-DEC-035`) | Signed OEM, electrical, safety dossier (`SAFETY-013`) | OEM + Safety Authority | `TEST-SAFE-013`, Gate H audit | `BLOCKED` |
| `FG-SAFE-009` | Power loss / auto-restart causes unsafe start or DB corruption | Protected power mgmt + safe shutdown + no stale auth (`FG-DEC-024`) | Bench discharge + reboot test (`SAFETY-012`) | Embedded + Electrical Eng | `TEST-SAFE-012`, `TEST-FAULT-012`–`13` | `OPEN` |
| `FG-SAFE-010` | Consumed authorization revoked mid-operation on Pi failure | `RUNNING` consumes auth permanently (`FG-DEC-006/007`) | Bench post-consumption fault test (`SAFETY-005`) | Industrial Safety + `Agent 6` | `TEST-SAFE-005` | `UNDER REVIEW` |

---

## Section 8 — Decision Dependencies and Impact Analysis

| Decision | Depends On | Blocks | Impact If Changed |
|---|---|---|---|
| Controller Architecture (`FG-DEC-022`) | OEM interface & protocol (`FG-DEC-021`) | Auth FSM (`MOD-AUTH`), Hardware Bench (`PH-16`) | Alters `MOD-HAL`, TTL enforcement, and safety validation |
| Running-State Sensing (`FG-DEC-023`) | OEM vehicle schematic | Auth lifecycle, Integration & Bench testing | Changes `forklift_running` debounce and consumption logic |
| Face Tracking (`FG-DEC-015`) | Face Detector (`FG-DEC-012`) | Recognition/Liveness binding (`FG-DEC-004`), Auth validation | Alters track-loss invalidation and session retry behavior |
| Model Selection (`FG-DEC-012`–`014`) | RPi 5 runtime (`FG-DEC-019`) | Preprocessing, Threshold calibration (`FG-DEC-017/018`), Perf validation | Forces template re-enrollment and re-calibration |
| Power Architecture (`FG-DEC-024`) | Forklift bus / electric option (`FG-DEC-029`) | Safe shutdown/auto-restart (`PH-15`), Pi deployment | Alters hardware BOM, `MOD-PWR`, and recovery tests |
| Camera Selection (`FG-DEC-020`) | Cabin mount & OEM ergonomics | Quality thresholds (`FG-DEC-016`), Recognition/Liveness perf | Alters lighting/glare resilience and calibration data |
| Privacy & Retention (`FG-DEC-027`) | Legal/jurisdiction review | Enrollment (`PH-06`), Template encryption (`FG-DEC-026`), Deletion/Backup | Alters SQLite schema, retention jobs, and consent UI |

```mermaid
flowchart LR
    D20["Camera & Mount (OPEN: FG-DEC-020)"] --> D16["Quality Thresholds (OPEN: FG-DEC-016)"]
    D12["Detector (PROPOSED: FG-DEC-012)"] --> D15["Tracking (OPEN: FG-DEC-015)"]
    D15 --> D04["Same-Track Binding (UNDER REVIEW: FG-DEC-004)"]
    D13["Recognizer (PROPOSED: FG-DEC-013)"] --> D17["Rec Thresholds (OPEN: FG-DEC-017)"]
    D14["Liveness Model (OPEN: FG-DEC-014)"] --> D18["Live Thresholds (OPEN: FG-DEC-018)"]
    D16 --> D04
    D17 --> AUTH["Auth Engine & Gate D"]
    D18 --> AUTH
    D04 --> AUTH
    D23["forklift_running (BLOCKED: FG-DEC-023)"] --> AUTH
    D21["Controller Protocol (OPEN: FG-DEC-021)"] --> D22["Controller HW & Expiry (BLOCKED: FG-DEC-022)"]
    D22 --> BENCH["Bench Validation (Gate G)"]
    AUTH --> BENCH
    D29["Electric Forklift (BLOCKED: FG-DEC-029)"] --> D24["Power Mgmt & Restart (OPEN: FG-DEC-024)"]
    D24 --> RPI["RPi Deploy (Gate F)"]
    D28["Override Design (BLOCKED: FG-DEC-028)"] --> VEH["Vehicle Readiness (Gate H)"]
    D27["Privacy & Retention (OPEN: FG-DEC-027)"] --> D26["Template Encryption (OPEN: FG-DEC-026)"]
```

*(Dashed/open labels indicate provisional or unresolved decisions; no unapproved choice is shown as finalized.)*

---

## Section 9 — Decision Impact on Implementation Phases

| Phase | Required Before Start | Resolved During Phase | Open Until Specialist Validation | Blocks Phase Exit |
|---|---|---|---|---|
| `PH-00` | None | `FG-DEC-001`–`011` baselined | `FG-DEC-022`, `023`, `028`, `029` | Unresolved safety contradictions |
| `PH-01` | Gate A (`PH-00`) | Repo/tooling conventions | — | Missing `.gitignore` PII rules |
| `PH-02` | `PH-01` | `FG-DEC-009` config separation | `FG-DEC-031` | Unvalidated `vehicle_prod` config |
| `PH-03` | `PH-02` | Laptop webcam config | `FG-DEC-020` (target RPi cam) | Missed disconnect detection |
| `PH-04` | Gate B (`PH-03`) | `FG-DEC-012` (laptop), `FG-DEC-015` | `FG-DEC-012` (RPi 5 final) | Broken `track_id` swap invalidation |
| `PH-05` | `PH-04` | `FG-DEC-016` (initial laptop) | `FG-DEC-016` (cabin lighting) | Quality before detection |
| `PH-06` | `PH-02`, `PH-05` | `FG-DEC-003`, `FG-DEC-010` | `FG-DEC-026`, `FG-DEC-027` | Fixed 4-operator cap / ID reuse |
| `PH-07` | `PH-05`, `PH-06` | `FG-DEC-013` (laptop), `FG-DEC-017` | `FG-DEC-032` max scale | Inactive operator authorized |
| `PH-08` | `PH-04`, `PH-05` | `FG-DEC-014` (provisional), `FG-DEC-018` | Physical PAD coverage | Blink-only or cross-track PAD |
| `PH-09` | Gate C (`PH-07`, `08`) | `FG-DEC-006`, `FG-DEC-033` (sim) | `FG-DEC-033` (bench/field) | Fail-open FSM transition |
| `PH-10` | Gate D (`PH-09`) | Simulator HAL & `FG-DEC-034` | `FG-DEC-021`–`023` | Simulator stops running state |
| `PH-11` | `PH-06`, `PH-10` | `FG-DEC-009`, `FG-DEC-031` | Prod OS hardening | `POST /api/authentication/start` in prod |
| `PH-12` | `PH-11` | `FG-DEC-025`, `FG-DEC-026` | `FG-DEC-027` legal review | Open critical security defect |
| `PH-13` | `PH-12` | Env A acceptance baselines | Env B/C hardware items | Failed `TEST-ACC-001`–`TEST-ACC-022` (Env A) |
| `PH-14` | Gate E (`PH-13`) | `FG-DEC-012`, `013`, `019`, `020` | Thermal/latency margins | Unacceptable RPi 5 throttling |
| `PH-15` | `PH-14` | `FG-DEC-011`, `FG-DEC-024` (Pi) | Bench power discharge | Stale auth survives reboot |
| `PH-16` | Gate F (`PH-15`), `FG-DEC-021`–`023` | `FG-DEC-021`–`023`, `028` (bench) | Vehicle-specific OEM items | Controller depends on Pi for expiry |
| `PH-17` | Gate G (`PH-16`) | `FG-DEC-029`, `FG-DEC-030`, `FG-DEC-035` | — | Missing OEM/safety/electrical sign-off |
| `PH-18` | Gate H (`PH-17`) | Final vehicle validation | None (must be closed) | Any `SAFETY-*` or OEM failure |

---

## Section 10 — Decision Review and Approval Workflow

1. **Identified** -> 2. **Record Created** (`FG-DEC-XXX`) -> 3. **Context & Alternatives Documented** -> 4. **Technical Impact Assessed** -> 5. **Safety/Security/Privacy Impact Assessed** -> 6. **Specialist Review** -> 7. **Authority Approves or Rejects** -> 8. **Status Updated** -> 9. **Affected Docs Updated** -> 10. **Tests & Traceability Updated** -> 11. **Superseded Links Recorded**.

**Special Approval Authorities (Principal Integrator CANNOT approve alone):**
- **Safety-critical hardware/interlock decisions:** Qualified Electrical Engineer + Industrial Safety Authority.
- **OEM-related decisions:** Forklift Manufacturer (OEM) written authorization.
- **Biometric privacy/retention decisions:** Privacy/Legal authority.
- **AI model selection & thresholds:** AI/ML Lead + empirical validation evidence.
- **Controller & electrical interfaces:** Qualified Industrial/Electrical Engineering review.

---

## Section 11 — Change and Supersession Policy

No approved decision may be silently overwritten. To change an approved decision:
1. Create a new `FG-DEC-XXX` record referencing the prior ID.
2. Mark the old record `SUPERSEDED` (preserving its full history and original ID).
3. Identify all dependent docs (`PRD`, `SYSTEM_ARCHITECTURE`, `TECHNICAL_SPECIFICATION`, `IMPLEMENTATION_PLAN`, `TESTING_AND_VALIDATION`) and affected modules.
4. Reassess safety/security impact and select required regression tests.
5. Audit any existing implementation built under the old decision and schedule remediation before the next gate.

---

## Section 12 — Cross-Document Consistency Register

*(All 9 governing repository files—including root `README.md`, `AGENTS.md`, `.gitignore`, and the 6 `docs/*.md` files—are present and cross-checked below.)*

| Decision ID | PRD Reference | Architecture Reference | Tech Spec Reference | Impl Plan Reference | Testing Reference | Consistency Status |
|---|---|---|---|---|---|---|
| `FG-DEC-001` | Sec 3, 26.1 | Sec 2, 16–17 | Sec 17–19 | Sec 5 | Sec 3 | `CONSISTENT` |
| `FG-DEC-002` | `FR-020`, `NFR-005` | Sec 3, `ADR-001` | Sec 3, 9 | Sec 5.6 | Sec 16 | `CONSISTENT` |
| `FG-DEC-003` | Sec 12–13, `FR-005`–`008` | Sec 6.3–6.8 | Sec 5.2–5.9 | `PH-04`–`07` | Sec 7.4 | `CONSISTENT` |
| `FG-DEC-004` | Sec 12.4, `FR-024` | Sec 6.3, 6.6, 9.1 | Sec 5.3, 5.7 | `PH-04`, `PH-08` | Sec 7.2, 8 | `CONSISTENT` |
| `FG-DEC-005` | Sec 12.1, 12.4, 24.2 | Sec 9.2–9.4 | Sec 4, 5.6–5.7 | `PH-07`, `PH-08` | Sec 7.5, 8 | `CONSISTENT` |
| `FG-DEC-006` | Sec 14.2, 15, `FR-026` | Sec 8, 12.4, 15 | Sec 5.10, 6.2 | `PH-09`, `PH-10` | Sec 9, `SAFETY-001/002` | `CONSISTENT` |
| `FG-DEC-007` | Sec 15, `FR-025` | Sec 8.1, 12.4 | Sec 6.3 | `PH-10`, `PH-16` | `SAFETY-003/004` | `CONSISTENT` |
| `FG-DEC-008` | Sec 15, 21, `FR-021`, `FR-027` | Sec 12.4, 15 | Sec 6.5 | `PH-16`, `PH-17` | `SAFETY-008/011` | `CONSISTENT` |
| `FG-DEC-009` | Sec 15, `FR-029` | Sec 11.1, 15 | Sec 8 | `PH-11` | `SAFETY-010`, `TEST-SEC-012` | `CONSISTENT` |
| `FG-DEC-010` | Sec 17, 20 | Sec 10, 24 | Sec 9, 14 | `PH-06`, `PH-12` | Sec 12, 13 | `CONSISTENT` |
| `FG-DEC-011` | Sec 15, 22, `FR-022`, `FR-028` | Sec 12.3 | Sec 7 | `PH-15` | `SAFETY-012` | `CONSISTENT` |
| `FG-DEC-012`–`020` | Sec 12, 22, 28 | Sec 9, 12, 29 | Sec 4, 5, 28 | `PH-04`–`08`, `14` | Sec 7, 14, 23 | `CONSISTENT` |
| `FG-DEC-021`–`024` | Sec 15, 22, 28 | Sec 12.3–12.4, 29 | Sec 6, 7, 28 | `PH-15`, `PH-16` | Sec 10, 11, 23 | `CONSISTENT` |
| `FG-DEC-025`–`028` | Sec 15, 17, 20, 28 | Sec 10, 14, 29 | Sec 6.5, 9, 13–14 | `PH-12`, `16`–`17` | Sec 12, 13 | `CONSISTENT` |
| `FG-DEC-029` | Sec 28 (`OQ-19`) | Sec 12.4, 29 | Sec 6.6, 28 | `PH-17` | Sec 23 (`OVD-08`) | `CONSISTENT` |
| `FG-DEC-030`–`035` | Sec 6.2, 26.2, 28 | Sec 15, 29 | Sec 28 | `PH-07`–`17` | Sec 23 | `CONSISTENT` |
| Repo `README.md` | — | Sec 19 | — | `PH-01` | — | `CONSISTENT` *(Root `README.md` present)* |

---

## Section 13 — Decision Review Checklist

### Lifecycle & Status Definitions
- **Draft / Provisional:** Working baseline document awaiting formal Gate A engineering review; NOT approved for production or hardware execution.
- **PROPOSED / UNDER REVIEW / OPEN / DEFERRED / BLOCKED:** Unapproved decision states; agents MUST NOT treat any of these as `APPROVED` instructions.
- **APPROVED / REJECTED / SUPERSEDED:** Formal disposition states requiring recorded authority, date, and evidence below.

### Checklist
- [x] Every decision has a unique ID (`FG-DEC-001`–`FG-DEC-036`, `FG-SAFE-001`–`FG-SAFE-010`).
- [x] Every decision has a valid status (`PROPOSED`, `UNDER REVIEW`, `OPEN`, `DEFERRED`, `BLOCKED`).
- [x] Zero unapproved decisions are falsely marked `APPROVED`.
- [x] Proposed model/technology choices (`YuNet`, `SFace`, etc.) are not misrepresented as production-approved.
- [x] All 10 safety-critical decisions (`FG-SAFE-001`–`010`) have appropriate specialist approval authorities.
- [x] Dependencies and phase impacts are mapped (`Sections 8 & 9`).
- [x] Cross-document alignment gaps are explicitly recorded (`Section 12`).
- [x] Related documents, required tests, and revisit conditions are referenced.
- [x] Zero invented hardware specs, thresholds, performance numbers, or safety certifications exist.

### Gate A (`PH-00`) Formal Approval Checklist (`HIGH-001`)

*(Mandatory prior to `PH-01` start. Every governing document and baseline decision requiring Gate A review is listed individually below with its approving authority and the exact evidence that constitutes approval. AI agents may review, but only named, appropriately authorized human approvers may approve. The names Ayush and Vipul are recorded as requested; this does not establish their qualification for every specialist authority shown. `TBD` means no human name is recorded. No entry may be marked `APPROVED` without actual human sign-off and recorded reference.)*

| Decision / Document ID | Approval Status | Approving Authority / Role | Named human approver | Required Evidence Constituting Approval | Recorded Review Reference & Date | Conditions or Limitations |
|---|---|---|---|---|---|
| `AGENTS.md` (`v1.0.5`) | `PENDING` (`Draft`) | `Agent 0` + `Agent 8` | Ayush; Vipul | Signed governance review confirming `SAFETY-001`–`015`, 9-agent ownership boundaries, and `PH-00`–`18` rules | `None — Awaiting Gate A Review` (`TBD`) | Governs all agent execution |
| `docs/PRD.md` (`v1.2.1`) | `PENDING` (`Draft`) | Product Owner + `Agent 0` + `Agent 8` | Ayush; Vipul | Signed requirements freeze confirming `OBJ-01`–`06`, `FR-001`–`029`, `NFR-001`–`016`, and `OQ-01`–`19` traceability | `None — Awaiting Gate A Review` (`TBD`) | `TBD` metrics resolved in `PH-04`–`PH-14` |
| `docs/SYSTEM_ARCHITECTURE.md` (`v1.1.4-provisional`) | `PENDING` (`Provisional`) | Principal Architect (`Agent 0`) + Safety Lead + `Agent 8` | Ayush; Vipul | Signed architecture review confirming 10-layer boundaries, 11-state FSM, `forklift_running` 5-state model, HAL, and Sec 10.1 ER alignment | `None — Awaiting Gate A Review` (`TBD`) | `Env C`/`D` hardware remains provisional pending Gates G & H |
| `docs/TECHNICAL_SPECIFICATION.md` (`v1.0.4`) | `PENDING` (`Draft`) | Software/AI/Embedded Leads + `Agent 8` | Ayush; Vipul | Signed contract review confirming `MOD-*` schemas, APIs, SQLite `PRAGMA synchronous=FULL;`, and `IF-01`–`14` | `None — Awaiting Gate A Review` (`TBD`) | Model versions/thresholds marked `TBD` pending calibration |
| `docs/IMPLEMENTATION_PLAN.md` (`v1.0.4`) | `PENDING` (`Draft`) | `Agent 0` + `Agent 8` | Ayush; Vipul | Signed execution-plan review confirming `PH-00`–`18` sequence, Gate A–I exit criteria, and isolated `Env A` prerequisites | `None — Awaiting Gate A Review` (`TBD`) | `PH-15`–`18` remain gated on `FG-DEC-022/023/024/028/029/035` |
| `docs/TESTING_AND_VALIDATION.md` (`v1.0.5`) | `PENDING` (`Draft`) | QA Lead (`Agent 6`) + `Agent 7` + `Agent 8` | Ayush; Vipul | Signed validation-strategy review confirming `TEST-SAFE-001`–`015`, canonical `TEST-*` mapping, and 6-tier execution vs. spec rules | `None — Awaiting Gate A Review` (`TBD`) | Executable `pytest` suite begins in `PH-01`–`PH-13` |
| `docs/DECISIONS.md` (`v1.0.6`) | `PENDING` (`Draft`) | Principal Architect (`Agent 0`) + `Agent 8` | Ayush; Vipul | Signed register audit confirming accurate `FG-DEC-001`–`036` and `FG-SAFE-001`–`010` statuses with zero unverified approvals | `None — Awaiting Gate A Review` (`TBD`) | Individual open/blocked decisions stay gated |
| `FG-DEC-001` (4-Env Staged Deployment) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 8` | Ayush; Vipul | Written Gate A concurrence on `Env A -> B -> C -> D` progression | `None — Awaiting Gate A Review` (`TBD`) | Env C/D remain gated on Gates G & H |
| `FG-DEC-002` (Offline-First Operation) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 8` | Ayush; Vipul | Written Gate A concurrence on zero external network dependency in core auth | `None — Awaiting Gate A Review` (`TBD`) | Air-gapped verification required in `PH-13`/`PH-15` |
| `FG-DEC-003` (Unbounded Operators & Permanent IDs) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 5` + `Agent 8` | Ayush; Vipul | Review sign-off on unbounded capacity & non-reusable `operator_id` policy | `None — Awaiting Gate A Review` (`TBD`) | Max scale `FG-DEC-032` remains `OPEN` |
| `FG-DEC-004` (Same-Track Recognition & Liveness) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 7` + `Agent 8` | Ayush; Vipul | Review sign-off on `MOD-TRK` binding & invalidation on track swap/loss | `None — Awaiting Gate A Review` (`TBD`) | Tracking tolerance `FG-DEC-015` remains `OPEN` |
| `FG-DEC-005` (YuNet + SFace Candidate Baselines) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 3` + `Agent 8` | Ayush; Vipul | Review sign-off authorizing YuNet/SFace as initial `Env A` candidates only | `None — Awaiting Gate A Review` (`TBD`) | Candidates only; not production-approved |
| `FG-DEC-006` (Start-Only Controller & Expiry) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 7` + Safety | Ayush; Vipul | Safety architecture concurrence on start-only gate & independent controller TTL | `None — Awaiting Gate A Review` (`TBD`) | Hardware/timer `FG-DEC-022` `BLOCKED` until `PH-16` |
| `FG-DEC-007` (`forklift_running` 5-State Model) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 7` + Safety | Ayush; Vipul | Safety architecture concurrence on 5-state running logic & `RUNNING_STATE_UNKNOWN` fail-closed rule | `None — Awaiting Gate A Review` (`TBD`) | Electrical tap `FG-DEC-023` `BLOCKED` until `PH-16` |
| `FG-DEC-008` (Preserve OEM Interlocks & Parallel Override) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 7` + Safety | Ayush; Vipul | Safety architecture concurrence on intact OEM circuit & parallel-only key override | `None — Awaiting Gate A Review` (`TBD`) | Override schematic `FG-DEC-028` `BLOCKED` until `PH-16`/`17` |
| `FG-DEC-009` (Deterministic Auth & `vehicle_prod` API Disable) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 7` + `Agent 8` | Ayush; Vipul | Security/architecture concurrence on deterministic `MOD-AUTH` & `vehicle_prod` route disablement | `None — Awaiting Gate A Review` (`TBD`) | Verified via `TEST-SEC-012` in `PH-11`/`12` |
| `FG-DEC-010` (Local SQLite WAL + `synchronous=FULL`) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 5` + `Agent 8` | Ayush; Vipul | Database architecture concurrence on SQLite WAL + `PRAGMA synchronous=FULL;` contract | `None — Awaiting Gate A Review` (`TBD`) | Encryption `FG-DEC-026` remains `OPEN` |
| `FG-DEC-011` (Safe Shutdown & Hardware Auto-Restart) | `PENDING` (`UNDER REVIEW`) | `Agent 0` + `Agent 4` + `Agent 8` | Ayush; Vipul | Embedded architecture concurrence on safe shutdown & zero-stale-auth hardware restart | `None — Awaiting Gate A Review` (`TBD`) | Power-mgmt HW `FG-DEC-024` `OPEN` for `PH-15` |
| `FG-DEC-027` (Initial Privacy/Retention Direction) | `PENDING` (`OPEN`) | Project Owner / Legal + `Agent 5` | Ayush; Vipul | Documented initial consent/purge scope for `Env A` prototype (`consent_recorded == 1`, template purge on delete) | `None — Awaiting Gate A Review` (`TBD`) | Full legal review required before `PH-17` |
| `FG-DEC-036` (Repository Software License) | `PENDING` (`OPEN`) | Project Owner / Legal Authority | Ayush; Vipul | Formal written license selection (or explicit proprietary/internal restriction notice) | `None — No LICENSE file yet` (`TBD`) | Distribution/reuse unresolved until decided |
---
## Section 14 — Current Engineering Decision Summary

*(Counts calculated directly from Sections 4, 5, 6, and 7 of this document.)*

| Metric | Count | Details |
|---|---|---|
| **Total Engineering Decisions (`FG-DEC-001`–`036`)** | **36** | 11 Established Baselines (`Sec 4`) + 20 Proposed/Pending (`Sec 5`) + 5 Additional Open (`Sec 6`, including `FG-DEC-036`) |
| **`APPROVED` Decisions** | **0** | All source documents remain `Draft` / `Provisional` awaiting Gate A & specialist sign-offs |
| **`UNDER REVIEW` Decisions** | **12** | `FG-DEC-001`–`011`, `FG-DEC-034` |
| **`PROPOSED` Decisions** | **4** | `FG-DEC-012`, `FG-DEC-013`, `FG-DEC-025`, `FG-DEC-031` |
| **`OPEN` Decisions** | **14** | `FG-DEC-014`–`021`, `FG-DEC-024`, `FG-DEC-026`, `FG-DEC-027`, `FG-DEC-032`, `FG-DEC-033`, `FG-DEC-036` |
| **`DEFERRED` Decisions** | **1** | `FG-DEC-030` (Post-start operator change handling) |
| **`BLOCKED` Decisions** | **5** | `FG-DEC-022`, `FG-DEC-023`, `FG-DEC-028`, `FG-DEC-029`, `FG-DEC-035` |
| **Critical Safety Decisions Awaiting Approval (`FG-SAFE-001`–`010`)** | **10** | `4 UNDER REVIEW`, `5 BLOCKED`, `1 OPEN` (0 approved) |

### Hardware, Power & OEM Blocker Dependency Table (`HIGH-003` & `FG-DEC-024` Reconciliation)

*(Reconciles `docs/audits/FINAL_DOCUMENTATION_AUDIT.md` `HIGH-003`: `FG-DEC-022`, `023`, `028`, `029`, `035` are `BLOCKED` on hardware/OEM schematics and formal approvals for `Env C`/`Env D`, whereas `FG-DEC-024` is `OPEN`—an embedded power-management design decision blocking `Env B` Raspberry Pi deployment `PH-15` / `Gate F` and power-management validation, not an OEM vehicle-wiring blocker.)*

| Decision ID | Subject | Current Status | Blocking Phase | Required Evidence | Responsible Authority |
|---|---|---|---|---|---|
| `FG-DEC-022` | Approved controller architecture & independent expiry timer | `BLOCKED` | `PH-16` (`Gate G`, `Env C` Bench & `Env D` Vehicle) | Controller hardware spec, electrical isolation schematic, independent TTL bench proof (`TEST-SAFE-002`) | Qualified Electrical Engineer + Industrial Safety Authority |
| `FG-DEC-023` | Isolated `forklift_running` signal sensing & debouncing | `BLOCKED` | `PH-16` (`Gate G`, `Env C` Bench & `Env D` Vehicle) | OEM vehicle-status interface schematic, isolation proof, HIL debounce/loss test (`TEST-SAFE-003`, `TEST-SAFE-004`) | OEM + Qualified Electrical Engineer + Industrial Safety Authority |
| `FG-DEC-024` | Power-mgmt hardware, backup battery sizing, weekend drain & auto-restart | `OPEN` | `PH-15` (`Gate F`, `Env B` RPi Deployment & Power-Mgmt Validation; also `PH-16` bench recovery) | Battery/charger BOM, safe-shutdown threshold, weekend-drain & auto-restart bench test (`TEST-FAULT-012`, `TEST-SAFE-012`) | Embedded Systems Engineer (`Agent 4`) + Qualified Electrical Engineer |
| `FG-DEC-028` | Parallel-only supervisor emergency override key switch & log SOP | `BLOCKED` | `PH-16` / `PH-17` (`Gate G` / `Gate H`, `Env C` Bench & `Env D` Vehicle) | Parallel-only wiring schematic preserving OEM interlocks + paper/electronic key-custody SOP (`TEST-SAFE-011`, `TEST-ACC-020`) | OEM + Industrial Safety Authority |
| `FG-DEC-029` | Electric forklift compatibility (no conventional starter motor) | `BLOCKED` | `PH-17` (`Gate H`, `Env D` Vehicle Integration & Controlled Vehicle Validation) | OEM electric-traction/control interlock study & vehicle-specific authorization architecture | Forklift OEM + Qualified Electrical Engineer + Industrial Safety Authority |
| `FG-DEC-035` | Formal hardware, electrical, OEM & safety approvals for Env D | `BLOCKED` | `PH-17` (`Gate H`, `Env D` Vehicle Integration & Controlled Vehicle Validation) | Signed Gate H dossier (OEM written approval, electrical sign-off, safety review, test & rollback plans) | Forklift OEM + Industrial Safety Authority + `Agent 0` |

> [!IMPORTANT]
> **Creating this decision register does NOT authorize physical vehicle integration or production deployment.** All implementation remains gated on formal engineering authorization.
