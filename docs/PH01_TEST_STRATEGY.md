# ForkliftGuard — PH-01 Test Strategy

**Phase:** `PH-01` — Repository and Development Environment Setup  
**Authorization Status:** **`NOT AUTHORIZED — GATE A PENDING HUMAN APPROVAL`**  
**Current Execution State:** **`NOT RUN — 0 .py FILES IN REPOSITORY`**  
**Authority:** [TESTING_AND_VALIDATION.md](TESTING_AND_VALIDATION.md) (`v1.0.5`)

---

## 1. Planned Verification Scope for `PH-01`

*(All tests below are **planned specifications only** and MUST NOT be executed until Gate A `GO` is genuinely recorded.)*

| Test / Check ID | Objective | Planned Command (Post-Gate A Only) | Expected Result | Current Status |
|---|---|---|---|---|
| `TEST-UNIT-ENV-01` | Python 3.10+ core package imports and `pytest` discovery smoke check | `pytest tests/ -k env -v` | Exit code `0`; core imports succeed; `pytest` discovers smoke test | **`NOT RUN`** (`GATE A PENDING`) |
| `PH01-CHK-LINT` | Linting and formatting baseline (`ruff` / `black`) | `ruff check .` | Exit code `0`; zero lint errors | **`NOT RUN`** (`GATE A PENDING`) |
| `PH01-CHK-GITIGNORE` | Verify `.gitignore` blocks `*.db`, `*.sqlite*`, biometric images/embeddings, and `.env` secrets | `git check-ignore -v test.db .env data/faces/test.jpg` | All sensitive/generated paths ignored by Git | **`NOT RUN`** (`GATE A PENDING`) |
| `PH01-CHK-REPRO` | Clean virtual environment reproducibility check | Fresh `venv` install from pinned `requirements.txt` / `pyproject.toml` + `TEST-UNIT-ENV-01` | Clean install and smoke test pass without network-runtime surprises | **`NOT RUN`** (`GATE A PENDING`) |

---

## 2. Evidence & Reporting Rules

- Unexecuted tests MUST remain marked `NOT RUN` (`SAFETY-014`).
- Upon Gate A `GO` and `PH-01` execution, full stdout/stderr logs must be retained in `docs/PH01_TEST_EVIDENCE.md` and independently verified by `AGENT-09` and `AGENT-10`.
