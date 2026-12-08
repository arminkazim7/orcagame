"""Deep Sea Trench — Dive 2 (Vent Labyrinth) puzzle systems.

The device coordinates, target orientations, current fields and sonar surfaces
mirror the Level 8 record in src/worlds/puzzle-data.js. Optional effects not
defined by that record are intentionally not inferred here.
"""

from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_EIGHT_REQUIRED = (
    ("basalt-baffle-a", 1),
    ("basalt-baffle-b", 3),
    ("crystal-regulator", True),
    ("rift-vent", 2),
)

# (id, x, y, width, height, material), copied from the authored puzzle record.
LEVEL_EIGHT_ECHO_SURFACES = (
    ("vent-maze-basalt", 1020.0, 250.0, 110.0, 160.0, "absorbing"),
    ("vent-hollow-channel", 1540.0, 245.0, 140.0, 155.0, "hollow"),
    ("regulator-stone-return", 2860.0, 255.0, 100.0, 145.0, "stone"),
)

# (x, y, width, height, horizontal velocity, vertical velocity, device, value)
LEVEL_EIGHT_CURRENTS = (
    (560.0, 280.0, 850.0, 180.0, 110.0, 0.0, "basalt-baffle-a", 1),
    (1850.0, 280.0, 850.0, 180.0, -120.0, 0.0, "basalt-baffle-b", 3),
    (3000.0, 280.0, 850.0, 180.0, 135.0, 0.0, "crystal-regulator", True),
)


class LevelEightPuzzle:
    """Four-device Vent Labyrinth objective with authored currents and sonar returns."""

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
        self.last_echoes: tuple[dict[str, object], ...] = ()

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_EIGHT_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(self.states[key] == expected for key, expected in LEVEL_EIGHT_REQUIRED)
        return solved, len(LEVEL_EIGHT_REQUIRED)

    def _interactive(self, device: PuzzleDevice) -> bool:
        key = device.id
        if key == "crystal-regulator":
            return not bool(self.states[key])
        target = dict(LEVEL_EIGHT_REQUIRED)[key]
        return self.states[key] != target

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if not self._interactive(device):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best = device
                best_distance = distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to an unaligned baffle, the crystal regulator or the final vent deflector."
            return self.last_hint

        key = device.id
        if key == "crystal-regulator":
            self.states[key] = True
            self.last_hint = "The crystal regulator is active. The eastern current is flowing."
        else:
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = f"{device.label} rotated to position {self.states[key]}."
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        cx, cy = player.center_x, player.center_y
        for x, y, width, height, vx, vy, device_id, expected in LEVEL_EIGHT_CURRENTS:
            if self.states[device_id] != expected:
                continue
            if x <= cx <= x + width and y <= cy <= y + height:
                player.current_flow_x = vx
                player.current_flow_y = vy
                return

    def sonar(self, player: Player) -> tuple[dict[str, object], ...]:
        """Return authored echo surfaces within sonar range; material is descriptive."""
        origin_x, origin_y = player.center_x, player.center_y
        echoes = []
        for surface_id, x, y, width, height, material in LEVEL_EIGHT_ECHO_SURFACES:
            centre_x, centre_y = x + width / 2, y + height / 2
            distance = math.hypot(origin_x - centre_x, origin_y - centre_y)
            if distance <= self.sonar_range:
                echoes.append({
                    "surface_id": surface_id,
                    "material": material,
                    "distance": distance,
                })
        self.last_echoes = tuple(echoes)
        if echoes:
            materials = ", ".join(str(echo["material"]) for echo in echoes)
            self.last_hint = f"Sonar returns: {materials}."
        else:
            self.last_hint = "Sonar sweep complete. No authored echo surfaces are in range."
        return self.last_echoes
