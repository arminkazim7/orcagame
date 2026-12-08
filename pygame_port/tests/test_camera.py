from orca_game.camera import Camera
from orca_game.models import Player


def test_camera_stays_at_origin_before_player_reaches_lead_point():
    camera = Camera(viewport_width=960, viewport_height=540, world_width=24000, world_height=840)
    camera.follow(Player(x=80, y=300))

    assert camera.x == 0
    assert camera.y >= 0


def test_camera_follows_player_and_clamps_to_world_edge():
    camera = Camera(viewport_width=960, viewport_height=540, world_width=24000, world_height=840)
    camera.follow(Player(x=1800, y=500))

    assert camera.x > 0
    assert camera.x <= 24000 - 960
    assert camera.y <= 840 - 540

    camera.follow(Player(x=23980, y=800))
    assert camera.x == 24000 - 960
    assert camera.y == 840 - 540


def test_world_to_screen_subtracts_camera_offset():
    camera = Camera(x=120, y=45)

    assert camera.world_to_screen(300, 100) == (180, 55)
