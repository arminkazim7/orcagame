"""Runtime adapters for the seven Echo stages and the Convergence finale.

The adapter deliberately keeps the original bonus rule engine as the source of
truth while translating its plain-data world and projectile APIs to Pygame.

Requirements: OG-BONUS-112, OG-BONUS-113, OG-BONUS-114.
"""
from __future__ import annotations

from dataclasses import dataclass
import copy
import math
import random
from typing import Any

from .bonus import create_bonus_level, create_final_level
from .bonus.bosses import BossApi, bonus_hud, create_boss, update_boss, validate_bonus_state

from .models import Platform, Player, Projectile
from .world import CampaignLevel, Collectible, Decoration, EnemySpawnPoint, Hazard
from .light_beams import trace_light_network
from .movable_objects import MagneticFieldSpec, MovableObjectSet, ObjectSpec
from .school_runtime import AuthoredSchoolRuntime


@dataclass(slots=True)
class BonusDevice:
    id: str
    x: float
    y: float
    hidden: bool = False
    shootable: bool = False


@dataclass(slots=True)
class BonusProjectile:
    x: float
    y: float
    vx: float
    vy: float
    damage: int
    gravity: float
    colour: tuple[int, int, int]
    radius: float = 6.0
    ttl: float = 5.0
    alive: bool = True


def _colour(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _validate_echo_stage(index: Any) -> None:
    if type(index) is not int or index not in range(1, 9):
        raise ValueError("Echo stage must be an integer from 1 through 8.")


def _validate_echo_arena(arena: Any) -> tuple[float, float, float, float]:
    if (
        not isinstance(arena, (tuple, list)) or len(arena) != 4
        or any(type(value) not in (int, float) or not math.isfinite(value) for value in arena)
        or arena[2] <= 0 or arena[3] <= 0
    ):
        raise ValueError("Echo arena must contain finite coordinates and positive dimensions.")
    return tuple(float(value) for value in arena)


def create_echo_world(index: int = 1) -> CampaignLevel:
    """Convert any Echo level-builder output to the Pygame world's typed records."""
    _validate_echo_stage(index)
    raw = create_final_level() if index == 8 else create_bonus_level(index)
    world = raw["world"]
    platforms = tuple(
        Platform(float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"]),
                 bool(p.get("oneWay", False)), str(p.get("id", f"echo-platform-{i}")))
        for i, p in enumerate(raw["platforms"])
    )
    hazards = tuple(
        Hazard(str(h["id"]), str(h.get("type", h.get("kind", "hazard"))),
               float(h["x"]), float(h["y"]), float(h.get("w", h.get("width", 32))),
               float(h.get("h", h.get("height", 24))))
        for h in raw["hazards"]
    )
    decorations = tuple(
        Decoration(str(d.get("type", d.get("kind", "coral"))), float(d["x"]),
                   float(d["y"]), float(d.get("scale", 1)))
        for d in raw["decorations"]
    )
    spawns = tuple(
        EnemySpawnPoint(float(p["x"]), float(p["y"]), int(p.get("platform", 0)))
        for p in raw["enemySpawnPoints"]
    )
    collectibles = tuple(
        Collectible(str(c["id"]), str(c["type"]), float(c["x"]), float(c["y"]),
                    c.get("powerUp"))
        for c in raw["collectibles"]
    )
    return CampaignLevel(
        number=21 + index, id=raw["id"], name=raw["name"],
        world_id=str(world["id"]), world_name=str(world["name"]),
        width=int(raw["width"]), height=int(raw["height"]),
        start=(float(raw["start"]["x"]), float(raw["start"]["y"])),
        exit_bounds=(float(raw["exit"]["x"]), float(raw["exit"]["y"]),
                     float(raw["exit"]["w"]), float(raw["exit"]["h"])),
        background=tuple(raw["background"]),
        theme=tuple((str(k), str(v)) for k, v in raw["theme"].items()),
        platforms=platforms, hazards=hazards, decorations=decorations,
        enemy_spawn_points=spawns, collectibles=collectibles, boss_id=str(raw["boss"]["id"]),
    )


class EchoPuzzle:
    """Interactive adapter for the authored device/state objectives in an Echo stage."""

    def __init__(self, index: int) -> None:
        _validate_echo_stage(index)
        self.index = index
        self.level = create_final_level() if index == 8 else create_bonus_level(index)
        self.school_actor = AuthoredSchoolRuntime.for_echo_stage(index)
        raw = self.level["puzzle"]
        self.definition = raw
        self.devices = [
            BonusDevice(str(d["id"]), float(d["x"]), float(d["y"]),
                        bool(d.get("hidden", False)), d["type"] == "receiver")
            for d in raw["devices"]
        ]
        self.states: dict[str, Any] = {}
        self.objects: dict[str, dict] = {}
        object_specs: list[ObjectSpec] = []
        magnetic_fields: list[MagneticFieldSpec] = []
        for d in raw["devices"]:
            self.states[d["id"]] = 0 if d["type"] in ("rotate", "polarity", "move") else False
            if d["type"] == "move":
                self.objects[d["id"]] = d
                stops = tuple((float(p["x"]), float(p["y"])) for p in d.get("stops", ()))
                bounds = d.get("bounds")
                if stops:
                    if isinstance(bounds, dict):
                        limits = (float(bounds["minX"]), float(bounds["maxX"]),
                                  float(bounds["minY"]), float(bounds["maxY"]))
                    else:
                        xs, ys = zip(*stops)
                        limits = (min(xs) - 96, max(xs) + 96, min(ys) - 72, max(ys) + 72)
                    object_specs.append(ObjectSpec(
                        str(d["id"]), float(d.get("w", 48)), float(d.get("h", 38)),
                        limits, stops, float(d.get("snapRadius", 34)),
                    ))
        for field in raw.get("magneticFields", ()):
            magnetic_fields.append(MagneticFieldSpec(
                str(field["id"]), str(field["controllerDeviceId"]),
                float(field["x"]), float(field["y"]), float(field["radius"]),
                float(field["strength"]), tuple(str(item) for item in field.get("objectIds", ())),
                float(field.get("stopRadius", 18)),
            ))
        self.movable_objects = MovableObjectSet(object_specs, magnetic_fields)
        self.light_obstacles: tuple[Any, ...] = ()
        self.lit_receivers: set[str] = set()
        self.sequence = list(raw.get("sequence", ()))
        self.sequence_index = 0
        self.selected: BonusDevice | None = None
        self.last_hint = str(raw.get("title", "Restore the Echo devices.")) + "."
        self.revealed: set[str] = set()
        self.elapsed = 0.0
        self.phase_active = False
        self.boss_window = False
        self.last_interaction_id: str | None = None
        self.beam_segments: list[dict] = []
        self._refresh_plates()

    def _state_matches(self, device_id: str, expected: Any) -> bool:
        """Match authored JSON states by type and value (bool is not int)."""
        if device_id not in self.states:
            return False
        actual = self.states[device_id]
        return type(actual) is type(expected) and actual == expected

    def _requirements_met(self, device: dict) -> bool:
        if device.get("requiresSequence") and self.sequence_index < len(self.sequence):
            return False
        for req in device.get("requiresDevices", ()):
            if not self._state_matches(req["deviceId"], req["value"]):
                return False
        return True

    def _refresh_plates(self) -> None:
        for device in self.definition["devices"]:
            if device["type"] == "plate":
                linked = device.get("linkedObject")
                self.states[device["id"]] = bool(
                    linked and self._state_matches(linked, device.get("target", 1))
                )
            elif device["type"] == "move" and device["id"] in self.movable_objects.positions:
                position = self.movable_objects.positions[device["id"]]
                device["x"], device["y"] = position["x"], position["y"]
                runtime_device = next(item for item in self.devices if item.id == device["id"])
                runtime_device.x, runtime_device.y = position["x"], position["y"]
        self._trace_light()

    def _trace_light(self) -> None:
        network = self.definition.get("lightNetwork", {})
        traced = trace_light_network(network, self.states, self.light_obstacles)
        self.beam_segments = traced["segments"]
        self.lit_receivers = {
            str(receiver["id"]) for receiver in traced["receivers"] if receiver.get("active") is True
        }
        device_definitions = {item["id"]: item for item in self.definition["devices"]}
        for receiver in network.get("receivers", ()):
            receiver_id = receiver["id"]
            definition = device_definitions.get(receiver_id, {})
            # External receivers are charged by a seedshot after the beam is
            # aligned; illumination alone must not satisfy their objective.
            if receiver_id in self.states and not definition.get("external", False):
                self.states[receiver_id] = receiver_id in self.lit_receivers

    @property
    def progress(self) -> tuple[int, int]:
        required = self.definition["required"]
        done = sum(self._state_matches(item["deviceId"], item["value"]) for item in required)
        return done, len(required)

    @property
    def completed(self) -> bool:
        return self.progress[0] == self.progress[1]

    def update(self, dt: float, *args) -> None:
        if type(dt) not in (int, float) or not math.isfinite(dt) or dt < 0:
            raise ValueError("Echo puzzle update delta must be finite and non-negative.")
        if len(args) > 2:
            raise ValueError("Echo puzzle update accepts players and solids only.")
        players = args[0] if args else ()
        solids = args[1] if len(args) > 1 else ()
        if not isinstance(players, (list, tuple)):
            players = (players,) if players is not None else ()
        if (len(players) > 2 or any(not isinstance(player, Player) for player in players)
                or not isinstance(solids, (list, tuple))):
            raise ValueError("Echo puzzle update requires at most two players and a solid sequence.")
        if any(
            not all(hasattr(solid, name) for name in ("x", "y", "width", "height", "one_way"))
            or any(type(value) not in (int, float) or not math.isfinite(value)
                   for value in (solid.x, solid.y, solid.width, solid.height))
            or type(solid.one_way) is not bool
            for solid in solids
        ):
            raise ValueError("Echo puzzle solids must have finite geometry and boolean one-way state.")
        dt = min(float(dt), 0.25)
        self.elapsed += dt
        solid_records = tuple(
            (float(p.x), float(p.y), float(p.width), float(p.height), bool(p.one_way))
            for p in solids
        )
        if self.movable_objects.specs:
            resting = self.movable_objects.step(
                dt, players, self.states,
                field_active=lambda field: self._field_is_active(field.id),
                solids=solid_records,
            )
            for object_id, stop in resting.items():
                self.states[object_id] = stop
        # School route gates observe the fully-updated object/device state for
        # this simulation tick, matching the source puzzle update ordering.
        if self.school_actor is not None:
            self.school_actor.update(dt, self.states, players)
        phases = self.definition.get("phases", ())
        if phases:
            phase = phases[0]
            period = float(phase["periodMs"]) / 1000
            active = float(phase["activeMs"]) / 1000
            self.phase_active = (self.elapsed + float(phase.get("offsetMs", 0)) / 1000) % period < active
            # Echo 3 uses a separate void-heart anchor to open the Emperor's veil.
            # Echo 6's Pressure King owns its own SURGE/exhaustion vulnerability cycle;
            # the puzzle phase only drives the authored current corridor.
            self.boss_window = (
                self.phase_active and bool(self.states.get("void-heart-anchor", False))
                if self.index == 3 else True
            )
        else:
            self.phase_active = False
            self.boss_window = True
        self._refresh_plates()

    def _field_is_active(self, field_id: str) -> bool:
        definition = next((item for item in self.definition.get("magneticFields", ())
                           if item.get("id") == field_id), None)
        if definition is None:
            return False
        when = definition.get("when", {})
        return not when or self._state_matches(when.get("deviceId"), when.get("value"))

    def update_currents(self, player: Player) -> None:
        flow_x = flow_y = 0.0
        for current in self.definition.get("currents", ()):
            when = current.get("when", {})
            active = True
            if "deviceId" in when:
                active = active and self._state_matches(when["deviceId"], when.get("value"))
            if "phaseId" in when:
                expected_active = when.get("active", False)
                active = active and type(expected_active) is bool and self.phase_active is expected_active
            inside = (
                current["x"] <= player.center_x <= current["x"] + current["w"]
                and current["y"] <= player.center_y <= current["y"] + current["h"]
            )
            if active and inside:
                flow_x += float(current["vx"])
                flow_y += float(current["vy"])
        magnitude = math.hypot(flow_x, flow_y)
        if magnitude > 260:
            flow_x *= 260 / magnitude
            flow_y *= 260 / magnitude
        player.current_flow_x = flow_x
        player.current_flow_y = flow_y
        player.is_surfing_current = bool(flow_x or flow_y)

    def nearest(self, player: Player) -> BonusDevice | None:
        candidates = [
            d for d in self.devices
            if (not d.hidden or d.id in self.revealed)
            and math.hypot(d.x - player.center_x, d.y - player.center_y) <= 94
        ]
        self.selected = min(
            candidates,
            key=lambda d: (
                0 if d.hidden and d.id in self.revealed else 1,
                math.hypot(d.x - player.center_x, d.y - player.center_y),
            ),
            default=None,
        )
        return self.selected

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_interaction_id = None
            self.last_hint = "Swim closer to a chorus device."
            return self.last_hint
        definition = next(d for d in self.definition["devices"] if d["id"] == device.id)
        if not self._requirements_met(definition):
            self.last_hint = definition.get("blockedHint", "Another part of the chorus must be restored first.")
            return self.last_hint
        if definition.get("external"):
            self.last_hint = "Align the light route, then charge this prism with a seedshot."
            return self.last_hint
        if device.id in self.sequence:
            expected = self.sequence[self.sequence_index] if self.sequence_index < len(self.sequence) else None
            if device.id != expected and not self.states[device.id]:
                self.last_hint = "Follow the authored sequence in order."
                return self.last_hint
            if device.id == expected:
                self.sequence_index += 1
        kind = definition["type"]
        if kind == "activate":
            self.states[device.id] = True
        elif kind == "toggle":
            self.states[device.id] = not bool(self.states[device.id])
        elif kind == "receiver":
            self.states[device.id] = True
        elif kind == "rotate":
            self.states[device.id] = (int(self.states[device.id]) + 1) % 4
        elif kind == "polarity":
            self.states[device.id] = (int(self.states[device.id]) + 1) % 3
        elif kind == "move":
            self.last_hint = "Push the object with your swimming momentum or guide it with its gravity field."
            return self.last_hint
        self.last_interaction_id = device.id
        self._refresh_plates()
        self.last_hint = f"{definition['label']} — {'restored' if self.states[device.id] else 'adjusted'}."
        if self.completed:
            self.last_hint = f"{self.definition.get('title', 'Echo route')} restored. Enter the guardian arena."
        return self.last_hint

    def activate_seedshot_bud(self) -> bool:
        return False

    def activate_projectile(self, x: float, y: float) -> bool:
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in (x, y)):
            raise ValueError("Echo seedshot coordinates must be finite numbers.")
        receiver = next((d for d in self.devices if d.shootable and math.hypot(d.x-x, d.y-y) <= 34), None)
        if receiver is None:
            return False
        self._trace_light()
        if receiver.id not in self.lit_receivers:
            self.last_hint = "The seedshot cannot reach this prism: trace the complete light route first."
            return True
        self.states[receiver.id] = True
        self._refresh_plates()
        self.last_hint = f"{receiver.id.replace('-', ' ').title()} is charged by the routed beam."
        return True

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window

    def sonar(self, player: Player) -> None:
        radius = float(self.definition.get("sonarRange", 820))
        found = [d for d in self.devices if d.hidden and math.hypot(d.x-player.center_x, d.y-player.center_y) <= radius]
        self.revealed.update(d.id for d in found)
        self.last_hint = (f"Sonar reveals {len(found)} hidden Echo signature(s)." if found
                          else "Sonar ripples through the Echo; search nearby for hidden signatures.")



class EchoEncounter:
    """Runs any empowered Echo guardian rule engine against Pygame player/projectile state."""

    def __init__(self, stage: int, arena: tuple[float, float, float, float], difficulty: str = "easy") -> None:
        _validate_echo_stage(stage)
        if type(difficulty) is not str or difficulty not in ("easy", "hard", "explorer"):
            raise ValueError(f"Unknown Echo difficulty: {difficulty}")
        x, y, w, h = _validate_echo_arena(arena)
        self.stage = stage
        self.arena = {"x": x, "y": y, "w": w, "h": h}
        raw = create_final_level() if stage == 8 else create_bonus_level(stage)
        self.difficulty = difficulty
        self.boss = create_boss(str(raw["boss"]["id"]), self.arena, difficulty)
        self.projectiles: list[BonusProjectile] = []
        # Each encounter owns its random stream so a resume can continue the same AI sequence.
        self.rng = random.Random()

    @property
    def defeated(self) -> bool:
        return self.boss.defeated and self.boss.defeat_timer <= 0

    @property
    def name(self) -> str:
        return self.boss.defn["name"]

    def update(
        self, dt: float, player: Player | tuple[Player, ...], shots: list[Projectile],
        world_width: float, world_height: float, *, window_open: bool = True,
    ) -> list[tuple[str, Player]]:
        """Advance the guardian against both divers and return actor-owned hits."""
        if (
            type(dt) not in (int, float) or not math.isfinite(dt) or dt < 0
            or type(world_width) not in (int, float) or not math.isfinite(world_width) or world_width <= 0
            or type(world_height) not in (int, float) or not math.isfinite(world_height) or world_height <= 0
            or type(window_open) is not bool or not isinstance(shots, list)
        ):
            raise ValueError("Echo encounter update requires finite non-negative delta, positive world bounds and typed inputs.")
        dt = min(float(dt), 0.25)
        players = player if isinstance(player, (tuple, list)) else (player,)
        if len(players) > 2 or any(actor is not None and not isinstance(actor, Player) for actor in players):
            raise ValueError("Echo encounter accepts at most two Player actors.")
        players = tuple(actor for actor in players if actor is not None)
        if not players:
            return []
        if any(not isinstance(shot, Projectile) for shot in shots):
            raise ValueError("Echo encounter shots must be Projectile records.")
        # Guardian targeting follows the nearest active diver, like campaign bosses.
        centre_x = self.boss.x + self.boss.w / 2
        centre_y = self.boss.y + self.boss.h / 2
        target = min(players, key=lambda actor: math.hypot(actor.center_x - centre_x, actor.center_y - centre_y))
        player_shots = [
            {"x": p.x, "y": p.y, "vx": p.vx, "vy": p.vy,
             "radius": p.radius, "damage": p.damage, "consumed": not p.alive}
            for p in shots if p.alive
        ]

        def fire(x: float, y: float, vx: float, vy: float, opts: dict) -> None:
            if self.difficulty == "explorer":
                return
            self.projectiles.append(BonusProjectile(
                x, y, vx, vy, int(opts.get("damage", 1)), float(opts.get("gravity", 0)),
                _colour(str(opts.get("color", "#ff9d73"))), float(opts.get("radius", 6)),
                float(opts.get("ttl", 5)),
            ))

        api = BossApi(
            fire_projectile=fire,
            player_bounds={"x": target.x, "y": target.y, "w": target.width, "h": target.height},
            arena=self.arena, rng=self.rng.random,
            player_projectiles=player_shots, window_open=window_open,
        )
        update_boss(self.boss, dt, api)
        if self.difficulty == "explorer":
            self.projectiles.clear()
        shot_index = 0
        for p in shots:
            if not p.alive:
                continue
            if shot_index < len(player_shots) and player_shots[shot_index]["consumed"]:
                p.alive = False
            shot_index += 1

        hits: list[tuple[str, Player]] = []
        for projectile in self.projectiles:
            if not projectile.alive:
                continue
            projectile.ttl -= dt
            projectile.vy += projectile.gravity * dt
            projectile.x += projectile.vx * dt
            projectile.y += projectile.vy * dt
            if (projectile.ttl <= 0 or projectile.x < 0 or projectile.x > world_width
                    or projectile.y < 0 or projectile.y > world_height):
                projectile.alive = False
                continue
            for actor in players:
                if (actor.invulnerability_seconds <= 0
                        and actor.x < projectile.x + projectile.radius
                        and actor.x + actor.width > projectile.x - projectile.radius
                        and actor.y < projectile.y + projectile.radius
                        and actor.y + actor.height > projectile.y - projectile.radius):
                    projectile.alive = False
                    hits.append(("Echo guardian projectile", actor))
                    break
        self.projectiles = [p for p in self.projectiles if p.alive]
        return hits

    def resume_state(self) -> dict[str, Any]:
        """Return JSON-safe guardian AI and in-flight projectile state."""
        boss = self.boss
        return {
            "stage": self.stage,
            "boss": {
                "id": boss.id, "x": boss.x, "y": boss.y, "w": boss.w, "h": boss.h,
                "health": boss.health, "max_health": boss.max_health, "world": boss.world,
                "vx": boss.vx, "vy": boss.vy, "dir": boss.dir,
                "attack_timer": boss.attack_timer, "dash_state": copy.deepcopy(boss.dash_state),
                "phase": boss.phase, "defeated": boss.defeated,
                "defeat_timer": boss.defeat_timer, "hit_flash": boss.hit_flash,
                "bonus": copy.deepcopy(boss.bonus),
            },
            "projectiles": [
                {"x": item.x, "y": item.y, "vx": item.vx, "vy": item.vy,
                 "damage": item.damage, "gravity": item.gravity, "colour": list(item.colour),
                 "radius": item.radius, "ttl": item.ttl, "alive": item.alive}
                for item in self.projectiles
            ],
            "rng_state": _state_as_lists(self.rng.getstate()),
        }

    def validate_resume_state(self, state: Any) -> bool:
        """Validate an Echo snapshot against this exact stage, guardian and difficulty."""
        if not isinstance(state, dict) or set(state) != {"stage", "boss", "projectiles", "rng_state"}:
            return False
        if type(state["stage"]) is not int or state["stage"] != self.stage:
            return False
        saved = state["boss"]
        fields = {
            "id", "x", "y", "w", "h", "health", "max_health", "world", "vx", "vy",
            "dir", "attack_timer", "dash_state", "phase", "defeated", "defeat_timer",
            "hit_flash", "bonus",
        }
        if not isinstance(saved, dict) or set(saved) != fields or saved.get("id") != self.boss.id:
            return False
        numeric = ("x", "y", "w", "h", "health", "max_health", "vx", "vy",
                   "attack_timer", "defeat_timer", "hit_flash")
        if any(type(saved.get(key)) not in (int, float) or not math.isfinite(saved[key]) for key in numeric):
            return False
        if (saved["w"] != self.boss.w or saved["h"] != self.boss.h
                or saved["max_health"] != self.boss.max_health
                or saved["world"] != self.boss.world
                or not 0 <= saved["health"] <= saved["max_health"]
                or saved["defeat_timer"] < 0 or saved["hit_flash"] < 0
                or saved["attack_timer"] < 0
                or (saved["defeated"] != (saved["health"] == 0))
                or (not saved["defeated"] and saved["defeat_timer"] != 0)
                or (saved["phase"] == 1 and saved["health"] <= saved["max_health"] / 2)
                or (saved["phase"] == 2 and saved["health"] > saved["max_health"] / 2)
                or type(saved["world"]) is not int
                or type(saved["dir"]) is not int or saved["dir"] not in (-1, 1)
                or type(saved["phase"]) is not int or saved["phase"] not in (1, 2)
                or type(saved["defeated"]) is not bool):
            return False
        dash = saved["dash_state"]
        if dash is not None and (
            not isinstance(dash, dict) or set(dash) != {"phase", "timer"}
            or dash.get("phase") not in ("telegraph", "dashing")
            or type(dash.get("timer")) not in (int, float)
            or not math.isfinite(dash["timer"]) or dash["timer"] < 0
        ):
            return False
        if not isinstance(saved["bonus"], dict) or not validate_bonus_state(self.boss, saved["bonus"]):
            return False
        projectiles = state["projectiles"]
        if not isinstance(projectiles, list) or len(projectiles) > 256:
            return False
        projectile_fields = {"x", "y", "vx", "vy", "damage", "gravity", "colour", "radius", "ttl", "alive"}
        for item in projectiles:
            if not isinstance(item, dict) or set(item) != projectile_fields:
                return False
            if any(type(item.get(key)) not in (int, float) or not math.isfinite(item[key])
                   for key in ("x", "y", "vx", "vy", "gravity", "radius", "ttl")):
                return False
            if (item["radius"] <= 0 or item["radius"] > 64
                    or item["ttl"] <= 0 or item["ttl"] > 30
                    or any(abs(item[key]) > 10000 for key in ("x", "y", "vx", "vy", "gravity"))
                    or type(item["damage"]) is not int or not 0 <= item["damage"] <= 99
                    or item["alive"] is not True
                    or not isinstance(item["colour"], list) or len(item["colour"]) != 3
                    or any(type(channel) is not int or not 0 <= channel <= 255 for channel in item["colour"])):
                return False
        rng_state = state["rng_state"]
        if (not isinstance(rng_state, list) or len(rng_state) != 3
                or type(rng_state[0]) is not int or rng_state[0] != 3
                or not isinstance(rng_state[1], list) or not 1 <= len(rng_state[1]) <= 2048
                or any(type(value) is not int or not 0 <= value <= 0xFFFFFFFF
                       for value in rng_state[1])
                or (rng_state[2] is not None and
                    (type(rng_state[2]) not in (int, float) or not math.isfinite(rng_state[2])))):
            return False
        try:
            probe = random.Random()
            probe.setstate(_state_as_tuples(rng_state))
        except (TypeError, ValueError, OverflowError):
            return False
        return True

    def restore_resume_state(self, state: dict[str, Any]) -> None:
        """Restore validated boss state without replaying encounter start effects."""
        if not self.validate_resume_state(state):
            raise ValueError("Invalid Echo guardian resume state.")
        saved = state["boss"]
        for key in ("x", "y", "w", "h", "health", "max_health", "world", "vx", "vy",
                    "dir", "attack_timer", "phase", "defeated", "defeat_timer", "hit_flash"):
            setattr(self.boss, key, saved[key])
        self.boss.dash_state = copy.deepcopy(saved["dash_state"])
        self.boss.bonus = copy.deepcopy(saved["bonus"])
        self.projectiles = [
            BonusProjectile(
                item["x"], item["y"], item["vx"], item["vy"], item["damage"],
                item["gravity"], tuple(item["colour"]), item["radius"], item["ttl"], item["alive"],
            )
            for item in state["projectiles"]
        ]
        self.rng.setstate(_state_as_tuples(state["rng_state"]))

    @classmethod
    def validate_stage_snapshot(cls, stage: int, difficulty: str, state: Any) -> bool:
        """Validate without mutating a live game, using the authored Echo arena."""
        try:
            world = create_echo_world(stage)
            floor = next(platform for platform in reversed(world.platforms) if not platform.one_way)
            arena = (floor.x, floor.y, floor.width, 210.0)
            return cls(stage, arena, difficulty).validate_resume_state(state)
        except (StopIteration, TypeError, ValueError, KeyError, IndexError):
            return False

    def hud(self):
        return bonus_hud(self.boss)


def _state_as_lists(value):
    if isinstance(value, tuple):
        return [_state_as_lists(item) for item in value]
    if isinstance(value, list):
        return [_state_as_lists(item) for item in value]
    return value


def _state_as_tuples(value):
    if isinstance(value, list):
        return tuple(_state_as_tuples(item) for item in value)
    if isinstance(value, tuple):
        return tuple(_state_as_tuples(item) for item in value)
    return value
