# ForkliftGuard — PH-09 Change & Ambiguity Register (`AGENT-09`)

**Document ID:** `FG-PH09-CHG-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

| ID | Topic | Canonical Reference | Issue / Ambiguity | Disposition |
|---|---|---|---|---|
| `PH09-BLK-01` | **`Gate C` (`PH-07`/`PH-08`) Partial Validation Dependency** | `IMPLEMENTATION_PLAN.md` Phase 9 (`Prerequisites: Gate C`), `PHASE_AUTHORIZATION_REGISTER.md` | `PH-07` (`FAR/FRR/ROC/EER` deferred) and `PH-08` (physical spoof trials & `APCER/BPCER` deferred) hold `PARTIAL VALIDATION PASS`, not `Gate C GO`. | **OPEN / UNRESOLVED — IMPLEMENTATION BLOCKED:** Neither alternative has occurred yet (a pending waiver is **not** an approved waiver). Before PH-09 implementation, the human owner must record one of: (a) **Gate C complete** (`PH-07` biometric evaluation + `PH-08` physical PAD validation completed and accepted), OR (b) **Waiver approved** (explicit human owner approval for `Env A` prototype-only PH-09 implementation, with no production-security or PAD-accuracy claims). |
| `PH09-AMB-01` | `MOD-HAL` deferred to `PH-10` | `TECH` Sec `5.10` vs `PLAN` Phase 10 | `MOD-AUTH` checks `forklift_running` and `ControllerHealth`, while `MOD-HAL` (`InterlockPort`) is deferred to `PH-10`. | Define minimal `RunningStateProvider` / `ControllerHealthProvider` protocols in `app/authentication/contracts.py`; wire `SimulatorAdapter` in `PH-10`. |
| `PH09-AMB-02` | Provisional timing & $K$-of-$N$ params | `TECH` Sec `5.10`–`5.11` (`TBD`) | `K`, `N`, `ttl_seconds`, `max_wait_s`, `cooldown_s` are `TBD`. | Use provisional `Env A` defaults (`k=3`, `n=5`, `ttl=15.0s`, `max_wait=10.0s`, `cooldown=2.0s`) clearly marked provisional. |
| `PH09-AMB-03` | Uncommitted `PH-04`–`PH-08` baseline | Repository state | Prior phases remain uncommitted on `master`. | **Required before PH-09 implementation:** Owner must establish a recoverable baseline (commit `PH-04`–`PH-08` + `PH-09` planning docs or tag `ph08-baseline`) so `PH-09` code never mixes with prior phase changes. |
