# ForkliftGuard — PH-07 Recognition Architecture (`AGENT-03`, Revised)

**Document ID:** `FG-PH07-ARCH-001`  
**Phase:** `PH-07` (`MOD-REC`)  
**Date:** `2026-12-27`

---

## 1. Component Responsibility & File Ownership

| Responsibility | Owner Component | Planned File |
|---|---|---|
| Backend initialization & offline load | `SFaceBackend.load()` / `FakeRecognitionBackend` | `app/recognition/backend.py` |
| Model SHA-256 checksum validation | `SFaceBackend.load()` via `compute_file_sha256` | `app/recognition/backend.py` |
| Feature extraction (`112x112` BGR -> `128-D`) | `SFaceBackend.extract_raw()` / `FaceRecognizer.extract()` | `app/recognition/backend.py`, `service.py` |
| Embedding validation & L2 normalization | `validate_and_normalize_embedding()` | `app/recognition/validator.py` |
| Template retrieval & at-rest protection | `TemplateRepo` & `TemplateProtectorProtocol` (`PH-06` `MOD-REPO`) | `app/database/repositories.py` (reused) |
| 1:N Cosine matching & $S_1$/$S_2$ margin | `IdentityMatcher.match()` | `app/recognition/matcher.py` |
| Recognition decision & step validation | `FaceRecognizer.evaluate()` / `recognize_step()` | `app/recognition/service.py` |
| Cleanup & resource release | `SFaceBackend.close()` / `FaceRecognizer.close()` | `app/recognition/backend.py`, `service.py` |

## 2. Recognition-Domain Outcomes & Error Codes (No `AUT_001` Auth Semantics)
- **Recognized Active Candidate:** `RecognitionEvidence(outcome="MATCH_CANDIDATE", candidate_status="Active", reason_code=None)`
- **Inactive Operator Candidate:** `RecognitionEvidence(outcome="INACTIVE_MATCH", candidate_status="Inactive", reason_code=None)` *(PH-09 `MOD-AUTH` maps this to auth denial; `MOD-REC` emits no `AUT_*` codes)*
- **Unknown Identity / No Enrolled Templates:** `RecognitionEvidence(outcome="UNKNOWN", candidate_operator_id=None, reason_code="REC_001")`
- **Ambiguous Identity / Equal-Score Tie:** `RecognitionEvidence(outcome="AMBIGUOUS", candidate_operator_id=None, reason_code="REC_002")`
- **Incompatible Templates (`count_mismatched_templates() > 0` with 0 compatible) / Version Mismatch:** `RecognitionError("REC_004")`
- **Invalid Embedding / Model Unavailable / Corrupt Model:** `RecognitionError("REC_003")`
- **Database Unavailable / Corrupt Template:** `DatabaseError("DB_001")` / `DatabaseError("DB_002")` propagated fail-closed.
- **Protocol Parity:** `FaceRecognizer` implements both `extract(aligned) -> tuple[np.ndarray, str]` (`EmbeddingExtractorProtocol`) and `extract_embedding(aligned) -> np.ndarray` (`TECH` Sec 5.6).
