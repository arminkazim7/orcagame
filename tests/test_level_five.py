"""Requirements referenced by this module: OG-L05-001, OG-PUZZLE-001, OG-MOVABLE-OBJECT-001."""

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


def _settle_relic(puzzle: LevelFivePuzzle, frames: int = 600) -> None:
    """Run the continuous relic physics with the swimmer out of reach."""
    far = Player(x=10.0, y=10.0)
    for _ in range(frames):
        puzzle.update(1 / 60, far)


def _push_weight(puzzle: LevelFivePuzzle, frames: int = 400) -> None:
    """Hold a swimmer against the stone weight, pushing east at full speed."""
    pusher = Player()
    for _ in range(frames):
        pusher.x = puzzle.weight_x - 24 - pusher.width + 10
        pusher.y = puzzle.weight_y - pusher.height / 2
        pusher.vx = 180.0
        puzzle.update(1 / 60, pusher)


def test_sunken_ruins_level_five_matches_authored_layout():
    level = create_campaign_level(5)

    assert level.id == "level-05"
    assert level.name == "Sunken Ruins — Dive 2"
    assert level.world_id == "sunken-ruins"
    assert level.width == 4_800
    assert len(level.platforms) == 4
    assert len(level.hazards) == 3
    assert len(level.decorations) == 16
    assert len(level.enemy_spawn_points) == 4

    assert level.platforms[0].id == "gallery-west"
    assert [platform.id for platform in level.platforms] == [
        "gallery-west", "gallery-centre", "collapsed-hall", "gallery-east",
    ]
    assert (level.hazards[0].id, level.hazards[0].x) == ("cracked-floor", 480)
    assert (level.enemy_spawn_points[2].x, level.enemy_spawn_points[2].y) == (2350, 270)


def test_sunken_ruins_level_five_pickups_checkpoint_badge_and_double_shot():
    level = create_campaign_level(5)
    items = {item.id: item for item in level.collectibles}

    assert len(items) == 7
    assert (items["sea-berry-5-1"].x, items["sea-berry-5-1"].y) == (900, 442)
    assert (items["checkpoint-5-5"].x, items["checkpoint-5-5"].y) == (1900, 465)
    assert (items["badge-5"].x, items["badge-5"].y) == (2270, 442)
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
    assert puzzle.states["archive-iron-relic"] == 0, "the relic is no longer teleported by interaction"
    _settle_relic(puzzle)
    assert puzzle.states["archive-iron-relic"] == 1
    assert puzzle.states["archive-magnetic-cradle"] is True
    assert puzzle.relic_x == pytest.approx(2600, abs=1.0)

    _interact_at(puzzle, "east-waterwheel-gate")
    assert puzzle.states["east-waterwheel-gate"] is True

    # The stone weight is pushed through its intermediate stop into the cradle.
    _push_weight(puzzle)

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


def test_relic_is_carried_continuously_by_the_repel_field():
    puzzle = LevelFivePuzzle()
    for gate in ("west-current-gate",):
        _interact_at(puzzle, gate)
    _interact_at(puzzle, "archive-polarity-control")
    _interact_at(puzzle, "archive-polarity-control")
    positions = []
    far = Player(x=10.0, y=10.0)
    for _ in range(40):
        puzzle.update(1 / 60, far)
        positions.append(puzzle.relic_x)
    assert 2600 < positions[-1] < 3000, "mid-flight the relic sits between its stops"
    assert puzzle.states["archive-iron-relic"] == -1
    assert all(b <= a for a, b in zip(positions, positions[1:])), "repel carries it steadily west"


def test_relic_stays_put_without_the_current_valve_or_with_neutral_polarity():
    puzzle = LevelFivePuzzle()
    _settle_relic(puzzle, 120)
    assert puzzle.relic_x == 3000
    _interact_at(puzzle, "west-current-gate")
    _settle_relic(puzzle, 120)
    assert puzzle.relic_x == 3000, "neutral polarity exerts no force"


def test_attract_polarity_pulls_the_relic_east_toward_the_field_centre():
    puzzle = LevelFivePuzzle()
    _interact_at(puzzle, "west-current-gate")
    _interact_at(puzzle, "archive-polarity-control")
    _settle_relic(puzzle, 240)
    assert puzzle.relic_x > 3000
    assert puzzle.relic_x <= 3060, "the authored bounds cap the travel"


def test_swimmer_can_push_the_relic_and_the_game_loop_drives_it():
    game = Game(level_number=5)
    start = game.puzzle.relic_x
    game.player.x = start - game.player.width - 2
    game.player.y = game.puzzle.relic_y - game.player.height / 2
    game.player.vx = 120.0
    game.puzzle.update(1 / 60, game.player)
    assert game.puzzle.relic_x != start or game.puzzle.relic_x == 3060
    # the world step also forwards the swimmer to the puzzle
    game.player.vx = 0.0
    before = dict(game.puzzle.object_positions["archive-iron-relic"])
    game._step(1 / 60)
    assert game.puzzle.object_positions["archive-iron-relic"] == before



def test_flooded_archives_sequence_runs_through_game_input_handler_and_unlocks_exit():
    game = Game(level_number=5)

    def interact_at(device_id: str) -> None:
        device = next(item for item in game.puzzle.devices if item.id == device_id)
        game.player.x = device.x - game.player.width / 2
        game.player.y = device.y - game.player.height / 2
        game.input.press_key("e")
        game._try_interact()
        game.input.release_key("e")
        game._try_interact()

    for device_id in (
        "reservoir-gate",
        "west-current-gate",
        "archive-polarity-control",
        "archive-polarity-control",
        "archive-iron-relic",
        "settle",
        "east-waterwheel-gate",
        "push-weight",
    ):
        if device_id == "push-weight":
            pusher = game.player
            for _ in range(400):
                pusher.x = game.puzzle.weight_x - 24 - pusher.width + 10
                pusher.y = game.puzzle.weight_y - pusher.height / 2
                pusher.vx = 180.0
                game.puzzle.update(1 / 60, pusher)
            continue
        if device_id == "settle":
            game.player.x, game.player.y = 10.0, 10.0
            for _ in range(600):
                game.puzzle.update(1 / 60, game.player)
            continue
        interact_at(device_id)

    game._step(1 / 60)
    assert game.puzzle.completed
    assert game.puzzle.progress == (8, 8)
    assert "archive lift is powered" in game.status_message.lower()

    x, y, _, _ = game.world.exit_bounds
    game.player.x, game.player.y = x, y
    game._check_exit()
    assert game.level_complete


def test_movable_object_module_blocks_on_solid_platforms_and_snaps_stops():
    from orca_game.movable_objects import MagneticFieldSpec, ObjectSpec, apply_magnetic_fields, nearest_stop

    spec = ObjectSpec("crate", 40, 40, (0, 1000, 0, 1000), ((500, 500), (700, 500)))
    field = MagneticFieldSpec("f", "ctl", 900, 500, 600, 400, ("crate",))
    positions = {"crate": {"x": 500.0, "y": 500.0}}
    wall = (590.0, 400.0, 20.0, 200.0, False)
    for _ in range(120):
        apply_magnetic_fields(positions, {"crate": spec}, [(field, 1)], 1 / 60, [wall])
    assert positions["crate"]["x"] < 590 - 20 + 1, "a solid wall stops the attracted object"
    assert nearest_stop(spec, {"x": 520.0, "y": 500.0}) == 0
    assert nearest_stop(spec, {"x": 600.0, "y": 500.0}) == -1


def test_level_five_positions_survive_a_resume_snapshot():
    from orca_game.resume_data import restore_game, snapshot_game

    game = Game(level_number=5)
    game.puzzle.object_positions["archive-iron-relic"]["x"] = 2800.0
    snapshot = snapshot_game(game)
    other = Game(level_number=5)
    restore_game(other, snapshot)
    assert other.puzzle.relic_x == 2800.0


def test_waterwheel_magnetic_assist_guides_weight_into_cradle_without_pushing():
    puzzle = LevelFivePuzzle()
    # The waterwheel stays locked until the iron relic is seated.
    _interact_at(puzzle, "reservoir-gate")
    _interact_at(puzzle, "west-current-gate")
    _interact_at(puzzle, "archive-polarity-control")
    _interact_at(puzzle, "archive-polarity-control")
    _interact_at(puzzle, "archive-iron-relic")
    _settle_relic(puzzle)
    _interact_at(puzzle, "east-waterwheel-gate")
    assert puzzle.states["east-waterwheel-gate"] is True
    far = Player(x=10.0, y=10.0)

    for _ in range(180):
        puzzle.update(1 / 60, far)

    assert puzzle.weight_x == pytest.approx(4250.0, abs=34.0)
    assert puzzle.states["archive-weight"] == 2
    assert puzzle.states["archive-cradle"] is True


def test_stone_weight_is_locked_until_the_waterwheel_opens_then_pushed_continuously():
    puzzle = LevelFivePuzzle()
    _push_weight(puzzle, 60)
    assert puzzle.weight_x == 3860, "locked while the east waterwheel sluice is closed"
    puzzle.states["east-waterwheel-gate"] = True
    _push_weight(puzzle, 30)
    assert 3860 < puzzle.weight_x < 4250
    assert puzzle.states["archive-weight"] == 1  # magnetic assist reaches the middle stop
    _push_weight(puzzle, 400)
    assert puzzle.states["archive-weight"] == 2
    assert puzzle.states["archive-cradle"] is True


def test_game_keeps_player_outside_campaign_movable_objects_after_swimming():
    game = Game(level_number=5)
    puzzle = game.puzzle
    spec = puzzle.objects.specs["archive-weight"]
    position = puzzle.object_positions["archive-weight"]
    position.update(x=3860.0, y=350.0)
    puzzle.states["east-waterwheel-gate"] = True

    player = game.player
    player.x = 3750.0
    player.y = 350.0 - player.height / 2
    previous = {id(player): (player.x, player.y)}
    player.x = 4100.0
    player.vx = 180.0

    game._resolve_movable_object_collisions(previous)

    object_left = position["x"] - spec.w / 2
    assert position["x"] > 3860.0
    assert player.x + player.width <= object_left + 1e-6


def test_required_progress_does_not_alias_boolean_and_integer_states():
    puzzle = LevelFivePuzzle()
    expected = {
        "reservoir-gate": True,
        "west-current-gate": True,
        "archive-polarity-control": 2,
        "archive-iron-relic": 1,
        "archive-magnetic-cradle": True,
        "east-waterwheel-gate": True,
        "archive-weight": 2,
        "archive-cradle": True,
    }
    puzzle.states.update(expected)

    assert puzzle.completed
    assert puzzle.progress == (8, 8)

    puzzle.states["archive-iron-relic"] = True
    assert not puzzle.completed
    assert puzzle.progress == (7, 8)
    relic = next(device for device in puzzle.devices if device.id == "archive-iron-relic")
    assert puzzle._is_interactive(relic)

    puzzle.states.update(expected)
    puzzle.states["reservoir-gate"] = 1
    assert not puzzle.completed
    assert puzzle.progress == (7, 8)

    player = Player(x=1200 - 33, y=350 - 21)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0.0


def test_boolean_polarity_is_not_accepted_as_integer_attract_state():
    puzzle = LevelFivePuzzle()
    puzzle.states["west-current-gate"] = True
    puzzle.states["archive-polarity-control"] = True
    far = Player(x=10.0, y=10.0)
    start_x = puzzle.relic_x

    for _ in range(120):
        puzzle.update(1 / 60, far)

    assert puzzle.relic_x == pytest.approx(start_x)
