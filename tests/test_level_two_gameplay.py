"""Requirements referenced by this module: OG-L02-001, OG-PUZZLE-001, OG-INPUT-002."""

from dataclasses import replace

import pytest

from orca_game.game import Game
from orca_game.models import Projectile
from orca_game.puzzle import LevelTwoPuzzle


def test_game_can_start_level_two_with_its_puzzle_and_source_encounters():
    game = Game(level_number=2)

    assert game.world.number == 2
    assert game.walkers is not None
    assert len(game.walkers.living()) == 4
    assert {enemy.type for enemy in game.walkers.living()} == {"flyer"}
    assert game.puzzle.progress == (0, 6)


def test_level_two_game_completes_only_after_anemone_and_shell_objectives():
    game = Game(level_number=2)
    for device_id in ("blue-anemone", "crosscurrent-anemone", "hollow-anemone"):
        game.puzzle.states[device_id] = True
    game.puzzle.sequence_index = 3
    game.puzzle.states["garden-shell-weight"] = 2
    game.puzzle.states["shell-plate"] = True

    assert game.puzzle.progress == (5, 6)
    assert not game.puzzle.completed

    game.puzzle.states["garden-lantern"] = True
    assert game.puzzle.completed


def test_level_two_seedshots_damage_flyers_and_award_score():
    game = Game(level_number=2)
    enemy = game.walkers.enemies[0]
    assert enemy.type == "flyer"
    x = enemy.x + enemy.width / 2
    y = enemy.y + enemy.height / 2

    game.projectiles.append(Projectile(x, y, 0))
    game._update_projectiles(0)
    assert enemy.hp == 1
    assert game.score == 0

    game.projectiles.append(Projectile(x, y, 0))
    game._update_projectiles(0)
    assert enemy.dead
    assert game.score == 250


def test_game_starts_level_three_with_the_four_heart_puzzle_and_coral_warden():
    game = Game(level_number=3)

    assert game.world.number == 3
    assert game.puzzle.progress == (0, 4)
    assert game.world.boss_id == "coral-warden"
    assert game.bosses.boss is None
    assert game.boss_arena == (3300, 480, 1500, 210)

def test_level_two_whistle_resonance_crystal_requires_blue_anemone_and_range():
    game = Game(level_number=2)
    puzzle = game.puzzle
    player = game.player
    player.x, player.y = 1420 - player.width / 2, 292 - player.height / 2

    puzzle.emit_call(player, "whistle", 0)
    assert not puzzle.states["garden-resonator"]

    puzzle.states["blue-anemone"] = True
    for _ in range(6):  # update() clamps each step to 0.1 s
        puzzle.update(0.1, player)
    puzzle.emit_call(player, "whistle", 0)
    assert puzzle.states["garden-resonator"]


def test_level_two_update_runs_and_commits_an_authored_predator_prey_frame():
    predator_prey = {
        "species": [
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
            },
        ],
        "relationships": [{
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": "consume",
            "prey_recovery": "remain_absent",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 110, "y": 100, "active": True},
        ],
        "bounds": (0, 0, 500, 300),
    }
    puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
    for _ in range(10):
        puzzle.update(0.1)
    runtime = puzzle.predator_prey_runtime
    minnow = next(actor for actor in runtime["roster"] if actor["id"] == "minnow-1")
    hunter = next(actor for actor in runtime["roster"] if actor["id"] == "hunter-1")
    assert minnow["active"] is False
    assert minnow["lifecycle_state"] == "consumed"
    assert hunter["hunt_state"] == "cooldown"
    assert len(runtime["processed_event_ids"]) == 1
    assert runtime["assignments"] == ()


def test_level_two_glowfish_school_can_latch_creature_plate_and_reveal_cache():
    game = Game(level_number=2)
    puzzle = game.puzzle
    game.player.x, game.player.y = 3650 - game.player.width / 2, 420 - game.player.height / 2
    puzzle.school_x, puzzle.school_y = 3650, 420
    puzzle.school_follow_seconds = 1.0

    for _ in range(4):  # update() clamps each step to 0.1 s; the plate needs 0.5 s
        puzzle.update(0.1, game.player)
    assert not puzzle.states["garden-ecosystem-plate"]
    for _ in range(2):
        puzzle.update(0.1, game.player)
    assert puzzle.states["garden-ecosystem-plate"]
    assert not puzzle.states["garden-ecosystem-cache"]

    game.player.x, game.player.y = 4050 - game.player.width / 2, 220 - game.player.height / 2
    assert puzzle.interact(game.player) == "Glowfish garden cache opened!"
    assert puzzle.states["garden-ecosystem-cache"]


def test_level_two_whistle_calls_glowfish_school_to_follow_player_temporarily():
    game = Game(level_number=2)
    puzzle = game.puzzle
    start = (puzzle.school_x, puzzle.school_y)

    assert puzzle.emit_call(game.player, "whistle", 0)
    assert puzzle.school_follow_seconds == 8.0
    puzzle.update(0.1, game.player)

    assert (puzzle.school_x, puzzle.school_y) != start
    assert puzzle.school_follow_seconds == 7.9


def test_level_two_harmony_cache_requires_different_players_and_matching_calls():
    game = Game(level_number=2, coop=True)
    puzzle = game.puzzle
    assert puzzle.emit_call(game.player, "whistle", 0)
    assert puzzle.emit_call(game.partner, "pulse", 1)
    puzzle.update(1 / 60, game.player, game.partner)

    assert puzzle.states["garden-harmony-cache"]


def test_level_two_solo_harmony_release_opens_optional_cache():
    game = Game(level_number=2)
    puzzle = game.puzzle
    game.player.x, game.player.y = 1680 - game.player.width / 2, 330 - game.player.height / 2

    assert puzzle.interact(game.player) == "Solo harmony release opens the harmony cache!"
    assert puzzle.states["garden-harmony-fallback"]
    assert puzzle.states["garden-harmony-cache"]


def test_level_two_optional_content_never_changes_required_route_progress():
    game = Game(level_number=2)
    puzzle = game.puzzle
    before = puzzle.progress

    puzzle.states["garden-resonator"] = True
    puzzle.states["garden-ecosystem-plate"] = True
    puzzle.states["garden-ecosystem-cache"] = True
    puzzle.states["garden-harmony-cache"] = True

    assert puzzle.progress == before == (0, 6)
    assert not puzzle.completed

def test_level_two_authored_school_route_crosses_creature_plate_without_player_push():
    game = Game(level_number=2)
    puzzle = game.puzzle
    for device_id in ("blue-anemone", "crosscurrent-anemone", "hollow-anemone"):
        puzzle.states[device_id] = True
    # shell-plate is derived from the movable pearl shell on each update.
    shell_plate = next(device for device in puzzle.devices if device.id == "shell-plate")
    puzzle.shell_positions["garden-shell-weight"].update({"x": shell_plate.x, "y": shell_plate.y})

    for _ in range(240):
        puzzle.update(0.1)

    assert puzzle.states["garden-ecosystem-plate"]
    assert not puzzle.states["garden-ecosystem-cache"]


def test_level_two_duet_rejects_two_calls_from_the_same_player():
    game = Game(level_number=2, coop=True)
    puzzle = game.puzzle

    assert puzzle.emit_call(game.player, "whistle", 0)
    for _ in range(6):  # update() clamps each step to 0.1 s
        puzzle.update(0.1, game.player, game.partner)
    assert puzzle.emit_call(game.player, "pulse", 0)
    puzzle.update(1 / 60, game.player, game.partner)

    assert not puzzle.states["garden-harmony-cache"]

def test_level_two_keyboard_bindings_allow_player_two_to_complete_harmony_duet():
    game = Game(level_number=2, coop=True)
    game.input.press_key("v")
    game._try_calls()
    game.partner_input.press_key("1")
    game._try_calls(game.partner, game.partner_input, actor_index=1)
    game.puzzle.update(1 / 60, game.player, game.partner)

    assert game.puzzle.states["garden-harmony-cache"]



def test_pearl_shell_moves_continuously_under_swimmer_push_and_latches_plate():
    game = Game(level_number=2)
    puzzle = game.puzzle
    puzzle.states["crosscurrent-anemone"] = True
    pusher = game.player
    start_x = puzzle.shell_positions["garden-shell-weight"]["x"]

    for _ in range(120):
        x = puzzle.shell_positions["garden-shell-weight"]["x"]
        y = puzzle.shell_positions["garden-shell-weight"]["y"]
        pusher.x = x - 32 - pusher.width + 10
        pusher.y = y - pusher.height / 2
        pusher.vx, pusher.vy = 180.0, 0.0
        puzzle.update(1 / 60, pusher)

    assert puzzle.shell_positions["garden-shell-weight"]["x"] > start_x + 100
    assert puzzle.states["garden-shell-weight"] == 2
    assert puzzle.states["shell-plate"] is True



def test_level_two_ecosystem_field_acceleration_layers_over_authored_school_route():
    baseline = LevelTwoPuzzle()
    baseline.update(0.1)
    baseline_y = baseline.school_y

    influenced = LevelTwoPuzzle(ecosystem_fields=[{
        "id": "reef-attractor", "type": "attract", "center": [430, 700],
        "radius": 500, "strength": 9000, "falloff": "linear",
        "targets": ["attractible"],
    }])
    influenced.update(0.1)

    assert influenced.school_y > baseline_y
    assert influenced.school_x > 430, "authored waypoint steering remains active"


def test_level_two_ecosystem_field_source_gate_and_field_immunity():
    field = {
        "id": "switched-attractor", "type": "attract", "center": [430, 700],
        "radius": 500, "strength": 9000, "falloff": "linear",
        "targets": ["attractible"], "source_id": "garden-resonator",
    }
    inactive = LevelTwoPuzzle(ecosystem_fields=[field])
    inactive.update(0.1)
    active = LevelTwoPuzzle(ecosystem_fields=[field])
    active.states["garden-resonator"] = True
    active.update(0.1)
    immune = LevelTwoPuzzle(
        ecosystem_fields=[field], school_response_tags=("field_immune",)
    )
    immune.update(0.1)
    baseline = LevelTwoPuzzle()
    baseline.update(0.1)

    assert abs(inactive.school_x - baseline.school_x) < 1e-9
    assert abs(inactive.school_y - baseline.school_y) < 1e-9
    assert abs(immune.school_x - baseline.school_x) < 1e-9
    assert abs(immune.school_y - baseline.school_y) < 1e-9
    assert active.school_y > baseline.school_y


def test_level_two_flee_light_requires_active_source_and_respects_solid_occlusion():
    field = {
        "id": "garden-lamp", "type": "flee_light", "center": [430, 700],
        "radius": 500, "strength": 9000, "falloff": "linear",
        "targets": ["flee_light"], "source_id": "garden-resonator",
        "occlusion": "solid_geometry",
    }
    wall = ((410, 480, 40, 30),)
    blocked = LevelTwoPuzzle(ecosystem_fields=[field])
    blocked.states["garden-resonator"] = True
    blocked.update(0.1, collision_rects=wall)
    clear = LevelTwoPuzzle(ecosystem_fields=[field])
    clear.states["garden-resonator"] = True
    clear.update(0.1)
    baseline = LevelTwoPuzzle()
    baseline.update(0.1)

    assert abs(blocked.school_x - baseline.school_x) < 1e-9
    assert abs(blocked.school_y - baseline.school_y) < 1e-9
    assert clear.school_y < baseline.school_y


def test_level_two_ecosystem_school_tags_and_sources_are_strictly_validated():
    import pytest

    with pytest.raises(ValueError, match="known ecosystem response tags"):
        LevelTwoPuzzle(school_response_tags=("not-a-response",))
    with pytest.raises(ValueError, match="field_immune"):
        LevelTwoPuzzle(school_response_tags=("field_immune", "attractible"))
    with pytest.raises(ValueError, match="unknown source IDs"):
        LevelTwoPuzzle(ecosystem_fields=[{
            "id": "orphan", "type": "attract", "center": [0, 0],
            "radius": 100, "strength": 1, "targets": ["attractible"],
            "source_id": "missing-device",
        }])



def test_level_two_ecosystem_field_can_move_school_at_a_route_waypoint():
    puzzle = LevelTwoPuzzle(ecosystem_fields=[{
        "id": "waypoint-attractor", "type": "attract", "center": [430, 700],
        "radius": 500, "strength": 9000, "falloff": "linear",
        "targets": ["attractible"],
    }])
    puzzle.school_route = ((430.0, 320.0, "blue-anemone"),)

    puzzle.update(0.1)

    assert puzzle.school_y > 320.0


def test_level_two_authored_school_attractor_is_optional_and_shell_plate_gated():
    authored = LevelTwoPuzzle()
    baseline = LevelTwoPuzzle(ecosystem_fields=())
    assert len(authored.ecosystem_fields) == 2
    assert {field.source_id for field in authored.ecosystem_fields} == {
        "shell-plate", "garden-flee-lamp",
    }
    authored.school_x = baseline.school_x = 3300.0
    authored.school_y = baseline.school_y = 390.0
    for puzzle in (authored, baseline):
        puzzle.states["blue-anemone"] = True
        puzzle.states["crosscurrent-anemone"] = True

    # The field is inert before the pearl-shell plate is activated.
    authored.update(0.1)
    baseline.update(0.1)
    assert authored.school_x == pytest.approx(baseline.school_x)
    assert authored.school_y == pytest.approx(baseline.school_y)

    # Move the pearl shell onto its real authored stop; update derives the
    # source state from occupancy rather than trusting a synthetic latch.
    for puzzle in (authored, baseline):
        puzzle.shell_positions["garden-shell-weight"] = {"x": 3070.0, "y": 430.0}
    authored.update(0.1)
    baseline.update(0.1)
    assert authored.school_x > baseline.school_x
    assert authored.school_y > baseline.school_y
    assert not authored.completed
    assert not authored.states["garden-ecosystem-plate"], "the field does not directly latch the optional plate"



def test_predator_prey_runtime_snapshot_round_trips_and_rejects_invalid_data_atomically():
    predator_prey = {
        "species": [
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
            },
        ],
        "relationships": [{
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": "consume",
            "prey_recovery": "remain_absent",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 100, "y": 100, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 110, "y": 100, "active": True},
        ],
        "bounds": (0, 0, 500, 300),
    }
    puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
    puzzle.update(0.1)
    saved = puzzle.snapshot_predator_prey()
    assert saved["version"] == 1
    assert saved["tick_id"] == 1
    assert len(saved["assignments"]) == 1
    assert "hunter-1" in saved["hunt_states"]

    puzzle.predator_prey_runtime["roster"][0]["x"] = 200
    puzzle.predator_prey_runtime["assignments"] = ()
    puzzle.predator_prey_runtime["tick_id"] = 99
    assert puzzle.restore_predator_prey(saved)
    restored = puzzle.snapshot_predator_prey()
    assert restored == saved

    invalid = puzzle.snapshot_predator_prey()
    invalid["roster"][0]["x"] = 999
    before = puzzle.snapshot_predator_prey()
    import pytest
    with pytest.raises(ValueError, match="roster does not match"):
        puzzle.restore_predator_prey(invalid)
    assert puzzle.snapshot_predator_prey() == before

    invalid_metadata = puzzle.snapshot_predator_prey()
    invalid_metadata["roster"][1]["protected"] = True
    with pytest.raises(ValueError, match="roster does not match"):
        puzzle.restore_predator_prey(invalid_metadata)
    assert puzzle.snapshot_predator_prey() == before

    invalid_assignment = puzzle.snapshot_predator_prey()
    invalid_assignment["assignments"][0]["target_id"] = "hunter-1"
    with pytest.raises(ValueError, match="assignment is inconsistent"):
        puzzle.restore_predator_prey(invalid_assignment)
    assert puzzle.snapshot_predator_prey() == before

    invalid_timer = puzzle.snapshot_predator_prey()
    invalid_timer["hunt_states"]["hunter-1"]["cooldown_remaining"] = 61
    with pytest.raises(ValueError, match="hunt state is inconsistent"):
        puzzle.restore_predator_prey(invalid_timer)
    assert puzzle.snapshot_predator_prey() == before

    invalid_ledger = puzzle.snapshot_predator_prey()
    invalid_ledger["processed_event_ids"] = ["duplicate", "duplicate"]
    with pytest.raises(ValueError, match="invalid predator-prey snapshot"):
        puzzle.restore_predator_prey(invalid_ledger)
    assert puzzle.snapshot_predator_prey() == before

    invalid_version = puzzle.snapshot_predator_prey()
    invalid_version["version"] = True
    with pytest.raises(ValueError, match="invalid predator-prey snapshot"):
        puzzle.restore_predator_prey(invalid_version)
    assert puzzle.snapshot_predator_prey() == before

    invalid_schema = puzzle.snapshot_predator_prey()
    invalid_schema["unrecognized"] = "must bump schema version"
    with pytest.raises(ValueError, match="invalid predator-prey snapshot"):
        puzzle.restore_predator_prey(invalid_schema)
    assert puzzle.snapshot_predator_prey() == before

    invalid_assignment_schema = puzzle.snapshot_predator_prey()
    invalid_assignment_schema["assignments"][0]["unrecognized"] = True
    with pytest.raises(ValueError, match="invalid predator-prey snapshot assignment"):
        puzzle.restore_predator_prey(invalid_assignment_schema)
    assert puzzle.snapshot_predator_prey() == before



def test_pygame_predator_prey_recovery_uses_authored_school_anchor_and_reactivates_on_arrival():
    predator_prey = {
        "species": [
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
            },
        ],
        "relationships": [{
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": "consume",
            "prey_recovery": "return_to_school",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 20, "y": 20, "active": False},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 180, "y": 100,
             "active": False, "lifecycle_state": "consumed", "recovery_policy": "return_to_school"},
        ],
        "recovery_targets": {"minnow-1": {"x": 100, "y": 100}},
        "bounds": (0, 0, 500, 300),
    }
    puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
    puzzle.update(0.1)
    state = next(actor for actor in puzzle.predator_prey_runtime["roster"]
                 if actor["id"] == "minnow-1")
    assert state["lifecycle_state"] == "recovering"
    assert state["active"] is False
    assert state["x"] < 180
    for _ in range(12):
        if state["active"]:
            break
        puzzle.update(0.1)
        state = next(actor for actor in puzzle.predator_prey_runtime["roster"]
                     if actor["id"] == "minnow-1")
    assert state["active"] is True
    assert state["lifecycle_state"] == "returned"
    assert state["x"] == 100


def test_pygame_return_to_school_relationship_requires_authored_recovery_anchor():
    from orca_game.puzzle import LevelTwoPuzzle
    import pytest

    predator_prey = {
        "species": [
            {"species_id": "reef-hunter", "ecosystem_role": "predator", "behavior_tags": ("hunts",),
             "perception_radius": 100, "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
             "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2},
            {"species_id": "silver-minnow", "ecosystem_role": "prey", "behavior_tags": ("evades",),
             "perception_radius": 100, "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
             "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0},
        ],
        "relationships": [{
            "id": "reef-hunter-minnow", "predator_species": "reef-hunter",
            "prey_species": "silver-minnow", "outcome": "consume",
            "prey_recovery": "return_to_school",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter", "x": 20, "y": 20, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow", "x": 100, "y": 100, "active": True},
        ],
        "bounds": (0, 0, 500, 300),
    }
    with pytest.raises(ValueError, match="require an authored target"):
        LevelTwoPuzzle(predator_prey=predator_prey)


def test_level_two_whistle_lure_uses_shared_evaluator_without_changing_authored_follow_speed():
    puzzle = LevelTwoPuzzle()
    player = Game(level_number=2).player
    player.x = 1000 - player.width / 2
    player.y = 320 - player.height / 2
    player.facing = 1
    puzzle.school_x, puzzle.school_y = 430.0, 320.0

    assert puzzle.emit_call(player, "whistle", 0)
    puzzle.update(0.1, player)

    # The transient evaluator lure points at the same follow target as the
    # source-authored 230 px/s follow rule, so a clear step retains 23 px travel.
    assert puzzle.school_x == pytest.approx(453.0)
    assert puzzle.school_y == pytest.approx(320.0)
    assert puzzle.school_follow_seconds == pytest.approx(7.9)


def test_level_two_whistle_lure_respects_school_response_tags():
    puzzle = LevelTwoPuzzle(school_response_tags=("attractible",))
    player = Game(level_number=2).player
    player.x = 1000 - player.width / 2
    player.y = 320 - player.height / 2
    puzzle.school_follow_seconds = 8.0
    start = (puzzle.school_x, puzzle.school_y)

    puzzle.update(0.1, player)

    assert (puzzle.school_x, puzzle.school_y) == start
    assert puzzle.school_follow_seconds == pytest.approx(7.9)

def test_level_two_school_geometry_follows_the_authored_device_table():
    puzzle = LevelTwoPuzzle(ecosystem_fields=[])
    puzzle._static_devices = tuple(
        replace(device, x=400.0, y=100.0)
        if device.id == "garden-lantern" else device
        for device in puzzle._static_devices
    )
    puzzle._optional_devices = tuple(
        replace(device, x=520.0, y=100.0)
        if device.id == "garden-ecosystem-plate" else device
        for device in puzzle._optional_devices
    )
    for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate",
                      "hollow-anemone"):
        puzzle.states[device_id] = True
    puzzle.school_x, puzzle.school_y = 520.0, 100.0
    puzzle.shell_positions["garden-shell-weight"].update({"x": 3070.0, "y": 430.0})

    # The next route step is the lantern, but the unclaimed creature plate
    # takes priority. The school is already at its authored position.
    for _ in range(5):
        puzzle.update(0.1)

    assert puzzle.states["garden-ecosystem-plate"] is True
    assert puzzle.garden_ecosystem_plate_position == (520.0, 100.0)
    assert puzzle.school_runtime.bounds == puzzle.school_bounds

    # Once the plate is claimed, the route falls through to the authored
    # lantern position. Moving the table entry left must turn the school left.
    puzzle.states["garden-lantern"] = True
    puzzle.update(0.1)
    assert puzzle.school_x < 520.0

def test_level_two_call_timers_are_seconds_and_expire_at_authored_durations():
    game = Game(level_number=2)
    puzzle = game.puzzle

    assert puzzle.emit_call(game.player, "whistle", actor_index=0)
    assert puzzle.elapsed_seconds == 0.0
    assert puzzle.call_cooldowns_seconds[0] == pytest.approx(0.56)
    assert puzzle.call_waves_seconds[0][-1] == pytest.approx(0.72)
    assert puzzle.call_history_seconds == [(0, "whistle", 0.0)]

    for _ in range(5):
        puzzle.update(0.1, game.player)
    assert puzzle.elapsed_seconds == pytest.approx(0.5)
    assert puzzle.call_cooldowns_seconds[0] == pytest.approx(0.06)
    assert puzzle.call_waves_seconds[0][-1] == pytest.approx(0.22)

    puzzle.update(0.1, game.player)
    assert puzzle.call_cooldowns_seconds == {}
    assert puzzle.call_waves_seconds[0][-1] == pytest.approx(0.12)
    puzzle.update(0.1, game.player)
    puzzle.update(0.1, game.player)
    assert puzzle.call_waves_seconds == []
    assert puzzle.elapsed_seconds == pytest.approx(0.8)


def test_level_two_duet_uses_a_point_seven_second_harmony_window():
    game = Game(level_number=2, coop=True)
    puzzle = game.puzzle
    assert game.partner is not None

    assert puzzle.emit_call(game.player, "whistle", actor_index=0)
    for _ in range(5):
        puzzle.update(0.1, game.player, game.partner)
    assert puzzle.elapsed_seconds == pytest.approx(0.5)

    assert puzzle.emit_call(game.partner, "pulse", actor_index=1)
    puzzle.update(0.1, game.player, game.partner)

    assert puzzle.states["garden-harmony-cache"] is True
    assert len(puzzle.call_history_seconds) == 2
    assert puzzle.call_history_seconds[0][:2] == (0, "whistle")
    assert puzzle.call_history_seconds[0][2] == pytest.approx(0.0)
    assert puzzle.call_history_seconds[1][:2] == (1, "pulse")
    assert puzzle.call_history_seconds[1][2] == pytest.approx(0.5)


def test_level_two_scatter_capture_rolls_both_event_ledgers_before_snapshot():
    predator_prey = {
        "species": [
            {
                "species_id": "reef-hunter", "ecosystem_role": "predator",
                "behavior_tags": ("hunts",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 20, "cooldown_seconds": 2,
            },
            {
                "species_id": "silver-minnow", "ecosystem_role": "prey",
                "behavior_tags": ("evades",), "perception_radius": 100,
                "cruise_speed": 0, "pursuit_speed": 0, "escape_speed": 0,
                "turn_rate": 0, "capture_radius": 0, "cooldown_seconds": 0,
            },
        ],
        "relationships": [{
            "id": "reef-hunter-minnow",
            "predator_species": "reef-hunter",
            "prey_species": "silver-minnow",
            "outcome": "scatter",
            "prey_recovery": "remain_absent",
        }],
        "roster": [
            {"id": "hunter-1", "species_id": "reef-hunter",
             "x": 100, "y": 100, "active": True},
            {"id": "minnow-1", "species_id": "silver-minnow",
             "group_id": "level-two-glowfish",
             "x": 110, "y": 100, "active": True},
        ],
        "bounds": (0, 0, 500, 300),
    }
    puzzle = LevelTwoPuzzle(predator_prey=predator_prey)
    puzzle.predator_prey_runtime["processed_event_ids"] = tuple(
        f"historic-hunt-{index}" for index in range(512)
    )
    puzzle.school_runtime.processed_event_ids = [
        f"historic-school-{index}" for index in range(512)
    ]

    for _ in range(10):
        puzzle.update(0.1)

    hunt_ledger = puzzle.predator_prey_runtime["processed_event_ids"]
    school_ledger = puzzle.school_runtime.processed_event_ids
    assert len(hunt_ledger) == len(school_ledger) == 512
    assert hunt_ledger[0] == "historic-hunt-1"
    assert school_ledger[0] == "historic-school-1"
    assert hunt_ledger[-1] == school_ledger[-1]
    assert hunt_ledger[-1].startswith("level-two:")

    hunt_snapshot = puzzle.snapshot_predator_prey()
    school_snapshot = puzzle.school_runtime.snapshot()
    restored = LevelTwoPuzzle(predator_prey=predator_prey)
    assert restored.restore_predator_prey(hunt_snapshot)
    assert restored.school_runtime.restore(school_snapshot)
