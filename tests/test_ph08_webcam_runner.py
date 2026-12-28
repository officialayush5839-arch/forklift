"""Regression checks for PH-08 live webcam validation completeness."""

from scripts.validate_ph08_live_webcam import (
    MIN_TRIALS_PER_SCENARIO,
    _clear_last_observation,
    _finalize_scenario,
    _has_minimum_trials,
    _new_scenario_acc,
)


def test_ph08_scenario_cannot_be_complete_before_ten_marked_trials() -> None:
    acc = _new_scenario_acc("PH08-CAM-01")

    assert _has_minimum_trials(acc) is False
    assert _finalize_scenario(acc)["trial_requirement_met"] is False

    acc["marked_trials"] = [{"trial": n} for n in range(MIN_TRIALS_PER_SCENARIO - 1)]
    assert _has_minimum_trials(acc) is False

    acc["marked_trials"].append({"trial": MIN_TRIALS_PER_SCENARIO})
    assert _has_minimum_trials(acc) is True
    assert _finalize_scenario(acc)["trial_requirement_met"] is True


def test_ph08_reset_clears_stale_liveness_observation() -> None:
    state = {
        "last_outcome": "LIVE_CANDIDATE",
        "last_conf": 0.99,
        "last_reason": "LIVE_PASS",
    }

    _clear_last_observation(state, "TRK_003")

    assert state == {
        "last_outcome": "NO_EVIDENCE",
        "last_conf": 0.0,
        "last_reason": "TRK_003",
    }


def test_ph08_smoke_summary_does_not_label_frame_counts_as_apcer_or_bpcer() -> None:
    acc = _new_scenario_acc("PH08-CAM-02")
    acc["liveness_evaluated"] = 1
    acc["outcome_counts"] = {"LIVE_CANDIDATE": 1}

    summary = _finalize_scenario(acc)

    assert "smoke_apcer" not in summary
    assert "smoke_bpcer" not in summary
