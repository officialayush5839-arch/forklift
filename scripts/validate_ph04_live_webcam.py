"""Interactive PH-04 live webcam validation runner (TEST A through TEST H).

Uses actual CameraService, FaceDetector (YuNet ONNX + SHA-256), FaceTracker,
and VisionPipeline with an in-memory tkinter PPM preview (zero raw frames saved).

Controls (in the preview window):
  Q : Quit safely and print privacy-safe JSON evidence summary
  N : Advance to next scenario (starts fresh tracking session)
  R : Explicitly reset tracking session (new session_id)
  P : Pause / resume frame acquisition
"""

from __future__ import annotations

import json
import sys
import time
import tkinter as tk
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import cv2
import numpy as np

from app.camera import CameraService
from app.config import load_settings
from app.vision import (
    DetectorConfig,
    FaceDetector,
    FaceTracker,
    TrackerConfig,
    TrackerError,
    VisionPipeline,
)

MODEL_PATH = Path("models/face_detection_yunet_2023mar.onnx")
EXPECTED_SHA256 = "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4"


@dataclass
class ScenarioSpec:
    code: str
    title: str
    instruction: str


SCENARIOS: list[ScenarioSpec] = [
    ScenarioSpec("TEST A", "Zero visible faces", "Step completely out of camera view."),
    ScenarioSpec("TEST B", "One visible face", "Face camera; move left/right, closer/farther."),
    ScenarioSpec("TEST C", "Two simultaneous faces", "Two consenting people in view together."),
    ScenarioSpec(
        "TEST D", "More than two faces (Optional)", "3+ people in view, or press N to skip."
    ),
    ScenarioSpec(
        "TEST E", "Temporary disappearance", "Leave view briefly (<3 frames) then return."
    ),
    ScenarioSpec("TEST F", "Track expiration", "Leave view (>3 frames) until LOST."),
    ScenarioSpec("TEST G", "Geometric discontinuity", "Person 1 leaves; Person 2 enters."),
    ScenarioSpec("TEST H", "Lockout & reset recovery", "Trigger 2-face abort, remove 1, press R."),
]


@dataclass
class ScenarioStats:
    scenario: str
    frames_processed: int = 0
    read_failures: int = 0
    face_count_histogram: dict[int, int] = field(default_factory=dict)
    max_faces_seen: int = 0
    status_counts: dict[str, int] = field(default_factory=dict)
    transitions: list[str] = field(default_factory=list)
    lockout_errors_observed: int = 0
    resets_executed: int = 0
    latencies_ms: list[float] = field(default_factory=list)
    last_status: str | None = None

    def to_summary(self) -> dict[str, object]:
        avg_ms = (
            round(sum(self.latencies_ms) / len(self.latencies_ms), 2) if self.latencies_ms else 0.0
        )
        return {
            "scenario": self.scenario,
            "frames_processed": self.frames_processed,
            "read_failures": self.read_failures,
            "face_count_histogram": self.face_count_histogram,
            "max_faces_seen": self.max_faces_seen,
            "status_counts": self.status_counts,
            "transitions": self.transitions,
            "lockout_errors_observed": self.lockout_errors_observed,
            "resets_executed": self.resets_executed,
            "avg_latency_ms": avg_ms,
        }


def _bgr_to_ppm_bytes(image_bgr: np.ndarray) -> bytes:
    rgb = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)
    h, w, _ = rgb.shape
    header = f"P6 {w} {h} 255\n".encode("ascii")
    return header + rgb.tobytes()


def main() -> int:
    if not MODEL_PATH.is_file():
        print(f"ERROR: Missing YuNet model at {MODEL_PATH}", file=sys.stderr)
        return 1

    settings = load_settings()
    det_cfg = DetectorConfig(
        conf_threshold=settings.detector_conf_threshold,
        nms_threshold=settings.detector_nms_threshold,
    )
    trk_cfg = TrackerConfig(
        iou_threshold=settings.tracking_iou_threshold,
        max_lost_frames=settings.tracking_max_lost_frames,
    )

    camera = CameraService.from_settings(settings)
    detector = FaceDetector(config=det_cfg, software_version=settings.app_version)
    tracker = FaceTracker(config=trk_cfg, software_version=settings.app_version)
    pipeline = VisionPipeline(camera=camera, detector=detector, tracker=tracker)

    camera_resolution: list[int] | None = None
    session_counter = 1
    scenario_idx = 0
    paused = False
    quit_requested = False
    stats_list = [ScenarioStats(s.code) for s in SCENARIOS]

    root = tk.Tk()
    root.title("ForkliftGuard PH-04 Live Webcam Validation (Q=Quit, N=Next, R=Reset, P=Pause)")
    image_label = tk.Label(root)
    image_label.pack()
    status_var = tk.StringVar(value="Initializing...")
    tk.Label(root, textvariable=status_var, font=("Consolas", 10), justify="left").pack(
        fill="x", padx=8, pady=4
    )

    def _new_session() -> str:
        nonlocal session_counter
        sid = f"live-val-{session_counter:03d}"
        session_counter += 1
        pipeline.start_session(sid)
        return sid

    current_session_id = ""

    def _on_key(event: tk.Event) -> None:  # type: ignore[type-arg]
        nonlocal scenario_idx, paused, quit_requested, current_session_id
        ch = (event.char or "").lower()
        if ch == "q":
            quit_requested = True
            root.quit()
        elif ch == "n":
            if scenario_idx < len(SCENARIOS) - 1:
                scenario_idx += 1
                current_session_id = _new_session()
                sc_next = SCENARIOS[scenario_idx]
                print(f"\n>>> Switched to {sc_next.code}: {sc_next.instruction}")
            else:
                quit_requested = True
                root.quit()
        elif ch == "r":
            current_session_id = _new_session()
            stats_list[scenario_idx].resets_executed += 1
            stats_list[scenario_idx].last_status = None
            print(f">>> Session explicitly reset -> {current_session_id}")
        elif ch == "p":
            paused = not paused
            print(f">>> Preview {'PAUSED' if paused else 'RESUMED'}")

    root.bind("<Key>", _on_key)
    root.protocol("WM_DELETE_WINDOW", lambda: _on_key(type("E", (), {"char": "q"})()))  # type: ignore[arg-type]

    try:
        detector.load(str(MODEL_PATH), EXPECTED_SHA256)
        camera.open()
        current_session_id = _new_session()
        print(f"Started {SCENARIOS[0].code}: {SCENARIOS[0].instruction}")
        print(
            "Controls in preview window: [Q]=Quit, [N]=Next Scenario, [R]=Reset Session, [P]=Pause"
        )

        photo_ref: tk.PhotoImage | None = None

        def _tick() -> None:
            nonlocal camera_resolution, photo_ref
            if quit_requested:
                return
            if not paused:
                sc = SCENARIOS[scenario_idx]
                st = stats_list[scenario_idx]
                t0 = time.perf_counter()
                locked_err = False
                try:
                    out = pipeline.step(current_session_id)
                except TrackerError as exc:
                    if exc.reason_code == "TRK_003":
                        locked_err = True
                        st.lockout_errors_observed += 1
                        frame = camera.read_frame(session_id=current_session_id)
                        out = None  # type: ignore[assignment]
                    else:
                        raise

                latency_ms = (time.perf_counter() - t0) * 1000.0
                if not locked_err:
                    frame = out.frame
                if camera_resolution is None and frame.width > 0:
                    camera_resolution = [frame.width, frame.height]

                if frame.capture_status != "OK" or frame.image_bgr is None:
                    st.read_failures += 1
                    err_code = camera.get_health().error_code
                    status_var.set(f"{sc.code} | Camera {frame.capture_status} | Health={err_code}")
                else:
                    st.frames_processed += 1
                    st.latencies_ms.append(latency_ms)
                    canvas = frame.image_bgr.copy()

                    if locked_err:
                        fc = -1
                        trk_status = "LOCKED (TRK_003)"
                        track_id = "NONE"
                        lost_frames = 0
                        cv2.putText(
                            canvas,
                            "MULTI_FACE_ABORTED LOCKOUT (Press R to Reset, N for Next)",
                            (10, 30),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.55,
                            (0, 0, 255),
                            2,
                        )
                    else:
                        det = out.detection
                        trk = out.tracking
                        fc = det.face_count if det else 0
                        st.face_count_histogram[fc] = st.face_count_histogram.get(fc, 0) + 1
                        st.max_faces_seen = max(st.max_faces_seen, fc)

                        trk_status = trk.session_status if trk else "NO_TRACK"
                        st.status_counts[trk_status] = st.status_counts.get(trk_status, 0) + 1
                        if trk_status != st.last_status:
                            st.transitions.append(trk_status)
                            st.last_status = trk_status

                        track_id = (
                            trk.active_track.track_id[:8] if trk and trk.active_track else "NONE"
                        )
                        lost_frames = (
                            trk.active_track.lost_frames if trk and trk.active_track else 0
                        )
                        if det:
                            color = (0, 255, 0) if fc == 1 else (0, 0, 255)
                            for d in det.detections:
                                x, y, w, h = d.bbox
                                cv2.rectangle(canvas, (x, y), (x + w, y + h), color, 2)
                                cv2.putText(
                                    canvas,
                                    f"conf={d.confidence:.2f}",
                                    (x, max(15, y - 6)),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.5,
                                    color,
                                    1,
                                )

                    status_var.set(
                        f"{sc.code}: {sc.title} — {sc.instruction}\n"
                        f"Session={current_session_id} | Faces={fc} | State={trk_status} | "
                        f"Track={track_id} | Lost={lost_frames}/{trk_cfg.max_lost_frames} "
                        f"| {latency_ms:.1f}ms"
                    )
                    ppm = _bgr_to_ppm_bytes(canvas)
                    photo_ref = tk.PhotoImage(data=ppm, format="PPM")
                    image_label.configure(image=photo_ref)

            root.after(15, _tick)

        root.after(10, _tick)
        root.mainloop()
    finally:
        pipeline.close()
        try:
            root.destroy()
        except tk.TclError:
            pass

    summary = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "camera_index": settings.camera_source,
        "camera_resolution": camera_resolution,
        "model_filename": str(MODEL_PATH),
        "model_sha256": EXPECTED_SHA256,
        "detector_config": det_cfg.model_dump(),
        "tracker_config": trk_cfg.model_dump(),
        "cleanup_camera_online": camera.get_health().online,
        "cleanup_detector_ready": detector.is_ready(),
        "scenarios": [s.to_summary() for s in stats_list],
    }
    print("\n=== PH-04 LIVE WEBCAM VALIDATION SUMMARY (PRIVACY-SAFE) ===")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
