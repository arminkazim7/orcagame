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



def test_solid_rectangle_occludes_ray_but_nonblocking_geometry_does_not():
    network = {
        "sources": [{
            "id": "lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 100.0,
        }],
        "receivers": [{"id": "receiver", "x": 80.0, "y": 0.0, "radius": 8.0}],
    }

    blocked = trace_light_network(
        network, {}, [{"id": "opaque-wall", "x": 40.0, "y": -10.0, "w": 5.0, "h": 20.0}]
    )
    ignored = trace_light_network(
        network, {}, [{
            "id": "glass-wall",
            "x": 40.0,
            "y": -10.0,
            "w": 5.0,
            "h": 20.0,
            "blocksLight": False,
        }]
    )

    assert blocked["segments"][0]["hit_type"] == "obstacle"
    assert blocked["segments"][0]["hit_id"] == "opaque-wall"
    assert blocked["receivers"][0]["active"] is False
    assert ignored["receivers"][0]["active"] is True


def test_receiver_rejects_a_ray_with_the_wrong_wavelength():
    network = {
        "sources": [{
            "id": "amber-lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 100.0,
            "color": "#ffb45e",
        }],
        "receivers": [{
            "id": "cyan-receiver",
            "x": 60.0,
            "y": 0.0,
            "radius": 8.0,
            "color": "#62e7ff",
        }],
    }

    result = trace_light_network(network, {})

    assert result["segments"][0]["hit_type"] == "receiver"
    assert result["receivers"][0]["active"] is False


def test_ray_segments_stay_within_the_authored_work_budget():
    network = {
        "sources": [{
            "id": "lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 200.0,
        }],
        "prisms": [{
            "id": "four-way-splitter",
            "x": 20.0,
            "y": 0.0,
            "radius": 5.0,
            "outputs": [
                {"angle": -0.2, "color": "#62e7ff"},
                {"angle": 0.2, "color": "#ffb45e"},
                {"angle": -0.4, "color": "#ffffff"},
                {"angle": 0.4, "color": "#c5a0ff"},
            ],
        }],
        "maxSegments": 2,
    }

    result = trace_light_network(network, {})

    assert len(result["segments"]) <= 2

def test_mirror_reflects_rays_and_honours_the_bounce_limit():
    network = {
        "sources": [{
            "id": "test-lantern",
            "x": 0.0,
            "y": 0.0,
            "direction": {"x": 1.0, "y": 0.0},
            "maxDistance": 100.0,
        }],
        "mirrors": [{
            "id": "test-mirror",
            "deviceId": "mirror-state",
            "x": 20.0,
            "y": 0.0,
            "radius": 5.0,
            "normals": [[1.0, 0.0]],
        }],
        "maxBounces": 1,
        "maxSegments": 8,
    }

    reflected = trace_light_network(network, {"mirror-state": 0})
    assert [segment["hit_type"] for segment in reflected["segments"]] == ["mirror", "range"]
    assert reflected["segments"][1]["to"][0] < reflected["segments"][1]["from"][0]

    capped = trace_light_network({**network, "maxBounces": 0}, {"mirror-state": 0})
    assert len(capped["segments"]) == 1
    assert capped["segments"][0]["hit_type"] == "mirror"
