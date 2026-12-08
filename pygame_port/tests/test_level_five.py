from __future__ import annotations

import pytest

from orca_game.game import Game
from orca_game.level_five import LevelFivePuzzle
from orca_game.models import Player
from orca_game.world import create_campaign_level


def _interact_at(puzzle: LevelFivePuzzle, device_id: str) -> str:
    device = next(device for device in puzzle.devices if device.id == device_id)
    player = Player(x=device.x - 33, y=device.y - 21)
    return puzzle.interact(player)


def test_sunken_ruins_level_five_matches_authored_layout():
    level = create_campaign_level(5)

    assert level.id == "level-05"
    assert level.name == "Sunken Ruins — Dive 2"
    assert level.world_id == "sunken-ruins"
    assert level.width == 4_800
    assert len(level.platforms) == 13
    assert len(level.hazards) == 3
    assert len(level.decorations) == 9
    assert len(level.enemy_spawn_points) == 4

    assert level.platforms[0].id == "gallery-west"
    assert level.platforms[4].id == "mosaic-step"
    assert level.platforms[8].id == "broken-roof"
    assert (level.hazards[0].id, level.hazards[0].x) == ("cracked-floor", 480)
    assert (level.enemy_spawn_points[2].x, level.enemy_spawn_points[2].y) == (2350, 270)


def test_sunken_ruins_level_five_pickups_checkpoint_badge_and_double_shot():
    level = create_campaign_level(5)
    items = {item.id: item for item in level.collectibles}

    assert len(items) == 7
    assert (items["sea-berry-5-1"].x, items["sea-berry-5-1"].y) == (900, 365)
    assert (items["checkpoint-5-5"].x, items["checkpoint-5-5"].y) == (1900, 465)
    assert (items["badge-5"].x, items["badge-5"].y) == (2025, 360)
    assert (items["double-shot-5"].x, items["double-shot-5"].y) == (2400, 444)


def test_game_can_start_flooded_archives_with_five_enemies():
    game = Game(level_number=5)

    assert game.world.number == 5
    assert isinstance(game.puzzle, LevelFivePuzzle)
    assert len(game.walkers.living()) == 5


def test_relic_requires_west_current_and_repel_polarity():
    puzzle = LevelFivePuzzle()

    _interact_at(puzzle, "archive-iron-relic")
    assert puzzle.states["archive-iron-relic"] == 0
    assert "west current valve" in puzzle.last_hint

    _interact_at(puzzle, "west-current-gate")
    _interact_at(puzzle, "archive-iron-relic")
    assert puzzle.states["archive-iron-relic"] == 0
    assert "repel" in puzzle.last_hint


def test_flooded_archives_required_sequence_opens_archive_lift():
    puzzle = LevelFivePuzzle()

    _interact_at(puzzle, "reservoir-gate")
    _interact_at(puzzle, "west-current-gate")
    _interact_at(puzzle, "archive-polarity-control")
    _interact_at(puzzle, "archive-polarity-control")
    assert puzzle.states["archive-polarity-control"] == 2

    _interact_at(puzzle, "archive-iron-relic")
    assert puzzle.states["archive-iron-relic"] == 1
    assert puzzle.states["archive-magnetic-cradle"] is True
    assert puzzle.relic_x == 2600

    _interact_at(puzzle, "east-waterwheel-gate")
    assert puzzle.states["east-waterwheel-gate"] is True

    # The stone weight is pushed through the two intermediate stops.
    first_position = next(item for item in puzzle.devices if item.id == "archive-weight")
    puzzle.interact(Player(x=first_position.x - 33, y=first_position.y - 21))
    assert puzzle.states["archive-weight"] == 1
    second_position = next(item for item in puzzle.devices if item.id == "archive-weight")
    puzzle.interact(Player(x=second_position.x - 33, y=second_position.y - 21))

    assert puzzle.states["archive-weight"] == 2
    assert puzzle.states["archive-cradle"] is True
    assert puzzle.progress == (8, 8)
    assert puzzle.completed


def test_east_waterwheel_gate_is_blocked_until_magnetic_relic_is_seated():
    puzzle = LevelFivePuzzle()

    _interact_at(puzzle, "east-waterwheel-gate")

    assert puzzle.states["east-waterwheel-gate"] is False
    assert "magnetic cradle" in puzzle.last_hint


@pytest.mark.parametrize(
    ("gate", "position", "expected_vx"),
    [
        ("reservoir-gate", (1200, 350), 115.0),
        ("west-current-gate", (2200, 350), -130.0),
        ("east-waterwheel-gate", (3300, 350), 145.0),
        ("east-waterwheel-gate", (4100, 350), 130.0),
    ],
)
def test_authored_archive_current_fields_apply_only_when_their_gate_is_open(
    gate: str, position: tuple[float, float], expected_vx: float
):
    puzzle = LevelFivePuzzle()
    player = Player(x=position[0] - 33, y=position[1] - 21)

    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    if gate == "east-waterwheel-gate":
        puzzle.states["archive-magnetic-cradle"] = True
    _interact_at(puzzle, gate)
    puzzle.update_currents(player)

    assert player.current_flow_x == pytest.approx(expected_vx)
    assert player.current_flow_y == 0


def test_level_six_remains_explicitly_unported():
    with pytest.raises(NotImplementedError, match="has not been migrated"):
        create_campaign_level(6)



def test_flooded_archives_sequence_runs_through_game_input_handler_and_unlocks_exit():
    game = Game(level_number=5)

    def interact_at(device_id: str) -> None:
        device = next(item for item in game.puzzle.devices if item.id == device_id)
        game.player.x = device.x - game.player.width / 2
        game.player.y = device.y - game.player.height / 2
        game.input.set_control("interact", True)
        game._try_interact()
        game.input.set_control("interact", False)
        game._try_interact()

    for device_id in (
        "reservoir-gate",
        "west-current-gate",
        "archive-polarity-control",
        "archive-polarity-control",
        "archive-iron-relic",
        "east-waterwheel-gate",
        "archive-weight",
        "archive-weight",
    ):
        interact_at(device_id)

    assert game.puzzle.completed
    assert game.puzzle.progress == (8, 8)
    assert "archive lift is powered" in game.status_message.lower()

    x, y, _, _ = game.world.exit_bounds
    game.player.x, game.player.y = x, y
    game._check_exit()
    assert game.level_complete
