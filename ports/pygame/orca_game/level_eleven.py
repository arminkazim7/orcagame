"""Spore Gardens puzzle, glowfish school and sprite companion (campaign level 11).

Definitions and stable IDs are transcribed from src/worlds/puzzle-data.js.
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
class GardenCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    exclusion: tuple[float, float, float, float]
    max_speed: float = 145.0

GARDEN_CURRENT = GardenCurrent(1900, 270, 800, 190, 125, 0, (2180, 300, 95, 90))

class LevelElevenPuzzle:
    """Restore the three spore bells, guide the glowfish and wake the mooncap."""

    interaction_radius = 112.0
    companion_command_radius = 118.0
    companion_recover_distance = 1500.0
    companion_speed = 200.0
    companion_follow_distance = 102.0
    companion_bounds = (240.0, 4580.0, 180.0, 470.0)
    companion_recovery = (340.0, 245.0)

    route = (
        (520.0, 340.0), (1710.0, 330.0), (2200.0, 330.0),
        (3020.0, 335.0), (3650.0, 340.0), (4200.0, 320.0),
    )
    route_devices = (
        "amber-spore-bell", "teal-spore-bell", "crosswind-fan",
        "violet-spore-bell", "mooncap-frond", "central-bloom",
    )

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
        self.companion_task_complete = False
        self.school_x, self.school_y = 330.0, 270.0
        self.school_lure_satisfied = False
        self.school_following_lure = False
        self.school_detour_leg = 0

    @property
    def completed(self) -> bool:
        return all(self.states[key] == value for key, value in LEVEL_ELEVEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == value for key, value in LEVEL_ELEVEN_REQUIRED), len(LEVEL_ELEVEN_REQUIRED)

    @property
    def companion_position(self) -> tuple[float, float]:
        return self.companion_x, self.companion_y

    @property
    def school_position(self) -> tuple[float, float]:
        return self.school_x, self.school_y

    def _requirements_met(self, device_id: str) -> bool:
        requirements = {
            "crosswind-fan": (("teal-spore-bell", True),),
            "violet-spore-bell": (("crosswind-fan", 1),),
            "mooncap-frond": (("violet-spore-bell", True), ("crosswind-fan", 1)),
            "central-bloom": (("mooncap-frond", True),),
        }
        if device_id == "central-bloom" and self.sequence_progress < len(LEVEL_ELEVEN_SEQUENCE):
            return False
        return all(self.states[key] == value for key, value in requirements.get(device_id, ()))

    def _nearest_companion(self, player: Player) -> bool:
        return math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) <= self.companion_command_radius

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if self.states[device.id] is True:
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
                "follow": "Spore sprite: follow.",
                "wait": "Spore sprite: hold position.",
                "assist": "Spore sprite: assist the central bloom.",
            }[self.companion_mode]
            return self.last_hint

        device = self.nearest(player)
        if device is None:
            self.last_hint = "Restore the spore bells in amber → teal → violet order, then align the crosswind fan."
            return self.last_hint
        if not self._requirements_met(device.id):
            self.last_hint = {
                "crosswind-fan": "Activate the teal spore bell before aligning the crosswind fan.",
                "violet-spore-bell": "Align the crosswind fan to orientation 1 first.",
                "mooncap-frond": "Restore the violet bell and align the crosswind fan first.",
                "central-bloom": "Fold back the mooncap frond after restoring all three spore bells.",
            }.get(device.id, "Restore the connected garden mechanism first.")
            return self.last_hint

        if device.id in LEVEL_ELEVEN_SEQUENCE:
            expected = LEVEL_ELEVEN_SEQUENCE[self.sequence_progress] if self.sequence_progress < 3 else None
            if device.id != expected:
                self.sequence_progress = 0
                for key in LEVEL_ELEVEN_SEQUENCE:
                    self.states[key] = False
                self.last_hint = "The spore-bell sequence resets. Begin again with the amber bell."
                return self.last_hint
            self.sequence_progress += 1
            self.states[device.id] = True
            self.last_hint = f"{device.label} rings in harmony."
        elif device.id == "crosswind-fan":
            self.states[device.id] = (int(self.states[device.id]) + 1) % 4
            self.last_hint = "The crosswind fan aligns." if self.states[device.id] == 1 else f"Fan orientation {self.states[device.id]}. Align it to 1."
        elif device.id == "glowfish-lure":
            self.states[device.id] = True
            self.last_hint = "The garden lure glows. The glowfish school is coming."
        elif device.id == "mooncap-frond":
            self.states[device.id] = True
            self.last_hint = "The mooncap frond folds back. The central bloom is revealed."
        elif device.id == "central-bloom":
            self.states[device.id] = True
            self.last_hint = "The central bloom awakens. The Spore Gardens are restored."
        return self.last_hint

    @staticmethod
    def _move_toward(x: float, y: float, tx: float, ty: float, speed: float, dt: float) -> tuple[float, float]:
        dx, dy = tx - x, ty - y
        distance = math.hypot(dx, dy)
        step = speed * max(0.0, min(float(dt), 0.1))
        if distance <= step or distance < 1.0:
            return tx, ty
        return x + dx / distance * step, y + dy / distance * step

    def update_companion(self, dt: float, player: Player) -> None:
        if math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) > self.companion_recover_distance:
            self.companion_x, self.companion_y = self.companion_recovery
            self.companion_mode = "follow"
        if self.companion_mode == "follow":
            target_x = player.center_x - player.facing * self.companion_follow_distance
            target_y = player.center_y - 18
        elif self.companion_mode == "wait":
            target_x, target_y = self.companion_wait_position
        else:
            if self.states["central-bloom"]:
                self.companion_mode = "follow"
                return
            target_x, target_y = 4200.0, 320.0
            if math.hypot(target_x - self.companion_x, target_y - self.companion_y) <= 48:
                if self._requirements_met("central-bloom"):
                    self.states["central-bloom"] = True
                    self.companion_task_complete = True
                    self.companion_mode = "follow"
                    self.last_hint = "The spore sprite wakes the central bloom. The garden is restored."
        min_x, max_x, min_y, max_y = self.companion_bounds
        target_x = max(min_x, min(max_x, target_x))
        target_y = max(min_y, min(max_y, target_y))
        self.companion_x, self.companion_y = self._move_toward(
            self.companion_x, self.companion_y, target_x, target_y, self.companion_speed, dt
        )
        self._apply_entity_current("companion", dt)

    def update_school(self, dt: float) -> None:
        if self.states["glowfish-lure"] and not self.school_lure_satisfied:
            dx, dy = 1180 - self.school_x, 250 - self.school_y
            distance = math.hypot(dx, dy)
            if distance <= 1050:
                if distance <= 42:
                    self.school_lure_satisfied = True
                else:
                    self.school_x, self.school_y = self._move_toward(
                        self.school_x, self.school_y, 1180, 250, 150, dt
                    )
                    self.school_following_lure = True
                    self._apply_entity_current("school", dt)
                    return
        self.school_following_lure = False
        next_index = next((i for i, device_id in enumerate(self.route_devices)
                           if self.states[device_id] != (1 if device_id == "crosswind-fan" else True)), 5)
        target_x, target_y = self.route[next_index]
        # The source school definition avoids the authored root obstruction at x=1390.
        if target_x > 1520 and self.school_x < 1520:
            if self.school_x < 1360:
                target_x, target_y = 1360.0, 245.0
            else:
                target_x, target_y = 1540.0, 245.0
        self.school_x, self.school_y = self._move_toward(
            self.school_x, self.school_y, target_x, target_y, 150, dt
        )
        self._apply_entity_current("school", dt)

    def _apply_entity_current(self, entity: str, dt: float) -> None:
        if self.states["crosswind-fan"] != 1:
            return
        x, y = (self.school_x, self.school_y) if entity == "school" else (self.companion_x, self.companion_y)
        current = GARDEN_CURRENT
        if not (current.x <= x <= current.x + current.width and current.y <= y <= current.y + current.height):
            return
        ex, ey, ew, eh = current.exclusion
        if ex <= x <= ex + ew and ey <= y <= ey + eh:
            return
        mass, drag = (1.6, 0.5) if entity == "school" else (2.2, 1.1)
        damping = 1.0 / (mass * (1.0 + drag))
        vx, vy = current.vx * damping, current.vy * damping
        speed = math.hypot(vx, vy)
        if speed > current.max_speed:
            scale = current.max_speed / speed
            vx, vy = vx * scale, vy * scale
        min_x, max_x, min_y, max_y = (240.0, 4580.0, 180.0, 470.0)
        x = max(min_x, min(max_x, x + vx * max(0.0, min(dt, 0.1))))
        y = max(min_y, min(max_y, y + vy * max(0.0, min(dt, 0.1))))
        if entity == "school":
            self.school_x, self.school_y = x, y
        else:
            self.companion_x, self.companion_y = x, y

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        current = GARDEN_CURRENT
        overlaps = (player.x < current.x + current.width and player.x + player.width > current.x
                    and player.y < current.y + current.height and player.y + player.height > current.y)
        if self.states["crosswind-fan"] == 1 and overlaps:
            player.current_flow_x = current.vx
            player.current_flow_y = current.vy

    def update(self, dt: float) -> None:
        return None

    def update_environment(self, player: Player, dt: float) -> None:
        if player.current_flow_x:
            player.vx = max(-300.0, min(300.0, player.vx + player.current_flow_x * dt))
        if player.current_flow_y:
            player.vy = max(-260.0, min(260.0, player.vy + player.current_flow_y * dt))
