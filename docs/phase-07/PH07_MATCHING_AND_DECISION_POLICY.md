# ForkliftGuard — PH-07 Matching and Decision Policy (`AGENT-05`, Final)

**Document ID:** `FG-PH07-MATCH-001`  
**Phase:** `PH-07`  
**Date:** `2026-12-27`

---

## 1. 1:N Identification vs. 1:1 Verification
`MOD-REC` performs **1:N open-set identification** against **all** enrolled operators (`Active` and `Inactive`) matching `(model_version, preprocessing_version)`. `Pending` and `Removed` operators are excluded by `TemplateRepo.get_all_enrolled_templates()` and can never become recognition candidates.

## 2. Exact Mathematical & Decision Table (`FG-DEC-017` — Remains `OPEN`)
- **Per-Template Similarity:** $s(\hat{p}, \hat{t}) = \text{clip}(\text{float}(\text{np.dot}(\hat{p}, \hat{t})), -1.0, 1.0)$ on validated L2-unit `128-D float32` vectors.
- **Per-Operator Score:** $S(o) = \max_{t \in T(o)} s(\hat{p}, \hat{t})$.
- **Ranking:** Descending sort by $(S(o), o.\text{operator\_id})$ across all `Active` and `Inactive` operators.
- **Provisional `Env A` Parameters (NOT Approved):** $\tau = 0.40$, $\Delta = 0.08$.

| Condition / Case | Candidate Count | $S_1$ vs $\tau$ | Margin ($S_1 - S_2$) vs $\Delta$ | Strongest Operator Status | Outcome (`RecognitionEvidence.outcome`) | `reason_code` |
|---|---|---|---|---|---|---|
| Empty compatible gallery | `0` | N/A | N/A | N/A | `UNKNOWN` | `REC_001` *(or `REC_004` if incompatible templates exist)* |
| Below threshold | $\ge 1$ | $S_1 < \tau$ | Any | `Active` or `Inactive` | `UNKNOWN` | `REC_001` |
| Single eligible operator, at/above threshold | `1` | $S_1 = \tau$ or $S_1 > \tau$ | Margin check bypassed ($S_2 = -1.0$; no 2nd candidate) | `Active` | `MATCH_CANDIDATE` | `None` |
| Single eligible operator, inactive | `1` | $S_1 \ge \tau$ | Margin check bypassed ($S_2 = -1.0$) | `Inactive` | `INACTIVE_MATCH` *(never `MATCH_CANDIDATE`, no `AUT_001`)* | `None` |
| Ambiguous (below margin or equal-score tie $S_1 = S_2$) | $\ge 2$ | $S_1 \ge \tau$ | $S_1 - S_2 < \Delta$ | `Active` or `Inactive` | `AMBIGUOUS` | `REC_002` |
| Exact margin boundary, active | $\ge 2$ | $S_1 \ge \tau$ | $S_1 - S_2 = \Delta$ (inclusive) | `Active` | `MATCH_CANDIDATE` | `None` |
| Above margin, active | $\ge 2$ | $S_1 \ge \tau$ | $S_1 - S_2 > \Delta$ | `Active` | `MATCH_CANDIDATE` | `None` |
| At/above margin, inactive strongest | $\ge 2$ | $S_1 \ge \tau$ | $S_1 - S_2 \ge \Delta$ | `Inactive` | `INACTIVE_MATCH` *(strong inactive match is NEVER discarded to promote 2nd-best active)* | `None` |

- **Inactive-Operator Safety Guarantee:** Both `Active` and `Inactive` operators participate in $S_1$/$S_2$ ranking and ambiguity analysis. A strong `Inactive` match is **never** filtered out or discarded to surface a weaker `Active` candidate, and `INACTIVE_MATCH` is **never** treated as `MATCH_CANDIDATE`.
