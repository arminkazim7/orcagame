"""First campaign enemy encounter translated from src/enemies/entities.js.

This slice implements the Level 1 walker only. Other enemy species are deliberately
not spawned until their individual movement/attack state machines are migrated.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from collections.abc import Iterable

from .models import Platform, Player
from .world import CampaignLevel


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


@dataclass(slots=True)
class Walker:
    id: int
    x: float
    y: float
    patrol_min: float
    patrol_max: float
    speed: float = 55.0
    direction: int = 1
    width: float = 26.0
    height: float = 24.0
    hp: int = 2
    vx: float = 0.0
    vy: float = 0.0
    elapsed: float = 0.0
    hit_flash: float = 0.0
    touch_cooldown: float = 0.0
    dead: bool = False
    palette: tuple[int, int, int] = (122, 79, 208)


class WalkerSystem:
    """Spawn, update and damage the four source-authored Level 1 reef crawlers."""

    CONTACT_GRACE_SECONDS = 0.6
    WALKER_SPEED = {"easy": 55.0, "hard": 80.0}
    BASE_ENEMY_COUNT = 4

    def __init__(
        self,
        level: CampaignLevel,
        *,
        difficulty: str = "easy",
        rng: random.Random | None = None,
    ) -> None:
        if difficulty not in self.WALKER_SPEED:
            raise ValueError(f"Unknown difficulty: {difficulty}")
        self.level = level
        self.difficulty = difficulty
        self.rng = rng or random.Random(7)
        self.enemies: list[Walker] = []
        self._spawn_level_walkers()

    def _spawn_level_walkers(self) -> None:
        base_count = self.BASE_ENEMY_COUNT + self.level.number // 3
        count = round(base_count * (1.0 if self.difficulty == "easy" else 1.5))
        if self.difficulty == "hard":
            count = max(count, base_count + 1)

        points = self.level.enemy_spawn_points
        if not self.level.platforms:
            return

        for index in range(count):
            point = points[index % len(points)] if points else None
            platform = (
                self.level.platforms[point.platform_index]
                if point and 0 <= point.platform_index < len(self.level.platforms)
                else self.level.platforms[index % len(self.level.platforms)]
            )
            margin = 20.0
            span_width = max(platform.width - margin * 2, 10.0)
            section_visit = index // len(points) if points else 0
            spread = (section_visit * 43) % max(1.0, span_width - 30.0) if section_visit else 0.0
            x = (
                max(platform.x + margin, min(platform.x + platform.width - margin - 30, point.x + spread))
                if point
                else platform.x + margin + self.rng.random() * span_width
            )
            y = point.y if point else platform.y - 28
            direction = -1 if self.rng.random() < 0.5 else 1
            self.enemies.append(
                Walker(
                    id=index + 1,
                    x=x,
                    y=y,
                    patrol_min=platform.x,
                    patrol_max=platform.x + platform.width - 26,
                    speed=self.WALKER_SPEED[self.difficulty],
                    direction=direction,
                    elapsed=self.rng.random() * math.tau,
                )
            )

    def update(
        self,
        delta_time: float,
        player: Player,
        platforms: Iterable[Platform],
        *,
        gravity: float = 1550.0,
    ) -> list[tuple[str, Walker]]:
        """Advance walkers and return contact/stomp events for the owning Game."""
        dt = max(0.0, min(float(delta_time), 1 / 30))
        surfaces = tuple(platforms)
        events: list[tuple[str, Walker]] = []

        for enemy in self.enemies:
            if enemy.dead:
                continue

            enemy.elapsed += dt
            enemy.hit_flash = max(0.0, enemy.hit_flash - dt)
            enemy.touch_cooldown = max(0.0, enemy.touch_cooldown - dt)

            previous_bottom = enemy.y + enemy.height
            enemy.vy += gravity * dt
            enemy.y += enemy.vy * dt

            # Source walkers use gravity and land on the first platform crossed from above.
            for surface in surfaces:
                horizontal_overlap = (
                    enemy.x + enemy.width > surface.x
                    and enemy.x < surface.x + surface.width
                )
                crossed_top = (
                    enemy.vy >= 0
                    and enemy.y + enemy.height >= surface.y
                    and previous_bottom <= surface.y + 4
                )
                if horizontal_overlap and crossed_top:
                    enemy.y = surface.y - enemy.height
                    enemy.vy = 0.0
                    if enemy.x <= enemy.patrol_min:
                        enemy.x = enemy.patrol_min
                        enemy.direction = 1
                    if enemy.x + enemy.width >= enemy.patrol_max:
                        enemy.x = enemy.patrol_max - enemy.width
                        enemy.direction = -1
                    break

            enemy.x += enemy.direction * enemy.speed * dt

            if enemy.touch_cooldown > 0 or player.invulnerability_seconds > 0:
                continue
            if not _overlaps(
                enemy.x, enemy.y, enemy.width, enemy.height,
                player.x, player.y, player.width, player.height,
            ):
                continue

            falling_from_above = (
                player.vy > 0
                and player.y + player.height - enemy.y < enemy.height * 0.5
            )
            if falling_from_above:
                enemy.hp = 0
                enemy.dead = True
                enemy.hit_flash = 0.12
                player.vy = -300.0
                player.grounded = False
                events.append(("stomp", enemy))
            else:
                enemy.touch_cooldown = self.CONTACT_GRACE_SECONDS
                events.append(("contact", enemy))

        return events

    def hit_by_projectile(
        self,
        x: float,
        y: float,
        radius: float = 5.0,
        damage: int = 1,
    ) -> tuple[bool, bool]:
        """Return (hit, defeated); each shot damages at most one living walker."""
        for enemy in self.enemies:
            if enemy.dead:
                continue
            if not _overlaps(
                enemy.x, enemy.y, enemy.width, enemy.height,
                x - radius, y - radius, radius * 2, radius * 2,
            ):
                continue
            enemy.hp -= damage
            enemy.hit_flash = 0.12
            if enemy.hp <= 0:
                enemy.dead = True
                return True, True
            return True, False
        return False, False

    def living(self) -> tuple[Walker, ...]:
        return tuple(enemy for enemy in self.enemies if not enemy.dead)
