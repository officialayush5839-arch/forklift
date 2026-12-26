# ForkliftGuard — Testing and Validation Strategy

| Field | Value |
|---|---|
| **Title** | ForkliftGuard — Testing and Validation Strategy |
| **Filename** | `TESTING_AND_VALIDATION.md` |
| **Version** | `1.0.5` |
| **Date** | `2026-12-26` |
| **Status** | Frozen Baseline (Env A Software Development — Formal Human Approval Pending for Env B/C/D Hardware & Vehicle Gates) |
| **Project** | ForkliftGuard |
| **Related Documents** | [PRD.md](PRD.md) (v1.2.1); [SYSTEM_ARCHITECTURE.md](SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional); [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (v1.0.4); [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (v1.0.4); [DECISIONS.md](DECISIONS.md) (v1.0.6); [AGENTS.md](../AGENTS.md) (v1.0.5) |
| **Document Purpose** | Define the progressive, evidence-driven testing, verification, and validation strategy across all 19 implementation phases and 4 environments. |
| **Scope** | Software, AI/CV, biometric accuracy, liveness, API/DB/dashboard, cybersecurity, RPi 5 benchmarking, hardware-bench, and readiness for controlled vehicle validation. |
| **Intended Audience** | Software, AI/ML, Embedded/RPi, Industrial Automation, Cybersecurity, QA Engineers, Independent Reviewers, and OEM/Safety Authorities. |
| **Document Ownership** | QA & Test Architecture Lead / Independent Verification Lead |
| **Review Requirements** | Mandatory 7-specialist review + Independent Adversarial Verification before Gate A sign-off. |
| **Approval Status** | **Unapproved — Draft (Does NOT claim formal safety certification or regulatory compliance)** |

### Revision History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `1.0.0` | `2026-12-25` | Test Architecture & Verification Team | Initial complete 25-section Testing and Validation Strategy covering Phases 0–18, `SAFETY-001`–`012`, Gates A–I, and `TEST-*` traceability. |
| `1.0.1` | `2026-12-26` | QA & Verification Lead | Aligned Section 10 and all safety references to authoritative `AGENTS.md` `SAFETY-001`–`SAFETY-015` (with planned `test_safety_001_*`–`015_*` test mapping); replaced `DEC-*` with canonical `FG-DEC-*`; replaced `file:///` links; added SQLite `PRAGMA synchronous=FULL;` validation. |
| `1.0.2` | `2026-12-26` | QA & Verification Lead | Post-audit corrections (`HIGH-002`, `LOW-001`): added 6-tier verification vs. execution status table, explicit phase-mandatory test execution rules, and canonical `TEST-*` ID migration mapping table. |
| `1.0.3` | `2026-12-26` | QA & Verification Lead | Added explicit 1-to-1 Canonical Test ID Specification Index in Section 18 (`TEST-UNIT-AUTH-01`, `TEST-SEC-001`–`012`, `TEST-FAULT-001`–`013`, `TEST-ACC-001`–`022`) so all cross-document references resolve directly; synchronized Document Control source versions. |
| `1.0.4` | `2026-12-26` | Principal Integrator (`Agent 0`) | Added explicit definitions for referenced AI, liveness, hardware, recovery, and performance IDs and corrected the camera unit-test ID. |
| `1.0.5` | `2026-12-26` | Principal Integrator (`Agent 0`) | Resolved undocumented phase test IDs, defined FSM cases 001–011, normalized integration IDs, distinguished report artifacts from test IDs, and completed direct traceability for `FR-007`, `012`, `018`, `019`, `024`–`026`, and `029`. |

---

## Section 1 — Executive Overview

ForkliftGuard is a biometric operator authentication and start-permission system interfacing with industrial material-handling equipment. Ordinary software unit/integration testing alone is insufficient because:
1. **Software correctness** (code executes without crashing) does not prove **biometric performance** (acceptable FAR/FRR and spoof resistance under warehouse lighting/PPE).
2. **Biometric accuracy** on a laptop webcam does not prove **embedded reliability** on Raspberry Pi 5 ARM64 under thermal, storage, and backup-power constraints.
3. **Cybersecurity** (protecting templates, RBAC, and `vehicle_prod` API disablement) is distinct from **industrial functional safety** (fail-closed new starts, independent controller expiry, parallel-only override, and never stopping an already-running forklift).

Accordingly, validation is **progressive and evidence-driven**: passing laptop tests (`Environment A`) does **not** authorize Raspberry Pi deployment (`Environment B`); passing RPi/bench tests (`Environment C`) does **not** authorize vehicle integration (`Environment D`), which requires separate OEM, electrical, and industrial safety approvals.

---

## Section 2 — Testing Objectives

| # | Objective | What Must Be Demonstrated | Evidence Retained |
|---|---|---|---|
| 1 | **Functional correctness** | All 11 modules (`MOD-CAM`–`MOD-SESS`, `MOD-HAL`, `MOD-PWR`) meet Tech Spec contracts | `pytest` reports, coverage logs |
| 2 | **Face detection reliability** | Accurate 0/1/multi-face & 5-pt landmark detection across conditions | Detection benchmark & confusion logs |
| 3 | **Face tracking continuity** | Continuous `track_id` in session; track swap/loss invalidates evidence & restarts | `TEST-AI-*` track-swap/loss logs |
| 4 | **Face image quality** | Blurry, dark, overexposed, undersized, occluded, extreme-pose frames rejected | Quality gate rejection logs |
| 5 | **Face recognition performance** | Matches active operators across full gallery; rejects unknown & ambiguous | FAR/FRR/GAR/ROC/EER calibration report |
| 6 | **Liveness & PAD** | Rejects print, phone, tablet, video replay on **same `track_id` & frames** | APCER/BPCER spoof test report |
| 7 | **Operator enrollment** | Unbounded enrollment, permanent non-reusable IDs, duplicate check, template purge | Enrollment & DB audit logs |
| 8 | **Auth session management** | Unique `session_id`, max wait timeout, single-use binding, no replay | Session lifecycle test logs |
| 9 | **Auth state-machine correctness** | 11 states (`IDLE`–`EXPIRED`); timeouts -> `DENIED`; unused auth -> `EXPIRED` | FSM transition matrix report |
| 10 | **Controller comm & expiry** | Start-permission only; controller independently enforces TTL without RPi | Bench controller & `FT` logs |
| 11 | **Running-state detection** | `forklift_running` 5-state model blocks re-auth while `RUNNING`; `UNKNOWN` fails closed | `TEST-HW-*` & `TEST-SAFE-*` logs |
| 12 | **Database integrity** | SQLite WAL ACID transactions, `PRAGMA integrity_check`, backup/restore | DB corruption & power-cut logs |
| 13 | **API security** | RBAC, schema validation, `POST /api/authentication/start` disabled in `vehicle_prod` | `TEST-SEC-*` API & exposure logs |
| 14 | **Dashboard correctness** | Operational Overview, Operator Mgmt, Auth History, Diagnostics without bypass | UI/API integration test logs |
| 15 | **Offline operation** | 100% autonomous boot, inference, DB, logging, and restart with zero network | Air-gapped execution logs |
| 16 | **Raspberry Pi performance** | Measured avg/P95 latency, CPU, RAM, SoC temp, thermal throttling on RPi 5 | `TEST-PERF-*` hardware benchmark |
| 17 | **Power failure & recovery** | Low-batt warning, graceful shutdown, hardware auto-restart, zero stale auth | `TEST-REC-*` power-cycle logs |
| 18 | **Audit logging** | Every auth, denial, fault, override, and admin action logged with versions | SQLite `authentication_events`/`system_events` |
| 19 | **Privacy & biometric protection** | Consent recorded, no raw image retention, template protection, zero Git PII | Privacy & repo audit report |
| 20 | **Industrial safety invariants** | All 15 `SAFETY-001`–`015` invariants verified across software, bench, and vehicle | Signed safety verification matrix |

---

## Section 3 — Validation Environments

### Environment A — Laptop Development
- **Includes:** Laptop OS, Python 3.10+, webcam, YuNet/SFace/Liveness candidates, `MOD-TRK`, SQLite, FastAPI (`POST /api/authentication/start` enabled), Streamlit, Software Ignition Simulator (`SimulatorAdapter`), mock controller/running-state interfaces.
- **Testable:** Unit, integration, FSM, API, DB, dashboard, initial AI/liveness evaluation, and software fault-injection.
- **Not Testable:** RPi 5 ARM64 latency/thermals, physical electrical isolation, hardware controller expiry, backup battery auto-restart, vehicle OEM interlocks. **Laptop simulation CANNOT establish physical hardware safety.**

### Environment B — Raspberry Pi 5
- **Includes:** RPi 5 (ARM64), target CSI/USB camera, local inference runtime (OpenCV DNN vs. ONNX Runtime), local SQLite on industrial storage, `vehicle_prod`/`bench_test` config, `systemd` service/watchdog, HAL, isolated controller & `forklift_running` interfaces, backup battery + auto-restart power management.
- **Additional Tests Required:** ARM64 native compatibility, cold-boot-to-`IDLE` timing, sustained thermal throttling, `systemd` crash restart, power-cut WAL recovery, and air-gapped offline operation.

### Environment C — Hardware Bench
- **Includes:** Professionally reviewed hardware interface, approved isolated bench controller, simulated start-request & `forklift_running` inputs, electrical isolation validation, power-loss/auto-restart testing, independent controller expiry, parallel supervisor override bench test. **No real forklift is involved.**

### Environment D — Controlled Vehicle Validation
- **Permitted ONLY after documented approvals:** Written OEM approval, qualified electrical engineering review, industrial safety review, approved test procedure, controlled test area, emergency response procedure, test supervision, and formal `GO` authorization (`Gate H`). Never automatically approved by earlier passes.

---

## Section 4 — Testing Levels

- **4.1 Static Analysis & Code Quality:** Type checking (`mypy`/`pyright`), linting (`ruff`), formatting, dependency vulnerability scan (`pip-audit`), secret detection, Pydantic startup config validation, code review, and static checks preventing dangerous direct-GPIO/hardware patterns.
- **4.2 Unit Testing (`TEST-UNIT-*`):** Isolated tests for frame validation, detection handling, `MOD-TRK` tracking, quality scoring, 5-pt alignment, embedding/cosine similarity/thresholding, liveness decisioning, enrollment/permanent IDs, `Inactive` status checks, FSM transitions, expiry, repositories, and audit-event generation.
- **4.3 Integration Testing (`TEST-INT-*`):** Camera-to-vision, detection-to-tracking, tracking-to-recognition, tracking-to-liveness (same `track_id`/frames), recognition/liveness-to-auth, auth-to-controller, `forklift_running`-to-auth, API-to-services, services-to-DB, dashboard-to-API.
- **4.4 System Testing (`TEST-SYS-*`):** Complete end-to-end workflows (authorized, unknown, inactive, spoof, quality, multi-face, camera/controller fault, expiry, override).
- **4.5 Regression Testing:** Automated suite re-run on every PR/phase, including mandatory safety invariant checks.
- **4.6 Security Testing (`TEST-SEC-*`):** Auth bypass, API abuse, `vehicle_prod` API exposure, DB tampering, template protection, replay, spoofing, unauthorized controller commands.
- **4.7 Performance Testing (`TEST-PERF-*`):** Latency (avg/P50/P95/P99), throughput, RAM, CPU, thermal behavior, sustained stability.
- **4.8 Reliability & Recovery Testing (`TEST-REC-*`):** Process crash, camera disconnect, DB unavailable/corrupt, controller comm loss, power interruption, auto-restart recovery.
- **4.9 Hardware-in-the-Loop Testing (`TEST-HW-*`):** Bench equipment with isolated simulated `forklift_running` and start-request signals.
- **4.10 Acceptance Testing (`TEST-ACC-*`):** Formal gate criteria for Laptop (Gate E), RPi (Gate F), Bench (Gate G), and Vehicle (Gate I).

---

## Section 5 — Requirements Traceability Matrix

*(Traceability IDs `REQ-*` map source requirements from `PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, and `IMPLEMENTATION_PLAN.md` to `TEST-*` identifiers.)*

| Requirement ID | Requirement | Source Document | Component | Test ID | Test Level | Expected Result | Evidence Required | Status |
|---|---|---|---|---|---|---|---|---|
| `REQ-FUNC-001` | Camera init, capture, disconnect detection (`FR-001`, `FR-002`) | PRD / TechSpec `5.1` | `MOD-CAM` | `TEST-UNIT-CAM-01`, `TEST-REC-001` | Unit, Recovery | Frames timestamped; disconnect -> `ERROR` | Unit & unplug logs | `Not Run` |
| `REQ-AI-001` | Face detection & 5-pt landmarks (`FR-003`) | PRD / TechSpec `5.2` | `MOD-DET` | `TEST-AI-001` | Unit, AI | Accurate 0/1/multi-face & landmarks | Detection benchmark | `Not Run` |
| `REQ-AI-002` | Continuous `track_id` & same-track/frame binding (`FR-024`) | Arch `6.3` / TechSpec `5.3` | `MOD-TRK`, `MOD-LIV` | `TEST-AI-002`, `TEST-INT-003` | Unit, Integration | Track swap/loss invalidates evidence | Track-swap test log | `Not Run` |
| `REQ-AI-003` | Quality gate after tracking, before alignment (`FR-004`) | PRD / TechSpec `5.4` | `MOD-QUA` | `TEST-AI-003` | Unit, AI | Poor frames rejected before recognition | Quality rejection log | `Not Run` |
| `REQ-AI-004` | All-enrolled recognition, margin, `Inactive` check (`FR-006`, `FR-007`, `FR-008`, `FR-024`) | PRD / TechSpec `5.6`, `5.9` | `MOD-REC`, `MOD-REPO` | `TEST-AI-004`, `TEST-SEC-005` | Unit, AI, Security | Active matched; unknown/inactive denied | FAR/FRR & `TEST-ACC-003` log | `Not Run` |
| `REQ-AI-005` | Dedicated anti-spoofing on same track/frames (`FR-009`) | PRD / TechSpec `5.7` | `MOD-LIV` | `TEST-LIVE-001`–`008` | AI, Security | Print/phone/video spoofs rejected | APCER/BPCER report | `Not Run` |
| `REQ-FUNC-002` | Unbounded enrollment & permanent non-reusable IDs (`FR-005`, `FR-015`) | PRD / TechSpec `5.8` | `MOD-ENR`, `MOD-REPO` | `TEST-UNIT-ENR-01`, `TEST-INT-002` | Unit, Integration | IDs never reused; templates purged on delete | DB audit log | `Not Run` |
| `REQ-HW-004` | Software Ignition Simulator (`FR-012`) | PRD / Arch `16` / TechSpec `6.1` | `MOD-HAL`, `SimulatorAdapter` | `TEST-INT-007`, `TEST-ACC-001`–`022` | Integration, Acceptance | Virtual start requests and interlock states behave deterministically without physical hardware | Simulator integration and acceptance logs | `Not Run` |
| `REQ-AUTH-001` | 11-state deterministic FSM (`DENIED` vs `EXPIRED`) (`FR-010`, `FR-011`, `FR-019`, `FR-023`) | PRD / Arch `8` / TechSpec `5.10` | `MOD-AUTH`, `MOD-SESS` | `TEST-AUTH-001`–`011` | Unit, System | Deterministic transitions; fail-closed | FSM matrix report | `Not Run` |
| `REQ-HW-001` | Start-permission-only controller & independent expiry (`FR-013`, `FR-026`, `SAFETY-001/002`) | Arch `12.4` / TechSpec `6.2` | `MOD-HAL`, Controller | `TEST-HW-001`–`005`, `TEST-SAFE-001/002` | HIL, Safety | Controller expires TTL without RPi | Bench timer log | `Not Run` |
| `REQ-HW-002` | Isolated `forklift_running` 5-state model (`FR-025`, `SAFETY-003/004`) | Arch `8.1` / TechSpec `6.3` | `MOD-HAL`, `MOD-AUTH` | `TEST-HW-006`, `TEST-SAFE-003/004` | HIL, Safety | Blocks auth when `RUNNING` or `UNKNOWN` | Running-state log | `Not Run` |
| `REQ-HW-003` | Power mgmt safe shutdown & auto-restart (`FR-022`, `FR-028`, `SAFETY-012`) | PRD / TechSpec `7` | `MOD-PWR` | `TEST-REC-008`, `TEST-SAFE-012` | Recovery, HIL | Auto-restarts on stable power; no stale auth | Power-cycle log | `Not Run` |
| `REQ-SEC-001` | Disable `POST /api/authentication/start` in `vehicle_prod` (`FR-029`, `SAFETY-010`) | Arch `11.1` / TechSpec `8` | `API` | `TEST-SEC-012` | Security, Integration | Route returns `404`/`405` in `vehicle_prod` | API exposure report | `Not Run` |
| `REQ-SEC-002` | Admin RBAC, SQLite protection, audit logging (`FR-014`, `FR-016`, `FR-017`, `FR-018`) | PRD / TechSpec `9`, `13` | `API`, `MOD-REPO`, `MOD-MON` | `TEST-SEC-004`, `TEST-INT-006` | Security, Integration | Unauthorized blocked; WAL & logs intact | Security test log | `Not Run` |
| `REQ-SAFE-001` | Parallel-only supervisor override & OEM interlocks (`FR-021`, `FR-027`, `SAFETY-008`, `SAFETY-011`) | PRD / Arch `12.4` / TechSpec `6.5` | `MOD-HAL`, Override | `TEST-SAFE-008`, `TEST-SAFE-011` | HIL, Vehicle | Skips face only; OEM safety intact | Schematic & bench log | `Not Run` |
| `REQ-OPS-001` | Offline RPi 5 operation & benchmarking (`FR-020`, `NFR-001`–`016`) | PRD / Plan `PH-14/15` | Full System | `TEST-PERF-001`, `TEST-SYS-010` | Perf, System | Air-gapped boot, inference, recovery pass | RPi benchmark report | `Not Run` |

---

## Section 6 — Phase-by-Phase Testing Strategy

> **Approval Authority Note:** “Approval Authority” labels in phase descriptions identify the project roles responsible for coordinating or reviewing a gate. Agent labels are not human identities and do not authorize an AI agent to approve. A gate decision requires named, authorized human approval recorded with evidence.

### Phase 0 — Requirements Freeze and Engineering Readiness
1. **Phase Name:** Requirements Freeze and Engineering Readiness (`PH-00`)
2. **Validation Objective:** Verify requirements consistency, unresolved decisions, safety constraints, and test readiness before coding.
3. **Components Under Test:** `PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`.
4. **Unit Tests:** N/A (documentation inspection).
5. **Integration Tests:** Cross-document traceability audit (`OBJ-*`/`FR-*`/`NFR-*` -> `MOD-*` -> `TEST-*`).
6. **Negative Tests:** Check for silent assumptions, hardcoded thresholds, or contradictory safety rules.
7. **Failure & Recovery Tests:** Verify fallback/blocking rules for unresolved `FG-DEC-012`–`FG-DEC-035`.
8. **Security & Safety Tests:** Verify all 15 `SAFETY-001`–`015` invariants and biometric privacy rules are baselined.
9. **Expected Results:** Zero untracked contradictions; all `TBD` items logged.
10. **Required Evidence:** Signed Gate A checklist, contradiction log, decision register.
11. **Entry Criteria:** Draft source documents available.
12. **Exit Criteria:** Gate A `GO` sign-off.
13. **Blocking Conditions:** Unresolved contradiction blocking prototype start; missing safety invariant.
14. **Approval Authority:** Agent 0 + Independent Adversarial Reviewer.

### Phase 1 — Repository and Development Environment Setup
1. **Phase Name:** Repository and Development Environment Setup (`PH-01`)
2. **Validation Objective:** Verify reproducible laptop environment, pinned dependencies, `.gitignore`, and test runner.
3. **Components Under Test:** Python venv, `requirements.txt`, `pytest`, `.gitignore`, lint/type tools.
4. **Unit Tests:** `TEST-UNIT-ENV-01` (core imports, `pytest` discovery).
5. **Integration Tests:** Clean-machine venv reproducibility check.
6. **Negative Tests:** Attempt to stage dummy `.db`, `.env`, or image file -> blocked by `.gitignore`.
7. **Failure & Recovery Tests:** Missing dependency lock detection.
8. **Security & Safety Tests:** Secret-scan & PII-exclusion check.
9. **Expected Results:** Clean setup passes lint, type-check, and smoke tests.
10. **Required Evidence:** `pytest` output, `pip-audit` log, `.gitignore` verification.
11. **Entry Criteria:** Gate A `GO`.
12. **Exit Criteria:** Reproducible laptop setup verified.
13. **Blocking Conditions:** Unpinned deps, failing `pytest`, missing `.gitignore` rules.
14. **Approval Authority:** Agent 0 + Agent 7.

### Phase 2 — Core Application Foundation
1. **Phase Name:** Core Application Foundation (`PH-02`)
2. **Validation Objective:** Verify app entrypoint, Pydantic config validation, structured logging, `/api/health`, and module boundaries.
3. **Components Under Test:** `app/main.py`, `app/config.py`, `MOD-MON`, health router.
4. **Unit Tests:** `TEST-UNIT-CFG-01`, `TEST-UNIT-LOG-01` (secret/biometric redaction).
5. **Integration Tests:** `TEST-INT-010` (startup + `GET /api/health` -> `200`).
6. **Negative Tests:** Invalid config / `vehicle_prod` with dev flags -> startup rejected.
7. **Failure & Recovery Tests:** Graceful startup failure on missing config.
8. **Security & Safety Tests:** Verify logs redact passwords/tokens/embeddings; no circular imports.
9. **Expected Results:** App starts cleanly, rejects bad config, logs safely.
10. **Required Evidence:** Startup logs, redaction test output, `/api/health` response.
11. **Entry Criteria:** `PH-01` complete.
12. **Exit Criteria:** Base app health-check verified.
13. **Blocking Conditions:** Unredacted secrets in logs; config bypass in `vehicle_prod`.
14. **Approval Authority:** Agent 0 + Independent Adversarial Reviewer.

### Phase 3 — Camera Management and Frame Acquisition
1. **Phase Name:** Camera Management and Frame Acquisition (`PH-03`)
2. **Validation Objective:** Verify reliable webcam capture, timestamping, stale/corrupt frame handling, and disconnect recovery.
3. **Components Under Test:** `MOD-CAM`.
4. **Unit Tests:** `TEST-UNIT-CAM-01` (mock valid, empty, stale, corrupt frames).
5. **Integration Tests:** `TEST-INT-011` (repeated live webcam acquisition on Laptop).
6. **Negative Tests:** Invalid camera index, frozen frame stream.
7. **Failure & Recovery Tests:** `TEST-REC-001` (physical/simulated USB disconnect -> `CAM_002` -> `ERROR` -> reconnect).
8. **Security & Safety Tests:** Frames kept in volatile memory only; disconnect blocks new starts.
9. **Expected Results:** Stable frames delivered; disconnects detected within `TBD — requires engineering approval`.
10. **Required Evidence:** Camera soak log, disconnect/reconnect test log.
11. **Entry Criteria:** `PH-02` complete.
12. **Exit Criteria:** Gate B `GO` (no AI models required).
13. **Blocking Conditions:** Missed disconnect, memory leak, unhandled capture crash.
14. **Approval Authority:** Agent 0 + Independent Adversarial Reviewer (Gate B).

### Phase 4 — Face Detection and Face Tracking
1. **Phase Name:** Face Detection and Face Tracking (`PH-04`)
2. **Validation Objective:** Verify YuNet detection, 5-pt landmarks, continuous `track_id`, and track-loss/swap invalidation.
3. **Components Under Test:** `MOD-DET`, `MOD-TRK`.
4. **Unit Tests:** `TEST-UNIT-DET-01`, `TEST-UNIT-TRK-01` (0/1/2 faces, IoU association, track loss/swap).
5. **Integration Tests:** `TEST-INT-012` (live webcam tracking continuity & session binding).
6. **Negative Tests:** 0 faces (`DET_001`), >=2 faces (`DET_002`/`TRK_003`), face swap (`TRK_002`).
7. **Failure & Recovery Tests:** Corrupt/missing detector model (`DET_003`), camera drop during track.
8. **Security & Safety Tests:** SHA-256 model check; track change/loss invalidates prior evidence and restarts.
9. **Expected Results:** Pipeline order `Detection -> Tracking` enforced; track swaps never carry over evidence.
10. **Required Evidence:** Detection & tracking test logs, SHA-256 verification log.
11. **Entry Criteria:** Gate B `GO`.
12. **Exit Criteria:** Reliable single-face tracking & swap invalidation proven.
13. **Blocking Conditions:** Quality running before detection; track swap not invalidating evidence.
14. **Approval Authority:** Agent 1 + Independent Adversarial Reviewer.

### Phase 5 — Frame Quality Assessment and Face Preprocessing
1. **Phase Name:** Frame Quality Assessment and Face Preprocessing (`PH-05`)
2. **Validation Objective:** Verify poor-quality frames are rejected after tracking and valid faces are consistently aligned.
3. **Components Under Test:** `MOD-QUA`, `MOD-ALN`.
4. **Unit Tests:** `TEST-UNIT-QUA-01`, `TEST-UNIT-ALN-01`.
5. **Integration Tests:** `TEST-INT-013` (`Detection -> Tracking -> Quality -> Alignment`).
6. **Negative Tests:** Blur, dark, overexposed, small bbox, extreme pose, partial occlusion.
7. **Failure & Recovery Tests:** Degenerate landmarks (`ALN_001`) -> frame discarded cleanly.
8. **Security & Safety Tests:** Poor frames never reach recognition/liveness; `preprocessing_version` tagged.
9. **Expected Results:** Deterministic 112x112 crops for valid frames; 100% rejection of synthetic bad frames.
10. **Required Evidence:** Quality filter test report, alignment determinism diff.
11. **Entry Criteria:** `PH-04` complete.
12. **Exit Criteria:** Quality gate & preprocessing parity verified.
13. **Blocking Conditions:** Quality gate bypassed; enrollment/auth alignment mismatch.
14. **Approval Authority:** Agent 1 + Agent 2.

### Phase 6 — Operator Enrollment and Biometric Database
1. **Phase Name:** Operator Enrollment and Biometric Database (`PH-06`)
2. **Validation Objective:** Verify unbounded enrollment, permanent non-reusable IDs, duplicate checks, SQLite WAL, and template deletion.
3. **Components Under Test:** `MOD-ENR`, `MOD-REPO`, SQLite schema.
4. **Unit Tests:** `TEST-UNIT-ENR-01`, `TEST-UNIT-REPO-01`, `TEST-UNIT-DB-01`.
5. **Integration Tests:** `TEST-INT-002` (enrollment-to-preprocessing consistency), `TEST-INT-006` (DB transactions).
6. **Negative Tests:** Missing consent (`ENR_004`), poor samples (`ENR_003`), duplicate identity (`ENR_002`).
7. **Failure & Recovery Tests:** DB locked/corrupted (`DB_001`, `DB_002`), transaction rollback.
8. **Security & Safety Tests:** Consent enforced, templates protected, raw images discarded, `operator_id` never reused after removal.
9. **Expected Results:** Unbounded operators enrolled/managed; `face_templates` purged on delete.
10. **Required Evidence:** SQLite schema audit, lifecycle & non-reuse test logs.
11. **Entry Criteria:** `PH-02`, `PH-05` complete.
12. **Exit Criteria:** Enrollment & persistence lifecycle verified.
13. **Blocking Conditions:** Fixed 4-operator cap; reused `operator_id`; raw images retained by default.
14. **Approval Authority:** Agent 2 + Agent 5 + Independent Adversarial Reviewer.

### Phase 7 — Face Recognition and Identity Matching
1. **Phase Name:** Face Recognition and Identity Matching (`PH-07`)
2. **Validation Objective:** Verify SFace embedding extraction, all-enrolled matching, margin rejection, `Inactive` denial, and threshold calibration.
3. **Components Under Test:** `MOD-REC`, `MOD-REPO` matching.
4. **Unit Tests:** `TEST-UNIT-REC-01` (L2 norm, cosine similarity, $S_1 - S_2$ margin).
5. **Integration Tests:** `TEST-AI-004` (genuine, unknown, similar-looking, inactive, multi-template, max-operator-count `TEST-ACC-022`).
6. **Negative Tests:** Unknown (`REC_001`), ambiguous (`REC_002`), `Inactive` (`AUT_001`), empty DB, version mismatch (`REC_004`).
7. **Failure & Recovery Tests:** Model missing/corrupt (`REC_003`) -> `ERROR`.
8. **Security & Safety Tests:** Inactive operators never authorized; thresholds calibrated on extended impostor set (not 4 people alone).
9. **Expected Results:** Separate FAR, FRR, GAR, ROC/EER, and latency reported (`TBD — requires engineering approval` targets).
10. **Required Evidence:** Calibration report, `TEST-AI-004` & `TEST-ACC-003` logs.
11. **Entry Criteria:** `PH-05`, `PH-06` complete.
12. **Exit Criteria:** Reproducible identity evidence & calibration report complete.
13. **Blocking Conditions:** Filtering out `Inactive` before matching; hardcoded uncalibrated threshold claimed as production-ready.
14. **Approval Authority:** Agent 2 + Agent 7 + Independent Adversarial Reviewer.

### Phase 8 — Liveness and Presentation-Attack Detection
1. **Phase Name:** Liveness and Presentation-Attack Detection (`PH-08`)
2. **Validation Objective:** Verify dedicated anti-spoofing rejects presentation attacks and binds strictly to the **same `track_id` and frames** as recognition.
3. **Components Under Test:** `MOD-LIV`.
4. **Unit Tests:** `TEST-UNIT-LIV-01` (track/session mismatch `LIV_003`, insufficient frames `LIV_002`).
5. **Integration Tests:** `TEST-INT-003` (same-`track_id`/same-frame binding with `MOD-REC`).
6. **Negative Tests:** `TEST-LIVE-001`–`008` (print, phone, tablet, video replay, track swap during liveness).
7. **Failure & Recovery Tests:** Liveness model fault/timeout (`LIV_004`) -> fail-closed.
8. **Security & Safety Tests:** No blink-only detector; mismatching track/session rejected.
9. **Expected Results:** APCER/BPCER measured (`TBD — requires engineering approval`); zero cross-track acceptance.
10. **Required Evidence:** Spoof attack-test report, `TEST-INT-003` logs.
11. **Entry Criteria:** `PH-04`, `PH-05` complete.
12. **Exit Criteria:** **Gate C `GO`** (completes `PH-04`–`PH-08`).
13. **Blocking Conditions:** Blink-only liveness; mismatched track/frame acceptance.
14. **Approval Authority:** Agent 3 + Independent Adversarial Reviewer (Gate C).

### Phase 9 — Authentication Session and Deterministic Authorization Engine
1. **Phase Name:** Authentication Session and Deterministic Authorization Engine (`PH-09`)
2. **Validation Objective:** Verify 11-state FSM, 13 mandatory conditions, `DENIED` vs. `EXPIRED` semantics, and race-condition immunity.
3. **Components Under Test:** `MOD-SESS`, `MOD-AUTH`.
4. **Unit Tests:** `TEST-AUTH-001`–`011`, `TEST-UNIT-SESS-01`.
5. **Integration Tests:** `TEST-INT-014` (evidence aggregation + session lifecycle).
6. **Negative Tests:** Concurrent/duplicate start requests, timeout (`DENIED`), unused TTL (`EXPIRED`), stale session reuse.
7. **Failure & Recovery Tests:** Any module fault -> `ERROR`; `RUNNING` blocks new auth.
8. **Security & Safety Tests:** Deterministic decision only (no LLM); inactive/unknown/spoof always `DENIED`.
9. **Expected Results:** 100% of valid and invalid FSM transition tests pass.
10. **Required Evidence:** FSM state-transition matrix report.
11. **Entry Criteria:** Gate C `GO`.
12. **Exit Criteria:** **Gate D `GO`**.
13. **Blocking Conditions:** Any fail-open transition; `EXPIRED` used for verification timeout.
14. **Approval Authority:** Agent 4 + Independent Adversarial Reviewer (Gate D).

### Phase 10 — Hardware Abstraction and Software Ignition Simulator
1. **Phase Name:** Hardware Abstraction and Software Ignition Simulator (`PH-10`)
2. **Validation Objective:** Verify `MOD-HAL` (`InterlockPort`), `SimulatorAdapter`, independent expiry simulation, and `forklift_running` 5-state behavior.
3. **Components Under Test:** `MOD-HAL`, `SimulatorAdapter`.
4. **Unit Tests:** `TEST-UNIT-HAL-01`, `TEST-UNIT-RUN-01` (debounce, `RUNNING_STATE_UNKNOWN`).
5. **Integration Tests:** `TEST-INT-004`, `TEST-INT-005`, `TEST-INT-007`.
6. **Negative Tests:** Duplicate start, expired token, `RUNNING_STATE_UNKNOWN` start attempt.
7. **Failure & Recovery Tests:** Simulated Pi crash before/after consumption, controller timeout (`CTL_003`).
8. **Security & Safety Tests:** Verify simulator never stops a running forklift; zero physical wiring.
9. **Expected Results:** Full simulated start-permission lifecycle verified.
10. **Required Evidence:** Simulator test suite logs.
11. **Entry Criteria:** Gate D `GO`.
12. **Exit Criteria:** Software simulator & HAL contracts verified.
13. **Blocking Conditions:** Simulator allows duplicate start or stops running forklift.
14. **Approval Authority:** Agent 6 + Agent 7.

### Phase 11 — Database, API and Administrator Dashboard Integration
1. **Phase Name:** Database, API and Administrator Dashboard Integration (`PH-11`)
2. **Validation Objective:** Verify FastAPI endpoints, RBAC, Streamlit dashboard, audit history, and `vehicle_prod` API restriction.
3. **Components Under Test:** `api/`, `dashboard/`, `MOD-REPO`, `MOD-MON`.
4. **Unit Tests:** `TEST-UNIT-API-01` (schemas, router build-profile gating).
5. **Integration Tests:** `TEST-INT-008` (`POST /api/authentication/start` disabled in `vehicle_prod`), dashboard CRUD & log viewing.
6. **Negative Tests:** Unauthenticated admin calls (`401`), malformed payloads (`422`), `POST /api/authentication/start` in `vehicle_prod` (`404`/`405`).
7. **Failure & Recovery Tests:** Backend unreachable banner in UI; DB lock error handling.
8. **Security & Safety Tests:** `TEST-SEC-012` (no env-var bypass for `vehicle_prod` auth-start route).
9. **Expected Results:** Full admin operations work offline without bypassing auth engine.
10. **Required Evidence:** OpenAPI contract test log, `TEST-SEC-012` report.
11. **Entry Criteria:** `PH-06`, `PH-10` complete.
12. **Exit Criteria:** API, DB, and Dashboard integration verified.
13. **Blocking Conditions:** `POST /api/authentication/start` reachable in `vehicle_prod`.
14. **Approval Authority:** Agent 4 + Agent 5 + Independent Adversarial Reviewer.

### Phase 12 — Security, Privacy and Reliability Hardening
1. **Phase Name:** Security, Privacy and Reliability Hardening (`PH-12`)
2. **Validation Objective:** Verify defensive controls, encryption/hashing, fault injection, and biometric privacy compliance.
3. **Components Under Test:** Full laptop application.
4. **Unit Tests:** Security & redaction regression.
5. **Integration Tests:** `TEST-SEC-001`–`012`, `TEST-REC-004`–`005` (DB backup/restore/corruption).
6. **Negative Tests:** Replay, SQL/schema injection, privilege escalation, model tampering.
7. **Failure & Recovery Tests:** DB corruption recovery, process crash recovery.
8. **Security & Safety Tests:** `pip-audit`, secret scan, file permissions, Git PII check.
9. **Expected Results:** Zero open critical security/privacy defects.
10. **Required Evidence:** Security, privacy, and reliability hardening reports.
11. **Entry Criteria:** `PH-11` complete.
12. **Exit Criteria:** Hardening sign-off complete.
13. **Blocking Conditions:** Any critical vulnerability or leaked biometric data.
14. **Approval Authority:** Agent 5 + Independent Adversarial Reviewer.

### Phase 13 — Full Laptop Integration and Acceptance Testing
1. **Phase Name:** Full Laptop Integration and Acceptance Testing (`PH-13`)
2. **Validation Objective:** Prove Environment A (Laptop) passes complete end-to-end acceptance (`TEST-ACC-001`–`TEST-ACC-022` adapted for simulator).
3. **Components Under Test:** Complete Environment A system.
4. **Unit Tests:** Full `TEST-UNIT-*` green.
5. **Integration Tests:** Full `TEST-INT-*` & `TEST-SYS-*` green.
6. **Negative Tests:** Unknown, inactive, spoof, multi-face, poor quality, track swap, expired, duplicate.
7. **Failure & Recovery Tests:** Camera/model/DB/simulator faults + recovery.
8. **Security & Safety Tests:** All applicable `SAFETY-*` invariants verified in simulation.
9. **Expected Results:** 100% Laptop Prototype Acceptance criteria pass. *(Does NOT prove RPi or vehicle safety.)*
10. **Required Evidence:** Laptop Acceptance Report (`Laptop Acceptance Report`).
11. **Entry Criteria:** `PH-12` complete.
12. **Exit Criteria:** **Gate E `GO`**.
13. **Blocking Conditions:** Any failed acceptance test or skipped safety assertion.
14. **Approval Authority:** Agent 7 + Independent Adversarial Reviewer (Gate E).

### Phase 14 — Raspberry Pi 5 Hardware Preparation and Benchmarking
1. **Phase Name:** Raspberry Pi 5 Hardware Preparation and Benchmarking (`PH-14`)
2. **Validation Objective:** Empirically benchmark models, OpenCV DNN vs. ONNX Runtime, CPU, RAM, and thermals on RPi 5.
3. **Components Under Test:** RPi 5, target camera, `MOD-DET`, `MOD-REC`, `MOD-LIV`, SQLite.
4. **Unit Tests:** Native ARM64 `TEST-UNIT-*` pass.
5. **Integration Tests:** `TEST-PERF-001` (30-min sustained inference + DB soak at max operator scale `TBD`).
6. **Negative Tests:** Thermal stress / high-load latency degradation check.
7. **Failure & Recovery Tests:** Camera/runtime error handling on ARM64.
8. **Security & Safety Tests:** Model SHA-256 checks on RPi 5.
9. **Expected Results:** Empirical avg/P95/P99 latency, CPU, RAM, and temp documented (`TBD — requires engineering approval` targets).
10. **Required Evidence:** RPi 5 Hardware Benchmark & Thermal Report.
11. **Entry Criteria:** Gate E `GO`.
12. **Exit Criteria:** Target hardware & runtime benchmark approved.
13. **Blocking Conditions:** Unacceptable thermal throttling, OOM, or latency exceeding `TBD` limit.
14. **Approval Authority:** Agent 6 + Agent 7 + Independent Adversarial Reviewer.

### Phase 15 — Raspberry Pi Application Deployment and Recovery
1. **Phase Name:** Raspberry Pi Application Deployment and Recovery (`PH-15`)
2. **Validation Objective:** Verify offline `systemd` operation, power-management safe shutdown, hardware auto-restart, and zero stale auth reuse.
3. **Components Under Test:** `systemd` service, `MOD-PWR`, power-mgmt hardware, SQLite, `vehicle_prod` config.
4. **Unit Tests:** `TEST-UNIT-PWR-01`.
5. **Integration Tests:** `TEST-INT-009`, `TEST-SYS-010` (air-gapped offline boot & auth).
6. **Negative Tests:** Verify `POST /api/authentication/start` is disabled (`404`/`405`) on RPi `vehicle_prod`.
7. **Failure & Recovery Tests:** `TEST-REC-006`–`008` (`kill -9` watchdog, abrupt power cut WAL recovery, low-batt safe shutdown + **hardware auto-restart** + zero stale auth reuse).
8. **Security & Safety Tests:** `SAFETY-010`, `SAFETY-012`, air-gapped offline verification.
9. **Expected Results:** Clean autonomous boot, recovery, and fresh-session enforcement.
10. **Required Evidence:** Power-recovery & cold-boot test logs.
11. **Entry Criteria:** `PH-14` complete.
12. **Exit Criteria:** **Gate F `GO`**.
13. **Blocking Conditions:** Auto-restart depends on crashed app; stale auth survives reboot; DB corruption.
14. **Approval Authority:** Agent 6 + Independent Adversarial Reviewer (Gate F).

### Phase 16 — Approved Hardware-Bench Integration
1. **Phase Name:** Approved Hardware-Bench Integration (`PH-16`)
2. **Validation Objective:** Validate electrical isolation, approved bench controller, independent expiry, `forklift_running`, and parallel override (`Environment C`).
3. **Components Under Test:** `MOD-HAL`, isolated bench controller, `forklift_running` bench signal, parallel override key switch, power-mgmt hardware.
4. **Unit Tests:** `TEST-UNIT-HAL-01`, `TEST-UNIT-RUN-01` (hardware driver).
5. **Integration Tests:** `TEST-HW-001`–`006` (start request, ack, single-use consumption, `forklift_running` transitions).
6. **Negative Tests:** Duplicate/stale command rejection, `RUNNING_STATE_UNKNOWN` blocks new start.
7. **Failure & Recovery Tests:** Pi crash before consumption (controller still expires TTL), Pi crash after consumption (`RUNNING` uninterrupted), controller comm loss & restart, power failure.
8. **Security & Safety Tests:** `SAFETY-001`–`009`, `SAFETY-011`, `SAFETY-012`, parallel override bench check (`TEST-ACC-020`), electrical isolation verification.
9. **Expected Results:** 100% of approved bench test cases pass; zero running-state interruptions.
10. **Required Evidence:** Hardware-Bench Validation Report (`Hardware-Bench Validation Report`).
11. **Entry Criteria:** Gate F `GO` + qualified electrical engineering review.
12. **Exit Criteria:** **Gate G `GO`**.
13. **Blocking Conditions:** Controller relies on Pi for expiry; running state interrupted; unsafe GPIO wiring.
14. **Approval Authority:** Agent 6 + Industrial/Electrical Engineer + Independent Adversarial Reviewer (Gate G).

### Phase 17 — Controlled Vehicle Integration Readiness
1. **Phase Name:** Controlled Vehicle Integration Readiness (`PH-17`)
2. **Validation Objective:** Obtain all formal OEM, electrical, functional-safety, cyber, and procedural approvals before touching a vehicle.
3. **Components Under Test:** Integration package, schematics, hazard analysis, electric vs. IC forklift assessment, rollback plan.
4. **Unit / Integration / Failure Tests:** N/A (Governance & approval gate; bench evidence from `PH-16` audited).
5. **Negative Tests:** Verify rollback/removal procedure restores OEM baseline cleanly.
6. **Security & Safety Tests:** Audit OEM interlock preservation, parallel-only override, zero direct GPIO, `vehicle_prod` API restriction.
7. **Expected Results:** Complete signed approval dossier.
8. **Required Evidence:** Written OEM approval, Electrical Engineering sign-off, Safety sign-off, Approved Vehicle Test Plan, Approved Rollback Plan.
9. **Entry Criteria:** Gate G `GO`.
10. **Exit Criteria:** **Gate H `GO`**. *(If approvals unavailable, project remains at Environment C.)*
11. **Blocking Conditions:** Missing OEM/safety/electrical approval; unresolved `FG-DEC-029` (electric forklift).
12. **Approval Authority:** OEM + Qualified Electrical Engineer + Industrial Safety Authority + Agent 0 (Gate H).

### Phase 18 — Controlled Vehicle Validation and Final Handover
1. **Phase Name:** Controlled Vehicle Validation and Final Handover (`PH-18`)
2. **Validation Objective:** Execute approved controlled vehicle validation (`Environment D`) and complete operational handover.
3. **Components Under Test:** Complete integrated forklift system (`vehicle_prod`).
4. **Unit Tests:** Full regression archive.
5. **Integration / System Tests:** `Vehicle Validation Report` (normal start, unknown/inactive/liveness denial, `forklift_running`, independent expiry, parallel override under approved procedure).
6. **Negative Tests:** Unauthorized/spoofed/inactive start attempts on vehicle.
7. **Failure & Recovery Tests:** Comm loss, post-start failure non-interruption, power-mgmt auto-restart under approved test plan.
8. **Security & Safety Tests:** Verify all `SAFETY-001`–`015` invariants and OEM interlock preservation on the target forklift.
9. **Expected Results:** All controlled vehicle test procedures pass with zero critical defects.
10. **Required Evidence:** Signed Vehicle Validation Report, Maintenance & Recovery Runbooks, Final Release Record.
11. **Entry Criteria:** Gate H `GO`.
12. **Exit Criteria:** **Gate I `GO`**.
13. **Blocking Conditions:** Any safety invariant failure, OEM interlock issue, or unresolved critical defect.
14. **Approval Authority:** Independent Adversarial Reviewer + OEM/Safety Sign-off (Gate I).

---

## Section 7 — Computer Vision Validation

### 7.1 Face Detection (`TEST-AI-001`)
- **Test Scenarios:** 1 face, >=2 faces, 0 faces, partial occlusion (PPE/glasses/mask), varying distances, varying lighting (dim/glare/backlit), head angles, motion blur, sensor noise, low-resolution input, detector model/checksum failures.
- **Metrics Measured:** Detection rate, false-positive rate, missed-detection rate, per-frame inference latency (`TBD — requires engineering approval`), stability across conditions.

### 7.2 Face Tracking (`TEST-AI-002`)
- **Test Scenarios:** Continuous tracking across $N$ frames, temporary occlusion within tolerance, face leaving frame, second face entering (`TRK_003`), **track switching (`TRK_002`)**, **track loss (`TRK_001`)**, camera interruption.
- **Mandatory Same-Track Rule & Explicit Tests:**
  - `TEST-AI-002a` (*Track Swap Invalidation*): Swap Operator A for Operator B mid-session -> verify `MOD-TRK` emits `CHANGED`, invalidates all buffered recognition/liveness evidence, and restarts verification.
  - `TEST-AI-002b` (*Track Loss Invalidation*): Remove face > `max_lost_frames` (`TBD`) -> verify `MOD-TRK` emits `LOST`, invalidates evidence, and restarts verification.
  - `TEST-AI-002c` (*Cross-Track Rejection*): Pass `RecognitionEvidence(track_id=T1)` and `LivenessEvidence(track_id=T2)` to `MOD-AUTH` -> verify `DENIED`.

### 7.3 Image Quality (`TEST-AI-003`)
- **Test Scenarios:** Gaussian/motion blur, poor/dim lighting, overexposure, underexposure, extreme yaw/pitch/roll, partial face visibility, bbox < `min_face_px`, unstable/corrupt frames.
- **Verification:** Confirm poor-quality frames return `QualityResult.passed == False` and **cannot** silently proceed to alignment, recognition, or liveness.

### 7.4 Face Recognition (`TEST-AI-004`)
- **Test Scenarios:** Enrolled `Active` operator, unknown operator, similar-looking operators, incorrect operator, large multi-operator gallery (benchmarked at max expected capacity `TBD`), `Inactive` operator (`AUT_001`), `Removed`/deleted operator, missing/corrupt templates, `model_version`/`preprocessing_version` mismatch (`REC_004`).
- **Rule:** Test recognition against the **full enrolled operator database** (`Active` + `Inactive`), never assuming a 4-person limit.

### 7.5 Recognition Metrics & Evaluation Methodology
- **Metrics:** False Acceptance Rate (FAR), False Rejection Rate (FRR), Genuine Acceptance Rate ($\text{GAR} = 1 - \text{FRR}$), ROC curve, DET curve, Equal Error Rate (EER), per-operator breakdown, and performance across lighting/PPE conditions.
- **Methodology:** Strict separation of enrollment/calibration vs. evaluation splits (preventing subject/frame leakage), subject-disjoint impostor evaluation, repeated trials, confidence intervals, threshold calibration ($\tau_{sim}, \Delta_{margin}$), and versioned test datasets. *A small 4-person demonstration dataset CANNOT establish production-grade biometric security.*

---

## Section 8 — Liveness and Presentation-Attack Validation

| Test ID | Attack / Condition | Expected Result |
|---|---|---|
| `TEST-LIVE-001` | Genuine live operator (same `track_id` & frames) | `is_live == True` |
| `TEST-LIVE-002` | Printed photograph (matte & glossy) | `DENIED` (`LIV_001`) |
| `TEST-LIVE-003` | Photograph displayed on smartphone screen | `DENIED` (`LIV_001`) |
| `TEST-LIVE-004` | Photograph displayed on tablet screen | `DENIED` (`LIV_001`) |
| `TEST-LIVE-005` | Recorded video replay (static & with head movements) | `DENIED` (`LIV_001`) |
| `TEST-LIVE-006` | Other screen-based / cutout presentation attacks | `DENIED` (`LIV_001`) |
| `TEST-LIVE-007` | Liveness model unavailable / inference timeout | `ERROR` (`LIV_004`) — no start auth |
| `TEST-LIVE-008` | Low-confidence / insufficient liveness evidence | `DENIED` (`LIV_002`) |
| `TEST-LIVE-009` | Recognition passes + Liveness fails | `DENIED` (`LIV_001`) |
| `TEST-LIVE-010` | Liveness passes + Recognition fails | `DENIED` (`REC_001`/`REC_002`) |
| `TEST-LIVE-011` | Track changes or face disappears between recognition and liveness | Evidence invalidated; restart / `DENIED` |
| `TEST-LIVE-012` | Replay of previously captured frames or cross-session evidence | Rejected (`LIV_003` / `SES_003`) -> `DENIED` |

*Blink detection alone is NEVER sufficient anti-spoofing. Model limitations and representative physical attack coverage must be documented in the Phase 8 evaluation report.*

---

## Section 9 — Authentication and Authorization State-Machine Validation

**Mandatory Invariant:** Verification failures and timeouts result in `DENIED`. `EXPIRED` is reserved **strictly** for an authorization that was granted (`AUTHORIZED`) but not consumed before its validity period ended.

| Current State | Event | Expected Next State | Expected Action | Test ID |
|---|---|---|---|---|
| `IDLE` | Valid ignition request (`forklift_running == NOT_RUNNING`) | `START_REQUESTED` | Create fresh `session_id`, start timer | `TEST-AUTH-001` |
| `IDLE` | Ignition request while `forklift_running == RUNNING` | `IDLE` | Ignore request (`RUN_001`), no session | `TEST-AUTH-002` |
| `START_REQUESTED` | Camera & DB ready | `CAPTURING` | Begin frame acquisition | `TEST-AUTH-001` |
| `START_REQUESTED` | Camera / DB / Controller fault | `ERROR` | Block new starts, log `SystemEvent` | `TEST-AUTH-003` |
| `CAPTURING` | Frame acquired | `DETECTING` | Run `MOD-DET` & `MOD-TRK` | `TEST-AUTH-001` |
| `DETECTING` | 1 face detected & tracked | `QUALITY_CHECK` | Run `MOD-QUA` | `TEST-AUTH-001` |
| `DETECTING` | Verification timeout (`max_wait_s` elapsed) | `DENIED` | Log `AUT_004`/`DET_001`, keep locked | `TEST-AUTH-004` |
| `QUALITY_CHECK` | Quality passed (same `track_id`) | `RECOGNIZING` | Align & run `MOD-REC` | `TEST-AUTH-001` |
| `QUALITY_CHECK` | Poor quality / track changed -> timeout | `DENIED` | Invalidate evidence / log `QUA_001` | `TEST-AUTH-005` |
| `RECOGNIZING` | Unknown / ambiguous / `Inactive` operator | `DENIED` | Log `REC_001`/`REC_002`/`AUT_001` | `TEST-AUTH-006` |
| `RECOGNIZING` | $K$-of-$N$ `Active` match (same `track_id`) | `LIVENESS_CHECK` | Run `MOD-LIV` on same `track_id` | `TEST-AUTH-001` |
| `LIVENESS_CHECK` | Liveness failed / track mismatch / timeout | `DENIED` | Log `LIV_001`/`LIV_003`/`AUT_004` | `TEST-AUTH-007` |
| `LIVENESS_CHECK` | Live (same `track_id`/frames) + all 13 checks + HAL OK | `AUTHORIZED` | Send single-use `request_start_authorization` | `TEST-AUTH-001` |
| `AUTHORIZED` | `forklift_running` -> `RUNNING` (consumed) | `IDLE` | Mark consumed; never revoke while running | `TEST-AUTH-008` |
| `AUTHORIZED` | Unused TTL elapsed before start | `EXPIRED` | Controller & app expire `auth_id` (`AUT_003`) | `TEST-AUTH-009` |
| `AUTHORIZED` | Controller comm fault / delayed ack timeout | `ERROR` | Block pre-start; log `CTL_001`/`CTL_003` | `TEST-AUTH-010` |
| `DENIED` / `EXPIRED` | Cooldown / cleanup complete | `IDLE` | Ready for fresh ignition request | `TEST-AUTH-001` |

- **Additional Matrix Coverage:** Simultaneous/repeated start requests (`SES_001`), duplicate authorization attempts (`CTL_004`), out-of-order messages, Pi crash/reboot during verification (reconciles to `IDLE` with zero stale auth), and controller crash.
- **Invalid-Transition Tests (`TEST-AUTH-011`):** Assert `ERROR -> AUTHORIZED`, `DENIED -> AUTHORIZED`, `EXPIRED -> AUTHORIZED`, and `IDLE -> AUTHORIZED` raise transition violations and never energize `MOD-HAL`.

---

## Section 10 — Critical Industrial Safety Validation

*(Aligned 1:1 with the 15 authoritative safety rules `SAFETY-001` through `SAFETY-015` in `AGENTS.md`. Executable Python tests do not exist yet in the Phase 0 documentation baseline and are marked `Pending Phase 1–10 implementation`.)*

| Safety ID | Hazard / Failure Scenario | Required System Behavior | Test Case (`Test Name`) | Test Setup, Procedure & Expected Result | Evidence & Pass/Fail Criteria | Reviewer & Scope |
|---|---|---|---|---|---|---|
| `SAFETY-001` | Controller loss, expiry, comm failure, or RPi crash while forklift is running | Controller gates new start only; NEVER stops running forklift | `TEST-SAFE-001` (`test_safety_001_controller_start_only_no_running_stop`) | Run sim/bench in `RUNNING`; inject Pi `kill -9`, comm unplug, and TTL expiry -> running state stays uninterrupted | Zero shutdown pulse & logs = PASS; Ind. Safety + Agent 6 (Sim, Bench, Vehicle) |
| `SAFETY-002` | RPi crashes/disconnects immediately after `AUTHORIZED` before crank | Controller independently enforces `ttl_s` without RPi | `TEST-SAFE-002` (`test_safety_002_controller_independent_expiry`) | Grant `AUTHORIZED`, unplug RPi before TTL, wait > `ttl_s`, attempt crank -> controller rejects crank (`CTL_002`) | Late crank rejected & timer log = PASS; Ind. Safety + Agent 6 (Bench, Vehicle) |
| `SAFETY-003` | Start/verification triggered while `forklift_running == RUNNING` | Ignore new verification requests & block duplicate auth | `TEST-SAFE-003` (`test_safety_003_ignore_auth_while_running`) | Set `forklift_running = RUNNING`, trigger start request/API -> `RUN_001` logged, 0 new sessions | 0 new auths = PASS; Agent 4 + Safety (Sim, Bench, Vehicle) |
| `SAFETY-004` | `forklift_running` signal disconnected, invalid, or oscillating | Enter `RUNNING_STATE_UNKNOWN`; never grant new start; never stop running | `TEST-SAFE-004` (`test_safety_004_unknown_running_state_denies_start`) | Disconnect/oscillate running-state input, attempt start -> `RUN_002` logged, new start denied, no shutdown | 0 new auths & 0 shutdowns = PASS; Agent 6 + Safety (Bench, Vehicle) |
| `SAFETY-005` | Auth consumed (`RUNNING`) -> RPi or auth service subsequently fails | Consumed authorization is NOT revoked while running | `TEST-SAFE-005` (`test_safety_005_consumed_auth_not_revoked_on_failure`) | Consume auth (`RUNNING`), fail camera/DB/app -> no revocation command sent; forklift stays running | 0 revocations while running = PASS; Agent 6 + Safety (Sim, Bench, Vehicle) |
| `SAFETY-006` | Camera, AI model, DB, auth, or controller fault before start | Fail-closed: deny all new normal start authorizations | `TEST-SAFE-006` (`test_safety_006_fail_closed_on_critical_fault`) | Inject each fault in `IDLE`/`CAPTURING`, attempt start -> `ERROR` state, 0 start permissions issued | 0 starts on fault = PASS; Agent 7 + Safety (Sim, Bench, Vehicle) |
| `SAFETY-007` | Track changes or face lost between recognition and liveness | Recognition & liveness must use same `track_id` & session; loss/swap invalidates | `TEST-SAFE-007` (`test_safety_007_same_track_recognition_liveness_binding`) | Swap face or drop track > tolerance mid-session -> evidence invalidated, verification restarted, no auth | 0 cross-track auths = PASS; Agent 2 + Agent 7 (Sim, Bench) |
| `SAFETY-008` | OEM e-stop, seat, presence, parking-brake, or neutral-start interlock opened | OEM safety systems remain in circuit and are never bypassed | `TEST-SAFE-008` (`test_safety_008_oem_interlocks_never_bypassed`) | Open each OEM interlock on bench/vehicle -> OEM circuit blocks start even if ForkliftGuard `AUTHORIZED` | OEM blocks start = PASS; OEM + Safety (Bench, Vehicle) |
| `SAFETY-009` | Direct RPi GPIO to high-current starter/ignition check | RPi GPIO never directly switches starter/ignition circuits | `TEST-SAFE-009` (`test_safety_009_no_direct_gpio_high_current_switching`) | Inspect schematics, BOM, and static code checks -> complete galvanic/controller isolation verified | 0 direct GPIO wiring = PASS; Electrical Eng (Design, Bench, Vehicle) |
| `SAFETY-010` | Ordinary user/API calls `POST /api/authentication/start` in `vehicle_prod` | External auth-start API disabled/omitted in `vehicle_prod` | `TEST-SAFE-010` (`test_safety_010_vehicle_prod_auth_start_api_disabled`) | Boot `vehicle_prod` build (with/without dev env vars), `POST` endpoint -> HTTP `404`/`405`, 0 sessions | Route unreachable = PASS; Cybersecurity + Agent 4 (Software, Pi) |
| `SAFETY-011` | Supervisor emergency override key turned | Parallel with controller only; skips ONLY face check; OEM interlocks intact | `TEST-SAFE-011` (`test_safety_011_parallel_supervisor_override_preserves_oem`) | Turn override key with Pi off & OEM interlock open vs closed -> starts ONLY when OEM closed; logged | OEM enforced + logged = PASS; OEM + Safety (Bench, Vehicle) |
| `SAFETY-012` | Low-battery safe shutdown followed by stable power restoration | Power-mgmt hardware auto-restarts RPi; old auth never reused | `TEST-SAFE-012` (`test_safety_012_power_recovery_no_stale_auth`) | Drain to `PWR_002` shutdown, restore stable power -> hardware restarts RPi to `IDLE`, 0 stale auth | Auto-restart + 0 stale auth = PASS; Embedded Eng (Bench, Vehicle) |
| `SAFETY-013` | Attempted vehicle modification or test without Gate H approvals | No real vehicle tests/mods without OEM, electrical, and safety approvals | `TEST-SAFE-013` (`test_safety_013_no_unauthorized_vehicle_testing`) | Audit Gate H dossier before any Env D activity -> written OEM/electrical/safety sign-offs present | Signed Gate H dossier = PASS; Agent 8 + OEM (Governance) |
| `SAFETY-014` | Test or metric reported as passing without retained execution evidence | No fabricated validation; every pass requires retained logs/artifacts | `TEST-SAFE-014` (`test_safety_014_no_fabricated_validation_evidence`) | Audit Section 18 test records -> every `Pass` status has attached command output/logs/reviewer sign-off | 100% evidence-backed passes = PASS; Agent 7 + Agent 8 (Governance) |
| `SAFETY-015` | Unsafe design, race condition, or invariant violation discovered | Stop-work authority: halt affected scope and raise `SAFETY BLOCKER` | `TEST-SAFE-015` (`test_safety_015_stop_work_authority_on_safety_blocker`) | Inject safety defect in review/audit -> affected phase transitions to `BLOCKED` until resolved & re-reviewed | `BLOCKED` enforced until cleared = PASS; Agent 0 + Agent 8 (Governance) |

---

## Section 11 — Controller and Hardware Interface Testing

1. **Software Simulator Testing (`laptop_dev`):** Tests `SimulatorAdapter` logic, FSM transitions, timeouts, and fault injection without physical hardware. *(Does NOT prove physical electrical safety.)*
2. **Hardware Interface Testing (`bench_test`):** Tests physical serial/bus drivers, heartbeat polling, malformed/delayed responses, duplicate/stale token rejection, and `forklift_running` debouncing.
3. **Hardware-in-the-Loop (HIL) Testing (`Environment C`):** Tests approved isolated controller with simulated start-request and `forklift_running` bench signals, electrical isolation verification, independent controller TTL expiry, controller restart, and power-loss/auto-restart recovery.
4. **Controlled Vehicle Validation (`Environment D`):** Executed **only** after `Gate H` formal approvals under OEM-reviewed test procedures.

---

## Section 12 — API, Dashboard and Database Validation

- **API (`TEST-UNIT-API-01`, `TEST-SEC-012`):** Valid/invalid/malformed payloads (`422`), unauthenticated (`401`)/unauthorized (`403`), repeated requests & rate limiting, session ownership, error responses, and **verification that `POST /api/authentication/start` is disabled (`404`/`405`) in `vehicle_prod`**.
- **Dashboard (`TEST-INT-015`):** Operator creation, activation/deactivation, guided enrollment, deletion per retention policy, auth history, denial reasons, live health/diagnostics, and unauthorized admin access rejection.
- **Database (`TEST-UNIT-DB-01`, `TEST-INT-006`):** Persistence across reboots, WAL + `PRAGMA synchronous=FULL;` durability verification, restart recovery, ACID transaction integrity, duplicate/FK constraints, corrupted DB handling (`DB_002`), missing templates, encrypted backup/restore, access control (`0600`), and **verification that raw face images are NOT retained indefinitely by default**.

---

## Section 13 — Cybersecurity and Privacy Validation

- **Threat Validation (`TEST-SEC-001`–`014`):** Auth bypass, authorization manipulation, session/token replay, biometric template theft, DB modification, unauthorized enrollment/activation, API abuse, privilege escalation, log tampering, secret exposure, dependency vulnerabilities (`pip-audit`), physical device access, and unauthorized controller communication.
- **Privacy Validation:** Operator consent (`consent_recorded == 1`), enrollment authorization, local template storage & encryption at rest, OS access restrictions, retention/deletion (`face_templates` purged on delete), encrypted backup protection, audit access control, and data export/recovery restrictions. *Regulatory compliance is NOT claimed without a formal legal/jurisdictional assessment.*

---

## Section 14 — Performance, Reliability and Resource Validation

- **Metrics Evaluated:** Detection, recognition, liveness, and end-to-end auth latency; CPU %, RAM MB, storage usage, camera FPS, model load time, app startup time, thermal throttling, sustained operation, memory leaks, and long-duration stability.
- **Raspberry Pi 5 Benchmark Protocol (`TEST-PERF-001`):** Execute after a defined warm-up period with repeated trials under realistic enclosure conditions; record **average, median (P50), P95, and P99** latencies (where sample size permits), peak CPU/RAM, SoC temperature (`vcgencmd`), and test duration. All numerical acceptance limits remain `TBD — requires engineering approval`.

---

## Section 15 — Fault Injection and Recovery Testing

*(Dangerous electrical/power fault tests MUST be conducted on isolated bench hardware, never on a real vehicle.)*

| Fault Scenario | Injection Method | Expected Response | New Auth Blocked? | Running Forklift Unaffected? | Recovery & Audit Event |
|---|---|---|---|---|---|
| Camera unplugged | Disconnect USB/CSI | `ERROR` (`CAM_002`) | Yes | Yes | Reconnect -> `IDLE`; `SystemEvent` |
| Camera frozen | Stale-frame mock/hang | `ERROR` (`CAM_003`) | Yes | Yes | Reset/reconnect -> `IDLE` |
| Invalid frames | Corrupt/empty buffer | `CAM_004` / discard | Yes | Yes | Next valid frame / `ERROR` |
| Model file missing | Remove ONNX file | `ERROR` (`DET_003`/`REC_003`) | Yes | Yes | Restore verified file |
| Model load failure | Corrupt SHA-256 | `ERROR` (`DET_003`/`REC_003`) | Yes | Yes | Restore valid model |
| Model inference timeout | Artificial delay/hang | `ERROR` / `DENIED` | Yes | Yes | Watchdog restart |
| Database unavailable | Lock/revoke file perms | `ERROR` (`DB_001`) | Yes | Yes | Restore DB access |
| Database corruption | Corrupt SQLite header | `ERROR` (`DB_002`) | Yes | Yes | Restore encrypted backup |
| API process crash | `kill -9` API worker | `systemd` restart -> `IDLE` | Yes (during down) | Yes | Auto-restart; `APP_CRASH_RESTART` |
| Main app crash | `kill -9` main process | `systemd` restart -> `IDLE` | Yes (during down) | Yes | Auto-restart; `APP_CRASH_RESTART` |
| Raspberry Pi reboot | OS reboot mid-session | Clean boot -> `IDLE` | Yes (no stale auth) | Yes | Reconcile `forklift_running` |
| Controller comm loss | Unplug serial/bus | `ERROR` (`CTL_001`) | Yes | Yes | Reconnect heartbeat |
| Running-state input loss | Open/oscillate signal | `RUNNING_STATE_UNKNOWN` | Yes (`RUN_002`) | Yes | Restore valid signal |
| Power interruption | Bench supply cut | Interlock locked; WAL safe | Yes (until booted) | Yes | Auto-restart -> `IDLE` |
| Insufficient storage | Fill temp partition | Warning / fail-closed if DB fails | Yes (if DB impacted) | Yes | Log rotation / cleanup |
| High CPU / RAM usage | Stress-ng background load | Latency logged; fail-closed on timeout | Yes (if timeout) | Yes | Resource stabilization |
| `systemd` restart | `systemctl restart` | Re-init checks, zero stale auth | Yes (during restart) | Yes | Clean `IDLE` |
| Network unavailable | Disable Wi-Fi/Eth | 100% normal local operation | No (works offline) | Yes | N/A |

---

## Section 16 — Offline Operation Validation (`TEST-SYS-010`)

Verify air-gapped execution (Wi-Fi/Ethernet disabled) across: cold boot, local camera, local inference, SQLite access, local enrollment, authentication, local controller comm, audit logging, and restart without internet. Any feature genuinely requiring network access (none in core auth) must be explicitly documented.

---

## Section 17 — Test Data and Dataset Management

- **Datasets:** Enrollment, recognition evaluation, liveness evaluation, unknown-person, presentation-attack, environmental-condition (lighting/PPE), and regression datasets, all governed by explicit **operator consent**.
- **Controls:** Semantic dataset versioning, designated owner, restricted encrypted access, label verification, SHA-256 integrity, **subject-disjoint separation**, retention/deletion schedules, and reproducibility. *Real biometric data MUST NEVER be committed to public repositories; use synthetic or consented test data.*

---

## Section 18 — Test Execution and Evidence Management

| Field | Description |
|---|---|
| **Test ID** | Unique identifier (`TEST-<CAT>-XXX`) |
| **Requirement ID** | Linked `REQ-*` / `FR-*` / `SAFETY-*` |
| **Test Name** | Short descriptive name |
| **Objective** | What the test proves |
| **Environment** | Laptop (`Env A`), RPi (`Env B`), Bench (`Env C`), or Vehicle (`Env D`) |
| **Preconditions** | Required setup |
| **Test Data** | Inputs and dataset version |
| **Procedure** | Ordered execution steps |
| **Expected Result** | Required behavior |
| **Actual Result** | Recorded after execution |
| **Evidence** | Logs, app/model/config/dataset/controller versions, timestamps, measurements, screenshots, failure reports |
| **Status** | `Not Run`, `Pass`, `Fail`, `Blocked` |
| **Defect ID** | Related `BUG-xxx`, if any |
| **Tester** | Responsible engineer |
| **Reviewer** | Independent reviewer |
| **Date** | Execution date |

*No test may be marked `Pass` without retained execution evidence and reviewer verification.*

### Verification & Validation Status Distinction (`HIGH-002`)

*(Planned `TEST-*` specifications are NEVER evidence that executable tests exist or have passed. Current `PH-00` baseline: Python implementation = **Not started**; Executable software tests = **Not implemented** (`0` `.py` files); `pytest` execution = **Not performed**; Hardware validation = **Pending**.)*

| Validation Tier | Description | Current `PH-00` Status | Phase Mandatory |
|---|---|---|---|
| **1. Documentation Verification** | Cross-document consistency, safety traceability, and link/schema audits | **Performed** (`PH-00` Audit & Correction) | `PH-00` (Gate A) |
| **2. Planned Test Specifications** | Documented `TEST-*` cases in this strategy | **Documented** (Spec only; not executable proof) | `PH-00` (Gate A) |
| **3. Implemented Executable Tests** | Real `pytest` modules under `tests/` | **Not Implemented** (`0` `.py` files) | `PH-01` (smoke) through `PH-13` |
| **4. Tests Executed** | Actual `pytest` runs with retained logs & reviewer sign-off | **Not Performed** | Each phase exit `PH-01`–`PH-13` |
| **5. Hardware Validation** | RPi 5 (`Env B`) & isolated HIL bench (`Env C`) execution | **Pending** | `PH-14`–`PH-16` (Gates F & G) |
| **6. OEM / Vehicle Validation** | Controlled vehicle tests (`Env D`) after written approvals | **Pending / Blocked on Gate H** | `PH-17`–`PH-18` (Gates H & I) |

### Canonical Test ID Migration Mapping (`LOW-001`)

*(All repository test references are standardized on `TEST-<CAT>-XXX` / `TEST-UNIT-<MOD>-01`. Zero duplicate canonical IDs exist.)*

| Legacy Prefix / Pattern | Canonical `TEST-*` ID | Category |
|---|---|---|
| `UT-<MOD>-01` (`ALN`, `API`, `AUTH`, `CAM`, `DB`, `DET`, `ENR`, `HAL`, `LIV`, `LOG`, `PWR`, `QUA`, `REC`, `REPO`, `RUN`, `SESS`, `TRK`) | `TEST-UNIT-<MOD>-01` | Unit Tests |
| `IT-01` – `IT-09` | `TEST-INT-001` – `TEST-INT-009`; phase-specific integration IDs `TEST-INT-010` – `TEST-INT-015` | Integration Tests |
| `ST-01` – `ST-12` | `TEST-SEC-001` – `TEST-SEC-012` | Security Tests |
| `FT-01` – `FT-13` | `TEST-FAULT-001` – `TEST-FAULT-013` | Fault-Injection & Recovery Tests |
| `TC-01` – `TC-22` | `TEST-ACC-001` – `TEST-ACC-022` | Acceptance Test Cases |

#### Additional Test ID Resolution Index

*(The following identifiers are referenced elsewhere in this strategy. Each identifier is individually defined here so category ranges resolve to an explicit test objective.)*

- **AI tests:** `TEST-AI-001` face detection and landmarks; `TEST-AI-002` continuous tracking, with `TEST-AI-002a` track-swap invalidation, `TEST-AI-002b` track-loss invalidation, and `TEST-AI-002c` cross-track evidence rejection; `TEST-AI-003` image-quality gating; `TEST-AI-004` all-enrolled recognition and calibration.
- **Liveness tests:** `TEST-LIVE-001` live operator; `TEST-LIVE-002` printed photo; `TEST-LIVE-003` smartphone display; `TEST-LIVE-004` tablet display; `TEST-LIVE-005` video replay; `TEST-LIVE-006` other screen/cutout attacks; `TEST-LIVE-007` model unavailable/timeout; `TEST-LIVE-008` insufficient confidence; `TEST-LIVE-009` recognition passes/liveness fails; `TEST-LIVE-010` liveness passes/recognition fails; `TEST-LIVE-011` track change/loss; `TEST-LIVE-012` replay or cross-session evidence.
- **Hardware tests:** `TEST-HW-001` start request; `TEST-HW-002` controller acknowledgement; `TEST-HW-003` single-use permission consumption; `TEST-HW-004` controller expiry with host unavailable; `TEST-HW-005` controller communication loss; `TEST-HW-006` isolated running-state transitions and unknown-state blocking.
- **Recovery tests:** `TEST-REC-001` camera disconnect/reconnect; `TEST-REC-004` database backup and restore; `TEST-REC-005` database corruption and recovery; `TEST-REC-006` process crash/watchdog restart; `TEST-REC-007` abrupt power loss and WAL recovery; `TEST-REC-008` low-battery shutdown, hardware restart, and stale-authorization prevention.
- **Performance test:** `TEST-PERF-001` sustained Raspberry Pi inference and database soak with latency, resource, and thermal measurements.

#### Supplemental Phase Test ID Definitions

- **`TEST-UNIT-ENV-01`:** PH-01 Environment A smoke check for Python core imports and pytest test discovery. This remains a planned test; no source or execution evidence exists.
- **`TEST-UNIT-CFG-01`:** PH-02 configuration validation for valid profiles and rejection of invalid or unsafe `vehicle_prod` settings.
- **`TEST-AUTH-001`–`011`:** `001` valid full-path authorization; `002` ignore request while running; `003` pre-start critical fault; `004` verification timeout; `005` quality failure or track change; `006` unknown, ambiguous, or inactive recognition; `007` failed liveness or track mismatch; `008` consumed authorization remains valid while running; `009` unused authorization expiry; `010` controller communication/acknowledgement failure; `011` invalid FSM transitions never energize the HAL.
- **`TEST-INT-010`–`015`:** `010` application startup and health endpoint; `011` repeated camera acquisition; `012` tracking continuity/session binding; `013` detection-to-tracking-to-quality-to-alignment pipeline; `014` evidence aggregation and session lifecycle; `015` dashboard operator lifecycle, history, diagnostics, and access control.

#### Complete Migrated Test ID Resolution Index

*(Ensures every individual `TEST-*` identifier referenced across `PRD.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, and `DECISIONS.md` maps 1-to-1 to a documented test objective and phase without range ambiguity.)*

- **Unit Test (`TEST-UNIT-AUTH-01`):** Deterministic 13-condition `MOD-AUTH` evaluation, all 11 FSM states, `DENIED` vs. `EXPIRED`, `RUNNING`/`RUNNING_STATE_UNKNOWN` blocking (`PH-09`, Gate D). *(Complements `TEST-UNIT-ALN-01`, `TEST-UNIT-API-01`, `TEST-UNIT-CAM-01`, `TEST-UNIT-DB-01`, `TEST-UNIT-DET-01`, `TEST-UNIT-ENR-01`, `TEST-UNIT-HAL-01`, `TEST-UNIT-LIV-01`, `TEST-UNIT-LOG-01`, `TEST-UNIT-PWR-01`, `TEST-UNIT-QUA-01`, `TEST-UNIT-REC-01`, `TEST-UNIT-REPO-01`, `TEST-UNIT-RUN-01`, `TEST-UNIT-SESS-01`, `TEST-UNIT-TRK-01` in Sec 6.)*
- **Security Tests (`TEST-SEC-001`–`012`):** `TEST-SEC-001` (printed photo spoof), `TEST-SEC-002` (phone screen spoof), `TEST-SEC-003` (video replay spoof), `TEST-SEC-004` (unauthorized enrollment & admin RBAC), `TEST-SEC-005` (inactive operator denial `OPERATOR_INACTIVE`), `TEST-SEC-006` (ambiguous identity margin `REC_002` rejection), `TEST-SEC-007` (session replay rejection), `TEST-SEC-008` (stale authorization rejection), `TEST-SEC-009` (duplicate start-command rejection), `TEST-SEC-010` (controller comm loss fail-closed), `TEST-SEC-011` (unauthorized API & SQL/schema injection resistance), `TEST-SEC-012` (`POST /api/authentication/start` unreachable `404`/`405` in `vehicle_prod`).
- **Fault-Injection Tests (`TEST-FAULT-001`–`013`):** `TEST-FAULT-001` (camera disconnect mid-session), `TEST-FAULT-002` (model SHA-256 load failure), `TEST-FAULT-003` (runtime model inference crash/timeout), `TEST-FAULT-004` (SQLite locked/unavailable), `TEST-FAULT-005` (SQLite header corruption & encrypted restore), `TEST-FAULT-006` (`systemd` worker crash `kill -9` & restart), `TEST-FAULT-007` (abrupt Pi power interruption), `TEST-FAULT-008` (controller disconnection), `TEST-FAULT-009` (controller ack timeout), `TEST-FAULT-010` (`forklift_running` signal loss -> `RUNNING_STATE_UNKNOWN`), `TEST-FAULT-011` (controller TTL expiry while Pi disconnected), `TEST-FAULT-012` (power-mgmt auto-restart failure simulation & recovery), `TEST-FAULT-013` (post-reboot zero stale-authorization reuse).
- **Acceptance Test Cases (`TEST-ACC-001`–`022`, aligned 1:1 with `PRD.md` Sec 23):** `TEST-ACC-001` (registered active operator match), `TEST-ACC-002` (unknown operator rejection), `TEST-ACC-003` (inactive operator denial), `TEST-ACC-004` (no detected face timeout), `TEST-ACC-005` (multi-face rejection), `TEST-ACC-006` (poor lighting quality gate), `TEST-ACC-007` (blurry frame rejection), `TEST-ACC-008` (head pose tolerance bounds), `TEST-ACC-009` (safety glasses/PPE tolerance), `TEST-ACC-010` (printed photo PAD rejection), `TEST-ACC-011` (phone screen PAD rejection), `TEST-ACC-012` (video replay PAD rejection), `TEST-ACC-013` (camera disconnect `ERROR`), `TEST-ACC-014` (missing/corrupt model `ERROR`), `TEST-ACC-015` (locked/corrupt DB `ERROR`), `TEST-ACC-016` (controller comm loss `ERROR`), `TEST-ACC-017` (sudden power interruption & clean boot), `TEST-ACC-018` (unused authorization `EXPIRED`), `TEST-ACC-019` (duplicate/replayed auth rejection), `TEST-ACC-020` (supervisor emergency override key switch & OEM intact), `TEST-ACC-021` (low battery warning, safe shutdown & system-off block), `TEST-ACC-022` (max expected operator scale `TBD` accuracy/latency benchmark).

---

## Section 19 — Defect Severity and Failure Classification

- **Critical:** Could cause unauthorized start, bypass an OEM safety interlock, interrupt an already-running forklift, expose biometrics, or expose `POST /api/authentication/start` in `vehicle_prod`. **Mandatory release blocker.**
- **High:** Reproducible functional failure, unrecovered fault, or missing audit log with no safe workaround. **Blocks target gate.**
- **Medium:** Non-safety functional/UI defect with documented workaround.
- **Low:** Minor cosmetic or usability issue.
- **Informational:** Observation or future enhancement note.

---

## Section 20 — Test Gates and Release Authorization

Each gate requires `Entry Criteria`, `Required Evidence`, `Approvals`, `Zero Blocking Defects`, and an explicit `PASS` / `FAIL` / `BLOCKED` decision (never passed solely because code is written):
- **Gate A (Requirements & Test Readiness):** `PH-00` baselines & safety invariants signed off.
- **Gate B (Component Validation):** `PH-01`–`PH-03` env, camera, logging, and health checks pass.
- **Gate C (Vision & Biometric Validation):** `PH-04`–`PH-08` detection, tracking, quality, recognition, liveness, and same-track binding pass.
- **Gate D (Authorization & Safety Logic):** `PH-09` FSM, expiry, `forklift_running`, and fail-closed tests pass.
- **Gate E (Laptop System Acceptance):** `PH-10`–`PH-13` Environment A end-to-end acceptance passes.
- **Gate F (Raspberry Pi Acceptance):** `PH-14`–`PH-15` RPi 5 benchmarks, thermals, offline ops, and auto-restart recovery pass.
- **Gate G (Hardware Bench Acceptance):** `PH-16` Environment C controller isolation, independent expiry, `forklift_running`, and power recovery pass.
- **Gate H (Vehicle Integration Authorization):** `PH-17` OEM, electrical, industrial safety, cyber/privacy approvals, test & rollback plans signed.
- **Gate I (Controlled Vehicle Acceptance):** `PH-18` Environment D approved vehicle tests & handover complete.

---

## Section 21 — Phase-to-Gate Mapping

| Phase | Phase Name | Required Testing Activities | Gate | Required Evidence | Reviewer | Exit Decision |
|---|---|---|---|---|---|---|
| `0` | Requirements Freeze & Engineering Readiness | Traceability & safety audit | Gate A | Gate A checklist & decision log | Agent 0 + Adv. Reviewer | `TBD` |
| `1` | Repository & Dev Environment Setup | Env smoke & `.gitignore` tests | Gate B | `pytest` & `pip-audit` logs | Agent 0 + Agent 7 | `TBD` |
| `2` | Core Application Foundation | Startup, config, log redaction | Gate B | Health & redaction logs | Agent 0 + Adv. Reviewer | `TBD` |
| `3` | Camera Management & Frame Acquisition | Capture, stale, disconnect | Gate B | `TEST-UNIT-CAM-01`, `TEST-REC-001` | Agent 0 + Adv. Reviewer | `TBD` |
| `4` | Face Detection & Face Tracking | Detection, `track_id`, swap/loss | Gate C | `TEST-AI-001`, `TEST-AI-002` | Agent 1 + Adv. Reviewer | `TBD` |
| `5` | Frame Quality & Face Preprocessing | Quality gate & alignment parity | Gate C | `TEST-AI-003`, `TEST-UNIT-ALN-01` | Agent 1 + Agent 2 | `TBD` |
| `6` | Operator Enrollment & Biometric DB | Unbounded enroll, IDs, WAL, delete | Gate C | `TEST-UNIT-ENR-01`, `TEST-UNIT-DB-01` | Agent 2/5 + Adv. Reviewer | `TBD` |
| `7` | Face Recognition & Identity Matching | All-enrolled match, calibration | Gate C | `TEST-AI-004`, FAR/FRR report | Agent 2/7 + Adv. Reviewer | `TBD` |
| `8` | Liveness & Presentation-Attack Detection | PAD attacks & same-track binding | Gate C | `TEST-LIVE-*`, `TEST-INT-003` | Agent 3 + Adv. Reviewer | `TBD` |
| `9` | Auth Session & Deterministic Auth Engine | 11-state FSM & 13 conditions | Gate D | `TEST-AUTH-001`–`011` | Agent 4 + Adv. Reviewer | `TBD` |
| `10` | HAL & Software Ignition Simulator | Simulator, `forklift_running`, expiry | Gate E | `TEST-INT-004/05/07`, `TEST-UNIT-RUN-01` | Agent 6 + Agent 7 | `TBD` |
| `11` | Database, API & Admin Dashboard | API RBAC, `vehicle_prod` block, UI | Gate E | `TEST-SEC-012`, `TEST-INT-008` | Agent 4/5 + Adv. Reviewer | `TBD` |
| `12` | Security, Privacy & Reliability Hardening | `TEST-SEC-*` & DB recovery | Gate E | Hardening & privacy reports | Agent 5 + Adv. Reviewer | `TBD` |
| `13` | Full Laptop Integration & Acceptance | End-to-end Env A `TEST-ACC-001`–`22` | Gate E | `Laptop Acceptance Report` report | Agent 7 + Adv. Reviewer | `TBD` |
| `14` | RPi 5 Hardware Prep & Benchmarking | ARM64 runtimes, CPU/RAM/thermal | Gate F | `TEST-PERF-001` report | Agent 6/7 + Adv. Reviewer | `TBD` |
| `15` | RPi App Deployment & Recovery | `systemd`, offline, auto-restart | Gate F | `TEST-REC-006`–`008`, `TEST-INT-009` | Agent 6 + Adv. Reviewer | `TBD` |
| `16` | Approved Hardware-Bench Integration | Isolated controller, `SAFETY-*` | Gate G | `Hardware-Bench Validation Report` report | Agent 6 + Elec + Safety | `TBD` |
| `17` | Controlled Vehicle Integration Readiness | OEM/elec/safety approval audit | Gate H | Signed approval dossier | OEM + Safety + Agent 0 | `TBD` |
| `18` | Controlled Vehicle Validation & Handover | Approved vehicle tests & runbooks | Gate I | `Vehicle Validation Report` & sign-offs | Adv. Reviewer + OEM/Safety | `TBD` |

---

## Section 22 — Final Acceptance Criteria

1. **Laptop Prototype Acceptance (Gate E):** Full Env A workflow, simulator, dashboard, DB, security, and fault-injection tests pass. *(Engineering demonstration only.)*
2. **Raspberry Pi Deployment Acceptance (Gate F):** Empirically benchmarked models, offline `systemd` operation, and power-mgmt auto-restart without stale auth pass on RPi 5.
3. **Hardware Bench Acceptance (Gate G):** Isolated controller, independent expiry, `forklift_running`, parallel override, and `SAFETY-001`–`012` pass on bench.
4. **Vehicle Integration Readiness (Gate H):** Written OEM, qualified electrical, industrial safety, and cyber/privacy approvals obtained.
5. **Controlled Vehicle Acceptance (Gate I):** Approved vehicle tests and handover complete. *A prototype is NEVER represented as a production-certified industrial safety system.*

---

## Section 23 — Open Validation Decisions

| Decision ID | Open Decision | Why It Matters | Required Owner | Required Evidence | Blocks Which Gate | Status |
|---|---|---|---|---|---|---|
| `OVD-01` | Maximum supported enrolled operators | Governs scale latency & FAR | Site Ops / AI | Scale benchmark (`TEST-ACC-022`) | Gate E / F | `TBD` |
| `OVD-02` | Recognition threshold & FAR/FRR limits | Security vs usability balance | AI / Safety / Product | ROC/DET calibration report | Gate C / E | `TBD` |
| `OVD-03` | Liveness threshold & PAD test coverage | Spoof resistance | AI / Security | APCER/BPCER spoof report | Gate C / E | `TBD` |
| `OVD-04` | Max auth duration & controller TTL | Crank window & UX | Product / Ind. Eng | Timing & bench validation | Gate D / G | `TBD` |
| `OVD-05` | `forklift_running` electrical specs & fault behavior | Consumption & safety locking | Industrial Eng / OEM | Schematic & HIL test | Gate G / H | `TBD` |
| `OVD-06` | RPi thermal, CPU, RAM, startup & recovery limits | Sustained edge reliability | Embedded / RPi Eng | Phase 14/15 benchmark | Gate F | `TBD` |
| `OVD-07` | Power-mgmt restart & backup battery capacity | Weekend drain & clean recovery | Embedded / Elec Eng | Bench discharge & `TEST-FAULT-012` | Gate F / G | `TBD` |
| `OVD-08` | Electric forklift compatibility | Traction-enable vs starter circuit | Industrial Eng / OEM | OEM study (`FG-DEC-029`) | Gate H | `TBD` |
| `OVD-09` | Post-start driver-change requirements | v1.0 known limitation ("Proposed, to be confirmed") | Product / Safety | Risk & policy sign-off | Gate H | `TBD` |
| `OVD-10` | Biometric retention/deletion & OEM/override procedures | Legal & operational compliance | Legal / Safety / OEM | Policy & test procedure | Gate H / I | `TBD` |

---

## Section 24 — Final Validation Checklist

- [ ] Source documents (`PRD`, `SYSTEM_ARCHITECTURE`, `TECHNICAL_SPECIFICATION`, `IMPLEMENTATION_PLAN`) consistent.
- [ ] All requirements mapped in Section 5 traceability matrix.
- [ ] Unit (`TEST-UNIT-*`/`TEST-UNIT-*`) and integration (`TEST-INT-*`) tests executed with retained evidence.
- [ ] Vision models evaluated on RPi 5 (no laptop-to-Pi extrapolation).
- [ ] Recognition (full gallery, `Inactive` denied) and liveness (same `track_id`/frames) validated.
- [ ] Authorization FSM (`DENIED` vs `EXPIRED`) and all 13 conditions verified.
- [ ] Controller independent expiry and `forklift_running` 5-state behavior verified on bench.
- [ ] All 15 `SAFETY-001`–`015` invariants verified without stopping a running forklift.
- [ ] `POST /api/authentication/start` verified disabled in `vehicle_prod`.
- [ ] SQLite WAL integrity, backup/restore, and zero raw-image retention verified.
- [ ] Air-gapped offline operation verified.
- [ ] Power-mgmt auto-restart after safe shutdown verified with zero stale auth reuse.
- [ ] OEM, electrical, and industrial safety approvals obtained before Environment D.

---

## Section 25 — Final Test Strategy Summary

ForkliftGuard validation progresses strictly through **Laptop (`Env A`) -> Raspberry Pi 5 (`Env B`) -> Isolated Hardware Bench (`Env C`) -> Approved Controlled Vehicle (`Env D`)**. Every test requires recorded execution evidence and independent review by the `Independent Adversarial Reviewer` (plus OEM/Safety authorities for Gates G–I). Critical safety, security, or OEM-interlock failures are unconditional release blockers, and **no phase may be marked complete without passing its defined exit criteria**.
