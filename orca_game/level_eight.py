"""Vent Labyrinth puzzle logic transcribed from puzzle-data.js level 8.

Requirements: OG-L08-001.
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_EIGHT_REQUIRED = (
    ("basalt-baffle-a", 1),
    ("basalt-baffle-b", 3),
    ("crystal-regulator", True),
    ("rift-vent", 2),
)


@dataclass(frozen=True, slots=True)
class EchoSurface:
    id: str
    x: float
    y: float
    width: float
    height: float
    material: str


@dataclass(frozen=True, slots=True)
class VentCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    device_id: str
    active_value: bool | int


LEVEL_EIGHT_ECHO_SURFACES = (
    EchoSurface("vent-maze-basalt", 1020, 250, 110, 160, "absorbing"),
    EchoSurface("vent-hollow-channel", 1540, 245, 140, 155, "hollow"),
    EchoSurface("regulator-stone-return", 2860, 255, 100, 145, "stone"),
)

LEVEL_EIGHT_CURRENTS = (
    VentCurrent(560, 280, 850, 180, 110, 0, "basalt-baffle-a", 1),
    VentCurrent(1850, 280, 850, 180, -120, 0, "basalt-baffle-b", 3),
    VentCurrent(3000, 280, 850, 180, 135, 0, "crystal-regulator", True),
)


class LevelEightPuzzle:
    """Four-device objective, authored current corridors and sonar surfaces."""

    interaction_radius = 112.0
    sonar_range = 820.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "basalt-baffle-a": 0,
            "basalt-baffle-b": 0,
            "crystal-regulator": False,
            "rift-vent": 0,
        }
        self.devices = (
            PuzzleDevice("basalt-baffle-a", 780, 340, "First basalt baffle"),
            PuzzleDevice("basalt-baffle-b", 2180, 340, "Second basalt baffle"),
            PuzzleDevice("crystal-regulator", 3300, 330, "Activate the crystal regulator"),
            PuzzleDevice("rift-vent", 4080, 340, "Final vent deflector"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.revealed_surfaces: set[str] = set()
        self.last_echoes: tuple[tuple[str, str, float], ...] = ()

    @staticmethod
    def _matches_state(value: object, expected: bool | int) -> bool:
        """Prevent bool/int subtype equality from satisfying authored states."""
        return type(value) is type(expected) and value == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_EIGHT_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_EIGHT_REQUIRED
        )
        return solved, len(LEVEL_EIGHT_REQUIRED)

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a basalt baffle, the crystal regulator or the vent deflector."
            return self.last_hint

        if device.id == "crystal-regulator":
            self.states[device.id] = True
            self.last_hint = "Crystal regulator activated. The third current is flowing."
        else:
            current_state = self.states[device.id]
            if type(current_state) is not int or current_state not in (0, 1, 2, 3):
                self.last_hint = f"{device.label} has an invalid saved orientation."
                return self.last_hint
            self.states[device.id] = (current_state + 1) % 4
            target = dict(LEVEL_EIGHT_REQUIRED)[device.id]
            position = int(self.states[device.id])
            self.last_hint = (
                f"{device.label}: position {position}."
                if position == target
                else f"{device.label}: position {position}. Align it to position {target}."
            )
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        for current in LEVEL_EIGHT_CURRENTS:
            if not self._matches_state(self.states[current.device_id], current.active_value):
                continue
            if (
                current.x <= player.center_x <= current.x + current.width
                and current.y <= player.center_y <= current.y + current.height
            ):
                player.current_flow_x = current.vx
                player.current_flow_y = current.vy
                return

    def sonar(self, player: Player) -> tuple[str, ...]:
        """Reveal nearby authored surfaces and retain their material echo signatures."""
        origin_x, origin_y = player.center_x, player.center_y
        echoes = []
        newly_revealed = []
        for surface in LEVEL_EIGHT_ECHO_SURFACES:
            centre_x = surface.x + surface.width / 2
            centre_y = surface.y + surface.height / 2
            distance = math.hypot(origin_x - centre_x, origin_y - centre_y)
            if distance <= self.sonar_range:
                echoes.append((surface.id, surface.material, distance))
                if surface.id not in self.revealed_surfaces:
                    self.revealed_surfaces.add(surface.id)
                    newly_revealed.append(surface.id)
        self.last_echoes = tuple(echoes)
        if newly_revealed:
            self.last_hint = "Sonar reveals " + ", ".join(newly_revealed) + "."
        elif echoes:
            self.last_hint = "Sonar returns: " + ", ".join(
                f"{material} ({round(distance)}px)" for _, material, distance in echoes
            ) + "."
        else:
            self.last_hint = "Sonar sweep complete. No echo surfaces in range."
        return tuple(newly_revealed)

    def update(self, delta_time: float) -> None:
        del delta_time
