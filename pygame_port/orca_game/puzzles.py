"""First campaign puzzle port: Living Reef / Awaken the Reef Gate."""

from __future__ import annotations

from dataclasses import dataclass

from .models import Platform, Player


@dataclass(frozen=True, slots=True)
class PuzzleDevice:
    id: str
    label: str
    x: float
    y: float
    requires: tuple[str, ...] = ()
    radius: float = 44.0
    shootable: bool = False
    optional: bool = False
    blocked_hint: str = "Complete the earlier reef mechanism first."


class LivingReefPuzzle:
    """Small, explicit Python port of Level 1's required activation sequence."""

    DEVICES = (
        PuzzleDevice("outer-bud", "Outer coral bud", 620, 385),
        PuzzleDevice(
            "bubble-vent",
            "Wake the bubble gate",
            850,
            430,
            ("outer-bud",),
            blocked_hint="Awaken the outer coral bud first.",
        ),
        PuzzleDevice(
            "seedshot-bud",
            "Seedshot coral bud",
            1100,
            345,
            ("outer-bud",),
            radius=32,
            shootable=True,
            optional=True,
            blocked_hint="Awaken the outer coral bud before firing a seedshot.",
        ),
        PuzzleDevice(
            "shell-organism",
            "Open the shell nursery",
            1510,
            260,
            ("bubble-vent",),
            blocked_hint="Open the bubble gate to reach the shell nursery.",
        ),
        PuzzleDevice("nursery-bud", "Nursery coral bud", 2130, 395),
        PuzzleDevice("reef-anemone", "Wake the reef anemone", 3020, 255),
        PuzzleDevice("gate-bud", "Final coral bud", 3900, 375),
    )
    REQUIRED = (
        "outer-bud",
        "bubble-vent",
        "shell-organism",
        "nursery-bud",
        "reef-anemone",
        "gate-bud",
    )
    GATE = Platform(1240, 48, 52, 432, False, "upper-reef-seal")
    GROWTH_PLATFORM = Platform(
        680, 418, 430, 18, True, "seedshot-reef-shelf"
    )
    CURRENTS = (
        (680, 245, 760, 180, 82, -18, 1.28, "outer-bud"),
        (1540, 250, 520, 190, 62, 24, 1.28, "shell-organism"),
        (2170, 245, 770, 190, 88, -18, 1.28, "nursery-bud"),
        (3070, 250, 760, 190, 66, 24, 1.28, "reef-anemone"),
    )

    def __init__(self) -> None:
        self.states: dict[str, bool] = {}
        self.seedshot_seconds = 0.0
        self.last_message = "Awaken the outer coral bud. Swim close and press E."

    @property
    def complete(self) -> bool:
        return all(self.states.get(device_id, False) for device_id in self.REQUIRED)

    @property
    def gate_open(self) -> bool:
        return self.states.get("bubble-vent", False)

    @property
    def growth_platform_active(self) -> bool:
        return self.seedshot_seconds > 0

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states.get(key, False) for key in self.REQUIRED), len(self.REQUIRED)

    def update(self, delta_time: float) -> None:
        self.seedshot_seconds = max(0.0, self.seedshot_seconds - max(0.0, delta_time))

    def platforms(self) -> tuple[Platform, ...]:
        dynamic: list[Platform] = []
        if not self.gate_open:
            dynamic.append(self.GATE)
        if self.growth_platform_active:
            dynamic.append(self.GROWTH_PLATFORM)
        return tuple(dynamic)

    def flow_at(self, x: float, y: float) -> tuple[float, float, float]:
        for left, top, width, height, vx, vy, multiplier, device_id in self.CURRENTS:
            if (
                self.states.get(device_id, False)
                and left <= x <= left + width
                and top <= y <= top + height
            ):
                return vx, vy, multiplier
        return 0.0, 0.0, 1.0

    def interact(self, player: Player) -> str | None:
        return self._activate_nearby(player, allow_shootable=False)

    def shoot(self, player: Player) -> str | None:
        message = self._activate_nearby(player, allow_shootable=True)
        return message

    def _activate_nearby(self, player: Player, *, allow_shootable: bool) -> str | None:
        px, py = player.center_x, player.center_y
        nearest: tuple[float, PuzzleDevice] | None = None

        for device in self.DEVICES:
            distance_sq = (px - device.x) ** 2 + (py - device.y) ** 2
            if distance_sq > device.radius ** 2:
                continue
            if device.shootable != allow_shootable:
                continue
            if nearest is None or distance_sq < nearest[0]:
                nearest = (distance_sq, device)

        if nearest is None:
            return None

        device = nearest[1]
        if self.states.get(device.id, False) and not device.optional:
            return f"{device.label} is already awake."

        missing = [required for required in device.requires if not self.states.get(required, False)]
        if missing:
            self.last_message = device.blocked_hint
            return self.last_message

        self.states[device.id] = True
        if device.id == "seedshot-bud":
            self.seedshot_seconds = 14.0
        self.last_message = f"{device.label} awakened."
        return self.last_message

    def draw_devices(self) -> tuple[PuzzleDevice, ...]:
        return self.DEVICES

    def serialize(self) -> dict[str, object]:
        return {
            "states": dict(self.states),
            "seedshot_seconds": self.seedshot_seconds,
        }
