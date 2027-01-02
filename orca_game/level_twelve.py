"""Kelp Cathedral puzzle, root-pillar sequence, light path and companion.

Authored puzzle values are transcribed from src/worlds/puzzle-data.js (level 12).


Requirements: OG-L12-001.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice

LEVEL_TWELVE_SEQUENCE = ("spore-pillar-a", "spore-pillar-b", "spore-pillar-c")
LEVEL_TWELVE_REQUIRED = (
    ("tide-valve", True),
    ("tide-deflector", 1),
    ("tide-receiver", True),
    ("spore-pillar-a", True),
    ("spore-pillar-b", True),
    ("spore-pillar-c", True),
    ("root-seed-stone", 1),
    ("root-cradle", True),
)


@dataclass(frozen=True, slots=True)
class CathedralAnchor:
    id: str
    x: float
    y: float
    radius: float
    launch_speed: float
    direction_x: float
    direction_y: float


@dataclass(frozen=True, slots=True)
class CathedralCurrent:
    x: float
    y: float
    width: float
    height: float
    vx: float
    vy: float
    device_id: str


CATHEDRAL_ANCHORS = (
    CathedralAnchor("pillar-anchor-west", 1120, 350, 66, 270, 1, -0.07),
    CathedralAnchor("pillar-anchor-east", 3300, 350, 66, 250, 1, 0),
)
CATHEDRAL_CURRENTS = (
    CathedralCurrent(620, 270, 1050, 190, 115, -8, "tide-valve"),
    CathedralCurrent(3120, 290, 390, 125, 68, 0, "root-current-switch"),
)
COMPANION_TASK = (3040.0, 330.0)


class LevelTwelvePuzzle:
    """Restore the tide beam and three root pillars, then seat the seed stone."""
    show_companion_update_hints = True
    companion_completion_message = "The Kelp Cathedral is restored. Swim to the Kelp Guardian."

    interaction_radius = 112.0
    companion_command_radius = 118.0
    companion_speed = 195.0
    companion_follow_distance = 98.0
    companion_recover_distance = 1500.0
    companion_bounds = (240.0, 4580.0, 180.0, 470.0)
    companion_recovery = (320.0, 245.0)
    companion_task_range = 48.0
    boss_weakness_window_seconds = 2.2

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "root-current-switch": False,
            "tide-valve": False,
            "tide-deflector": 0,
            "tide-receiver": False,
            "spore-pillar-a": False,
            "spore-pillar-b": False,
            "spore-pillar-c": False,
            "root-seed-stone": 0,
            "root-cradle": False,
        }
        self.devices = (
            PuzzleDevice("tide-valve", 470, 340, "Open the tide pillar valve"),
            PuzzleDevice("tide-deflector", 1010, 330, "Align the tide deflector"),
            PuzzleDevice("tide-receiver", 1580, 330, "Tide pillar light receiver"),
            PuzzleDevice("spore-pillar-a", 1980, 340, "First spore pillar"),
            PuzzleDevice("spore-pillar-b", 2300, 340, "Second spore pillar"),
            PuzzleDevice("spore-pillar-c", 2610, 340, "Third spore pillar"),
            PuzzleDevice("root-current-switch", 3040, 330, "Kelp sprite current switch"),
            PuzzleDevice("root-cradle", 3470, 350, "Root pillar pressure cradle"),
            PuzzleDevice("root-seed-stone", 3190, 350, "Push the seed stone into its root cradle"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.sequence_progress = 0
        self.companion_x, self.companion_y = self.companion_recovery
        self.companion_mode = "follow"
        self.companion_task_index = 0
        self.companion_wait_position = self.companion_recovery
        self.anchor_held: CathedralAnchor | None = None
        self.anchor_owner: Player | None = None
        self.companion_owner: Player | None = None
        self.boss_window_seconds = 0.0
        self.beam_segments: list[dict[str, object]] = []
        self.update(0.0)

    @staticmethod
    def _matches_state(value: object, expected: bool | int) -> bool:
        """Prevent bool/int subtype equality from satisfying authored states."""
        return type(value) is type(expected) and value == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_TWELVE_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        count = sum(
            self._matches_state(self.states[key], value)
            for key, value in LEVEL_TWELVE_REQUIRED
        )
        return count, len(LEVEL_TWELVE_REQUIRED)

    @property
    def seed_stone_position(self) -> tuple[float, float]:
        at_relay = self._matches_state(self.states["root-seed-stone"], 1)
        return (3190.0, 350.0) if not at_relay else (3470.0, 350.0)

    @property
    def companion_position(self) -> tuple[float, float]:
        return self.companion_x, self.companion_y

    def _near_companion(self, player: Player) -> bool:
        return math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) <= self.companion_command_radius

    def _device_position(self, device: PuzzleDevice) -> tuple[float, float]:
        if device.id == "root-seed-stone":
            return self.seed_stone_position
        return device.x, device.y

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        required = dict(LEVEL_TWELVE_REQUIRED)
        for device in self.devices:
            if device.id in ("tide-receiver", "root-current-switch", "root-cradle"):
                continue
            expected = required.get(device.id)
            if expected is not None and self._matches_state(self.states[device.id], expected):
                continue
            x, y = self._device_position(device)
            distance = math.hypot(player.center_x - x, player.center_y - y)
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
                "follow": "Kelp sprite: follow.",
                "wait": "Kelp sprite: hold position.",
                "assist": "Kelp sprite: assist by opening the seed-stone current.",
            }[self.companion_mode]
            return self.last_hint

        device = self.nearest(player)
        if device is None:
            self.last_hint = "Open the tide valve, align its beam, restore the three spore pillars in order, then seat the seed stone."
            return self.last_hint

        key = device.id
        if key == "tide-valve":
            self.states[key] = True
            self.last_hint = "The tide pillar valve opens. The western current begins to flow."
        elif key == "tide-deflector":
            if not self._matches_state(self.states["tide-valve"], True):
                self.last_hint = "Open the tide valve before adjusting the deflector."
                return self.last_hint
            current_state = self.states[key]
            if type(current_state) is not int or current_state not in (0, 1, 2, 3):
                self.last_hint = "The tide deflector has an invalid saved orientation."
                return self.last_hint
            self.states[key] = (current_state + 1) % 4
            self.last_hint = "The tide deflector aligns with the receiver." if self.states[key] == 1 else f"Tide deflector orientation {self.states[key]}. Align it to 1."
        elif key in LEVEL_TWELVE_SEQUENCE:
            expected = LEVEL_TWELVE_SEQUENCE[self.sequence_progress] if self.sequence_progress < len(LEVEL_TWELVE_SEQUENCE) else None
            if key == "spore-pillar-a" and not self.states["tide-receiver"]:
                self.last_hint = "Focus the tide deflector until its beam lights the receiver."
                return self.last_hint
            if key != expected:
                for pillar in LEVEL_TWELVE_SEQUENCE:
                    self.states[pillar] = False
                self.sequence_progress = 0
                self.last_hint = "The root-pillar harmony breaks. Begin again with the first spore pillar."
                return self.last_hint
            self.states[key] = True
            self.sequence_progress += 1
            self.last_hint = f"{device.label} restored in the root-pillar sequence."
        elif key == "root-seed-stone":
            if not all(self._matches_state(self.states[pillar], True) for pillar in LEVEL_TWELVE_SEQUENCE):
                self.last_hint = "Restore all three root pillars before moving the seed stone."
                return self.last_hint
            self.states[key] = 1
            self.states["root-cradle"] = True
            self.last_hint = "The seed stone settles into the root cradle. The three pillars are restored."
        return self.last_hint

    @staticmethod
    def _move_toward(x: float, y: float, tx: float, ty: float, speed: float, dt: float) -> tuple[float, float]:
        dx, dy = tx - x, ty - y
        distance = math.hypot(dx, dy)
        step = speed * max(0.0, min(dt, 0.1))
        if distance <= step or distance < 1:
            return tx, ty
        return x + dx / distance * step, y + dy / distance * step

    def update_companion(self, dt: float, player: Player) -> None:
        player = self.companion_owner or player
        if (self.companion_mode != "assist"
                and math.hypot(player.center_x - self.companion_x, player.center_y - self.companion_y) > self.companion_recover_distance):
            self.companion_x, self.companion_y = self.companion_recovery
            self.companion_mode = "follow"
        if self.companion_mode == "follow":
            target = (player.center_x - player.facing * self.companion_follow_distance, player.center_y - 18)
        elif self.companion_mode == "wait":
            target = self.companion_wait_position
        else:
            target = COMPANION_TASK
            if self._matches_state(self.states["root-current-switch"], True):
                self.companion_task_index = 1
                self.companion_mode = "follow"
                return
        min_x, max_x, min_y, max_y = self.companion_bounds
        target = (max(min_x, min(max_x, target[0])), max(min_y, min(max_y, target[1])))
        self.companion_x, self.companion_y = self._move_toward(
            self.companion_x, self.companion_y, *target, self.companion_speed, dt
        )
        if self.companion_mode == "assist" and math.hypot(
            COMPANION_TASK[0] - self.companion_x, COMPANION_TASK[1] - self.companion_y
        ) <= self.companion_task_range:
            self.states["root-current-switch"] = True
            self.companion_task_index = 1
            self.companion_mode = "follow"
            self.last_hint = "The kelp sprite opens the seed-stone current."

    def _refresh_light_network(self) -> None:
        self.states["tide-receiver"] = (
            self._matches_state(self.states["tide-valve"], True)
            and self._matches_state(self.states["tide-deflector"], 1)
        )
        self.beam_segments = []
        if not self._matches_state(self.states["tide-valve"], True):
            return
        self.beam_segments.append({
            "from": (470.0, 205.0), "to": (1010.0, 330.0),
            "colour": "#8de9df", "width": 9.0, "harmful": False, "source": "tide lantern",
        })
        if self._matches_state(self.states["tide-deflector"], 1):
            self.beam_segments.append({
                "from": (1010.0, 330.0), "to": (1580.0, 330.0),
                "colour": "#a7f2ce", "width": 8.0, "harmful": False, "source": "tide deflector",
            })

    def sonar(self, player: Player) -> tuple[str, ...]:
        if self.completed:
            self.boss_window_seconds = self.boss_weakness_window_seconds
            self.last_hint = "KELP GUARDIAN ROOT HEART EXPOSED — FIRE!"
        else:
            self.last_hint = "Sonar traces the tide beam and the three root pillars."
        return ()

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if self.anchor_owner is player or player.kelp_anchor_launch_impulse:
            return
        for current in CATHEDRAL_CURRENTS:
            if not self._matches_state(self.states[current.device_id], True):
                continue
            if (player.x < current.x + current.width and player.x + player.width > current.x
                    and player.y < current.y + current.height and player.y + player.height > current.y):
                player.current_flow_x = current.vx
                player.current_flow_y = current.vy
                break

    def update_environment(self, player: Player | tuple[Player, ...], dt: float) -> None:
        actors = player if isinstance(player, (tuple, list)) else (player,)
        for actor in actors:
            if self.anchor_owner is actor:
                continue
            if actor.current_flow_x or actor.current_flow_y:
                actor.vx = max(-300.0, min(300.0, actor.vx + actor.current_flow_x * dt))
                actor.vy = max(-260.0, min(260.0, actor.vy + actor.current_flow_y * dt))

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
            active = next((field for field in CATHEDRAL_CURRENTS
                           if field.device_id in self.states and self._matches_state(self.states[field.device_id], True)
                           and field.x <= anchor.x <= field.x + field.width
                           and field.y <= anchor.y <= field.y + field.height), None)
            vx, vy = (active.vx, active.vy) if active else (anchor.direction_x, anchor.direction_y)
            magnitude = math.hypot(vx, vy) or 1.0
            player.vx = vx / magnitude * anchor.launch_speed
            player.vy = vy / magnitude * anchor.launch_speed
            player.kelp_anchor_launch_impulse = True
            self.anchor_held = None
            self.last_hint = "Released from the cathedral root anchor."
            return True
        if not held:
            return False
        anchor = min(CATHEDRAL_ANCHORS, key=lambda item: math.hypot(player.center_x - item.x, player.center_y - item.y))
        if math.hypot(player.center_x - anchor.x, player.center_y - anchor.y) > anchor.radius:
            return False
        self.anchor_held = anchor
        self.anchor_owner = player
        player.kelp_anchor_id = anchor.id
        player.x = anchor.x - player.width / 2
        player.y = anchor.y - player.height / 2
        player.vx = player.vy = 0.0
        self.last_hint = "Holding the cathedral root anchor. Release E to launch."
        return True

    def update(self, dt: float) -> None:
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - max(0.0, dt))
        self._refresh_light_network()
