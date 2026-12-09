"""Runtime adapters for the seven Echo stages and the Convergence finale.

The adapter deliberately keeps the original bonus rule engine as the source of
truth while translating its plain-data world and projectile APIs to Pygame.
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from pathlib import Path
import sys
from typing import Any

# Source-tree execution from ports/pygame and installed package execution both work.
_REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
if (_REPOSITORY_ROOT / "orca_bonus").is_dir() and str(_REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPOSITORY_ROOT))

from orca_bonus import create_bonus_level, create_final_level
from orca_bonus.bosses import BossApi, bonus_hud, create_boss, update_boss

from .models import Platform, Player, Projectile
from .world import CampaignLevel, Collectible, Decoration, EnemySpawnPoint, Hazard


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


def create_echo_world(index: int = 1) -> CampaignLevel:
    """Convert any Echo level-builder output to the Pygame world's typed records."""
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
        self.index = index
        self.level = create_final_level() if index == 8 else create_bonus_level(index)
        raw = self.level["puzzle"]
        self.definition = raw
        self.devices = [
            BonusDevice(str(d["id"]), float(d["x"]), float(d["y"]),
                        bool(d.get("hidden", False)), d["type"] == "receiver")
            for d in raw["devices"]
        ]
        self.states: dict[str, Any] = {}
        self.objects: dict[str, dict] = {}
        for d in raw["devices"]:
            self.states[d["id"]] = 0 if d["type"] in ("rotate", "polarity", "move") else False
            if d["type"] == "move":
                self.objects[d["id"]] = d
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

    def _requirements_met(self, device: dict) -> bool:
        if device.get("requiresSequence") and self.sequence_index < len(self.sequence):
            return False
        for req in device.get("requiresDevices", ()):
            if self.states.get(req["deviceId"]) != req["value"]:
                return False
        return True

    def _refresh_plates(self) -> None:
        for device in self.definition["devices"]:
            if device["type"] == "plate":
                linked = device.get("linkedObject")
                self.states[device["id"]] = bool(linked and self.states.get(linked) == device.get("target", 1))
            elif device["type"] == "move":
                stops = device.get("stops", ())
                state = int(self.states[device["id"]])
                if stops and state < len(stops):
                    device["x"], device["y"] = float(stops[state]["x"]), float(stops[state]["y"])
                runtime_device = next(item for item in self.devices if item.id == device["id"])
                runtime_device.x, runtime_device.y = float(device["x"]), float(device["y"])

    @property
    def progress(self) -> tuple[int, int]:
        required = self.definition["required"]
        done = sum(self.states.get(item["deviceId"]) == item["value"] for item in required)
        return done, len(required)

    @property
    def completed(self) -> bool:
        return self.progress[0] == self.progress[1]

    def update(self, dt: float, *_args) -> None:
        self.elapsed += dt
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

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.is_surfing_current = False
        for current in self.definition.get("currents", ()):
            when = current.get("when", {})
            active = True
            if "deviceId" in when:
                active = self.states.get(when["deviceId"]) == when.get("value")
            if "phaseId" in when:
                active = self.phase_active == bool(when.get("active"))
            if active and current["x"] <= player.center_x <= current["x"] + current["w"] and current["y"] <= player.center_y <= current["y"] + current["h"]:
                player.current_flow_x = float(current["vx"])
                player.current_flow_y = float(current["vy"])
                player.is_surfing_current = True
                break

    def nearest(self, player: Player) -> BonusDevice | None:
        candidates = [
            d for d in self.devices
            if (not d.hidden or d.id in self.revealed)
            and math.hypot(d.x - player.center_x, d.y - player.center_y) <= 94
        ]
        self.selected = min(candidates, key=lambda d: math.hypot(d.x-player.center_x, d.y-player.center_y), default=None)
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
            self.states[device.id] = 1 - int(self.states[device.id])
        self.last_interaction_id = device.id
        self._refresh_plates()
        self.last_hint = f"{definition['label']} — {'restored' if self.states[device.id] else 'adjusted'}."
        if self.completed:
            self.last_hint = f"{self.definition.get('title', 'Echo route')} restored. Enter the guardian arena."
        return self.last_hint

    def activate_seedshot_bud(self) -> bool:
        return False

    def activate_projectile(self, x: float, y: float) -> bool:
        receiver = next((d for d in self.devices if d.shootable and math.hypot(d.x-x, d.y-y) <= 34), None)
        if receiver is None:
            return False
        # The source light network only reaches its receiver after every authored
        # mirror is in the matching orientation; seedshots cannot bypass that route.
        network = self.definition.get("lightNetwork", {})
        mirrors = network.get("mirrors", ())
        receivers = network.get("receivers", ())
        receiver_index = next((i for i, item in enumerate(receivers) if item["id"] == receiver.id), 0)
        # Each successive prism is fed by the corresponding prefix of the authored
        # mirror route. Requiring every downstream mirror here deadlocks staged routes
        # whose later mirrors are themselves gated by an earlier prism.
        for mirror in mirrors[:receiver_index + 1]:
            mirror_device = next((item for item in self.definition["devices"]
                                  if item["id"] == mirror["deviceId"]), None)
            target = int(mirror_device.get("target", 0)) if mirror_device else 0
            if int(self.states.get(mirror["deviceId"], -1)) != target:
                self.last_hint = "Align the light-network mirror before charging this prism."
                return True
        self.states[receiver.id] = True
        self._refresh_plates()
        self.last_hint = f"{receiver.id.replace('-', ' ').title()} is lit."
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
        x, y, w, h = arena
        self.stage = stage
        self.arena = {"x": x, "y": y, "w": w, "h": h}
        raw = create_final_level() if stage == 8 else create_bonus_level(stage)
        self.boss = create_boss(str(raw["boss"]["id"]), self.arena, difficulty)
        self.projectiles: list[BonusProjectile] = []

    @property
    def defeated(self) -> bool:
        return self.boss.defeated and self.boss.defeat_timer <= 0

    @property
    def name(self) -> str:
        return self.boss.defn["name"]

    def update(self, dt: float, player: Player, shots: list[Projectile], world_width: float, world_height: float, *, window_open: bool = True) -> list[str]:
        emitted: list[str] = []
        player_shots = [
            {"x": p.x, "y": p.y, "vx": p.vx, "vy": p.vy,
             "radius": p.radius, "damage": p.damage, "consumed": not p.alive}
            for p in shots if p.alive
        ]

        def fire(x: float, y: float, vx: float, vy: float, opts: dict) -> None:
            emitted.append("shot")
            self.projectiles.append(BonusProjectile(
                x, y, vx, vy, int(opts.get("damage", 1)), float(opts.get("gravity", 0)),
                _colour(str(opts.get("color", "#ff9d73"))), float(opts.get("radius", 6)),
                float(opts.get("ttl", 5)),
            ))

        api = BossApi(
            fire_projectile=fire,
            player_bounds={"x": player.x, "y": player.y, "w": player.width, "h": player.height},
            arena=self.arena, player_projectiles=player_shots, window_open=window_open,
        )
        update_boss(self.boss, dt, api)
        shot_index = 0
        for p in shots:
            if not p.alive:
                continue
            if shot_index < len(player_shots) and player_shots[shot_index]["consumed"]:
                p.alive = False
            shot_index += 1

        hits = []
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
            if (player.invulnerability_seconds <= 0
                    and player.x < projectile.x + projectile.radius
                    and player.x + player.width > projectile.x - projectile.radius
                    and player.y < projectile.y + projectile.radius
                    and player.y + player.height > projectile.y - projectile.radius):
                projectile.alive = False
                hits.append("Echo guardian projectile")
        self.projectiles = [p for p in self.projectiles if p.alive]
        return hits

    def hud(self):
        return bonus_hud(self.boss)
