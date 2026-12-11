from orca_game.models import Player
from orca_game.surface import SurfaceOpening, SurfaceSystem


def make_surface():
    return SurfaceSystem(
        surface_y=48,
        openings=(SurfaceOpening("air-shaft", 380, 190),),
        minimum_breach_speed=175,
    )


def test_surface_crossing_requires_an_authored_opening():
    player = Player(x=80, y=42, vy=-220)
    result = make_surface().try_cross(player, previous_top=55)

    assert not result.crossed
    assert result.reason == "blocked-by-ice"
    assert player.y == 48
    assert player.vy == 0


def test_surface_crossing_requires_upward_momentum():
    player = Player(x=420, y=42, vy=-120)
    result = make_surface().try_cross(player, previous_top=55)

    assert not result.crossed
    assert result.opening_id == "air-shaft"
    assert result.reason == "insufficient-momentum"
    assert player.y == 48
    assert player.vy == 0


def test_surface_breach_preserves_damped_upward_momentum():
    player = Player(x=420, y=42, vy=-250)
    result = make_surface().try_cross(player, previous_top=55)

    assert result.crossed
    assert result.opening_id == "air-shaft"
    assert result.reason == "breached"
    assert player.vy == -180


def test_spyhop_camera_look_ahead_is_bounded_and_directional():
    system = make_surface()
    rising = Player(x=420, y=60, vy=-175)
    sinking = Player(x=420, y=60, vy=175)
    far_below = Player(x=420, y=400, vy=-175)

    assert system.camera_look_ahead(rising) == -98
    assert system.camera_look_ahead(sinking) == 0
    assert system.camera_look_ahead(far_below) == 0


def test_surface_opening_validation_rejects_duplicate_ids():
    import pytest

    with pytest.raises(ValueError, match="unique"):
        SurfaceSystem(
            surface_y=48,
            openings=(
                SurfaceOpening("same", 0, 100),
                SurfaceOpening("same", 200, 100),
            ),
        )



def test_surface_return_is_allowed_only_through_the_authored_opening():
    system = make_surface()
    through_gap = Player(x=420, y=55, vy=120)
    returned = system.resolve_return(through_gap, previous_top=40)
    assert returned.crossed
    assert returned.opening_id == "air-shaft"
    assert returned.reason == "returned"

    under_ice = Player(x=80, y=55, vy=120)
    blocked = system.resolve_return(under_ice, previous_top=40)
    assert not blocked.crossed
    assert blocked.reason == "blocked-by-ice"
    assert under_ice.y == 48 - under_ice.height
    assert under_ice.vy == 0


def test_surface_system_recognizes_open_air_above_a_gap():
    system = make_surface()
    player = Player(x=420, y=0)
    assert system.is_above_surface(player)
    player.x = 80
    assert not system.is_above_surface(player)
