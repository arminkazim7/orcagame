"""Flooded Archives puzzle port for Sunken Ruins campaign level five."""

from __future__ import annotations

import math

from .models import Player
from .movable_objects import (
    MagneticFieldSpec, ObjectSpec, apply_magnetic_fields, clamp_to_bounds,
    initial_positions, nearest_stop, push_objects,
)
from .puzzle import PuzzleDevice


SUNKEN_RUINS_LEVEL_FIVE_REQUIRED = (
    ("reservoir-gate", True),
    ("west-current-gate", True),
    ("archive-polarity-control", 2),
    ("archive-iron-relic", 1),
    ("archive-magnetic-cradle", True),
    ("east-waterwheel-gate", True),
    ("archive-weight", 2),
    ("archive-cradle", True),
)


RELIC_SPEC = ObjectSpec(
    "archive-iron-relic", 52, 38, (2600, 3060, 305, 420), ((3000, 350), (2600, 350)),
)
RELIC_FIELD = MagneticFieldSpec(
    "archive-relic-field", "archive-polarity-control", 3150, 350, 760, 210, ("archive-iron-relic",),
)
RELIC_CRADLE = (2600.0, 350.0, 126.0, 66.0)  # centre x, centre y, width, height


class LevelFivePuzzle:
    """Port the flooded archive's sluice, magnetic relic and stone-weight route.

    The iron relic is a continuous physics object: swimmers push it, and once the
    west current valve is open the polarity control makes its magnetic field
    attract or repel it, as in the JavaScript source. The stone weight still
    advances between authored stops when interacted with.
    """

    interaction_radius = 112.0
    relic_stops = (3000.0, 2600.0)
    weight_stops = (3860.0, 4050.0, 4250.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "reservoir-gate": False,
            "west-current-gate": False,
            "east-waterwheel-gate": False,
            "archive-weight": 0,
            "archive-cradle": False,
            "archive-polarity-control": 0,
            "archive-iron-relic": 0,
            "archive-magnetic-cradle": False,
        }
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.object_positions = initial_positions((RELIC_SPEC,))

    @property
    def relic_x(self) -> float:
        return self.object_positions["archive-iron-relic"]["x"]

    @property
    def relic_y(self) -> float:
        return self.object_positions["archive-iron-relic"]["y"]

    @property
    def weight_x(self) -> float:
        return self.weight_stops[int(self.states["archive-weight"])]

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        # Put each pressure cradle before its object so the object draws on top.
        return (
            PuzzleDevice("reservoir-gate", 720, 340, "Lower reservoir sluice"),
            PuzzleDevice("west-current-gate", 1900, 340, "Open the west current valve"),
            PuzzleDevice("archive-magnetic-cradle", 2600, 350, "Archive magnetic cradle"),
            PuzzleDevice("archive-iron-relic", self.relic_x, self.relic_y, "Guide the iron relic against the current"),
            PuzzleDevice("archive-polarity-control", 3250, 220, "Switch the archive magnetic polarity"),
            PuzzleDevice("east-waterwheel-gate", 3050, 340, "Open the east waterwheel sluice"),
            PuzzleDevice("archive-cradle", 4250, 350, "Archive pressure cradle"),
            PuzzleDevice("archive-weight", self.weight_x, 350, "Push the stone weight into the east current"),
        )

    @property
    def completed(self) -> bool:
        return all(
            self.states[key] == expected
            for key, expected in SUNKEN_RUINS_LEVEL_FIVE_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        complete = sum(
            self.states[key] == expected
            for key, expected in SUNKEN_RUINS_LEVEL_FIVE_REQUIRED
        )
        return complete, len(SUNKEN_RUINS_LEVEL_FIVE_REQUIRED)

    def update(self, delta_time: float, player: Player | None = None, partner: Player | None = None) -> None:
        """Advance the relic: swimmer pushes, then the polarity field, then state sync."""
        relic = self.object_positions["archive-iron-relic"]
        push_objects(self.object_positions, (RELIC_SPEC,), (player, partner), delta_time)
        if self.states["west-current-gate"]:
            polarity = int(self.states["archive-polarity-control"])
            apply_magnetic_fields(
                self.object_positions, {RELIC_SPEC.id: RELIC_SPEC}, [(RELIC_FIELD, polarity)], delta_time,
            )
        clamp_to_bounds(RELIC_SPEC, relic)
        self.states["archive-iron-relic"] = nearest_stop(RELIC_SPEC, relic)
        cx, cy, width, height = RELIC_CRADLE
        self.states["archive-magnetic-cradle"] = (
            abs(relic["x"] - cx) <= width / 2 and abs(relic["y"] - cy) <= height / 2
        )

    def _is_interactive(self, device: PuzzleDevice) -> bool:
        if device.id in ("archive-magnetic-cradle", "archive-cradle"):
            return False
        if device.id == "archive-iron-relic":
            return self.states[device.id] != 1
        if device.id == "archive-weight":
            return self.states[device.id] != 2
        if device.id in ("reservoir-gate", "west-current-gate", "east-waterwheel-gate"):
            return not bool(self.states[device.id])
        if device.id == "archive-polarity-control":
            return self.states[device.id] != 2
        return False

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if not self._is_interactive(device):
                continue
            distance = math.hypot(
                player.center_x - device.x,
                player.center_y - device.y,
            )
            if distance <= best_distance:
                best = device
                best_distance = distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a sluice, magnetic control or movable archive weight."
            return self.last_hint

        key = device.id
        if key in ("reservoir-gate", "west-current-gate"):
            self.states[key] = True
            self.last_hint = (
                "The reservoir sluice is open. A westbound current now crosses the gallery."
                if key == "reservoir-gate"
                else "The west current valve is open. The magnetic field can now reach the iron relic."
            )
        elif key == "archive-polarity-control":
            self.states[key] = (int(self.states[key]) + 1) % 3
            polarity = int(self.states[key])
            label = ("neutral", "attract", "repel")[polarity]
            self.last_hint = f"Archive magnetic polarity set to {label} ({polarity}/2)."
        elif key == "archive-iron-relic":
            if not self.states["west-current-gate"]:
                self.last_hint = "Open the west current valve before using the magnetic field."
                return self.last_hint
            if self.states["archive-polarity-control"] != 2:
                self.last_hint = "Set the archive magnetic control to repel before guiding the relic."
                return self.last_hint
            self.last_hint = "The repel field is live. Swim into the relic to push it; the field carries it west into the cradle."
        elif key == "east-waterwheel-gate":
            if not self.states["archive-magnetic-cradle"]:
                self.last_hint = "Seat the iron relic in its magnetic cradle before opening the waterwheel sluice."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "The east waterwheel sluice opens. Its current drives the archive weight."
        elif key == "archive-weight":
            if not self.states["east-waterwheel-gate"]:
                self.last_hint = "Open the east waterwheel sluice before moving the stone weight."
                return self.last_hint
            self.states[key] = min(2, int(self.states[key]) + 1)
            if self.states[key] == 2:
                self.states["archive-cradle"] = True
                self.last_hint = "The stone weight is seated in the archive pressure cradle."
            else:
                self.last_hint = "The stone weight moves to the next current stop (1/2)."

        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        center_x, center_y = player.center_x, player.center_y
        currents = (
            (self.states["reservoir-gate"], 1050, 285, 760, 170, 115.0),
            (self.states["west-current-gate"], 1950, 285, 760, 170, -130.0),
            (self.states["east-waterwheel-gate"], 2850, 285, 720, 170, 145.0),
            (self.states["east-waterwheel-gate"], 4000, 280, 280, 175, 130.0),
        )
        for active, x, y, width, height, vx in currents:
            if active and x <= center_x <= x + width and y <= center_y <= y + height:
                player.current_flow_x = vx
                return
