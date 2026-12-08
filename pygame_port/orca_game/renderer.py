"""Procedural Pygame rendering for the first migration slice."""

from __future__ import annotations

import math
import random

import pygame

from .config import (
    BACKGROUND_BOTTOM,
    BACKGROUND_TOP,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from .game import Game


class Renderer:
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT) -> None:
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 25)
        self.small_font = pygame.font.Font(None, 20)
        self.background = self._make_background()
        rng = random.Random(21)
        self.bubbles = [
            (rng.randrange(0, 3_000), rng.randrange(25, height - 20), rng.randrange(2, 6), rng.random() * math.tau)
            for _ in range(54)
        ]

    def _make_background(self) -> pygame.Surface:
        surface = pygame.Surface((self.width, self.height))
        for y in range(self.height):
            amount = y / max(1, self.height - 1)
            colour = tuple(
                round(start + (end - start) * amount)
                for start, end in zip(BACKGROUND_TOP, BACKGROUND_BOTTOM)
            )
            pygame.draw.line(surface, colour, (0, y), (self.width, y))
        return surface

    def draw(self, screen: pygame.Surface, game: Game) -> None:
        screen.blit(self.background, (0, 0))
        self._draw_bubbles(screen, game.elapsed_seconds, game.camera.x)
        self._draw_platforms(screen, game)
        self._draw_player(screen, game)
        self._draw_hud(screen, game)

    def _draw_bubbles(self, screen: pygame.Surface, elapsed: float, camera_x: float) -> None:
        for world_x, base_y, radius, phase in self.bubbles:
            screen_x = (world_x - camera_x * 0.22) % (self.width + 80) - 40
            screen_y = (base_y - elapsed * (9 + radius * 1.6) + math.sin(elapsed + phase) * 7) % (self.height + 30)
            pygame.draw.circle(
                screen,
                (112, 205, 218),
                (round(screen_x), round(screen_y)),
                radius,
                width=1,
            )

    def _draw_platforms(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        for platform in game.world.platforms:
            x, y = camera.world_to_screen(platform.x, platform.y)
            if x + platform.width < 0 or x > self.width:
                continue
            rect = pygame.Rect(round(x), round(y), round(platform.width), round(platform.height))
            if platform.one_way:
                pygame.draw.rect(screen, (24, 119, 124), rect, border_radius=8)
                pygame.draw.line(screen, (118, 225, 199), rect.topleft, rect.topright, 4)
                pygame.draw.circle(screen, (180, 236, 206), (rect.left + 18, rect.top + 8), 3)
            else:
                pygame.draw.rect(screen, (13, 69, 83), rect)
                pygame.draw.rect(screen, (37, 127, 125), (rect.x, rect.y, rect.width, 9))
                for offset in range(35, rect.width, 110):
                    pygame.draw.line(
                        screen,
                        (21, 100, 103),
                        (rect.x + offset, rect.y + 9),
                        (rect.x + offset + 24, rect.y),
                        3,
                    )

    def _draw_player(self, screen: pygame.Surface, game: Game) -> None:
        player = game.player
        x, y = game.camera.world_to_screen(player.x, player.y)
        width, height = max(1, round(player.width)), max(1, round(player.height))
        sprite = pygame.Surface((width + 20, height + 24), pygame.SRCALPHA)
        ox, oy = 10, 10

        # Tail and fins.
        pygame.draw.polygon(sprite, (12, 24, 34), [
            (ox + 5, oy + height * 0.48),
            (ox - 4, oy + height * 0.22),
            (ox + 2, oy + height * 0.52),
            (ox - 4, oy + height * 0.82),
        ])
        pygame.draw.polygon(sprite, (12, 24, 34), [
            (ox + width * 0.43, oy + height * 0.28),
            (ox + width * 0.56, oy - 2),
            (ox + width * 0.66, oy + height * 0.38),
        ])
        pygame.draw.ellipse(
            sprite,
            (12, 24, 34),
            pygame.Rect(ox, oy + height * 0.16, width, height * 0.68),
        )
        pygame.draw.ellipse(
            sprite,
            (244, 247, 244),
            pygame.Rect(ox + width * 0.28, oy + height * 0.48, width * 0.62, height * 0.32),
        )
        pygame.draw.ellipse(
            sprite,
            (246, 248, 245),
            pygame.Rect(ox + width * 0.55, oy + height * 0.29, width * 0.23, height * 0.21),
        )
        pygame.draw.circle(
            sprite,
            (5, 16, 23),
            (round(ox + width * 0.70), round(oy + height * 0.40)),
            max(2, round(height * 0.055)),
        )
        pygame.draw.polygon(sprite, (12, 24, 34), [
            (ox + width * 0.54, oy + height * 0.67),
            (ox + width * 0.71, oy + height * 0.79),
            (ox + width * 0.48, oy + height * 0.77),
        ])

        if player.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)
        screen.blit(sprite, (round(x - 10), round(y - 10)))

    def _draw_hud(self, screen: pygame.Surface, game: Game) -> None:
        title = self.font.render("ORCA ADVENTURE  |  PYTHON MIGRATION", True, (235, 250, 246))
        subtitle = self.small_font.render(game.world.name, True, (170, 223, 225))
        controls = self.small_font.render(
            "A/D or arrows: swim   W/Space/up: rise   S/down: dive   ESC: quit",
            True,
            (207, 236, 235),
        )
        screen.blit(title, (22, 18))
        screen.blit(subtitle, (23, 45))
        screen.blit(controls, (22, self.height - 30))
