# ForkliftGuard — PH-09 Decision Register (`AGENT-09`)

**Document ID:** `FG-PH09-DEC-001`  
**Phase:** `PH-09`  
**Date:** `2026-12-27`

---

| Decision ID | Question | Options | Safety / Privacy Impact | Status |
|---|---|---|---|---|
| `FG-DEC-033` / `PH09-ENV-A` | Provisional $K$-of-$N$, `max_wait_s`, `ttl_seconds`, `cooldown_s` | Provisional `Env A` (`3/5`, `10s`, `15s`, `2s`) vs calibrated vehicle values | Governs timeout `DENIED` vs unused `EXPIRED` | `OPEN` (Provisional `Env A` only) |
| `PH09-GATE-C-WAIVER` | Proceed with `PH-09` using provisional `PH-07`/`PH-08` (`PARTIAL VALIDATION PASS`) vs hold for `Gate C` | Hold for full biometric/PAD trials vs prototype-only staged waiver | Prevents treating prototype auth as production-certified PAD | `OPEN` (**Owner Decision Required**) |
| `FG-DEC-026` / `027` | Template protection & audit retention | Preserved from `PH-06`–`PH-08` | Zero raw images/embeddings in `AuthenticationEvents` | `OPEN` |
