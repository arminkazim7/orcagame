import pygame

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
