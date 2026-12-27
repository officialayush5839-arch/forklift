"""Regression checks for PH-08 live webcam validation completeness."""

from scripts.validate_ph08_live_webcam import (
    MIN_TRIALS_PER_SCENARIO,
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
