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
    hidden: bool = False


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



# Coral Coast — Dive 2 (Anemone Gardens)
LEVEL_TWO_SEQUENCE = ("blue-anemone", "crosscurrent-anemone", "hollow-anemone")
REQUIRED_LEVEL_TWO = (
    "blue-anemone",
    "crosscurrent-anemone",
    "hollow-anemone",
    "garden-lantern",
    "garden-shell-weight",
    "shell-plate",
)
LEVEL_TWO_DEVICES = (
    PuzzleDevice("blue-anemone", 700, 390, "Blue basin anemone"),
    PuzzleDevice("crosscurrent-anemone", 2100, 255, "Crosscurrent anemone"),
    PuzzleDevice("hollow-anemone", 3300, 390, "Lantern hollow anemone"),
    PuzzleDevice("shell-plate", 3070, 430, "Pearl-shell pressure plate"),
    PuzzleDevice("garden-lantern", 4100, 270, "Light the garden lantern"),
)
LEVEL_TWO_CURRENT = CurrentField(3140, 330, 330, 140, 170, -90, 1.24, "shell-plate")


class LevelTwoPuzzle:
    """Port of the required Anemone Gardens sequence and shell-weight route.

    Optional whistle resonance, glowfish-school cooperation and harmony-cache
    interactions remain separate unported features; they do not block the main
    six-part campaign objective.
    """

    interaction_radius = 112.0
    shell_stops = ((2870.0, 430.0), (2970.0, 430.0), (3070.0, 430.0))

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "blue-anemone": False,
            "crosscurrent-anemone": False,
            "hollow-anemone": False,
            "garden-lantern": False,
            "garden-shell-weight": 0,
            "shell-plate": False,
        }
        self._static_devices = LEVEL_TWO_DEVICES
        self.sequence_index = 0
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        return self._static_devices + (self._shell_device(),)

    @property
    def shell_position(self) -> int:
        return int(self.states["garden-shell-weight"])

    @property
    def completed(self) -> bool:
        return (
            self.sequence_index == len(LEVEL_TWO_SEQUENCE)
            and bool(self.states["garden-lantern"])
            and self.shell_position == 2
            and bool(self.states["shell-plate"])
        )

    @property
    def progress(self) -> tuple[int, int]:
        complete = sum(
            self.shell_position == 2 if key == "garden-shell-weight"
            else bool(self.states[key])
            for key in REQUIRED_LEVEL_TWO
        )
        return complete, len(REQUIRED_LEVEL_TWO)

    def update(self, delta_time: float) -> None:
        del delta_time

    def _shell_device(self) -> PuzzleDevice:
        x, y = self.shell_stops[self.shell_position]
        return PuzzleDevice("garden-shell-weight", x, y, "Push the pearl shell onto the reef plate")

    def nearest(self, player: Player) -> PuzzleDevice | None:
        candidates = [
            device for device in self._static_devices
            if device.id not in ("shell-plate",) and not bool(self.states[device.id])
        ]
        if self.shell_position < 2:
            candidates.append(self._shell_device())

        best = None
        best_distance = self.interaction_radius
        for device in candidates:
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best = device
                best_distance = distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to an anemone or the pearl shell."
            return self.last_hint

        if device.id == "garden-shell-weight":
            if not self.states["crosscurrent-anemone"]:
                self.last_hint = "Wake the crosscurrent anemone before pushing the pearl shell."
                return self.last_hint
            self.states["garden-shell-weight"] = min(2, self.shell_position + 1)
            if self.shell_position == 2:
                self.states["shell-plate"] = True
                self.last_hint = "Pearl shell seated. The pressure plate is active."
            else:
                self.last_hint = f"Pearl shell moved to stop {self.shell_position + 1}/2."
            return self.last_hint

        if device.id in LEVEL_TWO_SEQUENCE:
            expected = LEVEL_TWO_SEQUENCE[self.sequence_index] if self.sequence_index < len(LEVEL_TWO_SEQUENCE) else None
            if device.id != expected:
                self.last_hint = (
                    "Wake the blue basin anemone first."
                    if self.sequence_index == 0
                    else "Follow the anemone sequence: blue basin, crosscurrent, then hollow."
                )
                return self.last_hint
            self.states[device.id] = True
            self.sequence_index += 1
            self.last_hint = f"{device.label} awakened ({self.sequence_index}/3)."
            return self.last_hint

        if device.id == "garden-lantern":
            if self.sequence_index < len(LEVEL_TWO_SEQUENCE):
                self.last_hint = "Complete the three-anemone sequence first."
                return self.last_hint
            if not self.states["shell-plate"]:
                self.last_hint = "Push the pearl shell onto its pressure plate first."
                return self.last_hint
            self.states["garden-lantern"] = True
            self.last_hint = "Garden lantern lit. The route is complete."
            return self.last_hint

        return "This garden device cannot be activated yet."

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if not self.states["shell-plate"]:
            return
        current = LEVEL_TWO_CURRENT
        if (
            current.x <= player.center_x <= current.x + current.width
            and current.y <= player.center_y <= current.y + current.height
        ):
            player.current_flow_x = current.vx
            player.current_flow_y = current.vy
            player.current_surf_multiplier = current.surf_multiplier



# Coral Coast — Dive 3 (Heart of the Reef)
LEVEL_THREE_DEVICES = (
    PuzzleDevice("tide-heart", 820, 260, "Tide heart"),
    PuzzleDevice("glow-heart", 2250, 390, "Glow heart"),
    PuzzleDevice(
        "deep-echo-shell", 3200, 340, "Hidden echo shell",
        (("tide-heart", True), ("glow-heart", True)),
        hidden=True,
    ),
    PuzzleDevice(
        "root-heart", 3650, 265, "Root heart",
        (("deep-echo-shell", True),),
    ),
)


class LevelThreePuzzle:
    """Port of the four-heart sequence, sonar reveal and restored current field."""

    interaction_radius = 112.0
    sonar_range = 800.0

    def __init__(self) -> None:
        self.devices = LEVEL_THREE_DEVICES
        self.states = {device.id: False for device in self.devices}
        self.revealed: set[str] = set()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def completed(self) -> bool:
        return all(self.states[device.id] for device in self.devices)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states.values()), len(self.devices)

    def update(self, delta_time: float) -> None:
        del delta_time

    def sonar(self, player: Player) -> tuple[str, ...]:
        """Reveal authored hidden devices within the source sonar range."""
        newly_revealed = []
        for device in self.devices:
            if not device.hidden or device.id in self.revealed:
                continue
            distance = math.hypot(
                player.center_x - device.x,
                player.center_y - device.y,
            )
            if distance <= self.sonar_range:
                self.revealed.add(device.id)
                newly_revealed.append(device.id)

        if newly_revealed:
            self.last_hint = "Sonar found a hidden echo shell."
        else:
            self.last_hint = "Sonar sweep complete. No hidden reef devices nearby."
        return tuple(newly_revealed)

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.hidden and device.id not in self.revealed:
                continue
            if self.states[device.id]:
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
            self.last_hint = "Swim closer to a reef heart."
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
            if device.id == "deep-echo-shell":
                self.last_hint = (
                    "Restore the Tide Heart and Glow Heart before awakening the echo shell."
                )
            else:
                self.last_hint = "Use sonar to reveal and awaken the hidden echo shell first."
            return self.last_hint

        self.states[device.id] = True
        self.last_hint = f"{device.label} restored."
        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

        if not self.states["glow-heart"]:
            return

        inside = (
            2420 <= player.center_x <= 3220
            and 300 <= player.center_y <= 470
        )
        if inside:
            player.current_flow_x = 105.0
            player.current_flow_y = -12.0
            player.current_surf_multiplier = 1.3

    def activate_seedshot_bud(self) -> bool:
        self.last_hint = "The reef hearts respond to interaction, not seedshots."
        return False
