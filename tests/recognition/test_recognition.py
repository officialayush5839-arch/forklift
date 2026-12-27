"""PH-07 MOD-REC unit, boundary, negative, and privacy tests (TEST-UNIT-REC-01)."""

import hashlib
import io
from pathlib import Path

import numpy as np
import pytest

from app.database.contracts import DatabaseError, FaceTemplateRecord
from app.logging import configure_logging
from app.recognition import (
    FaceRecognizer,
    FakeRecognitionBackend,
    RecognitionConfig,
    RecognitionError,
    SFaceBackend,
)
from app.vision.alignment import AlignedFace


def _unit_vec(seed: int, dim: int = 128) -> np.ndarray:
    rng = np.random.default_rng(seed)
    v = rng.normal(size=(dim,)).astype(np.float32)
    return (v / np.linalg.norm(v)).astype(np.float32)


def _aligned(version: str = "align_5pt_112_v1") -> AlignedFace:
    return AlignedFace(
        frame_id="f-1",
        track_id="t-1",
        crop_bgr=np.zeros((112, 112, 3), dtype=np.uint8),
        preprocessing_version=version,
    )


def _tpl(
    op_id: str,
    vec: np.ndarray,
    status: str = "Active",
    model_ver: str = "sface-env-a-provisional-v1",
    prep_ver: str = "align_5pt_112_v1",
) -> FaceTemplateRecord:
    return FaceTemplateRecord(
        template_id=f"TPL-{op_id}",
        operator_id=op_id,
        operator_status=status,  # type: ignore[arg-type]
        embedding_bytes=vec.astype(np.float32).tobytes(),
        model_version=model_ver,
        preprocessing_version=prep_ver,
        created_at="2026-12-27T00:00:00Z",
    )


def test_model_load_checksum_corrupt_and_cleanup(tmp_path: Path) -> None:
    """Verify SHA-256 mismatch, missing/corrupt model, init failure cleanup -> REC_003."""
    model_p = tmp_path / "sface.onnx"
    data = b"not-a-valid-onnx-model"
    model_p.write_bytes(data)
    good_sha = hashlib.sha256(data).hexdigest()

    # Checksum mismatch -> REC_003
    rec = FaceRecognizer(backend=FakeRecognitionBackend())
    with pytest.raises(RecognitionError) as exc_sha:
        rec.load(str(model_p), "0" * 64)
    assert exc_sha.value.reason_code == "REC_003"
    assert rec.is_ready() is False

    # Missing file -> REC_003
    with pytest.raises(RecognitionError) as exc_miss:
        rec.load(str(tmp_path / "missing.onnx"), good_sha)
    assert exc_miss.value.reason_code == "REC_003"

    # Init failure triggers cleanup (close() called)
    failing_backend = FakeRecognitionBackend(fail_on_load=True)
    rec_fail = FaceRecognizer(backend=failing_backend)
    with pytest.raises(RecognitionError) as exc_init:
        rec_fail.load(str(model_p), good_sha)
    assert exc_init.value.reason_code == "REC_003"
    assert failing_backend.close_calls == 1
    assert rec_fail.is_ready() is False

    # Real SFaceBackend on corrupt bytes -> REC_003
    rec_real = FaceRecognizer(backend=SFaceBackend())
    with pytest.raises(RecognitionError) as exc_corrupt:
        rec_real.load(str(model_p), good_sha)
    assert exc_corrupt.value.reason_code == "REC_003"
    assert rec_real.is_ready() is False


def test_embedding_validation_normalization_and_version_mismatch(tmp_path: Path) -> None:
    """Verify NaN/Inf/zero/wrong-dim rejection, L2 normalization, and REC_004."""
    model_p = tmp_path / "sface.onnx"
    model_p.write_bytes(b"ok")
    sha = hashlib.sha256(b"ok").hexdigest()

    # Unnormalized valid vector -> normalized to unit L2
    raw = np.ones((128,), dtype=np.float32) * 3.0
    backend = FakeRecognitionBackend(
        outputs=[
            raw,
            np.full((128,), np.nan, dtype=np.float32),
            np.full((128,), np.inf, dtype=np.float32),
            np.zeros((128,), dtype=np.float32),
            np.ones((64,), dtype=np.float32),
        ]
    )
    rec = FaceRecognizer(backend=backend)
    rec.load(str(model_p), sha)

    unit = rec.extract_embedding(_aligned())
    assert unit.shape == (128,)
    assert unit.dtype == np.float32
    assert np.linalg.norm(unit) == pytest.approx(1.0, abs=1e-5)

    for _ in range(4):
        with pytest.raises(RecognitionError) as exc_bad:
            rec.extract_embedding(_aligned())
        assert exc_bad.value.reason_code == "REC_003"

    # Preprocessing version mismatch -> REC_004
    with pytest.raises(RecognitionError) as exc_ver:
        rec.extract_embedding(_aligned(version="other_v9"))
    assert exc_ver.value.reason_code == "REC_004"

    rec.close()
    assert rec.is_ready() is False


def test_matching_decision_table_boundaries_inactive_and_privacy() -> None:
    """Verify exact decision table: empty, <tau, =tau, 1-op, tie, <margin, =margin, Inactive."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)

    cfg = RecognitionConfig(similarity_threshold=0.40, margin_threshold=0.08)
    rec = FaceRecognizer(config=cfg, backend=FakeRecognitionBackend())

    probe = np.zeros((128,), dtype=np.float32)
    probe[0] = 1.0

    # 1. Empty gallery -> UNKNOWN (REC_001)
    ev_empty = rec.evaluate(probe, [], "t-1", "s-1", "f-1")
    assert ev_empty.outcome == "UNKNOWN" and ev_empty.reason_code == "REC_001"

    # 2. Below threshold S1 < tau -> UNKNOWN (REC_001)
    v_low = np.zeros((128,), dtype=np.float32)
    v_low[0], v_low[1] = 0.39, np.sqrt(1.0 - 0.39**2)
    ev_low = rec.evaluate(probe, [_tpl("OP-1", v_low)], "t-1", "s-1", "f-1")
    assert ev_low.outcome == "UNKNOWN" and ev_low.reason_code == "REC_001"

    # 3. Single eligible operator at exact boundary S1 == tau -> MATCH_CANDIDATE
    v_exact_tau = np.zeros((128,), dtype=np.float32)
    v_exact_tau[0], v_exact_tau[1] = 0.40, np.sqrt(1.0 - 0.40**2)
    ev_one = rec.evaluate(probe, [_tpl("OP-1", v_exact_tau)], "t-1", "s-1", "f-1")
    assert ev_one.outcome == "MATCH_CANDIDATE"
    assert ev_one.candidate_operator_id == "OP-1"

    # 4. Equal-score candidates -> AMBIGUOUS (REC_002)
    v_hi = np.zeros((128,), dtype=np.float32)
    v_hi[0], v_hi[1] = 0.90, np.sqrt(1.0 - 0.90**2)
    ev_tie = rec.evaluate(probe, [_tpl("OP-1", v_hi), _tpl("OP-2", v_hi)], "t-1", "s-1", "f-1")
    assert ev_tie.outcome == "AMBIGUOUS" and ev_tie.reason_code == "REC_002"

    # 5. Margin < delta -> AMBIGUOUS; margin == delta -> MATCH_CANDIDATE
    v_near = np.zeros((128,), dtype=np.float32)
    v_near[0], v_near[1] = 0.85, np.sqrt(1.0 - 0.85**2)
    ev_amb = rec.evaluate(probe, [_tpl("OP-1", v_hi), _tpl("OP-2", v_near)], "t-1", "s-1", "f-1")
    assert ev_amb.outcome == "AMBIGUOUS" and ev_amb.reason_code == "REC_002"

    v_margin_ok = np.zeros((128,), dtype=np.float32)
    v_margin_ok[0], v_margin_ok[1] = 0.82, np.sqrt(1.0 - 0.82**2)
    ev_pass = rec.evaluate(
        probe, [_tpl("OP-1", v_hi), _tpl("OP-2", v_margin_ok)], "t-1", "s-1", "f-1"
    )
    assert ev_pass.outcome == "MATCH_CANDIDATE" and ev_pass.candidate_operator_id == "OP-1"

    # 6. Inactive strongest candidate -> INACTIVE_MATCH (never MATCH_CANDIDATE, no AUT_001)
    ev_inact = rec.evaluate(
        probe,
        [_tpl("OP-INACT", v_hi, status="Inactive"), _tpl("OP-2", v_margin_ok)],
        "t-1",
        "s-1",
        "f-1",
    )
    assert ev_inact.outcome == "INACTIVE_MATCH"
    assert ev_inact.candidate_operator_id == "OP-INACT"
    assert ev_inact.reason_code is None

    # 7. Corrupt template -> DB_002 fail-closed
    bad_tpl = FaceTemplateRecord(
        "TPL-BAD",
        "OP-BAD",
        "Active",
        b"bad",
        "sface-env-a-provisional-v1",
        "align_5pt_112_v1",
        "now",
    )
    with pytest.raises(DatabaseError) as exc_corrupt:
        rec.evaluate(probe, [bad_tpl], "t-1", "s-1", "f-1")
    assert exc_corrupt.value.reason_code == "DB_002"

    # 8. Zero raw embeddings or AUT_001 in logs
    log_text = stream.getvalue()
    assert "AUT_001" not in log_text
    assert "embedding" not in log_text.lower()
