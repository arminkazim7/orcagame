from __future__ import annotations

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from orca_game.custom_level import from_campaign_level, validate_level
from orca_game.custom_puzzle import CustomLevelPuzzle
from orca_game.world import create_campaign_level


def _actor_at(x: float, y: float):
    return type("Actor", (), {
        "x": x - 20.0, "y": y - 15.0, "width": 40.0, "height": 30.0,
        "center_x": x, "center_y": y,
    })()


def test_campaign_light_mirrors_export_their_authored_orientation_count() -> None:
    for level_number, expected in (
        (4, {"forecourt-mirror": 4, "gallery-mirror": 4, "court-mirror": 4}),
        (19, {"fjord-gate": 4}),
    ):
        document = from_campaign_level(create_campaign_level(level_number))
        cycles = {
            device["id"]: device.get("state_cycle")
            for device in document["puzzle_devices"]
        }
        for device_id, count in expected.items():
            assert cycles[device_id] == count
        assert not [issue for issue in validate_level(document) if issue.severity == "error"]


def test_campaign_fjord_gravity_anchor_exports_three_orientations() -> None:
    document = from_campaign_level(create_campaign_level(19))
    device = next(
        item for item in document["puzzle_devices"]
        if item["id"] == "fjord-gravity-anchor"
    )
    assert device["state_cycle"] == 3


def test_custom_mirror_interaction_wraps_at_authored_orientation_count() -> None:
    document = from_campaign_level(create_campaign_level(19))
    puzzle = CustomLevelPuzzle(
        document["objective"],
        devices=document["puzzle_devices"],
        light_network=document.get("light_network"),
    )
    mirror = next(item for item in puzzle.devices if item.id == "fjord-gate")
    actor = _actor_at(mirror.x, mirror.y)

    observed = []
    for _ in range(mirror.state_cycle):
        puzzle.nearest(actor)
        puzzle.interact(actor)
        observed.append(puzzle.states[mirror.id])

    assert observed == [1, 2, 3, 0]
    puzzle.update_light_network()
    assert puzzle.states["fjord-gate"] == 0


def test_custom_gravity_controller_wraps_neutral_attract_repel() -> None:
    document = from_campaign_level(create_campaign_level(19))
    puzzle = CustomLevelPuzzle(
        document["objective"],
        devices=document["puzzle_devices"],
        light_network=document.get("light_network"),
    )
    anchor = next(item for item in puzzle.devices if item.id == "fjord-gravity-anchor")
    actor = _actor_at(anchor.x, anchor.y)

    observed = []
    for _ in range(anchor.state_cycle):
        puzzle.nearest(actor)
        puzzle.interact(actor)
        observed.append(puzzle.states[anchor.id])

    assert observed == [1, 2, 0]
