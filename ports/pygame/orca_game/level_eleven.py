"""Spore Gardens puzzle, glowfish school, companion and crosswind current.

Authored values and dependencies are transcribed from src/worlds/puzzle-data.js (level 11).
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice

LEVEL_ELEVEN_SEQUENCE = ("amber-spore-bell", "teal-spore-bell", "violet-spore-bell")
LEVEL_ELEVEN_REQUIRED = (
    ("amber-spore-bell", True), ("teal-spore-bell", True),
    ("violet-spore-bell", True), ("crosswind-fan", 1),
    ("mooncap-frond", True), ("central-bloom", True),
)

@dataclass(frozen=True, slots=True)
class GardenAnchor:
    id: str
    x: float
    y: float
    radius: float
    launch_speed: float
    direction_x: float
    direction_y: float

@dataclass(frozen=True, slots=True)
class GardenCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float

GARDEN_ANCHORS = (
    GardenAnchor("spore-anchor-crosswind", 2300, 350, 70, 285, 1, 0),
)
GARDEN_CURRENT = GardenCurrent(1900, 270, 800, 190, 125, 0)
GLOWFISH_ROUTE = (
    (520.0, 340.0), (1710.0, 330.0), (2200.0, 330.0),
    (3020.0, 335.0), (3650.0, 340.0), (4200.0, 320.0),
)
GLOWFISH_ROUTE_DEVICES = (
    "amber-spore-bell", "teal-spore-bell", "crosswind-fan",
    "violet-spore-bell", "mooncap-frond", "central-bloom",
)

class LevelElevenPuzzle:
    """Restore the spore-bell sequence and wake the Mooncap Bloom."""

    interaction_radius = 112.0
    companion_command_radius = 118.0
    companion_speed = 200.0
    companion_follow_distance = 102.0
    companion_recover_distance = 1500.0
    companion_bounds = (240.0, 4580.0, 180.0, 470.0)
    companion_recovery = (340.0, 245.0)
    school_bounds = (240.0, 4580.0, 180.0, 470.0)
    school_recovery = (330.0, 270.0)
    school_speed = 150.0
    lure_radius = 1050.0
    lure_arrival_radius = 42.0
    companion_task_range = 48.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "amber-spore-bell": False, "teal-spore-bell": False,
            "crosswind-fan": 0, "violet-spore-bell": False,
            "glowfish-lure": False, "mooncap-frond": False,
            "central-bloom": False,
        }
        self.devices = (
            PuzzleDevice("amber-spore-bell", 520, 340, "Amber spore bell"),
            PuzzleDevice("teal-spore-bell", 1710, 330, "Teal spore bell"),
            PuzzleDevice("crosswind-fan", 2200, 330, "Align the crosswind fan"),
            PuzzleDevice("violet-spore-bell", 3020, 335, "Violet spore bell"),
            PuzzleDevice("glowfish-lure", 1180, 250, "Call the glowfish with the garden lure"),
            PuzzleDevice("mooncap-frond", 3650, 340, "Fold back the mooncap frond"),
            PuzzleDevice("central-bloom", 4200, 320, "Wake the central bloom"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.sequence_progress = 0
        self.companion_x, self.companion_y = self.companion_recovery
        self.companion_mode = "follow"
        self.companion_wait_position = self.companion_recovery
        self.school_x, self.school_y = self.school_recovery
        self.school_lure_satisfied = False
        self.school_follow_seconds = 0.0
        self.anchor_held: GardenAnchor | None = None
        self.last_call_hint = ""

    @property
    def completed(self) -> bool:
        return all(self.states[key] == value for key, value in LEVEL_ELEVEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[k] == v for k, v in LEVEL_ELEVEN_REQUIRED), len(LEVEL_ELEVEN_REQUIRED)

    @property
    def companion_position(self) -> tuple[float, float]:
        return self.companion_x, self.companion_y

    @property
    def school_position(self) -> tuple[float, float]:
        return self.school_x, self.school_y

    def _near_companion(self, player: Player) -> bool:
        return math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) <= self.companion_command_radius

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in ("amber-spore-bell", "teal-spore-bell", "violet-spore-bell", "glowfish-lure", "central-bloom") and self.states[device.id] is True:
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        if self._near_companion(player):
            modes = ("follow", "wait", "assist")
            self.companion_mode = modes[(modes.index(self.companion_mode) + 1) % len(modes)]
            if self.companion_mode == "wait":
                self.companion_wait_position = self.companion_position
            self.last_hint = {
                "follow": "Spore sprite: follow.",
                "wait": "Spore sprite: hold position.",
                "assist": "Spore sprite: assist the Mooncap Bloom.",
            }[self.companion_mode]
            return self.last_hint

        device = self.nearest(player)
        if device is None:
            self.last_hint = "Restore the three spore bells in order, then align the crosswind fan."
            return self.last_hint

        device_id = device.id
        unmet = self._unmet_requirement(device_id)
        if unmet:
            self.last_hint = {
                "crosswind-fan": "Activate the teal spore bell before aligning the crosswind fan.",
                "violet-spore-bell": "Align the crosswind fan to carry the glowfish to the violet bell.",
                "mooncap-frond": "Restore all three spore bells and align the crosswind fan first.",
                "central-bloom": "Fold back the mooncap frond after restoring the bells.",
            }.get(device_id, "Restore the connected garden mechanism first.")
            return self.last_hint

        if device_id in LEVEL_ELEVEN_SEQUENCE:
            expected = LEVEL_ELEVEN_SEQUENCE[self.sequence_progress] if self.sequence_progress < len(LEVEL_ELEVEN_SEQUENCE) else None
            if device_id != expected:
                for bell in LEVEL_ELEVEN_SEQUENCE:
                    self.states[bell] = False
                self.sequence_progress = 0
                self.last_hint = "The spore-bell harmony breaks. Begin again with the amber bell."
                return self.last_hint
            self.states[device_id] = True
            self.sequence_progress += 1
            self.last_hint = f"{device.label} rings in the garden sequence."
        elif device_id == "crosswind-fan":
            self.states[device_id] = (int(self.states[device_id]) + 1) % 4
            self.last_hint = "The crosswind fan aligns." if self.states[device_id] == 1 else f"Crosswind fan orientation {self.states[device_id]}. Align it to 1."
        elif device_id == "glowfish-lure":
            self.states[device_id] = True
            self.last_hint = "The garden lure glows. The glowfish school turns toward it."
        elif device_id == "mooncap-frond":
            self.states[device_id] = not bool(self.states[device_id])
            self.last_hint = "The mooncap frond folds back." if self.states[device_id] else "The mooncap frond closes."
        elif device_id == "central-bloom":
            self.states[device_id] = True
            self.last_hint = "The Mooncap Bloom awakens. The garden is restored."
        return self.last_hint

    def _unmet_requirement(self, device_id: str) -> bool:
        if device_id == "crosswind-fan":
            return not self.states["teal-spore-bell"]
        if device_id == "violet-spore-bell":
            return self.states["crosswind-fan"] != 1
        if device_id == "mooncap-frond":
            return not (self.states["violet-spore-bell"] and self.states["crosswind-fan"] == 1)
        if device_id == "central-bloom":
            return not (self.states["mooncap-frond"] and self.sequence_progress >= 3)
        return False

    def call_whistle(self, player: Player) -> str:
        distance = math.hypot(player.center_x - self.school_x, player.center_y - self.school_y)
        if distance <= self.lure_radius:
            self.school_follow_seconds = 3.2
            self.last_hint = "The glowfish answer your whistle and follow you."
        else:
            self.last_hint = "The glowfish are too far away to hear your whistle."
        return self.last_hint

    def _move_toward(self, x: float, y: float, target_x: float, target_y: float, speed: float, dt: float) -> tuple[float, float]:
        dx, dy = target_x - x, target_y - y
        distance = math.hypot(dx, dy)
        step = speed * max(0.0, min(dt, 0.1))
        if distance <= step or distance < 1:
            return target_x, target_y
        return x + dx / distance * step, y + dy / distance * step

    def update_companion(self, dt: float, player: Player) -> None:
        if math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) > self.companion_recover_distance:
            self.companion_x, self.companion_y = self.companion_recovery
            self.companion_mode = "follow"
        if self.companion_mode == "follow":
            target = (player.center_x - player.facing * self.companion_follow_distance, player.center_y - 18)
        elif self.companion_mode == "wait":
            target = self.companion_wait_position
        else:
            target = (4200.0, 320.0)
            if self.states["central-bloom"]:
                self.companion_mode = "follow"
                return
        min_x, max_x, min_y, max_y = self.companion_bounds
        target = (max(min_x, min(max_x, target[0])), max(min_y, min(max_y, target[1])))
        self.companion_x, self.companion_y = self._move_toward(
            self.companion_x, self.companion_y, *target, self.companion_speed, dt
        )
        if self.companion_mode == "assist" and math.hypot(4200 - self.companion_x, 320 - self.companion_y) <= self.companion_task_range:
            if self.sequence_progress >= 3 and self.states["mooncap-frond"]:
                self.states["central-bloom"] = True
                self.companion_mode = "follow"
                self.last_hint = "The spore sprite wakes the Mooncap Bloom."

    def _route_target(self) -> tuple[float, float]:
        for index, device_id in enumerate(GLOWFISH_ROUTE_DEVICES):
            expected = 1 if device_id == "crosswind-fan" else True
            if self.states[device_id] != expected:
                return GLOWFISH_ROUTE[index]
        return GLOWFISH_ROUTE[-1]

    def update_school(self, dt: float) -> None:
        self.school_follow_seconds = max(0.0, self.school_follow_seconds - max(0.0, dt))
        target = None
        following_lure = False
        if self.school_follow_seconds > 0:
            # The actual player target is supplied by update_school_follow.
            return
        if self.states["glowfish-lure"] and not self.school_lure_satisfied:
            lure_distance = math.hypot(1180 - self.school_x, 250 - self.school_y)
            if lure_distance <= self.lure_radius:
                if lure_distance <= self.lure_arrival_radius:
                    self.school_lure_satisfied = True
                else:
                    target = (1180.0, 250.0)
                    following_lure = True
        if target is None:
            target = self._route_target()
        # The authored school obstacle between the teal bell and fan is
        # bypassed above the obstruction, matching PuzzleSystem's waypoint path.
        if target[0] > 1505 and self.school_x < 1390:
            target = (1320.0, 245.0)
        elif target[0] > 1505 and 1320 <= self.school_x < 1575:
            target = (1575.0, 245.0)
        self.school_x, self.school_y = self._move_toward(
            self.school_x, self.school_y, *target, self.school_speed, dt
        )

    def update_school_follow(self, dt: float, player: Player) -> None:
        if self.school_follow_seconds <= 0:
            return
        target = (player.center_x - player.facing * 105, player.center_y - 12)
        min_x, max_x, min_y, max_y = self.school_bounds
        target = (max(min_x, min(max_x, target[0])), max(min_y, min(max_y, target[1])))
        self.school_x, self.school_y = self._move_toward(
            self.school_x, self.school_y, *target, self.school_speed, dt
        )

    def update_anchor(self, player: Player, held: bool) -> bool:
        if self.anchor_held is not None:
            anchor = self.anchor_held
            if held:
                player.x = anchor.x - player.width / 2
                player.y = anchor.y - player.height / 2
                player.vx = player.vy = 0.0
                return True
            player.kelp_anchor_id = None
            vx = GARDEN_CURRENT.vx if self.states["crosswind-fan"] == 1 else 0.0
            vy = GARDEN_CURRENT.vy if self.states["crosswind-fan"] == 1 else 0.0
            if math.hypot(vx, vy) < 1:
                vx, vy = anchor.direction_x, anchor.direction_y
            magnitude = math.hypot(vx, vy) or 1.0
            player.vx = vx / magnitude * anchor.launch_speed
            player.vy = vy / magnitude * anchor.launch_speed
            player.kelp_anchor_launch_impulse = True
            self.anchor_held = None
            self.last_hint = "Released from the spore anchor."
            return True
        if not held:
            return False
        anchor = GARDEN_ANCHORS[0]
        if math.hypot(player.center_x - anchor.x, player.center_y - anchor.y) > anchor.radius:
            return False
        self.anchor_held = anchor
        player.kelp_anchor_id = anchor.id
        player.x = anchor.x - player.width / 2
        player.y = anchor.y - player.height / 2
        player.vx = player.vy = 0.0
        self.last_hint = "Holding the spore anchor. Release E to launch."
        return True

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if self.anchor_held is not None or player.kelp_anchor_launch_impulse or self.states["crosswind-fan"] != 1:
            return
        current = GARDEN_CURRENT
        if player.x < current.x + current.width and player.x + player.width > current.x and player.y < current.y + current.height and player.y + player.height > current.y:
            player.current_flow_x = current.vx
            player.current_flow_y = current.vy

    def update_environment(self, player: Player, dt: float) -> None:
        if self.anchor_held is not None:
            return
        if player.current_flow_x or player.current_flow_y:
            player.vx = max(-300.0, min(300.0, player.vx + player.current_flow_x * dt))
            player.vy = max(-260.0, min(260.0, player.vy + player.current_flow_y * dt))

    def update_entities_current(self, dt: float) -> None:
        """Apply the authored grouped current to the glowfish and spore sprite."""
        if self.states["crosswind-fan"] != 1:
            return
        current = GARDEN_CURRENT
        exclusion = (2180.0, 300.0, 95.0, 90.0)
        members = (
            ("school", 1.6, 0.5, self.school_bounds, self.school_recovery, ((1390.0, 275.0, 115.0, 115.0),)),
            ("companion", 2.2, 1.1, self.companion_bounds, self.companion_recovery, ()),
        )
        step_time = max(0.0, min(dt, 0.05))

        def crosses_rect(start: tuple[float, float], end: tuple[float, float], rect: tuple[float, float, float, float]) -> bool:
            x, y = start
            dx, dy = end[0] - x, end[1] - y
            left, top, width, height = rect
            t_min, t_max = 0.0, 1.0
            for p, q in ((-dx, x - (left - 15)), (dx, left + width + 15 - x),
                         (-dy, y - (top - 15)), (dy, top + height + 15 - y)):
                if abs(p) < 1e-9:
                    if q < 0:
                        return False
                    continue
                ratio = q / p
                if p < 0:
                    t_min = max(t_min, ratio)
                else:
                    t_max = min(t_max, ratio)
                if t_min > t_max:
                    return False
            return True

        for name, mass, drag, bounds, recovery, obstacles in members:
            if name == "school":
                x, y = self.school_x, self.school_y
            else:
                x, y = self.companion_x, self.companion_y
            if not (current.x <= x <= current.x + current.width and current.y <= y <= current.y + current.height):
                continue
            if exclusion[0] <= x <= exclusion[0] + exclusion[2] and exclusion[1] <= y <= exclusion[1] + exclusion[3]:
                continue
            damping = 1.0 / (mass * (1.0 + drag))
            vx, vy = current.vx * damping, current.vy * damping
            speed = math.hypot(vx, vy)
            if speed > 145.0:
                vx, vy = vx / speed * 145.0, vy / speed * 145.0
            proposed = (x + vx * step_time, y + vy * step_time)
            if any(crosses_rect((x, y), proposed, rect) for rect in obstacles):
                continue
            if not (bounds[0] <= proposed[0] <= bounds[1] and bounds[2] <= proposed[1] <= bounds[3]):
                proposed = recovery
            if name == "school":
                self.school_x, self.school_y = proposed
            else:
                self.companion_x, self.companion_y = proposed

    def update(self, dt: float) -> None:
        self.update_school(dt)
