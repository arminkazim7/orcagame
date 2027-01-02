"""Campaign guardian encounters ported from src/enemies/bosses.js.

Requirements: OG-BOSS-001, OG-BOSS-002, OG-BOSS-003, OG-BOSS-004, OG-BOSS-005, OG-BOSS-006.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
import random
from collections.abc import Callable, Iterable

from .models import Player, Projectile


@dataclass(frozen=True, slots=True)
class BossDefinition:
    id: str
    name: str
    world: int
    width: float
    height: float
    easy_health: int
    walk_speed: float
    attack_interval: float
    pattern: str
    projectile_colour: tuple[int, int, int]
    projectile_damage: int
    projectile_gravity: float
    projectile_speed: float
    pressure_interruptible: bool = False


BOSS_DEFINITIONS = {
    "coral-warden": BossDefinition(
        "coral-warden", "Coral Warden", 1, 96, 92, 32, 40, 2.2,
        "fire-lob", (255, 112, 67), 2, 900, 260,
    ),
    "ruin-colossus": BossDefinition(
        "ruin-colossus", "Ruin Colossus", 2, 84, 100, 42, 30, 2.6,
        "ice-spread", (159, 216, 255), 1, 0, 320,
    ),
    "abyss-emperor": BossDefinition(
        "abyss-emperor", "Abyss Emperor", 3, 110, 54, 52, 55, 3.0,
        "dash-charge", (255, 245, 157), 1, 300, 340,
    ),
    "kelp-guardian": BossDefinition(
        "kelp-guardian", "Kelp Guardian", 4, 90, 104, 62, 35, 2.4,
        "radial-summon", (187, 143, 206), 1, 0, 240,
    ),
    "ice-leviathan": BossDefinition(
        "ice-leviathan", "Ice Leviathan", 5, 100, 110, 76, 45, 2.0,
        "teleport-barrage", (195, 155, 211), 2, 0, 280,
    ),
    "hadal-sovereign": BossDefinition(
        "hadal-sovereign", "Hadal Sovereign", 6, 116, 62, 88, 52, 1.9,
        "dash-charge", (101, 240, 223), 2, 150, 360, True,
    ),
    "frost-jotunn": BossDefinition(
        "frost-jotunn", "Frost Jötunn", 7, 108, 116, 96, 28, 2.1,
        "ice-spread", (199, 241, 255), 2, 0, 350,
    ),
}

BOSS_DEFEAT_DURATION = 1.4
HARD_HEALTH_MULTIPLIER = 2


@dataclass(slots=True, eq=False)
class BossEvent:
    """Boss event with the affected diver and authored damage amount."""

    kind: str
    boss: Boss
    player: Player | None = None
    damage: int = 0

    def __iter__(self):
        # Preserve the historical (kind, boss) event interface.
        yield self.kind
        yield self.boss

    def __eq__(self, other):
        if isinstance(other, tuple):
            return (self.kind, self.boss) == other
        if isinstance(other, BossEvent):
            return (self.kind, self.boss, self.player, self.damage) == (
                other.kind, other.boss, other.player, other.damage
            )
        return NotImplemented


@dataclass(slots=True)
class BossProjectile:
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    gravity: float
    colour: tuple[int, int, int]
    radius: float = 7.0
    ttl: float = 5.0
    alive: bool = True


@dataclass(slots=True)
class Boss:
    definition: BossDefinition
    arena: tuple[float, float, float, float]
    difficulty: str
    x: float
    y: float
    health: int
    max_health: int
    attack_timer: float
    direction: int = -1
    vx: float = 0.0
    phase: int = 1
    attack_count: int = 0
    dash_state: dict[str, float | str | bool] | None = None
    hit_flash: float = 0.0
    animation_time: float = 0.0
    defeated: bool = False
    defeat_timer: float = 0.0
    defeat_event_sent: bool = False
    minions_spawned: int = 0
    id: str = ""

    def __post_init__(self) -> None:
        self.id = self.definition.id

    @property
    def name(self) -> str:
        return self.definition.name

    @property
    def w(self) -> float:
        return self.definition.width

    @property
    def h(self) -> float:
        return self.definition.height

    @property
    def dir(self) -> int:
        return self.direction

    @property
    def center_x(self) -> float:
        return self.x + self.w / 2

    @property
    def center_y(self) -> float:
        return self.y + self.h / 2


def _overlaps(
    ax: float, ay: float, aw: float, ah: float,
    bx: float, by: float, bw: float, bh: float,
) -> bool:
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def _unit_sign(value: float) -> int:
    return 1 if value >= 0 else -1


class BossSystem:
    """One active campaign boss, plus its projectiles and defeat lifecycle."""

    def __init__(self, *, rng: random.Random | None = None) -> None:
        self.boss: Boss | None = None
        self.projectiles: list[BossProjectile] = []
        self.last_defeated_id: str | None = None
        # Injectable like the JavaScript encounter API; seeded by default for
        # repeatable headless tests and deterministic desktop replays.
        self.rng = rng if rng is not None else random.Random(7)

    def spawn(
        self,
        boss_id: str,
        difficulty: str,
        arena: tuple[float, float, float, float],
    ) -> Boss:
        if type(difficulty) is not str or difficulty not in ("easy", "hard", "explorer"):
            raise ValueError(f"Unknown difficulty: {difficulty}")
        if type(boss_id) is not str:
            raise ValueError(f"Unknown campaign boss ID: {boss_id}")
        definition = BOSS_DEFINITIONS.get(boss_id)
        if definition is None:
            raise ValueError(f"Unknown campaign boss ID: {boss_id}")
        if (
            not isinstance(arena, (tuple, list)) or len(arena) != 4
            or any(type(value) not in (int, float) or not math.isfinite(value) for value in arena)
            or arena[2] <= definition.width or arena[3] <= 0
        ):
            raise ValueError("Boss arena must contain finite coordinates and positive dimensions larger than the boss")

        max_health = definition.easy_health * (2 if difficulty == "hard" else 1)
        x, y, width, height = arena
        boss = Boss(
            definition=definition,
            arena=tuple(arena),
            difficulty=difficulty,
            x=x + width / 2 - definition.width / 2,
            y=y - definition.height,
            health=max_health,
            max_health=max_health,
            attack_timer=definition.attack_interval * 0.6,
        )
        self.boss = boss
        self.projectiles.clear()
        self.last_defeated_id = None
        return boss

    @property
    def defeated(self) -> bool:
        return bool(self.boss and self.boss.defeated and self.boss.defeat_event_sent)

    def damage(self, amount: int, *, source: str = "player-projectile") -> bool:
        """Apply integer damage; return true only when the hit begins the defeat animation."""
        boss = self.boss
        if boss is None or boss.defeated:
            return False
        if type(amount) is not int or amount <= 0 or amount > 100:
            raise ValueError("Boss damage must be a positive integer no greater than 100")
        if type(source) is not str:
            raise ValueError("Boss damage source must be a string")

        boss.health = max(0, boss.health - amount)
        boss.hit_flash = 0.12
        if boss.health <= boss.max_health / 2:
            boss.phase = 2
        if boss.health == 0:
            boss.defeated = True
            boss.defeat_timer = BOSS_DEFEAT_DURATION
            boss.vx = 0.0
            boss.dash_state = None
            self.last_defeated_id = boss.id
            return True
        return False

    @staticmethod
    def _players(value: Player | Iterable[Player]) -> tuple[Player, ...]:
        players = (value,) if isinstance(value, Player) else tuple(value)
        if not players or any(not isinstance(player, Player) for player in players):
            raise TypeError("BossSystem.update requires one or more Player instances")
        return players

    @staticmethod
    def _nearest_player(players: tuple[Player, ...], boss: Boss) -> Player:
        return min(
            players,
            key=lambda player: math.hypot(
                player.center_x - boss.center_x,
                player.center_y - boss.center_y,
            ),
        )

    def update(
        self,
        delta_time: float,
        player: Player | Iterable[Player],
        player_projectiles: Iterable[Projectile] = (),
        *,
        world_width: float = 4_800,
        world_height: float = 840,
        spawn_minion: Callable[[str, float, float], object] | None = None,
        boss_vulnerable: bool = True,
    ) -> list[BossEvent]:
        """Advance the boss and projectiles; return projectile-hit/defeat events."""
        if (
            type(delta_time) not in (int, float)
            or not math.isfinite(delta_time) or delta_time < 0
            or type(world_width) not in (int, float) or not math.isfinite(world_width) or world_width <= 0
            or type(world_height) not in (int, float) or not math.isfinite(world_height) or world_height <= 0
            or type(boss_vulnerable) is not bool
        ):
            raise ValueError("Boss update requires finite non-negative delta and positive world bounds.")
        boss = self.boss
        if boss is None:
            return []
        players = self._players(player)
        dt = min(float(delta_time), 1 / 30)
        events: list[BossEvent] = []
        boss.animation_time += dt
        boss.hit_flash = max(0.0, boss.hit_flash - dt)

        if boss.defeated:
            boss.defeat_timer -= dt
            boss.y += 30 * dt
            boss.x += math.sin(boss.defeat_timer * 40) * 2
            if boss.defeat_timer <= 0 and not boss.defeat_event_sent:
                boss.defeat_event_sent = True
                events.append(BossEvent("defeated", boss))
            self._update_projectiles(dt, players, world_width, world_height, events)
            return events

        if boss.difficulty == "explorer":
            # Keep the guardian present and puzzle-gated, but completely peaceful.
            self.projectiles.clear()
        else:
            self._move_boss(boss, dt)
            self._run_pattern(boss, dt, self._nearest_player(players, boss), spawn_minion)

        for projectile in player_projectiles:
            if not projectile.alive:
                continue
            if _overlaps(
                boss.x, boss.y, boss.w, boss.h,
                projectile.x - projectile.radius, projectile.y - projectile.radius,
                projectile.radius * 2, projectile.radius * 2,
            ):
                projectile.alive = False
                # Source PuzzleSystem shields the guardian until a sonar pulse exposes its core.
                if boss_vulnerable and not boss.defeated:
                    projectile_damage = getattr(projectile, "damage", 1)
                    if type(projectile_damage) is int and 0 < projectile_damage <= 100:
                        defeating = self.damage(projectile_damage)
                        events.append(BossEvent("damaged", boss))
                        if defeating:
                            events.append(BossEvent("defeating", boss))

        if boss.difficulty != "explorer":
            self._update_projectiles(dt, players, world_width, world_height, events)
        return events

    def _move_boss(self, boss: Boss, dt: float) -> None:
        arena_x, _, arena_width, _ = boss.arena
        if boss.dash_state is None:
            # The JavaScript reference reverses at the arena edges without
            # snapping the boss back onto the boundary.
            boss.x += boss.definition.walk_speed * boss.direction * dt
            if boss.x <= arena_x + 8:
                boss.direction = 1
            if boss.x + boss.w >= arena_x + arena_width - 8:
                boss.direction = -1
            return

        phase = boss.dash_state.get("phase")
        timer = float(boss.dash_state.get("timer", 0.0)) - dt
        boss.dash_state["timer"] = timer
        if phase == "dashing":
            boss.x += boss.vx * dt
            boss.x = max(
                arena_x + 8,
                min(boss.x, arena_x + arena_width - boss.w - 8),
            )
            if timer <= 0:
                boss.vx = 0.0
                boss.dash_state = None
        elif phase == "telegraph" and boss.dash_state.get("auto") and timer <= 0:
            boss.dash_state = {"phase": "dashing", "timer": 0.45}

    def _fire(
        self,
        boss: Boss,
        x: float,
        y: float,
        vx: float,
        vy: float,
        *,
        damage: int | None = None,
        gravity: float | None = None,
        colour: tuple[int, int, int] | None = None,
        radius: float = 7.0,
        ttl: float = 5.0,
    ) -> None:
        definition = boss.definition
        self.projectiles.append(
            BossProjectile(
                x=x,
                y=y,
                vx=vx,
                vy=vy,
                damage=definition.projectile_damage if damage is None else damage,
                gravity=definition.projectile_gravity if gravity is None else gravity,
                colour=definition.projectile_colour if colour is None else colour,
                radius=radius,
                ttl=ttl,
            )
        )

    def _run_pattern(
        self,
        boss: Boss,
        dt: float,
        player: Player,
        spawn_minion: Callable[[str, float, float], object] | None,
    ) -> None:
        scale = 0.65 if boss.phase == 2 else 1.0
        boss.attack_timer -= dt
        if boss.attack_timer > 0:
            return
        boss.attack_timer = boss.definition.attack_interval * scale

        px, py = player.center_x, player.center_y
        cx, cy = boss.center_x, boss.center_y
        definition = boss.definition
        pattern = definition.pattern

        if pattern == "fire-lob":
            count = 3 if boss.phase == 2 else 2
            for index in range(count):
                dx = px - cx + (index - 1) * 40
                dy = py - cy
                self._fire(
                    boss, cx, boss.y,
                    dx * 0.6,
                    -abs(dy) * 0.5 - 140,
                    radius=7,
                    ttl=6,
                )

        elif pattern == "ice-spread":
            base_angle = math.atan2(py - cy, px - cx)
            for index in range(-2, 3):
                angle = base_angle + index * 0.22
                self._fire(
                    boss, cx, cy,
                    math.cos(angle) * definition.projectile_speed,
                    math.sin(angle) * definition.projectile_speed,
                    gravity=0,
                    ttl=5,
                )

        elif pattern == "dash-charge":
            if boss.dash_state is None:
                self._fire(
                    boss, cx, cy,
                    (0 if px == cx else _unit_sign(px - cx)) * definition.projectile_speed,
                    0,
                    ttl=5,
                )
                boss.dash_state = {"phase": "telegraph", "timer": 0.5}
            elif boss.dash_state.get("phase") == "telegraph":
                boss.vx = _unit_sign(px - cx or 1) * 420
                boss.dash_state = {"phase": "dashing", "timer": 0.7}
                self._fire(
                    boss,
                    cx,
                    boss.y + boss.h,
                    0,
                    definition.projectile_speed * 0.5,
                    damage=1,
                    ttl=4,
                )
            else:
                boss.vx = 0
                boss.dash_state = None

        elif pattern == "radial-summon":
            # Match the source short-circuit: attack_count advances only while
            # the guardian still has minions available to summon.
            if boss.minions_spawned < 3:
                boss.attack_count += 1
                if boss.attack_count % 3 == 0:
                    if spawn_minion:
                        side = -60 if self.rng.random() < 0.5 else boss.w + 34
                        spawn_minion("walker", boss.x + side, boss.y - 24)
                    boss.minions_spawned += 1
                    return

            count = 10 if boss.phase == 2 else 8
            for index in range(count):
                # The reference adds a small independent positive angular
                # jitter to every shard rather than a perfectly aligned ring.
                angle = math.tau * index / count + self.rng.random() * 0.2
                self._fire(
                    boss, cx, cy,
                    math.cos(angle) * definition.projectile_speed,
                    math.sin(angle) * definition.projectile_speed,
                    gravity=0,
                    ttl=5,
                )

        elif pattern == "teleport-barrage":
            hops = 2 if boss.phase == 2 else 1
            arena_x, _, arena_width, _ = boss.arena
            for hop in range(hops):
                boss.x = min(
                    max(px - boss.w / 2, arena_x + 10),
                    arena_x + arena_width - boss.w - 10,
                )
                cx = boss.center_x
                for index in range(12):
                    angle = math.tau * index / 12 + hop * 0.26
                    self._fire(
                        boss, cx, cy,
                        math.cos(angle) * definition.projectile_speed,
                        math.sin(angle) * definition.projectile_speed,
                        gravity=0,
                        ttl=5,
                    )
        else:
            raise ValueError(f"Unsupported campaign boss pattern: {pattern}")

    def _update_projectiles(
        self,
        dt: float,
        players: tuple[Player, ...],
        world_width: float,
        world_height: float,
        events: list[BossEvent],
    ) -> None:
        boss = self.boss
        if boss is None:
            return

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
                or projectile.y < -50
                or projectile.y > world_height + 50
            ):
                projectile.alive = False
                continue

            for player in players:
                if player.invulnerability_seconds > 0:
                    continue
                if _overlaps(
                    player.x, player.y, player.width, player.height,
                    projectile.x - projectile.radius, projectile.y - projectile.radius,
                    projectile.radius * 2, projectile.radius * 2,
                ):
                    projectile.alive = False
                    events.append(BossEvent("projectile", boss, player, projectile.damage))
                    break

        self.projectiles = [item for item in self.projectiles if item.alive]

    @staticmethod
    def _tuple_state(value):
        return tuple(BossSystem._tuple_state(item) for item in value) if isinstance(value, list) else value

    @staticmethod
    def _list_state(value):
        return [BossSystem._list_state(item) for item in value] if isinstance(value, tuple) else value

    def resume_state(self) -> dict[str, object]:
        """Serialize the active guardian, boss projectiles and attack RNG."""
        boss_state = None
        if self.boss is not None:
            boss = self.boss
            boss_state = {
                "id": boss.id,
                "arena": boss.arena,
                "difficulty": boss.difficulty,
                "x": boss.x, "y": boss.y, "health": boss.health,
                "max_health": boss.max_health, "attack_timer": boss.attack_timer,
                "direction": boss.direction, "vx": boss.vx, "phase": boss.phase,
                "attack_count": boss.attack_count, "dash_state": boss.dash_state,
                "hit_flash": boss.hit_flash, "animation_time": boss.animation_time,
                "defeated": boss.defeated, "defeat_timer": boss.defeat_timer,
                "defeat_event_sent": boss.defeat_event_sent,
                "minions_spawned": boss.minions_spawned,
            }
        getstate = getattr(self.rng, "getstate", None)
        rng_state = (
            self._list_state(getstate())
            if callable(getstate)
            else self._list_state(random.Random(7).getstate())
        )
        return {
            "version": 1,
            "boss": boss_state,
            "projectiles": [asdict(projectile) for projectile in self.projectiles],
            "last_defeated_id": self.last_defeated_id,
            # Resume snapshots are JSON-shaped; normalize Random's nested tuples
            # just like WalkerSystem so direct round-trips compare consistently.
            "rng_state": rng_state,
        }

    def validate_resume_state(self, data: object) -> bool:
        if not isinstance(data, dict) or set(data) != {
            "version", "boss", "projectiles", "last_defeated_id", "rng_state"
        } or type(data.get("version")) is not int or data.get("version") != 1:
            return False
        known_ids = set(BOSS_DEFINITIONS)
        if data["last_defeated_id"] is not None and (
            not isinstance(data["last_defeated_id"], str) or data["last_defeated_id"] not in known_ids
        ):
            return False
        boss = data["boss"]
        if boss is None and (data["last_defeated_id"] is not None or data["projectiles"]):
            return False
        if boss is not None:
            expected = {
                "id", "arena", "difficulty", "x", "y", "health", "max_health",
                "attack_timer", "direction", "vx", "phase", "attack_count",
                "dash_state", "hit_flash", "animation_time", "defeated",
                "defeat_timer", "defeat_event_sent", "minions_spawned",
            }
            if (not isinstance(boss, dict) or set(boss) != expected
                    or not isinstance(boss["id"], str) or boss["id"] not in known_ids):
                return False
            if type(boss["difficulty"]) is not str or boss["difficulty"] not in ("easy", "hard", "explorer"):
                return False
            arena = boss["arena"]
            if not isinstance(arena, (list, tuple)) or len(arena) != 4 or any(
                type(v) not in (int, float) or not math.isfinite(v) for v in arena
            ) or arena[2] <= BOSS_DEFINITIONS[boss["id"]].width or arena[3] <= 0:
                return False
            for key in ("x", "y", "attack_timer", "vx", "hit_flash", "animation_time", "defeat_timer"):
                if type(boss[key]) not in (int, float) or not math.isfinite(boss[key]):
                    return False
            for key in ("health", "max_health", "attack_count", "minions_spawned"):
                if type(boss[key]) is not int or boss[key] < 0:
                    return False
            expected_health = BOSS_DEFINITIONS[boss["id"]].easy_health * (2 if boss["difficulty"] == "hard" else 1)
            if (
                (boss["defeated"] and data["last_defeated_id"] != boss["id"])
                or (not boss["defeated"] and data["last_defeated_id"] is not None)
                or boss["max_health"] != expected_health or boss["health"] > boss["max_health"]
                or boss["minions_spawned"] > 3 or boss["attack_timer"] < 0
                or (BOSS_DEFINITIONS[boss["id"]].pattern != "radial-summon" and (
                    boss["minions_spawned"] != 0 or boss["attack_count"] != 0
                ))
                or (BOSS_DEFINITIONS[boss["id"]].pattern != "dash-charge" and boss["dash_state"] is not None)
                or (BOSS_DEFINITIONS[boss["id"]].pattern == "radial-summon" and (
                    boss["minions_spawned"] != min(3, boss["attack_count"] // 3)
                ))
                or boss["hit_flash"] < 0 or boss["animation_time"] < 0
                or (not boss["defeated"] and boss["defeat_timer"] != 0)
                or (boss["defeated"] != (boss["health"] == 0))
                or (boss["defeat_event_sent"] and not boss["defeated"])
                or (boss["phase"] == 1 and boss["health"] <= boss["max_health"] / 2)
                or (boss["phase"] == 2 and boss["health"] > boss["max_health"] / 2)
            ):
                return False
            if (type(boss["direction"]) is not int or boss["direction"] not in (-1, 1)
                    or type(boss["phase"]) is not int or boss["phase"] not in (1, 2)):
                return False
            if any(type(boss[key]) is not bool for key in ("defeated", "defeat_event_sent")):
                return False
            dash = boss["dash_state"]
            if dash is not None:
                if not isinstance(dash, dict) or set(dash) - {"phase", "timer", "auto"}:
                    return False
                if (
                    type(dash.get("phase")) is not str
                    or dash["phase"] not in ("telegraph", "dashing")
                    or type(dash.get("timer")) not in (int, float)
                    or not math.isfinite(dash["timer"]) or dash["timer"] < 0
                ):
                    return False
                if "auto" in dash and type(dash["auto"]) is not bool:
                    return False
        projectiles = data["projectiles"]
        if not isinstance(projectiles, list) or len(projectiles) > 500:
            return False
        projectile_fields = {"x", "y", "vx", "vy", "damage", "gravity", "colour", "radius", "ttl", "alive"}
        for projectile in projectiles:
            if not isinstance(projectile, dict) or set(projectile) != projectile_fields:
                return False
            for key in ("x", "y", "vx", "vy", "gravity", "radius", "ttl"):
                if type(projectile[key]) not in (int, float) or not math.isfinite(projectile[key]):
                    return False
            if (
                type(projectile["damage"]) is not int or not 0 <= projectile["damage"] <= 100
                or type(projectile["alive"]) is not bool or not projectile["alive"]
                or not 0 < projectile["radius"] <= 64 or projectile["ttl"] <= 0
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
        """Restore a validated guardian encounter without replaying its spawn event."""
        if not self.validate_resume_state(data):
            raise ValueError("Invalid boss encounter resume state.")
        raw = data["boss"]
        self.boss = None
        if raw is not None:
            definition = BOSS_DEFINITIONS[raw["id"]]
            self.boss = Boss(
                definition=definition,
                arena=tuple(raw["arena"]),
                difficulty=raw["difficulty"],
                x=float(raw["x"]),
                y=float(raw["y"]),
                health=int(raw["health"]),
                max_health=int(raw["max_health"]),
                attack_timer=float(raw["attack_timer"]),
            )
            for key in (
                "direction", "vx", "phase", "attack_count", "hit_flash",
                "animation_time", "defeated", "defeat_timer", "defeat_event_sent",
                "minions_spawned",
            ):
                setattr(self.boss, key, raw[key])
            self.boss.dash_state = dict(raw["dash_state"]) if raw["dash_state"] is not None else None
        self.projectiles = [
            BossProjectile(**{**item, "colour": tuple(item["colour"])})
            for item in data["projectiles"]
        ]
        self.last_defeated_id = data["last_defeated_id"]
        setstate = getattr(self.rng, "setstate", None)
        if callable(setstate):
            setstate(self._tuple_state(data["rng_state"]))

    def clear(self) -> None:
        self.boss = None
        self.projectiles.clear()
        self.last_defeated_id = None
