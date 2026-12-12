from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from orca_game.enemies import WalkerSystem
from orca_game.game import Game
from orca_game.world import create_campaign_level
from orca_game.custom_puzzle import CustomLevelPuzzle
from orca_game.save_data import default_save
from orca_game.custom_level import (
    LevelFileError,
    dumps_level,
    from_campaign_level,
    loads_level,
    to_campaign_level,
    validate_level,
)


def sample_level() -> dict:
    return {
        "format": "orca-level",
        "version": 1,
        "name": "Test Reef",
        "realm": "coral-coast",
        "width": 4800,
        "height": 840,
        "start": {"x": 80, "y": 432},
        "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
        "background": {"top": "#0b7189", "bottom": "#43c6ac"},
        "theme": {
            "terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
            "detail": "#ffe0a8", "style": "coral",
        },
        "objective": {"type": "reach_exit"},
        "boss": None,
        "platforms": [
            {"id": "start-floor", "x": 0, "y": 480, "w": 760, "h": 80,
             "one_way": False, "angle": 0.0},
            {"id": "exit-floor", "x": 4500, "y": 480, "w": 300, "h": 80,
             "one_way": False, "angle": 0.0},
        ],
        "hazards": [{"id": "h1", "kind": "spikes", "x": 600, "y": 458, "w": 60, "h": 22}],
        "decorations": [{"kind": "coral", "x": 350, "y": 470, "scale": 1.2}],
        "enemies": [{"id": "e1", "type": "lionfish", "x": 300, "y": 360, "platform": "start-floor"}],
        "collectibles": [{"id": "c1", "kind": "powerup", "power_up": "sea-berry", "x": 520, "y": 350}],
    }


def test_json_round_trip_preserves_unknown_top_level_keys() -> None:
    data = sample_level()
    data["future_extension"] = {"enabled": True, "values": [1, 2, 3]}
    loaded = loads_level(dumps_level(data))
    assert loaded == data


def test_loader_converts_platform_references_and_explicit_enemy_type() -> None:
    level = to_campaign_level(sample_level())
    assert level.number == 0
    assert level.platforms[0].id == "start-floor"
    assert level.enemy_spawn_points[0].platform_index == 0
    assert level.enemy_spawn_points[0].enemy_type == "lionfish"
    assert level.exit_bounds == (4690.0, 390.0, 70.0, 90.0)


def test_validation_reports_missing_enemy_platform() -> None:
    data = sample_level()
    data["enemies"][0]["platform"] = "deleted-floor"
    assert any("references missing platform" in issue.message
               for issue in validate_level(data))


def test_invalid_level_cannot_be_converted() -> None:
    data = sample_level()
    data["platforms"][0]["w"] = 0
    with pytest.raises(LevelFileError):
        to_campaign_level(data)


def test_malformed_json_has_readable_error() -> None:
    with pytest.raises(LevelFileError, match="Invalid level JSON"):
        loads_level("{not json")



def test_custom_enemy_placements_are_exact_and_keep_declared_types() -> None:
    level = to_campaign_level(sample_level())
    walkers = WalkerSystem(level)
    assert len(walkers.enemies) == 1
    enemy = walkers.enemies[0]
    assert enemy.type == "lionfish"
    assert (enemy.x, enemy.y) == (300.0, 360.0)


def test_game_accepts_custom_level_without_campaign_puzzle() -> None:
    level = to_campaign_level(sample_level())
    game = Game(custom_level=level, custom_objective={"type": "reach_exit"})
    assert game.is_custom is True
    assert game.world.number == 0
    assert game.puzzle.completed is True


def test_custom_puzzle_collect_n_objective() -> None:
    level = to_campaign_level(sample_level())
    game = Game(custom_level=level, custom_objective={"type": "collect_n", "count": 1})
    game.puzzle.collect(level.collectibles[0])
    assert game.puzzle.completed is True



@pytest.mark.parametrize("number", range(1, 22))
def test_authored_campaign_level_simple_fields_can_be_imported(number: int) -> None:
    authored = create_campaign_level(number)
    document = from_campaign_level(authored)
    imported = to_campaign_level(document)
    assert imported.width == authored.width
    assert imported.height == authored.height
    assert imported.start == authored.start
    assert imported.exit_bounds == authored.exit_bounds
    assert imported.platforms == authored.platforms
    assert imported.hazards == authored.hazards
    assert imported.collectibles == authored.collectibles



def test_custom_puzzle_objectives_cover_badges_enemies_and_boss() -> None:
    data = sample_level()
    data["collectibles"].append({"id": "badge-1", "kind": "badge", "x": 540, "y": 350})
    level = to_campaign_level(data)
    badge_puzzle = CustomLevelPuzzle({"type": "collect_all_badges"}, level.collectibles)
    badge = next(item for item in level.collectibles if item.kind == "badge")
    badge_puzzle.collect(badge)
    assert badge_puzzle.completed is True
    assert badge_puzzle.progress == (1, 1)

    enemy_puzzle = CustomLevelPuzzle({"type": "defeat_all_enemies"}, enemy_count=1)
    assert enemy_puzzle.completed is False
    enemy_puzzle.set_enemies_remaining(0)
    assert enemy_puzzle.completed is True

    boss_puzzle = CustomLevelPuzzle({"type": "defeat_boss"})
    assert boss_puzzle.completed is False
    boss_puzzle.boss_defeated()
    assert boss_puzzle.completed is True


def test_custom_boss_uses_arena_and_waits_for_boss_defeat() -> None:
    data = sample_level()
    data["boss"] = {"id": "coral-warden"}
    data["objective"] = {"type": "defeat_boss"}
    game = Game(custom_level=to_campaign_level(data), custom_objective=data["objective"])
    assert game.boss_arena == (4500.0, 480.0, 300.0, 210.0)
    game.player.x = game.boss_arena[0]
    game._start_boss_if_ready()
    assert game.boss_started is True
    assert game.bosses.boss is not None
    assert game.puzzle.completed is False
    game.puzzle.boss_defeated()
    assert game.puzzle.completed is True


def test_custom_completion_does_not_mutate_campaign_save_defaults() -> None:
    before = default_save()
    data = sample_level()
    game = Game(custom_level=to_campaign_level(data), custom_objective={"type": "reach_exit"})
    game.player.x, game.player.y = data["exit"]["x"], data["exit"]["y"]
    game._check_exit()
    assert game.level_complete is True
    assert game.badges == set()
    assert game.journal_events == []
    assert default_save() == before


def test_boss_arena_validation_uses_selected_boss_width() -> None:
    data = sample_level()
    data["boss"] = {"id": "hadal-sovereign"}
    data["platforms"][-1]["w"] = 100
    issues = validate_level(data)
    assert any("Hadal Sovereign" in issue.message and issue.severity == "error" for issue in issues)



def test_bundled_custom_level_examples_are_structurally_valid() -> None:
    examples = Path(__file__).resolve().parents[1] / "examples"
    for filename in (
        "tutorial_reef.orcalevel.json",
        "guardian_arena.orcalevel.json",
        "enemy_showcase.orcalevel.json",
    ):
        data = loads_level((examples / filename).read_text(encoding="utf-8"))
        assert not [issue for issue in validate_level(data) if issue.severity == "error"], filename


def test_every_editor_palette_item_has_a_procedural_icon() -> None:
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    import pygame
    pygame.init()
    from orca_game.editor.app import PALETTE
    from orca_game.editor.icons import make_icon

    for _, tool in PALETTE:
        icon = make_icon(tool)
        assert icon.get_size() == (40, 40)
        assert icon.get_bounding_rect().width > 0
    pygame.quit()



def test_enemy_showcase_spawns_exactly_the_fifteen_authored_types() -> None:
    path = Path(__file__).resolve().parents[1] / "examples" / "enemy_showcase.orcalevel.json"
    document = loads_level(path.read_text(encoding="utf-8"))
    level = to_campaign_level(document)
    walkers = WalkerSystem(level)
    expected = [entry["type"] for entry in document["enemies"]]
    assert [enemy.type for enemy in walkers.enemies] == expected
    assert [(enemy.x, enemy.y) for enemy in walkers.enemies] == [
        (entry["x"], entry["y"]) for entry in document["enemies"]
    ]


def test_authored_campaign_spawn_points_keep_implicit_enemy_type() -> None:
    for number in range(1, 22):
        level = create_campaign_level(number)
        assert all(point.enemy_type is None for point in level.enemy_spawn_points)
        first = WalkerSystem(level)
        second = WalkerSystem(level)
        snapshot = lambda system: [
            (enemy.type, enemy.x, enemy.y, enemy.patrol_min, enemy.patrol_max)
            for enemy in system.enemies
        ]
        assert snapshot(first) == snapshot(second)



def test_editor_keyboard_selection_nudge_copy_paste_and_delete() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = None
    editor.selected_items = set()
    editor.clipboard = []
    editor.grid = 20
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    editor.select_all()
    assert len(editor.selected_items) == 6

    old_platform_x = editor.doc["platforms"][0]["x"]
    editor.nudge_selection(10, 0)
    assert editor.doc["platforms"][0]["x"] == old_platform_x + 10
    editor.copy_selection()
    assert len(editor.clipboard) == 6
    editor.paste_selection()
    assert len(editor.selected_items) == 6
    assert len(editor.doc["platforms"]) == 4
    editor.delete_selection()
    assert len(editor.doc["platforms"]) == 2


@pytest.mark.parametrize(
    ("handle", "dx", "dy", "expected"),
    [
        ("se", 20, 10, {"x": 10.0, "y": 20.0, "w": 120.0, "h": 70.0}),
        ("nw", 20, 10, {"x": 30.0, "y": 30.0, "w": 80.0, "h": 50.0}),
        ("e", -200, 0, {"x": 10.0, "y": 20.0, "w": 10.0, "h": 60.0}),
        ("s", 0, -200, {"x": 10.0, "y": 20.0, "w": 100.0, "h": 10.0}),
    ],
)
def test_editor_resize_handles_keep_positive_dimensions(handle, dx, dy, expected) -> None:
    from orca_game.editor.app import Editor

    original = {"x": 10, "y": 20, "w": 100, "h": 60}
    updated = Editor.resize_box(original, handle, dx, dy)
    assert updated == expected
    assert original == {"x": 10, "y": 20, "w": 100, "h": 60}


def test_editor_resize_west_and_north_handles_keep_opposite_edges_fixed() -> None:
    from orca_game.editor.app import Editor

    original = {"x": 10, "y": 20, "w": 100, "h": 60}
    updated = Editor.resize_box(original, "nw", -15, -5)
    assert updated["x"] == -5
    assert updated["y"] == 15
    assert updated["x"] + updated["w"] == 110
    assert updated["y"] + updated["h"] == 80


@pytest.mark.parametrize(
    ("tool", "expected_size"),
    [
        ("platform", (180.0, 20.0)),
        ("vent", (70.0, 60.0)),
        ("spikes", (70.0, 24.0)),
        ("exit", (70.0, 90.0)),
    ],
)
def test_editor_rectangle_tool_click_uses_safe_default_dimensions(tool, expected_size) -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.grid = 20
    editor.selected = None
    editor.selected_items = set()
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor._finish_rectangle_placement((500.0, 300.0), (500.0, 300.0), tool)

    if tool == "exit":
        box = editor.doc["exit"]
    elif tool in ("platform",):
        box = editor.doc["platforms"][-1]
    else:
        box = editor.doc["hazards"][-1]
    assert (box["w"], box["h"]) == expected_size


def test_editor_box_selection_selects_intersecting_objects() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor.select_box((0.0, 300.0), (800.0, 550.0))
    assert editor.selected_items == {
        ("platforms", 0), ("hazards", 0), ("decorations", 0),
        ("enemies", 0), ("collectibles", 0), ("start", 0),
    }
    assert len(editor.selected_items) == 6
