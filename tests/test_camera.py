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


def test_surface_spyhop_camera_can_look_above_world_without_unbounded_drift():
    camera = Camera(viewport_width=960, viewport_height=540, world_width=4_800, world_height=840)
    player = Player(x=420, y=0)

    camera.follow(player, look_ahead_y=-80, allow_above_world=True)
    assert camera.y == -80

    camera.follow(player)
    assert camera.y == 0

def test_solo_camera_uses_player_center_before_applying_horizontal_lead():
    camera = Camera(
        viewport_width=960, viewport_height=540,
        world_width=24_000, world_height=840,
    )
    player = Player(x=1800, y=300)

    camera.follow(player)

    assert camera.x == player.center_x - camera.viewport_width * camera.lead
