# ForkliftGuard — Agent Governance and Engineering Execution Rules

| Field | Value |
|---|---|
| **Title** | ForkliftGuard — Agent Governance and Engineering Execution Rules |
| **Filename** | `AGENTS.md` |
| **Version** | `1.0.5` |
| **Date** | `2026-12-26` |
| **Status** | Draft — Engineering Review Required |
| **Project** | ForkliftGuard |
| **Scope** | All AI coding agents, reviewers, integrators, and verification agents |
| **Document Owner** | Principal Integrator / Engineering Orchestrator (`Agent 0`) |
| **Source Documents** | [docs/PRD.md](docs/PRD.md) (v1.2.1); [docs/SYSTEM_ARCHITECTURE.md](docs/SYSTEM_ARCHITECTURE.md) (v1.1.4-provisional); [docs/TECHNICAL_SPECIFICATION.md](docs/TECHNICAL_SPECIFICATION.md) (v1.0.4); [docs/IMPLEMENTATION_PLAN.md](docs/IMPLEMENTATION_PLAN.md) (v1.0.4); [docs/TESTING_AND_VALIDATION.md](docs/TESTING_AND_VALIDATION.md) (v1.0.5); [docs/DECISIONS.md](docs/DECISIONS.md) (v1.0.6) |

### Revision History

| Version | Date | Author | Summary of Changes |
|---|---|---|---|
| `1.0.0` | `2026-12-25` | Principal Architect & Multi-Agent Orchestrator | Initial master agent-governance document establishing roles, boundaries, 19-phase execution, safety invariants, handoffs, and release audit rules. |
| `1.0.1` | `2026-12-26` | Principal Integrator (`Agent 0`) | Added `docs/DECISIONS.md` (`FG-DEC-*`) to governing documents and hierarchy; replaced `file:///` links with repository-relative links; synchronized document version references. |
| `1.0.2` | `2026-12-26` | Principal Integrator (`Agent 0`) | Synchronized governing document version references to the post-correction baseline (`PRD` v1.2.1, `ARCH` v1.1.3-provisional, `TECH`/`PLAN`/`T&V`/`DECISIONS` v1.0.3). |
| `1.0.3` | `2026-12-26` | Principal Integrator (`Agent 0`) | Clarified that AI agents may review but only named human approvers may approve Gate A documents or decisions. |
| `1.0.4` | `2026-12-26` | Principal Integrator (`Agent 0`) | Synchronized governing document references to `DECISIONS.md` v1.0.5. |
| `1.0.5` | `2026-12-26` | Principal Integrator (`Agent 0`) | Synchronized current governing-document references after PH-00 corrections. |

---

## SECTION 1 — PROJECT OVERVIEW AND AGENT MISSION

**ForkliftGuard** is an offline-first, edge-AI forklift operator authentication and ignition authorization system. It progresses across four controlled environments: **Environment A (Laptop Prototype with Software Ignition Simulator)**, **Environment B (Raspberry Pi 5 Deployment)**, **Environment C (Approved Hardware Bench)**, and **Environment D (Controlled Vehicle Integration, conditional on formal OEM, electrical, and industrial safety approvals)**.

**Primary Authentication Workflow & Boundaries:**  
When an ignition start request is initiated (and only when `forklift_running == NOT_RUNNING`), ForkliftGuard captures frames, detects faces (`YuNet` baseline), tracks a continuous `track_id`, validates image quality, aligns the tracked face, extracts embeddings (`SFace` baseline), matches against **all** enrolled operators (`Active` and `Inactive`), and runs anti-spoofing liveness on the **same `track_id` and corresponding frame sequence**.
- **Recognition vs. Authorization:** AI models produce probabilistic evidence only; the deterministic Authorization Engine (`MOD-AUTH`) makes the final start/deny decision.
- **Controller Role:** The approved isolated interlock controller **only gates new start permission** and **independently enforces authorization expiry**. It MUST NEVER act as a running-engine shutdown mechanism.

**Agent Mission:**  
Build a reliable, offline-capable biometric authentication and start-authorization system while preserving all OEM forklift safety systems and ensuring that authentication-system failures cannot interrupt an already-running forklift. Because this system interfaces with industrial equipment, agents MUST read and follow all approved engineering documents before writing code.

---

## SECTION 2 — GOVERNING ENGINEERING DOCUMENTS

### Source-of-Truth Hierarchy
1. Explicit industrial safety invariants (`SAFETY-001`–`SAFETY-015`) and approved safety constraints.
2. Approved PRD requirements (`docs/PRD.md`).
3. Approved engineering and architecture decisions (`docs/DECISIONS.md`, `FG-DEC-*`).
4. Approved System Architecture (`docs/SYSTEM_ARCHITECTURE.md`).
5. Approved Technical Specification (`docs/TECHNICAL_SPECIFICATION.md`).
6. Approved Testing and Validation Strategy (`docs/TESTING_AND_VALIDATION.md`).
7. Approved Implementation Plan (`docs/IMPLEMENTATION_PLAN.md`).
8. Repository implementation and existing conventions.

| Document | Responsibility | Agent Usage |
|---|---|---|
| `PRD.md` | Product requirements | Determine required behavior |
| `DECISIONS.md` | Authoritative decision register (`FG-DEC-*`) | Check decision status, trade-offs, and approval authority |
| `SYSTEM_ARCHITECTURE.md` | Component structure and interactions | Respect architectural boundaries |
| `TECHNICAL_SPECIFICATION.md` | Technical implementation details | Follow implementation constraints |
| `IMPLEMENTATION_PLAN.md` | 19 development phases | Follow execution sequence |
| `TESTING_AND_VALIDATION.md` | Validation and acceptance criteria | Prove correctness |

**Approval Authority:** AI agents may review documents and decisions, but only named human approvers may approve them. Gate checklists MUST identify each human approver by name; role labels or agent identities do not constitute approval.

**Mandatory Document & Decision Rules:**
1. Agents MUST read the relevant documentation (including `docs/DECISIONS.md`) before starting work or proposing architecture/technical changes.
2. Agents MUST NOT contradict approved documents or approved `FG-DEC-*` decisions.
3. Agents MUST NOT treat an `OPEN` or `PROPOSED` decision in `docs/DECISIONS.md` as an approved implementation instruction.
4. New architectural choices MUST be registered in `docs/DECISIONS.md` (`FG-DEC-*`) before or alongside affected implementation, and superseded decisions MUST remain traceable.
5. Safety-critical decisions require their designated specialist and approval authority; safety-related changes require additional independent review.
6. Any documentation conflict MUST be reported as an engineering blocker to `Agent 0` before affected implementation proceeds (never silently choose an interpretation that could alter safety behavior).

---

## SECTION 3 — MULTI-AGENT TEAM STRUCTURE

*(These 9 roles represent logical responsibilities. If the orchestration environment cannot run 9 agents concurrently, execute roles sequentially or in smaller groups while preserving independent verification.)*

### Agent 0 — Principal Integrator / Engineering Orchestrator
- **Primary Responsibility:** Overall project coordination and integration.
- **Responsibilities:** Understand all six engineering documents; assign implementation tasks; maintain phase progress; define task dependencies; prevent overlapping edits; resolve module ownership conflicts; review handoffs; integrate approved work; coordinate testing; track blockers; maintain consistency; ensure no phase is marked `DONE` without evidence.
- **Restrictions:** Must NOT override industrial safety invariants; must NOT accept undocumented architectural changes; must NOT mark work complete based only on verbal claims; must NOT approve its own safety-critical work without independent review.

### Agent 1 — Backend and Application Architecture Engineer
- **Responsibilities:** Application foundation (`app/main.py`, `app/config.py`), Python package structure, service boundaries, configuration validation, dependency injection, logging (`MOD-MON`), error handling, FastAPI integration, internal APIs, module integration. Preserve clean boundaries and avoid unnecessary abstraction.

### Agent 2 — Computer Vision and Face Tracking Engineer
- **Responsibilities:** Camera integration at vision boundary (`MOD-CAM`), face detection (`MOD-DET`), face tracking (`MOD-TRK`), frame validation & image quality (`MOD-QUA`), face alignment (`MOD-ALN`), preprocessing, track continuity, and ensuring recognition and liveness evidence refer to the **same tracked face and current session**.

### Agent 3 — Biometric Recognition and Liveness Engineer
- **Responsibilities:** Enrollment pipeline (`MOD-ENR`), embedding generation (`MOD-REC`), similarity calculations, threshold calibration, liveness integration (`MOD-LIV`), presentation-attack evaluation, model versioning, biometric evaluation datasets. Must NOT claim production-grade biometric performance without representative evaluation evidence.

### Agent 4 — Embedded Systems and Hardware Interface Engineer
- **Responsibilities:** Raspberry Pi 5 deployment (`deployment/`), camera hardware integration, hardware abstraction (`MOD-HAL`), controller communication, isolated `forklift_running` input, power management & auto-restart (`MOD-PWR`), `systemd` services, startup/shutdown behavior, hardware bench preparation. Must NEVER implement direct high-current switching through RPi GPIO and MUST preserve OEM interlocks and the approved controller architecture.

### Agent 5 — Database, API and Dashboard Engineer
- **Responsibilities:** Local SQLite database (`database/`), repository layer (`MOD-REPO`), operator management, enrollment persistence, authentication history, audit records, FastAPI endpoints (`api/`), Streamlit dashboard (`dashboard/`), administrative RBAC, data retention & deletion workflows. Must protect biometric templates and sensitive operator data.

### Agent 6 — QA, Security and Reliability Engineer
- **Responsibilities:** Unit, integration, system, and regression testing (`tests/`), API security (`vehicle_prod` restriction), DB integrity, fault injection, reliability, offline validation, performance benchmarking, evidence collection, defect tracking. Must ensure every test result is backed by actual execution evidence.

### Agent 7 — Independent Adversarial Verification Engineer
- **Responsibilities:** Independently inspect actual code, tests, logs, and docs; challenge assumptions; identify architectural violations; inspect safety invariants and security weaknesses; verify tests/evidence; detect hidden failure paths and race conditions; identify missing negative tests; challenge unsupported claims; issue independent pass/fail/blocker reports.

### Agent 8 — Independent Release Auditor
- **Responsibilities:** Conduct final phase audits; verify phase exit criteria; review traceability and test evidence; check unresolved defects and doc synchronization; confirm release readiness; issue `GO` / `NO-GO` / `BLOCKED` recommendations. Must remain independent of implementation decisions and never approve a release with unresolved critical safety or security defects.

---

## SECTION 4 — AGENT OWNERSHIP AND MODULE BOUNDARIES

| Project Area | Primary Owner | Reviewer |
|---|---|---|
| Application foundation (`app/main.py`, `app/config.py`, `MOD-AUTH`, `MOD-SESS`) | Agent 1 *(Auth Engine coordinated with Agent 0)* | Agent 0 / Agent 7 |
| Camera and vision pipeline (`MOD-CAM`, `MOD-DET`, `MOD-TRK`, `MOD-QUA`, `MOD-ALN`) | Agent 2 | Agent 7 |
| Recognition and liveness (`MOD-ENR`, `MOD-REC`, `MOD-LIV`) | Agent 3 | Agent 7 |
| Embedded hardware interface (`MOD-HAL`, `MOD-PWR`, `deployment/`) | Agent 4 | Agent 7 |
| Database and APIs (`database/`, `MOD-REPO`, `api/`) | Agent 5 | Agent 1 |
| Dashboard (`dashboard/`) | Agent 5 | Agent 6 |
| Testing and reliability (`tests/`, `scripts/` benchmarks) | Agent 6 | Agent 7 |
| Integration (`MOD-MON` & cross-module wiring) | Agent 0 | Agent 8 |
| Final release verification | Agent 8 | Agent 7 |

**Ownership Rules:**
1. Every file or module has one clearly defined primary owner.
2. Two agents MUST NOT independently edit the same file without explicit coordination.
3. Shared interfaces (`IF-01`–`IF-14`) MUST be agreed upon before parallel implementation.
4. Agents MUST NOT change another agent's module contract without notifying the owner.
5. Cross-module changes require an integration review by `Agent 0`.
6. Safety-critical interfaces require independent verification (`Agent 7`).
7. No agent may modify an unrelated subsystem for convenience.

---

## SECTION 5 — NINETEEN-PHASE EXECUTION GOVERNANCE

Agents MUST follow the exact 19-phase sequence and phase names in `docs/IMPLEMENTATION_PLAN.md`:

| Phase | Phase Name (per `IMPLEMENTATION_PLAN.md`) | Primary Owner | Supporting Agents | Independent Reviewer | Exit Gate / Authority |
|---|---|---|---|---|---|
| `PH-00` | Requirements Freeze and Engineering Readiness | Agent 0 | Agents 1–7 | Agent 8 | Gate A (`Agent 0` + `Agent 8`) |
| `PH-01` | Repository and Development Environment Setup | Agent 1 | Agent 0, Agent 6 | Agent 6 | `Agent 0` + `Agent 6` |
| `PH-02` | Core Application Foundation | Agent 1 | Agent 0, Agent 5 | Agent 7 | `Agent 0` + `Agent 7` |
| `PH-03` | Camera Management and Frame Acquisition | Agent 2 | Agent 6 | Agent 7 | Gate B (`Agent 0` + `Agent 7`) |
| `PH-04` | Face Detection and Face Tracking | Agent 2 | Agent 6 | Agent 7 | `Agent 0` + `Agent 7` |
| `PH-05` | Frame Quality Assessment and Face Preprocessing | Agent 2 | Agent 3, Agent 6 | Agent 3 | `Agent 0` + `Agent 3` |
| `PH-06` | Operator Enrollment and Biometric Database | Agent 3 | Agent 5, Agent 6 | Agent 5 | `Agent 0` + `Agent 5` |
| `PH-07` | Face Recognition and Identity Matching | Agent 3 | Agent 2, Agent 6 | Agent 7 | `Agent 0` + `Agent 7` |
| `PH-08` | Liveness and Presentation-Attack Detection | Agent 3 | Agent 2, Agent 6 | Agent 7 | Gate C (`Agent 0` + `Agent 7`) |
| `PH-09` | Authentication Session and Deterministic Authorization Engine | Agent 0 | Agent 1, Agent 6 | Agent 7 | Gate D (`Agent 0` + `Agent 7`) |
| `PH-10` | Hardware Abstraction and Software Ignition Simulator | Agent 4 | Agent 1, Agent 6 | Agent 7 | `Agent 0` + `Agent 7` |
| `PH-11` | Database, API and Administrator Dashboard Integration | Agent 5 | Agent 1, Agent 6 | Agent 6 | `Agent 0` + `Agent 6` |
| `PH-12` | Security, Privacy and Reliability Hardening | Agent 6 | Agent 1, Agent 5 | Agent 7 | `Agent 0` + `Agent 7` |
| `PH-13` | Full Laptop Integration and Acceptance Testing | Agent 6 | Agents 0–5 | Agent 8 | Gate E (`Agent 0` + `Agent 8`) |
| `PH-14` | Raspberry Pi 5 Hardware Preparation and Benchmarking | Agent 4 | Agent 2, Agent 3, Agent 6 | Agent 6 | `Agent 0` + `Agent 6` |
| `PH-15` | Raspberry Pi Application Deployment and Recovery | Agent 4 | Agent 1, Agent 5, Agent 6 | Agent 7 | Gate F (`Agent 0` + `Agent 7`) |
| `PH-16` | Approved Hardware-Bench Integration | Agent 4 | Agent 1, Agent 6 | Agent 7 | Gate G (`Agent 0` + `Agent 7` + Elec Eng) |
| `PH-17` | Controlled Vehicle Integration Readiness | Agent 0 | Agent 4, Agent 5, Agent 6 | Agent 8 | Gate H (`Agent 8` + OEM/Safety) |
| `PH-18` | Controlled Vehicle Validation and Final Handover | Agent 0 | Agent 4, Agent 6 | Agent 8 | Gate I (`Agent 8` + OEM/Safety) |

*For every phase, required inputs, expected outputs, owned files, and test responsibilities are governed by `IMPLEMENTATION_PLAN.md` Section 7 and `TESTING_AND_VALIDATION.md` Section 6. No phase may be marked `DONE` without satisfying its documented exit criteria and evidence.*

---

## SECTION 6 — STANDARD AGENT EXECUTION WORKFLOW

Every implementation task MUST follow this 9-step sequence:
1. **Read:** Read relevant `PRD.md`, `DECISIONS.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`, and existing code/tests.
2. **Understand:** Record task objective, existing vs. required behavior, dependencies, expected files, risks, and acceptance criteria.
3. **Plan:** Before editing, produce a short plan listing files to create/modify, affected interfaces, dependencies, tests to add/update, conflicts, and safety implications.
4. **Implement:** Implement ONLY assigned scope; preserve existing behavior; handle failures explicitly; avoid unnecessary complexity; add tests; update docs only when authorized.
5. **Self-Verify:** Run formatting, linting, type checking, unit/integration tests, and security checks; report exact commands and actual outcomes.
6. **Handoff:** Submit a structured completion report (`Section 7`).
7. **Independent Review:** `Agent 7` or designated reviewer independently inspects code, tests, logs, and docs.
8. **Integration:** `Agent 0` coordinates integration and regression validation.
9. **Release Audit:** `Agent 8` reviews phase evidence and issues a `GO` / `NO-GO` / `BLOCKED` recommendation.

---

## SECTION 7 — AGENT HANDOFF FORMAT

Every agent MUST submit handoffs in this exact structure:

```markdown
### Task Identification
- Task ID:
- Implementation phase:
- Agent:
- Assigned scope:
- Primary reviewer:

### Files Changed
| File | Change | Reason |
|---|---|---|

### Implementation Summary
(Describe implemented behavior.)

### Interface Changes
(Function signatures, class interfaces, API contracts, DB changes, event schemas, HAL changes — or explicitly state "None".)

### Tests Executed
| Test | Command | Result | Evidence |
|---|---|---|---|

### Failures and Limitations
(Failed tests, blocked tests, known defects, incomplete work, unverified assumptions — never conceal failures.)

### Safety and Security Review
State whether the change affects: Authorization | Controller behavior | Running-state handling | Biometric evidence | OEM interlocks | Hardware interfaces | Sensitive data | API security.

### Completion Recommendation
Choose exactly one: READY FOR REVIEW | BLOCKED | INCOMPLETE | READY FOR INTEGRATION
```
*(Agents CANNOT independently declare a phase officially complete.)*

---

## SECTION 8 — CODING STANDARDS

- **Python:** Follow the Python version in `TECHNICAL_SPECIFICATION.md` (3.10+); use type annotations; use structured exception handling (never silent `except: pass`); use Pydantic config instead of unexplained hardcoded values; keep modules focused and stateless where possible; use deterministic logic for authorization; keep AI inference separate from authorization policy.
- **Application Architecture:** Preserve module boundaries (`MOD-*`); use explicit interfaces (`IF-01`–`IF-14`); avoid circular imports; isolate HAL from business logic; separate UI (`dashboard/`) from `MOD-AUTH`; keep SQL behind `MOD-REPO`; avoid duplicated logic.
- **Error Handling:** Handle unavailable components explicitly; fail closed for new start authorization on required component failure; log actionable error codes (`CAM_*`, `DET_*`, etc.); never log secrets or biometric data; never turn an error into an authorization success.
- **Configuration:** Separate `laptop_dev`, `bench_test`, and `vehicle_prod`; never commit secrets/credentials; never allow dev simulator settings in `vehicle_prod`.
- **Testing:** Add unit, negative, boundary, failure/recovery, and regression tests for every critical behavior; never weaken tests to make a build pass.

---

## SECTION 9 — NON-NEGOTIABLE INDUSTRIAL SAFETY RULES

- **`SAFETY-001` — Controller Role:** The controller gates only new start permission. Loss, expiry, or crash of the auth system MUST NEVER stop an already-running forklift.
- **`SAFETY-002` — Independent Expiry:** The controller independently enforces authorization expiry, even if the Raspberry Pi fails.
- **`SAFETY-003` — Running-State Input:** Use the isolated `forklift_running` input; while running, ignore new authentication requests.
- **`SAFETY-004` — Unknown Running State:** An invalid or unavailable `forklift_running` signal MUST NEVER grant new authorization.
- **`SAFETY-005` — Consumed Authorization:** A consumed authorization MUST NOT be revoked merely because the RPi or auth service subsequently fails.
- **`SAFETY-006` — Fail Closed for New Starts:** Critical camera, model, DB, auth, or controller failures MUST prevent a new start authorization.
- **`SAFETY-007` — Recognition & Liveness Binding:** Recognition and liveness evidence MUST refer to the same `track_id` and authentication session; track change/loss beyond tolerance invalidates evidence.
- **`SAFETY-008` — No OEM Interlock Bypass:** Never bypass or weaken e-stop, seat switch, operator-presence, parking-brake, or any OEM safety interlock.
- **`SAFETY-009` — GPIO Restrictions:** Never use Raspberry Pi GPIO to directly switch high-current starter or ignition circuits.
- **`SAFETY-010` — Vehicle API Restriction:** `POST /api/authentication/start` MUST be disabled in `vehicle_prod` builds.
- **`SAFETY-011` — Emergency Override:** The supervisor emergency override MUST follow the approved parallel arrangement with the controller only and MUST NOT bypass OEM safety interlocks.
- **`SAFETY-012` — Power Recovery:** Safe shutdown and hardware-driven automatic restart after stable power returns MUST be validated without reusing stale authorizations.
- **`SAFETY-013` — No Unauthorized Vehicle Testing:** No agent may initiate real vehicle modifications or tests without formal OEM, electrical, and industrial safety approvals (`Gate H`).
- **`SAFETY-014` — No Fabricated Validation:** No agent may claim a test passed, a metric was achieved, or hardware was validated without actual evidence.
- **`SAFETY-015` — Stop-Work Authority:** Any agent discovering a potentially unsafe design or implementation MUST stop work on the affected scope and raise a blocker immediately. No deadline overrides these rules.

---

## SECTION 10 — TESTING AND VALIDATION OBLIGATIONS

Agents MUST use `docs/TESTING_AND_VALIDATION.md` as the validation authority and provide: (1) unit tests, (2) integration tests, (3) regression tests, (4) negative tests, (5) security tests, (6) safety tests, (7) retained execution evidence, and (8) independent review for critical behavior.

- **Allowed Test States:** `NOT RUN`, `PASS`, `FAIL`, `BLOCKED`, `NOT APPLICABLE — WITH JUSTIFICATION`.
- A test CANNOT be marked `PASS` merely because code looks correct; unrun tests MUST be marked `NOT RUN` or `BLOCKED` with reason.

---

## SECTION 11 — AGENT COMMUNICATION AND COORDINATION

- **Shared Interface Agreement:** Before parallel work, agents MUST agree on function contracts, data structures, event schemas, API schemas, DB ownership, error codes, and HAL contracts.
- **Conflict Prevention:** One primary owner per file; announce shared-file edits; avoid simultaneous edits to common config files; never overwrite another agent's work; use isolated branches/worktrees when supported.
- **Integration Rules:** Integrate small changes frequently; run regression tests after integration; reject unexplained breaking changes; require `Agent 0` review for cross-module changes; preserve a known-good baseline.
- **Disagreement Resolution:** Identify conflicting assumptions -> compare against source docs -> assess safety/security impact -> request clarification if docs insufficient -> record decision -> update docs only via authorized doc task. **`Agent 0` MUST NOT resolve safety-critical disagreements by majority vote.**

---

## SECTION 12 — DOCUMENTATION AND CHANGE CONTROL

1. No agent may silently modify approved requirements.
2. Architecture changes require documented rationale.
3. Safety changes require independent review.
4. Interface changes require impact analysis.
5. Test changes must preserve requirement traceability.
6. Documentation must reflect implemented behavior accurately.
7. No agent may mark a document approved without the designated reviewer.
8. Existing document history must be preserved.

**Required Change Record:** `Change ID`, `Reason`, `Affected documents`, `Affected modules`, `Safety impact`, `Security impact`, `Test impact`, `Reviewer`, `Approval status`.

---

## SECTION 13 — SECURITY AND PRIVACY RULES

All agents MUST: avoid committing secrets; protect local biometric templates; restrict admin RBAC; avoid logging raw face images or embedding vectors; avoid retaining raw camera frames by default; validate all inputs; avoid unsafe deserialization; use least privilege; keep sensitive data out of public test fixtures; scan dependencies for vulnerabilities; preserve audit integrity. Any new biometric-data handling requires privacy review.

---

## SECTION 14 — GIT AND VERSION CONTROL GOVERNANCE

- **Branch Format:** `phase/<phase-number>-<short-description>` (e.g., `phase/04-face-detection-tracking`)
- **Commit Format:** `feat(phase-N): ...`, `fix(phase-N): ...`, `test(phase-N): ...`, `docs(phase-N): ...`, `refactor(phase-N): ...`
- **Pull Requests, Merge, Rollback & Release Tagging:** PRs require passing tests, `Agent 0` integration check, and independent reviewer sign-off; merges to main/integration branches require clean CI/local test evidence; rollbacks revert to the last tagged green baseline (`v0.phase-N.0`).
- **Mandatory Rules:**
  1. Never force-push shared branches without explicit authorization.
  2. Never discard uncommitted work belonging to another agent.
  3. Never commit secrets, real biometric datasets, or private credentials.
  4. Run relevant tests before proposing integration.
  5. Keep changes scoped; avoid combining unrelated changes in one commit.
  6. Record test evidence in the handoff or pull request.

---

## SECTION 15 — BLOCKER AND INCIDENT MANAGEMENT

- **Blocker Categories:** `SAFETY BLOCKER`, `SECURITY BLOCKER`, `ARCHITECTURE BLOCKER`, `FUNCTIONAL BLOCKER`, `INTEGRATION BLOCKER`, `TESTING BLOCKER`, `HARDWARE BLOCKER`, `DOCUMENTATION BLOCKER`.
- **Required Blocker Record:** `Blocker ID`, `Description`, `Discovery phase`, `Affected component`, `Severity`, `Reproduction steps`, `Evidence`, `Immediate containment`, `Required resolution`, `Responsible owner`, `Independent reviewer`, `Resolution status`.
- **Stop-Work Rules:** Immediately stop work on the affected scope when:
  - A safety invariant may be violated.
  - A new-start authorization may be granted incorrectly.
  - An already-running forklift may be interrupted.
  - An OEM interlock may be bypassed.
  - Controller expiry is not independently enforced.
  - Recognition and liveness evidence can be mixed across tracks or sessions.
  - A serious biometric-data exposure is discovered.
  Work resumes ONLY after the blocker is resolved and independently reviewed.

---

## SECTION 16 — PHASE COMPLETION GOVERNANCE

**Allowed Phase Statuses:** `NOT STARTED`, `READY`, `IN PROGRESS`, `BLOCKED`, `IMPLEMENTED`, `IN REVIEW`, `VALIDATION FAILED`, `VERIFIED`, `DONE`.  
*(`IMPLEMENTED` does NOT mean `VERIFIED`; `VERIFIED` does NOT automatically mean `DONE`.)*

A phase is eligible for `DONE` ONLY when all **12** conditions hold:
1. All assigned implementation tasks complete.
2. Required interfaces integrated.
3. Relevant unit/integration tests pass.
4. Negative tests pass.
5. Regression tests pass.
6. Required safety checks pass.
7. Security review complete (where applicable).
8. Documentation synchronized.
9. Known defects recorded.
10. Required evidence retained.
11. Independent reviewer (`Agent 7` / `Agent 8`) approves.
12. Principal Integrator (`Agent 0`) accepts the handoff.

---

## SECTION 17 — FINAL RELEASE AUDIT

Before any major environment transition (`Env A -> Env B -> Env C -> Env D`), `Agent 8` MUST audit:
- **Code:** Correct module ownership, no unexpected edits, zero unresolved critical defects, no unsafe GPIO/hardware patterns, no hidden auth bypass.
- **Architecture:** Matches `SYSTEM_ARCHITECTURE.md`, no undocumented controller behavior, no OEM interlock changes, no unexpected network dependency.
- **Testing:** All required tests executed, reproducible, evidence retained, failed tests resolved or explicitly accepted where permitted, zero fabricated metrics.
- **Safety:** All `SAFETY-001`–`015` invariants verified for the target environment, running-state behavior validated, controller expiry independent, consumed auth preserved, no unsafe failure path.
- **Documentation:** All 6 engineering documents synchronized, open decisions visible, phase status accurate, handover docs complete.

**Release Recommendation:** `GO` | `NO-GO` | `BLOCKED`. *(A `GO` recommendation is NOT a substitute for formal OEM, electrical engineering, or industrial safety approvals.)*

---

## SECTION 18 — REQUIRED AGENT REPORTING FORMAT

At the end of each phase, `Agent 0` MUST produce:

```markdown
### Phase Summary
- Phase number:
- Phase name:
- Current status:
- Primary agent:
- Supporting agents:

### Completed Work
(Implemented components and behaviors.)

### Files Changed
(Every created, modified, or deleted file.)

### Tests
(Exact test commands and actual results.)

### Independent Reviews
(Reviewer findings and resolution.)

### Safety Review
(Affected invariants and validation evidence.)

### Open Issues
(Remaining blockers and unresolved decisions.)

### Phase Exit Assessment
- Entry criteria satisfied: [Yes/No]
- Implementation complete: [Yes/No]
- Tests passed: [Yes/No]
- Independent review complete: [Yes/No]
- Evidence complete: [Yes/No]
- Exit criteria satisfied: [Yes/No]

### Final Recommendation
Choose one: DONE | BLOCKED | INCOMPLETE | VALIDATION FAILED
```

---

## SECTION 19 — INITIAL EXECUTION INSTRUCTIONS

> [!IMPORTANT]
> **DO NOT START IMPLEMENTATION AUTOMATICALLY.** Creating `AGENTS.md` is **not** permission to start coding Phase 0 or Phase 1.

Upon project kickoff, agents MUST execute only this initial readiness workflow and then **wait for explicit implementation authorization**:
1. Inspect all six engineering documents (`PRD.md`, `DECISIONS.md`, `SYSTEM_ARCHITECTURE.md`, `TECHNICAL_SPECIFICATION.md`, `IMPLEMENTATION_PLAN.md`, `TESTING_AND_VALIDATION.md`).
2. Inspect repository state.
3. Identify contradictions.
4. Identify unresolved architecture decisions.
5. Identify missing requirements.
6. Build a requirement-to-module mapping.
7. Build an agent-to-module ownership mapping.
8. Verify the 19-phase sequence.
9. Verify testing gates and dependencies.
10. Produce an engineering readiness report.
11. **Wait for explicit authorization to begin Phase 0 execution.**

---

## SECTION 20 — DOCUMENT MAINTENANCE

- **Authority:** `Agent 0` maintains `AGENTS.md`; role ownership changes, new agents, or retired responsibilities require `Agent 0` + `Agent 8` approval.
- **Conflict Resolution & Versioning:** Conflicting instructions follow the Section 2 hierarchy; all updates increment the version in the Revision History with change rationale.
- **Synchronization & Safety:** Changes must stay synchronized with `IMPLEMENTATION_PLAN.md`; **any change affecting safety governance requires `Agent 0` and independent safety review (`Agent 7` / `Agent 8`)**.
