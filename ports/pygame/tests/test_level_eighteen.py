from __future__ import annotations

from orca_game.game import Game
from orca_game.level_eighteen import LEVEL_EIGHTEEN_REQUIRED, LevelEighteenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def solve_engine(puzzle: LevelEighteenPuzzle) -> None:
    puzzle.interact(at(700, 340))
    puzzle.interact(at(1450, 335))
    puzzle.interact(at(1450, 335))
    puzzle.sonar(at(2300, 330))
    puzzle.interact(at(2300, 330))
    puzzle.interact(at(3000, 340))
    for _ in range(3):
        puzzle.interact(at(3600, 335))
    puzzle.interact(at(4250, 330))


def test_level_eighteen_authored_layout_and_hadal_sovereign_arena():
    level = create_campaign_level(18)

    assert level.id == "level-18"
    assert level.name == "Hadal Depths — Dive 3"
    assert level.world_id == "hadal-depths"
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("abyss-threshold", 0, 800),
        ("biolume-cavern", 960, 900),
        ("leviathan-rise", 2020, 900),
        ("hadal-throne", 3080, 1720),
    ]
    assert [(h.id, h.x, h.kind) for h in level.hazards] == [
        ("throne-vent-a", 720, "vent"),
        ("throne-spines", 1900, "spikes"),
        ("throne-vent-b", 2900, "vent"),
    ]
    assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
        (1100, 340, 1), (1900, 260, 2), (3300, 270, 3), (4550, 315, 3)
    ]
    assert level.boss_id == "hadal-sovereign"
    assert {item.id for item in level.collectibles} == {
        "sea-berry-18-1", "golden-krill-18-2", "bubble-shell-18-3",
        "life-18-4", "checkpoint-18-5", "badge-18",
    }


def test_abyssal_engine_dependency_chain_and_optical_routes():
    puzzle = LevelEighteenPuzzle()

    puzzle.interact(at(1450, 335))
    assert puzzle.states["intake-deflector"] == 0
    assert "open the engine intake valve" in puzzle.last_hint.lower()

    puzzle.interact(at(700, 340))
    puzzle.interact(at(1450, 335))
    puzzle.interact(at(1450, 335))
    assert puzzle.states["intake-prism"]
    assert any("intake deflector" in str(segment["source"]) for segment in puzzle.beam_segments)

    puzzle.sonar(at(2300, 330))
    assert "hidden-echo-receiver" in puzzle.revealed
    puzzle.interact(at(2300, 330))
    puzzle.interact(at(3000, 340))
    for _ in range(3):
        puzzle.interact(at(3600, 335))
    assert puzzle.states["engine-prism"]
    puzzle.interact(at(4250, 330))

    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_EIGHTEEN_REQUIRED), len(LEVEL_EIGHTEEN_REQUIRED))
    assert puzzle.states["engine-heart"]
    assert len(puzzle.beam_segments) == 4


def test_pressure_coil_emitter_relay_water_and_currents():
    puzzle = LevelEighteenPuzzle()
    puzzle.states["pressure-coil"] = True
    player = Player(x=2967, y=180)

    puzzle.update(0.05, player)
    assert puzzle.pressure_pulse_seconds > 0
    assert player.vy < 0

    basin_player = Player(x=2300, y=300)
    puzzle.update_environment(basin_player, 0.05)
    assert puzzle.water_surface_y < 440
    assert basin_player.vy < 0

    current_player = Player(x=900, y=300)
    puzzle.states["intake-deflector"] = 2
    puzzle.update_currents(current_player)
    assert current_player.current_flow_x == 115

    current_player.x = 2300
    puzzle.update_currents(current_player)
    assert current_player.current_flow_y == -115

    current_player.x = 3300
    puzzle.states["light-coil"] = 3
    puzzle.update_currents(current_player)
    assert current_player.current_flow_x == 120


def test_hadal_sovereign_station_exposes_core_after_engine_restart():
    puzzle = LevelEighteenPuzzle()
    solve_engine(puzzle)
    assert puzzle.completed

    puzzle.sonar(at(4480, 335))
    assert puzzle.is_boss_vulnerable()
    puzzle.update(puzzle.boss_weakness_window_seconds)
    assert not puzzle.is_boss_vulnerable()

    puzzle.sonar(at(4480, 335))
    assert "recharging" in puzzle.last_hint.lower()
    puzzle.update(puzzle.boss_station_cooldown_seconds)
    puzzle.sonar(at(4480, 335))
    assert puzzle.is_boss_vulnerable()


def test_game_selects_level_eighteen_puzzle_and_boss():
    game = Game(level_number=18)

    assert game.world.number == 18
    assert game.world.boss_id == "hadal-sovereign"
    assert isinstance(game.puzzle, LevelEighteenPuzzle)
    assert game.puzzle.progress == (0, len(LEVEL_EIGHTEEN_REQUIRED))
    assert game.boss_arena == (3080, 480, 1720, 210)
