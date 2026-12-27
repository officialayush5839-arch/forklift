"""PH-08 MOD-LIV unit, temporal, decision, and lifecycle tests (TEST-UNIT-LIV-01)."""

import hashlib
import io
from pathlib import Path

import numpy as np
import pytest

from app.camera.contracts import FramePacket
from app.liveness import (
    FakeLivenessBackend,
    LivenessConfig,
    LivenessDetector,
    LivenessError,
    LivenessInput,
    MiniFASNetBackend,
    extract_face_context_crop,
)
from app.logging import configure_logging
from app.vision.contracts import FaceDetection


def _frame(
    fid: str,
    ts_ns: int,
    session_id: str = "s-1",
    status: str = "OK",
) -> FramePacket:
    return FramePacket(
        frame_id=fid,
        session_id=session_id,
        timestamp_ns=ts_ns,
        image_bgr=np.full((240, 320, 3), 128, dtype=np.uint8) if status == "OK" else None,
        camera_id="cam-0",
        width=320 if status == "OK" else 0,
        height=240 if status == "OK" else 0,
        capture_status=status,  # type: ignore[arg-type]
    )


def _det(x: int = 100, y: int = 60, w: int = 80, h: int = 80) -> FaceDetection:
    lm = np.array(
        [[120, 85], [150, 85], [135, 100], [125, 118], [145, 118]],
        dtype=np.float32,
    )
    return FaceDetection(bbox=(x, y, w, h), landmarks_5pt=lm, confidence=0.95, model_version="yn")


def test_liveness_outcomes_and_privacy_logging(tmp_path: Path) -> None:
    """Verify LIVE_CANDIDATE, SPOOF_SUSPECTED, INCONCLUSIVE, and zero raw-frame logs."""
    stream = io.StringIO()
    configure_logging(level="INFO", software_version="0.1.0", stream=stream)

    mp = tmp_path / "pad.onnx"
    mp.write_bytes(b"pad-weights")
    sha = hashlib.sha256(b"pad-weights").hexdigest()

    frames = [_frame("f-1", 10_000_000), _frame("f-2", 40_000_000), _frame("f-3", 70_000_000)]
    dets = [_det(), _det(), _det()]
    inp = LivenessInput(session_id="s-1", track_id="trk-1", frames=frames, detections=dets)

    # 1. LIVE_CANDIDATE (>= 0.50)
    det_live = LivenessDetector(
        LivenessConfig(threshold=0.50, inconclusive_margin=0.05, min_frames=3),
        backend=FakeLivenessBackend(scores=[0.85, 0.90, 0.88]),
    )
    det_live.load(str(mp), sha)
    ev_live = det_live.evaluate(inp)
    assert ev_live.outcome == "LIVE_CANDIDATE"
    assert ev_live.is_live is True
    assert ev_live.reason_code == "LIVE_PASS"

    # 2. INCONCLUSIVE (in [0.45, 0.50) band) -> fails closed (is_live=False)
    det_inc = LivenessDetector(
        LivenessConfig(threshold=0.50, inconclusive_margin=0.05, min_frames=3),
        backend=FakeLivenessBackend(scores=[0.47, 0.47, 0.47]),
    )
    det_inc.load(str(mp), sha)
    ev_inc = det_inc.evaluate(inp)
    assert ev_inc.outcome == "INCONCLUSIVE"
    assert ev_inc.is_live is False
    assert ev_inc.reason_code == "LIV_002"

    # 3. SPOOF_SUSPECTED (< 0.45) -> fails closed (LIV_001)
    det_spoof = LivenessDetector(
        LivenessConfig(threshold=0.50, inconclusive_margin=0.05, min_frames=3),
        backend=FakeLivenessBackend(scores=[0.10, 0.12, 0.08]),
    )
    det_spoof.load(str(mp), sha)
    ev_spoof = det_spoof.evaluate(inp)
    assert ev_spoof.outcome == "SPOOF_SUSPECTED"
    assert ev_spoof.is_live is False
    assert ev_spoof.reason_code == "LIV_001"

    assert "image_bgr" not in stream.getvalue().lower()


def test_temporal_validation_and_model_fault_cleanup(tmp_path: Path) -> None:
    """Verify insufficient, duplicate, out-of-order, expired, SHA mismatch, & init cleanup."""
    mp = tmp_path / "pad.onnx"
    mp.write_bytes(b"pad-weights")
    sha = hashlib.sha256(b"pad-weights").hexdigest()

    # SHA mismatch -> LIV_004
    d_bad = LivenessDetector(backend=FakeLivenessBackend())
    with pytest.raises(LivenessError) as exc_sha:
        d_bad.load(str(mp), "0" * 64)
    assert exc_sha.value.reason_code == "LIV_004"

    # Partial init failure calls close()
    fb = FakeLivenessBackend(fail_on_load=True)
    d_fail = LivenessDetector(backend=fb)
    with pytest.raises(LivenessError) as exc_init:
        d_fail.load(str(mp), sha)
    assert exc_init.value.reason_code == "LIV_004"
    assert fb.close_calls == 1 and d_fail.is_ready() is False

    # Corrupt ONNX in real MiniFASNetBackend -> LIV_004
    d_real = LivenessDetector(backend=MiniFASNetBackend())
    with pytest.raises(LivenessError) as exc_corrupt:
        d_real.load(str(mp), sha)
    assert exc_corrupt.value.reason_code == "LIV_004"

    det = LivenessDetector(
        LivenessConfig(min_frames=3, max_evidence_age_ms=500),
        backend=FakeLivenessBackend(scores=[0.9, 0.9, 0.9]),
    )
    det.load(str(mp), sha)

    # Insufficient frames -> LIV_002
    with pytest.raises(LivenessError) as exc_len:
        det.evaluate(LivenessInput("s-1", "t-1", [_frame("f-1", 1000)], [_det()]))
    assert exc_len.value.reason_code == "LIV_002"

    # Duplicate frame_id -> LIV_002
    with pytest.raises(LivenessError) as exc_dup:
        det.evaluate(
            LivenessInput(
                "s-1",
                "t-1",
                [_frame("f-1", 10_000_000), _frame("f-1", 20_000_000), _frame("f-3", 30_000_000)],
                [_det(), _det(), _det()],
            )
        )
    assert exc_dup.value.reason_code == "LIV_002"

    # Non-monotonic timestamps -> LIV_002
    with pytest.raises(LivenessError) as exc_ts:
        det.evaluate(
            LivenessInput(
                "s-1",
                "t-1",
                [_frame("f-1", 30_000_000), _frame("f-2", 20_000_000), _frame("f-3", 40_000_000)],
                [_det(), _det(), _det()],
            )
        )
    assert exc_ts.value.reason_code == "LIV_002"

    # Expired window (> 500ms) -> LIV_002
    with pytest.raises(LivenessError) as exc_exp:
        det.evaluate(
            LivenessInput(
                "s-1",
                "t-1",
                [
                    _frame("f-1", 1_000_000_000),
                    _frame("f-2", 1_200_000_000),
                    _frame("f-3", 1_700_000_000),
                ],
                [_det(), _det(), _det()],
            )
        )
    assert exc_exp.value.reason_code == "LIV_002"

    # Context crop extraction produces 80x80x3 uint8 distinct from 112x112 aligned crop
    crop = extract_face_context_crop(np.zeros((240, 320, 3), dtype=np.uint8), (100, 60, 80, 80))
    assert crop.shape == (80, 80, 3) and crop.dtype == np.uint8

    det.close()
    assert det.is_ready() is False


def test_negative_inputs_unloaded_nonfinite_and_concurrent_temporal_buffer(tmp_path: Path) -> None:
    """Verify unloaded/non-finite LIV_004, bad dtype/empty LIV_002, & concurrent buffer safety."""
    import threading

    from app.liveness import TemporalLivenessBuffer
    from app.vision.contracts import TrackingResult, TrackState

    mp = tmp_path / "pad.onnx"
    mp.write_bytes(b"pad-weights")
    sha = hashlib.sha256(b"pad-weights").hexdigest()

    frames = [_frame("f-1", 10_000_000), _frame("f-2", 40_000_000), _frame("f-3", 70_000_000)]
    dets = [_det(), _det(), _det()]
    inp = LivenessInput(session_id="s-1", track_id="trk-1", frames=frames, detections=dets)

    # Unloaded detector -> LIV_004
    det_unloaded = LivenessDetector(backend=FakeLivenessBackend(scores=[0.9, 0.9, 0.9]))
    with pytest.raises(LivenessError) as exc_unloaded:
        det_unloaded.evaluate(inp)
    assert exc_unloaded.value.reason_code == "LIV_004"

    # Non-finite backend score -> LIV_004
    det_nan = LivenessDetector(backend=FakeLivenessBackend(scores=[float("nan"), 0.9, 0.9]))
    det_nan.load(str(mp), sha)
    with pytest.raises(LivenessError) as exc_nan:
        det_nan.evaluate(inp)
    assert exc_nan.value.reason_code == "LIV_004"

    # Empty/FAILED frame -> LIV_002
    bad_frames = [
        _frame("f-1", 10_000_000),
        _frame("f-2", 40_000_000, status="EMPTY"),
        _frame("f-3", 70_000_000),
    ]
    with pytest.raises(LivenessError) as exc_empty:
        det_nan.evaluate(LivenessInput("s-1", "trk-1", bad_frames, dets))
    assert exc_empty.value.reason_code == "LIV_002"

    # Bounded ring buffer & concurrent push/clear
    buf = TemporalLivenessBuffer(max_frames=3)
    errors: list[Exception] = []

    def _push_worker(offset: int) -> None:
        try:
            for j in range(5):
                fid = f"f-{offset}-{j}"
                ts = (offset * 10 + j + 1) * 10_000_000
                pkt = _frame(fid, ts)
                st = TrackState("trk-1", "s-1", "ACTIVE", _det(), 1, 0, [fid], ts, ts)
                trk = TrackingResult("s-1", fid, "ACTIVE", st, evidence_valid=True)
                out = buf.push(pkt, trk)
                if out is not None:
                    assert len(out.frames) <= 3
        except Exception as exc:  # pragma: no cover
            errors.append(exc)

    threads = [threading.Thread(target=_push_worker, args=(k,)) for k in range(4)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert errors == []

    # LOST / MULTI_FACE_ABORTED clears buffer
    lost_trk = TrackingResult("s-1", "f-x", "LOST", None, evidence_valid=False)
    assert buf.push(_frame("f-x", 999_000_000), lost_trk) is None
