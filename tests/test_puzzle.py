"""Requirements referenced by this module: OG-PUZZLE-001, OG-L01-001, OG-L02-001, OG-L03-001, OG-L04-001."""

from orca_game.models import Player
import pytest

from orca_game.puzzle import LevelOnePuzzle


def test_level_one_devices_require_the_authored_activation_order():
    puzzle = LevelOnePuzzle()
    player = Player(x=850 - 33, y=430 - 21)

    message = puzzle.interact(player)

    assert not puzzle.states["bubble-vent"]
    assert "outer coral bud" in message.lower()

    player.x = 620 - 33
    player.y = 385 - 21
    puzzle.interact(player)
    assert puzzle.states["outer-bud"]

    player.x = 850 - 33
    player.y = 430 - 21
    puzzle.interact(player)
    assert puzzle.states["bubble-vent"]


def test_shell_nursery_requires_bubble_vent():
    puzzle = LevelOnePuzzle()
    player = Player(x=1510 - 33, y=260 - 21)

    message = puzzle.interact(player)

    assert not puzzle.states["shell-organism"]
    assert "bubble gate" in message.lower()

    puzzle.states["bubble-vent"] = True
    puzzle.interact(player)
    assert puzzle.states["shell-organism"]


def test_puzzle_completes_only_when_all_six_required_devices_are_active():
    puzzle = LevelOnePuzzle()
    assert puzzle.progress == (0, 6)
    assert not puzzle.completed

    for device_id in ("outer-bud", "bubble-vent", "shell-organism", "nursery-bud", "reef-anemone", "gate-bud"):
        puzzle.states[device_id] = True

    assert puzzle.progress == (6, 6)
    assert puzzle.completed


def test_currents_activate_only_after_their_linked_device():
    puzzle = LevelOnePuzzle()
    player = Player(x=800, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    assert player.current_surf_multiplier == 1

    puzzle.states["outer-bud"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 82
    assert player.current_flow_y == -18
    assert player.current_surf_multiplier == 1.28


def test_optional_seedshot_bud_requires_outer_bud_and_expires_after_fourteen_seconds():
    puzzle = LevelOnePuzzle()

    assert not puzzle.activate_seedshot_bud()
    assert not puzzle.states["seedshot-bud"]

    puzzle.states["outer-bud"] = True
    assert puzzle.activate_seedshot_bud()
    assert puzzle.states["seedshot-bud"]

    puzzle.update(13.9)
    assert puzzle.states["seedshot-bud"]
    puzzle.update(0.2)
    assert not puzzle.states["seedshot-bud"]


def test_level_two_anemone_sequence_must_be_activated_in_order():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    player = Player(x=2100 - 33, y=255 - 21)

    message = puzzle.interact(player)
    assert not puzzle.states["crosscurrent-anemone"]
    assert "blue basin" in message.lower()

    player.x = 700 - 33
    player.y = 390 - 21
    puzzle.interact(player)
    assert puzzle.states["blue-anemone"]

    player.x = 2100 - 33
    player.y = 255 - 21
    puzzle.interact(player)
    assert puzzle.states["crosscurrent-anemone"]

    player.x = 3300 - 33
    player.y = 390 - 21
    puzzle.interact(player)
    assert puzzle.states["hollow-anemone"]
    assert puzzle.sequence_index == 3


def test_level_two_pearl_shell_cannot_move_until_crosscurrent_is_awake():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    player = Player(x=2870 - 33, y=430 - 21)

    blocked = puzzle.nearest(player)
    assert blocked is not None
    assert blocked.id == "garden-shell-weight"
    assert "crosscurrent anemone" in puzzle.interact(player).lower()
    assert puzzle.shell_position == 0

    puzzle.states["crosscurrent-anemone"] = True
    puzzle.sequence_index = 2
    device = puzzle.nearest(player)
    assert device is not None
    assert device.id == "garden-shell-weight"

    puzzle.interact(player)
    assert puzzle.shell_position == 1
    assert not puzzle.states["shell-plate"]

    player.x = 2970 - 33
    player.y = 430 - 21
    puzzle.interact(player)
    assert puzzle.shell_position == 2
    assert puzzle.states["shell-plate"]
    assert puzzle.progress == (3, 6)


def test_level_two_garden_lantern_requires_sequence_and_shell_plate():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    player = Player(x=4100 - 33, y=270 - 21)

    puzzle.nearest(player)
    message = puzzle.interact(player)
    assert not puzzle.states["garden-lantern"]
    assert "sequence" in message.lower()

    for device_id in ("blue-anemone", "crosscurrent-anemone", "hollow-anemone"):
        puzzle.states[device_id] = True
    puzzle.sequence_index = 3

    message = puzzle.interact(player)
    assert not puzzle.states["garden-lantern"]
    assert "pressure plate" in message.lower()

    puzzle.states["garden-shell-weight"] = 2
    puzzle.states["shell-plate"] = True
    puzzle.interact(player)
    assert puzzle.states["garden-lantern"]
    assert puzzle.completed


def test_level_two_shell_plate_activates_authored_surf_current():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    player = Player(x=3200, y=330)

    puzzle.update_currents(player)
    assert player.current_surf_multiplier == 1.0

    puzzle.states["shell-plate"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 170
    assert player.current_flow_y == -90
    assert player.current_surf_multiplier == 1.24


def test_level_two_shell_shows_crosscurrent_prerequisite_hint_before_it_can_move():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    player = Player(x=2870 - 33, y=430 - 21)

    device = puzzle.nearest(player)
    assert device is not None
    assert device.id == "garden-shell-weight"
    message = puzzle.interact(player)

    assert puzzle.shell_position == 0
    assert "crosscurrent anemone" in message.lower()


def test_level_two_glowfish_school_uses_individual_runtime_members():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    assert len(puzzle.school_runtime.members) == 5
    before = {member["id"]: (member["x"], member["y"]) for member in puzzle.school_runtime.members}

    destinations = puzzle.scatter_school({"x": 400, "y": 320})
    assert set(destinations) == set(before)
    assert puzzle.school_runtime.state == "scattered"

    puzzle.update(0.1)
    after = {member["id"]: (member["x"], member["y"]) for member in puzzle.school_runtime.members}
    assert any(after[key] != before[key] for key in before)
    assert len(after) == 5



def test_level_two_authorized_scatter_capture_bridges_only_to_protected_school_identity():
    from orca_game.puzzle import LevelTwoPuzzle

    puzzle = LevelTwoPuzzle()
    relationship = {
        "id": "reef-hunt", "predator_species": "reef-shark",
        "prey_species": "silver-fish", "enabled": True,
        "outcome": "scatter", "prey_recovery": "return_to_school",
    }
    predator = {"id": "predator-1", "species_id": "reef-shark",
                "active": True, "x": 400.0, "y": 320.0}
    prey = {"id": "glowfish-0", "species_id": "silver-fish",
            "group_id": "level-two-glowfish", "active": True,
            "protected": False, "huntable": True}
    ownership = {"predator_id": predator["id"],
                 "relationship_id": relationship["id"], "target_id": prey["id"]}
    creature_roster = [
        {"id": "predator-1", "active": True, "species_id": "reef-shark"},
        {"id": "glowfish-0", "active": True, "species_id": "silver-fish"},
    ]
    args = {
        "event_id": "capture-1", "relationship": relationship,
        "predator": predator, "prey": prey, "ownership": ownership,
        "hunt_state": "capture", "creature_roster": creature_roster,
    }

    outcome = puzzle.apply_hunt_outcome_to_school(**args)
    assert outcome["applied"] is True
    assert outcome["roster_transition"]["applied"] is True
    updated = {actor["id"]: actor for actor in outcome["roster_transition"]["roster"]}
    assert updated["glowfish-0"]["lifecycle_state"] == "scattered"
    assert updated["predator-1"]["hunt_state"] == "cooldown"
    assert all("lifecycle_state" not in actor and "hunt_state" not in actor for actor in creature_roster)
    assert puzzle.school_runtime.state == "scattered"
    rejected = LevelTwoPuzzle()
    with pytest.raises(ValueError, match="hunt lifecycle actors must exist and be active in roster"):
        rejected.apply_hunt_outcome_to_school(
            **{**args, "event_id": "capture-invalid-roster", "creature_roster": [creature_roster[1]]}
        )
    assert rejected.school_runtime.state == "schooling"
    assert rejected.school_runtime.processed_event_ids == []
    duplicate = puzzle.apply_hunt_outcome_to_school(**args)
    assert duplicate["duplicate"] is True
    saved_school = puzzle.school_runtime.snapshot()
    restored = LevelTwoPuzzle()
    assert restored.school_runtime.restore(saved_school)
    assert restored.apply_hunt_outcome_to_school(**args)["duplicate"] is True

    unrelated = {**prey, "group_id": "another-school"}
    assert puzzle.apply_hunt_outcome_to_school(
        **{**args, "event_id": "capture-2", "prey": unrelated}
    ) is None
    protected = {**prey, "protected": True}
    assert puzzle.apply_hunt_outcome_to_school(
        **{**args, "event_id": "capture-3", "prey": protected}
    ) is None

def test_level_one_guardian_weakness_window_uses_seconds():
    puzzle = LevelOnePuzzle()
    for device_id in ("outer-bud", "bubble-vent", "shell-organism",
                      "nursery-bud", "reef-anemone", "gate-bud"):
        puzzle.states[device_id] = True

    puzzle.sonar(Player())
    assert puzzle.boss_window_seconds == pytest.approx(2.2)
    assert puzzle.is_boss_vulnerable()

    puzzle.update(1.0)
    assert puzzle.boss_window_seconds == pytest.approx(1.2)
    puzzle.update(1.2)
    assert puzzle.boss_window_seconds == 0.0
    assert not puzzle.is_boss_vulnerable()


def test_authored_current_field_templates_are_immutable_between_puzzle_instances():
    from dataclasses import FrozenInstanceError

    from orca_game.puzzle import LEVEL_ONE_CURRENTS, LEVEL_TWO_CURRENT

    with pytest.raises(FrozenInstanceError):
        LEVEL_ONE_CURRENTS[0].vx = 999.0
    with pytest.raises(FrozenInstanceError):
        LEVEL_TWO_CURRENT.vx = 999.0
