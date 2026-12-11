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
    game.player.vy = -220
    game.update(1 / 60)
    state = game.surface_system.state_for(0)
    assert state.airborne is True
    assert game.player.vy < 0



def test_surface_camera_lookahead_updates_during_gameplay():
    game = Game(level_number=13)
    game.player.x, game.player.y = 420, 37
    game.input.press_key("w")
    state = game.surface_system.state_for(0)
    state.spyhop_active = True
    before = game.camera.y
    game.update(1 / 60)
    assert game.surface_system.state_for(0).spyhop_active is True
    assert game.camera.y < before


def test_surface_resume_round_trip_preserves_breach_and_spyhop_for_both_divers():
    from orca_game.resume_data import restore_game, snapshot_game, validate_resume

    game = Game(level_number=13, coop=True)
    game.player.y = game.partner.y = 400
    profile = game.surface_system.profile
    system = game.surface_system
    system.state_for(0).airborne = True
    system.state_for(0).airtime = 0.32
    system.state_for(0).breached = True
    system.state_for(1).spyhop_active = True
    system.state_for(1).spyhop_seconds = profile.spyhop_hold_seconds
    game.breath_system.state_for(0).air = 24.0
    game.breath_system.state_for(0).grace_remaining = 2.0
    game.breath_system.state_for(0).warning_shown = True
    game.breath_system.state_for(1).air = 51.0
    snapshot = snapshot_game(game)
    assert validate_resume(snapshot) == (True, "")

    restored = Game(level_number=13, coop=True)
    restore_game(restored, snapshot)
    assert restored.surface_system.state_for(0).airborne is True
    assert restored.surface_system.state_for(0).airtime == 0.32
    assert restored.surface_system.state_for(0).breached is True
    assert restored.surface_system.state_for(1).spyhop_active is True
    assert restored.breath_system.state_for(0).air == 24.0
    assert restored.breath_system.state_for(0).grace_remaining == 2.0
    assert restored.breath_system.state_for(0).warning_shown is True
    assert restored.breath_system.state_for(1).air == 51.0
    assert restored.camera.y == 16.5


def test_surface_resume_rejects_nonfinite_and_out_of_range_timers():
    from copy import deepcopy
    from orca_game.resume_data import snapshot_game, validate_resume

    game = Game(level_number=13)
    snapshot = snapshot_game(game)
    invalid = deepcopy(snapshot)
    invalid["surface_state"]["states"]["0"] = {
        "airborne": True, "airtime": float("inf"), "spyhop_seconds": 0.0,
        "spyhop_active": False, "breached": True,
    }
    assert validate_resume(invalid)[0] is False

    invalid = deepcopy(snapshot)
    invalid["surface_state"]["states"]["0"] = {
        "airborne": True, "airtime": 9.0, "spyhop_seconds": 0.0,
        "spyhop_active": False, "breached": True,
    }
    assert validate_resume(invalid)[0] is False



def test_breath_resume_rejects_excess_air_and_unowned_partner_state():
    from copy import deepcopy
    from orca_game.resume_data import snapshot_game, validate_resume

    game = Game(level_number=13)
    snapshot = snapshot_game(game)
    invalid = deepcopy(snapshot)
    invalid["breath_state"]["states"]["0"]["air"] = 101.0
    assert validate_resume(invalid)[0] is False

    invalid = deepcopy(snapshot)
    invalid["breath_state"]["states"]["1"] = {
        "air": 50.0, "grace_remaining": 2.0,
        "damage_remaining": 1.0, "warning_shown": True,
    }
    assert validate_resume(invalid)[0] is False


def test_checkpoint_recovery_resets_each_divers_air_and_surface_state():
    game = Game(level_number=13, coop=True)
    game.breath_system.state_for(0).air = 0.0
    game.breath_system.state_for(1).air = 0.0
    game.surface_system.state_for(0).airborne = True
    game.surface_system.state_for(1).spyhop_active = True

    game._recover_at_checkpoint()

    assert game.breath_system.state_for(0).air == game.breath_system.max_air
    assert game.breath_system.state_for(1).air == game.breath_system.max_air
    assert game.surface_system.state_for(0).airborne is False
    assert game.surface_system.state_for(1).spyhop_active is False


def test_ballistic_return_cannot_pass_through_solid_ice():
    system = SurfaceSystem(
        SurfaceProfile(70, (("hole", 100, 70, 190, 180),), max_airtime=1.15)
    )
    diver = Player(x=140, y=20, vx=600.0, vy=-190.0)
    system.update_after_swim(diver, InputState(), 1 / 60, 0, previous_bottom=75)

    for _ in range(20):
        if not system.state_for(0).airborne:
            break
        system.update_airborne(diver, 0.05, 0)

    assert system.state_for(0).airborne is False
    assert diver.x + diver.width / 2 > 290
    assert diver.y == 70 - diver.height
    assert diver.vy == 0

    previous_top = diver.y
    diver.y = 75
    system.update_after_swim(
        diver, InputState(), 1 / 60, 0, previous_bottom=diver.y + diver.height,
        previous_top=previous_top,
    )
    assert diver.y == 70 - diver.height
    assert diver.vy == 0


def test_surface_downward_crossing_is_allowed_through_an_authored_hole():
    system = SurfaceSystem(SurfaceProfile(70, (("hole", 100, 70, 190, 180),)))
    diver = Player(x=140, y=75, vy=120.0)
    result = system.update_after_swim(
        diver, InputState(), 1 / 60, 0, previous_bottom=70 + diver.height,
        previous_top=60,
    )
    assert result["opening"] is True
    assert diver.y == 75
    assert diver.vy == 120.0


# Compatibility checks for the original isolated surface API.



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


def test_ballistic_return_cannot_pass_through_solid_ice():
    system = SurfaceSystem(
        SurfaceProfile(70, (("hole", 100, 70, 190, 180),), max_airtime=1.15)
    )
    diver = Player(x=140, y=20, vx=600.0, vy=-190.0)
    system.update_after_swim(diver, InputState(), 1 / 60, 0, previous_bottom=75)

    for _ in range(20):
        if not system.state_for(0).airborne:
            break
        system.update_airborne(diver, 0.05, 0)

    assert system.state_for(0).airborne is False
    assert diver.x + diver.width / 2 > 290
    assert diver.y == 70 - diver.height
    assert diver.vy == 0

    # A subsequent downward swim is also stopped unless it reaches an opening.
    previous_top = diver.y
    diver.y = 75
    system.update_after_swim(
        diver, InputState(), 1 / 60, 0, previous_bottom=diver.y + diver.height,
        previous_top=previous_top,
    )
    assert diver.y == 70 - diver.height
    assert diver.vy == 0


def test_surface_downward_crossing_is_allowed_through_an_authored_hole():
    system = SurfaceSystem(
        SurfaceProfile(70, (("hole", 100, 70, 190, 180),))
    )
    diver = Player(x=140, y=75, vy=120.0)
    result = system.update_after_swim(
        diver, InputState(), 1 / 60, 0, previous_bottom=70 + diver.height,
        previous_top=60,
    )
    assert result["opening"] is True
    assert diver.y == 75
    assert diver.vy == 120.0
