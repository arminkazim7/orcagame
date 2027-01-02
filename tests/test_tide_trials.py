"""Requirements referenced by this module: OG-TIDE-001, OG-TIDE-002, OG-TIDE-003, OG-TIDE-004, OG-TIDE-005, OG-TIDE-006, OG-TIDE-007."""

from types import SimpleNamespace

import pytest

from orca_game.config import GROUND_Y
from orca_game.game import Game

from orca_game.tide_trials import (
    TIERS,
    REALMS,
    SOLUTION_BOUNDS,
    generate_daily_tide_trials,
    generate_tide_trial,
    generate_tide_trial_from_share_code,
    TideTrialPuzzle,
    solve_tide_trial,
    replay_tide_trial_solution,
    validate_tide_trial,
    validate_tide_trial_layout,
)


def diver_at(x, y=330):
    return SimpleNamespace(center_x=x, center_y=y)

def push_core_to(puzzle, target_state):
    core = next(item for item in puzzle.devices if item.id == "echo-core")
    for _ in range(120):
        if puzzle.states["echo-core"] == target_state:
            break
        diver = SimpleNamespace(
            x=core.x - core.w / 2 - 26,
            y=core.y - 12,
            width=30,
            height=24,
            vx=300,
            vy=0,
            alive=True,
        )
        puzzle.update(0.1, diver)
    assert puzzle.states["echo-core"] == target_state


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

    push_core_to(puzzle, 2)
    assert puzzle.states["west-cradle"] is True
    assert puzzle.states["east-cradle"] is True
    for name in ("echo-switch", "echo-gate"):
        puzzle.interact(diver_at(by_id[name].x, by_id[name].y))
    assert puzzle.completed



@pytest.mark.parametrize("tier", TIERS)
def test_generated_trials_are_solver_valid_and_runtime_executable_for_many_seeds(tier):
    for seed in range(64):
        trial = generate_tide_trial(tier, seed=seed)
        assert validate_tide_trial(trial) == (True, "")
        puzzle = TideTrialPuzzle(trial, 1000)
        by_id = {device.id: device for device in puzzle.devices}
        actions = solve_tide_trial(trial)
        for action in actions:
            if action["type"] == "push":
                push_core_to(puzzle, action["targetState"])
            else:
                device = by_id[action["deviceId"]]
                puzzle.interact(diver_at(device.x, device.y))
        assert puzzle.completed, (tier, seed, puzzle.states)
        replay = replay_tide_trial_solution(trial, actions)
        assert replay["solved"], (tier, seed, replay["states"])
        assert trial["solution"]["verified"] is True
        assert trial["solution"]["replayed"] is True
        assert trial["solution"]["length"] == len(actions)
        minimum, maximum = SOLUTION_BOUNDS[tier]
        assert minimum <= len(actions) <= maximum


def test_solver_validation_rejects_duplicate_ids_nonfinite_coordinates_and_unknown_realms():
    trial = generate_tide_trial("easy", seed=17)

    duplicate = {**trial, "puzzle": {**trial["puzzle"], "devices": [dict(item) for item in trial["puzzle"]["devices"]]}}
    duplicate["puzzle"]["devices"][1]["id"] = duplicate["puzzle"]["devices"][0]["id"]
    assert validate_tide_trial(duplicate)[0] is False

    nonfinite = {**trial, "puzzle": {**trial["puzzle"], "devices": [dict(item) for item in trial["puzzle"]["devices"]]}}
    nonfinite["puzzle"]["devices"][0]["x"] = float("nan")
    assert validate_tide_trial(nonfinite)[0] is False

    unknown_realm = {**trial, "realm": {"id": "unknown"}}
    assert validate_tide_trial(unknown_realm)[0] is False

    with pytest.raises(ValueError, match="Invalid Tide Trial"):
        solve_tide_trial(duplicate)


@pytest.mark.parametrize("tier", TIERS)
def test_generated_trial_contains_source_shaped_template_layout_and_proof(tier):
    trial = generate_tide_trial(tier, trial_date="2026-12-09")
    assert trial["layout"]["width"] == 960
    assert trial["layout"]["height"] == 840
    assert trial["puzzle"]["id"] == trial["template_id"]
    if tier == "hard":
        core = next(item for item in trial["puzzle"]["devices"] if item["id"] == "echo-core")
        assert core["magnetic"] is True
        assert (core["w"], core["h"], len(core["stops"])) == (56, 46, 3)
    assert trial["solution"]["verified"] and trial["solution"]["replayed"]
    assert validate_tide_trial_layout(trial["puzzle"], trial["layout"]) == (True, [])


def test_layout_validator_rejects_overlaps_unsafe_spawn_and_invalid_prerequisite():
    trial = generate_tide_trial("easy", seed=29)
    overlap_layout = {**trial["layout"], "hazards": [{"x": 290, "y": 330, "w": 80, "h": 40}]}
    assert validate_tide_trial_layout(trial["puzzle"], overlap_layout)[0] is False

    invalid_puzzle = {**trial["puzzle"], "devices": [dict(item) for item in trial["puzzle"]["devices"]]}
    invalid_puzzle["devices"][1]["requiresDevices"] = [{"deviceId": "missing-device", "value": True}]
    assert validate_tide_trial_layout(invalid_puzzle, trial["layout"])[0] is False

    unsafe_layout = {**trial["layout"], "start": {"x": -10, "y": 420}}
    assert validate_tide_trial_layout(trial["puzzle"], unsafe_layout)[0] is False


def test_solver_is_bounded_and_replay_rejects_incomplete_hard_plan():
    trial = generate_tide_trial("hard", seed=31)
    with pytest.raises(ValueError, match="bounded search"):
        solve_tide_trial(trial, max_states=1)
    replay = replay_tide_trial_solution(trial, [{"type": "interact", "deviceId": "echo-gate"}])
    assert replay["solved"] is False


@pytest.mark.parametrize(
    ("tier", "realm_id", "variant"),
    [
        ("easy", "sunken-ruins", 0),
        ("medium", "arctic-ice-shelf", 2),
        ("hard", "deep-sea-trench", 0),
    ],
)
def test_seed_stream_matches_javascript_tide_trial_fixtures(tier, realm_id, variant):
    trial = generate_tide_trial(tier, seed=0)
    assert trial["realm"]["id"] == realm_id
    assert trial["variant"] == variant
    assert trial["share_code"] == "TT1-0-" + {"easy": "E", "medium": "M", "hard": "H"}[tier]
    assert trial["id"] == "tide-0-" + {"easy": "E", "medium": "M", "hard": "H"}[tier]


@pytest.mark.parametrize(
    ("tier", "expected_types", "expected_devices"),
    [
        ("easy", ["interact", "interact"], ["current-switch", "tide-lantern"]),
        ("medium", ["interact", "interact", "interact"], ["low-resonator", "high-resonator", "tide-gate"]),
        ("hard", ["push", "push", "interact", "interact"], ["echo-core", "echo-core", "echo-switch", "echo-gate"]),
    ],
)
def test_solver_returns_source_action_contract(tier, expected_types, expected_devices):
    actions = solve_tide_trial(generate_tide_trial(tier, seed=7))
    assert [action["type"] for action in actions] == expected_types
    assert [action["deviceId"] for action in actions] == expected_devices


def test_validator_rejects_seed_stream_and_share_code_tampering():
    trial = generate_tide_trial("medium", seed=0)
    wrong_variant = {**trial, "variant": (trial["variant"] + 1) % 4}
    assert validate_tide_trial(wrong_variant)[0] is False

    wrong_code = {**trial, "shareCode": "TT1-1-M"}
    assert validate_tide_trial(wrong_code)[0] is False

    wrong_date = {**generate_tide_trial("easy", trial_date="2026-12-09"), "date": "2026-12-10"}
    assert validate_tide_trial(wrong_date)[0] is False


def test_layout_validator_rejects_malformed_start_coordinates():
    trial = generate_tide_trial("easy", seed=9)
    malformed = {**trial["layout"], "start": {"x": "72", "y": 420}}
    assert validate_tide_trial_layout(trial["puzzle"], malformed)[0] is False


def test_playable_trial_uses_source_arena_and_scaled_device_coordinates():
    trial = generate_tide_trial("hard", seed=20261209)
    game = Game(tide_trial=trial)
    assert game.world.width == 1800
    assert game.world.height == 840
    assert game.world.start == (135.0, 420.0)
    assert game.world.exit_bounds == (1687.5, 412.0, 63.75, 52.0)
    assert game.world.platforms[0].height == 360
    source_devices = {item["id"]: item for item in trial["puzzle"]["devices"]}
    for device in game.puzzle.devices:
        source = source_devices[device.id]
        assert device.x == pytest.approx(source["x"] * 1.875)
        assert device.y == pytest.approx(source["y"] * GROUND_Y / 480.0)



def test_tide_trial_does_not_create_campaign_pressure_depth():
    from orca_game.game import Game

    seed = next(
        candidate for candidate in range(10_000)
        if generate_tide_trial("easy", seed=candidate)["realm"]["level"] == 17
    )
    trial = generate_tide_trial("easy", seed=seed)
    game = Game(tide_trial=trial)

    assert game.is_tide_trial
    assert game.pressure_depth is None
    assert game.pressure_depth_partner is None


def test_tide_trial_does_not_dispatch_campaign_calls_when_world_number_is_two():
    from dataclasses import replace

    trial = generate_tide_trial("easy", trial_date="2026-12-09")
    game = Game(tide_trial=trial)
    game.world = replace(game.world, number=2)
    dispatched = []
    game.puzzle.emit_call = lambda *args, **kwargs: dispatched.append((args, kwargs))

    game.input.press_key("b")
    game._try_calls()

    assert dispatched == []
    assert not any(name == "call" for name, _details in game.audio_events)



@pytest.mark.parametrize("realm", REALMS, ids=lambda realm: realm["id"])
def test_game_tide_trial_isolated_from_campaign_level_runtime(realm):
    seed = next(
        candidate for candidate in range(10_000)
        if generate_tide_trial("easy", seed=candidate)["realm"]["id"] == realm["id"]
    )
    trial = generate_tide_trial("easy", seed=seed)
    game = Game(tide_trial=trial)

    assert game.is_tide_trial
    assert game.status_message.startswith("TIDE TRIAL")
    assert game.pressure_depth is None
    assert game.pressure_depth_partner is None
    assert game.shades == []
    assert not game._kelp_gate_platforms
    assert not game._ice_floe_platforms
    assert game._norns_gate not in game.active_platforms
    for _ in range(120):
        game._step(1 / 60)
    assert game.puzzle.completed is False
    assert game.world.number == realm["level"]


def test_tide_trial_rejects_empty_date_and_mismatched_explicit_seed():
    with pytest.raises(ValueError, match="real YYYY-MM-DD"):
        generate_tide_trial("easy", trial_date="")
    with pytest.raises(ValueError, match="real YYYY-MM-DD"):
        generate_daily_tide_trials("")
    with pytest.raises(ValueError, match="same daily challenge"):
        generate_tide_trial("easy", trial_date="2026-12-09", seed=17)


def test_tide_trial_solver_and_replay_enforce_strict_bounds_and_action_schema():
    trial = generate_tide_trial("hard", seed=31)
    for max_states, max_depth in ((True, 16), (50000.0, 16), (50000, 0), (50000, 33)):
        with pytest.raises(ValueError, match="bounded integers"):
            solve_tide_trial(trial, max_states=max_states, max_depth=max_depth)
    with pytest.raises(ValueError, match="unknown device"):
        replay_tide_trial_solution(trial, [{"type": "interact", "deviceId": "missing-device"}])
    with pytest.raises(ValueError, match="invalid action"):
        replay_tide_trial_solution(trial, [{"type": "push", "deviceId": "echo-core", "targetState": True}])


def test_tide_trial_runtime_rejects_invalid_scale_delta_actor_and_push_types():
    from math import nan

    trial = generate_tide_trial("hard", seed=23)
    with pytest.raises(ValueError, match="scale must be finite and positive"):
        TideTrialPuzzle(trial, 0)
    with pytest.raises(ValueError, match="scale must be finite and positive"):
        TideTrialPuzzle(trial, 960, world_scale_y=nan)
    puzzle = TideTrialPuzzle(trial, 960)
    for delta in (True, -0.1, nan, float("inf")):
        with pytest.raises(ValueError, match="delta must be finite and non-negative"):
            puzzle.update(delta)
    with pytest.raises(ValueError, match="invalid geometry or velocity"):
        puzzle.update(0.1, SimpleNamespace(x=nan, y=1, width=20, height=20, vx=0, vy=0, alive=True))
    with pytest.raises(ValueError, match="Invalid Tide Trial push action"):
        puzzle.apply_solver_push("echo-core", True)
    with pytest.raises(ValueError, match="finite player centre"):
        puzzle.nearest(SimpleNamespace(center_x=nan, center_y=10))


def test_tide_trial_runtime_rejects_extra_metadata_and_tampered_solver_proof():
    trial = generate_tide_trial("medium", seed=5)
    extra = {**trial, "unapproved": True}
    assert validate_tide_trial(extra)[0] is False
    bad_title = {**trial, "title": "different title"}
    assert validate_tide_trial(bad_title)[0] is False
    bad_proof = {**trial, "solution": {**trial["solution"], "verified": False}}
    assert validate_tide_trial(bad_proof)[0] is False
    with pytest.raises(ValueError, match="Invalid Tide Trial runtime definition"):
        TideTrialPuzzle(extra, 960)
