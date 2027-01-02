"""Requirements referenced by this module: OG-EDITOR-REQ-001, OG-EDITOR-REQ-003, OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-006, OG-EDITOR-REQ-008, OG-EDITOR-REQ-009, OG-EDITOR-REQ-012, OG-EDITOR-REQ-013, OG-EDITOR-REQ-014."""

from __future__ import annotations

from pathlib import Path
import copy
import json
import os

import pytest

from orca_game.custom_level import (
    dumps_level,
    from_campaign_level,
    loads_level,
    to_campaign_level,
    validate_level,
)
from orca_game.game import Game
from orca_game.world import create_campaign_level


@pytest.mark.parametrize("source_kind", ["examples", "campaign"])
def test_real_editor_and_custom_runtime_smoke(make_editor, source_kind: str) -> None:
    """Exercise the real window/draw path and custom runtime without a physical display."""
    from orca_game.custom_level import load_level

    root = Path(__file__).resolve().parents[1]
    if source_kind == "examples":
        documents = [
            load_level(str(path))
            for path in sorted((root / "examples").glob("*.orcalevel.json"))
        ]
    else:
        documents = [
            from_campaign_level(create_campaign_level(number))
            for number in range(1, 22)
        ]

    assert documents, f"no {source_kind} fixtures found"
    editor = make_editor()
    try:
        for document in documents:
            editor.doc = document
            editor.draw()
            editor.draw()
            for position in ((0, 0), (80, 432), (480, 480), (2400, 420), (4700, 480)):
                editor.hit_test(position)

            errors = [
                issue for issue in validate_level(document)
                if issue.severity == "error"
            ]
            assert not errors, [issue.message for issue in errors]

            restored = loads_level(dumps_level(document))
            assert restored == document
            game = Game(
                custom_level=to_campaign_level(restored),
                custom_objective=restored.get("objective", {"type": "reach_exit"}),
            )
            for _ in range(60):
                game.update(1 / 60)
    finally:
        editor.running = False



def test_every_palette_tool_can_be_placed_and_saved(make_editor, tmp_path) -> None:
    """Exercise every palette entry, then verify the resulting document survives save/load."""
    from orca_game.editor.app import PALETTE, new_document
    from orca_game.custom_level import load_level

    editor = make_editor()
    document = new_document()
    # Magnetic fields require both references to exist before the tool is used.
    document["puzzle_devices"].append({
        "id": "test-device", "label": "Test device", "x": 200, "y": 300,
        "initial_state": False, "required": True, "interaction_radius": 112,
        "requires": [],
    })
    document["movable_objects"] = [{
        "id": "test-object", "x": 260, "y": 300, "w": 32, "h": 32,
    }]
    editor.doc = document

    no_op_tools = {"pan", "erase", "select"}
    for index, (_, tool) in enumerate(PALETTE):
        # Campaign runtime kinds are mutually exclusive typed contracts. Test
        # each campaign palette tool from a clean runtime section rather than
        # carrying the previous tool's kind into an unrelated placement.
        if tool.startswith("campaign_"):
            editor.doc.setdefault("objective", {}).pop("campaign_runtime", None)
        before = dumps_level(editor.doc)
        editor.tool = tool
        if tool in {"breath_zone", "pressure_zone", "pressure_dome", "pressure_field"}:
            x = 300 + index * 3
            editor.place_rectangle((x, 280), (x + 80, 360))
        else:
            editor.place((300 + index * 3, 320))
        after = dumps_level(editor.doc)
        if tool == "acoustic_chamber":
            bounds = editor.doc["objective"]["acoustic_memory"]["bounds"]
            assert bounds == {
                "x": max(0.0, 300.0 + index * 3 - 180.0),
                "y": 200.0, "w": 360.0, "h": 240.0,
            }
        if tool in no_op_tools:
            assert after == before, f"{tool} unexpectedly changed the document"
        else:
            assert after != before, f"{tool} did not add or update an authored item"

    save_path = tmp_path / "palette-smoke.orcalevel.json"
    editor.path = save_path
    editor.save()
    assert load_level(str(save_path)) == editor.doc



def test_background_flora_are_placeable_editable_and_visible_in_editor(make_editor, tmp_path) -> None:
    """All 21 realm flora tools can be placed, adjusted, selected and saved."""
    from orca_game.editor.app import PALETTE, new_document
    from orca_game.custom_level import load_level

    expected = {
        "flora-fan-coral", "flora-sea-anemone", "flora-reef-sponge",
        "flora-temple-kelp", "flora-stone-anemone", "flora-ruin-sponge",
        "flora-abyss-vine", "flora-ghost-coral", "flora-void-sponge",
        "flora-giant-kelp", "flora-ribbon-grass", "flora-kelp-bloom",
        "flora-ice-algae", "flora-frost-kelp", "flora-snow-anemone",
        "flora-vent-tubeweed", "flora-sulfur-fan", "flora-thermal-moss",
        "flora-rune-kelp", "flora-aurora-reed", "flora-fjord-bloom",
        "flora-sea-fan", "flora-tube-sponge", "flora-pearl-anemone",
        "flora-urn-kelp", "flora-relic-fan", "flora-mosaic-coral",
        "flora-abyssal-ribbon", "flora-ghost-tube-coral", "flora-lantern-sponge",
        "flora-spiral-kelp", "flora-bladderwrack", "flora-seagrass-plume",
        "flora-brinicle-algae", "flora-glacier-ribbon", "flora-frost-star",
        "flora-vent-plume", "flora-sulfur-lace", "flora-glass-tubeweed",
        "flora-rune-fan", "flora-aurora-lily", "flora-fjord-sea-lace",
    }
    from orca_game.world import create_campaign_level

    for level_number in range(1, 22):
        level_flora = {
            item.kind for item in create_campaign_level(level_number).decorations
            if item.kind.startswith("flora-")
        }
        assert len(level_flora) >= 2, f"campaign level {level_number} needs two flora species"
        assert level_flora <= expected

    flora_tools = {
        tool.split(":", 1)[1]
        for label, tool in PALETTE
        if tool.startswith("decoration:flora-") and label.startswith("Background flora:")
    }
    assert flora_tools == expected

    editor = make_editor()
    editor.doc = new_document()
    try:
        for index, kind in enumerate(sorted(expected)):
            editor.tool = f"decoration:{kind}"
            editor.place((220 + index * 36, 300))
            assert editor.selected == ("decorations", index)
            decoration = editor.doc["decorations"][index]
            assert decoration["kind"] == kind
            editor._apply_property("scale=1.5")
            assert decoration["scale"] == 1.5
            assert editor.hit_test((decoration["x"], decoration["y"])) == ("decorations", index)

        editor.draw()
        save_path = tmp_path / "background-flora.orcalevel.json"
        editor.path = save_path
        editor.save()
        restored = load_level(str(save_path))
        assert [item["kind"] for item in restored["decorations"]] == sorted(expected)
        assert all(item["scale"] == 1.5 for item in restored["decorations"])
    finally:
        editor.running = False


def test_friendly_creatures_are_placeable_and_visible_in_editor(make_editor, tmp_path) -> None:
    """All campaign friendly creatures have named palette tools and editable previews."""
    from orca_game.editor.app import PALETTE, new_document
    from orca_game.custom_level import load_level

    expected = {
        "friendly-reef-seahorse", "friendly-bubble-ray", "friendly-ruin-shrimp",
        "friendly-ruin-turtle", "friendly-abyss-jelly", "friendly-echo-squid",
        "friendly-kelp-seahorse", "friendly-leaf-ray", "friendly-ice-seal",
        "friendly-snow-jelly", "friendly-vent-crab", "friendly-glow-squid",
        "friendly-rune-fox", "friendly-aurora-ray", "friendly-reef-octopus",
        "friendly-ruin-seahorse", "friendly-glass-eel", "friendly-kelp-otter",
        "friendly-ice-penguin", "friendly-vent-shrimp", "friendly-fjord-whale",
    }
    tools = {
        tool.split(":", 1)[1]
        for label, tool in PALETTE
        if tool.startswith("decoration:friendly-") and label.startswith("Friendly creature:")
    }
    assert tools == expected

    editor = make_editor()
    editor.doc = new_document()
    try:
        for index, kind in enumerate(sorted(expected)):
            editor.tool = f"decoration:{kind}"
            editor.place((260 + index * 42, 340))
            assert editor.selected == ("decorations", index)
            assert editor.doc["decorations"][index]["kind"] == kind
            editor._apply_property("scale=1.5")
            assert editor.doc["decorations"][index]["scale"] == 1.5
            assert editor.hit_test((editor.doc["decorations"][index]["x"], editor.doc["decorations"][index]["y"])) == ("decorations", index)
        editor.draw()
        save_path = tmp_path / "friendly-creatures.orcalevel.json"
        editor.path = save_path
        editor.save()
        restored = load_level(str(save_path))
        assert [item["kind"] for item in restored["decorations"]] == sorted(expected)
    finally:
        editor.running = False


def test_companion_plate_placement_allocates_unique_ids(make_editor) -> None:
    editor = make_editor()
    try:
        assert editor._place_companion_plate(220.0, 300.0)
        assert editor._place_companion_plate(420.0, 300.0)
        plates = editor.doc["objective"]["companion"]["plates"]
        ids = [plate["id"] for plate in plates]
        assert len(ids) == len(set(ids))
    finally:
        editor.running = False


def test_editor_error_guard_logs_details_and_attempts_recovery(make_editor, tmp_path) -> None:
    editor = make_editor()
    recovery_attempts = []
    editor._recovery_directory = lambda: tmp_path
    editor._write_recovery_copy = lambda: recovery_attempts.append(True)

    details = "Traceback (most recent call last):\nRuntimeError: simulated editor failure"
    editor._capture_editor_error(details)

    assert editor.fatal_error == details
    assert (tmp_path / "editor-errors.log").read_text(encoding="utf-8").endswith(details + "\n")
    assert recovery_attempts == [True]


def test_editor_recovery_malformed_json_leaves_current_document_untouched(make_editor, tmp_path) -> None:
    editor = make_editor()
    editor._recovery_directory = lambda: tmp_path
    candidate = editor._recovery_path_for(None)
    candidate.write_text("{not valid json", encoding="utf-8")
    before = copy.deepcopy(editor.doc)
    editor.dirty = False

    assert not editor.recover_selected()
    assert editor.doc == before
    assert editor.dirty is False


def test_editor_recovery_ignores_malformed_source_metadata(make_editor, tmp_path) -> None:
    editor = make_editor()
    editor._recovery_directory = lambda: tmp_path
    candidate = editor._recovery_path_for(None)
    recovered = copy.deepcopy(editor.doc)
    recovered["name"] = "Recovered safely"
    recovered["__editor_recovery__"] = {"source": ["not", "a", "path"]}
    candidate.write_text(json.dumps(recovered), encoding="utf-8")

    assert editor.recover_selected()
    assert editor.doc["name"] == "Recovered safely"
    assert editor.path is None
    assert editor.dirty is True


def test_editor_recovery_does_not_attach_unrelated_existing_source(make_editor, tmp_path) -> None:
    editor = make_editor()
    editor._recovery_directory = lambda: tmp_path
    source = tmp_path / "unrelated.orcalevel.json"
    source.write_text("{}", encoding="utf-8")
    candidate = editor._recovery_path_for(None)
    recovered = copy.deepcopy(editor.doc)
    recovered["__editor_recovery__"] = {"source": str(source)}
    candidate.write_text(json.dumps(recovered), encoding="utf-8")

    assert editor.recover_selected()
    assert editor.path is None


def test_editor_recovery_candidates_use_name_as_mtime_tiebreaker(make_editor, tmp_path) -> None:
    editor = make_editor()
    editor._recovery_directory = lambda: tmp_path
    names = (".zeta.autosave.json", ".alpha.autosave.json")
    for name in names:
        (tmp_path / name).write_text("{}", encoding="utf-8")
        os.utime(tmp_path / name, (100, 100))

    assert [path.name for path in editor._find_recovery_files()] == sorted(names)


def test_editor_recovery_cleanup_continues_after_one_unlink_failure(
    make_editor, tmp_path, monkeypatch
) -> None:
    editor = make_editor()
    editor._recovery_directory = lambda: tmp_path
    failed = tmp_path / ".failed.autosave.json"
    removable = tmp_path / ".removable.autosave.json"
    failed.write_text("{}", encoding="utf-8")
    removable.write_text("{}", encoding="utf-8")
    old_time = 1
    os.utime(failed, (old_time, old_time))
    os.utime(removable, (old_time, old_time))
    original_unlink = Path.unlink

    def unlink_with_one_failure(path, *args, **kwargs):
        if path == failed:
            raise OSError("simulated locked recovery file")
        return original_unlink(path, *args, **kwargs)

    monkeypatch.setattr(Path, "unlink", unlink_with_one_failure)
    editor.recovery_index = 99

    removed = editor.cleanup_recovery_files(max_age_days=30)

    assert removed == [removable]
    assert failed.exists()
    assert not removable.exists()
    assert editor.recovery_candidates == [failed]
    assert editor.recovery_index == 0


def test_editor_periodic_recovery_autosave_is_dirty_only(make_editor) -> None:
    editor = make_editor()
    writes = []
    editor._write_recovery_copy = lambda: writes.append(True)
    editor.draw = lambda: None

    class MinuteClock:
        def tick(self, _rate):
            return 60_000

    editor.clock = MinuteClock()
    editor.dirty = False
    editor._run_frame()
    assert writes == []

    editor.dirty = True
    editor._run_frame()
    assert writes == [True]


def test_editor_document_fuzz_is_readable_and_never_crashes(make_editor, tmp_path) -> None:
    """Fixed-seed malformed and incomplete examples stay inside the validation UI."""
    import copy
    import random

    import pygame

    from orca_game.custom_level import load_level

    root = Path(__file__).resolve().parents[1]
    examples = sorted((root / "examples").glob("*.orcalevel.json"))
    assert examples, "no example levels found"
    editor = make_editor()
    optional_keys = (
        "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
        "current_zones", "echo_surfaces", "hazards", "decorations", "enemies",
        "collectibles",
    )
    try:
        for path in examples:
            original = load_level(str(path))
            for seed in (7, 23, 101):
                rng = random.Random(seed)
                document = copy.deepcopy(original)
                removed_keys = []
                if seed == 7:
                    # Optional collections may be absent in older or hand-edited files.
                    removed_keys = rng.sample(optional_keys, k=4)
                    for key in removed_keys:
                        document.pop(key, None)
                elif seed == 23:
                    # Invalid numeric data must be reported before canvas rendering.
                    document["start"] = dict(document.get("start", {}))
                    document["start"]["x"] = "not-a-number"
                else:
                    # Truncated required collections must produce validation feedback.
                    document["platforms"] = []

                fuzz_path = tmp_path / f"{path.stem}-{seed}.orcalevel.json"
                fuzz_path.write_text(dumps_level(document), encoding="utf-8")
                document = load_level(str(fuzz_path))
                if seed == 7:
                    assert all(document[key] == [] for key in removed_keys)

                editor.doc = document
                editor.draw()
                editor.handle(pygame.event.Event(
                    pygame.MOUSEBUTTONDOWN, {"pos": (320, 260), "button": 1}
                ))
                # Design errors are intentionally non-blocking: existing
                # authored geometry must remain selectable so designers can
                # repair an incomplete level in place. Only malformed data
                # blocks hit-testing through _document_errors().
                hit = editor.hit_test((320, 260))
                if hit is not None:
                    assert editor._selection_item(*hit) is not None
                issues = validate_level(document)
                errors = [issue for issue in issues if issue.severity == "error"]
                assert all(issue.message.strip() for issue in errors)
                if seed in (23, 101):
                    assert errors, f"{path.name} seed {seed} should be rejected"
    finally:
        editor.running = False


def test_mechanics_authoring_tools_from_empty_document(make_editor, tmp_path) -> None:
    """Create each WP-2 mechanic using palette actions and round-trip the result."""
    from orca_game.editor.app import new_document
    from orca_game.custom_level import load_level

    editor = make_editor()
    editor.doc = new_document()
    try:
        editor.tool = "movable_object"
        editor.place((420, 350))
        object_selection = editor.selected
        assert object_selection and object_selection[0] == "movable_objects"
        movable = editor.doc["movable_objects"][object_selection[1]]
        assert movable["bounds"][0] <= movable["x"] <= movable["bounds"][1]

        editor.tool = "movable_stop"
        editor.place((500, 350))
        editor.place((560, 390))
        assert len(movable["stops"]) == 2

        # Magnetic fields require an existing puzzle-device controller
        # as well as a movable object; author the controller from the palette.
        editor.tool = "puzzle_device"
        editor.place((460, 350))

        editor.tool = "magnetic_field"
        editor.place((480, 350))
        assert editor.doc["movable_fields"][0]["object_ids"] == [movable["id"]]
        assert editor.doc["movable_fields"][0]["controller_id"] == editor.doc["puzzle_devices"][0]["id"]

        editor.tool = "current_zone"
        editor.place((700, 360))
        zone = editor.doc["current_zones"][0]
        assert zone["w"] > 0 and zone["h"] > 0
        assert "flow_x" in zone and "flow_y" in zone

        editor.tool = "ecosystem_field"
        editor.place((900, 350))
        field = editor.doc["ecosystem_fields"][0]
        assert field["center"] == [900, 350]
        assert field["targets"] == ["attractible"]

        editor.tool = "surface_profile"
        editor.place((0, 280))
        editor.tool = "surface_opening"
        editor.place((1100, 280))
        assert editor.doc["surface_profile"]["waterline_y"] == 280
        assert len(editor.doc["surface_profile"]["holes"]) == 1

        output = tmp_path / "wp2-mechanics.orcalevel.json"
        editor.path = output
        editor.save()
        restored = load_level(str(output))
        assert restored == editor.doc
        errors = [issue.message for issue in validate_level(restored) if issue.severity == "error"]
        assert not errors, errors
        game = Game(custom_level=to_campaign_level(restored), custom_objective=restored["objective"])
        for _ in range(10):
            game.update(1 / 60)
    finally:
        editor.running = False


def test_authored_device_conversion_keeps_original(make_editor) -> None:
    editor = make_editor()
    editor.doc = {
        **__import__("orca_game.editor.app", fromlist=["new_document"]).new_document(),
        "authored_puzzle": {"devices": [{
            "id": "legacy-switch", "label": "Legacy switch", "x": 240, "y": 300,
            "initial_state": False, "required": True, "interaction_radius": 90,
        }]},
    }
    try:
        editor.selected = ("authored_puzzle_devices", 0)
        assert editor.convert_authored_device()
        assert editor.doc["authored_puzzle"]["devices"][0]["id"] == "legacy-switch"
        assert editor.doc["puzzle_devices"][0]["label"] == "Legacy switch"
        assert editor.selected[0] == "puzzle_devices"
    finally:
        editor.running = False

def test_failed_palette_placements_do_not_create_undo_or_dirty_state(make_editor) -> None:
    import copy

    editor = make_editor()
    try:
        before = copy.deepcopy(editor.doc)
        undo_count = len(editor.history.undo)
        for tool in ("movable_stop", "kelp_field", "pressure_relay", "companion_task"):
            editor.tool = tool
            editor.place((320.0, 280.0))
            assert editor.doc == before
            assert len(editor.history.undo) == undo_count
            assert not editor.dirty
    finally:
        editor.running = False

def test_nested_authored_device_can_be_selected_and_converted(make_editor) -> None:
    editor = make_editor()
    try:
        editor.doc["objective"]["authored_puzzle"] = {
            "schema_version": 1,
            "devices": [{
                "id": "nested-switch", "label": "Nested switch",
                "x": 260.0, "y": 300.0, "initial_state": False,
                "required": True, "interaction_radius": 96.0,
            }],
        }
        editor.selected = ("authored_puzzle_devices", 0)

        assert editor.hit_test((260.0, 300.0)) == ("authored_puzzle_devices", 0)
        assert editor._selection_item("authored_puzzle_devices", 0) is editor.doc["objective"]["authored_puzzle"]["devices"][0]
        assert ("authored_puzzle_devices", 0) in {
            (key, index) for key, index, _item in editor._layer_items()
        }
        assert editor.convert_authored_device()
        assert editor.doc["objective"]["authored_puzzle"]["devices"][0]["id"] == "nested-switch"
        assert editor.doc["puzzle_devices"][0]["id"] == "nested-switch"
        assert editor.selected == ("puzzle_devices", 0)
    finally:
        editor.running = False

