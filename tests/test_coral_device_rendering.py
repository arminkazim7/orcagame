from __future__ import annotations

import pygame

from orca_game.renderer import Renderer


def test_coral_coast_devices_render_as_reef_art_not_generic_controls():
    pygame.init()
    renderer = Renderer.__new__(Renderer)
    devices = {
        "outer-bud": (255, 218, 178),
        "bubble-vent": (207, 255, 245),
        "seedshot-bud": (216, 255, 226),
        "shell-organism": (255, 232, 177),
        "nursery-bud": (218, 255, 226),
        "reef-anemone": (239, 218, 255),
        "gate-bud": (255, 218, 177),
    }

    for device_id, highlight in devices.items():
        surface = pygame.Surface((128, 128), pygame.SRCALPHA)
        renderer._draw_coral_device(surface, (64, 64), device_id, False, 0.0)

        assert surface.get_bounding_rect().width >= 30, device_id
        assert surface.get_bounding_rect().height >= 25, device_id
        assert any(
            surface.get_at((x, y))[:3] == highlight
            for x in range(surface.get_width())
            for y in range(surface.get_height())
        ), device_id


def test_coral_device_does_not_fall_through_to_generic_device_art():
    from types import SimpleNamespace

    pygame.init()
    renderer = Renderer.__new__(Renderer)
    renderer.width = 160
    renderer.height = 120
    renderer.small_font = pygame.font.Font(None, 20)

    # Mark the centre with a distinctive pixel so a later generic gear-like
    # device pass would overwrite it and make this regression detectable.
    def draw_coral(surface, centre, *_args):
        pygame.draw.circle(surface, (1, 2, 3), centre, 3)

    renderer._draw_coral_device = draw_coral
    device = SimpleNamespace(
        id="outer-bud", x=80, y=60, hidden=False, shootable=False, label="Outer coral bud"
    )
    puzzle = SimpleNamespace(
        devices=[device],
        states={"outer-bud": False},
        nearby=None,
    )
    camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
    game = SimpleNamespace(
        camera=camera,
        puzzle=puzzle,
        elapsed_seconds=0.0,
    )
    surface = pygame.Surface((160, 120), pygame.SRCALPHA)

    renderer._draw_devices(surface, game)

    assert surface.get_at((80, 60))[:3] == (1, 2, 3)


def test_level_two_anemones_render_as_organic_art():
    pygame.init()
    renderer = Renderer.__new__(Renderer)
    devices = {
        "blue-anemone": (207, 245, 255),
        "crosscurrent-anemone": (207, 255, 226),
        "hollow-anemone": (239, 218, 255),
    }

    for device_id, highlight in devices.items():
        surface = pygame.Surface((128, 128), pygame.SRCALPHA)
        renderer._draw_coral_device(surface, (64, 64), device_id, False, 0.0)

        assert surface.get_bounding_rect().width >= 30, device_id
        assert surface.get_bounding_rect().height >= 25, device_id
        assert any(
            surface.get_at((x, y))[:3] == highlight
            for x in range(surface.get_width())
            for y in range(surface.get_height())
        ), device_id


def test_level_two_anemones_do_not_fall_through_to_generic_device_art():
    from types import SimpleNamespace

    pygame.init()
    renderer = Renderer.__new__(Renderer)
    renderer.width = 160
    renderer.height = 120
    renderer.small_font = pygame.font.Font(None, 20)

    def draw_anemone(surface, centre, *_args):
        pygame.draw.circle(surface, (1, 2, 3), centre, 3)

    renderer._draw_coral_device = draw_anemone
    device = SimpleNamespace(
        id="blue-anemone", x=80, y=60, hidden=False, shootable=False, label="Blue basin anemone"
    )
    puzzle = SimpleNamespace(
        devices=[device],
        states={"blue-anemone": False},
        nearby=None,
    )
    camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
    game = SimpleNamespace(camera=camera, puzzle=puzzle, elapsed_seconds=0.0)
    surface = pygame.Surface((160, 120), pygame.SRCALPHA)

    renderer._draw_devices(surface, game)

    assert surface.get_at((80, 60))[:3] == (1, 2, 3)


def test_level_three_reef_hearts_and_echo_shell_render_as_organic_art():
    pygame.init()
    renderer = Renderer.__new__(Renderer)
    devices = {
        "tide-heart": (173, 246, 245),
        "glow-heart": (255, 232, 157),
        "deep-echo-shell": (222, 211, 255),
        "root-heart": (204, 255, 190),
    }

    for device_id, highlight in devices.items():
        surface = pygame.Surface((128, 128), pygame.SRCALPHA)
        renderer._draw_coral_device(surface, (64, 64), device_id, False, 0.0)

        assert surface.get_bounding_rect().width >= 30, device_id
        assert surface.get_bounding_rect().height >= 25, device_id
        assert any(
            surface.get_at((x, y))[:3] == highlight
            for x in range(surface.get_width())
            for y in range(surface.get_height())
        ), device_id


def test_level_three_reef_devices_do_not_fall_through_to_generic_device_art():
    from types import SimpleNamespace

    pygame.init()
    renderer = Renderer.__new__(Renderer)
    renderer.width = 160
    renderer.height = 120
    renderer.small_font = pygame.font.Font(None, 20)

    for device_id in ("tide-heart", "glow-heart", "deep-echo-shell", "root-heart"):
        def draw_reef(surface, centre, *_args):
            pygame.draw.circle(surface, (1, 2, 3), centre, 3)

        renderer._draw_coral_device = draw_reef
        device = SimpleNamespace(
            id=device_id, x=80, y=60, hidden=False, shootable=False, label=device_id
        )
        puzzle = SimpleNamespace(
            devices=[device], states={device_id: False}, nearby=None, revealed=set()
        )
        camera = SimpleNamespace(world_to_screen=lambda x, y: (x, y))
        game = SimpleNamespace(camera=camera, puzzle=puzzle, elapsed_seconds=0.0)
        surface = pygame.Surface((160, 120), pygame.SRCALPHA)

        renderer._draw_devices(surface, game)

        assert surface.get_at((80, 60))[:3] == (1, 2, 3), device_id
