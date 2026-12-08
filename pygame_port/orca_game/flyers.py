"""Level 2 aerial flyer encounter from the original JavaScript enemy model."""

from __future__ import annotations

from dataclasses import dataclass
import math
import random

from .models import Player
from .world import CampaignLevel


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


@dataclass(slots=True)
class Flyer:
    id: int
    x: float
    y: float
    patrol_min: float
    patrol_max: float
    speed: float = 45.0
    direction: int = 1
    width: float = 24.0
    height: float = 20.0
    hp: int = 2
    hover_amplitude: float = 14.0
    hover_frequency: float = 2.2
    elapsed: float = 0.0
    hit_flash: float = 0.0
    touch_cooldown: float = 0.0
    dead: bool = False
    type: str = "flyer"


class FlyerSystem:
    """Spawn and update the four source-authored Level 2 flyer enemies."""

    CONTACT_GRACE_SECONDS = 0.6
    SPEED = {"easy": 45.0, "hard": 65.0}

    def __init__(
        self,
        level: CampaignLevel,
        *,
        difficulty: str = "easy",
        rng: random.Random | None = None,
    ) -> None:
        if level.number != 2:
            raise ValueError("FlyerSystem currently supports authored campaign level 2 only")
        if difficulty not in self.SPEED:
            raise ValueError(f"Unknown difficulty: {difficulty}")
        self.level = level
        self.difficulty = difficulty
        self.rng = rng or random.Random(7)
        self.enemies: list[Flyer] = []
        self._spawn()

    def _spawn(self) -> None:
        base_count = 4 + self.level.number // 3
        count = round(base_count * (1.0 if self.difficulty == "easy" else 1.5))
        if self.difficulty == "hard":
            count = max(count, base_count + 1)

        points = self.level.enemy_spawn_points
        for index in range(count):
            if not points:
                break
            point = points[index % len(points)]
            platform = self.level.platforms[point.platform_index]
            margin = 20.0
            x = max(
                platform.x + margin,
                min(platform.x + platform.width - margin - 24, point.x),
            )
            self.enemies.append(
                Flyer(
                    id=index + 1,
                    x=x,
                    y=point.y,
                    patrol_min=platform.x - 40,
                    patrol_max=platform.x + platform.width + 14,
                    speed=self.SPEED[self.difficulty],
                    direction=-1 if self.rng.random() < 0.5 else 1,
                    elapsed=self.rng.random() * math.tau,
                )
            )

    def update(self, delta_time: float, player: Player) -> list[tuple[str, Flyer]]:
        dt = max(0.0, min(float(delta_time), 1 / 30))
        events: list[tuple[str, Flyer]] = []

        for enemy in self.enemies:
            if enemy.dead:
                continue
            enemy.elapsed += dt
            enemy.hit_flash = max(0.0, enemy.hit_flash - dt)
            enemy.touch_cooldown = max(0.0, enemy.touch_cooldown - dt)

            # Port of updateEnemyMovement's standard aerial hover/patrol branch.
            enemy.x += enemy.direction * enemy.speed * dt
            enemy.y += (
                math.sin(enemy.elapsed * enemy.hover_frequency)
                * enemy.hover_amplitude * dt * 8
            )
            if enemy.x <= enemy.patrol_min:
                enemy.x = enemy.patrol_min
                enemy.direction = 1
            if enemy.x + enemy.width >= enemy.patrol_max:
                enemy.x = enemy.patrol_max - enemy.width
                enemy.direction = -1

            if enemy.touch_cooldown > 0:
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
            elif player.invulnerability_seconds <= 0:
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

    def living(self) -> tuple[Flyer, ...]:
        return tuple(enemy for enemy in self.enemies if not enemy.dead)
