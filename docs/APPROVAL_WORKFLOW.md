# ForkliftGuard — Approval Workflow and Record Standard

**Document ID:** `FG-APR-WF-001`  
**Date:** `2026-12-26`  
**Status:** Active Governance Procedure (`PH-00` Prepared; **0 Approvals Executed**)  
**Governing References:** [AGENTS.md](../AGENTS.md) (`v1.0.5`), [DECISIONS.md](DECISIONS.md) (`v1.0.6`), [MASTER_APPROVAL_REGISTER.md](MASTER_APPROVAL_REGISTER.md)  

---

## Section 1 — End-to-End Approval Workflow

Every document, decision (`FG-DEC-*` / `FG-SAFE-*`), safety validation (`SAFETY-001`–`015`), and phase authorization (`PH-00`–`PH-18`) MUST follow this 9-step lifecycle without shortcuts:

1. **Prepare Document or Decision:** Author/update the target artifact or `FG-DEC-*` record with explicit technical scope, safety impact, and dependencies; verify consistency against the Source-of-Truth hierarchy ([AGENTS.md](../AGENTS.md) Sec 2).
2. **Identify Responsible Authority:** Determine which of the 10 approval categories apply (Document, Architecture, Safety, Technical, Product, Test & Verification, Hardware/OEM, Cybersecurity/Privacy, Licensing, Phase Execution) and which specialist role holds authority ([DECISIONS.md](DECISIONS.md) Sec 10).
3. **Assign a Real Human Approver:** Record the verified name and confirmed qualification/authority of the human approver (AI agents are NEVER approvers; unverified names remain `PENDING` per `GATE-REV-02`).
4. **Submit Evidence Package:** Assemble the exact required evidence (reviewed file versions, schematics, calibration datasets, `pytest` execution logs, or legal/OEM letters).
5. **Record Independent Review:** Designated specialist reviewer(s) and `Agent 7` (for safety/security-critical items) execute independent inspection and record any findings.
6. **Record Disposition (Approval, Conditional Approval, or Rejection):** The named human approver issues an explicit traceable confirmation (`APR-XXX`) stating `APPROVED`, `CONDITIONALLY APPROVED` (with binding conditions), or `REJECTED` (with required remediation).
7. **Update Master Approval Register & Changelog:** Append the dated record to [MASTER_APPROVAL_REGISTER.md](MASTER_APPROVAL_REGISTER.md) (updating Section 6 Approval History) and append a corresponding entry to [APPROVAL_REGISTER_CHANGELOG.md](APPROVAL_REGISTER_CHANGELOG.md) without overwriting prior records.
8. **Verify Dependent Gate Requirements:** Confirm all prerequisite checklist rows (`Gate A`–`Gate I`) and safety rules (`SAFETY-001`–`015`) are satisfied with zero open critical blockers.
9. **Record Resulting Phase Authorization:** Update [PHASE_AUTHORIZATION_REGISTER.md](PHASE_AUTHORIZATION_REGISTER.md) for the specific target phase only (never bulk-authorizing downstream phases).

---

## Section 2 — Non-Negotiable Governance Rules

1. **No AI Self-Approval:** AI agents may verify formatting, cross-references, and automated checks, but cannot sign off Gate A–I, safety rules, or engineering decisions.
2. **No Cross-Category Substitution:** Product Owner acceptance never substitutes for Electrical Engineering, Industrial Safety, Cybersecurity, Legal, or OEM approval.
3. **No Hardware or Safety Shortcuts:** Conditional approvals MUST NEVER weaken or defer `SAFETY-001`–`015` (start-permission-only controller, independent TTL, isolated `forklift_running`, intact OEM interlocks, parallel-only override, no direct GPIO high-current switching, `vehicle_prod` API restriction, same-track binding).
4. **Audit Integrity:** Never invent signatures, meeting minutes, dates, test results, or review IDs. Missing fields remain `NOT YET REVIEWED`, `NOT YET RECORDED`, or `NOT ASSIGNED — HUMAN APPROVER REQUIRED`.
5. **Staged Human Approval Timing (`Env A` vs. `Env B/C/D`):** Per Project Owner direction (`2026-12-26`), `Environment A` laptop/software prototype phases (`PH-01`–`PH-13`) may proceed without prior formal human `APR-*` records. Absence of a formal `APR-*` record does not block `Env A` software development, **but** genuine human `APR-*` approvals from verified specialist/external authorities remain **strictly mandatory** before `Environment B/C/D` hardware, electrical, OEM, functional-safety, and vehicle-integration gates (`PH-14`–`PH-18`, Gates F–I).

---

## Section 3 — Standard Approval Record Template

*(To record a real human approval, copy this template into the target review log / Gate dossier and complete every field with verifiable evidence before updating [MASTER_APPROVAL_REGISTER.md](MASTER_APPROVAL_REGISTER.md).)*

```markdown
**Approval Record ID:** APR-[unique ID, e.g., APR-GA-001]

**Related Document / Decision ID:** [e.g., docs/PRD.md v1.2.1 or FG-DEC-006]

**Approval Category:** [Document | Architecture | Safety | Technical | Product | Test & Verification | Hardware/OEM | Cybersecurity/Privacy | Licensing | Phase Execution]

**Approving Authority:** [Required specialist role per DECISIONS.md / MASTER_APPROVAL_REGISTER.md]

**Named Human Approver:** [Full verified human name + confirmed role qualification]

**Review Date:** [YYYY-MM-DD]

**Evidence Reviewed:** [Exact file versions, commit/hash, schematic ID, test log path, or OEM dossier reference]

**Review Outcome:** [APPROVED | CONDITIONALLY APPROVED | REJECTED] *(Note: Gate A–I gate outcomes strictly use GO | NO-GO | BLOCKED)*

**Conditions / Limitations:** [Mandatory conditions or "None"]

**Approval Reference:** [Signed PDF / institutional ticket / traceable email / signed meeting minutes ID]

**Approver Confirmation:** [Verifiable human confirmation statement / signature reference]

**Recorded By:** [Name/role recording the entry into MASTER_APPROVAL_REGISTER.md]

**Related Phase / Gate:** [e.g., PH-00 / Gate A]
```
