"""PH-08 real MiniFASNetV2 + PH-04/05/07 strengthened binding integration tests (TEST-INT-003)."""

from pathlib import Path

import numpy as np
import pytest

from app.camera.contracts import FramePacket
from app.liveness import (
    LivenessConfig,
    LivenessDetector,
    LivenessError,
    MiniFASNetBackend,
    TemporalLivenessBuffer,
)
from app.recognition.contracts import RecognitionEvidence
from app.vision.contracts import FaceDetection, TrackingResult, TrackState
from app.vision.detection import compute_file_sha256

PAD_MODEL = Path("models/2.7_80x80_MiniFASNetV2.onnx")
PAD_SHA256 = "b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907"


def _pkt(fid: str, ts_ns: int, session_id: str = "s-1") -> FramePacket:
    rng = np.random.default_rng(ts_ns % 1000)
    img = rng.integers(60, 200, size=(240, 320, 3), dtype=np.uint8)
    return FramePacket(
        frame_id=fid,
        session_id=session_id,
        timestamp_ns=ts_ns,
        image_bgr=img,
        camera_id="cam-0",
        width=320,
        height=240,
        capture_status="OK",
    )


def _trk(
    fid: str,
    ts_ns: int,
    session_id: str = "s-1",
    track_id: str = "trk-1",
    status: str = "ACTIVE",
    evidence_valid: bool = True,
) -> TrackingResult:
    lm = np.array(
        [[120, 85], [150, 85], [135, 100], [125, 118], [145, 118]],
        dtype=np.float32,
    )
    det = FaceDetection(
        bbox=(100, 60, 80, 80), landmarks_5pt=lm, confidence=0.95, model_version="yn"
    )
    state = TrackState(
        track_id=track_id,
        session_id=session_id,
        status=status,  # type: ignore[arg-type]
        detection=det,
        consecutive_frames=1,
        lost_frames=0,
        frame_ids=[fid],
        first_seen_ns=ts_ns,
        last_seen_ns=ts_ns,
    )
    return TrackingResult(
        session_id=session_id,
        frame_id=fid,
        session_status=status,  # type: ignore[arg-type]
        active_track=state,
        evidence_valid=evidence_valid,
    )


def test_real_minifasnet_buffer_and_strengthened_binding_checks() -> None:
    """Verify real MiniFASNetV2 ONNX + TemporalLivenessBuffer + verify_binding() checks."""
    assert PAD_MODEL.is_file(), "MiniFASNetV2 ONNX must be provisioned in models/"
    assert compute_file_sha256(PAD_MODEL) == PAD_SHA256

    detector = LivenessDetector(
        LivenessConfig(model_path=str(PAD_MODEL), sha256=PAD_SHA256, min_frames=3),
        backend=MiniFASNetBackend(),
    )
    detector.load(str(PAD_MODEL), PAD_SHA256)
    assert detector.is_ready() is True

    buf = TemporalLivenessBuffer(max_frames=3)
    liv_inp = None
    last_trk = None
    for i, fid in enumerate(("f-1", "f-2", "f-3"), start=1):
        ts = i * 33_000_000
        pkt = _pkt(fid, ts)
        last_trk = _trk(fid, ts)
        liv_inp = buf.push(pkt, last_trk)

    assert liv_inp is not None and last_trk is not None
    liv_ev = detector.evaluate(liv_inp)
    assert liv_ev.frame_ids == ["f-1", "f-2", "f-3"]
    assert 0.0 <= liv_ev.confidence <= 1.0

    rec_good = RecognitionEvidence(
        session_id="s-1",
        track_id="trk-1",
        frame_id="f-3",
        candidate_operator_id="OP-1",
        candidate_status="Active",
        best_score=0.9,
        second_best_score=0.1,
        margin=0.8,
        outcome="MATCH_CANDIDATE",
        model_version="sface-env-a-provisional-v1",
    )

    # 1. Stale recognition frame (f-2 instead of head f-3) -> LIV_003
    rec_stale = RecognitionEvidence(
        session_id="s-1",
        track_id="trk-1",
        frame_id="f-2",
        candidate_operator_id="OP-1",
        candidate_status="Active",
        best_score=0.9,
        second_best_score=0.1,
        margin=0.8,
        outcome="MATCH_CANDIDATE",
        model_version="sface-env-a-provisional-v1",
    )
    with pytest.raises(LivenessError) as exc_stale:
        detector.verify_binding(rec_stale, liv_ev, "f-3", last_trk)
    assert exc_stale.value.reason_code == "LIV_003"

    # 2. Track mismatch -> LIV_003
    rec_bad_trk = RecognitionEvidence(
        session_id="s-1",
        track_id="trk-other",
        frame_id="f-3",
        candidate_operator_id="OP-1",
        candidate_status="Active",
        best_score=0.9,
        second_best_score=0.1,
        margin=0.8,
        outcome="MATCH_CANDIDATE",
        model_version="sface-env-a-provisional-v1",
    )
    with pytest.raises(LivenessError):
        detector.verify_binding(rec_bad_trk, liv_ev, "f-3", last_trk)

    # 3. Session mismatch -> LIV_003
    rec_bad_sess = RecognitionEvidence(
        session_id="s-other",
        track_id="trk-1",
        frame_id="f-3",
        candidate_operator_id="OP-1",
        candidate_status="Active",
        best_score=0.9,
        second_best_score=0.1,
        margin=0.8,
        outcome="MATCH_CANDIDATE",
        model_version="sface-env-a-provisional-v1",
    )
    with pytest.raises(LivenessError):
        detector.verify_binding(rec_bad_sess, liv_ev, "f-3", last_trk)

    # 4. Valid binding succeeds once, then second reuse is rejected -> LIV_003
    detector.verify_binding(rec_good, liv_ev, "f-3", last_trk)
    with pytest.raises(LivenessError) as exc_reuse:
        detector.verify_binding(rec_good, liv_ev, "f-3", last_trk)
    assert exc_reuse.value.reason_code == "LIV_003"

    # 5. Track CHANGED clears TemporalLivenessBuffer
    assert (
        buf.push(
            _pkt("f-4", 132_000_000),
            _trk("f-4", 132_000_000, status="CHANGED", evidence_valid=False),
        )
        is None
    )

    detector.close()
    assert detector.is_ready() is False
