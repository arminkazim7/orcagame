"""Colossus Sanctuary puzzle and sonar weakness port for campaign level six.

Requirements: OG-L06-001.
"""

from __future__ import annotations

import math

from .models import Player
from .ecosystem_fields import FieldSpec
from .movable_objects import MovableObjectSet, ObjectSpec, inside_plate
from .puzzle import PuzzleDevice


CORE_SPEC = ObjectSpec(
    "colossus-magnetic-core", 58, 48, (2200, 3400, 325, 405),
    ((2800, 350), (2200, 350), (3400, 350)), snap_radius=36,
    field_response_tags=frozenset({"attractible", "repellible"}),
)
CORE_FIELDS = (
    FieldSpec.from_mapping({
        "id": "colossus-west-attractor", "type": "attract",
        "center": [2200, 350], "radius": 650, "strength": 900,
        "falloff": "linear", "targets": ["attractible"],
        "source_id": "colossus-attractor", "max_acceleration": 900,
    }),
    FieldSpec.from_mapping({
        "id": "colossus-east-repeller", "type": "repel",
        "center": [1900, 350], "radius": 1800, "strength": 900,
        "falloff": "linear", "targets": ["repellible"],
        "source_id": "colossus-repeller", "max_acceleration": 900,
    }),
)
CORE_WEST_CRADLE = (2200.0, 350.0, 50.0, 50.0)
CORE_EAST_CRADLE = (3400.0, 350.0, 50.0, 50.0)


LEVEL_SIX_REQUIRED = (
    ("colossus-attractor", 1),
    ("colossus-core-cradle-west", True),
    ("colossus-repeller", 2),
    ("colossus-magnetic-core", 2),
    ("colossus-core-cradle-east", True),
    ("weight-gallery", 1),
    ("colossus-pressure-plate", True),
    ("observatory-mirror", 2),
    ("colossus-prism", True),
    ("engine-valve-a", True),
    ("engine-valve-b", True),
)


class LevelSixPuzzle:
    """The Colossus Sanctuary's magnetic core, mirror and pressure-valve route."""

    interaction_radius = 112.0
    boss_weakness_window_seconds = 5.0
    core_stops = (2800.0, 2200.0, 3400.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "weight-gallery": 0,
            "colossus-pressure-plate": False,
            "observatory-mirror": 0,
            "colossus-prism": False,
            "engine-valve-a": False,
            "engine-valve-b": False,
            "colossus-attractor": 0,
            "colossus-repeller": 0,
            "colossus-magnetic-core": 0,
            "colossus-core-cradle-west": False,
            "colossus-core-cradle-east": False,
        }
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.boss_window_seconds = 0.0
        self.beam_segments: list[dict[str, object]] = []
        self.core_objects = MovableObjectSet((CORE_SPEC,))
        self.core_positions = self.core_objects.positions
        self.update(0.0)

    @property
    def core_x(self) -> float:
        return self.core_positions["colossus-magnetic-core"]["x"]

    @property
    def core_y(self) -> float:
        return self.core_positions["colossus-magnetic-core"]["y"]

    @staticmethod
    def _matches_state(value: object, expected: bool | int) -> bool:
        """Prevent bool/int subtype equality from satisfying authored states."""
        return type(value) is type(expected) and value == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_SIX_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        complete = sum(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_SIX_REQUIRED
        )
        return complete, len(LEVEL_SIX_REQUIRED)

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        # Cradles are listed before the magnetic core so the core draws on top.
        return (
            PuzzleDevice("weight-gallery", 850, 345, "Set the sanctuary weight"),
            PuzzleDevice("colossus-pressure-plate", 1450, 345, "Colossus pressure plate"),
            PuzzleDevice("colossus-core-cradle-west", 2200, 350, "Western magnetic cradle"),
            PuzzleDevice("colossus-core-cradle-east", 3400, 350, "Eastern magnetic cradle"),
            PuzzleDevice("colossus-magnetic-core", self.core_x, self.core_y, "Move the magnetic core between the cradles"),
            PuzzleDevice("colossus-attractor", 1850, 350, "Set the western coil to attract"),
            PuzzleDevice("colossus-repeller", 2650, 350, "Set the eastern coil to repel"),
            PuzzleDevice("observatory-mirror", 4550, 330, "Focus the observatory mirror"),
            PuzzleDevice("colossus-prism", 5350, 330, "Colossus prism"),
            PuzzleDevice("engine-valve-a", 5800, 340, "Open the first pressure valve"),
            PuzzleDevice("engine-valve-b", 6200, 340, "Open the second pressure valve"),
        )

    def _interactive(self, device: PuzzleDevice) -> bool:
        key = device.id
        if key in ("colossus-pressure-plate", "colossus-core-cradle-west",
                   "colossus-core-cradle-east", "colossus-prism"):
            return False
        if key == "weight-gallery":
            return not self._matches_state(self.states[key], 1)
        if key == "colossus-magnetic-core":
            return not self._matches_state(self.states[key], 2)
        if key == "colossus-attractor":
            return not self._matches_state(self.states[key], 1)
        if key == "colossus-repeller":
            return self.states[key] != 2
        if key == "observatory-mirror":
            return self.states[key] != 2
        if key in ("engine-valve-a", "engine-valve-b"):
            return not self._matches_state(self.states[key], True)
        return False

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if not self._interactive(device):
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
            self.last_hint = "Swim closer to a sanctuary device, magnetic coil or movable weight."
            return self.last_hint

        key = device.id
        if key == "weight-gallery":
            self.states[key] = 1
            self.states["colossus-pressure-plate"] = True
            self.last_hint = "The sanctuary weight is seated on the Colossus pressure plate."
        elif key == "colossus-attractor":
            self.states[key] = 1
            self.last_hint = "Western magnetic coil set to attract."
        elif key == "colossus-magnetic-core":
            if not self._matches_state(self.states["colossus-core-cradle-west"], True) and not self._matches_state(self.states["colossus-attractor"], 1):
                self.last_hint = "Set the western coil to attract before moving the core."
                return self.last_hint
            if self._matches_state(self.states["colossus-core-cradle-west"], True) and not self._matches_state(self.states["colossus-repeller"], 2):
                self.last_hint = "Set the eastern coil to repel before moving the core east."
                return self.last_hint
            self.last_hint = "Swim into the magnetic core while the coils guide it between the cradles."
        elif key == "colossus-repeller":
            if not self._matches_state(self.states["colossus-core-cradle-west"], True):
                self.last_hint = "Attract the magnetic core into the western cradle first."
                return self.last_hint
            self.states[key] = (int(self.states[key]) + 1) % 3
            if self.states[key] == 2:
                # The repeller is a new force source, not a continuation of
                # the westward attractor's stored momentum. Start its response
                # cleanly so the core immediately begins travelling east.
                self.core_objects.ecosystem_velocities["colossus-magnetic-core"] = [0.0, 0.0]
            label = ("neutral", "attract", "repel")[int(self.states[key])]
            self.last_hint = f"Eastern magnetic coil set to {label} ({self.states[key]}/2)."
        elif key == "observatory-mirror":
            if not self.states["colossus-core-cradle-east"]:
                self.last_hint = "Move the magnetic core into the eastern cradle before focusing the mirror."
                return self.last_hint
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = f"Observatory mirror rotated to position {self.states[key]}."
        elif key in ("engine-valve-a", "engine-valve-b"):
            self.states[key] = True
            self.last_hint = (
                "The first pressure valve is open. The upper current is flowing."
                if key == "engine-valve-a"
                else "The second pressure valve is open. The lower current is flowing."
            )

        self.update(0.0)
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        cx, cy = player.center_x, player.center_y
        if self._matches_state(self.states["engine-valve-a"], True) and 5600 <= cx <= 6000 and 280 <= cy <= 455:
            player.current_flow_x = 90.0
            player.current_flow_y = -12.0
        elif self._matches_state(self.states["engine-valve-b"], True) and 6000 <= cx <= 6400 and 280 <= cy <= 455:
            player.current_flow_x = 105.0
            player.current_flow_y = 12.0

    def update(self, delta_time: float, players: tuple[Player | None, ...] = ()) -> None:
        dt = max(0.0, float(delta_time))
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - dt)
        if self.boss_window_seconds <= 1e-9:
            self.boss_window_seconds = 0.0
        self.core_objects.positions = self.core_positions
        source_states = {
            "colossus-attractor": (
                self._matches_state(self.states["colossus-attractor"], 1)
                and not self._matches_state(self.states["colossus-core-cradle-west"], True)
            ),
            "colossus-repeller": (
                self._matches_state(self.states["colossus-repeller"], 2)
                and self._matches_state(self.states["colossus-core-cradle-west"], True)
            ),
        }
        stops = self.core_objects.step(
            dt, players, {}, ecosystem_fields=CORE_FIELDS,
            source_states=source_states,
        )
        self.states["colossus-magnetic-core"] = max(0, stops["colossus-magnetic-core"])
        # Cradle activation is a one-way progression latch. Recomputing the
        # western flag from the core's current position disables the repeller
        # as soon as the core starts moving east, stranding it between cradles.
        core_position = self.core_positions["colossus-magnetic-core"]
        self.states["colossus-core-cradle-west"] = (
            self._matches_state(self.states["colossus-core-cradle-west"], True)
            or inside_plate(core_position, CORE_WEST_CRADLE)
        )
        self.states["colossus-core-cradle-east"] = (
            self._matches_state(self.states["colossus-core-cradle-east"], True)
            or inside_plate(core_position, CORE_EAST_CRADLE)
        )
        self.states["colossus-prism"] = False
        self.beam_segments = []

        # The source lantern aims directly at the observatory mirror.
        ox, oy = 4000.0, 205.0
        mirror_x, mirror_y = 4550.0, 330.0
        dx, dy = 550.0, 125.0
        length = math.hypot(dx, dy)
        dx, dy = dx / length, dy / length
        mirror_distance = max(0.0, length - 26.0)
        hit_x, hit_y = ox + dx * mirror_distance, oy + dy * mirror_distance
        self.beam_segments.append({
            "source": "observatory-lantern",
            "from": (ox, oy),
            "to": (hit_x, hit_y),
            "colour": "#b9e8ff",
            "harmful": False,
            "width": 4.0,
        })

        if (
            self._matches_state(self.states["colossus-core-cradle-east"], True)
            and self._matches_state(self.states["observatory-mirror"], 2)
        ):
            nx, ny = -0.11, 0.994
            normal_length = math.hypot(nx, ny)
            nx, ny = nx / normal_length, ny / normal_length
            dot = dx * nx + dy * ny
            reflected_x = dx - 2 * dot * nx
            reflected_y = dy - 2 * dot * ny
            reflected_length = math.hypot(reflected_x, reflected_y)
            reflected_x /= reflected_length
            reflected_y /= reflected_length
            start_x = hit_x + reflected_x * 0.05
            start_y = hit_y + reflected_y * 0.05
            receiver_x, receiver_y = 5350.0, 330.0
            receiver_distance = math.hypot(receiver_x - start_x, receiver_y - start_y)
            end_x = start_x + reflected_x * receiver_distance
            end_y = start_y + reflected_y * receiver_distance
            self.beam_segments.append({
                "source": "observatory-lantern",
                "from": (start_x, start_y),
                "to": (end_x, end_y),
                "colour": "#b9e8ff",
                "harmful": False,
                "width": 4.0,
            })
            if math.hypot(end_x - receiver_x, end_y - receiver_y) <= 28.0:
                self.states["colossus-prism"] = True

    def sonar(self, player: Player) -> bool:
        del player
        if not self.completed:
            self.last_hint = "Restore the sanctuary mechanisms before exposing the Colossus rune core."
            return False
        self.boss_window_seconds = self.boss_weakness_window_seconds
        self.last_hint = "COLOSSUS RUNE CORE EXPOSED — FIRE!"
        return True

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0
