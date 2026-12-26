# ForkliftGuard — PH-02 Task Breakdown

**Phase:** `PH-02` — Core Application Foundation (`Environment A`)  
**Source:** [IMPLEMENTATION_PLAN.md](IMPLEMENTATION_PLAN.md) (`v1.0.4`, Phase 2), [TECHNICAL_SPECIFICATION.md](TECHNICAL_SPECIFICATION.md) (`v1.0.4`, Sec 8, 10, 11, 12)

| Task ID | Description | Requirements / Decisions | Safety Rules | Dependencies | Target Files |
|---|---|---|---|---|---|
| `PH02-T01` | Domain exceptions & module interface protocols (`DatabaseHealthHook`, `LoggerProtocol`) | `TECH` Sec 11 (`DB_001`, `CFG_001`) | `SAFETY-006` | `PH-01` | `app/exceptions.py`, `app/interfaces.py` |
| `PH02-T02` | Pydantic `BaseSettings` config with fail-closed `vehicle_prod` validation | `FG-DEC-009`, `TECH` Sec 10 | `SAFETY-010` | `PH02-T01` | `app/config.py`, `tests/test_config.py` (`TEST-UNIT-CFG-01`) |
| `PH02-T03` | `MOD-MON` structured JSON logger with case-insensitive recursive & exception redaction | `FG-DEC-010`, `TECH` Sec 12 | `SAFETY-014` | `PH02-T01` | `app/logging.py`, `tests/test_logging.py` (`TEST-UNIT-LOG-01`) |
| `PH02-T04` | Read-only bounded SQLite health check (`check_sqlite_health`) with URL-encoded URI | `TECH` Sec 8, Sec 9 | `SAFETY-006` | `PH02-T01` | `app/main.py` |
| `PH02-T05` | FastAPI `create_app`, lifespan, `GET /api/health` (`200`/`503`), sanitized `500`, no dev start route | `TECH` Sec 8, `FG-DEC-009` | `SAFETY-006`, `SAFETY-010` | `PH02-T02`–`T04` | `app/main.py`, `tests/test_app_health.py` (`TEST-INT-010`) |
| `PH02-T06` | Run full `PH-01` regression + `PH-02` tests + `ruff` + `black` | `TESTING_AND_VALIDATION.md` | `SAFETY-014` | `PH02-T05` | `docs/PH02_TEST_EVIDENCE.md` |
| `PH02-T07` | Specialist reviews, independent adversarial audit (`AGENT-12`), final verification (`AGENT-13`) | `AGENTS.md` Sec 16 | `SAFETY-014`, `SAFETY-015` | `PH02-T06` | `docs/PH02_*.md` |
