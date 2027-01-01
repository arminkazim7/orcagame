"""Regular enemy encounters ported from src/enemies/entities.js and index.js.

WalkerSystem is retained as the original public class name, but it now creates
and advances all fifteen authored regular enemy types. Level 1 still resolves
to four reef walkers because the source spawn table keeps walker as its fallback.


Requirements: OG-ENEMY-001, OG-ENEMY-002, OG-ENEMY-003, OG-ENEMY-004, OG-ENEMY-005, OG-ENEMY-006, OG-ENEMY-007.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, fields, replace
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
    """Shared runtime record for all regular enemy species."""

    id: int
    x: float
    y: float
    patrol_min: float
    patrol_max: float
    type: str = "walker"
    level: int = 1
    difficulty_key: str = "easy"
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

    hoverAmp: float = 0.0
    hoverFreq: float = 0.0
    zigzagTimer: float = 0.0
    biteCooldown: float = 0.0
    biteState: str = "patrol"
    biteTimer: float = 0.0
    biteVx: float = 0.0
    biteVy: float = 0.0
    chargeCooldown: float = 0.0
    chargeState: str = "cruise"
    chargeTimer: float = 0.0
    chargeVx: float = 0.0
    chargeVy: float = 0.0
    chargeTargetX: float = 0.0
    chargeTargetY: float = 0.0
    chargeRange: float = 380.0
    spineCooldown: float = 0.0
    spineTimer: float = 0.0
    spineRange: float = 340.0
    lureCooldown: float = 0.0
    lureTimer: float = 0.0
    lureRange: float = 360.0
    chaseCooldown: float = 0.0
    chaseState: str = "patrol"
    chaseTimer: float = 0.0
    chaseVx: float = 0.0
    chaseVy: float = 0.0
    chaseTargetX: float = 0.0
    chaseTargetY: float = 0.0
    chaseRange: float = 420.0
    dashTimer: float = 0.0
    dashing: bool = False
    dashDuration: float = 0.0
    fireCooldown: float = 0.0
    fireTimer: float = 0.0
    range: float = 320.0
    lungeCooldown: float = 0.0
    lungeTimer: float = 0.0
    lungeState: str = "cruise"
    lungeVx: float = 0.0
    lungeVy: float = 0.0
    lungeTargetX: float = 0.0
    lungeTargetY: float = 0.0
    lungeRange: float = 330.0
    burstCooldown: float = 0.0
    burstTimer: float = 0.0
    burstRange: float = 300.0
    blinkCooldown: float = 0.0
    blinkTimer: float = 0.0
    blinkState: str = "drift"
    blinkRange: float = 390.0
    shardTimer: float | None = None
    pressureStunMs: float = 0.0
    pressureVx: float = 0.0
    pressureVy: float = 0.0

    @property
    def w(self) -> float:
        return self.width

    @property
    def h(self) -> float:
        return self.height

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2

    @property
    def dir(self) -> int:
        return self.direction

    @dir.setter
    def dir(self, value: int) -> None:
        self.direction = -1 if value < 0 else 1

    @property
    def t(self) -> float:
        return self.elapsed

    @t.setter
    def t(self, value: float) -> None:
        self.elapsed = value


@dataclass(slots=True)
class EnemyProjectile:
    x: float
    y: float
    vx: float
    vy: float
    radius: float = 5.0
    damage: int = 1
    colour: tuple[int, int, int] = (255, 107, 107)
    ttl: float = 4.0
    alive: bool = True
    gravity: float = 0.0


@dataclass(slots=True, eq=False)
class EnemyEvent:
    """Enemy event with target details and legacy pair-style iteration."""
    kind: str
    enemy: Walker | None
    player: Player
    damage: int = 1

    def __iter__(self):
        yield self.kind
        yield self.enemy

    def __getitem__(self, index: int):
        return (self.kind, self.enemy)[index]

    def __eq__(self, other):
        if isinstance(other, tuple):
            return (self.kind, self.enemy) == other
        if isinstance(other, EnemyEvent):
            return (self.kind, self.enemy, self.player, self.damage) == (other.kind, other.enemy, other.player, other.damage)
        return NotImplemented


ENEMY_PALETTES = {
    "walker": (122, 79, 208),
    "flyer": (201, 79, 158),
    "shooter": (79, 174, 92),
    "razorfin": (237, 107, 85),
    "electricRay": (69, 200, 216),
    "undertowEel": (138, 114, 220),
    "bubbleMine": (241, 168, 215),
    "frostWisp": (169, 234, 255),
    "angelfish": (255, 184, 107),
    "clownfish": (255, 123, 66),
    "piranha": (217, 74, 74),
    "swordfish": (145, 185, 216),
    "lionfish": (199, 107, 206),
    "lanternfish": (98, 227, 237),
    "barracuda": (93, 141, 187),
}
AERIAL_TYPES = {
    "flyer", "razorfin", "electricRay", "undertowEel", "bubbleMine",
    "frostWisp", "angelfish", "clownfish", "piranha", "swordfish",
    "lionfish", "lanternfish", "barracuda",
}
DIFFICULTY = {
    "easy": {"enemy_speed": 55.0, "flyer_speed": 45.0, "projectile_speed": 230.0, "fire_rate": 1.0, "count": 1.0, "contact_damage": 1},
    "hard": {"enemy_speed": 80.0, "flyer_speed": 65.0, "projectile_speed": 300.0, "fire_rate": 0.7, "count": 1.5, "contact_damage": 2},
    "explorer": {"enemy_speed": 0.0, "flyer_speed": 0.0, "projectile_speed": 0.0, "fire_rate": 999999.0, "count": 0.0, "contact_damage": 0},
}


def _unit_vector(dx: float, dy: float) -> tuple[float, float]:
    length = math.hypot(dx, dy) or 1.0
    return dx / length, dy / length


class WalkerSystem:
    """Spawn, update and damage the fifteen source-authored regular enemy types."""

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
        if not isinstance(difficulty, str) or difficulty not in DIFFICULTY:
            raise ValueError(f"Unknown difficulty: {difficulty}")
        self.level = level
        self.difficulty = difficulty
        self.rng = rng or random.Random(7)
        self.enemies: list[Walker] = []
        self.projectiles: list[EnemyProjectile] = []
        self._spawn_level_walkers()
        self._initial_enemies = tuple(replace(enemy) for enemy in self.enemies)

    def reset(self) -> None:
        """Restore the authored encounter and discard all in-flight shots."""
        self.enemies = [replace(enemy) for enemy in self._initial_enemies]
        self.projectiles.clear()

    def _choose_type(self, roll: float) -> str:
        level = self.level.number
        if level >= 19 and roll < 0.10:
            return "barracuda"
        if level >= 16 and roll < 0.12:
            return "frostWisp"
        if level >= 14 and 0.18 <= roll < 0.28:
            return "lanternfish"
        if level >= 12 and 0.28 <= roll < 0.38:
            return "lionfish"
        if level >= 10 and roll < 0.24:
            return "bubbleMine"
        if level >= 9 and 0.40 <= roll < 0.48:
            return "swordfish"
        if level >= 8 and 0.24 <= roll < 0.36:
            return "undertowEel"
        if level >= 7 and roll < 0.48:
            return "electricRay"
        if level >= 6 and 0.60 <= roll < 0.68:
            return "angelfish"
        if level >= 6 and roll < 0.60:
            return "razorfin"
        if level >= 4 and 0.78 <= roll < 0.84:
            return "piranha"
        if level >= 4 and roll < 0.78:
            return "shooter"
        if level >= 2 and 0.91 <= roll < 0.95:
            return "clownfish"
        if level >= 2 and roll < 0.90:
            return "flyer"
        return "walker"

    def _create_enemy(
        self,
        enemy_type: str,
        enemy_id: int,
        x: float,
        y: float,
        platform: Platform,
    ) -> Walker:
        settings = DIFFICULTY[self.difficulty]
        rng = self.rng
        elapsed = rng.random() * math.tau
        # The source bubble mine has a fixed rightward direction and does
        # not consume an RNG value for direction; preserve the shared spawn RNG
        # sequence so later enemies receive the same authored random rolls.
        # Bubble mines and the stationary shooter have authored fixed facing.
        direction = (
            1 if enemy_type in ("bubbleMine", "shooter")
            else (-1 if rng.random() < 0.5 else 1)
        )
        flyer_speed = settings["flyer_speed"]
        margin = 20.0

        common = dict(
            id=enemy_id,
            type=enemy_type,
            x=x,
            y=y,
            level=self.level.number,
            difficulty_key=self.difficulty,
            patrol_min=platform.x,
            patrol_max=platform.x + platform.width - 26,
            direction=direction,
            elapsed=elapsed,
            palette=ENEMY_PALETTES.get(enemy_type, (136, 136, 136)),
        )

        def aerial(
            width: float,
            height: float,
            hp: int,
            speed: float,
            hover_amp: float,
            hover_freq: float,
            left_margin: float,
            right_margin: float,
            **extra: float | int | str,
        ) -> Walker:
            common["patrol_min"] = platform.x - left_margin
            common["patrol_max"] = platform.x + platform.width + right_margin
            return Walker(
                **common,
                width=width,
                height=height,
                hp=hp,
                speed=speed,
                hoverAmp=hover_amp,
                hoverFreq=hover_freq,
                **extra,
            )

        if enemy_type == "angelfish":
            return aerial(34, 26, 2, flyer_speed * 0.62, 18, 1.7, 45, 45)
        if enemy_type == "clownfish":
            return aerial(30, 22, 2, flyer_speed * 1.12, 8, 5.2, 30, 30,
                          zigzagTimer=0.3 + rng.random() * 0.6)
        if enemy_type == "piranha":
            return aerial(34, 22, 2, flyer_speed * 1.05, 4, 2.8, 50, 50,
                          biteCooldown=1.3 + rng.random())
        if enemy_type == "swordfish":
            return aerial(46, 22, 3, flyer_speed * 1.1, 4, 2.0, 55, 55,
                          chargeCooldown=2 + rng.random(), chargeRange=380)
        if enemy_type == "lionfish":
            return aerial(40, 30, 3, flyer_speed * 0.42, 10, 1.6, 45, 45,
                          spineCooldown=2.5 * settings["fire_rate"], spineTimer=1 + rng.random(), spineRange=340)
        if enemy_type == "lanternfish":
            return aerial(32, 26, 2, flyer_speed * 0.5, 15, 2.1, 45, 45,
                          lureCooldown=2.2 * settings["fire_rate"], lureTimer=1 + rng.random(), lureRange=360)
        if enemy_type == "barracuda":
            return aerial(44, 24, 3, flyer_speed * 1.2, 6, 3.1, 60, 60,
                          chaseCooldown=2.1 + rng.random(), chaseRange=420)
        if enemy_type == "flyer":
            return aerial(24, 20, 2, flyer_speed, 14, 2.2, 40, 14)
        if enemy_type == "razorfin":
            return aerial(34, 20, 2, flyer_speed * 1.25, 5, 4.5, 24, 24,
                          dashTimer=0.5 + rng.random() * 1.2)
        if enemy_type == "electricRay":
            return aerial(38, 24, 3, flyer_speed * 0.72, 10, 1.8, 48, 48,
                          fireCooldown=2.4 * settings["fire_rate"], fireTimer=0.8 + rng.random(), range=360)
        if enemy_type == "undertowEel":
            return aerial(40, 18, 3, flyer_speed * 0.82, 8, 2.8, 70, 70,
                          lungeCooldown=1.2 + rng.random(), lungeRange=330)
        if enemy_type == "bubbleMine":
            return aerial(30, 28, 3, flyer_speed * 0.18, 7, 1.5, 30, 30,
                          burstCooldown=1.5 + rng.random(), burstRange=300)
        if enemy_type == "frostWisp":
            return aerial(28, 34, 3, flyer_speed * 0.5, 12, 2.4, 60, 60,
                          blinkCooldown=2.8 + rng.random(), blinkRange=390)

        if enemy_type == "walker":
            return Walker(**common, width=26, height=24, hp=2, speed=settings["enemy_speed"])
        # Stationary shooter is a ground-based turret with a short patrol and lobbed shots.
        common["patrol_min"] = platform.x
        common["patrol_max"] = platform.x + platform.width - 24
        return Walker(
            **common,
            width=24,
            height=28,
            hp=3,
            speed=settings["enemy_speed"] * 0.4,
            fireCooldown=1.6 * settings["fire_rate"],
            fireTimer=0.6 + rng.random(),
            range=320,
        )

    def _spawn_level_walkers(self) -> None:
        # Explorer mode is a peaceful sightseeing and puzzle-solving run.
        if self.difficulty == "explorer":
            return
        # Custom levels use explicit placements: one authored enemy per spawn
        # point, with no campaign density roll or difficulty count multiplier.
        if self.level.number == 0:
            for index, point in enumerate(self.level.enemy_spawn_points):
                if not self.level.platforms:
                    break
                platform = (
                    self.level.platforms[point.platform_index]
                    if 0 <= point.platform_index < len(self.level.platforms)
                    else self.level.platforms[0]
                )
                enemy_type = point.enemy_type if point.enemy_type in ENEMY_PALETTES else "walker"
                self.enemies.append(
                    self._create_enemy(enemy_type, index + 1, point.x, point.y, platform)
                )
            return

        base_count = self.BASE_ENEMY_COUNT + self.level.number // 3
        multiplier = DIFFICULTY[self.difficulty]["count"]
        # JavaScript Math.round uses floor(x + 0.5), unlike Python's bankers rounding.
        count = math.floor(base_count * multiplier + 0.5)
        if self.difficulty == "hard":
            count = max(count, base_count + 1)

        points = self.level.enemy_spawn_points
        if not self.level.platforms:
            return
        # Match the source's legacy extended-course density.
        section_multiplier = max(1, len(points) // 4) if points else 1
        count *= section_multiplier

        for index in range(count):
            point = points[index % len(points)] if points else None
            platform = (
                self.level.platforms[point.platform_index]
                if point and 0 <= point.platform_index < len(self.level.platforms)
                else self.level.platforms[0] if point
                else self.level.platforms[index % len(self.level.platforms)]
            )
            enemy_type = self._choose_type(self.rng.random())
            margin = 20.0
            span_width = max(platform.width - margin * 2, 10.0)
            section_visit = index // len(points) if points else 0
            spread = (section_visit * 43) % max(1.0, span_width - 30.0) if section_visit else 0.0
            x = (
                max(platform.x + margin, min(platform.x + platform.width - margin - 30, point.x + spread))
                if point
                else platform.x + margin + self.rng.random() * span_width
            )
            if point:
                y = point.y
            elif enemy_type in {
                "flyer", "razorfin", "electricRay", "angelfish", "clownfish",
                "piranha", "swordfish", "lionfish", "lanternfish", "barracuda",
            }:
                # Match src/enemies/index.js spawn-height list. Undertow eels,
                # bubble mines and frost wisps are aerial movers but spawn at
                # the regular platform-relative height.
                y = platform.y - (150 if enemy_type == "electricRay" else 120)
            else:
                y = platform.y - 28
            self.enemies.append(self._create_enemy(enemy_type, index + 1, x, y, platform))

    def _update_grounded_enemy(
        self,
        enemy: Walker,
        dt: float,
        surfaces: tuple[Platform, ...],
        gravity: float,
    ) -> None:
        previous_bottom = enemy.y + enemy.height
        enemy.vy += gravity * dt
        enemy.y += enemy.vy * dt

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
        if enemy.x <= enemy.patrol_min:
            enemy.x = enemy.patrol_min
            enemy.direction = 1
        if enemy.x + enemy.width >= enemy.patrol_max:
            enemy.x = enemy.patrol_max - enemy.width
            enemy.direction = -1

    @staticmethod
    def _players(value: Player | Iterable[Player]) -> tuple[Player, ...]:
        players = (value,) if isinstance(value, Player) else tuple(value)
        if not players or any(not isinstance(player, Player) for player in players):
            raise TypeError("WalkerSystem.update requires one or more Player instances")
        return players

    @staticmethod
    def _nearest_player(players: tuple[Player, ...], enemy: Walker) -> Player:
        return min(players, key=lambda actor: math.hypot(actor.center_x - enemy.center_x, actor.center_y - enemy.center_y))

    def _update_aerial_enemy(self, enemy: Walker, dt: float, players: tuple[Player, ...] | Player) -> None:
        players = self._players(players)
        enemy.elapsed += dt
        enemy_type = enemy.type
        enemy.biteCooldown -= dt
        enemy.chargeCooldown -= dt
        enemy.chaseCooldown -= dt
        enemy.blinkCooldown -= dt

        def hover() -> None:
            enemy.y += math.sin(enemy.elapsed * enemy.hoverFreq) * enemy.hoverAmp * dt * 8

        if enemy_type == "razorfin":
            enemy.dashTimer -= dt
            if enemy.dashTimer <= 0:
                enemy.dashTimer = 1.15 + self.rng.random() * 0.9
                enemy.direction *= -1
                enemy.dashing = True
                enemy.dashDuration = 0.32
            if enemy.dashing:
                enemy.dashDuration -= dt
                if enemy.dashDuration <= 0:
                    enemy.dashing = False
            enemy.x += enemy.direction * enemy.speed * (2.35 if enemy.dashing else 0.58) * dt
            hover()
        elif enemy_type == "clownfish":
            enemy.zigzagTimer -= dt
            if enemy.zigzagTimer <= 0:
                enemy.zigzagTimer = 0.35 + self.rng.random() * 0.45
                enemy.direction *= -1
            enemy.x += enemy.direction * enemy.speed * dt
            enemy.y += math.sin(enemy.elapsed * enemy.hoverFreq) * enemy.hoverAmp * dt * 9
        elif enemy_type == "piranha":
            if enemy.biteState == "patrol":
                enemy.x += enemy.direction * enemy.speed * 0.5 * dt
                hover()
            else:
                enemy.x += enemy.biteVx * dt
                enemy.y += enemy.biteVy * dt
                enemy.biteTimer -= dt
                if enemy.biteTimer <= 0:
                    enemy.biteState = "patrol"
                    enemy.biteCooldown = 1.7
        elif enemy_type == "swordfish":
            if enemy.chargeState == "cruise":
                enemy.x += enemy.direction * enemy.speed * 0.45 * dt
                hover()
            elif enemy.chargeState == "windup":
                enemy.chargeTimer -= dt
                if enemy.chargeTimer <= 0:
                    dx = enemy.chargeTargetX - enemy.center_x
                    dy = enemy.chargeTargetY - enemy.center_y
                    vx, vy = _unit_vector(dx, dy)
                    enemy.chargeVx = vx * enemy.speed * 4.8
                    enemy.chargeVy = vy * enemy.speed * 4.8
                    enemy.chargeState = "charge"
                    enemy.chargeTimer = 0.34
            else:
                enemy.x += enemy.chargeVx * dt
                enemy.y += enemy.chargeVy * dt
                enemy.chargeTimer -= dt
                if enemy.chargeTimer <= 0:
                    enemy.chargeState = "cruise"
                    enemy.chargeCooldown = 2.8
        elif enemy_type == "barracuda":
            if enemy.chaseState == "patrol":
                enemy.x += enemy.direction * enemy.speed * 0.48 * dt
                hover()
            elif enemy.chaseState == "windup":
                enemy.chaseTimer -= dt
                if enemy.chaseTimer <= 0:
                    dx = enemy.chaseTargetX - enemy.center_x
                    dy = enemy.chaseTargetY - enemy.center_y
                    vx, vy = _unit_vector(dx, dy)
                    enemy.chaseVx = vx * enemy.speed * 4.4
                    enemy.chaseVy = vy * enemy.speed * 4.4
                    enemy.chaseState = "dash"
                    enemy.chaseTimer = 0.48
            else:
                enemy.x += enemy.chaseVx * dt
                enemy.y += enemy.chaseVy * dt
                enemy.chaseTimer -= dt
                if enemy.chaseTimer <= 0:
                    enemy.chaseState = "patrol"
                    enemy.chaseCooldown = 3.0
        elif enemy_type == "undertowEel":
            if enemy.lungeState == "cruise":
                enemy.lungeCooldown -= dt
                enemy.x += enemy.direction * enemy.speed * 0.55 * dt
                hover()
                player = self._nearest_player(players, enemy)
                dx = player.center_x - enemy.center_x
                dy = player.center_y - enemy.center_y
                if enemy.lungeCooldown <= 0 and math.hypot(dx, dy) < enemy.lungeRange:
                    enemy.lungeState = "windup"
                    enemy.lungeTimer = 0.42
                    enemy.lungeTargetX = player.center_x
                    enemy.lungeTargetY = player.center_y
            elif enemy.lungeState == "windup":
                enemy.lungeTimer -= dt
                if enemy.lungeTimer <= 0:
                    vx, vy = _unit_vector(
                        enemy.lungeTargetX - enemy.center_x,
                        enemy.lungeTargetY - enemy.center_y,
                    )
                    enemy.lungeVx = vx * enemy.speed * 4.2
                    enemy.lungeVy = vy * enemy.speed * 4.2
                    enemy.lungeState = "lunge"
                    enemy.lungeTimer = 0.38
            else:
                enemy.x += enemy.lungeVx * dt
                enemy.y += enemy.lungeVy * dt
                enemy.lungeTimer -= dt
                if enemy.lungeTimer <= 0:
                    enemy.lungeState = "cruise"
                    enemy.lungeCooldown = 2.4
                    enemy.lungeVx = enemy.lungeVy = 0.0
        elif enemy_type == "bubbleMine":
            hover()
            enemy.x += math.sin(enemy.elapsed * 0.55) * enemy.speed * dt
        elif enemy_type == "frostWisp":
            if enemy.blinkState == "drift":
                enemy.x += enemy.direction * enemy.speed * dt
                hover()
                player = self._nearest_player(players, enemy)
                dx = player.center_x - enemy.center_x
                dy = player.center_y - enemy.center_y
                if enemy.blinkCooldown <= 0 and math.hypot(dx, dy) < enemy.blinkRange:
                    enemy.blinkState = "vanish"
                    enemy.blinkTimer = 0.28
            else:
                enemy.blinkTimer -= dt
                if enemy.blinkTimer <= 0:
                    player = self._nearest_player(players, enemy)
                    side = -1 if enemy.direction >= 0 else 1
                    enemy.x = max(enemy.patrol_min, min(enemy.patrol_max - enemy.width, player.x + side * 115))
                    enemy.y = max(70, player.y - 75)
                    enemy.blinkState = "drift"
                    enemy.blinkCooldown = 3.2
                    enemy.shardTimer = 0.16
        else:
            enemy.x += enemy.direction * enemy.speed * dt
            hover()

        # Keep normal aerial patrol inside its authored platform band.
        if enemy.type != "undertowEel" or enemy.lungeState == "cruise":
            if enemy.x <= enemy.patrol_min:
                enemy.x = enemy.patrol_min
                enemy.direction = 1
            if enemy.x + enemy.width >= enemy.patrol_max:
                enemy.x = enemy.patrol_max - enemy.width
                enemy.direction = -1

    def _spawn_projectile(
        self,
        enemy: Walker,
        vx: float,
        vy: float,
        *,
        x: float | None = None,
        y: float | None = None,
        radius: float = 5.0,
        colour: tuple[int, int, int] = (255, 107, 107),
        ttl: float = 3.0,
        gravity: float = 0.0,
    ) -> None:
        """Spawn at the source-authored muzzle, defaulting to the enemy centre."""
        self.projectiles.append(
            EnemyProjectile(
                enemy.center_x if x is None else x,
                enemy.center_y if y is None else y,
                vx,
                vy,
                radius=radius, colour=colour, ttl=ttl, gravity=gravity,
            )
        )

    def _update_attacks(self, enemy: Walker, dt: float, player: Player) -> None:
        dx = player.center_x - enemy.center_x
        dy = player.center_y - enemy.center_y
        distance = math.hypot(dx, dy)
        vx, vy = _unit_vector(dx, dy)
        projectile_speed = DIFFICULTY[self.difficulty]["projectile_speed"]

        if enemy.type == "piranha" and enemy.biteState == "patrol" and enemy.biteCooldown <= 0 and distance < 220:
            enemy.biteVx = vx * enemy.speed * 3.2
            enemy.biteVy = vy * enemy.speed * 3.2
            enemy.biteState = "bite"
            enemy.biteTimer = 0.24
            enemy.biteCooldown = 2.2

        if enemy.type in ("swordfish", "barracuda"):
            state = enemy.chargeState if enemy.type == "swordfish" else enemy.chaseState
            cooldown = enemy.chargeCooldown if enemy.type == "swordfish" else enemy.chaseCooldown
            attack_range = enemy.chargeRange if enemy.type == "swordfish" else enemy.chaseRange
            if state in ("cruise", "patrol") and cooldown <= 0 and distance < attack_range:
                if enemy.type == "swordfish":
                    enemy.chargeState = "windup"
                    enemy.chargeTimer = 0.42
                    enemy.chargeTargetX, enemy.chargeTargetY = player.center_x, player.center_y
                else:
                    enemy.chaseState = "windup"
                    enemy.chaseTimer = 0.5
                    enemy.chaseTargetX, enemy.chaseTargetY = player.center_x, player.center_y

        if enemy.type == "electricRay":
            enemy.fireTimer -= dt
            if enemy.fireTimer <= 0 and distance < enemy.range:
                enemy.fireTimer = enemy.fireCooldown
                self._spawn_projectile(enemy, vx * projectile_speed * 0.78, vy * projectile_speed * 0.78,
                                       radius=6, colour=(103, 245, 255), ttl=3.0)

        if enemy.type in ("lionfish", "lanternfish"):
            is_lionfish = enemy.type == "lionfish"
            timer_name = "spineTimer" if is_lionfish else "lureTimer"
            cooldown = enemy.spineCooldown if is_lionfish else enemy.lureCooldown
            attack_range = enemy.spineRange if is_lionfish else enemy.lureRange
            remaining = max(0.0, getattr(enemy, timer_name) - dt)
            setattr(enemy, timer_name, remaining)
            if remaining <= 0 and distance < attack_range:
                setattr(enemy, timer_name, cooldown)
                angle = math.atan2(dy, dx)
                speed = projectile_speed * (0.58 if is_lionfish else 0.72)
                offsets = (-0.36, 0.0, 0.36) if is_lionfish else (0.0,)
                colour = (243, 165, 255) if is_lionfish else (140, 255, 255)
                for offset in offsets:
                    self._spawn_projectile(enemy, math.cos(angle + offset) * speed,
                                           math.sin(angle + offset) * speed,
                                           radius=4 if is_lionfish else 6,
                                           colour=colour, ttl=3.0)

        if enemy.type == "bubbleMine":
            enemy.burstTimer = max(0.0, enemy.burstTimer - dt)
            enemy.burstCooldown -= dt
            if enemy.burstCooldown <= 0 and distance < enemy.burstRange:
                enemy.burstCooldown = 2.8
                enemy.burstTimer = 0.32
                speed = projectile_speed * 0.42
                for index in range(6):
                    angle = math.tau * index / 6
                    self._spawn_projectile(enemy, math.cos(angle) * speed, math.sin(angle) * speed,
                                           radius=5, colour=(247, 183, 229), ttl=3.2)

        if enemy.type == "frostWisp" and enemy.shardTimer is not None:
            enemy.shardTimer -= dt
            if enemy.shardTimer <= 0:
                enemy.shardTimer = None
                angle = math.atan2(dy, dx)
                speed = projectile_speed * 0.82
                for offset in (-0.28, 0.0, 0.28):
                    self._spawn_projectile(enemy, math.cos(angle + offset) * speed,
                                           math.sin(angle + offset) * speed,
                                           radius=5, colour=(184, 241, 255), ttl=2.8)

        if enemy.type == "shooter":
            enemy.fireTimer -= dt
            if enemy.fireTimer <= 0 and abs(dx) < enemy.range:
                enemy.fireTimer = enemy.fireCooldown
                direction = 1 if player.center_x - enemy.x >= 0 else -1
                # JavaScript shooter muzzle is 8 px below the sprite top, not centre.
                self._spawn_projectile(
                    enemy,
                    direction * projectile_speed,
                    -40,
                    x=enemy.center_x,
                    y=enemy.y + 8,
                    radius=5,
                    colour=(142, 240, 142),
                    ttl=4.0,
                )

    def update(
        self,
        delta_time: float,
        player: Player | Iterable[Player],
        platforms: Iterable[Platform],
        *,
        gravity: float = 1550.0,
    ) -> list[EnemyEvent]:
        """Advance enemies; AI selects the nearest diver and can hit either diver."""
        # Game drives this system with fixed substeps; standalone callers and
        # tests may supply a larger frame delta that should be fully simulated.
        if (
            type(delta_time) not in (int, float)
            or not math.isfinite(delta_time) or delta_time < 0
            or type(gravity) not in (int, float)
            or not math.isfinite(gravity) or gravity < 0
        ):
            raise ValueError("Enemy update delta and gravity must be finite non-negative numbers.")
        dt = min(float(delta_time), 0.1)
        players = self._players(player)
        surfaces = tuple(platforms)
        events: list[EnemyEvent] = []

        for enemy in self.enemies:
            if enemy.dead:
                continue

            enemy.hit_flash = max(0.0, enemy.hit_flash - dt)
            enemy.touch_cooldown = max(0.0, enemy.touch_cooldown - dt)

            # Call and pressure impulses suspend normal AI/contact while damping.
            if enemy.pressureStunMs > 0:
                enemy.pressureStunMs = max(0.0, enemy.pressureStunMs - dt * 1000.0)
                enemy.x += enemy.pressureVx * dt
                enemy.y += enemy.pressureVy * dt
                damping = math.exp(-5.0 * dt)
                enemy.pressureVx *= damping
                enemy.pressureVy *= damping
                continue

            if enemy.type in AERIAL_TYPES:
                self._update_aerial_enemy(enemy, dt, players)
            else:
                self._update_grounded_enemy(enemy, dt, surfaces, gravity)

            target = self._nearest_player(players, enemy)
            for actor in players:
                if enemy.dead or enemy.touch_cooldown > 0:
                    break
                if not _overlaps(
                    enemy.x, enemy.y, enemy.width, enemy.height,
                    actor.x, actor.y, actor.width, actor.height,
                ):
                    continue
                falling_from_above = (
                    actor.vy > 0
                    and actor.y + actor.height - enemy.y < enemy.height * 0.5
                )
                if falling_from_above:
                    enemy.hp = 0
                    enemy.dead = True
                    actor.vy = -300.0
                    actor.grounded = False
                    events.append(EnemyEvent("stomp", enemy, actor, 0))
                elif actor.invulnerability_seconds <= 0:
                    enemy.touch_cooldown = self.CONTACT_GRACE_SECONDS
                    damage = DIFFICULTY[enemy.difficulty_key]["contact_damage"]
                    events.append(EnemyEvent("contact", enemy, actor, damage))

            if not enemy.dead:
                self._update_attacks(enemy, dt, target)

        for projectile in self.projectiles:
            if not projectile.alive:
                continue
            projectile.vy += projectile.gravity * dt
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            projectile.ttl -= dt
            if (projectile.ttl <= 0 or projectile.x < -50
                    or projectile.x > self.level.width + 50
                    or projectile.y > self.level.height + 50):
                projectile.alive = False
                continue
            victim = next((actor for actor in players if actor.invulnerability_seconds <= 0 and _overlaps(
                actor.x, actor.y, actor.width, actor.height,
                projectile.x - projectile.radius, projectile.y - projectile.radius,
                projectile.radius * 2, projectile.radius * 2,
            )), None)
            if victim is not None:
                projectile.alive = False
                events.append(EnemyEvent("projectile", None, victim, projectile.damage))

        self.projectiles = [projectile for projectile in self.projectiles if projectile.alive]
        return events

    def apply_call_pulse(self, x: float, y: float) -> int:
        """Apply the source's brief radial displacement to reactive small fish."""
        if (
            type(x) not in (int, float) or type(y) not in (int, float)
            or not math.isfinite(x) or not math.isfinite(y)
        ):
            return 0
        reactive = {"flyer", "clownfish", "angelfish", "lanternfish"}
        affected = 0
        for enemy in self.enemies:
            if enemy.dead or enemy.type not in reactive or enemy.pressureStunMs > 0:
                continue
            dx, dy = enemy.center_x - x, enemy.center_y - y
            distance = math.hypot(dx, dy)
            if distance > 260.0:
                continue
            direction_x = dx / distance if distance > 1 else (1.0 if enemy.id % 2 == 0 else -1.0)
            direction_y = dy / distance if distance > 1 else 0.0
            enemy.pressureStunMs = 200.0
            enemy.pressureVx = max(-180.0, min(180.0, direction_x * 180.0))
            enemy.pressureVy = max(-90.0, min(70.0, direction_y * 90.0 - 24.0))
            affected += 1
        return affected

    def apply_pressure_burst(
        self,
        x: float,
        y: float,
        radius: float,
        direction: tuple[float, float],
        *,
        half_angle: float = 0.55,
        strength: float = 0.0,
        interrupt_strength: float = 1.0,
    ) -> int:
        """Stun and knock back enemies inside an authored directional pressure cone."""
        if (
            not isinstance(direction, (tuple, list)) or len(direction) != 2
            or any(
                type(value) not in (int, float) or not math.isfinite(value)
                for value in (x, y, radius, half_angle, strength, interrupt_strength, *direction)
            )
            or radius < 0 or not 0 <= half_angle <= math.pi
            or strength < 0 or not 0 <= interrupt_strength <= 1
        ):
            return 0
        strength = min(360.0, strength) * interrupt_strength
        if strength <= 0:
            return 0
        direction_length = math.hypot(direction[0], direction[1])
        if direction_length <= 1e-9:
            return 0
        direction_x = direction[0] / direction_length
        direction_y = direction[1] / direction_length
        affected = 0
        for enemy in self.enemies:
            if enemy.dead:
                continue
            dx, dy = enemy.center_x - x, enemy.center_y - y
            distance = math.hypot(dx, dy)
            if distance > radius:
                continue
            if distance > 1 and (dx * direction_x + dy * direction_y) / distance < math.cos(half_angle):
                continue
            enemy.pressureStunMs = max(enemy.pressureStunMs, 550.0)
            enemy.pressureVx = max(-420.0, min(420.0, direction_x * strength * 1.15))
            enemy.pressureVy = max(-360.0, min(360.0, direction_y * strength * 1.15))
            affected += 1
        return affected

    def hit_by_projectile(
        self,
        x: float,
        y: float,
        radius: float = 5.0,
        damage: int = 1,
    ) -> tuple[bool, bool]:
        """Return (hit, defeated); each shot damages at most one living enemy."""
        if (
            type(x) not in (int, float) or type(y) not in (int, float)
            or type(radius) not in (int, float) or not all(
                math.isfinite(value) for value in (x, y, radius)
            )
            or radius < 0 or radius > 64 or type(damage) is not int or damage < 0 or damage > 100
        ):
            return False, False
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

    def spawn_minion(
        self,
        enemy_type: str,
        x: float,
        y: float,
        patrol_bounds: tuple[float, float] | None = None,
    ) -> Walker:
        """Create a boss-summoned enemy and constrain it to the boss arena."""
        if (
            not isinstance(enemy_type, str) or enemy_type not in ENEMY_PALETTES
            or type(x) not in (int, float) or type(y) not in (int, float)
            or not math.isfinite(x) or not math.isfinite(y)
        ):
            raise ValueError("Boss minion type and position must be valid finite authored values.")
        if patrol_bounds is not None and (
            not isinstance(patrol_bounds, (tuple, list)) or len(patrol_bounds) != 2
            or any(
                type(value) not in (int, float) or not math.isfinite(value)
                for value in patrol_bounds
            )
            or patrol_bounds[1] <= patrol_bounds[0]
        ):
            raise ValueError("Boss minion patrol bounds must be a finite increasing pair.")

        support = min(
            (
                platform for platform in self.level.platforms
                if not platform.one_way
                and x + 24 > platform.x
                and x < platform.x + platform.width
                and platform.y >= y + 18
            ),
            key=lambda platform: platform.y - (y + 18),
            default=None,
        )
        if support is None:
            support = min(
                (platform for platform in self.level.platforms if not platform.one_way),
                key=lambda platform: abs(platform.x - x),
                default=None,
            )
        if support is None:
            raise RuntimeError("Cannot spawn a boss minion without a solid campaign platform")

        enemy = self._create_enemy(
            enemy_type,
            max((item.id for item in self.enemies), default=0) + 1,
            x,
            y,
            support,
        )
        if patrol_bounds is not None:
            lower, upper = patrol_bounds
            enemy.patrol_min = lower
            enemy.patrol_max = max(lower + enemy.width, upper)
        self.enemies.append(enemy)
        return enemy

    @staticmethod
    def _tuple_state(value):
        return tuple(WalkerSystem._tuple_state(item) for item in value) if isinstance(value, list) else value

    @staticmethod
    def _list_state(value):
        return [WalkerSystem._list_state(item) for item in value] if isinstance(value, tuple) else value

    def resume_state(self) -> dict[str, object]:
        """Serialize active enemies, their projectiles and the AI RNG state."""
        return {
            "version": 1,
            "level": self.level.number,
            "difficulty": self.difficulty,
            # JSON-shaped: palette is a list so a restored game serializes identically
            # to the snapshot it was restored from.
            "enemies": [
                {**asdict(enemy), "palette": list(enemy.palette)} for enemy in self.enemies
            ],
            "projectiles": [
                {**asdict(projectile), "colour": list(projectile.colour)}
                for projectile in self.projectiles
            ],
            # Minimal deterministic RNGs used by embedders/tests may only
            # implement random(), not the full Random state protocol.
            "rng_state": (
                self._list_state(self.rng.getstate())
                if callable(getattr(self.rng, "getstate", None))
                else self._list_state(random.Random(7).getstate())
            ),
        }

    def validate_resume_state(self, data: object) -> bool:
        if not isinstance(data, dict) or set(data) != {
            "version", "level", "difficulty", "enemies", "projectiles", "rng_state"
        }:
            return False
        if (type(data.get("version")) is not int or data.get("version") != 1
                or type(data.get("level")) is not int or data.get("level") != self.level.number
                or data.get("difficulty") != self.difficulty):
            return False
        enemies, projectiles = data.get("enemies"), data.get("projectiles")
        if not isinstance(enemies, list) or len(enemies) > 250 or not isinstance(projectiles, list) or len(projectiles) > 500:
            return False
        enemy_fields = {item.name for item in fields(Walker)}
        projectile_fields = {item.name for item in fields(EnemyProjectile)}
        legacy_enemy_fields = enemy_fields - {"pressureStunMs", "pressureVx", "pressureVy"}
        legacy_projectile_fields = projectile_fields - {"gravity"}
        numeric_enemy = {
            "x", "y", "patrol_min", "patrol_max", "speed", "width", "height", "vx", "vy",
            "elapsed", "hit_flash", "touch_cooldown", "hoverAmp", "hoverFreq", "zigzagTimer",
            "biteCooldown", "biteTimer", "biteVx", "biteVy", "chargeCooldown", "chargeTimer",
            "chargeVx", "chargeVy", "chargeTargetX", "chargeTargetY", "chargeRange",
            "spineCooldown", "spineTimer", "spineRange", "lureCooldown", "lureTimer",
            "lureRange", "chaseCooldown", "chaseTimer", "chaseVx", "chaseVy",
            "pressureStunMs", "pressureVx", "pressureVy",
            "chaseTargetX", "chaseTargetY", "chaseRange", "dashTimer", "dashDuration",
            "fireCooldown", "fireTimer", "range", "lungeCooldown", "lungeTimer", "lungeVx",
            "lungeVy", "lungeTargetX", "lungeTargetY", "lungeRange", "burstCooldown",
            "burstTimer", "burstRange", "blinkCooldown", "blinkTimer", "blinkRange",
        }
        integer_enemy = {"id", "level", "hp"}
        boolean_enemy = {"dead", "dashing"}
        string_enemy = {
            "type", "difficulty_key", "biteState", "chargeState", "lungeState",
            "blinkState", "chaseState",
        }
        seen_ids: set[int] = set()
        for enemy in enemies:
            if not isinstance(enemy, dict) or set(enemy) not in (enemy_fields, legacy_enemy_fields):
                return False
            if type(enemy["id"]) is not int or enemy["id"] < 1 or enemy["id"] in seen_ids:
                return False
            seen_ids.add(enemy["id"])
            if type(enemy["level"]) is not int or enemy["level"] != self.level.number or enemy["difficulty_key"] != self.difficulty:
                return False
            if (not isinstance(enemy["type"], str) or enemy["type"] not in ENEMY_PALETTES
                    or type(enemy["direction"]) is not int or enemy["direction"] not in (-1, 1)):
                return False
            if any(type(enemy[k]) is not int or (k == "hp" and enemy[k] < 0) for k in integer_enemy):
                return False
            if any(not isinstance(enemy[k], str) for k in string_enemy):
                return False
            state_allowlists = {
                "biteState": {"patrol", "bite"},
                "chargeState": {"cruise", "windup", "charge"},
                "chaseState": {"patrol", "windup", "dash"},
                "lungeState": {"cruise", "windup", "lunge"},
                "blinkState": {"drift", "vanish"},
            }
            if any(enemy[field_name] not in allowed for field_name, allowed in state_allowlists.items()):
                return False
            if any(type(enemy[k]) is not bool for k in boolean_enemy):
                return False
            if any(
                type(enemy[k]) not in (int, float) or not math.isfinite(enemy[k])
                for k in numeric_enemy if k in enemy
            ):
                return False
            if (
                enemy["width"] <= 0 or enemy["height"] <= 0
                or enemy["width"] > 128 or enemy["height"] > 128
                or enemy["speed"] < 0 or enemy["speed"] > 500
                or enemy["patrol_max"] <= enemy["patrol_min"]
                or enemy.get("pressureStunMs", 0) < 0
            ):
                return False
            if enemy["shardTimer"] is not None and (
                type(enemy["shardTimer"]) not in (int, float) or not math.isfinite(enemy["shardTimer"])
            ):
                return False
            palette = enemy["palette"]
            if not isinstance(palette, (list, tuple)) or len(palette) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in palette):
                return False
        numeric_projectile = {"x", "y", "vx", "vy", "radius", "ttl"}
        for projectile in projectiles:
            if not isinstance(projectile, dict) or set(projectile) not in (projectile_fields, legacy_projectile_fields):
                return False
            projectile_numeric = numeric_projectile | ({"gravity"} if "gravity" in projectile else set())
            if any(type(projectile[k]) not in (int, float) or not math.isfinite(projectile[k]) for k in projectile_numeric):
                return False
            if (
                type(projectile["damage"]) is not int
                or projectile["damage"] < 0 or projectile["damage"] > 100
                or type(projectile["alive"]) is not bool
                or projectile["radius"] <= 0 or projectile["radius"] > 64
                or projectile["ttl"] <= 0
            ):
                return False
            colour = projectile["colour"]
            if not isinstance(colour, (list, tuple)) or len(colour) != 3 or any(type(v) is not int or not 0 <= v <= 255 for v in colour):
                return False
        try:
            probe = random.Random()
            probe.setstate(self._tuple_state(data["rng_state"]))
        except (TypeError, ValueError):
            return False
        return True

    def restore_resume_state(self, data: dict[str, object]) -> None:
        """Restore only validated data into the existing level's encounter system."""
        if not self.validate_resume_state(data):
            raise ValueError("Invalid enemy encounter resume state.")
        self.enemies = [
            Walker(**{**enemy, "palette": tuple(enemy["palette"])})
            for enemy in data["enemies"]
        ]
        self.projectiles = [
            EnemyProjectile(**{**projectile, "colour": tuple(projectile["colour"])})
            for projectile in data["projectiles"]
        ]
        setstate = getattr(self.rng, "setstate", None)
        if callable(setstate):
            setstate(self._tuple_state(data["rng_state"]))

    def living(self) -> tuple[Walker, ...]:
        return tuple(enemy for enemy in self.enemies if not enemy.dead)


Enemy = Walker
EnemyEncounterSystem = WalkerSystem
