"""Drifting Ice Fields puzzle for campaign level 14.

Authored devices, dependencies, floe stops, current fields and optional light
network are transcribed from src/worlds/puzzle-data.js (level 14). The current
Python port retains the authored two-stop floe interaction; continuous rigid-body
buoyancy, angular drift and water-volume simulation remain a parity gap.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice

LEVEL_FOURTEEN_REQUIRED = (
    ("west-floe", 1), ("west-mooring", True), ("west-current-valve", True),
    ("middle-floe", 1), ("middle-mooring", True), ("middle-current-valve", True),
    ("east-floe", 1), ("east-mooring", True), ("east-current-valve", True),
)

@dataclass(frozen=True, slots=True)
class IceFloe:
    id: str
    start_x: float
    target_x: float
    y: float
    width: float
    height: float

FLOES = (
    IceFloe("west-floe", 900, 1220, 345, 58, 48),
    IceFloe("middle-floe", 2200, 2520, 345, 58, 48),
    IceFloe("east-floe", 3500, 3820, 345, 58, 48),
)
ICE_CURRENTS = (
    (1280.0, 285.0, 340.0, 175.0, 90.0, "west-current-valve"),
    (2580.0, 285.0, 240.0, 175.0, 90.0, "middle-current-valve"),
    (4180.0, 285.0, 420.0, 175.0, 100.0, "east-current-valve"),
)

class LevelFourteenPuzzle:
    """Moor three floes in sequence to establish the three ice crossings."""

    interaction_radius = 112.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "west-floe": 0, "west-mooring": False, "west-current-valve": False,
            "middle-floe": 0, "middle-mooring": False, "middle-current-valve": False,
            "east-floe": 0, "east-mooring": False, "east-current-valve": False,
            "refraction-mirror": 0, "ice-cyan-receiver": False,
            "ice-amber-receiver": False,
        }
        self.devices = (
            PuzzleDevice("west-floe", 900, 345, "Push the western floe"),
            PuzzleDevice("west-mooring", 1220, 345, "Western floe mooring"),
            PuzzleDevice("west-current-valve", 1690, 340, "Open western crossing current"),
            PuzzleDevice("middle-floe", 2200, 345, "Push the middle floe"),
            PuzzleDevice("middle-mooring", 2520, 345, "Middle floe mooring"),
            PuzzleDevice("middle-current-valve", 2860, 340, "Open middle crossing current"),
            PuzzleDevice("east-floe", 3500, 345, "Push the eastern floe"),
            PuzzleDevice("east-mooring", 3820, 345, "Eastern floe mooring"),
            PuzzleDevice("east-current-valve", 4100, 340, "Open eastern crossing current"),
            PuzzleDevice("refraction-mirror", 3000, 300, "Optional refraction mirror"),
            PuzzleDevice("ice-cyan-receiver", 4400, 210, "Optional cyan ice receiver"),
            PuzzleDevice("ice-amber-receiver", 4400, 390, "Optional amber ice receiver"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.beam_segments: list[dict[str, object]] = []
        self.update(0.0)

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_FOURTEEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_FOURTEEN_REQUIRED), len(LEVEL_FOURTEEN_REQUIRED)

    def floe_position(self, floe_id: str) -> tuple[float, float]:
        floe = next(item for item in FLOES if item.id == floe_id)
        return (floe.target_x if self.states[floe_id] else floe.start_x), floe.y

    def _refresh_moorings(self) -> None:
        for side in ("west", "middle", "east"):
            floe_id = f"{side}-floe"
            self.states[f"{side}-mooring"] = self.states[floe_id] == 1

    def _unmet(self, device_id: str) -> str | None:
        requirements = {
            "west-current-valve": ("west-mooring", "Moor the western floe before opening its crossing current."),
            "middle-floe": ("west-current-valve", "Open the western crossing current before moving the middle floe."),
            "middle-current-valve": ("middle-mooring", "Moor the middle floe before opening its crossing current."),
            "east-floe": ("middle-current-valve", "Open the middle crossing current before moving the eastern floe."),
            "east-current-valve": ("east-mooring", "Moor the eastern floe before opening the final crossing current."),
        }
        requirement = requirements.get(device_id)
        if requirement and not self.states[requirement[0]]:
            return requirement[1]
        return None

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best, distance = None, self.interaction_radius
        for device in self.devices:
            if device.id.endswith("-mooring") or device.id.endswith("-receiver"):
                continue
            if device.id.endswith("-floe") and self.states[device.id] == 1:
                continue
            if device.id.endswith("-current-valve") and self.states[device.id]:
                continue
            if device.id == "refraction-mirror" and self.states[device.id] == 1:
                continue
            x, y = (self.floe_position(device.id) if device.id.endswith("-floe") else (device.x, device.y))
            candidate = math.hypot(player.center_x - x, player.center_y - y)
            if candidate <= distance:
                best, distance = device, candidate
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Moor the three ice floes in sequence and open each crossing current."
            return self.last_hint
        key = device.id
        blocked = self._unmet(key)
        if blocked:
            self.last_hint = blocked
            return blocked
        if key.endswith("-floe"):
            self.states[key] = 1
            side = key.removesuffix("-floe")
            self._refresh_moorings()
            self.last_hint = f"The {side} floe reaches its mooring. The crossing is secured."
        elif key.endswith("-current-valve"):
            self.states[key] = True
            self.last_hint = f"The {key.removesuffix('-current-valve')} ice current begins to flow."
        else:
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = "The optional refraction mirror aligns." if self.states[key] == 1 else f"Refraction mirror orientation {self.states[key]}; align it to 1."
        self.update(0.0)
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        for x, y, width, height, vx, device_id in ICE_CURRENTS:
            if self.states[device_id] and player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y:
                player.current_flow_x = vx
                break

    def _refresh_light_network(self) -> None:
        self.states["ice-cyan-receiver"] = self.states["refraction-mirror"] == 1
        self.states["ice-amber-receiver"] = self.states["refraction-mirror"] == 1
        self.beam_segments = [{
            "from": (2600.0, 210.0), "to": (3000.0, 300.0),
            "colour": "#e8fbff", "width": 7.0, "harmful": False, "source": "ice-side lantern",
        }]
        if self.states["refraction-mirror"] == 1:
            self.beam_segments.extend((
                {"from": (3000.0, 300.0), "to": (3400.0, 300.0), "colour": "#d8f6ff", "width": 7.0, "harmful": False, "source": "refraction mirror"},
                {"from": (3400.0, 300.0), "to": (4400.0, 210.0), "colour": "#62e7ff", "width": 5.0, "harmful": False, "source": "cyan ice prism"},
                {"from": (3400.0, 300.0), "to": (4400.0, 390.0), "colour": "#ffb45e", "width": 5.0, "harmful": False, "source": "amber ice prism"},
            ))

    def update(self, dt: float) -> None:
        self._refresh_moorings()
        self._refresh_light_network()
