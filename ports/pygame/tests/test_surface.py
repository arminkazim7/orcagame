from __future__ import annotations

from orca_game.controls import InputState
from orca_game.game import Game
from orca_game.models import Player
from orca_game.surface import SurfaceProfile, SurfaceSystem, arctic_surface_profile


def test_arctic_profile_authors_five_holes_on_the_waterline():
    profile = arctic_surface_profile()
    assert profile.waterline_y == 70
    assert len(profile.holes) == 5
    assert profile.holes[0] == ("arctic-surface-hole-1", 385.0, 70.0, 190.0, 180.0)


def test_breach_requires_an_authored_hole_and_upward_momentum():
    system = SurfaceSystem(SurfaceProfile(70, (("hole", 100, 70, 190, 180),)))
    controls = InputState()
    diver = Player(x=140, y=20, vy=-190)
    result = system.update_after_swim(diver, controls, 1 / 60, 0, previous_bottom=75)
    assert result["airborne"] is True
    assert result["breached"] is True

    blocked = SurfaceSystem(SurfaceProfile(70, (("hole", 400, 70, 190, 180),)))
    diver = Player(x=140, y=20, vy=-220)
    result = blocked.update_after_swim(diver, controls, 1 / 60, 0, previous_bottom=75)
    assert result["airborne"] is False
    assert diver.vy == 0
    assert diver.y == 70 - diver.height


def test_low_momentum_surface_contact_can_spyhop_and_moves_camera_focus():
    system = SurfaceSystem(SurfaceProfile(70, (("hole", 100, 70, 190, 180),)))
    controls = InputState()
    controls.press_key("w")
    diver = Player(x=140, y=35, vy=-20)
    for _ in range(12):
        diver.y = 35
        diver.vy = -20
        result = system.update_after_swim(diver, controls, 1 / 60, 0, previous_bottom=78)
    assert result["spyhop"] is True
    assert diver.vy == 0
    assert system.camera_lookahead() == -82


def test_breach_uses_ballistic_arc_and_reenters_water():
    system = SurfaceSystem(SurfaceProfile(70, (("hole", 100, 70, 190, 180),), max_airtime=1.15))
    controls = InputState()
    diver = Player(x=140, y=20, vy=-190)
    system.update_after_swim(diver, controls, 1 / 60, 0, previous_bottom=75)
    initial_y = diver.y
    system.update_airborne(diver, 0.1, 0)
    assert diver.y < initial_y
    assert diver.vy > -190
    for _ in range(40):
        system.update_airborne(diver, 0.05, 0)
    assert system.state_for(0).airborne is False
    assert diver.y + diver.height >= 70


def test_surface_state_is_independent_for_coop_divers():
    system = SurfaceSystem(arctic_surface_profile())
    p1 = Player(x=420, y=20, vy=-200)
    p2 = Player(x=1400, y=20, vy=-200)
    system.update_after_swim(p1, InputState(), 1 / 60, 0, previous_bottom=75)
    assert system.state_for(0).airborne is True
    assert system.state_for(1).airborne is False
    system.reset(0)
    assert system.state_for(0).airborne is False


def test_only_arctic_campaign_levels_enable_surface_and_per_diver_breath():
    for level in (13, 14, 15):
        game = Game(level_number=level, coop=True)
        assert game.surface_system is not None
        assert game.breath_system is not None
        assert len(game.surface_system.profile.holes) == 5
    assert Game(level_number=12).surface_system is None
    assert Game(level_number=16).surface_system is None


def test_game_keeps_breach_velocity_above_the_legacy_world_ceiling():
    game = Game(level_number=13)
    game.player.x = 420
    game.player.y = 29
    game.player.vy = -200
    game.update(1 / 60)
    state = game.surface_system.state_for(0)
    assert state.airborne is True
    assert game.player.vy < 0
