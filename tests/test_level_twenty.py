"""Requirements referenced by this module: OG-L20-001, OG-L20-002, OG-LIGHT-001, OG-DEVICE-STATE-001."""

from __future__ import annotations

from orca_game.game import Game
from orca_game.level_twenty import (
    LEVEL_TWENTY_REQUIRED,
    LevelTwentyPuzzle,
)
from orca_game.models import Player
from orca_game.renderer import _level_twenty_device_state
from orca_game.resume_data import restore_game, snapshot_game
from orca_game.world import create_campaign_level


def at(x: float, y: float) -> Player:
    return Player(x=x - 33, y=y - 21.5)


def test_level_twenty_matches_authored_roots_of_yggdrasil_layout():
    level = create_campaign_level(20)
    assert level.id == "level-20"
    assert level.name == "Nordic Realms — Dive 2"
    assert level.world_id == "nordic-realms"
    assert level.width == 4800
    assert [(p.id, p.x, p.width) for p in level.platforms] == [
        ("yggdrasil-root", 0, 620), ("bifrost-span", 780, 940),
        ("frost-giant-court", 1850, 900), ("rune-cavern", 2910, 1890),
    ]
    assert [(h.id, h.kind, h.x) for h in level.hazards] == [
        ("bifrost-crack", "spikes", 500),
        ("niflheim-mist", "vent", 1740),
        ("giant-spines", "spikes", 2720),
    ]
    assert len(level.decorations) == 13
    assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
        (520, 340, 0), (1650, 255, 1), (3000, 260, 3), (4550, 280, 3)
    ]
    items = {item.id: item for item in level.collectibles}
    assert set(items) == {
        "sea-berry-20-1", "golden-krill-20-2", "bubble-shell-20-3",
        "life-20-4", "checkpoint-20-5",
    }
    assert (items["checkpoint-20-5"].x, items["checkpoint-20-5"].y) == (2070, 465)


def test_required_root_sequence_gates_hidden_runes_east_weight_and_prism():
    puzzle = LevelTwentyPuzzle()
    assert puzzle.progress == (0, len(LEVEL_TWENTY_REQUIRED))

    puzzle.interact(at(2200, 340))
    assert puzzle.states["root-current-valve"] is True
    puzzle.interact(at(1100, 220))
    assert puzzle.states["yggdrasil-gravity-anchor"] == 1
    for _ in range(20):
        puzzle.update_environment(Player(x=1800, y=300), 0.1)
    assert puzzle.states["west-root-weight"] == 1
    assert puzzle.states["west-root-plate"] is True
    assert "hidden-root-rune-a" not in puzzle.revealed
    puzzle.sonar(at(2300, 330))
    assert {"hidden-root-rune-a", "hidden-root-rune-b"} <= puzzle.revealed

    puzzle.interact(at(2300, 330))
    assert puzzle.states["hidden-root-rune-a"] is True
    puzzle.interact(at(2650, 330))
    assert puzzle.states["hidden-root-rune-b"] is True

    puzzle.interact(at(3100, 220))
    puzzle.interact(at(3100, 220))
    assert puzzle.states["yggdrasil-repel-anchor"] == 2
    for _ in range(15):
        puzzle.update_environment(Player(x=4000, y=300), 0.1)
    assert puzzle.states["east-root-weight"] == 1
    assert puzzle.states["east-root-plate"] is True
    puzzle.interact(at(4150, 335))
    puzzle.interact(at(4150, 335))
    assert puzzle.states["world-tree-mirror"] == 2
    assert puzzle.states["world-root-prism"] is True


def test_polarity_anchors_currents_and_player_gravity_follow_device_states():
    puzzle = LevelTwentyPuzzle()
    player = Player(x=900, y=300)
    puzzle.update_currents(player)
    assert player.current_flow_x == 0

    puzzle.states["root-current-valve"] = True
    puzzle.update_currents(player)
    assert player.current_flow_x == 105

    gravity_player = Player(x=900, y=300)
    puzzle.states["yggdrasil-gravity-anchor"] = 1
    before = gravity_player.vx
    puzzle.update_environment(gravity_player, 0.5)
    assert gravity_player.vx > before

    repel_player = Player(x=900, y=300)
    puzzle.states["yggdrasil-gravity-anchor"] = 2
    before = repel_player.vx
    puzzle.update_environment(repel_player, 0.5)
    assert repel_player.vx < before


def test_level_twenty_game_runtime_selects_root_puzzle_and_level():
    game = Game(level_number=20)
    assert game.world.number == 20
    assert isinstance(game.puzzle, LevelTwentyPuzzle)
    assert game.boss_arena is None
    game.update(0.05)
    assert game.puzzle.progress == (0, len(LEVEL_TWENTY_REQUIRED))


def test_nordic_gravity_affects_both_divers_but_advances_shared_weight_once():
    puzzle = LevelTwentyPuzzle()
    puzzle.states["root-current-valve"] = True
    puzzle.states["yggdrasil-gravity-anchor"] = 1
    player_one = Player(x=900, y=300)
    player_two = Player(x=900, y=300)
    before_weight = puzzle.west_weight_x

    puzzle.update_environment((player_one, player_two), 0.1)

    assert player_one.vx > 0
    assert player_two.vx > 0
    assert puzzle.west_weight_x == before_weight + 22.0


def test_level_twenty_rejects_bool_integer_aliases_and_recovers_invalid_controls():
    puzzle = LevelTwentyPuzzle()
    for key, expected in LEVEL_TWENTY_REQUIRED:
        puzzle.states[key] = 1 if type(expected) is bool else True

    assert puzzle.progress == (0, len(LEVEL_TWENTY_REQUIRED))
    assert puzzle.completed is False

    player = Player(x=900, y=300)
    puzzle.states["root-current-valve"] = 1
    puzzle.update_currents(player)
    assert player.current_flow_x == 0
    puzzle.interact(at(2200, 340))
    assert puzzle.states["root-current-valve"] is True

    puzzle.states["yggdrasil-gravity-anchor"] = True
    before = player.vx
    puzzle.update_environment(player, 0.1)
    assert player.vx == before
    puzzle.interact(at(1100, 220))
    assert puzzle.states["yggdrasil-gravity-anchor"] == 1
    puzzle.update_environment(player, 0.1)
    assert player.vx > before

    puzzle.states["hidden-root-rune-b"] = 1
    puzzle.states["yggdrasil-repel-anchor"] = True
    puzzle.interact(at(3100, 220))
    assert puzzle.states["yggdrasil-repel-anchor"] == 1
    puzzle.interact(at(3100, 220))
    assert puzzle.states["yggdrasil-repel-anchor"] == 2
    east_before = puzzle.east_weight_x
    puzzle.update_environment(player, 0.1)
    assert puzzle.east_weight_x == east_before

    puzzle.states["west-root-plate"] = 1
    puzzle.states["east-root-plate"] = True
    puzzle.states["world-tree-mirror"] = True
    puzzle.interact(at(4150, 335))
    assert puzzle.states["world-tree-mirror"] is True
    puzzle.states["west-root-plate"] = True
    puzzle.interact(at(4150, 335))
    assert puzzle.states["world-tree-mirror"] == 1

    puzzle.states["world-tree-mirror"] = 2.0
    puzzle._refresh_derived()
    assert puzzle.states["world-root-prism"] is False
    assert puzzle.beam_segments == []


def test_level_twenty_renderer_does_not_alias_boolean_and_integer_states():
    assert _level_twenty_device_state(20, "root-current-valve", 1) is False
    assert _level_twenty_device_state(20, "root-current-valve", True) is True
    assert _level_twenty_device_state(20, "yggdrasil-gravity-anchor", True) == 0
    assert _level_twenty_device_state(20, "world-tree-mirror", 2.0) == 0
    assert _level_twenty_device_state(20, "world-tree-mirror", 2) == 2
    assert _level_twenty_device_state(19, "root-current-valve", 1) == 1


def test_level_twenty_resume_persists_weight_positions_but_rebuilds_beam_segments():
    source = Game(level_number=20)
    source.puzzle.west_weight_x = 1180.0
    source.puzzle.east_weight_x = 3580.0
    source.puzzle.states["world-tree-mirror"] = 2
    source.puzzle._refresh_derived()

    snapshot = snapshot_game(source)
    assert "beam_segments" not in snapshot["puzzle_state"]
    assert snapshot["puzzle_state"]["west_weight_x"] == 1180.0
    assert snapshot["puzzle_state"]["east_weight_x"] == 3580.0

    restored = Game(level_number=20)
    restore_game(restored, snapshot)
    restored.puzzle.update(0.0)
    assert restored.puzzle.west_weight_x == 1180.0
    assert restored.puzzle.east_weight_x == 3580.0
    assert restored.puzzle.states["west-root-plate"] is True
    assert restored.puzzle.states["east-root-plate"] is True
    assert restored.puzzle.states["world-root-prism"] is True
    assert len(restored.puzzle.beam_segments) == 2
