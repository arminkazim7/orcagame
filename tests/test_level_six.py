"""Requirements referenced by this module: OG-L06-001, OG-BOSS-002."""

from __future__ import annotations

import pytest

from orca_game.bosses import BOSS_DEFINITIONS
from orca_game.game import Game
from orca_game.level_six import LevelSixPuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def _interact_at(puzzle: LevelSixPuzzle, device_id: str) -> str:
    device = next(device for device in puzzle.devices if device.id == device_id)
    player = Player(x=device.x - 33, y=device.y - 21)
    return puzzle.interact(player)


def _step_until(puzzle: LevelSixPuzzle, predicate, frames: int = 900) -> None:
    for _ in range(frames):
        puzzle.update(1 / 60)
        if predicate():
            return
    assert predicate(), "movable core did not reach its cradle"


def _complete_sanctuary(puzzle: LevelSixPuzzle) -> None:
    _interact_at(puzzle, "weight-gallery")
    _interact_at(puzzle, "colossus-attractor")
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-west"])
    _interact_at(puzzle, "colossus-repeller")
    _interact_at(puzzle, "colossus-repeller")
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
    _interact_at(puzzle, "observatory-mirror")
    _interact_at(puzzle, "observatory-mirror")
    _interact_at(puzzle, "engine-valve-a")
    _interact_at(puzzle, "engine-valve-b")


def test_sunken_ruins_level_six_has_authored_colossus_arena():
    level = create_campaign_level(6)

    assert level.id == "level-06"
    assert level.name == "Sunken Ruins — Dive 3"
    assert level.world_id == "sunken-ruins"
    assert level.width == 8_200
    assert len(level.platforms) == 5
    assert len(level.hazards) == 3
    assert len(level.decorations) == 16
    assert len(level.enemy_spawn_points) == 4
    assert level.boss_id == "ruin-colossus"


def test_level_six_checkpoint_and_campaign_badge_are_on_the_floor():
    level = create_campaign_level(6)
    items = {item.id: item for item in level.collectibles}

    assert len(items) == 6
    assert (items["checkpoint-6-5"].x, items["checkpoint-6-5"].y) == (3000, 465)
    assert (items["badge-6"].x, items["badge-6"].y) == (4510, 442)
    assert items["golden-krill-6-2"].power_up == "golden-krill"


def test_game_connects_the_ruin_colossus_boss_to_level_six():
    game = Game(level_number=6)

    assert game.world.boss_id == "ruin-colossus"
    assert game.boss_arena == (6500, 480, 1700, 210)
    assert BOSS_DEFINITIONS["ruin-colossus"].name == "Ruin Colossus"


def test_magnetic_core_requires_coils_and_moves_continuously_between_cradles():
    puzzle = LevelSixPuzzle()

    _interact_at(puzzle, "colossus-magnetic-core")
    assert puzzle.states["colossus-magnetic-core"] == 0
    assert "western coil" in puzzle.last_hint

    _interact_at(puzzle, "colossus-attractor")
    start_x = puzzle.core_x
    puzzle.update(1 / 60)
    assert puzzle.core_x < start_x
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-west"])
    assert puzzle.states["colossus-magnetic-core"] == 1

    _interact_at(puzzle, "colossus-magnetic-core")
    assert "eastern coil" in puzzle.last_hint
    _interact_at(puzzle, "colossus-repeller")
    _interact_at(puzzle, "colossus-repeller")
    west_x = puzzle.core_x
    puzzle.update(1 / 60)
    assert puzzle.core_x > west_x
    _step_until(puzzle, lambda: puzzle.states["colossus-core-cradle-east"])
    assert puzzle.states["colossus-magnetic-core"] == 2


def test_colossus_sanctuary_powers_the_prism_and_all_required_systems():
    puzzle = LevelSixPuzzle()

    _complete_sanctuary(puzzle)

    assert puzzle.states["colossus-magnetic-core"] == 2
    assert puzzle.states["colossus-core-cradle-east"] is True
    assert puzzle.states["colossus-pressure-plate"] is True
    assert puzzle.states["colossus-prism"] is True
    assert puzzle.progress == (11, 11)
    assert puzzle.completed
    assert len(puzzle.beam_segments) == 2


def test_observatory_mirror_requires_core_in_eastern_cradle():
    puzzle = LevelSixPuzzle()

    _interact_at(puzzle, "observatory-mirror")

    assert puzzle.states["observatory-mirror"] == 0
    assert "eastern cradle" in puzzle.last_hint


def test_sonar_only_exposes_the_ruin_colossus_after_puzzle_completion():
    puzzle = LevelSixPuzzle()
    player = Player()

    assert puzzle.sonar(player) is False
    assert puzzle.is_boss_vulnerable() is False

    _complete_sanctuary(puzzle)
    assert puzzle.sonar(player) is True
    assert puzzle.is_boss_vulnerable() is True
    assert "COLOSSUS RUNE CORE EXPOSED" in puzzle.last_hint

    puzzle.update(4.0)
    assert puzzle.is_boss_vulnerable() is True
    puzzle.update(1.01)
    assert puzzle.is_boss_vulnerable() is False


@pytest.mark.parametrize(
    ("valve", "position", "expected_vx", "expected_vy"),
    [
        ("engine-valve-a", (5800, 350), 90.0, -12.0),
        ("engine-valve-b", (6200, 350), 105.0, 12.0),
    ],
)
def test_pressure_valves_activate_separate_authored_current_fields(
    valve: str, position: tuple[float, float], expected_vx: float, expected_vy: float
):
    puzzle = LevelSixPuzzle()
    player = Player(x=position[0] - 33, y=position[1] - 21)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    assert player.current_flow_y == 0

    _interact_at(puzzle, valve)
    puzzle.update_currents(player)

    assert player.current_flow_x == pytest.approx(expected_vx)
    assert player.current_flow_y == pytest.approx(expected_vy)


def test_campaign_level_seven_is_connected_to_its_authored_runtime():
    from orca_game.level_seven import LevelSevenPuzzle

    level = create_campaign_level(7)
    game = Game(level_number=7)

    assert level.id == "level-07"
    assert isinstance(game.puzzle, LevelSevenPuzzle)


def test_completing_level_six_and_entering_arena_spawns_ruin_colossus():
    game = Game(level_number=6)
    _complete_sanctuary(game.puzzle)
    game.player.x = 6_520

    game._start_boss_if_ready()

    assert game.boss_started is True
    assert game.bosses.boss is not None
    assert game.bosses.boss.id == "ruin-colossus"
    assert game.bosses.boss.health == 42


def test_game_sonar_opens_ruin_colossus_weak_point_window():
    game = Game(level_number=6)
    _complete_sanctuary(game.puzzle)
    game.player.x = 6_520
    game._start_boss_if_ready()

    game.input.press_key("q")
    game._try_sonar()

    assert game.puzzle.is_boss_vulnerable()
    assert "COLOSSUS RUNE CORE EXPOSED" in game.status_message


def test_level_six_core_uses_shared_attract_and_repel_field_specs():
    from orca_game.level_six import CORE_FIELDS

    puzzle = LevelSixPuzzle()

    assert puzzle.core_objects.fields == ()
    assert [field.type for field in CORE_FIELDS] == ["attract", "repel"]
    assert [field.source_id for field in CORE_FIELDS] == [
        "colossus-attractor", "colossus-repeller"
    ]
    assert puzzle.core_objects.specs["colossus-magnetic-core"].field_response_tags == frozenset({
        "attractible", "repellible"
    })



def test_level_six_interactive_stations_have_clear_separation():
    puzzle = LevelSixPuzzle()
    interactive_ids = {
        "weight-gallery", "colossus-attractor", "colossus-repeller",
        "colossus-magnetic-core", "observatory-mirror",
        "engine-valve-a", "engine-valve-b",
    }
    devices = [device for device in puzzle.devices if device.id in interactive_ids]

    for index, first in enumerate(devices):
        for second in devices[index + 1:]:
            distance = ((first.x - second.x) ** 2 + (first.y - second.y) ** 2) ** 0.5
            assert distance >= 125.0, f"{first.id} overlaps {second.id}"


def test_level_six_expanded_floor_sections_cover_the_longer_route():
    level = create_campaign_level(6)

    assert level.platforms[-1].x == 6_500
    assert level.platforms[-1].x + level.platforms[-1].width == level.width
    assert level.exit_bounds[0] + level.exit_bounds[2] <= level.width
    assert level.enemy_spawn_points[-1].platform_index == 4


def test_required_progress_does_not_alias_boolean_and_integer_states():
    puzzle = LevelSixPuzzle()
    expected = {
        "weight-gallery": 1,
        "colossus-pressure-plate": True,
        "observatory-mirror": 2,
        "colossus-prism": True,
        "engine-valve-a": True,
        "engine-valve-b": True,
        "colossus-attractor": 1,
        "colossus-repeller": 2,
        "colossus-magnetic-core": 2,
        "colossus-core-cradle-west": True,
        "colossus-core-cradle-east": True,
    }
    puzzle.states.update(expected)
    assert puzzle.completed
    assert puzzle.progress == (11, 11)

    puzzle.states["colossus-attractor"] = True
    assert not puzzle.completed
    assert puzzle.progress == (10, 11)
    attractor = next(device for device in puzzle.devices if device.id == "colossus-attractor")
    assert puzzle._interactive(attractor)

    puzzle.states.update(expected)
    puzzle.states["engine-valve-a"] = 1
    assert not puzzle.completed
    assert puzzle.progress == (10, 11)

    player = Player(x=5800 - 33, y=350 - 21)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0
