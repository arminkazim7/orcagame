"""Tangled Forest puzzle, kelp fields, sprite companion and root anchors.

Values and dependencies are transcribed from src/worlds/puzzle-data.js (level 10).
"""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_TEN_SEQUENCE = ("seedling-bud", "side-root-switch")
LEVEL_TEN_REQUIRED = (
    ("seedling-bud", True),
    ("kelp-fan", 1),
    ("side-root-switch", True),
    ("heart-root-gate", True),
)


@dataclass(frozen=True, slots=True)
class KelpFieldDefinition:
    id: str
    x: float
    y: float
    width: float
    height: float
    initial_growth: float
    growth_rate: float
    entangle_strength: float
    flow_response: float
    device_id: str
    active_value: bool | int
    gate: tuple[float, float, float, float] | None = None
    gate_threshold: float = 0.94


@dataclass(frozen=True, slots=True)
class RootAnchor:
    id: str
    x: float
    y: float
    radius: float
    launch_speed: float
    direction_x: float
    direction_y: float


@dataclass(frozen=True, slots=True)
class RootCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    device_id: str
    active_value: bool | int


LEVEL_TEN_FIELDS = (
    KelpFieldDefinition(
        "fan-root-gate", 1600, 190, 110, 270, 1.0, 0.85, 0.45, 0.8,
        "kelp-fan", 0, (1640, 190, 28, 270), 0.94,
    ),
    KelpFieldDefinition(
        "side-root-tangle", 2500, 245, 190, 205, 0.0, 0.65, 0.7, 0.9,
        "side-root-switch", True,
    ),
)

LEVEL_TEN_ANCHORS = (
    RootAnchor("root-anchor-west", 1190, 350, 68, 260, 1.0, -0.1),
    RootAnchor("root-anchor-east", 1840, 350, 68, 250, 1.0, 0.1),
)

LEVEL_TEN_CURRENTS = (
    RootCurrent(920, 270, 720, 190, 105, -18, "kelp-fan", 1),
    RootCurrent(1640, 270, 520, 190, 90, 12, "kelp-fan", 1),
    RootCurrent(2400, 270, 1320, 190, 92, -6, "side-root-switch", True),
)


class LevelTenPuzzle:
    """Open the three root gates using the kelp sprite and living kelp currents."""

    interaction_radius = 112.0
    companion_command_radius = 118.0
    companion_recover_distance = 1450.0
    companion_speed = 190.0
    companion_follow_distance = 96.0
    companion_bounds = (280.0, 4550.0, 190.0, 470.0)
    companion_recovery = (420.0, 250.0)
    companion_task_range = 48.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "seedling-bud": False,
            "kelp-fan": 0,
            "side-root-switch": False,
            "heart-root-gate": False,
        }
        self.devices = (
            PuzzleDevice("seedling-bud", 540, 340, "Wake the seedling bud"),
            PuzzleDevice("kelp-fan", 1370, 330, "Turn the kelp fan"),
            PuzzleDevice("side-root-switch", 2350, 340, "Activate the side-root switch"),
            PuzzleDevice("heart-root-gate", 3910, 340, "Open the heart root gate"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.sequence_progress = 0
        self.companion_x, self.companion_y = self.companion_recovery
        self.companion_mode = "follow"
        self.companion_task_complete = False
        self.companion_wait_position = self.companion_recovery
        self.companion_owner_index = 0
        self.fields = {field.id: field.initial_growth for field in LEVEL_TEN_FIELDS}
        self.field_flow = {field.id: (0.0, 0.0) for field in LEVEL_TEN_FIELDS}
        self.kelp_contacts: set[str] = set()
        self.anchor_held: RootAnchor | None = None

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_TEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(self.states[key] == expected for key, expected in LEVEL_TEN_REQUIRED)
        return solved, len(LEVEL_TEN_REQUIRED)

    @property
    def companion_position(self) -> tuple[float, float]:
        return self.companion_x, self.companion_y

    def _nearest_companion(self, player: Player) -> bool:
        return math.hypot(
            player.center_x - self.companion_x,
            player.center_y - self.companion_y,
        ) <= self.companion_command_radius

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if self.states[device.id] is True:
                continue
            if device.id == "kelp-fan" and not self.states["seedling-bud"]:
                continue
            if device.id == "side-root-switch" and self.states["kelp-fan"] != 1:
                continue
            if device.id == "heart-root-gate" and (
                self.sequence_progress < len(LEVEL_TEN_SEQUENCE)
                or self.states["kelp-fan"] != 1
            ):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        if self._nearest_companion(player):
            modes = ("follow", "wait", "assist")
            self.companion_mode = modes[(modes.index(self.companion_mode) + 1) % len(modes)]
            if self.companion_mode == "wait":
                self.companion_wait_position = self.companion_position
            self.last_hint = {
                "follow": "Kelp sprite: follow.",
                "wait": "Kelp sprite: hold position.",
                "assist": "Kelp sprite: assist the heart root gate.",
            }[self.companion_mode]
            return self.last_hint

        device = self.nearest(player)
        if device is None:
            if not self.states["seedling-bud"]:
                self.last_hint = "Wake the seedling bud first."
            elif self.states["kelp-fan"] != 1:
                self.last_hint = "Turn the kelp fan to orientation 1 to open the root current."
            elif not self.states["side-root-switch"]:
                self.last_hint = "Activate the side-root switch beyond the fan gate."
            elif not self.states["heart-root-gate"]:
                self.last_hint = "Command the kelp sprite to assist the heart root gate."
            else:
                self.last_hint = "All three root gates are open."
            return self.last_hint

        if device.id == "seedling-bud":
            self.states[device.id] = True
            self.sequence_progress = 1
            self.last_hint = "The seedling bud wakes. The kelp fan can now be turned."
        elif device.id == "kelp-fan":
            self.states[device.id] = (int(self.states[device.id]) + 1) % 4
            if self.states[device.id] == 1:
                self.last_hint = "The kelp fan aligns. The root current opens."
            else:
                self.last_hint = f"Kelp fan orientation {self.states[device.id]}. Align it to 1."
        elif device.id == "side-root-switch":
            self.states[device.id] = True
            self.sequence_progress = 2
            self.last_hint = "The side-root switch activates. Ask the kelp sprite to open the heart root gate."
        return self.last_hint

    def update_companion(self, delta_time: float, player: Player) -> None:
        separation = math.hypot(
            player.center_x - self.companion_x,
            player.center_y - self.companion_y,
        )
        if separation > self.companion_recover_distance:
            self.companion_x, self.companion_y = self.companion_recovery
            self.companion_mode = "follow"
            self.companion_task_complete = False

        if self.companion_mode == "follow":
            target_x = player.center_x - player.facing * self.companion_follow_distance
            target_y = player.center_y - 18
        elif self.companion_mode == "wait":
            target_x, target_y = self.companion_wait_position
        else:
            if self.states["heart-root-gate"]:
                self.companion_mode = "follow"
                return
            target_x, target_y = 3910.0, 340.0

        min_x, max_x, min_y, max_y = self.companion_bounds
        target_x = max(min_x, min(max_x, target_x))
        target_y = max(min_y, min(max_y, target_y))
        dx, dy = target_x - self.companion_x, target_y - self.companion_y
        distance = math.hypot(dx, dy)
        step = self.companion_speed * max(0.0, min(float(delta_time), 0.1))
        if distance <= step or distance < 1.0:
            self.companion_x, self.companion_y = target_x, target_y
        else:
            self.companion_x += dx / distance * step
            self.companion_y += dy / distance * step

        if self.companion_mode == "assist" and math.hypot(
            3910.0 - self.companion_x, 340.0 - self.companion_y
        ) <= self.companion_task_range:
            if self.sequence_progress >= len(LEVEL_TEN_SEQUENCE) and self.states["kelp-fan"] == 1:
                self.states["heart-root-gate"] = True
                self.companion_task_complete = True
                self.companion_mode = "follow"
                self.last_hint = "The kelp sprite opens the heart root gate. All three root gates are open."

    def update_anchor(self, player: Player, held: bool) -> bool:
        if self.anchor_held is not None:
            anchor = self.anchor_held
            if held:
                player.x = anchor.x - player.width / 2
                player.y = anchor.y - player.height / 2
                player.vx = 0.0
                player.vy = 0.0
                return True
            player.kelp_anchor_id = None
            player.vx = anchor.launch_speed * anchor.direction_x
            player.vy = anchor.launch_speed * anchor.direction_y
            self.anchor_held = None
            self.last_hint = "Released from the root anchor."
            return True

        if not held:
            return False
        anchor = min(
            LEVEL_TEN_ANCHORS,
            key=lambda item: math.hypot(player.center_x - item.x, player.center_y - item.y),
        )
        if math.hypot(player.center_x - anchor.x, player.center_y - anchor.y) > anchor.radius:
            return False
        self.anchor_held = anchor
        player.kelp_anchor_id = anchor.id
        player.x = anchor.x - player.width / 2
        player.y = anchor.y - player.height / 2
        player.vx = 0.0
        player.vy = 0.0
        self.last_hint = "Holding the root anchor. Release E to launch along its current."
        return True

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if self.anchor_held is not None:
            return
        for current in LEVEL_TEN_CURRENTS:
            if self.states[current.device_id] != current.active_value:
                continue
            if (
                current.x <= player.center_x <= current.x + current.width
                and current.y <= player.center_y <= current.y + current.height
            ):
                player.current_flow_x = current.vx
                player.current_flow_y = current.vy
                break

    def update_environment(self, player: Player, delta_time: float) -> None:
        if self.anchor_held is not None:
            return
        if player.current_flow_x or player.current_flow_y:
            player.vx += player.current_flow_x * delta_time * 0.45
            player.vy += player.current_flow_y * delta_time * 0.45
            player.vx = max(-260.0, min(260.0, player.vx))
            player.vy = max(-220.0, min(220.0, player.vy))

        contacts: set[str] = set()
        for field in LEVEL_TEN_FIELDS:
            growth = self.fields[field.id]
            if growth <= 0.05 or field.entangle_strength <= 0:
                continue
            grown_height = field.height * (0.28 + growth * 0.72)
            grown_top = field.y + field.height - grown_height
            if (
                player.x < field.x + field.width
                and player.x + player.width > field.x
                and player.y < field.y + field.height
                and player.y + player.height > grown_top
            ):
                contacts.add(field.id)
                damping = math.exp(-field.entangle_strength * growth * max(0.0, delta_time))
                player.vx *= damping
                player.vy *= damping
        self.kelp_contacts = contacts

    def update(self, delta_time: float) -> None:
        step = max(0.0, min(float(delta_time), 0.1))
        for field in LEVEL_TEN_FIELDS:
            target = 1.0 if self.states[field.device_id] == field.active_value else 0.0
            flow_x = sum(
                current.vx for current in LEVEL_TEN_CURRENTS
                if current.device_id == field.device_id
                and self.states[current.device_id] == current.active_value
                and current.x <= field.x + field.width / 2 <= current.x + current.width
                and current.y <= field.y + field.height / 2 <= current.y + current.height
            )
            flow_y = sum(
                current.vy for current in LEVEL_TEN_CURRENTS
                if current.device_id == field.device_id
                and self.states[current.device_id] == current.active_value
                and current.x <= field.x + field.width / 2 <= current.x + current.width
                and current.y <= field.y + field.height / 2 <= current.y + current.height
            )
            self.field_flow[field.id] = (
                flow_x * field.flow_response, flow_y * field.flow_response
            )
            magnitude = math.hypot(flow_x, flow_y)
            boost = min(0.35, magnitude / 320.0 * 0.35 * field.flow_response)
            rate = field.growth_rate * (1.0 + boost)
            current_growth = self.fields[field.id]
            if target > current_growth:
                self.fields[field.id] = min(target, current_growth + rate * step)
            else:
                self.fields[field.id] = max(target, current_growth - rate * step)

    def gate_blocked(self, field_id: str = "fan-root-gate") -> bool:
        field = next(item for item in LEVEL_TEN_FIELDS if item.id == field_id)
        return field.gate is not None and self.fields[field.id] >= field.gate_threshold
