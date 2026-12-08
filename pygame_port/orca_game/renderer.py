"""Procedural Pygame rendering for the first campaign migration slice."""

from __future__ import annotations

import math
import random

import pygame

from .config import WINDOW_HEIGHT, WINDOW_WIDTH
from .game import Game


def _hex_colour(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    return tuple(int(text[index:index + 2], 16) for index in (0, 2, 4))


class Renderer:
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT) -> None:
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 25)
        self.small_font = pygame.font.Font(None, 20)
        self._background_key: tuple[str, str] | None = None
        self.background: pygame.Surface | None = None
        rng = random.Random(21)
        self.bubbles = [
            (rng.randrange(0, 4_800), rng.randrange(25, height - 20), rng.randrange(2, 6), rng.random() * math.tau)
            for _ in range(72)
        ]

    def _make_background(self, palette: tuple[str, str]) -> pygame.Surface:
        top, bottom = map(_hex_colour, palette)
        surface = pygame.Surface((self.width, self.height))
        for y in range(self.height):
            amount = y / max(1, self.height - 1)
            colour = tuple(
                round(start + (end - start) * amount)
                for start, end in zip(top, bottom)
            )
            pygame.draw.line(surface, colour, (0, y), (self.width, y))
        return surface

    def draw(self, screen: pygame.Surface, game: Game) -> None:
        if self._background_key != game.world.background:
            self.background = self._make_background(game.world.background)
            self._background_key = game.world.background
        assert self.background is not None
        screen.blit(self.background, (0, 0))
        self._draw_bubbles(screen, game.elapsed_seconds, game.camera.x)
        self._draw_decorations(screen, game)
        self._draw_platforms(screen, game)
        self._draw_hazards(screen, game)
        self._draw_collectibles(screen, game)
        self._draw_exit(screen, game)
        self._draw_player(screen, game)
        self._draw_hud(screen, game)

    def _draw_bubbles(self, screen: pygame.Surface, elapsed: float, camera_x: float) -> None:
        for world_x, base_y, radius, phase in self.bubbles:
            screen_x = (world_x - camera_x * 0.22) % (self.width + 80) - 40
            screen_y = (
                base_y - elapsed * (9 + radius * 1.6) + math.sin(elapsed + phase) * 7
            ) % (self.height + 30)
            pygame.draw.circle(
                screen,
                (112, 205, 218),
                (round(screen_x), round(screen_y)),
                radius,
                width=1,
            )

    def _draw_decorations(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        for decoration in game.world.decorations:
            x, y = camera.world_to_screen(decoration.x, decoration.y)
            if x < -90 or x > self.width + 90 or y < -90 or y > self.height + 90:
                continue
            scale = decoration.scale
            base_x, base_y = round(x), round(y)
            stem = (18, 83, 91)
            highlight = (240, 178, 125)
            if "bubble" in decoration.kind:
                for index in range(5):
                    radius = max(2, round((5 + index % 2 * 2) * scale))
                    pygame.draw.circle(
                        screen, (166, 233, 229),
                        (base_x + (index % 2) * 9, base_y - index * 24),
                        radius, width=1,
                    )
            elif "shell" in decoration.kind or "mosaic" in decoration.kind:
                radius = max(8, round(17 * scale))
                pygame.draw.arc(
                    screen, highlight,
                    pygame.Rect(base_x - radius, base_y - radius, radius * 2, radius * 2),
                    math.pi, math.tau, max(2, round(3 * scale)),
                )
                pygame.draw.line(screen, stem, (base_x - radius, base_y), (base_x + radius, base_y), 3)
            else:
                height = round(42 * scale)
                pygame.draw.line(screen, stem, (base_x, base_y), (base_x, base_y - height), max(3, round(5 * scale)))
                for branch in (-1, 1):
                    pygame.draw.line(
                        screen, stem,
                        (base_x, base_y - round(height * 0.42)),
                        (base_x + round(branch * 20 * scale), base_y - round(height * 0.72)),
                        max(2, round(4 * scale)),
                    )
                    pygame.draw.circle(
                        screen, highlight,
                        (base_x + round(branch * 20 * scale), base_y - round(height * 0.72)),
                        max(3, round(5 * scale)),
                    )
                pygame.draw.circle(screen, (255, 207, 142), (base_x, base_y - height), max(3, round(5 * scale)))

    def _draw_platforms(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        terrain = _hex_colour(dict(game.world.theme)["terrain"])
        trim = _hex_colour(dict(game.world.theme)["trim"])
        for platform in game.world.platforms:
            x, y = camera.world_to_screen(platform.x, platform.y)
            if x + platform.width < 0 or x > self.width:
                continue
            rect = pygame.Rect(round(x), round(y), round(platform.width), round(platform.height))
            if platform.one_way:
                pygame.draw.rect(screen, terrain, rect, border_radius=8)
                pygame.draw.line(screen, trim, rect.topleft, rect.topright, 4)
                pygame.draw.circle(screen, (255, 224, 168), (rect.left + 18, rect.top + 8), 3)
            else:
                pygame.draw.rect(screen, terrain, rect)
                pygame.draw.rect(screen, trim, (rect.x, rect.y, rect.width, 9))
                for offset in range(35, rect.width, 110):
                    pygame.draw.line(
                        screen,
                        (25, 82, 88),
                        (rect.x + offset, rect.y + 9),
                        (rect.x + offset + 24, rect.y),
                        3,
                    )

    def _draw_hazards(self, screen: pygame.Surface, game: Game) -> None:
        for hazard in game.world.hazards:
            x, y = game.camera.world_to_screen(hazard.x, hazard.y)
            if x + hazard.width < 0 or x > self.width:
                continue
            left, top = round(x), round(y)
            if hazard.kind == "spikes":
                count = max(1, round(hazard.width // 18))
                tooth_width = hazard.width / count
                for index in range(count):
                    x0 = left + round(index * tooth_width)
                    x1 = left + round((index + 1) * tooth_width)
                    pygame.draw.polygon(
                        screen, (239, 131, 117),
                        [(x0, top + round(hazard.height)), (round((x0 + x1) / 2), top), (x1, top + round(hazard.height))],
                    )
            else:
                pygame.draw.ellipse(
                    screen, (24, 97, 108),
                    pygame.Rect(left, top + round(hazard.height * 0.55), round(hazard.width), round(hazard.height * 0.45)),
                )
                for index in range(3):
                    bubble_x = left + round(hazard.width * (0.25 + 0.25 * index))
                    pygame.draw.circle(screen, (170, 239, 224), (bubble_x, top + 8 - index * 5), 4, width=1)

    def _draw_collectibles(self, screen: pygame.Surface, game: Game) -> None:
        palette = {
            "sea-berry": (255, 183, 109),
            "golden-krill": (255, 220, 111),
            "bubble-shell": (141, 225, 238),
            "life": (255, 139, 158),
            "checkpoint": (128, 232, 198),
            "badge": (255, 232, 151),
        }
        for item in game.world.collectibles:
            x, y = game.camera.world_to_screen(item.x, item.y)
            if x < -30 or x > self.width + 30 or y < -30 or y > self.height + 30:
                continue
            colour = palette.get(item.power_up or item.kind, (235, 244, 224))
            radius = 11 if item.kind == "badge" else 8
            pygame.draw.circle(screen, (10, 48, 65), (round(x), round(y)), radius + 4)
            pygame.draw.circle(screen, colour, (round(x), round(y)), radius)
            pygame.draw.circle(screen, (255, 255, 242), (round(x - 2), round(y - 2)), max(2, radius // 3))

    def _draw_exit(self, screen: pygame.Surface, game: Game) -> None:
        x, y, width, height = game.world.exit_bounds
        screen_x, screen_y = game.camera.world_to_screen(x, y)
        rect = pygame.Rect(round(screen_x), round(screen_y), round(width), round(height))
        if rect.right < 0 or rect.left > self.width:
            return
        pygame.draw.rect(screen, (15, 70, 87), rect, border_radius=28)
        pygame.draw.rect(screen, (159, 245, 220), rect, width=4, border_radius=28)
        pygame.draw.ellipse(screen, (211, 255, 234), rect.inflate(-18, -22), width=2)

    def _draw_player(self, screen: pygame.Surface, game: Game) -> None:
        player = game.player
        x, y = game.camera.world_to_screen(player.x, player.y)
        width, height = max(1, round(player.width)), max(1, round(player.height))
        sprite = pygame.Surface((width + 20, height + 24), pygame.SRCALPHA)
        ox, oy = 10, 10
        point = lambda px, py: (round(px), round(py))

        pygame.draw.polygon(sprite, (12, 24, 34), [
            point(ox + 5, oy + height * 0.48),
            point(ox - 4, oy + height * 0.22),
            point(ox + 2, oy + height * 0.52),
            point(ox - 4, oy + height * 0.82),
        ])
        pygame.draw.polygon(sprite, (12, 24, 34), [
            point(ox + width * 0.43, oy + height * 0.28),
            point(ox + width * 0.56, oy - 2),
            point(ox + width * 0.66, oy + height * 0.38),
        ])
        pygame.draw.ellipse(
            sprite, (12, 24, 34),
            pygame.Rect(ox, oy + height * 0.16, width, height * 0.68),
        )
        pygame.draw.ellipse(
            sprite, (244, 247, 244),
            pygame.Rect(ox + width * 0.28, oy + height * 0.48, width * 0.62, height * 0.32),
        )
        pygame.draw.ellipse(
            sprite, (246, 248, 245),
            pygame.Rect(ox + width * 0.55, oy + height * 0.29, width * 0.23, height * 0.21),
        )
        pygame.draw.circle(
            sprite, (5, 16, 23),
            point(ox + width * 0.70, oy + height * 0.40),
            max(2, round(height * 0.055)),
        )
        pygame.draw.polygon(sprite, (12, 24, 34), [
            point(ox + width * 0.54, oy + height * 0.67),
            point(ox + width * 0.71, oy + height * 0.79),
            point(ox + width * 0.48, oy + height * 0.77),
        ])

        if player.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, (round(x - 10), round(y - 10)))

    def _draw_hud(self, screen: pygame.Surface, game: Game) -> None:
        title = self.font.render("ORCA ADVENTURE  |  PYTHON PORT", True, (235, 250, 246))
        subtitle = self.small_font.render(
            f"{game.world.world_name} — Dive {game.world.number}",
            True,
            (225, 242, 229),
        )
        controls = self.small_font.render(
            "A/D or arrows: swim   W/Space/up: rise   S/down: dive   ESC: quit",
            True,
            (207, 236, 235),
        )
        screen.blit(title, (22, 18))
        screen.blit(subtitle, (23, 45))
        screen.blit(controls, (22, self.height - 30))
