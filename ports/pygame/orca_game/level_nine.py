"""Rift Below puzzle and sonar weakness port for campaign level nine."""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .movable_objects import MovableObjectSet, ObjectSpec
from .puzzle import PuzzleDevice


CRYSTAL_SPEC = ObjectSpec("rift-resonant-crystal", 46, 42, (1740, 1990, 320, 470), ((1800, 335), (1920, 455)), snap_radius=36)


LEVEL_NINE_REQUIRED = (
    ("echo-anchor", True),
    ("current-anchor", True),
    ("light-anchor", True),
    ("rift-resonant-crystal", 1),
)


@dataclass(frozen=True, slots=True)
class RiftEchoSurface:
    id: str
    x: float
    y: float
    width: float
    height: float
    material: str


LEVEL_NINE_ECHO_SURFACES = (
    RiftEchoSurface("rift-solid-return", 1120, 250, 100, 150, "stone"),
    RiftEchoSurface("rift-hollow-return", 1540, 250, 130, 155, "hollow"),
    RiftEchoSurface("rift-sound-wall", 2040, 255, 80, 165, "absorbing"),
)


class LevelNinePuzzle:
    """Three rift anchors, a resonant crystal relay and the Abyss Emperor weakness."""

    interaction_radius = 112.0
    sonar_range = 860.0
    boss_weakness_window_seconds = 1.5
    crystal_stops = ((1800.0, 335.0), (1920.0, 455.0))
    relay_range = 860.0
    current_anchor_position = (2300.0, 455.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "echo-anchor": False,
            "current-anchor": False,
            "light-anchor": False,
            "rift-resonant-crystal": 0,
        }
        self.devices = (
            PuzzleDevice("echo-anchor", 900, 335, "Echo anchor"),
            PuzzleDevice("current-anchor", 2300, 455, "Current anchor", hidden=True),
            PuzzleDevice("light-anchor", 3700, 335, "Light anchor"),
            PuzzleDevice("rift-resonant-crystal", 1800, 335, "Move the rift crystal below the sound wall"),
        )
        self.revealed: set[str] = set()
        self.revealed_surfaces: set[str] = set()
        self.last_echoes: tuple[tuple[str, str, float], ...] = ()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.boss_window_seconds = 0.0
        self.objects = MovableObjectSet((CRYSTAL_SPEC,))
        self.object_positions = self.objects.positions

    @property
    def crystal_position(self) -> tuple[float, float]:
        position = self.object_positions["rift-resonant-crystal"]
        return position["x"], position["y"]

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_NINE_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(self.states[key] == expected for key, expected in LEVEL_NINE_REQUIRED)
        return solved, len(LEVEL_NINE_REQUIRED)

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if self.states[device.id] is True:
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            if device.id == "rift-resonant-crystal" and self.states[device.id] == 1:
                continue
            x, y = self.crystal_position if device.id == "rift-resonant-crystal" else (device.x, device.y)
            distance = math.hypot(player.center_x - x, player.center_y - y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Use sonar to reveal the hidden current anchor, then swim closer to an anchor or the rift crystal."
            return self.last_hint

        if device.id == "rift-resonant-crystal":
            self.last_hint = "Swim into the resonant crystal to push it below the sound wall and complete the relay."
        else:
            self.states[device.id] = True
            self.last_hint = f"{device.label} activated."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        origin_x, origin_y = player.center_x, player.center_y
        newly_revealed = []
        for device in self.devices:
            if not device.hidden or device.id in self.revealed:
                continue
            if math.hypot(origin_x - device.x, origin_y - device.y) <= self.sonar_range:
                self.revealed.add(device.id)
                newly_revealed.append(device.id)

        echoes = []
        for surface in LEVEL_NINE_ECHO_SURFACES:
            centre_x = surface.x + surface.width / 2
            centre_y = surface.y + surface.height / 2
            distance = math.hypot(origin_x - centre_x, origin_y - centre_y)
            if distance <= self.sonar_range:
                echoes.append((surface.id, surface.material, distance))
                if surface.id not in self.revealed_surfaces:
                    self.revealed_surfaces.add(surface.id)
                    newly_revealed.append(surface.id)
        self.last_echoes = tuple(echoes)

        if self.completed:
            self.boss_window_seconds = self.boss_weakness_window_seconds
            self.last_hint = "ABYSS EMPEROR ECHO CORE EXPOSED — FIRE!"
        elif newly_revealed:
            self.last_hint = "Sonar reveals " + ", ".join(newly_revealed) + "."
        elif echoes:
            self.last_hint = "Sonar returns: " + ", ".join(
                f"{material} ({round(distance)}px)" for _, material, distance in echoes
            ) + "."
        else:
            self.last_hint = "Sonar sweep complete. No new anchor or echo surface in range."
        return tuple(newly_revealed)

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def update(self, delta_time: float, player: Player | None = None, partner: Player | None = None) -> None:
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - max(0.0, delta_time))
        self.objects.positions = self.object_positions
        stops = self.objects.step(
            delta_time, (player, partner), {},
            locked=frozenset(("rift-resonant-crystal",)) if self.states["rift-resonant-crystal"] == 1 else frozenset(),
        )
        crystal_state = stops["rift-resonant-crystal"]
        if crystal_state == 1:
            self.states["rift-resonant-crystal"] = 1
            self.states["current-anchor"] = True
            self.revealed.add("current-anchor")
