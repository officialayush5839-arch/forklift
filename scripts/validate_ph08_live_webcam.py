"""Interactive PH-08 physical webcam PAD smoke validation runner (PH08-CAM-01 through PH08-CAM-05).

Uses real CameraService, YuNet FaceDetector, FaceTracker, QualityAssessor, FaceAligner,
TemporalLivenessBuffer, and MiniFASNetV2 LivenessDetector with a tkinter live preview
(compatible with opencv-python-headless). Does NOT save raw face or spoof images.
"""

from __future__ import annotations

import argparse
import json
import statistics
import tkinter as tk
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2

from app.camera import CameraConfig, CameraService
from app.liveness import LivenessConfig, LivenessDetector, LivenessError, TemporalLivenessBuffer
from app.vision.contracts import DetectorConfig, DetectorError, TrackerConfig
from app.vision.detection import FaceDetector
from app.vision.quality import QualityAssessor, QualityConfig
from app.vision.tracking import FaceTracker

YUNET_PATH = Path("models/face_detection_yunet_2023mar.onnx")
YUNET_SHA256 = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"

PAD_MODEL_PATH = Path("models/2.7_80x80_MiniFASNetV2.onnx")
PAD_SHA256 = "b32929adc2d9c34b9486f8c4c7bc97c1b69bc0ea9befefc380e4faae4e463907"

SCENARIOS = [
    ("PH08-CAM-01", "Genuine live operator: look at camera with natural movement (>=10 trials)."),
    (
        "PH08-CAM-02",
        "Printed photo attack: hold printed color photo in front of camera (>=10 trials).",
    ),
    (
        "PH08-CAM-03",
        "Screen-photo attack: display still photo on phone/tablet screen (>=10 trials).",
    ),
    (
        "PH08-CAM-04",
        "Video-replay attack: play prerecorded video clip on phone/tablet (>=10 trials).",
    ),
    (
        "PH08-CAM-05",
        "Track swap / occlusion: occlude face or swap subject mid-sequence (>=10 trials).",
    ),
]
MIN_TRIALS_PER_SCENARIO = 10


def _has_minimum_trials(acc: dict[str, Any]) -> bool:
    """Return whether the scenario has the required number of manually marked attempts."""
    return len(acc["marked_trials"]) >= MIN_TRIALS_PER_SCENARIO


def _clear_last_observation(state: dict[str, Any], reason_code: str = "NO_EVIDENCE") -> None:
    """Prevent trial marking from reusing a liveness result from an older frame/session."""
    state["last_outcome"] = "NO_EVIDENCE"
    state["last_conf"] = 0.0
    state["last_reason"] = reason_code


def _stats(values: list[float]) -> dict[str, float | int]:
    if not values:
        return {"count": 0, "mean": 0.0, "median": 0.0, "p95": 0.0, "min": 0.0, "max": 0.0}
    ordered = sorted(values)
    p95_idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 4),
        "median": round(statistics.median(values), 4),
        "p95": round(ordered[p95_idx], 4),
        "min": round(ordered[0], 4),
        "max": round(ordered[-1], 4),
    }


def _new_scenario_acc(test_id: str) -> dict[str, Any]:
    return {
        "test_id": test_id,
        "frames": 0,
        "read_failures": 0,
        "valid_detections": 0,
        "detection_errors": 0,
        "quality_passes": 0,
        "liveness_evaluated": 0,
        "liveness_insufficient_or_error": 0,
        "outcome_counts": {},
        "reason_counts": {},
        "tracking_status_counts": {},
        "marked_trials": [],
        "resets": 0,
        "confidence_scores": [],
        "liveness_latency_ms": [],
    }


def _finalize_scenario(acc: dict[str, Any]) -> dict[str, Any]:
    outcomes = acc["outcome_counts"]
    evaluated = acc["liveness_evaluated"]
    summary: dict[str, Any] = {
        "test_id": acc["test_id"],
        "frames": acc["frames"],
        "read_failures": acc["read_failures"],
        "valid_detections": acc["valid_detections"],
        "detection_errors": acc["detection_errors"],
        "quality_passes": acc["quality_passes"],
        "liveness_evaluated": evaluated,
        "liveness_insufficient_or_error": acc["liveness_insufficient_or_error"],
        "outcome_counts": outcomes,
        "reason_counts": acc["reason_counts"],
        "tracking_status_counts": acc["tracking_status_counts"],
        "marked_trials_count": len(acc["marked_trials"]),
        "minimum_trials_required": MIN_TRIALS_PER_SCENARIO,
        "trial_requirement_met": _has_minimum_trials(acc),
        "marked_trials": acc["marked_trials"],
        "resets": acc["resets"],
        "confidence": _stats(acc["confidence_scores"]),
        "liveness_latency_ms": _stats(acc["liveness_latency_ms"]),
    }
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="ForkliftGuard PH-08 live webcam PAD validation")
    parser.add_argument("--camera-index", type=int, default=0)
    parser.add_argument(
        "--start-scenario", type=int, default=1, choices=range(1, len(SCENARIOS) + 1)
    )
    args = parser.parse_args()

    cam = CameraService(
        CameraConfig(
            camera_id="cam-ph08-live",
            source=args.camera_index,
            width=640,
            height=480,
            fps=30,
            read_timeout_ms=1000,
            stale_frame_limit=3,
        )
    )
    det = FaceDetector(
        DetectorConfig(
            model_path=str(YUNET_PATH),
            sha256=YUNET_SHA256,
            conf_threshold=0.6,
            nms_threshold=0.3,
            input_size=(320, 320),
            model_version="yunet-env-a",
        )
    )
    trk = FaceTracker(TrackerConfig(iou_threshold=0.3, max_lost_frames=3, min_track_frames=1))
    qua = QualityAssessor(QualityConfig())
    pad_buf = TemporalLivenessBuffer(max_frames=5)
    liv = LivenessDetector(
        LivenessConfig(
            model_path=str(PAD_MODEL_PATH),
            sha256=PAD_SHA256,
        )
    )

    cam.open()
    det.load(str(YUNET_PATH), YUNET_SHA256)
    liv.load(str(PAD_MODEL_PATH), PAD_SHA256)
    trk.start_session("ph08-cam-001")

    root = tk.Tk()
    root.title("ForkliftGuard PH-08 Live PAD Validation")
    label = tk.Label(root)
    label.pack()

    state: dict[str, Any] = {
        "scenario_idx": args.start_scenario - 1,
        "session_counter": 1,
        "session_id": "ph08-cam-001",
        "quit": False,
        "last_outcome": "NONE",
        "last_conf": 0.0,
        "last_reason": "NONE",
        "accs": [_new_scenario_acc(tid) for tid, _ in SCENARIOS],
    }

    def on_key(event: tk.Event) -> None:
        key = (event.keysym or "").lower()
        idx = state["scenario_idx"]
        acc = state["accs"][idx]
        if key == "q":
            state["quit"] = True
            root.destroy()
        elif key == "n":
            if not _has_minimum_trials(acc):
                print(
                    f"[{SCENARIOS[idx][0]}] Cannot advance: "
                    f"{len(acc['marked_trials'])}/{MIN_TRIALS_PER_SCENARIO} trials marked."
                )
                return
            if idx + 1 < len(SCENARIOS):
                state["scenario_idx"] += 1
                state["session_counter"] += 1
                state["session_id"] = f"ph08-cam-{state['session_counter']:03d}"
                trk.reset(state["session_id"])
                pad_buf.clear()
                liv.reset()
                _clear_last_observation(state)
                next_id, next_desc = SCENARIOS[state["scenario_idx"]]
                print(f"Started {next_id}: {next_desc}")
            else:
                state["quit"] = True
                root.destroy()
        elif key == "r":
            state["session_counter"] += 1
            state["session_id"] = f"ph08-cam-{state['session_counter']:03d}"
            trk.reset(state["session_id"])
            pad_buf.clear()
            liv.reset()
            _clear_last_observation(state)
            acc["resets"] += 1
            print(f"[{SCENARIOS[idx][0]}] Session reset -> {state['session_id']}")
        elif key == "space":
            trial = {
                "trial": len(acc["marked_trials"]) + 1,
                "outcome": state["last_outcome"],
                "confidence": round(state["last_conf"], 4),
                "reason_code": state["last_reason"],
            }
            acc["marked_trials"].append(trial)
            print(f"[{SCENARIOS[idx][0]}] Marked trial #{trial['trial']}: {trial}")

    root.bind("<KeyPress>", on_key)
    root.protocol("WM_DELETE_WINDOW", lambda: on_key(type("E", (), {"keysym": "q"})()))

    first_id, first_desc = SCENARIOS[state["scenario_idx"]]
    print(f"Started {first_id}: {first_desc}")
    print("Controls: [SPACE]=Mark Trial | [R]=Reset Session | [N]=Next Scenario | [Q]=Quit")

    def tick() -> None:
        if state["quit"]:
            return
        idx = state["scenario_idx"]
        test_id, _ = SCENARIOS[idx]
        acc = state["accs"][idx]

        try:
            frame = cam.read_frame(session_id=state["session_id"])
        except Exception:
            acc["read_failures"] += 1
            pad_buf.clear()
            _clear_last_observation(state, "CAMERA_READ_ERROR")
            root.after(30, tick)
            return

        if frame.capture_status != "OK" or frame.image_bgr is None:
            acc["read_failures"] += 1
            pad_buf.clear()
            _clear_last_observation(state, f"CAMERA_{frame.capture_status}")
            root.after(30, tick)
            return

        acc["frames"] += 1
        vis = frame.image_bgr.copy()

        try:
            det_res = det.detect(frame)
            try:
                trk_res = trk.update(det_res, timestamp_ns=frame.timestamp_ns)
                t_status = trk_res.session_status
            except Exception:
                trk_res = None
                t_status = "LOCKED_OR_ERROR"
                pad_buf.clear()
                _clear_last_observation(state, "TRACKING_ERROR")
            acc["tracking_status_counts"][t_status] = (
                acc["tracking_status_counts"].get(t_status, 0) + 1
            )
            if det_res.face_count > 0:
                acc["valid_detections"] += 1

            liv_in = pad_buf.push(frame, trk_res) if trk_res is not None else None
            if trk_res is not None and liv_in is None:
                _clear_last_observation(state, trk_res.error_code or trk_res.session_status)
            elif liv_in is not None and len(liv_in.frames) < 3:
                _clear_last_observation(state, "LIV_002")
            if (
                trk_res is not None
                and trk_res.active_track is not None
                and trk_res.active_track.detection is not None
            ):
                d = trk_res.active_track.detection
                # Quality assessment requires the frame-bound tracking result,
                # not its FaceDetection payload. Passing the detection here
                # raised AttributeError in the Tk callback and stopped frame
                # updates, leaving the preview window white.
                q_res = qua.assess_tracking(frame, trk_res, detection_res=det_res)
                if q_res.passed:
                    acc["quality_passes"] += 1

                if vis is not None:
                    x, y, w, h = d.bbox
                    color = (
                        (0, 220, 0) if state["last_outcome"] == "LIVE_CANDIDATE" else (0, 60, 255)
                    )
                    cv2.rectangle(vis, (x, y), (x + w, y + h), color, 2)

                if liv_in is not None and len(liv_in.frames) >= 3:
                    try:
                        ev = liv.evaluate(liv_in)
                        acc["liveness_evaluated"] += 1
                        acc["outcome_counts"][ev.outcome] = (
                            acc["outcome_counts"].get(ev.outcome, 0) + 1
                        )
                        acc["reason_counts"][ev.reason_code] = (
                            acc["reason_counts"].get(ev.reason_code, 0) + 1
                        )
                        acc["confidence_scores"].append(ev.confidence)
                        acc["liveness_latency_ms"].append(ev.duration_ms)
                        state["last_outcome"] = ev.outcome
                        state["last_conf"] = ev.confidence
                        state["last_reason"] = ev.reason_code
                    except LivenessError as exc:
                        acc["liveness_insufficient_or_error"] += 1
                        acc["reason_counts"][exc.reason_code] = (
                            acc["reason_counts"].get(exc.reason_code, 0) + 1
                        )
                        state["last_outcome"] = "ERROR"
                        state["last_conf"] = 0.0
                        state["last_reason"] = exc.reason_code
        except DetectorError:
            acc["detection_errors"] += 1
            pad_buf.clear()
            _clear_last_observation(state, "DETECTOR_ERROR")

        if vis is not None:
            hud_text = (
                f"{test_id} | {state['last_outcome']} ({state['last_conf']:.3f})"
                f" | Trials:{len(acc['marked_trials'])}"
            )
            cv2.putText(
                vis,
                hud_text,
                (10, 26),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.62,
                (255, 255, 255),
                2,
            )
            cv2.putText(
                vis,
                f"reason={state['last_reason']} | evals={acc['liveness_evaluated']}",
                (10, 52),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (255, 255, 0),
                1,
            )
            cv2.putText(
                vis,
                "[SPACE]=Mark Trial  [R]=Reset  [N]=Next  [Q]=Quit",
                (10, 465),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.55,
                (220, 220, 220),
                1,
            )
            ok, buf = cv2.imencode(".ppm", vis)
            if ok:
                photo = tk.PhotoImage(data=buf.tobytes())
                label.configure(image=photo)
                label.image = photo  # type: ignore[attr-defined]

        root.after(15, tick)

    root.after(10, tick)
    try:
        root.mainloop()
    finally:
        pad_buf.clear()
        liv.close()
        det.close()
        cam.close()

    scenario_summaries = [_finalize_scenario(acc) for acc in state["accs"]]
    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "camera_index": args.camera_index,
        "camera_resolution": [640, 480],
        "yunet_model": str(YUNET_PATH),
        "pad_model": str(PAD_MODEL_PATH),
        "pad_sha256": PAD_SHA256,
        "cleanup_camera_online": cam.get_health().online,
        "cleanup_detector_ready": det.is_ready(),
        "minimum_trial_requirements_met": all(
            scenario["trial_requirement_met"] for scenario in scenario_summaries
        ),
        "scenarios": scenario_summaries,
    }
    print("\n=== PH-08 LIVE WEBCAM PAD VALIDATION SUMMARY (PRIVACY-SAFE) ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
