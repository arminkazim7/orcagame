"""Coral Warden boss encounter ported from src/enemies/bosses.js.

The encounter owns boss state and its projectiles. It has no Pygame dependency,
so health, phases and attack timing can be tested without opening a display.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player


@dataclass(slots=True)
class BossProjectile:
    x: float
    y: float
    vx: float
    vy: float
    damage: int = 2
    gravity: float = 900.0
    radius: float = 7.0
    ttl: float = 6.0
    colour: tuple[int, int, int] = (255, 112, 67)
    alive: bool = True


@dataclass(slots=True)
class Boss:
    id: str
    name: str
    x: float
    y: float
    width: float
    height: float
    health: int
    max_health: int
    attack_timer: float
    phase: int = 1
    direction: int = -1
    hit_flash: float = 0.0
    animation_time: float = 0.0
    defeated: bool = False
    defeat_timer: float = 0.0
    defeat_event_sent: bool = False
    touch_cooldown: float = 0.0

    @property
    def w(self) -> float:
        return self.width

    @property
    def h(self) -> float:
        return self.height


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


class BossEncounter:
    """Playable Coral Warden encounter with two health phases."""

    BOSS_ID = "coral-warden"
    NAME = "Coral Warden"
    WIDTH = 96.0
    HEIGHT = 92.0
    EASY_HEALTH = 32
    WALK_SPEED = 40.0
    ATTACK_INTERVAL = 2.2
    PROJECTILE_DAMAGE = 2
    PROJECTILE_GRAVITY = 900.0
    PROJECTILE_COLOUR = (255, 112, 67)
    DEFEAT_DURATION = 1.4
    CONTACT_GRACE_SECONDS = 0.65

    def __init__(
        self,
        arena: tuple[float, float, float, float],
        *,
        difficulty: str = "easy",
        world_bounds: tuple[float, float] = (4800.0, 840.0),
    ) -> None:
        if difficulty not in ("easy", "hard"):
            raise ValueError(f"Unknown difficulty: {difficulty}")
        x, y, width, height = (float(value) for value in arena)
        if width < self.WIDTH + 32 or height <= 0:
            raise ValueError("Boss arena is too small")
        world_width, world_height = (float(value) for value in world_bounds)
        if world_width <= 0 or world_height <= 0:
            raise ValueError("World bounds must be positive")
        self.arena = (x, y, width, height)
        self.world_bounds = (world_width, world_height)
        self.difficulty = difficulty
        maximum = self.EASY_HEALTH * (2 if difficulty == "hard" else 1)
        self.boss = Boss(
            id=self.BOSS_ID,
            name=self.NAME,
            x=x + width / 2 - self.WIDTH / 2,
            y=y - self.HEIGHT,
            width=self.WIDTH,
            height=self.HEIGHT,
            health=maximum,
            max_health=maximum,
            attack_timer=self.ATTACK_INTERVAL * 0.6,
        )
        self.projectiles: list[BossProjectile] = []
        self.completed = False

    @property
    def health_ratio(self) -> float:
        return self.boss.health / self.boss.max_health

    def hit_by_projectile(
        self,
        x: float,
        y: float,
        radius: float = 5.0,
        damage: int = 1,
    ) -> bool:
        """Apply one seedshot hit and return whether the shot intersected the boss."""
        boss = self.boss
        if boss.defeated or damage <= 0:
            return False
        if not _overlaps(
            boss.x, boss.y, boss.width, boss.height,
            x - radius, y - radius, radius * 2, radius * 2,
        ):
            return False

        boss.health = max(0, boss.health - int(damage))
        boss.hit_flash = 0.12
        if boss.health <= boss.max_health / 2:
            boss.phase = 2
        if boss.health == 0:
            boss.defeated = True
            boss.defeat_timer = self.DEFEAT_DURATION
        return True

    def update(self, delta_time: float, player: Player) -> list[str]:
        """Advance patrol, fire-lob attacks and projectiles; return gameplay events."""
        dt = min(max(float(delta_time), 0.0), 1.0 / 30.0)
        boss = self.boss
        events: list[str] = []
        boss.animation_time += dt
        boss.hit_flash = max(0.0, boss.hit_flash - dt)
        boss.touch_cooldown = max(0.0, boss.touch_cooldown - dt)

        if boss.defeated:
            boss.defeat_timer -= dt
            boss.y += 30.0 * dt
            boss.x += math.sin(boss.defeat_timer * 40.0) * 2.0
            if boss.defeat_timer <= 0 and not boss.defeat_event_sent:
                boss.defeat_event_sent = True
                self.completed = True
                events.append("defeated")
            return events

        arena_x, _, arena_width, _ = self.arena
        world_width, world_height = self.world_bounds
        boss.x += self.WALK_SPEED * boss.direction * dt
        if boss.x <= arena_x + 8:
            boss.x = arena_x + 8
            boss.direction = 1
        if boss.x + boss.width >= arena_x + arena_width - 8:
            boss.x = arena_x + arena_width - boss.width - 8
            boss.direction = -1

        boss.attack_timer -= dt
        if boss.attack_timer <= 0:
            interval_scale = 0.65 if boss.phase == 2 else 1.0
            boss.attack_timer = self.ATTACK_INTERVAL * interval_scale
            self._fire_lob(player)

        player_bounds = (player.x, player.y, player.width, player.height)
        for projectile in self.projectiles:
            if not projectile.alive:
                continue
            projectile.vy += projectile.gravity * dt
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            projectile.ttl -= dt
            if (
                projectile.ttl <= 0
                or projectile.x < -50
                or projectile.x > world_width + 50
                or projectile.y > world_height + 50
            ):
                projectile.alive = False
                continue
            if _overlaps(
                *player_bounds,
                projectile.x - projectile.radius,
                projectile.y - projectile.radius,
                projectile.radius * 2,
                projectile.radius * 2,
            ):
                projectile.alive = False
                events.append("projectile")

        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]

        if boss.touch_cooldown <= 0 and _overlaps(
            *player_bounds, boss.x, boss.y, boss.width, boss.height
        ):
            boss.touch_cooldown = self.CONTACT_GRACE_SECONDS
            events.append("contact")

        return events

    def _fire_lob(self, player: Player) -> None:
        boss = self.boss
        player_x = player.center_x
        player_y = player.center_y
        boss_center_x = boss.x + boss.width / 2
        boss_center_y = boss.y + boss.height / 2
        count = 3 if boss.phase == 2 else 2
        for index in range(count):
            dx = player_x - boss_center_x + (index - 1) * 40
            dy = player_y - boss_center_y
            self.projectiles.append(
                BossProjectile(
                    x=boss_center_x,
                    y=boss.y,
                    vx=dx * 0.6,
                    vy=-abs(dy) * 0.5 - 140.0,
                    damage=self.PROJECTILE_DAMAGE,
                    gravity=self.PROJECTILE_GRAVITY,
                    radius=7.0,
                    ttl=6.0,
                    colour=self.PROJECTILE_COLOUR,
                )
            )

    def combat_state(self) -> str:
        boss = self.boss
        if boss.defeated:
            return "defeated"
        interval = self.ATTACK_INTERVAL * (0.65 if boss.phase == 2 else 1.0)
        since_shot = interval - boss.attack_timer
        if 0 <= since_shot < 0.35:
            return "attack"
        if boss.attack_timer / interval < 0.25:
            return "telegraph"
        return "move"
