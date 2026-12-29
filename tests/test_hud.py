import pygame
from types import SimpleNamespace

from orca_game.game import Game, SCORE_LIFE_THRESHOLD
from orca_game.hud import WORLD_ICON_KEYS, build_hud_chips, level_six_boss_status, score_life_meter
from orca_game.renderer import Renderer



def test_level_six_boss_status_distinguishes_locked_shielded_and_exposed_states():
    game = SimpleNamespace(
        world=SimpleNamespace(number=6),
        boss_started=True,
        puzzle=SimpleNamespace(completed=False, boss_window_seconds=0.0),
    )

    assert level_six_boss_status(game) == (
        "SANCTUARY LOCKED · RESTORE ALL 11 SYSTEMS", False, 0.0
    )

    game.puzzle.completed = True
    assert level_six_boss_status(game) == (
        "CORE SHIELDED · PRESS Q TO EXPOSE", False, 0.0
    )

    game.puzzle.boss_window_seconds = 3.75
    assert level_six_boss_status(game) == (
        "CORE EXPOSED · FIRE NOW · 3.8s", True, 3.75
    )

    game.puzzle.boss_window_seconds = 0.0
    assert level_six_boss_status(game)[0] == "CORE SHIELDED · PRESS Q TO EXPOSE"


def test_score_life_meter_progress_and_remaining_boundaries():
    expected = {
        0: (10_000, 0.0),
        4_999: (5_001, 0.4999),
        9_999: (1, 0.9999),
        10_000: (10_000, 0.0),
        25_000: (5_000, 0.5),
    }
    for score, (remaining, fraction) in expected.items():
        actual_remaining, actual_fraction = score_life_meter(score)
        assert actual_remaining == remaining
        assert actual_fraction == fraction


def test_campaign_hud_uses_source_world_glyph_and_compact_level_counter():
    game = Game(7)
    chips = build_hud_chips(game)
    assert (WORLD_ICON_KEYS[2], "L07", "Deep Sea Trench") in chips
    assert ("heart", str(game.lives), "Lives") in chips
    score_chip = next(chip for chip in chips if chip[0] == "star")
    assert score_chip[:2] == ("star", f"{game.score:,}")
    assert score_chip[2] == "SCORE: 0 · NEXT LIFE: 10,000 pts"
    assert all(len(value) < 30 for _, value, _ in chips)


def test_score_chip_remaining_text_tracks_each_milestone():
    game = Game(1)
    for score, remaining in ((0, 10_000), (4_999, 5_001), (9_999, 1), (10_000, 10_000), (25_000, 5_000)):
        game.score = score
        score_chip = next(chip for chip in build_hud_chips(game) if chip[0] == "star")
        assert score_chip[2] == f"SCORE: {score:,} · NEXT LIFE: {remaining:,} pts"


def test_score_bar_fraction_resets_after_extra_life_award():
    game = Game(1)
    game.score = SCORE_LIFE_THRESHOLD - 1
    assert score_life_meter(game.score)[1] == 0.9999
    game.add_score(1)
    assert game.score == SCORE_LIFE_THRESHOLD
    assert score_life_meter(game.score) == (SCORE_LIFE_THRESHOLD, 0.0)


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


def test_score_life_meter_is_drawn_and_resets_after_extra_life():
    pygame.init()
    renderer = Renderer(960, 540)
    screen = pygame.Surface((960, 540))
    meter_colour = (242, 193, 78)

    def meter_pixels(score):
        game = Game(1)
        game.score = score
        screen.fill((0, 0, 0))
        renderer._draw_hud(screen, game)
        return sum(
            1 for x in range(screen.get_width())
            for y in range(screen.get_height())
            if screen.get_at((x, y))[:3] == meter_colour
        )

    assert meter_pixels(0) == 0
    assert meter_pixels(SCORE_LIFE_THRESHOLD // 2) > 0
    assert meter_pixels(SCORE_LIFE_THRESHOLD - 1) > 0
    assert meter_pixels(SCORE_LIFE_THRESHOLD) == 0
    pygame.quit()


def test_pearl_score_uses_shared_extra_life_milestones():
    from types import SimpleNamespace

    from orca_game.game import Game

    game = Game(2)
    game.score = 9_500
    game.lives = 3
    game.world = SimpleNamespace(collectibles=(SimpleNamespace(
        id="test-pearl", x=game.player.x, y=game.player.y,
        kind="pearl", power_up=None,
    ),))

    game._collect_items()

    assert game.score == 10_000
    assert game.lives == 4
    assert "test-pearl" in game.collected_ids



def test_air_hud_reads_breath_system_without_mutating_puzzle_attributes():
    game = Game(13, coop=True)
    assert game.partner is not None
    assert game.breath_system is not None

    chips = build_hud_chips(game)

    assert ("air", f"{round(game.breath_system.state_for(0).air)}%", "Air") in chips
    assert (
        "air",
        f"P2 {round(game.breath_system.state_for(1).air)}%",
        "Partner air",
    ) in chips
    assert not hasattr(game.puzzle, "air")
    assert not hasattr(game.puzzle, "air_grace_remaining")
    assert not hasattr(game.puzzle, "air_damage_remaining")
    assert not hasattr(game.puzzle, "air_warning_shown")
