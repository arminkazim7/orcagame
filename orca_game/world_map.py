"""Illustrated, interactive seven-realm campaign atlas for the Pygame UI.

Requirements: OG-WORLD-MAP-001.
"""
from __future__ import annotations

import math
import pygame

from .campaign import CAMPAIGN_LEVEL_COUNT, CAMPAIGN_WORLDS, campaign_world_index
from .config import ATLAS_MAX_NODE_RADIUS

_WORLD_VISUALS = (
    ((255, 181, 107), (113, 62, 75), "✿"),
    ((114, 230, 200), (20, 91, 98), "❧"),
    ((184, 165, 255), (67, 60, 123), "❄"),
    ((155, 231, 212), (36, 93, 88), "⌘"),
    ((213, 241, 255), (49, 95, 134), "◉"),
    ((107, 232, 223), (18, 63, 96), "✧"),
    ((227, 211, 162), (98, 83, 62), "ᚱ"),
)
WORLDS = tuple(
    (name, first, last, accent, shadow, glyph)
    for (_world_id, name, first, last), (accent, shadow, glyph)
    in zip(CAMPAIGN_WORLDS, _WORLD_VISUALS)
)
MAP_RECT = (0.055, 0.19, 0.89, 0.60)
def unlocked_campaign_levels(
    completed: set[int] | list[int] | tuple[int, ...], *, all_unlocked: bool = False,
) -> list[int]:
    """Return available stages without treating cheat access as completed clears."""
    if all_unlocked:
        return list(range(1, CAMPAIGN_LEVEL_COUNT + 1))
    valid = {level for level in completed if type(level) is int and 1 <= level <= CAMPAIGN_LEVEL_COUNT}
    return list(range(1, min(CAMPAIGN_LEVEL_COUNT, max(valid, default=0) + 1) + 1))


def _map_rect(size: tuple[int, int]) -> pygame.Rect:
    width, height = size
    return pygame.Rect(round(width * MAP_RECT[0]), round(height * MAP_RECT[1]),
                       round(width * MAP_RECT[2]), round(height * MAP_RECT[3]))


def level_position(level: int, rect: pygame.Rect) -> tuple[int, int]:
    world_index = campaign_world_index(level)
    _world_id, _name, first, last = CAMPAIGN_WORLDS[world_index]
    stage_index = level - first
    stage_span = max(1, last - first)
    world_span = max(1, len(CAMPAIGN_WORLDS) - 1)
    x = rect.x + round(rect.width * (0.285 + stage_index / stage_span * 0.44))
    y = rect.y + round(rect.height * (0.075 + world_index / world_span * 0.834))
    return x, y


def hit_test_world_map(
    pos: tuple[int, int], size: tuple[int, int],
    completed: set[int] | list[int] | tuple[int, ...], *, all_unlocked: bool = False,
) -> int | None:
    """Return the nearest hit node, including locked nodes for caller feedback.

    The progress arguments remain in the call contract but do not filter hits;
    Presentation must separately authorize selection with unlocked_campaign_levels.
    """
    _radius, hit_radius, positions = node_metrics(size)
    candidates = []
    for level, (px, py) in enumerate(positions, start=1):
        distance_squared = (pos[0] - px) ** 2 + (pos[1] - py) ** 2
        if distance_squared <= hit_radius ** 2:
            candidates.append((distance_squared, level))
    return min(candidates)[1] if candidates else None


def _mix(a: tuple[int, int, int], b: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(round(x + (y - x) * amount) for x, y in zip(a, b))


def _text(surface: pygame.Surface, font: pygame.font.Font, value: str,
          colour: tuple[int, int, int], centre: tuple[int, int]) -> None:
    image = font.render(value, True, colour)
    surface.blit(image, image.get_rect(center=centre))


def _dashed_line(surface: pygame.Surface, colour: tuple[int, int, int],
                 start: tuple[int, int], end: tuple[int, int], width: int = 2,
                 dash: int = 7, gap: int = 6) -> None:
    dx, dy = end[0] - start[0], end[1] - start[1]
    distance = math.hypot(dx, dy)
    if distance <= 0:
        return
    ux, uy = dx / distance, dy / distance
    offset = 0.0
    while offset < distance:
        finish = min(distance, offset + dash)
        pygame.draw.line(surface, colour,
                         (round(start[0] + ux * offset), round(start[1] + uy * offset)),
                         (round(start[0] + ux * finish), round(start[1] + uy * finish)), width)
        offset += dash + gap


_MAP_CACHE_KEY: tuple | None = None
_MAP_CACHE_SURFACE: pygame.Surface | None = None


def node_metrics(size: tuple[int, int]) -> tuple[int, int, tuple[tuple[int, int], ...]]:
    """Return shared marker radius, hit radius and positions for a rendered size."""
    rect = _map_rect(size)
    radius = max(13, min(ATLAS_MAX_NODE_RADIUS, round(min(size) * 0.024)))
    hit_radius = max(18, min(27, round(min(size) * 0.031))) + 9
    positions = tuple(level_position(level, rect) for level in range(1, CAMPAIGN_LEVEL_COUNT + 1))
    return radius, hit_radius, positions


def atlas_font_sizes(height: int, *, large_text: bool = False) -> tuple[int, int, int, int, int]:
    """Return title, heading, body, small and micro sizes with accessible minimums."""
    scale = 1.35 if large_text else 1.0
    return (
        max(28, min(46, round(height * 0.073 * scale))),
        max(17, min(25, round(height * 0.038 * scale))),
        max(15, min(20, round(height * 0.029 * scale))),
        max(14, min(18, round(height * 0.026 * scale))),
        max(12, min(15, round(height * 0.022 * scale))),
    )


def draw_world_map(
    screen: pygame.Surface, completed: set[int] | list[int] | tuple[int, ...],
    selected: int = 1, *, high_contrast: bool = False, large_text: bool = False,
    orcalord_unlocked: bool = False, all_unlocked: bool = False,
    easy_completed: set[int] | list[int] | tuple[int, ...] = (),
    hard_completed: set[int] | list[int] | tuple[int, ...] = (),
    explorer_completed: set[int] | list[int] | tuple[int, ...] = (),
) -> None:
    """Blit cached atlas layers and draw only the changing selection marker."""
    global _MAP_CACHE_KEY, _MAP_CACHE_SURFACE
    width, height = screen.get_size()
    if width < 1 or height < 1:
        return
    selected = max(1, min(CAMPAIGN_LEVEL_COUNT, int(selected)))
    completed_key = tuple(sorted(n for n in completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT))
    easy_key = tuple(sorted(n for n in easy_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT))
    hard_key = tuple(sorted(n for n in hard_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT))
    explorer_key = tuple(sorted(n for n in explorer_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT))
    key = (screen.get_size(), screen.get_bitsize(), screen.get_masks(), screen.get_flags(), high_contrast,
           completed_key, easy_key, hard_key, explorer_key, large_text,
           orcalord_unlocked, all_unlocked)
    if key != _MAP_CACHE_KEY or _MAP_CACHE_SURFACE is None:
        cached = screen.copy()
        _render_world_map(
            cached, completed_key, 0, high_contrast=high_contrast, large_text=large_text,
            orcalord_unlocked=orcalord_unlocked, all_unlocked=all_unlocked,
            easy_completed=easy_key, hard_completed=hard_key,
            explorer_completed=explorer_key,
        )
        _MAP_CACHE_KEY = key
        _MAP_CACHE_SURFACE = cached
    screen.blit(_MAP_CACHE_SURFACE, (0, 0))
    # The footer's selected-level label changes independently of the atlas art.
    footer_top = max(0, height - 48)
    for y in range(footer_top, height):
        amount = y / max(1, height - 1)
        colour = _mix((9, 69, 84), (2, 18, 36), amount)
        pygame.draw.line(screen, colour, (0, y), (width, y))
    selected_world = WORLDS[campaign_world_index(selected)][0]
    _title_size, heading_size, _body_size, tiny_size, _micro_size = atlas_font_sizes(
        height, large_text=large_text,
    )
    footer_font = pygame.font.Font(None, heading_size)
    footer = footer_font.render(
        f"LEVEL {selected:02d}  ·  {selected_world}     ENTER: DIVE     ← / →: SELECT     J: JOURNAL     U: CUSTOMS     ESC: MENU",
        True, (255, 239, 157) if high_contrast else (242, 205, 112),
    )
    footer_rect = footer.get_rect(center=(width // 2, height - max(16, round(height * 0.035))))
    if footer_rect.width > width - 16:
        footer_font = pygame.font.Font(None, tiny_size)
        footer = footer_font.render(
            f"LEVEL {selected:02d} · {selected_world}   ENTER DIVE   ← / → SELECT   J JOURNAL   U CUSTOMS   ESC MENU",
            True, (255, 239, 157) if high_contrast else (242, 205, 112),
        )
        footer_rect = footer.get_rect(center=(width // 2, height - 14))
    screen.blit(footer, footer_rect)
    radius, _hit_radius, positions = node_metrics((width, height))
    point = positions[selected - 1]
    gold = (255, 239, 157) if high_contrast else (242, 205, 112)
    pygame.draw.circle(screen, (255, 255, 255), point, radius + 7, 2 if high_contrast else 1)
    pygame.draw.circle(screen, gold, point, radius + 5, 3 if high_contrast else 2)
    pygame.draw.circle(screen, gold, (point[0], point[1] - radius - 9), 4 if high_contrast else 3)


def _render_world_map(
    screen: pygame.Surface, completed: set[int] | list[int] | tuple[int, ...],
    selected: int = 0, *, high_contrast: bool = False, large_text: bool = False,
    orcalord_unlocked: bool = False, all_unlocked: bool = False,
    easy_completed: set[int] | list[int] | tuple[int, ...] = (),
    hard_completed: set[int] | list[int] | tuple[int, ...] = (),
    explorer_completed: set[int] | list[int] | tuple[int, ...] = (),
) -> None:
    """Render the static atlas layers for the current completion/accessibility state."""
    width, height = screen.get_size()
    if width < 1 or height < 1:
        return
    selected = max(1, min(CAMPAIGN_LEVEL_COUNT, int(selected)))
    valid = {n for n in completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT}
    easy_valid = {n for n in easy_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT}
    hard_valid = {n for n in hard_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT}
    explorer_valid = {n for n in explorer_completed if type(n) is int and 1 <= n <= CAMPAIGN_LEVEL_COUNT}
    available = set(unlocked_campaign_levels(valid, all_unlocked=all_unlocked))
    rect = _map_rect((width, height))
    scale = min(width, height)
    title_size, heading_size, body_size, tiny_size, micro_size = atlas_font_sizes(
        height, large_text=large_text,
    )
    title_font = pygame.font.Font(None, title_size)
    heading_font = pygame.font.Font(None, heading_size)
    body_font = pygame.font.Font(None, body_size)
    tiny_font = pygame.font.Font(None, tiny_size)
    micro_font = pygame.font.Font(None, micro_size)

    ink = (235, 250, 250) if high_contrast else (216, 241, 245)
    muted = (205, 225, 232) if high_contrast else (139, 190, 204)
    gold = (255, 239, 157) if high_contrast else (242, 205, 112)
    panel = (3, 29, 49)
    panel_edge = (114, 211, 215) if high_contrast else (48, 132, 151)

    # Deep-water canvas and a restrained title treatment.
    screen.fill((2, 20, 38))
    for y in range(height):
        t = y / max(1, height - 1)
        colour = _mix((9, 69, 84), (2, 18, 36), t)
        pygame.draw.line(screen, colour, (0, y), (width, y))
    _text(screen, title_font, "EXPEDITION ATLAS", gold, (width // 2, round(height * 0.055)))
    _text(screen, tiny_font, "THE SEVEN REALMS  ·  FIELD CHART 07",
          muted, (width // 2, round(height * 0.125)))
    if orcalord_unlocked:
        _text(screen, micro_font, "ORCALORD ACCESS UNLOCKED", gold,
              (width // 2, round(height * 0.165)))

    # Floating specks and faint depth contour rings; fixed positions keep the screen calm.
    for i in range(38):
        x = (i * 193 + 37) % width
        y = (i * 109 + 19) % height
        radius = 1 if i % 4 else 2
        pygame.draw.circle(screen, (48, 121, 139), (x, y), radius)
    for cx, cy, rx, ry in ((0.15, 0.44, 0.12, 0.18), (0.83, 0.68, 0.10, 0.16),
                           (0.55, 0.30, 0.08, 0.11)):
        bounds = pygame.Rect(round(width * (cx-rx)), round(height * (cy-ry)),
                             round(width * rx * 2), round(height * ry * 2))
        pygame.draw.ellipse(screen, (24, 91, 107), bounds, 1)

    # Main chart plate with inset frame.
    pygame.draw.rect(screen, (1, 13, 27), rect.inflate(10, 10), border_radius=18)
    pygame.draw.rect(screen, panel, rect, border_radius=15)
    pygame.draw.rect(screen, panel_edge, rect, 3 if high_contrast else 2, border_radius=15)
    inner = rect.inflate(-8, -8)
    pygame.draw.rect(screen, (7, 44, 62), inner, 1, border_radius=12)

    # Fine chart grid and realm bands.
    grid = (19, 75, 91) if not high_contrast else (53, 105, 117)
    step = max(24, round(scale * 0.055))
    grid_width = 2 if high_contrast else 1
    for x in range(rect.left + 12, rect.right - 8, step):
        pygame.draw.line(screen, grid, (x, rect.top + 5), (x, rect.bottom - 5), grid_width)
    for y in range(rect.top + 8, rect.bottom - 5, step):
        pygame.draw.line(screen, grid, (rect.left + 5, y), (rect.right - 5, y), grid_width)

    points = [level_position(level, rect) for level in range(1, CAMPAIGN_LEVEL_COUNT + 1)]
    for index, (name, first, last, accent, shadow, glyph) in enumerate(WORLDS):
        y = points[first - 1][1]
        next_y = points[last - 1][1]
        row_top = max(rect.top + 5, y - round(rect.height * 0.061))
        row_bottom = min(rect.bottom - 5, next_y + round(rect.height * 0.061))
        band = pygame.Rect(rect.left + 7, row_top, rect.width - 14, row_bottom - row_top)
        band_colour = _mix(panel, shadow, 0.34)
        pygame.draw.rect(screen, band_colour, band, border_radius=12)
        pygame.draw.rect(screen, _mix(shadow, accent, 0.55), band, 2 if high_contrast else 1, border_radius=12)
        # A soft accent rail visually separates the seven regions.
        pygame.draw.line(screen, accent, (band.left + 5, band.top + 5),
                         (band.left + 5, band.bottom - 5), 4 if high_contrast else 3)
        tag = pygame.Rect(band.left + 12, band.top + 4, max(112, round(rect.width * 0.18)),
                          max(24, round(rect.height * 0.052)))
        pygame.draw.rect(screen, (2, 28, 45), tag, border_radius=6)
        pygame.draw.rect(screen, _mix(shadow, accent, 0.55), tag, 1, border_radius=6)
        _text(screen, micro_font, f"{glyph}  WORLD 0{index + 1}", accent,
              (tag.centerx, tag.centery - 5))
        _text(screen, tiny_font, name.upper(), ink, (tag.centerx, tag.centery + 6))

    # Route underlay and luminous segmented current, joining every campaign level.
    for first, second in zip(points, points[1:]):
        pygame.draw.line(screen, (1, 15, 28), first, second, max(7, round(scale * 0.010)))
        _dashed_line(screen, (75, 174, 174), first, second,
                     max(2, round(scale * 0.003)), max(5, round(scale * 0.009)),
                     max(4, round(scale * 0.008)))

    # Realm markers and the guardian seal at each world's end.
    node_radius, _hit_radius, _positions = node_metrics((width, height))
    for index, (name, first, last, accent, shadow, glyph) in enumerate(WORLDS):
        for level in range(first, last + 1):
            point = points[level - 1]
            is_clear = level in valid
            is_ready = level in available and not is_clear
            if level in hard_valid:
                fill, edge, status = (255, 196, 48), (255, 246, 190), "HARD"
            elif level in easy_valid:
                fill, edge, status = (218, 164, 60), (255, 239, 165), "EASY"
            elif level in explorer_valid:
                fill, edge, status = (54, 166, 104), (167, 255, 195), "EXPLORE"
            elif is_clear:
                fill, edge, status = (218, 164, 60), (255, 239, 165), "CLEAR"
            elif is_ready:
                fill, edge, status = (106, 199, 215), (224, 252, 255), "DIVE"
            else:
                fill, edge, status = (49, 76, 91), (104, 139, 151), "LOCK"
            if level in hard_valid:
                # A warm outer halo and twin glints make Hard clears read as a
                # special metallic-gold achievement, not merely another yellow node.
                pygame.draw.circle(screen, (255, 218, 91), point, node_radius + 7, 2)
                pygame.draw.circle(screen, (255, 241, 174), point, node_radius + 4, 1)
            pygame.draw.circle(screen, (0, 13, 26), (point[0] + 3, point[1] + 4), node_radius + 4)
            pygame.draw.circle(screen, shadow, point, node_radius + 3)
            pygame.draw.circle(screen, fill, point, node_radius)
            pygame.draw.circle(screen, edge, point, 2)
            pygame.draw.circle(screen, edge, point, node_radius, 3 if high_contrast else 2)
            if level in hard_valid:
                pygame.draw.circle(screen, (255, 255, 220), (point[0] - node_radius // 2, point[1] - node_radius // 2), 3)
                pygame.draw.circle(screen, (255, 255, 220), (point[0] + node_radius // 2, point[1] + node_radius // 2), 2)
            _text(screen, body_font, f"{level:02d}",
                  (8, 33, 46) if is_clear or is_ready else (214, 230, 235), point)
            # Tiny status tab below each marker keeps state readable without clutter.
            status_colour = (255, 239, 157) if level in hard_valid else (255, 221, 110) if level in easy_valid else (139, 235, 171) if level in explorer_valid else (155, 231, 239) if is_ready else muted
            _text(screen, micro_font, status, status_colour,
                  (point[0], point[1] + node_radius + 9))

        boss_point = points[last - 1]
        seal = (rect.right - max(28, round(rect.width * 0.045)), boss_point[1])
        guardian_open = last in available
        guardian_done = last in valid
        guardian_colour = gold if guardian_done or guardian_open else (104, 126, 137)
        # Draw the seal as geometry rather than a font glyph: this remains legible
        # on platforms whose bundled UI font lacks chess/sparkle characters.
        sx, sy = seal
        shield = ((sx, sy - 14), (sx + 12, sy - 8), (sx + 10, sy + 5),
                  (sx, sy + 14), (sx - 10, sy + 5), (sx - 12, sy - 8))
        shadow_shield = tuple((px + 2, py + 3) for px, py in shield)
        pygame.draw.polygon(screen, (1, 16, 28), shadow_shield)
        pygame.draw.polygon(screen, shadow, shield)
        pygame.draw.polygon(screen, guardian_colour, shield, 2)
        if guardian_done:
            # Broken seal: a bright four-point star.
            pygame.draw.line(screen, guardian_colour, (sx, sy - 7), (sx, sy + 7), 2)
            pygame.draw.line(screen, guardian_colour, (sx - 7, sy), (sx + 7, sy), 2)
            pygame.draw.line(screen, guardian_colour, (sx - 5, sy - 5), (sx + 5, sy + 5), 1)
            pygame.draw.line(screen, guardian_colour, (sx + 5, sy - 5), (sx - 5, sy + 5), 1)
        else:
            # Closed seal: a centered vertical crest with two shoulders.
            pygame.draw.lines(screen, guardian_colour, False,
                              ((sx - 6, sy - 3), (sx, sy - 8), (sx + 6, sy - 3)), 2)
            pygame.draw.line(screen, guardian_colour, (sx, sy - 5), (sx, sy + 7), 2)
        _text(screen, micro_font, "FALLEN" if guardian_done else "AWAKENED" if guardian_open else "GUARDIAN",
              guardian_colour, (seal[0], seal[1] + 22))

    # Compact progress strip below the chart.
    cleared = len(valid)
    bar = pygame.Rect(rect.left + 8, rect.bottom + 12, round(rect.width * 0.42), 6)
    progress_width = round(bar.width * cleared / CAMPAIGN_LEVEL_COUNT)
    pygame.draw.rect(screen, (15, 54, 68), bar, border_radius=3)
    if progress_width:
        pygame.draw.rect(screen, (72, 196, 184), pygame.Rect(bar.x, bar.y, min(bar.width, progress_width), bar.height),
                         border_radius=3)
    _text(screen, tiny_font, f"{cleared:02d} / {CAMPAIGN_LEVEL_COUNT} LEVELS CLEARED", ink,
          (bar.right + 76, bar.centery))

    legend_y = rect.bottom + max(20, round(height * 0.047))
    legend_items = (("● EXPLORER", (105, 218, 145)), ("● EASY", (255, 221, 110)),
                    ("● HARD", (255, 239, 157)), ("● READY", (132, 219, 231)),
                    ("● LOCKED", muted))
    total_legend_width = sum(tiny_font.size(label)[0] + 18 for label, _ in legend_items)
    x = max(8, (width - total_legend_width) // 2)
    for label, colour in legend_items:
        image = tiny_font.render(label, True, colour)
        screen.blit(image, (x, legend_y))
        x += image.get_width() + 18

    selected_world = WORLDS[campaign_world_index(selected)][0]
    footer = heading_font.render(
        f"LEVEL {selected:02d}  ·  {selected_world}     ENTER: DIVE     ← / →: SELECT     J: JOURNAL     U: CUSTOMS     ESC: MENU",
        True, gold)
    footer_rect = footer.get_rect(center=(width // 2, height - max(16, round(height * 0.035))))
    if footer_rect.width > width - 16:
        footer = tiny_font.render(
            f"LEVEL {selected:02d} · {selected_world}   ENTER DIVE   ← / → SELECT   J JOURNAL   U CUSTOMS   ESC MENU",
            True, gold)
        footer_rect = footer.get_rect(center=(width // 2, height - 14))
    screen.blit(footer, footer_rect)
