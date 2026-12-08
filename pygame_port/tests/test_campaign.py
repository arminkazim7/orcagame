import pytest

from orca_game.world import create_campaign_level


def test_level_one_matches_authored_coral_coast_geometry():
    level = create_campaign_level(1)

    assert level.id == "level-01"
    assert level.name == "Coral Coast — Dive 1"
    assert level.width == 4_800
    assert len(level.platforms) == 14
    assert len(level.hazards) == 2
    assert len(level.decorations) == 9
    assert len(level.enemy_spawn_points) == 4

    assert level.platforms[0].id == "reef-west"
    assert level.platforms[0].one_way is False
    assert level.platforms[4].id == "coral-arch"
    assert level.platforms[4].one_way is True
    assert level.hazards[0].id == "urchins-1"


def test_level_one_pickups_checkpoint_and_badge_positions_are_ported():
    level = create_campaign_level(1)
    by_id = {item.id: item for item in level.collectibles}

    assert len(by_id) == 6
    assert (by_id["sea-berry-1-1"].x, by_id["sea-berry-1-1"].y) == (520, 350)
    assert (by_id["checkpoint-1-5"].x, by_id["checkpoint-1-5"].y) == (2200, 415)
    assert (by_id["badge-1"].x, by_id["badge-1"].y) == (2740, 378)
    assert by_id["golden-krill-1-2"].power_up == "golden-krill"


def test_only_migrated_campaign_levels_are_returned():
    with pytest.raises(NotImplementedError, match="has not been migrated"):
        create_campaign_level(2)


def test_game_uses_level_one_start_and_world_width():
    from orca_game.game import Game

    game = Game()

    assert (game.player.x, game.player.y) == (80, 432)
    assert game.camera.world_width == 4_800


def test_game_update_uses_fixed_sixty_hertz_substeps():
    from orca_game.game import Game

    one_frame = Game()
    four_frames = Game()
    one_frame.input.press_key("d")
    four_frames.input.press_key("d")

    one_frame.update(1 / 15)
    for _ in range(4):
        four_frames.update(1 / 60)

    assert one_frame.player.x == pytest.approx(four_frames.player.x)
    assert one_frame.player.vx == pytest.approx(four_frames.player.vx)


def test_player_receives_nine_hundred_milliseconds_start_invulnerability():
    from orca_game.game import Game

    assert Game().player.invulnerability_seconds == pytest.approx(0.9)
