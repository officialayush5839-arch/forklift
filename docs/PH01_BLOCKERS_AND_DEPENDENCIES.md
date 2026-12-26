# ForkliftGuard — PH-01 Blockers and Dependencies

**Phase:** `PH-01` — Repository and Development Environment Setup  
**Authorization Status:** **`NOT AUTHORIZED — GATE A PENDING HUMAN APPROVAL`**

---

## 1. Active Hard Blockers Preventing `PH-01` Execution

| Blocker ID | Category | Description | Required Resolution | Owner / Authority |
|---|---|---|---|---|
| `BLK-PH01-01` | Governance Gate | **Gate A is `PENDING HUMAN APPROVAL`** (`0 / 20` formal human `APR-*` approvals recorded; `PH-01` = `NOT AUTHORIZED`). | Record genuine human `APR-*` approvals and explicit Gate A `GO` in `MASTER_APPROVAL_REGISTER.md` and `PHASE_AUTHORIZATION_REGISTER.md`. | Authorized Human Gate A Reviewers |
| `BLK-PH01-02` | Governance (`GATE-REV-01`) | `IMPLEMENTATION_PLAN.md` names `FG-DEC-001`–`011` `APPROVED` for `PH-01`, while `DECISIONS.md` Sec 13 also includes `FG-DEC-027` (`OPEN`) and `FG-DEC-036` (`OPEN`). | Authorized human Gate A disposition clarifying whether `FG-DEC-027`/`036` must be `APPROVED` before `PH-01` or may remain `OPEN`. | Human Gate A Authority |
| `BLK-PH01-03` | Authority (`GATE-REV-02`) | `Ayush; Vipul` are named across Gate A rows without specialist qualification/authority evidence (`AUTHORITY NOT VERIFIED`). | Confirm authority or assign qualified independent specialists (Safety, Electrical, OEM, Cyber, Privacy, Legal, QA). | Project Owner / Governance Authority |

---

## 2. Upstream & Downstream Dependencies

- **Upstream (`PH-00`):** Requires Gate A `GO` and signed `DECISIONS.md` Section 13 checklist.
- **Downstream (`PH-02`–`PH-13`):** `PH-02` (Core Application Foundation) depends on `PH-01` completion; `PH-01`–`PH-03` together feed **Gate B**.
- **Isolated Hardware/OEM Decisions (`Env B/C/D`):** `FG-DEC-022`, `023`, `024`, `028`, `029`, `035` do **not** block `PH-01` (`Env A`) once Gate A passes, and remain strictly isolated to `PH-15`–`PH-18`.

---

## 3. Risks & Unresolved Questions

- **Scope Creep Risk:** Implementing `app/main.py`, `app/config.py`, or CV/DB logic during `PH-01` violates `PH-02`+ boundaries.
- **Unpinned / Unreproducible Env Risk:** Failing to pin exact Python 3.10+ dependencies or omitting `.gitignore` biometric/DB protections violates `PH-01` exit criteria.
- **Open Questions (`OQ-01`–`OQ-19`):** Remain open in `PRD.md` (`v1.2.1`); none are silently resolved during `PH-01` preparation.
