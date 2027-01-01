"""Spore Gardens puzzle, glowfish school, companion and crosswind current.

Authored values and dependencies are transcribed from src/worlds/puzzle-data.js (level 11).


Requirements: OG-L11-001.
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
    exclusion_zones: tuple[tuple[float, float, float, float], ...]
    entity_max_speed: float


@dataclass(frozen=True, slots=True)
class GardenEntityMember:
    """One source-authored member of a current entity group."""

    type: str
    id: str
    mass: float
    drag: float
    obstacles: tuple[tuple[float, float, float, float], ...] = ()


GARDEN_ANCHORS = (
    GardenAnchor("spore-anchor-crosswind", 2300, 350, 70, 285, 1, 0),
)
GARDEN_ENTITY_GROUP_ID = "spore-garden-living-school"
# The JavaScript Level 11 group currently contains exactly these two members.
# Pushable objects are supported by the JS generic group-current engine, but
# none are authored into this particular Level 11 group.
GARDEN_ENTITY_GROUP = (
    GardenEntityMember("school", "spore-glowfish", 1.6, 0.5, ((1390.0, 275.0, 115.0, 115.0),)),
    GardenEntityMember("companion", "spore-sprite", 2.2, 1.1),
)
GARDEN_CURRENT = GardenCurrent(
    1900, 270, 800, 190, 125, 0,
    exclusion_zones=((2180.0, 300.0, 95.0, 90.0),),
    entity_max_speed=145.0,
)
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
    companion_completion_message = "The Mooncap Bloom is awake. Swim to the exit."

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
        self.companion_task_index = 0
        self.companion_wait_position = self.companion_recovery
        self.school_x, self.school_y = self.school_recovery
        self.school_lure_satisfied = False
        self.anchor_held: GardenAnchor | None = None
        self.anchor_owner: Player | None = None
        self.companion_owner: Player | None = None

    @staticmethod
    def _matches_state(value: object, expected: bool | int) -> bool:
        """Prevent bool/int subtype equality from satisfying authored states."""
        return type(value) is type(expected) and value == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], value)
            for key, value in LEVEL_ELEVEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(self._matches_state(self.states[k], v) for k, v in LEVEL_ELEVEN_REQUIRED),
            len(LEVEL_ELEVEN_REQUIRED),
        )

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
            expected = dict(LEVEL_ELEVEN_REQUIRED).get(device.id, True)
            if device.id in ("amber-spore-bell", "teal-spore-bell", "violet-spore-bell", "glowfish-lure", "central-bloom") and self._matches_state(self.states[device.id], expected):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        if self._near_companion(player):
            self.companion_owner = player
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
            current_state = self.states[device_id]
            if type(current_state) is not int or current_state not in (0, 1, 2, 3):
                self.last_hint = "The crosswind fan has an invalid saved orientation."
                return self.last_hint
            self.states[device_id] = (current_state + 1) % 4
            self.last_hint = "The crosswind fan aligns." if self.states[device_id] == 1 else f"Crosswind fan orientation {self.states[device_id]}. Align it to 1."
        elif device_id == "glowfish-lure":
            self.states[device_id] = True
            self.last_hint = "The garden lure glows. The glowfish school turns toward it."
        elif device_id == "mooncap-frond":
            current_state = self.states[device_id]
            if type(current_state) is not bool:
                self.last_hint = "The mooncap frond has an invalid saved state."
                return self.last_hint
            self.states[device_id] = not current_state
            self.last_hint = "The mooncap frond folds back." if self.states[device_id] else "The mooncap frond closes."
        elif device_id == "central-bloom":
            self.states[device_id] = True
            self.last_hint = "The Mooncap Bloom awakens. The garden is restored."
        return self.last_hint

    def _unmet_requirement(self, device_id: str) -> bool:
        if device_id == "crosswind-fan":
            return not self._matches_state(self.states["teal-spore-bell"], True)
        if device_id == "violet-spore-bell":
            return not self._matches_state(self.states["crosswind-fan"], 1)
        if device_id == "mooncap-frond":
            return not (self._matches_state(self.states["violet-spore-bell"], True) and self._matches_state(self.states["crosswind-fan"], 1))
        if device_id == "central-bloom":
            return not (self._matches_state(self.states["mooncap-frond"], True) and self.sequence_progress >= 3)
        return False

    def _move_toward(self, x: float, y: float, target_x: float, target_y: float, speed: float, dt: float) -> tuple[float, float]:
        dx, dy = target_x - x, target_y - y
        distance = math.hypot(dx, dy)
        step = speed * max(0.0, min(dt, 0.1))
        if distance <= step or distance < 1:
            return target_x, target_y
        return x + dx / distance * step, y + dy / distance * step

    def update_companion(self, dt: float, player: Player) -> None:
        player = self.companion_owner or player
        if math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) > self.companion_recover_distance:
            self.companion_x, self.companion_y = self.companion_recovery
            self.companion_mode = "follow"
        if self.companion_mode == "follow":
            target = (player.center_x - player.facing * self.companion_follow_distance, player.center_y - 18)
        elif self.companion_mode == "wait":
            target = self.companion_wait_position
        else:
            target = (4200.0, 320.0)
            if self._matches_state(self.states["central-bloom"], True):
                self.companion_task_index = 1
                self.companion_mode = "follow"
                return
        min_x, max_x, min_y, max_y = self.companion_bounds
        target = (max(min_x, min(max_x, target[0])), max(min_y, min(max_y, target[1])))
        self.companion_x, self.companion_y = self._move_toward(
            self.companion_x, self.companion_y, *target, self.companion_speed, dt
        )
        if self.companion_mode == "assist" and math.hypot(4200 - self.companion_x, 320 - self.companion_y) <= self.companion_task_range:
            if self.sequence_progress >= 3 and self._matches_state(self.states["mooncap-frond"], True):
                self.states["central-bloom"] = True
                self.companion_task_index = 1
                self.companion_mode = "follow"
                self.last_hint = "The spore sprite wakes the Mooncap Bloom."

    def _route_target(self) -> tuple[float, float]:
        for index, device_id in enumerate(GLOWFISH_ROUTE_DEVICES):
            expected = 1 if device_id == "crosswind-fan" else True
            if not self._matches_state(self.states[device_id], expected):
                return GLOWFISH_ROUTE[index]
        return GLOWFISH_ROUTE[-1]

    def update_school(self, dt: float) -> None:
        min_x, max_x, min_y, max_y = self.school_bounds
        if not (min_x <= self.school_x <= max_x and min_y <= self.school_y <= max_y):
            self.school_x, self.school_y = self.school_recovery
            self.school_lure_satisfied = False
        target = None
        if self._matches_state(self.states["glowfish-lure"], True) and not self.school_lure_satisfied:
            lure_distance = math.hypot(1180 - self.school_x, 250 - self.school_y)
            if lure_distance <= self.lure_radius:
                if lure_distance <= self.lure_arrival_radius:
                    self.school_lure_satisfied = True
                else:
                    target = (1180.0, 250.0)
        if target is None:
            target = self._route_target()
        # The authored school obstacle between the teal bell and fan is
        # bypassed above the obstruction, matching PuzzleSystem's waypoint path.
        if target[0] > 1505 and self.school_x < 1320:
            target = (1320.0, 245.0)
        elif target[0] > 1505 and 1320 <= self.school_x < 1575:
            target = (1575.0, 245.0)
        self.school_x, self.school_y = self._move_toward(
            self.school_x, self.school_y, *target, self.school_speed, dt
        )

    def update_anchor(self, player: Player, held: bool) -> bool:
        if self.anchor_held is not None:
            if self.anchor_owner is not player:
                return False
            anchor = self.anchor_held
            if held:
                player.x = anchor.x - player.width / 2
                player.y = anchor.y - player.height / 2
                player.vx = player.vy = 0.0
                return True
            player.kelp_anchor_id = None
            self.anchor_owner = None
            vx = GARDEN_CURRENT.vx if self._matches_state(self.states["crosswind-fan"], 1) else 0.0
            vy = GARDEN_CURRENT.vy if self._matches_state(self.states["crosswind-fan"], 1) else 0.0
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
        self.anchor_owner = player
        player.kelp_anchor_id = anchor.id
        player.x = anchor.x - player.width / 2
        player.y = anchor.y - player.height / 2
        player.vx = player.vy = 0.0
        self.last_hint = "Holding the spore anchor. Release E to launch."
        return True

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if self.anchor_owner is player or player.kelp_anchor_launch_impulse or not self._matches_state(self.states["crosswind-fan"], 1):
            return
        current = GARDEN_CURRENT
        if player.x < current.x + current.width and player.x + player.width > current.x and player.y < current.y + current.height and player.y + player.height > current.y:
            player.current_flow_x = current.vx
            player.current_flow_y = current.vy

    def update_environment(self, player: Player | tuple[Player, ...], dt: float) -> None:
        actors = player if isinstance(player, (tuple, list)) else (player,)
        for actor in actors:
            if self.anchor_owner is actor:
                continue
            if actor.current_flow_x or actor.current_flow_y:
                actor.vx = max(-300.0, min(300.0, actor.vx + actor.current_flow_x * dt))
                actor.vy = max(-260.0, min(260.0, actor.vy + actor.current_flow_y * dt))

    def update_entities_current(self, dt: float) -> None:
        """Apply the source-authored current to every member of its entity group."""
        if not self._matches_state(self.states["crosswind-fan"], 1):
            return

        current = GARDEN_CURRENT
        step_time = max(0.0, min(float(dt), 0.05))

        def crosses_rect(
            start: tuple[float, float],
            end: tuple[float, float],
            rect: tuple[float, float, float, float],
        ) -> bool:
            x, y = start
            dx, dy = end[0] - x, end[1] - y
            left, top, width, height = rect
            t_min, t_max = 0.0, 1.0
            for p, q in (
                (-dx, x - (left - 15)), (dx, left + width + 15 - x),
                (-dy, y - (top - 15)), (dy, top + height + 15 - y),
            ):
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

        for member in GARDEN_ENTITY_GROUP:
            if member.type == "school":
                x, y = self.school_x, self.school_y
                bounds, recovery = self.school_bounds, self.school_recovery
            elif member.type == "companion":
                x, y = self.companion_x, self.companion_y
                bounds, recovery = self.companion_bounds, self.companion_recovery
            else:
                # The authored Level 11 group has no pushable-object member.
                continue

            if not (
                current.x <= x <= current.x + current.width
                and current.y <= y <= current.y + current.height
            ):
                continue
            if any(
                left <= x <= left + width and top <= y <= top + height
                for left, top, width, height in current.exclusion_zones
            ):
                continue

            # Match PuzzleSystem: recover only an already-invalid position;
            # clamp the proposed movement at authored bounds instead of
            # teleporting a member when a normal current step reaches an edge.
            if not (bounds[0] <= x <= bounds[1] and bounds[2] <= y <= bounds[3]):
                if member.type == "school":
                    self.school_x, self.school_y = recovery
                    self.school_lure_satisfied = False
                else:
                    self.companion_x, self.companion_y = recovery
                continue

            damping = 1.0 / (member.mass * (1.0 + member.drag))
            vx, vy = current.vx * damping, current.vy * damping
            speed = math.hypot(vx, vy)
            if speed > current.entity_max_speed:
                scale = current.entity_max_speed / speed
                vx, vy = vx * scale, vy * scale

            proposed = (
                max(bounds[0], min(bounds[1], x + vx * step_time)),
                max(bounds[2], min(bounds[3], y + vy * step_time)),
            )
            if any(crosses_rect((x, y), proposed, rect) for rect in member.obstacles):
                continue

            if member.type == "school":
                self.school_x, self.school_y = proposed
            else:
                self.companion_x, self.companion_y = proposed

    def update(self, dt: float) -> None:
        self.update_school(dt)
