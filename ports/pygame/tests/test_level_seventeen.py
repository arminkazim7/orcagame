from __future__ import annotations

from orca_game.game import Game
from orca_game.level_seventeen import LEVEL_SEVENTEEN_REQUIRED, LevelSeventeenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_hidden_receiver_and_western_baffle_gate_the_burst_valve():
    puzzle = LevelSeventeenPuzzle()

    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 0
    assert "sonar" in puzzle.last_hint.lower()

    puzzle.sonar(at(760, 335))
    assert "hidden-smoker-receiver" in puzzle.revealed
    puzzle.interact(at(760, 335))
    assert puzzle.states["hidden-smoker-receiver"]

    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 1
    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 2

    puzzle.interact(at(2180, 345))
    assert puzzle.states["smoker-burst-valve"]


def test_pressure_pulse_impacts_player_and_moves_core_toward_cradle():
    puzzle = LevelSeventeenPuzzle()
    puzzle.states["west-basalt-baffle"] = 2
    puzzle.states["smoker-burst-valve"] = True
    player = at(2600, 345)

    puzzle.update(0.01)
    puzzle.update_environment(player, 0.1)

    core = next(device for device in puzzle.devices if device.id == "smoker-core")
    assert player.vx > 0
    assert core.x > 2500
    assert puzzle.states["smoker-core"] == 0


def test_core_cradle_unlocks_eastern_baffle_and_regulator():
    puzzle = LevelSeventeenPuzzle()

    puzzle.states["hidden-smoker-receiver"] = True
    puzzle.states["west-basalt-baffle"] = 2
    puzzle.states["smoker-burst-valve"] = True
    puzzle.interact(at(2500, 345))

    assert puzzle.states["smoker-core"] == 1
    assert puzzle.states["smoker-cradle"] is True

    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    assert puzzle.states["east-basalt-baffle"] == 3

    puzzle.interact(at(4250, 330))
    assert puzzle.states["smoker-regulator"] is True
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SEVENTEEN_REQUIRED), len(LEVEL_SEVENTEEN_REQUIRED))


def test_smoker_phase_timing_and_middle_current_follow_authored_cycle():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=2450, y=300)

    assert puzzle.phase_active_now
    puzzle.update_currents(player)
    assert player.current_flow_x == 105

    puzzle.update(1.8)
    assert not puzzle.phase_active_now
    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.update(2.5)
    assert puzzle.phase_active_now


def test_thermal_plume_and_cooling_field_track_exposure_and_relay_hysteresis():
    puzzle = LevelSeventeenPuzzle()
    hot_player = at(2600, 335)

    damage = puzzle.update_environment(hot_player, 7.0)
    assert damage is True
    assert puzzle.states["smoker-thermal-relay"] is True
    assert puzzle.hot_exposure_seconds == 0

    puzzle.states["smoker-burst-valve"] = True
    cold_player = at(3100, 335)
    damage = puzzle.update_environment(cold_player, 11.0)
    assert damage is True
    assert puzzle.states["smoker-thermal-relay"] is False
    assert puzzle.cold_exposure_seconds == 0


def test_level_seventeen_authored_layout_and_runtime_selection():
    level = create_campaign_level(17)
    game = Game(level_number=17)

    assert level.id == "level-17"
    assert level.name == "Hadal Depths — Dive 2"
    assert level.world_id == "hadal-depths"
    assert level.world_name == "Hadal Depths"
    assert [(item.id, item.x, item.width) for item in level.platforms] == [
        ("midnight-rift", 0, 610),
        ("sponge-garden", 770, 930),
        ("vent-chasm", 1840, 900),
        ("abyss-gate", 2900, 1900),
    ]
    assert [item.id for item in level.hazards] == ["rift-current", "glass-spikes", "smoker-blast"]
    assert len(level.decorations) == 9
    assert [(item.x, item.y, item.platform_index) for item in level.enemy_spawn_points] == [
        (1200, 330, 1), (2000, 255, 2), (3200, 265, 3), (4550, 300, 3)
    ]
    assert game.world.number == 17
    assert isinstance(game.puzzle, LevelSeventeenPuzzle)
    assert game.boss_arena is None


def test_western_and_eastern_currents_follow_baffle_orientation():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=1350, y=300)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["west-basalt-baffle"] = 2
    puzzle.update_currents(player)
    assert (player.current_flow_x, player.current_flow_y) == (95, -8)

    player.x = 3400
    puzzle.states["east-basalt-baffle"] = 3
    puzzle.update_currents(player)
    assert (player.current_flow_x, player.current_flow_y) == (90, 8)
