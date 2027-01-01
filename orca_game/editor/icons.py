"""Procedural palette icons; no external image assets or rasterizer required.

Requirements: OG-EDITOR-REQ-002.
"""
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
    elif tool.startswith("decoration:flora-"):
        flora_colours = {
            "fan-coral": (218, 112, 129), "sea-anemone": (178, 113, 174),
            "reef-sponge": (220, 159, 83), "temple-kelp": (135, 142, 84),
            "stone-anemone": (167, 130, 104), "ruin-sponge": (170, 125, 86),
            "abyss-vine": (72, 120, 139), "ghost-coral": (113, 151, 174),
            "void-sponge": (91, 94, 143), "giant-kelp": (53, 133, 104),
            "ribbon-grass": (69, 151, 125), "kelp-bloom": (177, 164, 83),
            "ice-algae": (92, 163, 174), "frost-kelp": (104, 161, 185),
            "snow-anemone": (155, 190, 204), "vent-tubeweed": (170, 89, 73),
            "sulfur-fan": (177, 154, 77), "thermal-moss": (108, 146, 104),
            "rune-kelp": (73, 125, 132), "aurora-reed": (92, 151, 172),
            "fjord-bloom": (148, 121, 177),
        }
        colour = flora_colours.get(tool.removeprefix("decoration:flora-"), (83, 190, 157))
    elif tool.startswith("decoration:friendly-"):
        friendly_colours = {
            "reef-seahorse": (235, 174, 105), "bubble-ray": (112, 205, 215),
            "ruin-shrimp": (225, 147, 103), "ruin-turtle": (116, 174, 126),
            "abyss-jelly": (137, 130, 205), "echo-squid": (105, 166, 188),
            "kelp-seahorse": (128, 191, 112), "leaf-ray": (115, 184, 145),
            "ice-seal": (190, 218, 231), "snow-jelly": (177, 219, 240),
            "vent-crab": (211, 125, 91), "glow-squid": (111, 183, 177),
            "rune-fox": (203, 147, 100), "aurora-ray": (117, 177, 208),
            "reef-octopus": (194, 125, 172), "ruin-seahorse": (194, 158, 102),
            "glass-eel": (93, 177, 190), "kelp-otter": (145, 117, 83),
            "ice-penguin": (55, 82, 112), "vent-shrimp": (229, 119, 89),
            "fjord-whale": (94, 139, 173),
        }
        colour = friendly_colours.get(tool.removeprefix("decoration:friendly-"), (83, 190, 157))
    elif tool.startswith("decoration:"):
        colour = (83, 190, 157)
    elif tool in {"start", "exit"}:
        colour = (110, 218, 196)
    elif tool in {"life", "checkpoint", "badge"} or tool in {
        "sea-berry", "golden-krill", "bubble-shell", "double-shot", "pearl"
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
    elif tool.startswith("decoration:flora-"):
        unit = size / 40.0
        tip = tuple(min(255, channel + 65) for channel in colour)
        stem_width = max(1, round(3 * unit))
        pygame.draw.line(surface, colour,
                         (round(20 * unit), round(35 * unit)),
                         (round(20 * unit), round(6 * unit)), stem_width)
        for x, y, w, h in ((10, 24, 11, 6), (19, 17, 12, 6), (8, 11, 10, 6)):
            leaf = pygame.Rect(round(x * unit), round(y * unit),
                               max(2, round(w * unit)), max(2, round(h * unit)))
            pygame.draw.ellipse(surface, tip, leaf)
        pygame.draw.circle(surface, tip, (round(20 * unit), round(6 * unit)),
                           max(2, round(3 * unit)))
    elif tool.startswith("decoration:friendly-"):
        pygame.draw.ellipse(surface, (13, 38, 55), pygame.Rect(5, 12, size - 10, size - 24))
        pygame.draw.ellipse(surface, colour, pygame.Rect(7, 14, size - 14, size - 28))
        pygame.draw.polygon(surface, colour, [(8, size//2), (2, size//2-8), (2, size//2+8)])
        pygame.draw.circle(surface, (248, 247, 221), (size-13, size//2-2), 3)
        pygame.draw.circle(surface, (25, 42, 55), (size-12, size//2-2), 1)
    elif tool.startswith("decoration:"):
        pygame.draw.circle(surface, colour, center, 13, 3)
        pygame.draw.line(surface, colour, (20, 7), (20, 33), 2)
    elif tool in {"checkpoint", "life", "badge", "sea-berry", "golden-krill", "bubble-shell", "double-shot"}:
        pygame.draw.circle(surface, colour, center, 13)
        glyph = {"checkpoint": "C", "life": "+", "badge": "*",
                 "sea-berry": "S", "golden-krill": "K",
                 "bubble-shell": "B", "double-shot": "2", "pearl": "P"}.get(tool, "?")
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
