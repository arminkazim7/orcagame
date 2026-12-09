from __future__ import annotations

from orca_game.light_beams import trace_light_network


def test_prism_splits_a_ray_into_colour_matched_receivers():
    network = {
        "sources": [{
            "id": "test-lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 100.0,
        }],
        "prisms": [{
            "id": "test-prism",
            "x": 20.0,
            "y": 0.0,
            "radius": 5.0,
            "outputs": [
                {"angle": -0.7853981633974483, "color": "#00ffff", "intensity": 0.5},
                {"angle": 0.7853981633974483, "color": "#ff00ff", "intensity": 0.5},
            ],
        }],
        "receivers": [
            {"id": "cyan", "x": 40.0, "y": -25.0, "radius": 5.0, "color": "#00ffff"},
            {"id": "magenta", "x": 40.0, "y": 25.0, "radius": 5.0, "color": "#ff00ff"},
        ],
        "maxBounces": 2,
        "maxSegments": 8,
    }

    result = trace_light_network(network, {})

    assert len(result["segments"]) == 3
    assert result["segments"][0]["hit_type"] == "prism"
    assert result["segments"][1]["colour"] == "#00ffff"
    assert result["segments"][2]["colour"] == "#ff00ff"
    assert {item["id"] for item in result["receivers"] if item["active"]} == {"cyan", "magenta"}


def test_malformed_prism_is_ignored_without_breaking_the_source_ray():
    network = {
        "sources": [{
            "id": "test-lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 100.0,
        }],
        "prisms": [{
            "id": "broken-prism",
            "x": None,
            "y": 0.0,
            "radius": 5.0,
            "outputs": [{"angle": 0.1, "color": "#ffffff"}, {"angle": -0.1, "color": "#ffffff"}],
        }],
    }

    result = trace_light_network(network, {})

    assert len(result["segments"]) == 1
    assert result["segments"][0]["hit_type"] == "range"
