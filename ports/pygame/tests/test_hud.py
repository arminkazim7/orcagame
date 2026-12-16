import pygame

from orca_game.game import Game
from orca_game.hud import WORLD_ICON_KEYS, build_hud_chips
from orca_game.renderer import Renderer


def test_campaign_hud_uses_source_world_glyph_and_compact_level_counter():
    game = Game(7)
    chips = build_hud_chips(game)
    assert (WORLD_ICON_KEYS[2], "L07", "Deep Sea Trench") in chips
    assert ("heart", str(game.lives), "Lives") in chips
    assert ("star", f"{game.score:,}", "Score") in chips
    assert all(len(value) < 30 for _, value, _ in chips)


def test_hard_mode_and_tide_trial_have_short_hud_chips():
    hard = Game(1, difficulty="hard")
    assert ("hard", "HARD", "Difficulty") in build_hud_chips(hard)

    trial = Game(1, difficulty="hard")
    trial.is_tide_trial = True
    assert ("trial", "TRIAL", "Tide Trial") in build_hud_chips(trial)


def test_bonus_hud_uses_echo_counter_and_world_glyph():
    game = Game(bonus_stage=3)
    chips = build_hud_chips(game)
    assert ("echo", "E3", game.world.world_name) in chips


def test_compact_hud_renders_to_a_surface():
    pygame.init()
    game = Game(1)
    renderer = Renderer(960, 540)
    screen = pygame.Surface((960, 540))
    screen.fill((0, 0, 0))
    renderer._draw_hud(screen, game)
    assert screen.get_bounding_rect().width > 0
    assert screen.get_bounding_rect().height > 0
    pygame.quit()


def test_status_icons_are_drawn_as_vector_shapes():
    pygame.init()
    renderer = Renderer(960, 540)
    screen = pygame.Surface((48, 48), pygame.SRCALPHA)
    kinds = ("player", "easy", "hard", "heart", "star", "badge", "skull", "lightning", "objective", "trial", "air", "pressure", "shade", "guardian", "coral", "leaf", "snowflake", "shell", "wave", "spark", "rune", "echo")
    for kind in kinds:
        screen.fill((0, 0, 0, 0))
        renderer._draw_hud_icon(screen, kind, (24, 24), 20, (120, 230, 245))
        assert screen.get_bounding_rect().width > 0, kind
    pygame.quit()
