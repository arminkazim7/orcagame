from __future__ import annotations

import pytest

from orca_game.game import Game
from orca_game.models import Player
from orca_game.puzzle import LevelFourPuzzle
from orca_game.world import create_campaign_level


def _interact_at(puzzle: LevelFourPuzzle, device_id: str, times: int = 1) -> str:
    device = next(device for device in puzzle.devices if device.id == device_id)
    player = Player(x=device.x - 33, y=device.y - 21)
    message = ""
    for _ in range(times):
        message = puzzle.interact(player)
        puzzle.update(0.0)
    return message


def _beam(puzzle: LevelFourPuzzle, source_id: str) -> dict[str, object]:
    return next(segment for segment in puzzle.beam_segments if segment["source"] == source_id)


def test_sunken_ruins_level_four_matches_authored_static_layout():
    level = create_campaign_level(4)

    assert level.id == "level-04"
    assert level.name == "Sunken Ruins — Dive 1"
    assert level.world_id == "sunken-ruins"
    assert level.width == 4_800
    assert len(level.platforms) == 13
    assert len(level.hazards) == 3
    assert len(level.decorations) == 9
    assert len(level.enemy_spawn_points) == 4

    assert level.platforms[0].id == "ruin-forecourt"
    assert level.platforms[4].id == "fallen-column"
    assert level.platforms[8].id == "broken-pillar"
    assert (level.hazards[0].id, level.hazards[0].x) == ("floor-spikes", 650)
    assert (level.enemy_spawn_points[2].x, level.enemy_spawn_points[2].y) == (2550, 280)


def test_sunken_ruins_level_four_pickup_checkpoint_and_badge_coordinates():
    level = create_campaign_level(4)
    items = {item.id: item for item in level.collectibles}

    assert len(items) == 6
    assert (items["sea-berry-4-1"].x, items["sea-berry-4-1"].y) == (540, 350)
    assert (items["checkpoint-4-5"].x, items["checkpoint-4-5"].y) == (2060, 409)
    assert (items["badge-4"].x, items["badge-4"].y) == (2100, 386)
    assert items["golden-krill-4-2"].power_up == "golden-krill"


def test_game_can_start_sunken_ruins_with_five_authored_enemy_spawns():
    game = Game(level_number=4)

    assert game.world.number == 4
    assert isinstance(game.puzzle, LevelFourPuzzle)
    assert len(game.walkers.living()) == 5
    assert game.bosses.boss is None


def test_forecourt_mirror_is_locked_until_the_relic_is_seated():
    puzzle = LevelFourPuzzle()

    _interact_at(puzzle, "forecourt-mirror")

    assert puzzle.states["forecourt-mirror"] == 0
    assert "seat the iron relic" in puzzle.last_hint


def test_three_guardian_mirror_paths_activate_all_required_receivers():
    puzzle = LevelFourPuzzle()

    _interact_at(puzzle, "forecourt-magnet")
    assert puzzle.states["forecourt-magnet"] == 1

    _interact_at(puzzle, "forecourt-iron-relic")
    assert puzzle.states["forecourt-iron-relic"] == 1
    assert puzzle.states["forecourt-magnetic-cradle"] is True
    assert next(item for item in puzzle.devices if item.id == "forecourt-iron-relic").x == 1650

    _interact_at(puzzle, "forecourt-mirror", 1)
    _interact_at(puzzle, "gallery-mirror", 3)
    _interact_at(puzzle, "court-mirror", 2)
    puzzle.update(1 / 60)

    assert puzzle.states["forecourt-prism"] is True
    assert puzzle.states["gallery-prism"] is True
    assert puzzle.states["guardian-prism"] is True
    assert puzzle.progress == (9, 9)
    assert puzzle.completed


def test_mirror_orientation_really_redirects_the_forecourt_beam():
    puzzle = LevelFourPuzzle()
    before = _beam(puzzle, "forecourt-lantern")
    assert before["hit_type"] == "mirror"
    assert before["hit_id"] == "forecourt-mirror"

    _interact_at(puzzle, "forecourt-magnet")
    _interact_at(puzzle, "forecourt-iron-relic")
    _interact_at(puzzle, "forecourt-mirror")
    puzzle.update(0.0)

    after = _beam(puzzle, "forecourt-lantern")
    assert after["hit_type"] == "mirror"
    reflected = next(
        segment for segment in puzzle.beam_segments
        if segment["source"] == "forecourt-lantern" and segment["from"] != before["from"]
    )
    assert reflected["hit_type"] == "receiver"
    assert reflected["hit_id"] == "forecourt-prism"


def test_optional_shield_moves_off_the_harmful_statue_eye_beam():
    puzzle = LevelFourPuzzle()

    initial = _beam(puzzle, "statue-eye-beam")
    assert initial["hit_type"] == "obstacle"
    assert initial["hit_id"] == "sentinel-shield"
    assert initial["to"][1] == pytest.approx(320.0)

    _interact_at(puzzle, "sentinel-shield")
    exposed = _beam(puzzle, "statue-eye-beam")

    assert exposed["hit_type"] == "range"
    assert exposed["to"][1] > 500
    assert next(item for item in puzzle.devices if item.id == "sentinel-shield").x == 3200


def test_game_applies_damage_when_player_crosses_the_authored_harmful_beam():
    game = Game(level_number=4)
    game.player.x = 2990
    game.player.y = 250
    game.player.invulnerability_seconds = 0.0

    game._apply_light_hazards()

    assert game.lives == 2
    assert "statue-eye-beam" in game.status_message


def test_sentinel_lamp_can_be_aimed_into_its_optional_sensor():
    puzzle = LevelFourPuzzle()

    _interact_at(puzzle, "sentinel-deflector")
    puzzle.update(0.0)

    assert puzzle.states["sentinel-deflector"] == 1
    assert puzzle.states["sentinel-sensor"] is True


def test_sunken_ruins_level_five_is_available_after_static_layout_port():
    level = create_campaign_level(5)

    assert level.id == "level-05"
    assert level.world_id == "sunken-ruins"
    assert level.name == "Sunken Ruins — Dive 2"
