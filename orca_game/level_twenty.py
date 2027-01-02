"""Nordic Realms — Roots of Yggdrasil (Level 20).

Ports the twin root weights, ordered hidden runes, polarity anchors, current
valve and World Tree mirror/prism route from puzzle-data.js.


Requirements: OG-L20-001, OG-L20-002.
"""
from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice


def _same_typed_state(actual: object, expected: object) -> bool:
    """Compare authored state without Python bool/int aliasing."""
    return type(actual) is type(expected) and actual == expected


LEVEL_TWENTY_REQUIRED = (
    ("west-root-weight", 1), ("west-root-plate", True),
    ("root-current-valve", True), ("yggdrasil-gravity-anchor", 1),
    ("yggdrasil-repel-anchor", 2), ("hidden-root-rune-a", True),
    ("hidden-root-rune-b", True), ("east-root-weight", 1),
    ("east-root-plate", True), ("world-tree-mirror", 2),
    ("world-root-prism", True),
)
ROOT_CURRENT_FIELDS = (
    (760.0, 280.0, 500.0, 180.0, 105.0),
    (3160.0, 280.0, 500.0, 180.0, 105.0),
)
PLAYER_GRAVITY_FIELD = (1200.0, 345.0, 520.0, 155.0)
WEST_WEIGHT_STOPS = ((850.0, 345.0), (1200.0, 345.0))
EAST_WEIGHT_STOPS = ((3300.0, 345.0), (3600.0, 345.0))


class LevelTwentyPuzzle:
    """Deterministic root restoration puzzle with source-stable device IDs."""

    interaction_radius = 112.0
    sonar_range = 900.0
    resume_state_fields = ("beam_segments",)

    def __init__(self) -> None:
        self.devices = (
            PuzzleDevice("west-root-weight", 850, 345, "Western root weight"),
            PuzzleDevice("west-root-plate", 1200, 345, "Western root cradle"),
            PuzzleDevice("root-current-valve", 2200, 340, "World Tree current valve"),
            PuzzleDevice("yggdrasil-gravity-anchor", 1100, 220, "Western gravity rune"),
            PuzzleDevice("yggdrasil-repel-anchor", 3100, 220, "Eastern repel rune"),
            PuzzleDevice("hidden-root-rune-a", 2300, 330, "First hidden root rune", hidden=True),
            PuzzleDevice("hidden-root-rune-b", 2650, 330, "Second hidden root rune", hidden=True),
            PuzzleDevice("east-root-weight", 3300, 345, "Eastern root weight"),
            PuzzleDevice("east-root-plate", 3600, 345, "Eastern root cradle"),
            PuzzleDevice("world-tree-mirror", 4150, 335, "World Tree mirror"),
            PuzzleDevice("world-root-prism", 4600, 335, "World root prism"),
        )
        self.states: dict[str, bool | int] = {device.id: False for device in self.devices}
        self.states["west-root-weight"] = 0
        self.states["east-root-weight"] = 0
        self.states["yggdrasil-gravity-anchor"] = 0
        self.states["yggdrasil-repel-anchor"] = 0
        self.states["world-tree-mirror"] = 0
        self.west_weight_x = 850.0
        self.east_weight_x = 3300.0
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.last_interaction_id: str | None = None
        self.revealed: set[str] = set()
        self.beam_segments: list[dict[str, object]] = []
        self._refresh_derived()

    @property
    def completed(self) -> bool:
        return all(
            _same_typed_state(self.states[key], value)
            for key, value in LEVEL_TWENTY_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                _same_typed_state(self.states[key], value)
                for key, value in LEVEL_TWENTY_REQUIRED
            ),
            len(LEVEL_TWENTY_REQUIRED),
        )

    @property
    def west_weight_position(self) -> tuple[float, float]:
        return self.west_weight_x, 345.0

    @property
    def east_weight_position(self) -> tuple[float, float]:
        return self.east_weight_x, 345.0

    def _device_position(self, device: PuzzleDevice) -> tuple[float, float]:
        if device.id == "west-root-weight":
            return self.west_weight_position
        if device.id == "east-root-weight":
            return self.east_weight_position
        return device.x, device.y

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in ("west-root-weight", "east-root-weight", "west-root-plate", "east-root-plate", "world-root-prism"):
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            x, y = self._device_position(device)
            distance = math.hypot(player.center_x - x, player.center_y - y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        self.last_interaction_id = None
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a World Tree device."
            return self.last_hint
        key = device.id
        if key == "root-current-valve":
            self.states[key] = not _same_typed_state(self.states[key], True)
            self.last_hint = (
                "World Tree current opened."
                if _same_typed_state(self.states[key], True)
                else "World Tree current closed."
            )
        elif key in ("yggdrasil-gravity-anchor", "yggdrasil-repel-anchor"):
            current = self.states[key]
            if type(current) is not int or current not in range(3):
                current = 0
            self.states[key] = (current + 1) % 3
            mode = ("neutral", "attract", "repel")[self.states[key]]
            self.last_hint = f"{device.label}: {mode}."
        elif key == "hidden-root-rune-a":
            if not _same_typed_state(self.states["root-current-valve"], True):
                self.last_hint = "Open the World Tree current before searching for its root runes."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "First hidden root rune restored."
            self.last_interaction_id = key
        elif key == "hidden-root-rune-b":
            if not _same_typed_state(self.states["hidden-root-rune-a"], True):
                self.last_hint = "Activate the first hidden root rune before the second."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "Second hidden root rune restored. Eastern root path unlocked."
            self.last_interaction_id = key
        elif key == "world-tree-mirror":
            if not (
                _same_typed_state(self.states["west-root-plate"], True)
                and _same_typed_state(self.states["east-root-plate"], True)
            ):
                self.last_hint = "Seat both root weights in their cradles before focusing the World Tree mirror."
                return self.last_hint
            current = self.states[key]
            if type(current) is not int or current not in range(4):
                current = 0
            self.states[key] = (current + 1) % 4
            self.last_hint = f"World Tree mirror rotated to orientation {self.states[key]}."
        self._refresh_derived()
        return self.last_hint

    def sonar(self, player: Player) -> set[str]:
        found: set[str] = set()
        for device_id, (x, y) in {
            "hidden-root-rune-a": (2300.0, 330.0),
            "hidden-root-rune-b": (2650.0, 330.0),
        }.items():
            if math.hypot(player.center_x - x, player.center_y - y) <= self.sonar_range:
                found.add(device_id)
        self.revealed.update(found)
        if found:
            self.last_hint = "Sonar reveals hidden World Tree root runes."
        else:
            self.last_hint = "Sonar returns a low, woody resonance."
        return found

    def _refresh_derived(self) -> None:
        self.states["west-root-weight"] = int(self.west_weight_x >= 1172.0)
        self.states["east-root-weight"] = int(self.east_weight_x >= 3572.0)
        self.states["west-root-plate"] = self.west_weight_x >= 1172.0
        self.states["east-root-plate"] = self.east_weight_x >= 3572.0
        mirror_aligned = (
            _same_typed_state(self.states["world-tree-mirror"], 2)
            and _same_typed_state(self.states["west-root-plate"], True)
            and _same_typed_state(self.states["east-root-plate"], True)
        )
        self.states["world-root-prism"] = mirror_aligned
        self.beam_segments = []
        if mirror_aligned:
            self.beam_segments = [
                {"from": (2650.0, 205.0), "to": (4150.0, 335.0), "width": 5, "harmful": False, "source": "World Tree lantern"},
                {"from": (4150.0, 335.0), "to": (4600.0, 335.0), "width": 5, "harmful": False, "source": "World Tree mirror"},
            ]

    def update(self, delta_time: float) -> None:
        self._refresh_derived()

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if not _same_typed_state(self.states["root-current-valve"], True):
            return
        for x, y, width, height, vx in ROOT_CURRENT_FIELDS:
            if x <= player.center_x <= x + width and y <= player.center_y <= y + height:
                player.current_flow_x = vx
                return

    def update_environment(self, player: Player | tuple[Player, ...], delta_time: float) -> None:
        if not _same_typed_state(self.states["root-current-valve"], True):
            return
        if not math.isfinite(delta_time) or delta_time < 0:
            return
        actors = player if isinstance(player, (tuple, list)) else (player,)
        # Shared weights advance once, while each diver receives their own field.
        if _same_typed_state(self.states["yggdrasil-gravity-anchor"], 1):
            self.west_weight_x = min(1200.0, self.west_weight_x + 220.0 * delta_time)
        if (
            _same_typed_state(self.states["hidden-root-rune-b"], True)
            and _same_typed_state(self.states["yggdrasil-repel-anchor"], 2)
        ):
            self.east_weight_x = min(3600.0, self.east_weight_x + 220.0 * delta_time)
        x, y, radius, strength = PLAYER_GRAVITY_FIELD
        polarity = self.states["yggdrasil-gravity-anchor"]
        if type(polarity) is not int or polarity not in (1, 2):
            polarity = 0
        force_step = min(delta_time, 1.0 / 15.0)
        for actor in actors:
            distance = math.hypot(actor.center_x - x, actor.center_y - y)
            if distance < radius and distance > 1 and polarity in (1, 2):
                force = strength * (1.0 - distance / radius) * (1 if polarity == 1 else -1)
                actor.vx = max(-300.0, min(300.0, actor.vx + ((x - actor.center_x) / distance) * force * force_step))
                actor.vy = max(-260.0, min(260.0, actor.vy + ((y - actor.center_y) / distance) * force * force_step))
        self._refresh_derived()
