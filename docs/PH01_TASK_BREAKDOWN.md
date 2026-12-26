# ForkliftGuard — PH-01 Task Breakdown

**Phase:** `PH-01` — Repository and Development Environment Setup  
**Authorization Status:** **`NOT AUTHORIZED — GATE A PENDING HUMAN APPROVAL`**  
**Source:** [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (`v1.0.4`, Phase 1)

---

## 1. Planned Tasks in Execution Order

*(All implementation tasks below are **`NOT STARTED — GATE A PENDING`** and MUST NOT begin until Gate A `GO` is genuinely recorded.)*

| Task ID | Task Description (per `IMPLEMENTATION_PLAN.md`) | Status | Dependencies | Expected Deliverable / Evidence |
|---|---|---|---|---|
| `PH01-T01` | Inspect existing repository (`docs/`) and verify baseline | `NOT STARTED — GATE A PENDING` | Gate A `GO` | Verified clean `PH-00` baseline |
| `PH01-T02` | Confirm directory structure (`app/`, `models/`, `tests/`, `scripts/`, `data/`, `deployment/`) | `NOT STARTED — GATE A PENDING` | `PH01-T01` | Repository directory scaffold |
| `PH01-T03` | Establish Python 3.10+ virtual environment and dependency pinning (`requirements.txt` / `pyproject.toml`) | `NOT STARTED — GATE A PENDING` | `PH01-T02` | Reproducible Python 3.10+ venv & pinned deps |
| `PH01-T04` | Configure linting/formatting (`ruff`/`black`) and `pytest` runner | `NOT STARTED — GATE A PENDING` | `PH01-T03` | Lint/format config + working `pytest` discovery |
| `PH01-T05` | Configure `.env.example`, `.gitignore` exclusions (`*.db`, `*.sqlite*`, models/images/secrets), `data/` & `models/` conventions, logging conventions, and local setup docs | `NOT STARTED — GATE A PENDING` | `PH01-T03` | `.env.example`, verified `.gitignore`, setup guide |
| `PH01-T06` | Execute `TEST-UNIT-ENV-01` smoke tests & clean-environment reproducibility check | `NOT STARTED — GATE A PENDING` | `PH01-T03`–`T05` | Retained `pytest` & lint logs (`NOT RUN`) |

---

## 2. Agent Responsibilities (Upon Gate A Authorization)

| Agent | Role in `PH-01` | Bounded Responsibility |
|---|---|---|
| `AGENT-01` | Principal Systems Architect | Verify directory structure (`app/`, `models/`, `tests/`, `scripts/`, `data/`, `deployment/`) matches `SYSTEM_ARCHITECTURE.md`. |
| `AGENT-02` | Functional Safety Engineer | Confirm `SAFETY-014` (no fake test claims) and `SAFETY-015` (stop-work authority) and ensure zero hardware/vehicle work. |
| `AGENT-03` | Backend / Software Engineer | Create Python 3.10+ environment, dependency pinning, lint/format/test config, and `.env.example` (no `PH-02` app logic). |
| `AGENT-04` | Computer Vision Engineer | Confirm `models/` directory conventions and `Env A` CV dependency compatibility (no CV implementation yet). |
| `AGENT-05` | Embedded Systems Engineer | Confirm `deployment/` directory placeholder and `Env A` vs `Env B` dependency boundary compatibility. |
| `AGENT-06` | QA / Test Engineer | Configure `pytest` runner and execute `TEST-UNIT-ENV-01` smoke checks with retained evidence. |
| `AGENT-07` | Cybersecurity & Privacy Engineer | Verify `.gitignore` blocks `*.db`, `*.sqlite*`, biometric images/embeddings, and `.env` secrets. |
| `AGENT-08` | Documentation Engineer | Author local setup guide and `PH-01` completion/change records. |
| `AGENT-09` | Independent Adversarial Reviewer | Challenge environment reproducibility, `.gitignore` coverage, and scope boundaries (`PH-01` vs `PH-02`). |
| `AGENT-10` | Final Phase Auditor | Verify `PH-01` acceptance criteria and retained evidence before `PH-02` entry. |

---

## 3. Acceptance Criteria (from `IMPLEMENTATION_PLAN.md`)

1. Clean laptop setup reproduces Python 3.10+ environment from pinned dependencies.
2. Core packages import cleanly and `pytest` smoke tests (`TEST-UNIT-ENV-01`) pass.
3. `.gitignore` blocks DBs, images, embeddings, and `.env` secrets from Git.
4. Zero `PH-02`+ application logic or hardware/vehicle wiring introduced.
