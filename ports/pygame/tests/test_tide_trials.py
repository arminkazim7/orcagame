from types import SimpleNamespace

import pytest

from orca_game.tide_trials import (
    TIERS,
    generate_daily_tide_trials,
    generate_tide_trial,
    generate_tide_trial_from_share_code,
    TideTrialPuzzle,
    solve_tide_trial,
    validate_tide_trial,
)


def diver_at(x, y=330):
    return SimpleNamespace(center_x=x, center_y=y)


@pytest.mark.parametrize("tier", TIERS)
def test_daily_trial_is_deterministic_and_share_code_round_trips(tier):
    first = generate_tide_trial(tier, trial_date="2026-12-09")
    second = generate_tide_trial(tier, trial_date="2026-12-09")
    assert first == second
    shared = generate_tide_trial_from_share_code(first["share_code"])
    assert shared["seed"] == first["seed"]
    assert shared["tier"] == tier
    assert shared["realm"]["id"] == first["realm"]["id"]


def test_daily_bundle_has_three_tiers_with_one_shared_seed():
    trials = generate_daily_tide_trials("2026-12-09")
    assert set(trials) == set(TIERS)
    assert {trial["seed"] for trial in trials.values()}.__len__() == 1
    assert {trial["date"] for trial in trials.values()} == {"2026-12-09"}


def test_trial_generator_rejects_invalid_tier_date_and_share_code():
    with pytest.raises(ValueError):
        generate_tide_trial("extreme", trial_date="2026-12-09")
    with pytest.raises(ValueError):
        generate_tide_trial("easy", trial_date="2026-02-30")
    with pytest.raises(ValueError):
        generate_tide_trial_from_share_code("not-a-code")


def test_easy_trial_requires_switch_before_lantern():
    trial = generate_tide_trial("easy", trial_date="2026-12-09")
    puzzle = TideTrialPuzzle(trial, 1000)
    lantern = next(item for item in puzzle.devices if item.id == "tide-lantern")
    switch = next(item for item in puzzle.devices if item.id == "current-switch")

    assert "switch first" in puzzle.interact(diver_at(lantern.x, lantern.y)).lower()
    puzzle.interact(diver_at(switch.x, switch.y))
    puzzle.interact(diver_at(lantern.x, lantern.y))
    assert puzzle.completed


def test_medium_trial_enforces_resonance_order():
    trial = generate_tide_trial("medium", trial_date="2026-12-09")
    puzzle = TideTrialPuzzle(trial, 1000)
    low = next(item for item in puzzle.devices if item.id == "low-resonator")
    high = next(item for item in puzzle.devices if item.id == "high-resonator")
    gate = next(item for item in puzzle.devices if item.id == "tide-gate")

    puzzle.interact(diver_at(high.x, high.y))
    assert puzzle.sequence_progress == 0
    puzzle.interact(diver_at(low.x, low.y))
    puzzle.interact(diver_at(high.x, high.y))
    puzzle.interact(diver_at(gate.x, gate.y))
    assert puzzle.completed


def test_hard_trial_requires_core_cradles_and_switch():
    trial = generate_tide_trial("hard", trial_date="2026-12-09")
    puzzle = TideTrialPuzzle(trial, 1000)
    by_id = {item.id: item for item in puzzle.devices}

    puzzle.interact(diver_at(by_id["echo-core"].x, by_id["echo-core"].y))
    puzzle.interact(diver_at(by_id["echo-core"].x, by_id["echo-core"].y))
    for name in ("west-cradle", "east-cradle", "echo-switch", "echo-gate"):
        puzzle.interact(diver_at(by_id[name].x, by_id[name].y))
    assert puzzle.completed


@pytest.mark.parametrize(
    ("tier", "expected"),
    [
        ("easy", ["current-switch", "tide-lantern"]),
        ("medium", ["low-resonator", "high-resonator", "tide-gate"]),
        ("hard", ["echo-core", "echo-core", "west-cradle", "east-cradle", "echo-switch", "echo-gate"]),
    ],
)
def test_generated_daily_trials_have_validated_solve_sequences(tier, expected):
    trial = generate_tide_trial(tier, trial_date="2026-12-09")
    assert validate_tide_trial(trial) == (True, "")
    assert solve_tide_trial(trial) == expected


def test_trial_validator_rejects_missing_devices_bad_geometry_and_wrong_sequence():
    trial = generate_tide_trial("medium", trial_date="2026-12-09")

    missing = {**trial, "devices": trial["devices"][:-1]}
    assert validate_tide_trial(missing)[0] is False

    malformed = {**trial, "devices": [dict(item) for item in trial["devices"]]}
    malformed["devices"][0]["x"] = 1.5
    assert validate_tide_trial(malformed)[0] is False

    wrong_order = {**trial, "sequence": ["high-resonator", "low-resonator"]}
    assert validate_tide_trial(wrong_order)[0] is False

    with pytest.raises(ValueError, match="Invalid Tide Trial"):
        solve_tide_trial(wrong_order)
