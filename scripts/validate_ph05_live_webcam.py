"""Interactive PH-05 physical webcam validation runner (PH05-CAM-01 through PH05-CAM-05).

Uses real CameraService, YuNetDetectorBackend, FaceDetector, FaceTracker,
QualityAssessor, FaceAligner, and tkinter live preview (compatible with
opencv-python-headless). Does NOT save raw face images.
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
import tkinter as tk
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import cv2
import numpy as np

from app.camera import CameraConfig, CameraService
from app.vision.alignment import AlignmentError, FaceAligner
from app.vision.contracts import DetectorConfig, DetectorError, TrackerConfig
from app.vision.detection import FaceDetector, YuNetDetectorBackend, compute_file_sha256
from app.vision.quality import QualityAssessor, QualityConfig
from app.vision.quality.metrics import compute_2d_pose_geometry
from app.vision.tracking import FaceTracker

MODEL_PATH = Path("models/face_detection_yunet_2023mar.onnx")
EXPECTED_SHA256 = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"

SCENARIOS = [
    ("PH05-CAM-01", "Normal single-face: look straight at camera in normal light."),
    ("PH05-CAM-02", "Lighting variation: test normal, lower, and brighter/uneven lighting."),
    ("PH05-CAM-03", "Blur & movement: hold still, move/shake head briefly, then hold still."),
    ("PH05-CAM-04", "Pose & alignment: frontal, slight left/right turn, slight tilt/roll."),
    ("PH05-CAM-05", "Failure & recovery: leave frame, re-enter, trigger multi-face or [R] reset."),
]


def _stats(values: list[float]) -> dict[str, float | int]:
    if not values:
        return {"count": 0, "mean": 0.0, "median": 0.0, "p95": 0.0, "min": 0.0, "max": 0.0}
    ordered = sorted(values)
    p95_idx = min(len(ordered) - 1, int(round(0.95 * (len(ordered) - 1))))
    return {
        "count": len(values),
        "mean": round(statistics.mean(values), 3),
        "median": round(statistics.median(values), 3),
        "p95": round(ordered[p95_idx], 3),
        "min": round(ordered[0], 3),
        "max": round(ordered[-1], 3),
    }


def _new_scenario_acc(test_id: str) -> dict[str, Any]:
    return {
        "test_id": test_id,
        "frames": 0,
        "read_failures": 0,
        "valid_detections": 0,
        "detection_errors": 0,
        "quality_evaluated": 0,
        "quality_passes": 0,
        "quality_failures": 0,
        "quality_reason_counts": {},
        "alignment_passes": 0,
        "alignment_failures": 0,
        "alignment_error_counts": {},
        "tracking_status_counts": {},
        "samples_marked": 0,
        "resets": 0,
        "metrics": {
            "face_size_px": [],
            "blur_score": [],
            "brightness": [],
            "contrast": [],
            "roll_deg": [],
            "yaw_asymmetry": [],
        },
        "latency_ms": {
            "camera": [],
            "detection": [],
            "tracking": [],
            "quality": [],
            "alignment": [],
            "total": [],
        },
    }


def _bgr_to_ppm_bytes(bgr: np.ndarray) -> bytes:
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
    h, w = rgb.shape[:2]
    header = f"P6\n{w} {h}\n255\n".encode("ascii")
    return header + rgb.tobytes()


def main() -> None:
    parser = argparse.ArgumentParser(description="PH-05 live webcam validation runner")
    parser.add_argument(
        "--start-scenario",
        type=int,
        default=1,
        choices=[1, 2, 3, 4, 5],
        help="Scenario number (1-5) to start at; merges with existing evidence JSON.",
    )
    args = parser.parse_args()

    actual_sha = compute_file_sha256(MODEL_PATH)
    if actual_sha != EXPECTED_SHA256:
        raise RuntimeError(f"Model SHA-256 mismatch: {actual_sha}")

    cam = CameraService(CameraConfig(device_index=0))
    det = FaceDetector(
        DetectorConfig(model_path=str(MODEL_PATH), sha256=EXPECTED_SHA256),
        backend=YuNetDetectorBackend(),
    )
    trk = FaceTracker(TrackerConfig())
    qua = QualityAssessor(QualityConfig())
    aln = FaceAligner()

    cam.open()
    det.load(str(MODEL_PATH), EXPECTED_SHA256)

    state: dict[str, Any] = {
        "running": True,
        "session_idx": 1,
        "session_id": "ph05-cam-001",
        "scenario_idx": args.start_scenario - 1,
        "cam_res": (0, 0),
    }
    trk.start_session(state["session_id"])
    results: list[dict[str, Any]] = [_new_scenario_acc(s[0]) for s in SCENARIOS]

    root = tk.Tk()
    root.title("ForkliftGuard PH-05 Live Validation")
    img_label = tk.Label(root)
    img_label.pack()

    def _on_key(event: tk.Event) -> None:
        key = (event.keysym or "").lower()
        acc = results[state["scenario_idx"]]
        test_id = SCENARIOS[state["scenario_idx"]][0]
        if key == "q":
            state["running"] = False
        elif key == "space":
            acc["samples_marked"] += 1
            print(f"[{test_id}] Marked sample #{acc['samples_marked']}")
        elif key == "r":
            state["session_idx"] += 1
            state["session_id"] = f"ph05-cam-{state['session_idx']:03d}"
            trk.start_session(state["session_id"])
            acc["resets"] += 1
            print(f"[{test_id}] Session reset -> {state['session_id']}")
        elif key == "n":
            if state["scenario_idx"] < len(SCENARIOS) - 1:
                state["scenario_idx"] += 1
                nxt_id, nxt_instr = SCENARIOS[state["scenario_idx"]]
                print(f"Started {nxt_id}: {nxt_instr}")
            else:
                print("Final scenario reached. Press [Q] to finish and save summary.")

    def _on_close() -> None:
        state["running"] = False

    root.bind("<KeyPress>", _on_key)
    root.protocol("WM_DELETE_WINDOW", _on_close)

    print(
        f"Started {SCENARIOS[state['scenario_idx']][0]}: " f"{SCENARIOS[state['scenario_idx']][1]}"
    )
    print("Controls: [SPACE]=Mark Sample | [R]=Reset Session | [N]=Next Scenario | [Q]=Quit")

    photo_ref: dict[str, tk.PhotoImage | None] = {"img": None}

    try:
        while state["running"]:
            acc = results[state["scenario_idx"]]
            test_id, instr = SCENARIOS[state["scenario_idx"]]
            session_id = state["session_id"]

            t_total_0 = time.perf_counter()
            t_cam_0 = time.perf_counter()
            frame = cam.read_frame(session_id=session_id)
            cam_ms = (time.perf_counter() - t_cam_0) * 1000.0
            acc["frames"] += 1
            acc["latency_ms"]["camera"].append(cam_ms)

            if frame.capture_status != "OK" or frame.image_bgr is None:
                acc["read_failures"] += 1
                root.update_idletasks()
                root.update()
                continue

            state["cam_res"] = (frame.width, frame.height)
            try:
                det_res = det.detect(frame)
            except DetectorError:
                acc["detection_errors"] += 1
                root.update_idletasks()
                root.update()
                continue
            acc["latency_ms"]["detection"].append(det_res.inference_ms)
            if det_res.face_count > 0:
                acc["valid_detections"] += 1

            t_trk_0 = time.perf_counter()
            try:
                trk_res = trk.update(det_res, timestamp_ns=frame.timestamp_ns)
                trk_status = trk_res.session_status
            except Exception:
                trk_res = None
                trk_status = "LOCKED_OR_ERROR"
            trk_ms = (time.perf_counter() - t_trk_0) * 1000.0
            acc["latency_ms"]["tracking"].append(trk_ms)
            acc["tracking_status_counts"][trk_status] = (
                acc["tracking_status_counts"].get(trk_status, 0) + 1
            )

            qua_res = None
            aln_res = None
            aln_err_code = None
            roll_deg = 0.0
            yaw_asym = 0.0

            if (
                trk_res is not None
                and trk_res.evidence_valid
                and trk_res.session_status == "ACTIVE"
                and trk_res.active_track is not None
                and trk_res.active_track.lost_frames == 0
            ):
                qua_res = qua.assess_tracking(frame, trk_res, detection_res=det_res)
                acc["quality_evaluated"] += 1
                acc["latency_ms"]["quality"].append(qua_res.duration_ms)
                acc["metrics"]["face_size_px"].append(float(qua_res.face_size_px))
                acc["metrics"]["blur_score"].append(float(qua_res.blur_score))
                acc["metrics"]["brightness"].append(float(qua_res.brightness))
                acc["metrics"]["contrast"].append(float(qua_res.contrast))
                if trk_res.active_track.detection is not None:
                    _, roll_deg, yaw_asym = compute_2d_pose_geometry(
                        trk_res.active_track.detection.landmarks_5pt, 5.0
                    )
                acc["metrics"]["roll_deg"].append(float(roll_deg))
                acc["metrics"]["yaw_asymmetry"].append(float(yaw_asym))

                if qua_res.passed:
                    acc["quality_passes"] += 1
                    if trk_res.active_track.detection is not None:
                        try:
                            aln_res = aln.align(
                                frame,
                                trk_res.active_track.detection,
                                trk_res.active_track.track_id,
                            )
                            acc["alignment_passes"] += 1
                            acc["latency_ms"]["alignment"].append(aln_res.duration_ms)
                        except AlignmentError as exc:
                            aln_err_code = exc.reason_code
                            acc["alignment_failures"] += 1
                            acc["alignment_error_counts"][aln_err_code] = (
                                acc["alignment_error_counts"].get(aln_err_code, 0) + 1
                            )
                else:
                    acc["quality_failures"] += 1
                    rc = qua_res.reason_code or "UNKNOWN"
                    acc["quality_reason_counts"][rc] = acc["quality_reason_counts"].get(rc, 0) + 1

            total_ms = (time.perf_counter() - t_total_0) * 1000.0
            acc["latency_ms"]["total"].append(total_ms)

            vis = frame.image_bgr.copy()
            for d in det_res.detections:
                x, y, w, h = d.bbox
                color = (0, 255, 0) if (qua_res and qua_res.passed) else (0, 165, 255)
                cv2.rectangle(vis, (x, y), (x + w, y + h), color, 2)
                for pt in d.landmarks_5pt:
                    cv2.circle(vis, (int(pt[0]), int(pt[1])), 3, (255, 255, 0), -1)

            health = cam.get_health()
            hud = [
                f"{test_id} | {frame.frame_id} | faces={det_res.face_count} | trk={trk_status}",
                f"cam={health.online} | total={total_ms:.1f}ms det={det_res.inference_ms:.1f}ms",
            ]
            if qua_res is not None:
                hud.append(
                    f"QUA={'PASS' if qua_res.passed else qua_res.reason_code} "
                    f"px={qua_res.face_size_px} blur={qua_res.blur_score:.1f} "
                    f"bri={qua_res.brightness:.1f} con={qua_res.contrast:.1f}"
                )
                hud.append(
                    f"roll={roll_deg:.1f}deg yaw={yaw_asym:.2f} | "
                    f"ALN={'PASS 112x112' if aln_res else (aln_err_code or 'BLOCKED')}"
                )
            else:
                hud.append("QUA=SKIPPED (no valid ACTIVE track) | ALN=BLOCKED")
            hud.append(instr[:78])
            hud.append("[SPACE]=Sample [R]=Reset [N]=Next [Q]=Quit")

            for i, line in enumerate(hud):
                cv2.putText(
                    vis,
                    line,
                    (10, 22 + i * 22),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.52,
                    (255, 255, 255),
                    2,
                )
                cv2.putText(
                    vis,
                    line,
                    (10, 22 + i * 22),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.52,
                    (20, 20, 20),
                    1,
                )

            if aln_res is not None:
                vis[10:122, vis.shape[1] - 122 : vis.shape[1] - 10] = aln_res.crop_bgr

            ppm = _bgr_to_ppm_bytes(vis)
            photo = tk.PhotoImage(data=ppm)
            photo_ref["img"] = photo
            img_label.configure(image=photo)
            root.update_idletasks()
            root.update()
    finally:
        det.close()
        cam.close()
        try:
            root.destroy()
        except tk.TclError:
            pass

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "camera_index": 0,
        "camera_resolution": list(state["cam_res"]),
        "model_path": str(MODEL_PATH),
        "model_sha256": actual_sha,
        "cleanup_camera_online": cam.get_health().online,
        "cleanup_detector_ready": det.is_ready(),
        "scenarios": [
            {
                **{k: v for k, v in r.items() if k not in ("metrics", "latency_ms")},
                "metrics": {mk: _stats(mv) for mk, mv in r["metrics"].items()},
                "latency_ms": {lk: _stats(lv) for lk, lv in r["latency_ms"].items()},
            }
            for r in results
        ],
    }

    out_path = Path("docs/phases/PH05/ph05_live_webcam_evidence.json")
    merged_scenarios = []
    existing_by_id: dict[str, Any] = {}
    if out_path.is_file():
        try:
            prev = json.loads(out_path.read_text(encoding="utf-8"))
            for item in prev.get("scenarios", []):
                if item.get("frames", 0) > 0:
                    existing_by_id[item["test_id"]] = item
        except Exception:
            existing_by_id = {}

    for s_entry in summary["scenarios"]:
        if s_entry["frames"] == 0 and s_entry["test_id"] in existing_by_id:
            merged_scenarios.append(existing_by_id[s_entry["test_id"]])
        else:
            merged_scenarios.append(s_entry)
    summary["scenarios"] = merged_scenarios
    out_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("\n=== PH-05 LIVE WEBCAM VALIDATION SUMMARY (PRIVACY-SAFE) ===")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
