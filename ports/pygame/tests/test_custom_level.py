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
    save_level,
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



def test_editor_align_distribute_and_resize_selection() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = ("platforms", 0)
    editor.doc["platforms"][0]["y"] = 500
    editor.doc["platforms"][1]["y"] = 400
    editor.doc["platforms"].append({"id": "middle-floor", "x": 2100, "y": 450, "w": 160, "h": 20})
    editor.selected_items = {("platforms", 0), ("platforms", 1), ("platforms", 2)}
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    editor.align_selection("top")
    assert editor.doc["platforms"][0]["y"] == editor.doc["platforms"][1]["y"]
    editor.distribute_selection("x")
    xs = [editor.doc["platforms"][i]["x"] for i in range(3)]
    assert xs[1] == pytest.approx((xs[0] + xs[2]) / 2)

    editor.selected_items = {("platforms", 0)}
    old_width = editor.doc["platforms"][0]["w"]
    editor.resize_selection(35, 10)
    assert editor.doc["platforms"][0]["w"] == old_width + 35
    assert editor.doc["platforms"][0]["h"] == 90


def test_editor_palette_search_filters_names_and_tool_ids() -> None:
    from orca_game.editor.app import Editor, PALETTE

    editor = Editor.__new__(Editor)
    editor.palette_query = "lionfish"
    filtered = editor.filtered_palette()
    assert filtered
    assert all("lionfish" in label.casefold() or "lionfish" in tool.casefold()
               for label, tool in filtered)
    assert any(tool == "lionfish" for _, tool in filtered)
    editor.palette_query = "power-up"
    assert editor.filtered_palette() == []


def test_editor_property_dialog_applies_typed_values() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = ("platforms", 0)
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    editor._apply_property("w=275")
    editor._apply_property("one_way=true")
    assert editor.doc["platforms"][0]["w"] == 275
    assert editor.doc["platforms"][0]["one_way"] is True



def test_editor_level_inspector_edits_theme_and_objective_fields() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    editor._apply_level_property("theme.terrain=#123456")
    editor._apply_level_property("background.top=#abcdef")
    editor._apply_level_property("objective.count=3")
    editor._apply_level_property("objective.target=badge")
    assert editor.doc["theme"]["terrain"] == "#123456"
    assert editor.doc["background"]["top"] == "#abcdef"
    assert editor.doc["objective"]["count"] == 3
    assert editor.doc["objective"]["target"] == "badge"


def test_palette_sprite_failures_fall_back_to_procedural_icons(monkeypatch) -> None:
    import orca_game.editor.icons as icons

    class FailedSprites:
        def ready(self, _identifier: str) -> bool:
            return False

    monkeypatch.setattr(icons, "_enemy_sheets", FailedSprites())
    monkeypatch.setattr(icons, "_boss_sheets", FailedSprites())
    for tool in ("walker", "coral-warden"):
        icon = icons.make_icon(tool, 24)
        assert icon.get_size() == (24, 24)
        assert icon.get_bounding_rect().width > 0



def test_editor_marquee_selects_all_intersecting_placeables() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor.select_in_world_rect((0, 0), (600, 500))
    assert ("platforms", 0) in editor.selected_items
    assert ("enemies", 0) in editor.selected_items
    assert ("collectibles", 0) in editor.selected_items
    assert ("platforms", 1) not in editor.selected_items
    assert editor.selected in editor.selected_items


def test_editor_platform_rotation_is_finite_and_undoable() -> None:
    import math
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.selected = ("platforms", 0)
    editor.selected_items = {editor.selected}
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.message = ""
    platform = editor.doc["platforms"][0]
    center = (platform["x"] + platform["w"] / 2, platform["y"] + platform["h"] / 2)
    editor.rotate_selection_to((center[0] + 100, center[1]))
    angle = editor.doc["platforms"][0]["angle"]
    assert math.isfinite(angle)
    assert angle == pytest.approx(math.pi / 2)
    assert len(editor.undo) == 1



@pytest.mark.parametrize(
    ("tool", "collection", "expected_size"),
    [
        ("platform", "platforms", (200, 80)),
        ("one_way", "platforms", (200, 80)),
        ("spikes", "hazards", (200, 80)),
        ("vent", "hazards", (200, 80)),
    ],
)
def test_editor_drag_rectangle_creates_sized_platforms_and_hazards(
    tool: str, collection: str, expected_size: tuple[int, int]
) -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor.place_rectangle(tool, (900, 600), (1100, 680))
    created = editor.doc[collection][-1]
    assert (created["w"], created["h"]) == expected_size
    assert editor.selected_items == {(collection, len(editor.doc[collection]) - 1)}


def test_editor_rectangle_click_uses_a_useful_default_size() -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor.place_rectangle("platform", (900, 600), (900, 600))
    assert editor.doc["platforms"][-1]["w"] == 180
    assert editor.doc["platforms"][-1]["h"] == 20


def test_editor_dirty_action_prompts_before_discarding_changes(tmp_path: Path) -> None:
    import pygame
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.level_dir = tmp_path
    editor.path = None
    editor.recovery_source = None
    editor.dirty = True
    editor.pending_action = None
    editor.pending_cancel_dialog = ""
    editor.dialog = ""
    editor.dialog_text = ""
    editor.undo = []
    editor.redo = []
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor._request_action("new")
    assert editor.dialog == "dirty"
    assert editor.pending_action == ("new", None)

    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_d, mod=0, unicode="d"
    ))
    assert editor.dialog == ""
    assert editor.doc["name"] == "Untitled Reef"
    assert editor.dirty is False


def test_editor_named_autosave_and_recovery_cleanup(tmp_path: Path) -> None:
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.level_dir = tmp_path
    editor.doc = sample_level()
    editor.path = None
    editor.recovery_source = None
    editor.dirty = True
    editor.message = ""
    editor._write_autosave()
    recovery = tmp_path / "test-reef.autosave.json"
    assert recovery.exists()

    editor.path = tmp_path / "test-reef.orcalevel.json"
    editor.recovery_source = recovery
    editor._clear_autosave()
    assert not recovery.exists()


def test_editor_file_browser_rename_and_delete(tmp_path: Path) -> None:
    from orca_game.editor.app import Editor

    old_path = tmp_path / "old.orcalevel.json"
    save_level(old_path, sample_level())
    editor = Editor.__new__(Editor)
    editor.level_dir = tmp_path
    editor.browser_entries = [old_path.name]
    editor.browser_index = 0
    editor.path = old_path
    editor.message = ""
    editor.dialog = "rename"
    editor.dialog_text = "renamed.orcalevel.json"
    editor.finish_dialog()
    renamed = tmp_path / "renamed.orcalevel.json"
    assert renamed.exists()
    assert editor.path == renamed

    editor.browser_entries = [renamed.name]
    editor.browser_index = 0
    editor.dialog = "delete_confirm"
    editor.dialog_text = "yes"
    editor.finish_dialog()
    assert not renamed.exists()


def test_editor_keyboard_can_choose_tool_move_cursor_and_place() -> None:
    import pygame
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.path = None
    editor.tool = "select"
    editor.palette_search_active = True
    editor.palette_query = "lionfish"
    editor.palette_focus_index = 0
    editor.palette_scroll = 0
    editor.cursor_world = (300.0, 360.0)
    editor.grid = 20
    editor.undo = []
    editor.redo = []
    editor.dirty = False
    editor.selected = None
    editor.selected_items = set()
    editor.message = ""
    editor.dialog = ""

    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\\r"
    ))
    assert editor.tool == "lionfish"
    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RIGHT, mod=0, unicode=""
    ))
    assert editor.cursor_world[0] == 320.0
    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="\\r"
    ))
    assert len(editor.doc["enemies"]) == 2
    assert editor.doc["enemies"][-1]["type"] == "lionfish"



def test_editor_cancel_open_returns_to_file_list_without_discarding(tmp_path: Path) -> None:
    import pygame
    from orca_game.editor.app import Editor

    editor = Editor.__new__(Editor)
    editor.doc = sample_level()
    editor.dirty = True
    editor.pending_action = None
    editor.pending_cancel_dialog = ""
    editor.dialog = "open"
    editor.dialog_text = ""
    editor._request_action("open_file", tmp_path / "another.orcalevel.json")
    assert editor.dialog == "dirty"
    editor.handle(pygame.event.Event(
        pygame.KEYDOWN, key=pygame.K_c, mod=0, unicode="c"
    ))
    assert editor.dialog == "open"
    assert editor.dirty is True
    assert editor.doc["name"] == "Test Reef"
