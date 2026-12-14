"""Tests for structured predator/prey profile editing."""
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
