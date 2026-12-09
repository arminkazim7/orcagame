"""Interactive seven-realm campaign atlas for the Pygame presentation layer."""
from __future__ import annotations
import pygame

WORLDS = (
    ("Coral Coast", 1, 3, (255, 181, 107), (113, 62, 75), "✿"),
    ("Sunken Ruins", 4, 6, (114, 230, 200), (20, 91, 98), "❧"),
    ("Deep Sea Trench", 7, 9, (184, 165, 255), (67, 60, 123), "❄"),
    ("Kelp Forest", 10, 12, (155, 231, 212), (36, 93, 88), "⌘"),
    ("Arctic Ice Shelf", 13, 15, (213, 241, 255), (49, 95, 134), "◉"),
    ("Hadal Depths", 16, 18, (107, 232, 223), (18, 63, 96), "✧"),
    ("Nordic Realms", 19, 21, (227, 211, 162), (98, 83, 62), "ᚱ"),
)
MAP_RECT = (0.08, 0.19, 0.84, 0.60)


def unlocked_campaign_levels(completed: set[int] | list[int] | tuple[int, ...]) -> list[int]:
    """Unlock the first stage and the stage immediately after the furthest clear."""
    valid = {level for level in completed if type(level) is int and 1 <= level <= 21}
    return list(range(1, min(21, max(valid, default=0) + 1) + 1))


def level_position(level: int, rect: pygame.Rect) -> tuple[int, int]:
    world_index = (level - 1) // 3
    stage_index = (level - 1) % 3
    x = rect.x + round(rect.width * (0.27 + stage_index * 0.22))
    y = rect.y + round(rect.height * (0.055 + world_index * 0.148))
    return x, y


def hit_test_world_map(
    pos: tuple[int, int], size: tuple[int, int],
    completed: set[int] | list[int] | tuple[int, ...],
) -> int | None:
    width, height = size
    rect = pygame.Rect(round(width * MAP_RECT[0]), round(height * MAP_RECT[1]),
                       round(width * MAP_RECT[2]), round(height * MAP_RECT[3]))
    radius = max(17, min(25, round(min(width, height) * 0.026)))
    available = set(unlocked_campaign_levels(completed))
    for level in range(1, 22):
        px, py = level_position(level, rect)
        if level in available and (pos[0] - px) ** 2 + (pos[1] - py) ** 2 <= (radius + 8) ** 2:
            return level
    return None


def draw_world_map(
    screen: pygame.Surface, completed: set[int] | list[int] | tuple[int, ...],
    selected: int = 1, *, high_contrast: bool = False, reduced_motion: bool = False,
) -> None:
    """Draw the campaign route, seven realm bands, guardian seals and stage markers."""
    width, height = screen.get_size()
    title_font = pygame.font.Font(None, max(28, min(48, round(height * 0.075))))
    font = pygame.font.Font(None, max(18, min(27, round(height * 0.038))))
    small = pygame.font.Font(None, max(14, min(19, round(height * 0.027))))
    white = (255, 255, 255) if high_contrast else (226, 249, 255)
    accent = (255, 245, 90) if high_contrast else (242, 205, 112)
    muted = (220, 230, 238) if high_contrast else (151, 199, 215)
    valid = {n for n in completed if type(n) is int and 1 <= n <= 21}
    available = set(unlocked_campaign_levels(valid))
    rect = pygame.Rect(round(width * MAP_RECT[0]), round(height * MAP_RECT[1]),
                       round(width * MAP_RECT[2]), round(height * MAP_RECT[3]))
    pygame.draw.rect(screen, (3, 35, 57), rect, border_radius=18)
    pygame.draw.rect(screen, (54, 158, 177), rect, 3, border_radius=18)
    title = title_font.render("EXPEDITION ATLAS", True, accent)
    screen.blit(title, (width // 2 - title.get_width() // 2, round(height * 0.035)))
    subtitle = small.render("THE SEVEN REALMS  ·  SELECT AN UNLOCKED DIVE", True, muted)
    screen.blit(subtitle, (width // 2 - subtitle.get_width() // 2, round(height * 0.115)))

    for level in range(3, 21, 3):
        pygame.draw.line(screen, (105, 202, 205), level_position(level, rect), level_position(level + 1, rect), 3)

    for index, (name, first, last, colour, shadow, glyph) in enumerate(WORLDS):
        y = rect.y + round(rect.height * (0.055 + index * 0.148))
        band = pygame.Rect(rect.x + 8, y - 18, rect.width - 16, 36)
        pygame.draw.rect(screen, shadow, band, border_radius=12)
        pygame.draw.line(screen, colour, (rect.x + 12, y + 18), (rect.right - 12, y + 18), 1)
        label = small.render(f"{glyph}  WORLD {index + 1}  {name.upper()}", True, colour)
        screen.blit(label, (rect.x + 15, y - 29))
        for level in range(first, last + 1):
            point = level_position(level, rect)
            if level < last:
                nxt = level_position(level + 1, rect)
                pygame.draw.line(screen, (130, 224, 214), point, nxt, 4)
            if level in valid:
                fill, edge, status = (229, 179, 65), (255, 238, 158), "CLEAR"
            elif level in available:
                fill, edge, status = (108, 205, 224), (227, 252, 255), "DIVE"
            else:
                fill, edge, status = (62, 83, 98), (112, 137, 148), "LOCK"
            radius = max(15, min(22, round(min(width, height) * 0.023)))
            pygame.draw.circle(screen, (1, 20, 35), (point[0] + 3, point[1] + 4), radius + 3)
            pygame.draw.circle(screen, fill, point, radius)
            pygame.draw.circle(screen, edge, point, radius, 3)
            number = small.render(f"{level:02d}", True, (5, 31, 45) if level in available or level in valid else white)
            screen.blit(number, (point[0] - number.get_width() // 2, point[1] - number.get_height() // 2))
            if level == selected:
                pygame.draw.circle(screen, accent, point, radius + 6, 3)
        boss = level_position(last, rect)
        seal = (rect.right - 42, boss[1])
        pygame.draw.circle(screen, shadow, seal, 17)
        guardian_open = last in available
        guardian_done = last in valid
        guardian_colour = accent if guardian_done or guardian_open else (127, 141, 148)
        pygame.draw.circle(screen, guardian_colour, seal, 14, 2)
        crown = small.render("✦" if guardian_done else "♛", True, guardian_colour if guardian_open or guardian_done else muted)
        screen.blit(crown, (seal[0] - crown.get_width() // 2, seal[1] - crown.get_height() // 2))

    legend_y = rect.bottom + 13
    legend = (("● CLEAR", (229, 179, 65)), ("● READY", (108, 205, 224)), ("● LOCKED", (112, 137, 148)), ("♛ GUARDIAN", accent))
    x = rect.x + 8
    for label, colour in legend:
        image = small.render(label, True, colour)
        screen.blit(image, (x, legend_y))
        x += image.get_width() + 18
    progress = small.render(f"{len(valid)}/21 LEVELS CLEARED", True, white)
    screen.blit(progress, (rect.right - progress.get_width() - 8, legend_y + 23))
    selected_world = WORLDS[(max(1, min(21, selected)) - 1) // 3][0]
    footer = font.render(f"LEVEL {selected:02d}  ·  {selected_world}     ENTER: DIVE     ← / →: SELECT     J: JOURNAL     ESC: MENU", True, accent)
    screen.blit(footer, (width // 2 - footer.get_width() // 2, height - footer.get_height() - 16))
