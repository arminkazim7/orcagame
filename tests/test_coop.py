"""Requirements referenced by this module: OG-GAME-005, OG-UI-003, OG-BOSS-003, OG-GAME-008."""

import pygame
import pytest

from orca_game.camera import Camera
from orca_game.controls import InputState
from orca_game.game import Game
from orca_game.presentation import Presentation


def test_local_coop_is_opt_in_and_creates_second_diver():
    solo = Game(level_number=1)
    assert solo.partner is None

    coop = Game(level_number=1, coop=True)
    assert coop.coop_enabled
    assert coop.partner is not None
    assert coop.partner.character_type == "raccoon"
    assert coop.partner_input is not coop.input


def test_partner_input_starts_with_player_two_default_bindings():
    game = Game(level_number=1, coop=True)
    partner_input = game.partner_input
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    assert partner_input.bindings == DEFAULT_CONTROL_BINDINGS["player2"]


def test_player_two_has_separate_movement_and_action_bindings():
    controls = InputState()
    controls.press_key("right")
    controls.press_key("right ctrl")
    controls.press_key("right shift")
    controls.press_key("right alt")
    assert controls.is_down("right")
    assert controls.is_down("shoot")
    assert controls.is_down("interact")
    assert controls.is_down("sonar")


def test_second_diver_moves_and_can_fire_independently():
    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    start_x = partner.x
    game.partner_input.press_key("right")
    game.update(1 / 30)
    assert partner.x > start_x

    game.partner_input.release_all()
    game.partner_input.press_key("right ctrl")
    game._update_partner_shooting(1 / 60)
    assert len(game.projectiles) == 1
    assert game.projectiles[0].x > partner.x



@pytest.mark.parametrize("player_index", [0, 1])
@pytest.mark.parametrize("double_shot", [False, True])
@pytest.mark.parametrize("facing", [-1, 1])
def test_both_divers_use_the_same_seedshot_pattern(player_index, double_shot, facing):
    game = Game(level_number=1, coop=True)
    actor = game.player if player_index == 0 else game.partner
    assert actor is not None
    actor.x, actor.y = 350.0, 210.0
    actor.facing = facing
    actor.double_shot = double_shot

    controls = game.input if player_index == 0 else game.partner_input
    controls.press_key("f" if player_index == 0 else "right ctrl")
    if player_index == 0:
        game._update_shooting(1 / 60)
        cooldown = game.shoot_cooldown
    else:
        game._update_partner_shooting(1 / 60)
        cooldown = game.partner_shoot_cooldown

    muzzle_x = actor.x + actor.width + 2 if facing > 0 else actor.x - 10
    muzzle_y = actor.y + actor.height * 0.48
    velocity_x = 560 * facing
    if double_shot:
        expected = [
            (muzzle_x, muzzle_y - 3, velocity_x, -65),
            (muzzle_x, muzzle_y + 3, velocity_x, 65),
        ]
    else:
        expected = [(muzzle_x, muzzle_y, velocity_x, 0)]

    actual = [
        value
        for shot in game.projectiles
        for value in (shot.x, shot.y, shot.vx, shot.vy)
    ]
    expected_values = [value for shot in expected for value in shot]
    assert actual == pytest.approx(expected_values)
    assert cooldown == pytest.approx(0.22)
    assert [event for event, _details in game.audio_events].count("shoot") == 1


def test_shared_camera_tracks_midpoint_of_both_players():
    camera = Camera(viewport_width=400, viewport_height=300, world_width=2000, world_height=800)
    first = Game(level_number=1, coop=True).player
    second = Game(level_number=1, coop=True).partner
    assert second is not None
    first.x = 600
    second.x = 1000
    camera.follow(first, second)
    expected_focus = (first.center_x + second.center_x) / 2
    assert camera.x == expected_focus - camera.viewport_width * camera.lead


def test_presentation_option_enables_coop_for_new_stages():
    pygame.init()
    ui = Presentation()
    ui.options["local_coop"] = True
    game = ui.begin(level=1)
    assert game.partner is not None
    assert game.profile_name == ui.profile_name
    pygame.quit()


def test_both_divers_must_reach_exit_to_complete_together():
    from types import SimpleNamespace

    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    game.puzzle = SimpleNamespace(completed=True, progress=(1, 1))
    x, y, width, height = game.world.exit_bounds
    game.player.x, game.player.y = x, y
    partner.x, partner.y = 20, 20
    game._check_exit()
    assert not game.level_complete
    assert "Both divers" in game.status_message

    partner.x, partner.y = x + 5, y
    game._check_exit()
    assert game.level_complete


def test_partner_interacts_with_shared_puzzle_as_partner_actor():
    from types import SimpleNamespace

    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    calls = []
    class PuzzleStub:
        progress = (0, 1)
        completed = False
        last_interaction_id = None
        last_hint = ""
        def nearest(self, actor):
            calls.append(("nearest", actor))
        def interact(self, actor):
            calls.append(("interact", actor))
            return "Partner interaction received."

    game.puzzle = PuzzleStub()
    game.partner_input.press_key("right shift")
    game._try_interact(partner, game.partner_input, False)
    assert ("interact", partner) in calls
    assert game.status_message == "Partner interaction received."


@pytest.mark.parametrize("level_number,anchor_attr", [
    (10, "LEVEL_TEN_ANCHORS"),
    (11, "GARDEN_ANCHORS"),
    (12, "CATHEDRAL_ANCHORS"),
])
def test_player_two_owns_and_releases_each_kelpscape_root_anchor(level_number, anchor_attr):
    from orca_game import level_ten, level_eleven, level_twelve
    module = {10: level_ten, 11: level_eleven, 12: level_twelve}[level_number]
    anchor = getattr(module, anchor_attr)[0]
    game = Game(level_number=level_number, coop=True)
    partner = game.partner
    assert partner is not None
    partner.x, partner.y = anchor.x - partner.width / 2, anchor.y - partner.height / 2
    original_player_position = (game.player.x, game.player.y)

    assert game.puzzle.update_anchor(partner, True)
    assert game.puzzle.anchor_owner is partner
    assert not game.puzzle.update_anchor(game.player, True)
    assert (game.player.x, game.player.y) == original_player_position
    assert game.puzzle.update_anchor(partner, False)
    assert game.puzzle.anchor_owner is None
    assert partner.kelp_anchor_id is None
    assert partner.kelp_anchor_launch_impulse


@pytest.mark.parametrize("level_number", [10, 11, 12])
def test_player_two_can_command_and_own_the_following_companion(level_number):
    game = Game(level_number=level_number, coop=True)
    partner = game.partner
    assert partner is not None
    puzzle = game.puzzle
    puzzle.companion_x, puzzle.companion_y = 900.0, 300.0
    partner.x, partner.y = 900.0 - partner.width / 2, 300.0 - partner.height / 2
    game.player.x, game.player.y = 1800.0, 100.0

    # Cycle follow -> wait -> assist -> follow while Player 2 is beside the sprite.
    for _ in range(3):
        puzzle.interact(partner)
    assert puzzle.companion_owner is partner
    assert puzzle.companion_mode == "follow"
    before_x = puzzle.companion_x
    puzzle.update_companion(0.1, game.player)
    assert puzzle.companion_x < before_x



def test_player_two_has_independent_fjord_gravity_and_arctic_frost_safety():
    fjord = Game(level_number=19, coop=True)
    fjord.puzzle.states["tide-rune"] = True
    fjord.puzzle.states["fjord-gravity-anchor"] = 1
    fjord.player.x = fjord.partner.x = 2600.0
    fjord.player.y = fjord.partner.y = 308.5
    fjord.puzzle.update_environment((fjord.player, fjord.partner), 0.05)
    assert fjord.player.vx > 0
    assert fjord.partner.vx > 0

    arctic = Game(level_number=15, coop=True)
    partner = arctic.partner
    assert partner is not None
    puzzle = arctic.puzzle
    from orca_game.level_fifteen import LEVEL_FIFTEEN_REQUIRED
    for device_id, value in LEVEL_FIFTEEN_REQUIRED:
        puzzle.states[device_id] = value

    # Player 2 accumulates frost exposure independently of Player 1.
    partner.x, partner.y = 3000 - partner.width / 2, 330 - partner.height / 2
    puzzle.update_environment((arctic.player, partner), 1.0)
    assert puzzle.frost_exposure_by_player[0] == 0
    assert puzzle.frost_exposure_by_player[1] > 0

    # The Ice Leviathan station checks the diver's own recovery state.
    arctic.player.x, arctic.player.y = 4480 - arctic.player.width / 2, 330 - arctic.player.height / 2
    partner.x, partner.y = 4480 - partner.width / 2, 330 - partner.height / 2
    puzzle.boss_station_safe_seconds_by_player[1] = puzzle.boss_station_min_safe_seconds
    arctic.partner_input.press_key("right alt")
    arctic._try_partner_sonar()
    assert puzzle.boss_window_seconds > 0


@pytest.mark.parametrize("falling_player_index", [0, 1])
def test_either_diver_takes_shared_life_penalty_and_respawns_after_void_fall(falling_player_index):
    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    falling_player = game.player if falling_player_index == 0 else partner
    other_player = partner if falling_player_index == 0 else game.player
    other_player.grounded = False
    other_position = (other_player.x, other_player.y)
    lives_before = game.lives

    falling_player.y = 700
    game._check_void_fall(falling_player)

    assert game.lives == lives_before - 1
    assert falling_player.x == game.world.start[0]
    assert falling_player.y < 700
    assert falling_player.vx == falling_player.vy == 0
    assert (other_player.x, other_player.y) == other_position
    assert falling_player.invulnerability_seconds == pytest.approx(1.1)

    # The per-diver recovery window prevents repeated life loss while respawning.
    game._check_void_fall(falling_player)
    assert game.lives == lives_before - 1



@pytest.mark.parametrize("falling_player_index", [0, 1])
def test_fallen_diver_rejoins_grounded_partner(falling_player_index):
    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    falling_player = game.player if falling_player_index == 0 else partner
    safe_player = partner if falling_player_index == 0 else game.player
    safe_player.x, safe_player.y = 720.0, 280.0
    safe_player.grounded = True

    falling_player.x, falling_player.y = 300.0, 700.0
    falling_player.vx, falling_player.vy = 90.0, 220.0
    lives_before = game.lives

    game._check_void_fall(falling_player)

    assert game.lives == lives_before - 1
    assert (falling_player.x, falling_player.y) == (safe_player.x, safe_player.y)
    assert falling_player.vx == falling_player.vy == 0.0
    assert falling_player.grounded
    assert falling_player.invulnerability_seconds == pytest.approx(1.1)

def test_partner_void_fall_uses_shared_checkpoint_recovery_when_lives_run_out():
    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    game.lives = 1
    game.checkpoint = (240.0, 300.0)
    partner.y = 700

    game._check_void_fall(partner)

    assert game.lives == 3
    assert game.deaths == 1
    assert game.player.x == game.checkpoint[0]
    assert partner.x == pytest.approx(game.checkpoint[0] + 82)



def test_partner_checkpoint_recovery_uses_one_way_platform_support():
    from dataclasses import replace

    from orca_game.models import Platform

    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    one_way = Platform(170, 300, 200, 18, True, "partner-checkpoint-shelf")
    floor = Platform(0, 480, 620, 80, False, "checkpoint-floor")
    game.world = replace(game.world, platforms=(one_way, floor))
    game.checkpoint = (100.0, 220.0)

    game._recover_at_checkpoint()

    # Player 1 is left of the shelf; Player 2's +82 px spawn is above it.
    assert game.player.x == pytest.approx(100.0)
    assert game.partner.x == pytest.approx(182.0)
    assert game.partner.y == pytest.approx(one_way.y - partner.height)
    assert partner.grounded


def test_partner_void_fall_uses_shared_supported_spawn_placement():
    from dataclasses import replace

    from orca_game.models import Platform

    game = Game(level_number=1, coop=True)
    partner = game.partner
    assert partner is not None
    one_way = Platform(50, 300, 200, 18, True, "partner-start-shelf")
    floor = Platform(0, 480, 620, 80, False, "start-floor")
    game.world = replace(
        game.world, start=(80.0, 220.0), platforms=(one_way, floor),
    )
    partner.y = 700.0

    game._check_void_fall(partner)

    assert partner.x == pytest.approx(80.0)
    assert partner.y == pytest.approx(one_way.y - partner.height)
    assert partner.grounded
    assert game.player.y < 700.0



def test_contact_call_is_edge_triggered_and_partner_hears_response():
    game = Game(level_number=2, coop=True)
    partner = game.partner
    assert partner is not None

    game.player.x, game.player.y = 500.0, 250.0
    partner.x, partner.y = 700.0, 250.0
    game.input.press_key("b")
    game._try_calls()

    assert game.puzzle.call_waves_seconds[0][2] == "contact"
    assert game.puzzle.call_waves_seconds[1][2] == "contact-response"
    assert game.puzzle.call_waves_seconds[0][-1] == pytest.approx(0.72)
    assert game.puzzle.call_waves_seconds[1][-1] == pytest.approx(0.62)
    call_events = [details for name, details in game.audio_events if name == "call"]
    assert call_events[0]["call"] == "contact"
    assert call_events[1]["call"] == "contact"
    assert call_events[1]["pitch"] == pytest.approx(0.92)

    # Holding the key does not repeat the edge-triggered call.
    wave_count = len(game.puzzle.call_waves_seconds)
    event_count = len(game.audio_events)
    game._try_calls()
    assert len(game.puzzle.call_waves_seconds) == wave_count
    assert len(game.audio_events) == event_count

    # Player 2 uses keypad subtract for contact and has an independent cooldown.
    game.partner_input.press_key("keypad subtract")
    game._try_calls(partner, game.partner_input, actor_index=1)
    assert game.puzzle.call_waves_seconds[-2][2] == "contact"
    assert game.puzzle.call_waves_seconds[-1][2] == "contact-response"
    assert game.puzzle.call_waves_seconds[-2][3] == 1
    assert game.puzzle.call_waves_seconds[-1][3] == 0
