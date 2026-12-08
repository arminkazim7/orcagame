"""Procedural Pygame rendering for the first campaign migration slice."""

from __future__ import annotations

import math
import random

import pygame

from .config import WINDOW_HEIGHT, WINDOW_WIDTH
from .game import Game
from .enemy_sprites import EnemySpriteSheets
from .sprites import CharacterSpriteSheets
from .boss_sprites import BossSpriteSheets


def _hex_colour(value: str) -> tuple[int, int, int]:
    text = value.lstrip("#")
    return tuple(int(text[index:index + 2], 16) for index in (0, 2, 4))


class Renderer:
    def __init__(self, width: int = WINDOW_WIDTH, height: int = WINDOW_HEIGHT) -> None:
        self.width = width
        self.height = height
        self.font = pygame.font.Font(None, 25)
        self.small_font = pygame.font.Font(None, 20)
        self.character_sprites = CharacterSpriteSheets()
        self.enemy_sprites = EnemySpriteSheets()
        self.boss_sprites = BossSpriteSheets()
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
        self._draw_light_beams(screen, game)
        self._draw_collectibles(screen, game)
        self._draw_devices(screen, game)
        self._draw_projectiles(screen, game)
        self._draw_exit(screen, game)
        self._draw_enemies(screen, game)
        self._draw_boss(screen, game)
        self._draw_player(screen, game)
        self._draw_hud(screen, game)
        if game.level_complete:
            self._draw_completion(screen, game)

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
        for platform in game.active_platforms:
            x, y = camera.world_to_screen(platform.x, platform.y)
            if x + platform.width < 0 or x > self.width:
                continue
            rect = pygame.Rect(round(x), round(y), round(platform.width), round(platform.height))
            if platform.id == "upper-reef-seal":
                pygame.draw.rect(screen, (18, 54, 80), rect, border_radius=7)
                pygame.draw.rect(screen, (112, 221, 225), rect, width=3, border_radius=7)
                for offset in range(12, rect.height, 26):
                    pygame.draw.line(screen, (65, 155, 181), (rect.left + 8, rect.top + offset), (rect.right - 8, rect.top + offset), 3)
            elif platform.one_way:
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

    def _draw_light_beams(self, screen: pygame.Surface, game: Game) -> None:
        """Draw the current optical paths, including the harmful red sentinel ray."""
        for beam in getattr(game.puzzle, "beam_segments", ()):
            x1, y1 = game.camera.world_to_screen(*beam["from"])
            x2, y2 = game.camera.world_to_screen(*beam["to"])
            colour = _hex_colour(str(beam["colour"]))
            width = max(1, round(float(beam["width"])))
            # A dark outer line keeps the light readable over both pale and dark terrain.
            pygame.draw.line(
                screen, (7, 28, 43), (round(x1), round(y1)), (round(x2), round(y2)),
                width=max(3, width + 5),
            )
            pygame.draw.line(
                screen, colour, (round(x1), round(y1)), (round(x2), round(y2)),
                width=width,
            )
            if beam["harmful"]:
                for pulse in range(3):
                    offset = (game.elapsed_seconds * 95 + pulse * 34) % max(1.0, math.hypot(x2 - x1, y2 - y1))
                    ratio = offset / max(1.0, math.hypot(x2 - x1, y2 - y1))
                    pygame.draw.circle(
                        screen, (255, 242, 222),
                        (round(x1 + (x2 - x1) * ratio), round(y1 + (y2 - y1) * ratio)),
                        3,
                    )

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
            if item.id in game.collected_ids:
                continue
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
        open_gate = game.puzzle.completed and (
            not game.world.boss_id or game.bosses.defeated
        )
        fill = (20, 109, 94) if open_gate else (35, 67, 87)
        trim = (159, 245, 220) if open_gate else (116, 161, 181)
        pygame.draw.rect(screen, fill, rect, border_radius=28)
        pygame.draw.rect(screen, trim, rect, width=4, border_radius=28)
        pygame.draw.ellipse(screen, (211, 255, 234), rect.inflate(-18, -22), width=2)
        if not open_gate:
            lock = self.small_font.render("SEALED", True, (216, 233, 239))
            screen.blit(lock, (rect.centerx - lock.get_width() // 2, rect.centery - 8))

    def _draw_devices(self, screen: pygame.Surface, game: Game) -> None:
        camera = game.camera
        active_colours = {
            "outer-bud": (255, 193, 145),
            "bubble-vent": (129, 231, 218),
            "seedshot-bud": (151, 238, 195),
            "shell-organism": (249, 218, 153),
            "nursery-bud": (143, 226, 190),
            "reef-anemone": (208, 170, 255),
            "gate-bud": (255, 165, 143),
            "tide-heart": (109, 220, 232),
            "glow-heart": (255, 208, 126),
            "deep-echo-shell": (191, 176, 255),
            "root-heart": (149, 222, 160),
        }
        for device in game.puzzle.devices:
            if device.hidden and device.id not in getattr(game.puzzle, "revealed", set()):
                continue
            active = game.puzzle.states[device.id]
            if device.shootable and not game.puzzle.states["outer-bud"] and not active:
                continue
            x, y = camera.world_to_screen(device.x, device.y)
            if x < -55 or x > self.width + 55 or y < -55 or y > self.height + 55:
                continue

            if device.id == "forecourt-iron-relic":
                relic = pygame.Rect(round(x - 26), round(y - 19), 52, 38)
                pygame.draw.rect(screen, (37, 54, 65), relic.inflate(10, 8), border_radius=7)
                pygame.draw.rect(screen, (144, 163, 173), relic, border_radius=5)
                pygame.draw.rect(screen, (220, 228, 218), relic, width=2, border_radius=5)
                pygame.draw.circle(screen, (68, 96, 111), relic.center, 7)
                pygame.draw.circle(screen, (232, 220, 179), relic.center, 3)
            elif device.id == "sentinel-shield":
                shield = pygame.Rect(round(x - 32), round(y - 24), 64, 48)
                pygame.draw.rect(screen, (31, 51, 65), shield.inflate(8, 8), border_radius=5)
                pygame.draw.rect(screen, (134, 154, 165), shield, border_radius=4)
                pygame.draw.rect(screen, (224, 225, 209), shield, width=2, border_radius=4)
                pygame.draw.line(screen, (55, 80, 95), shield.midleft, shield.midright, 2)
            elif device.id in ("forecourt-mirror", "gallery-mirror", "court-mirror", "sentinel-deflector"):
                mirror = pygame.Rect(round(x - 22), round(y - 22), 44, 44)
                pygame.draw.circle(screen, (22, 53, 69), mirror.center, 25)
                pygame.draw.circle(screen, (174, 193, 194), mirror.center, 19, width=4)
                orientation = int(active) if isinstance(active, int) else 0
                angle = orientation * math.pi / 4
                dx, dy = math.cos(angle) * 15, math.sin(angle) * 15
                pygame.draw.line(
                    screen, (255, 239, 191),
                    (round(x - dx), round(y - dy)), (round(x + dx), round(y + dy)), 4,
                )
            elif device.id == "garden-shell-weight":
                shell_rect = pygame.Rect(round(x - 24), round(y - 16), 48, 32)
                pygame.draw.ellipse(screen, (14, 54, 74), shell_rect.inflate(10, 8))
                pygame.draw.ellipse(screen, (218, 191, 151), shell_rect)
                pygame.draw.arc(screen, (255, 239, 207), shell_rect.inflate(-6, -4), math.pi, math.tau, 3)
                for rib in (-12, 0, 12):
                    pygame.draw.line(screen, (142, 106, 92), (round(x + rib * 0.65), round(y - 10)), (round(x + rib), round(y + 9)), 2)
                pygame.draw.circle(screen, (255, 249, 226), (round(x), round(y - 1)), 4)
            else:
                base = active_colours.get(device.id, (153, 191, 181)) if active else (117, 165, 172)
                pygame.draw.circle(screen, (13, 57, 73), (round(x), round(y)), 26)
                pygame.draw.circle(screen, base, (round(x), round(y)), 18, width=3)
                for petal in range(5):
                    angle = petal * math.tau / 5 - math.pi / 2
                    px = round(x + math.cos(angle) * 13)
                    py = round(y + math.sin(angle) * 13)
                    pygame.draw.circle(screen, base, (px, py), 5 if active else 4)
                pygame.draw.circle(screen, (255, 242, 210), (round(x), round(y)), 5)

            if game.puzzle.nearby and game.puzzle.nearby.id == device.id:
                label = self.small_font.render(device.label, True, (243, 252, 240))
                screen.blit(label, (round(x - label.get_width() / 2), round(y - 43)))
                prompt = self.small_font.render("E  INTERACT", True, (255, 224, 168))
                screen.blit(prompt, (round(x - prompt.get_width() / 2), round(y + 29)))

    def _draw_projectiles(self, screen: pygame.Surface, game: Game) -> None:
        for projectile in game.projectiles:
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            pygame.draw.circle(
                screen, (99, 242, 231), (round(x), round(y)), round(projectile.radius + 3)
            )
            pygame.draw.circle(
                screen, (238, 255, 250), (round(x), round(y)), round(projectile.radius)
            )

        for projectile in game.walkers.projectiles:
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            colour = getattr(projectile, "colour", (255, 111, 111))
            pygame.draw.circle(
                screen, colour, (round(x), round(y)), round(projectile.radius + 2)
            )
            pygame.draw.circle(
                screen, (245, 255, 255), (round(x - 1), round(y - 1)),
                max(1, round(projectile.radius * 0.45)),
            )

        for projectile in game.bosses.projectiles:
            x, y = game.camera.world_to_screen(projectile.x, projectile.y)
            pygame.draw.circle(
                screen, projectile.colour,
                (round(x), round(y)),
                round(projectile.radius + 4),
            )
            pygame.draw.circle(
                screen, (255, 249, 235),
                (round(x - 1), round(y - 1)),
                max(2, round(projectile.radius * 0.55)),
            )

    def _draw_enemies(self, screen: pygame.Surface, game: Game) -> None:
        for enemy in game.walkers.living():
            if self.enemy_sprites.draw(screen, enemy, game.camera.x, game.camera.y):
                continue
            warning = self.small_font.render(
                f"{enemy.type.upper()} SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(
                warning,
                (round(enemy.x - game.camera.x), round(enemy.y - game.camera.y - 16)),
            )

    def _draw_boss(self, screen: pygame.Surface, game: Game) -> None:
        boss = game.bosses.boss
        if boss is None:
            return

        if not self.boss_sprites.draw(screen, boss, game.camera.x, game.camera.y):
            warning = self.small_font.render(
                f"{boss.id.upper()} SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(
                warning,
                (round(boss.x - game.camera.x), round(boss.y - game.camera.y - 22)),
            )

        bar_width = 250
        bar_height = 13
        bar_x = self.width - bar_width - 24
        bar_y = 56
        pygame.draw.rect(
            screen, (9, 34, 52),
            pygame.Rect(bar_x - 8, bar_y - 19, bar_width + 16, 49),
            border_radius=8,
        )
        label = self.small_font.render(
            f"{boss.name}  ·  PHASE {boss.phase}",
            True,
            (250, 244, 224),
        )
        screen.blit(label, (bar_x, bar_y - 16))
        pygame.draw.rect(
            screen, (52, 70, 83),
            pygame.Rect(bar_x, bar_y, bar_width, bar_height),
            border_radius=6,
        )
        ratio = max(0.0, min(1.0, boss.health / boss.max_health))
        if ratio > 0:
            pygame.draw.rect(
                screen, (232, 101, 82),
                pygame.Rect(bar_x, bar_y, round(bar_width * ratio), bar_height),
                border_radius=6,
            )
        vulnerable = (
            game.puzzle.is_boss_vulnerable()
            if hasattr(game.puzzle, "is_boss_vulnerable")
            else True
        )
        hint = "CORE EXPOSED — FIRE!" if vulnerable else "BOSS SHIELDED — PRESS Q FOR SONAR"
        hint_colour = (255, 236, 166) if vulnerable else (177, 220, 236)
        hint_surface = self.small_font.render(hint, True, hint_colour)
        screen.blit(hint_surface, (bar_x, bar_y + 19))

    def _draw_player(self, screen: pygame.Surface, game: Game) -> None:
        player = game.player
        x, y = game.camera.world_to_screen(player.x, player.y)
        if not self.character_sprites.draw(
            screen,
            player,
            screen_x=x,
            screen_y=y,
            animation_time=game.elapsed_seconds,
            shooting=game.input.is_down("shoot"),
        ):
            warning = self.small_font.render(
                f"{player.character_type.upper()} SPRITES FAILED TO LOAD",
                True,
                (255, 224, 168),
            )
            screen.blit(warning, (round(x), round(y - 18)))

    def _draw_hud(self, screen: pygame.Surface, game: Game) -> None:
        title = self.font.render("ORCA ADVENTURE  |  PYTHON PORT", True, (235, 250, 246))
        subtitle = self.small_font.render(
            f"{game.world.world_name} — Dive {game.world.number}   |   Character: {game.player.character_type.title()}",
            True,
            (225, 242, 229),
        )
        controls = self.small_font.render(
            "A/D or arrows: swim   W/Space/up: rise   S/down: dive   F/X: shoot   Q: sonar   E: interact   1-4: character   ESC: quit",
            True,
            (207, 236, 235),
        )
        solved, total = game.puzzle.progress
        status = self.small_font.render(
            f"Lives: {game.lives}   Score: {game.score}   Badges: {len(game.badges)}/21   Reef devices: {solved}/{total}",
            True,
            (255, 235, 190),
        )
        message = self.small_font.render(game.status_message, True, (226, 245, 237))
        character = self.small_font.render(
            f"{game.player.character_type.upper()}  ·  1–4 TO CHANGE",
            True,
            (180, 239, 222),
        )
        screen.blit(title, (22, 18))
        screen.blit(character, (self.width - character.get_width() - 22, 20))
        screen.blit(subtitle, (23, 45))
        screen.blit(status, (22, 70))
        screen.blit(message, (22, 94))
        screen.blit(controls, (22, self.height - 30))

    def _draw_completion(self, screen: pygame.Surface, game: Game) -> None:
        overlay = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        overlay.fill((2, 20, 34, 185))
        screen.blit(overlay, (0, 0))
        title = self.font.render(
            f"{game.world.world_name.upper()} — DIVE {game.world.number} COMPLETE",
            True,
            (239, 255, 244),
        )
        sub = self.small_font.render(
            f"{game.world.name if hasattr(game.world, 'name') else game.world.world_name} objective complete.",
            True,
            (191, 231, 221),
        )
        screen.blit(title, (self.width // 2 - title.get_width() // 2, self.height // 2 - 22))
        screen.blit(sub, (self.width // 2 - sub.get_width() // 2, self.height // 2 + 12))
