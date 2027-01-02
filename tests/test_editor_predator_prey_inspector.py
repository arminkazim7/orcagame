"""Tests for structured predator/prey profile editing.

Requirements referenced by this module: OG-EDITOR-REQ-004, OG-EDITOR-REQ-005, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016.
"""
from __future__ import annotations

import pytest

from orca_game.editor.predator_prey_inspector import _parse_profile_value


def test_predator_prey_species_and_relationships_accept_json_objects():
    species = [{"species_id": "reef-fish", "ecosystem_role": "prey"}]
    relationships = [{
        "id": "reef-hunter", "predator_species": "reef-shark",
        "prey_species": "reef-fish", "enabled": True,
    }]

    assert _parse_profile_value("predator_prey.species", species) == species
    assert _parse_profile_value("predator_prey.relationships", relationships) == relationships


def test_predator_prey_json_sections_reject_wrong_shapes():
    with pytest.raises(ValueError, match="species must be a JSON array"):
        _parse_profile_value("predator_prey.species", '{"species_id":"fish"}')
    with pytest.raises(ValueError, match="puzzle tags must contain"):
        _parse_profile_value("predator_prey.puzzle_tags", '["device-a", " "]')
    with pytest.raises(ValueError, match="bounds must be"):
        _parse_profile_value("predator_prey.bounds", "[0, 0, 0, 500]")


def test_predator_prey_bounds_and_recovery_speed_are_bounded():
    assert _parse_profile_value("predator_prey.bounds", "[0, 0, 2400, 840]") == [0, 0, 2400, 840]
    assert _parse_profile_value("predator_prey.recovery_speed", "90") == 90.0
    with pytest.raises(ValueError, match="from 1 to 260"):
        _parse_profile_value("predator_prey.recovery_speed", "0")


def test_predator_prey_inspector_rejects_oversized_numeric_values_readably():
    with pytest.raises(ValueError, match="bounds must be"):
        _parse_profile_value("predator_prey.bounds", [0, 0, 10**10000, 840])
    with pytest.raises(ValueError, match="recovery speed must be numeric"):
        _parse_profile_value("predator_prey.recovery_speed", 10**10000)


def test_editor_exposes_typed_predator_prey_profile_and_preserves_level_v1(tmp_path):
    from orca_game.custom_level import load_level, save_level, validate_level
    from orca_game.editor import Editor

    editor = Editor(create_window=False)
    try:
        rows = {row[0]: row for row in editor._inspector_specs()}
        assert rows["ep7:flag|profile|enabled"][3] == "bool"
        assert not any("JSON" in row[1] for row in editor._inspector_specs())

        editor._apply_inspector_value("ep7:flag|profile|enabled", True)
        profile = editor.doc["predator_prey"]
        assert {item["species_id"] for item in profile["species"]} == {
            "reef-hunter", "reef-minnow"
        }
        assert profile["relationships"][0]["id"] == "reef-hunter-minnow"

        rows = {row[0]: row for row in editor._inspector_specs()}
        assert rows["ep7:value|profile|bounds.0"][3] == "number"
        assert rows["ep7:value|profile|species.0.species_id"][3] == "text"
        assert rows["ep7:refs|profile|species.0.behavior_tags"][3] == "refs"
        assert rows["ep7:add|profile|relationships"][3] == "sequence_add"
        assert rows["ep7:add|profile|roster"][3] == "sequence_add"
        assert rows["ep7:add|profile|refuges"][3] == "sequence_add"
        assert rows["ep7:add|profile|occluders"][3] == "sequence_add"
        assert rows["ep7:refs|profile|puzzle_tags"][3] == "refs"

        # Add a new prey species through typed controls and select its role/tags.
        editor._apply_inspector_value("ep7:add|profile|species", None)
        new_species_index = len(profile["species"]) - 1
        editor._apply_inspector_value(
            f"ep7:value|profile|species.{new_species_index}.species_id", "reef-fish"
        )
        editor._apply_inspector_value(
            f"ep7:value|profile|species.{new_species_index}.ecosystem_role", "prey"
        )
        editor._toggle_reference_option(
            f"ep7:refs|profile|species.{new_species_index}.behavior_tags", "evades"
        )

        # A roster actor is added with a valid prey species and edited in place.
        editor._apply_inspector_value("ep7:add|profile|roster", None)
        actor_id = profile["roster"][0]["id"]
        editor._apply_inspector_value("ep7:value|profile|roster.0.species_id", "reef-minnow")
        editor._apply_inspector_value("ep7:value|profile|relationships.0.prey_recovery", "return_to_school")
        recovery_row = next(
            row for row in editor._inspector_specs()
            if row[0] == "ep7:add|profile|recovery_targets"
        )
        assert actor_id in recovery_row[4]
        editor._apply_inspector_value("ep7:add|profile|recovery_targets", actor_id)
        editor._apply_inspector_value(
            f"ep7:value|profile|recovery_targets.{actor_id}.x", "220"
        )
        editor._apply_inspector_value(
            f"ep7:value|profile|recovery_targets.{actor_id}.y", "240"
        )
        assert profile["recovery_targets"][actor_id] == {"x": 220.0, "y": 240.0}

        # Geometry lists and their actions are typed; no JSON row remains.
        editor._apply_inspector_value("ep7:add|profile|refuges", None)
        editor._apply_inspector_value("ep7:add|profile|occluders", None)
        editor._apply_inspector_value("ep7:value|profile|recovery_speed", "100")
        assert profile["recovery_speed"] == 100.0

        target = tmp_path / "typed-predator-profile.orcalevel.json"
        save_level(target, editor.doc)
        restored = load_level(target)
        assert restored["version"] == editor.doc["version"] == 1
        assert restored["predator_prey"] == profile
        assert not [issue for issue in validate_level(restored) if issue.severity == "error"]
    finally:
        editor.running = False
