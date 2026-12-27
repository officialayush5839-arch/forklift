# ForkliftGuard — PH-07 Decision Register (`AGENT-09`)

**Document ID:** `FG-PH07-DEC-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

| Decision ID | Title & Question | Options & Trade-Offs | Safety / Privacy / Compat Impact | Status & Recommendation |
|---|---|---|---|---|
| `FG-DEC-013` | Face recognition model selection (SFace vs ArcFace) | SFace (`cv2.FaceRecognizerSF`, 128-D, zero new deps, `112x112` aligned) vs ArcFace (512-D, heavier). | `112x112` parity with `CANONICAL_5PT_112`; SFace pairs natively with YuNet. | `PROPOSED` (Recommend SFace for `Env A`; keep open for `PH-14` RPi benchmark) |
| `FG-DEC-017` | Recognition threshold ($\tau_{sim}$) & margin ($\Delta_{margin}$) | Empirical ROC/DET operating point vs provisional `0.40` / `0.08`. | Governs FAR vs FRR & ambiguity rejections. | `OPEN` (Provisional `Env A` only; calibrate with extended impostor set) |
| `FG-DEC-025` | DB backup & recovery strategy | Local encrypted backup trigger vs cron. | Preserves template/audit durability. | `PROPOSED` (Deferred to `PH-12`) |
| `FG-DEC-026` | Biometric template encryption at rest | SQLCipher vs app-level AES-GCM (`TemplateProtectorProtocol`). | Protects persisted embeddings. | `OPEN` (`Env A` placeholder only; no encryption claim) |
| `FG-DEC-027` | Consent & retention policy | Configurable log retention + template purge rules. | Governs privacy compliance. | `OPEN` (Legal/privacy review in `PH-17`) |
