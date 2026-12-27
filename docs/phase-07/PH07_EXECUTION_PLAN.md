# ForkliftGuard — PH-07 Execution Plan (`AGENT-09`)

**Document ID:** `FG-PH07-PLAN-001`  
**Phase:** `PH-07` — Face Recognition (`MOD-REC`)  
**Environment:** `Env A` — Laptop Software Prototype  
**Date:** `2026-12-27`  
**Status:** `AWAITING HUMAN OWNER APPROVAL (PLANNING ONLY)`

---

## 1. Planned File Change Table (Post-Approval Only)

| File | Action | Responsibility | Dependencies | Tests |
|---|---|---|---|---|
| `app/config.py` | Modify | Add provisional `recognition_model_path`, `recognition_model_sha256`, `recognition_similarity_threshold`, `recognition_margin_threshold`, `recognition_model_version` | `Pydantic BaseSettings` | `TEST-UNIT-REC-01` |
| `app/recognition/contracts.py` | Create | `RecognitionError` (`REC_001`–`004`), `RecognitionOutcome`, `RecognitionConfig`, `RecognitionEvidence`, `RecognitionBackend` | `ForkliftGuardError` | `TEST-UNIT-REC-01` |
| `app/recognition/backend.py` | Create | `SFaceBackend` (SHA-256 verified `cv2.FaceRecognizerSF`, offline load, `close()`) + `FakeRecognitionBackend` | `cv2`, `compute_file_sha256` | `TEST-UNIT-REC-01` |
| `app/recognition/validator.py` | Create | `validate_and_normalize_embedding()` (`128-D float32`, finite, `norm > 1e-6`, L2 unit) | `numpy` | `TEST-UNIT-REC-01` |
| `app/recognition/matcher.py` | Create | `IdentityMatcher` (1:N cosine matching across `Active`+`Inactive`, $S_1$/$S_2$ margin, tie/unknown/inactive handling) | `numpy` | `TEST-UNIT-REC-01`, `TEST-AI-004` |
| `app/recognition/service.py` | Create | `FaceRecognizer` (`EmbeddingExtractorProtocol.extract()`, `evaluate()`, `recognize_step()`) | `PH-05` `AlignedFace`, `PH-06` `TemplateRepo` | `TEST-AI-004`, `TEST-ACC-001`–`003`, `022` |
| `app/recognition/__init__.py` | Create | Public exports | — | — |
| `tests/recognition/test_recognition.py` | Create | Unit, boundary, negative, privacy, and cleanup tests | `pytest` | `TEST-UNIT-REC-01` |
| `tests/recognition/test_ph07_integration.py` | Create | `PH-05` + `PH-06` + `PH-07` integration & `TEST-ACC-022` gallery scaling tests | `pytest` | `TEST-AI-004`, `TEST-ACC-*` |

## 2. Staged Execution Sequence (After Approval)
- **Stage 0:** Verify `PH-06` baseline (`99 passed`), frozen-doc hashes, and Git state.
- **Stage 1:** Contracts & `AppSettings` recognition configuration.
- **Stage 2:** `SFaceBackend` & `FakeRecognitionBackend` (SHA-256 verified load & cleanup).
- **Stage 3:** Embedding validator & L2 normalization.
- **Stage 4:** `IdentityMatcher` (1:N cosine + margin + `Inactive` handling).
- **Stage 5:** `FaceRecognizer` integrating `PH-05` & `PH-06`.
- **Stage 6:** Unit & integration tests (`TEST-UNIT-REC-01`, `TEST-AI-004`, `TEST-ACC-001`–`003`, `022`).
- **Stage 7:** Real SFace ONNX model evaluation & benchmark (`PH-07` real-model report).
- **Stage 8:** Independent adversarial audit (`AGENT-10`).
- **Stage 9:** Full regression (`pytest -q`, `black --check .`, `ruff check .`, `pip check`), frozen-doc check, closure.
