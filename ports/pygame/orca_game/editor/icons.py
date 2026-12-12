"""Procedural palette icons; no external image assets or rasterizer required."""
from __future__ import annotations

import pygame

_enemy_sheets = None
_boss_sheets = None


def _sprite_icon(tool: str, size: int) -> pygame.Surface | None:
    global _enemy_sheets, _boss_sheets
    try:
        if tool.startswith("boss:"):
            from ..boss_sprites import BossSpriteSheets
            if _boss_sheets is None:
                _boss_sheets = BossSpriteSheets()
            boss_id = tool.split(":", 1)[1]
            if _boss_sheets.ready(boss_id):
                frame = _boss_sheets._frames[boss_id][0][0]
                result = pygame.Surface((size, size), pygame.SRCALPHA)
                sprite = pygame.transform.smoothscale(frame, (size-4, size-4))
                result.blit(sprite, sprite.get_rect(center=(size//2, size//2)))
                return result
        else:
            from ..enemy_sprites import ENEMY_TYPES, EnemySpriteSheets
            if tool in ENEMY_TYPES:
                if _enemy_sheets is None:
                    _enemy_sheets = EnemySpriteSheets()
                if _enemy_sheets.ready(tool):
                    frame = _enemy_sheets._frames[tool][0][0]
                    result = pygame.Surface((size, size), pygame.SRCALPHA)
                    sprite = pygame.transform.smoothscale(frame, (size-4, size-4))
                    result.blit(sprite, sprite.get_rect(center=(size//2, size//2)))
                    return result
    except (OSError, pygame.error, ValueError, KeyError):
        return None
    return None


def make_icon(tool: str, size: int = 40) -> pygame.Surface:
    if not pygame.font.get_init():
        pygame.font.init()
    sprite = _sprite_icon(tool, size)
    if sprite is not None:
        return sprite
    surface = pygame.Surface((size, size), pygame.SRCALPHA)
    if tool in {"platform", "one_way", "slope"}:
        colour = (192, 112, 91) if tool == "platform" else (242, 184, 112)
    elif tool in {"spikes", "vent"}:
        colour = (238, 92, 96)
    elif tool.startswith("boss:"):
        colour = (173, 125, 218)
    elif tool.startswith("decoration:"):
        colour = (83, 190, 157)
    elif tool in {"start", "exit"}:
        colour = (110, 218, 196)
    elif tool in {"life", "checkpoint", "badge"} or tool in {
        "sea-berry", "golden-krill", "bubble-shell", "double-shot"
    }:
        colour = (255, 202, 111)
    elif tool in {"select", "pan", "erase"}:
        colour = (130, 170, 190)
    else:
        colour = (231, 139, 125)

    center = (size // 2, size // 2)
    if tool == "platform":
        pygame.draw.rect(surface, colour, (5, 14, size - 10, 15), border_radius=3)
    elif tool == "one_way":
        pygame.draw.rect(surface, colour, (4, 17, size - 8, 6), border_radius=3)
        pygame.draw.polygon(surface, colour, [(8, 10), (14, 14), (2, 14)])
        pygame.draw.polygon(surface, colour, [(size-8, 10), (size-2, 14), (size-14, 14)])
    elif tool == "slope":
        pygame.draw.polygon(surface, colour, [(5, 30), (35, 30), (35, 9)])
    elif tool == "spikes":
        pygame.draw.polygon(surface, colour, [(4, 32), (10, 10), (16, 32), (22, 10), (28, 32), (34, 10), (37, 32)])
    elif tool == "vent":
        pygame.draw.rect(surface, colour, (7, 27, 26, 6), border_radius=3)
        for x, y, radius in ((13, 17, 3), (22, 11, 4), (29, 19, 2)):
            pygame.draw.circle(surface, colour, (x, y), radius)
    elif tool == "start":
        pygame.draw.line(surface, colour, (12, 6), (12, 34), 3)
        pygame.draw.polygon(surface, colour, [(13, 7), (33, 13), (13, 20)])
    elif tool == "exit":
        pygame.draw.rect(surface, colour, (9, 5, 22, 30), 3, border_radius=3)
        pygame.draw.circle(surface, colour, (26, 21), 2)
    elif tool.startswith("boss:"):
        pygame.draw.polygon(surface, colour, [(20, 4), (34, 13), (30, 32), (20, 37), (10, 32), (6, 13)])
        pygame.draw.circle(surface, (28, 37, 58), (15, 19), 2)
        pygame.draw.circle(surface, (28, 37, 58), (25, 19), 2)
    elif tool.startswith("decoration:"):
        pygame.draw.circle(surface, colour, center, 13, 3)
        pygame.draw.line(surface, colour, (20, 7), (20, 33), 2)
    elif tool in {"checkpoint", "life", "badge", "sea-berry", "golden-krill", "bubble-shell", "double-shot"}:
        pygame.draw.circle(surface, colour, center, 13)
        glyph = {"checkpoint": "C", "life": "+", "badge": "*",
                 "sea-berry": "S", "golden-krill": "K",
                 "bubble-shell": "B", "double-shot": "2"}.get(tool, "?")
        font = pygame.font.Font(None, max(14, size // 2))
        text = font.render(glyph, True, (38, 48, 62))
        surface.blit(text, text.get_rect(center=center))
    else:
        pygame.draw.circle(surface, colour, center, 13)
        glyph = (tool.split(":", 1)[-1] or "?")[:1].upper()
        font = pygame.font.Font(None, max(14, size // 2))
        text = font.render(glyph, True, (28, 38, 52))
        surface.blit(text, text.get_rect(center=center))
    return surface
