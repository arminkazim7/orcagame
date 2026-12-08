"""Level 1 puzzle devices ported from src/worlds/puzzle-data.js."""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player


@dataclass(frozen=True, slots=True)
class PuzzleDevice:
    id: str
    x: float
    y: float
    label: str
    requires: tuple[tuple[str, bool], ...] = ()
    shootable: bool = False


@dataclass(slots=True)
class CurrentField:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    surf_multiplier: float
    when: str


LEVEL_ONE_DEVICES = (
    PuzzleDevice("outer-bud", 620, 385, "Outer coral bud"),
    PuzzleDevice(
        "bubble-vent", 850, 430, "Wake the bubble gate",
        (("outer-bud", True),),
    ),
    PuzzleDevice(
        "seedshot-bud", 1100, 345, "Seedshot coral bud",
        (("outer-bud", True),), shootable=True,
    ),
    PuzzleDevice(
        "shell-organism", 1510, 260, "Open the shell nursery",
        (("bubble-vent", True),),
    ),
    PuzzleDevice("nursery-bud", 2130, 395, "Nursery coral bud"),
    PuzzleDevice("reef-anemone", 3020, 255, "Wake the reef anemone"),
    PuzzleDevice("gate-bud", 3900, 375, "Final coral bud"),
)

REQUIRED_LEVEL_ONE_DEVICES = (
    "outer-bud",
    "bubble-vent",
    "shell-organism",
    "nursery-bud",
    "reef-anemone",
    "gate-bud",
)

LEVEL_ONE_CURRENTS = (
    CurrentField(680, 245, 760, 180, 82, -18, 1.28, "outer-bud"),
    CurrentField(1540, 250, 520, 190, 62, 24, 1.28, "shell-organism"),
    CurrentField(2170, 245, 770, 190, 88, -18, 1.28, "nursery-bud"),
    CurrentField(3070, 250, 760, 190, 66, 24, 1.28, "reef-anemone"),
)


class LevelOnePuzzle:
    """Small deterministic subset for the first authored puzzle."""

    interaction_radius = 112.0

    def __init__(self) -> None:
        self.devices = LEVEL_ONE_DEVICES
        self.states = {device.id: False for device in self.devices}
        self.shootable_remaining = 0.0
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def completed(self) -> bool:
        return all(self.states[device_id] for device_id in REQUIRED_LEVEL_ONE_DEVICES)

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(self.states[device_id] for device_id in REQUIRED_LEVEL_ONE_DEVICES)
        return solved, len(REQUIRED_LEVEL_ONE_DEVICES)

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.shootable or self.states[device.id]:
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
            self.last_hint = "Swim closer to a coral device."
            return self.last_hint

        unmet = next(
            (
                device_id
                for device_id, expected in device.requires
                if self.states.get(device_id) is not expected
            ),
            None,
        )
        if unmet:
            if device.id == "bubble-vent":
                self.last_hint = "Awaken the outer coral bud first."
            else:
                self.last_hint = "Open the bubble gate before entering the shell nursery."
            return self.last_hint

        self.states[device.id] = True
        self.last_hint = f"{device.label} awakened."
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        for current in LEVEL_ONE_CURRENTS:
            if not self.states[current.when]:
                continue
            inside = (
                current.x <= player.center_x <= current.x + current.width
                and current.y <= player.center_y <= current.y + current.height
            )
            if inside:
                player.current_flow_x = current.vx
                player.current_flow_y = current.vy
                player.current_surf_multiplier = current.surf_multiplier
                return

    def activate_seedshot_bud(self) -> bool:
        if not self.states["outer-bud"]:
            self.last_hint = "Awaken the outer coral bud before firing a seedshot."
            return False
        self.states["seedshot-bud"] = True
        self.shootable_remaining = 14.0
        self.last_hint = "Seedshot coral shelf grown."
        return True

    def update(self, delta_time: float) -> None:
        if self.shootable_remaining <= 0:
            return
        self.shootable_remaining = max(0.0, self.shootable_remaining - delta_time)
        if self.shootable_remaining == 0:
            self.states["seedshot-bud"] = False

