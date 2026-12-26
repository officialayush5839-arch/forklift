# Graph Report - forklift  (2026-12-26)

## Corpus Check
- 9 files · ~71,658 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 1 file(s) not represented in the graph (top: (none) 1)

## Summary
- 129 nodes · 73 edges · 62 communities (11 shown, 51 thin omitted)
- Extraction: 86% EXTRACTED · 14% INFERRED · 0% AMBIGUOUS · INFERRED: 10 edges (avg confidence: 0.95)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Documentation Baseline & Audit
- Vision & Persistence Modules
- Core Auth & Orchestration
- Authorization FSM & Safety Matrix
- Blocked Vehicle & OEM Decisions
- Gate A Audit Findings
- Blocked Bench Hardware Decisions
- Raspberry Pi Power & Gate F
- PRD, Decisions & 19-Phase Plan
- Operator Matching & Enrollment
- Architecture, Spec & Test Docs
- Recognition & Liveness Engines
- Vehicle Env D Hardware Blockers
- Same-Track Binding & Tracker
- Vehicle Testing Gate H
- Offline Operation Requirement
- Same-Track Binding Decision
- Start-Only Controller Expiry
- Isolated Running-State Input
- OEM Interlock Preservation
- Production Auth API Restriction
- Safe Shutdown & Auto-Restart
- Liveness Selection & Gate C
- Laptop Prototype Acceptance
- Power Recovery & Fault Matrix
- YuNet Face Detection
- HAL & Ignition Simulator
- SQLite WAL/FULL Persistence
- Agent 2 Vision Role
- Agent 3 Biometrics Role
- Agent 4 Embedded Role
- Agent 5 Database & UI Role
- Agent 6 QA & Security Role
- Agent 7 Adversarial Reviewer
- Agent 8 Release Auditor
- Environment A Laptop
- Environment B Raspberry Pi
- Environment C Hardware Bench
- Four-Environment Rollout
- Candidate AI Model Baselines
- Test ID Prefix Audit Note
- Gate A Documentation Readiness
- Gate D Authorization Readiness
- Gate I Final Release
- Presentation Attack Prevention
- Face Alignment Module
- Camera Manager Module
- Enrollment Manager Module
- Audit & Monitoring Module
- Quality Assessment Module
- Session Manager Module

## God Nodes (most connected - your core abstractions)
1. `MOD-AUTH Deterministic Authorization Engine (11-State FSM)` - 6 edges
2. `Authorization Engine (MOD-AUTH)` - 4 edges
3. `15-Rule Safety Validation Matrix (TEST-SAFE-001 to 015)` - 4 edges
4. `ForkliftGuard System` - 3 edges
5. `Gate H Vehicle Integration Authorization` - 3 edges
6. `MOD-TRK Face Tracking (track_id)` - 3 edges
7. `MOD-REC Face Recognition (SFace Candidate)` - 3 edges
8. `MOD-HAL InterlockPort & SimulatorAdapter` - 3 edges
9. `Recognition Engine (MOD-REC)` - 2 edges
10. `Conditional Pass Verdict` - 2 edges

## Surprising Connections (you probably didn't know these)
- `HIGH-003 (Hardware and OEM Decisions BLOCKED)` --conceptually_related_to--> `Environment D (Controlled Vehicle Integration)`  [INFERRED]
  docs/FINAL_DOCUMENTATION_AUDIT.md → AGENTS.md
- `MED-002 (PRD FR-003 Real-Time Cross-Reference)` --references--> `docs/PRD.md (v1.2.0)`  [EXTRACTED]
  docs/FINAL_DOCUMENTATION_AUDIT.md → AGENTS.md
- `MED-001 (ER Diagram vs. SQLite Column Delta)` --references--> `docs/SYSTEM_ARCHITECTURE.md (v1.1.1-provisional)`  [EXTRACTED]
  docs/FINAL_DOCUMENTATION_AUDIT.md → AGENTS.md
- `MED-001 (ER Diagram vs. SQLite Column Delta)` --references--> `docs/TECHNICAL_SPECIFICATION.md (v1.0.1)`  [EXTRACTED]
  docs/FINAL_DOCUMENTATION_AUDIT.md → AGENTS.md
- `Gate H (Controlled Vehicle Integration Approvals)` --references--> `SAFETY-013 (No Unauthorized Vehicle Testing)`  [EXTRACTED]
  docs/FINAL_DOCUMENTATION_AUDIT.md → AGENTS.md

## Hyperedges (group relationships)
- **Start-Only & Running-State Safety Invariants** — agents_safety_001, agents_safety_002, agents_safety_003, agents_safety_004, agents_safety_005 [EXTRACTED 1.00]
- **Computer Vision & Face Tracking Pipeline Modules** — readme_mod_cam, readme_mod_det, readme_mod_trk, readme_mod_qua, readme_mod_aln [EXTRACTED 1.00]
- **Biometric Recognition, Liveness & Session Modules** — readme_mod_enr, readme_mod_rec, readme_mod_liv, readme_mod_sess, agents_mod_auth [EXTRACTED 1.00]
- **Audit Findings Gating Phase Progression** — docs_final_documentation_audit_high_001, docs_final_documentation_audit_high_002, docs_final_documentation_audit_high_003, docs_final_documentation_audit_conditional_pass [EXTRACTED 1.00]
- **Blocked Vehicle Integration Decisions** — docs_decisions_fg_dec_022, docs_decisions_fg_dec_023, docs_decisions_fg_dec_028, docs_decisions_fg_dec_029, docs_decisions_fg_dec_035 [EXTRACTED 1.00]
- **Seven Architecture & Safety PRD Additions** — docs_prd_fr_024, docs_prd_fr_025, docs_prd_fr_026, docs_prd_fr_027, docs_prd_fr_028, docs_prd_fr_029, docs_prd_oq_19 [EXTRACTED 1.00]
- **8-Step Tracked Vision & Auth Pipeline** — docs_technical_specification_mod_cam, docs_technical_specification_mod_det, docs_technical_specification_mod_trk, docs_technical_specification_mod_qua, docs_technical_specification_mod_aln, docs_technical_specification_mod_rec, docs_technical_specification_mod_liv, docs_technical_specification_mod_auth [EXTRACTED 1.00]

## Communities (62 total, 51 thin omitted)

### Community 0 - "Documentation Baseline & Audit"
Cohesion: 0.20
Nodes (9): docs/DECISIONS.md (v1.0.1), AGENTS.md (v1.0.1), docs/IMPLEMENTATION_PLAN.md (v1.0.1), docs/PRD.md (v1.2.0), docs/SYSTEM_ARCHITECTURE.md (v1.1.1-provisional), docs/TECHNICAL_SPECIFICATION.md (v1.0.1), docs/TESTING_AND_VALIDATION.md (v1.0.1), LOW-002 (Missing LICENSE File) (+1 more)

### Community 1 - "Vision & Persistence Modules"
Cohesion: 0.22
Nodes (9): MOD-ALN Face Alignment & Preprocessing, MOD-CAM Camera Manager, MOD-DET Face Detection (YuNet Candidate), MOD-ENR Enrollment Service, MOD-LIV Liveness & Anti-Spoofing, MOD-QUA Frame Quality Assessment, MOD-REC Face Recognition (SFace Candidate), MOD-REPO Operator Repository & SQLite WAL/FULL (+1 more)

### Community 2 - "Core Auth & Orchestration"
Cohesion: 0.29
Nodes (5): Agent 0 (Principal Integrator / Engineering Orchestrator), Agent 1 (Backend and Application Architecture Engineer), ForkliftGuard System, Authorization Engine (MOD-AUTH), ForkliftGuard (README Overview)

### Community 3 - "Authorization FSM & Safety Matrix"
Cohesion: 0.38
Nodes (7): forklift_running 5-State Vehicle Model, Parallel-Only Supervisor Emergency Override & Intact OEM Interlocks, POST /api/authentication/start Disabled in vehicle_prod, MOD-AUTH Deterministic Authorization Engine (11-State FSM), MOD-HAL InterlockPort & SimulatorAdapter, MOD-SESS Session Manager, 15-Rule Safety Validation Matrix (TEST-SAFE-001 to 015)

### Community 4 - "Blocked Vehicle & OEM Decisions"
Cohesion: 0.33
Nodes (6): FG-DEC-028 Supervisor Override Implementation (BLOCKED), FG-DEC-029 Electric Forklift Compatibility (BLOCKED), FG-DEC-035 OEM & Safety Approvals for Vehicle Integration (BLOCKED), Gate H Vehicle Integration Authorization, FR-027 Parallel-Only Supervisor Emergency Override, OQ-19 Electric Forklift Compatibility

### Community 6 - "Blocked Bench Hardware Decisions"
Cohesion: 0.67
Nodes (3): FG-DEC-022 Controller Hardware & Expiry Timer (BLOCKED), FG-DEC-023 Isolated forklift_running Signal (BLOCKED), Gate G Hardware-Bench Approval

### Community 7 - "Raspberry Pi Power & Gate F"
Cohesion: 0.67
Nodes (3): FG-DEC-024 Power-Mgmt Hardware & Backup Battery (OPEN), Gate F Raspberry Pi Readiness, OBJ-05 Raspberry Pi 5 Deployment (Env B)

### Community 8 - "PRD, Decisions & 19-Phase Plan"
Cohesion: 0.67
Nodes (3): Engineering Decision Register (FG-DECISIONS v1.0.1), 19-Phase Implementation Plan (PH-00 to PH-18), ForkliftGuard PRD (v1.2.0)

### Community 9 - "Operator Matching & Enrollment"
Cohesion: 0.67
Nodes (3): All-Enrolled Matching Before Active Status Check, OBJ-01 Registered Active Operator Access Control, Unbounded Operator Enrollment with Permanent Non-Reusable IDs

### Community 10 - "Architecture, Spec & Test Docs"
Cohesion: 0.67
Nodes (3): System Architecture (FG-ARCH-001 v1.1.1-provisional), Technical Specification (FG-TECH-001 v1.0.1), Testing & Validation Strategy (v1.0.1)

### Community 11 - "Recognition & Liveness Engines"
Cohesion: 0.67
Nodes (3): Liveness Engine (MOD-LIV), Recognition Engine (MOD-REC), SFace Face Recognizer Candidate

## Knowledge Gaps
- **80 isolated node(s):** `Environment A (Laptop Prototype)`, `Environment B (Raspberry Pi 5 Deployment)`, `Environment C (Approved Hardware Bench)`, `Environment D (Controlled Vehicle Integration)`, `docs/DECISIONS.md (v1.0.1)` (+75 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 98 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **51 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `MOD-AUTH Deterministic Authorization Engine (11-State FSM)` connect `Authorization FSM & Safety Matrix` to `Vision & Persistence Modules`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `15-Rule Safety Validation Matrix (TEST-SAFE-001 to 015)` (e.g. with `Parallel-Only Supervisor Emergency Override & Intact OEM Interlocks` and `POST /api/authentication/start Disabled in vehicle_prod`) actually correct?**
  _`15-Rule Safety Validation Matrix (TEST-SAFE-001 to 015)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Environment A (Laptop Prototype)`, `Environment B (Raspberry Pi 5 Deployment)`, `Environment C (Approved Hardware Bench)` to the rest of the system?**
  _80 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Why does `MOD-REC Face Recognition (SFace Candidate)` connect `Vision & Persistence Modules` to `Authorization FSM & Safety Matrix`?**
  _High betweenness centrality (0.005) - this node is a cross-community bridge._