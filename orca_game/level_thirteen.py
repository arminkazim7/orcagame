"""Frozen Labyrinth optical puzzle for campaign level 13.

Puzzle device positions, light sources, mirror normals, prism outputs, receiver
locations and objective requirements are transcribed from puzzle-data.js.


Requirements: OG-L13-001, OG-L13-002, OG-L13-003.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice

LEVEL_THIRTEEN_REQUIRED = (
    ("shore-mirror", 1),
    ("blue-mirror", 3),
    ("hidden-frost-receiver", True),
    ("aurora-mirror", 2),
    ("shore-prism", True),
    ("shore-ice-prism", True),
    ("frost-prism", True),
    ("aurora-prism", True),
)

# Authored under-ice breathing holes. These rectangles share stable source
# geometry with the Arctic surface openings and are exported by the campaign
# importer as the Level 13 breath profile.
BREATH_HOLES = (
    (385.0, 70.0, 190.0, 180.0),
    (1415.0, 70.0, 190.0, 180.0),
    (2485.0, 70.0, 190.0, 180.0),
    (3595.0, 70.0, 190.0, 180.0),
    (4375.0, 70.0, 190.0, 180.0),
)

@dataclass(frozen=True, slots=True)
class IceMirror:
    device_id: str
    x: float
    y: float
    target: int
    normal: tuple[float, float]
    output: tuple[float, float]

MIRRORS = (
    IceMirror("shore-mirror", 700.0, 340.0, 1, (-0.107, 0.994), (1450.0, 340.0)),
    IceMirror("blue-mirror", 2130.0, 335.0, 3, (-0.085, 0.996), (2920.0, 335.0)),
    IceMirror("aurora-mirror", 3980.0, 335.0, 2, (-0.056, 0.998), (4500.0, 335.0)),
)

class LevelThirteenPuzzle:
    """Three reflected light paths, two-way shore refraction and receiver logic."""

    interaction_radius = 112.0
    sonar_range = 900.0
    max_air = 100.0
    air_drain_per_second = 4.0
    air_refill_per_second = 40.0
    air_warning_at = 30.0
    air_grace_seconds = 5.0
    air_damage_interval_seconds = 2.5

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "shore-mirror": 0,
            "blue-mirror": 0,
            "hidden-frost-receiver": False,
            "aurora-mirror": 0,
            "shore-prism": False,
            "shore-ice-prism": False,
            "frost-prism": False,
            "aurora-prism": False,
        }
        self.devices = (
            PuzzleDevice("shore-mirror", 700, 340, "Shore ice mirror"),
            PuzzleDevice("blue-mirror", 2130, 335, "Blue cavern mirror"),
            PuzzleDevice("hidden-frost-receiver", 2820, 330, "Hidden frost receiver", hidden=True),
            PuzzleDevice("aurora-mirror", 3980, 335, "Aurora mirror"),
            PuzzleDevice("shore-prism", 2100, 220, "Cyan shore prism"),
            PuzzleDevice("shore-ice-prism", 2100, 460, "Amber shore prism"),
            PuzzleDevice("frost-prism", 2920, 335, "Frost prism"),
            PuzzleDevice("aurora-prism", 4500, 335, "Aurora prism"),
        )
        self.revealed: set[str] = set()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.beam_segments: list[dict[str, object]] = []
        self._refresh_light_network()

    @staticmethod
    def _same_typed_state(actual: object, expected: object) -> bool:
        """Prevent bool/int aliasing in authored puzzle state."""
        return type(actual) is type(expected) and actual == expected

    @property
    def completed(self) -> bool:
        return all(
            self._same_typed_state(self.states[key], expected)
            for key, expected in LEVEL_THIRTEEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._same_typed_state(self.states[key], value)
                for key, value in LEVEL_THIRTEEN_REQUIRED
            ),
            len(LEVEL_THIRTEEN_REQUIRED),
        )

    def _dependencies_met(self, device_id: str) -> bool:
        if device_id == "blue-mirror":
            return (
                self._same_typed_state(self.states["shore-prism"], True)
                and self._same_typed_state(self.states["shore-ice-prism"], True)
            )
        if device_id == "hidden-frost-receiver":
            return all((
                self._same_typed_state(self.states["shore-mirror"], 1),
                self._same_typed_state(self.states["shore-prism"], True),
                self._same_typed_state(self.states["shore-ice-prism"], True),
                self._same_typed_state(self.states["blue-mirror"], 3),
                self._same_typed_state(self.states["frost-prism"], True),
            ))
        if device_id == "aurora-mirror":
            return self._same_typed_state(
                self.states["hidden-frost-receiver"], True
            )
        return True

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in ("shore-prism", "shore-ice-prism", "frost-prism", "aurora-prism"):
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            if (
                device.id == "hidden-frost-receiver"
                and self._same_typed_state(self.states[device.id], True)
            ):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Align the shore mirror to split cyan and amber light, then route the blue and aurora beams."
            return self.last_hint
        key = device.id
        if key in ("blue-mirror", "aurora-mirror", "hidden-frost-receiver") and not self._dependencies_met(key):
            self.last_hint = {
                "blue-mirror": "Route both cyan and amber branches into the shore receivers before turning the blue cavern mirror.",
                "hidden-frost-receiver": "Route both shore wavelengths, align the blue mirror and light the frost prism before activating the receiver.",
                "aurora-mirror": "Activate the frost receiver before focusing the aurora mirror.",
            }[key]
            return self.last_hint
        if key in ("shore-mirror", "blue-mirror", "aurora-mirror"):
            current = self.states[key]
            if type(current) is not int or current not in range(4):
                current = 0
            self.states[key] = (current + 1) % 4
            target = next(item.target for item in MIRRORS if item.device_id == key)
            self.last_hint = f"{device.label} aligned." if self.states[key] == target else f"{device.label} orientation {self.states[key]}. Keep rotating to {target}."
        elif key == "hidden-frost-receiver":
            self.states[key] = True
            self.last_hint = "The hidden frost receiver activates. The aurora mirror is now unlocked."
        self._refresh_light_network()
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 2820.0, player.center_y - 330.0)
        if (
            distance <= self.sonar_range
            and not self._same_typed_state(
                self.states["hidden-frost-receiver"], True
            )
        ):
            self.revealed.add("hidden-frost-receiver")
            self.last_hint = "SONAR REVEAL — Hidden frost receiver detected beyond the blue cavern."
        else:
            self.last_hint = "Sonar traces the cyan, amber and aurora light routes."
        return tuple(self.revealed)

    @staticmethod
    def _segment(start: tuple[float, float], end: tuple[float, float], colour: str, source: str, width: float = 6.0) -> dict[str, object]:
        return {"from": start, "to": end, "colour": colour, "width": width, "harmful": False, "source": source}

    @staticmethod
    def _reflected_direction(direction: tuple[float, float], normal: tuple[float, float]) -> tuple[float, float]:
        magnitude = math.hypot(*direction) or 1.0
        dx, dy = direction[0] / magnitude, direction[1] / magnitude
        nx, ny = normal
        normal_length = math.hypot(nx, ny) or 1.0
        nx, ny = nx / normal_length, ny / normal_length
        dot = dx * nx + dy * ny
        rx, ry = dx - 2 * dot * nx, dy - 2 * dot * ny
        reflected_length = math.hypot(rx, ry) or 1.0
        return rx / reflected_length, ry / reflected_length

    def _refresh_light_network(self) -> None:
        self.beam_segments = []
        shore = next(item for item in MIRRORS if item.device_id == "shore-mirror")
        blue = next(item for item in MIRRORS if item.device_id == "blue-mirror")
        aurora = next(item for item in MIRRORS if item.device_id == "aurora-mirror")

        self.beam_segments.append(self._segment((180.0, 225.0), (shore.x, shore.y), "#e8fbff", "shore lantern", 7))
        shore_aligned = self._same_typed_state(
            self.states["shore-mirror"], shore.target
        )
        self.states["shore-prism"] = bool(shore_aligned)
        self.states["shore-ice-prism"] = bool(shore_aligned)
        if shore_aligned:
            self._reflected_direction((520.0, 115.0), shore.normal)
            self.beam_segments.append(self._segment((shore.x, shore.y), (1450.0, 340.0), "#e8fbff", "shore ice mirror", 7))
            self.beam_segments.append(self._segment((1450.0, 340.0), (2100.0, 220.0), "#62e7ff", "shore refraction · cyan", 5))
            self.beam_segments.append(self._segment((1450.0, 340.0), (2100.0, 460.0), "#ffb45e", "shore refraction · amber", 5))

        self.beam_segments.append(self._segment((1500.0, 225.0), (blue.x, blue.y), "#d8f6ff", "blue lantern", 7))
        blue_aligned = (
            self._same_typed_state(self.states["blue-mirror"], blue.target)
            and self._same_typed_state(self.states["shore-prism"], True)
            and self._same_typed_state(self.states["shore-ice-prism"], True)
        )
        self.states["frost-prism"] = blue_aligned
        if blue_aligned:
            self._reflected_direction((630.0, 110.0), blue.normal)
            self.beam_segments.append(self._segment((blue.x, blue.y), blue.output, "#9eeaff", "blue cavern mirror", 7))

        self.beam_segments.append(self._segment((3000.0, 225.0), (aurora.x, aurora.y), "#e8fbff", "aurora lantern", 7))
        aurora_aligned = (
            self._same_typed_state(self.states["aurora-mirror"], aurora.target)
            and self._same_typed_state(
                self.states["hidden-frost-receiver"], True
            )
        )
        self.states["aurora-prism"] = aurora_aligned
        if aurora_aligned:
            self._reflected_direction((980.0, 110.0), aurora.normal)
            self.beam_segments.append(self._segment((aurora.x, aurora.y), aurora.output, "#d5faff", "aurora mirror", 7))

    def update(self, dt: float) -> None:
        self._refresh_light_network()

