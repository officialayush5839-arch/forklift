# ForkliftGuard — Local Development Setup Guide (`Environment A`)

**Phase:** `PH-01` — Repository and Development Environment Setup  
**Scope:** Laptop prototype (`laptop_dev` profile) only. Zero physical forklift or GPIO hardware is used.

---

## 1. Prerequisites

- **OS:** Windows 10/11, Linux, or macOS
- **Python:** `3.10+`
- **Git:** Installed and on `PATH`

---

## 2. Virtual Environment & Dependency Installation

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

*(On Linux/macOS: `source .venv/bin/activate`)*

---

## 3. Repository Conventions (`PH-01`)

| Directory | Purpose | Git Tracking Policy |
|---|---|---|
| `app/` | Application source modules (`PH-02`+) | Tracked |
| `tests/` | Automated `pytest` suite | Tracked |
| `models/` | Local ONNX/CV model weights (`TBD` in later phases) | `.gitkeep` tracked; model binaries ignored if added locally |
| `data/` | Local SQLite DB (`fg.db`), WAL/SHM, and test fixtures | `.gitkeep` tracked; `data/*` ignored (`*.db`, `*.npy`, faces) |
| `scripts/` | Benchmarking and utility scripts (`PH-14`+) | Tracked |
| `deployment/` | Raspberry Pi 5 `systemd` / setup artifacts (`PH-15`) | Tracked |
| `docs/` | Governing specifications, decisions, and audit records | Tracked |

### Environment Configuration
1. Copy `.env.example` to `.env`:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Keep `FG_BUILD_PROFILE=laptop_dev` for all `Environment A` work. Never commit `.env` or any real credentials.

### Logging Conventions
- Structured JSON/key-value logging will be implemented in `MOD-MON` (`PH-02`).
- Logs MUST NEVER record raw face images, embedding vectors, passwords, or tokens (`AGENTS.md` Sec 13).

---

## 4. Verification Commands (`PH-01`)

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check .
.\.venv\Scripts\python.exe -m black --check .
```
