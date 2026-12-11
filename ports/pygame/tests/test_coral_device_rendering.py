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
        assert surface.get_at((64, 64)) != (0, 0, 0, 0), device_id
        assert any(
            surface.get_at((x, y))[:3] == highlight
            for x in range(surface.get_width())
            for y in range(surface.get_height())
        ), device_id
