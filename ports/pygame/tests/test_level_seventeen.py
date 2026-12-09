from __future__ import annotations

from orca_game.game import Game
from orca_game.level_seventeen import LEVEL_SEVENTEEN_REQUIRED, LevelSeventeenPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def advance(puzzle: LevelSeventeenPuzzle, seconds: float, player: Player | None = None) -> None:
    remaining = seconds
    while remaining > 1e-9:
        step = min(0.05, remaining)
        puzzle.update(step, player)
        remaining -= step


def test_level_seventeen_matches_authored_hadal_traversal_layout():
    level = create_campaign_level(17)

    assert level.id == "level-17"
    assert level.name == "Hadal Depths — Dive 2"
    assert level.world_id == "hadal-depths"
    assert level.world_name == "Hadal Depths"
    assert [(platform.id, platform.x, platform.width) for platform in level.platforms] == [
        ("midnight-rift", 0, 610),
        ("sponge-garden", 770, 930),
        ("vent-chasm", 1840, 900),
        ("abyss-gate", 2900, 1900),
    ]
    assert [(hazard.id, hazard.x, hazard.kind) for hazard in level.hazards] == [
        ("rift-current", 520, "vent"),
        ("glass-spikes", 1330, "spikes"),
        ("smoker-blast", 2700, "vent"),
    ]
    assert [(point.x, point.y, point.platform_index) for point in level.enemy_spawn_points] == [
        (1200, 330, 1),
        (2000, 255, 2),
        (3200, 265, 3),
        (4550, 300, 3),
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-17-1", "golden-krill-17-2", "bubble-shell-17-3",
        "life-17-4", "checkpoint-17-5", "badge-17",
    }


def test_level_seventeen_pressure_puzzle_sequence_and_completion():
    puzzle = LevelSeventeenPuzzle()
    player = at(760, 335)

    puzzle.sonar(player)
    assert "hidden-smoker-receiver" in puzzle.revealed
    puzzle.interact(player)
    assert puzzle.states["hidden-smoker-receiver"]

    puzzle.interact(at(1500, 335))
    puzzle.interact(at(1500, 335))
    assert puzzle.states["west-basalt-baffle"] == 2

    burst_player = at(2180, 345)
    puzzle.interact(at(2180, 345))
    assert puzzle.pressure_warning_seconds > 0
    advance(puzzle, 0.35, burst_player)
    assert burst_player.vx > 0
    assert puzzle.core_vx > 0
    advance(puzzle, 3.0, burst_player)
    assert puzzle.states["smoker-core"] == 1
    assert puzzle.states["smoker-cradle"]

    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    puzzle.interact(at(3600, 335))
    puzzle.interact(at(4250, 330))
    assert puzzle.states["east-basalt-baffle"] == 3
    assert puzzle.states["smoker-regulator"]
    assert puzzle.completed
    assert puzzle.progress == (len(LEVEL_SEVENTEEN_REQUIRED), len(LEVEL_SEVENTEEN_REQUIRED))


def test_smoker_emitter_is_one_shot_and_rearms_after_toggle_and_cooldown():
    puzzle = LevelSeventeenPuzzle()
    puzzle.sonar(at(760, 335))
    puzzle.interact(at(760, 335))
    puzzle.interact(at(1500, 335))
    puzzle.interact(at(1500, 335))
    puzzle.interact(at(2180, 345))
    advance(puzzle, 0.35)
    assert puzzle.pressure_pulse_seconds > 0

    puzzle.interact(at(2180, 345))
    advance(puzzle, 1.8)
    puzzle.interact(at(2180, 345))
    assert puzzle.pressure_warning_seconds > 0


def test_smoker_phase_currents_and_thermal_relay_follow_authored_timing():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=2500, y=300)

    assert puzzle.phase_active
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.update(0.05, player)
    assert player.vx > 0
    assert puzzle.states["smoker-thermal-relay"]

    advance(puzzle, 1.8, player)
    assert not puzzle.phase_active
    assert not puzzle.states["smoker-thermal-relay"]


def test_smoker_cooling_field_tracks_thermal_exposure_and_recovery():
    puzzle = LevelSeventeenPuzzle()
    player = Player(x=3000, y=300)
    puzzle.states["smoker-burst-valve"] = True

    advance(puzzle, 11.1, player)
    assert puzzle.thermal_exposure["smoker-cooling-current"] >= 11.0
    assert "smoker-cooling-current" in puzzle.thermal_warned

    advance(puzzle, 5.1, Player(x=3600, y=300))
    assert puzzle.thermal_exposure["smoker-cooling-current"] == 0


def test_level_seventeen_runtime_selects_its_own_puzzle():
    game = Game(level_number=17)

    assert game.world.number == 17
    assert isinstance(game.puzzle, LevelSeventeenPuzzle)
    assert game.puzzle.progress == (0, len(LEVEL_SEVENTEEN_REQUIRED))
    assert game.puzzle.completed is False
    assert game.boss_arena is None


def test_player_two_receives_hadal_currents_pressure_burst_and_thermal_exposure():
    puzzle = LevelSeventeenPuzzle()
    player_one = Player(x=100, y=100)
    player_two = Player(x=2500, y=300)

    puzzle.update(0.05, player_one, player_two)
    assert player_two.vx > 0
    assert puzzle.partner_thermal_exposure["smoker-hot-plume"] > 0
    assert puzzle.thermal_exposure["smoker-hot-plume"] == 0

    puzzle.states["west-basalt-baffle"] = 2
    puzzle.states["smoker-burst-valve"] = True
    puzzle.pressure_warning_seconds = 0.01
    player_two.x, player_two.y = 2180, 345
    player_two.vx = 0
    player_one.x, player_one.y = 100, 100
    puzzle.update(0.05, player_one, player_two)
    assert player_two.vx > 0



def test_game_runtime_passes_both_divers_to_hadal_special_mechanics():
    game = Game(level_number=17, coop=True)
    game.player.x, game.player.y = 100.0, 100.0
    game.partner.x, game.partner.y = 2500.0, 300.0
    game.update(1 / 60)

    assert game.partner.vx > 0
    assert game.puzzle.partner_thermal_exposure["smoker-hot-plume"] > 0
    assert game.puzzle.thermal_exposure["smoker-hot-plume"] == 0



def test_player_two_thermal_warning_is_independent_from_player_one():
    puzzle = LevelSeventeenPuzzle()
    puzzle.states["smoker-burst-valve"] = True
    player_one = Player(x=100, y=100)
    player_two = Player(x=3000, y=300)
    partner_warning_seen = False

    for _ in range(230):
        puzzle.update(0.05, player_one, player_two)
        partner_warning_seen = partner_warning_seen or bool(puzzle.partner_thermal_warning)

    assert partner_warning_seen
    assert puzzle.partner_thermal_exposure["smoker-cooling-current"] >= 11.0
    assert puzzle.thermal_exposure["smoker-cooling-current"] == 0.0
