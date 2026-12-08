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
        self.boss_window_ms = 0.0
        self.boss_weakness_label = "Coral Warden core"
        self.boss_weakness_window_ms = 2200.0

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
        self.boss_window_ms = max(0.0, self.boss_window_ms - max(0.0, delta_time) * 1000.0)

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_ms > 0.0

    def sonar(self, player: Player) -> tuple[str, ...]:
        """Reveal authored hidden devices within the source sonar range."""
        newly_revealed = []
        boss_window_opened = self.completed
        if boss_window_opened:
            self.boss_window_ms = self.boss_weakness_window_ms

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

        if boss_window_opened:
            self.last_hint = "CORAL WARDEN CORE EXPOSED — FIRE!"
        elif newly_revealed:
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


# Sunken Ruins — Dive 1 (Forgotten Entrance)
SUNKEN_RUINS_REQUIRED = (
    ("forecourt-magnet", 1),
    ("forecourt-iron-relic", 1),
    ("forecourt-magnetic-cradle", True),
    ("forecourt-mirror", 1),
    ("gallery-mirror", 3),
    ("court-mirror", 2),
    ("forecourt-prism", True),
    ("gallery-prism", True),
    ("guardian-prism", True),
)

_FORECOURT_NORMALS = (
    (1.0, 0.0),
    (-0.089, 0.996),
    (0.707, 0.707),
    (0.707, -0.707),
)
_GALLERY_NORMALS = (
    (1.0, 0.0),
    (0.707, 0.707),
    (0.707, -0.707),
    (-0.089, 0.996),
)
_COURT_NORMALS = (
    (1.0, 0.0),
    (0.707, 0.707),
    (-0.089, 0.996),
    (0.707, -0.707),
)
_SENTINEL_NORMALS = (
    (1.0, 0.0),
    (math.sqrt(0.5), -math.sqrt(0.5)),
    (0.0, 1.0),
    (math.sqrt(0.5), math.sqrt(0.5)),
)


def _ray_circle_distance(
    ox: float, oy: float, dx: float, dy: float,
    cx: float, cy: float, radius: float, maximum: float,
) -> float | None:
    """Return the first positive ray/circle contact distance."""
    vx, vy = cx - ox, cy - oy
    projection = vx * dx + vy * dy
    if projection < 0:
        return None
    perpendicular_sq = vx * vx + vy * vy - projection * projection
    radius_sq = radius * radius
    if perpendicular_sq > radius_sq:
        return None
    half_chord = math.sqrt(max(0.0, radius_sq - perpendicular_sq))
    distance = projection - half_chord
    if distance <= 1e-4:
        distance = projection + half_chord
    return distance if 1e-4 < distance <= maximum else None


def _ray_rect_distance(
    ox: float, oy: float, dx: float, dy: float,
    rect: tuple[float, float, float, float], maximum: float,
) -> float | None:
    """Slab intersection for a ray against an axis-aligned rectangle."""
    x, y, width, height = rect
    low, high = 0.0, maximum
    for origin, direction, minimum, maximum_edge in (
        (ox, dx, x, x + width),
        (oy, dy, y, y + height),
    ):
        if abs(direction) < 1e-9:
            if origin < minimum or origin > maximum_edge:
                return None
            continue
        first = (minimum - origin) / direction
        second = (maximum_edge - origin) / direction
        low = max(low, min(first, second))
        high = min(high, max(first, second))
        if high < low:
            return None
    return low if 1e-4 < low <= maximum else None


class LevelFourPuzzle:
    """Mirror, receiver and magnetic-relic puzzle for Sunken Ruins — Dive 1.

    The three required lantern paths use the authored source positions, mirror
    normals and receiver locations. The optional sentinel lamp and shield are
    represented too; moving the shield exposes its vertical harmful beam.
    """

    interaction_radius = 112.0
    max_bounces = 2

    _MIRRORS = {
        "forecourt-mirror": (760.0, 340.0, _FORECOURT_NORMALS),
        "gallery-mirror": (2180.0, 340.0, _GALLERY_NORMALS),
        "court-mirror": (3630.0, 340.0, _COURT_NORMALS),
        "sentinel-deflector": (3650.0, 280.0, _SENTINEL_NORMALS),
    }
    _RECEIVERS = {
        "forecourt-prism": (1450.0, 340.0, 28.0),
        "gallery-prism": (2870.0, 340.0, 28.0),
        "guardian-prism": (4320.0, 340.0, 28.0),
        "sentinel-sensor": (3650.0, 430.0, 28.0),
    }
    _SOURCES = (
        ("forecourt-lantern", 180.0, 235.0, 580.0, 105.0, 1800.0, "#ffcf82", False, 4.0),
        ("gallery-lantern", 1600.0, 235.0, 580.0, 105.0, 1800.0, "#d9e8ff", False, 4.0),
        ("court-lantern", 3050.0, 235.0, 580.0, 105.0, 1800.0, "#ffe4a3", False, 4.0),
        ("statue-eye-beam", 3000.0, 150.0, 0.0, 1.0, 380.0, "#ff625d", True, 18.0),
        ("sentinel-lamp", 3100.0, 280.0, 1.0, 0.0, 900.0, "#9feaff", False, 4.0),
    )

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "forecourt-magnet": 0,
            "forecourt-iron-relic": 0,
            "forecourt-magnetic-cradle": False,
            "forecourt-mirror": 0,
            "gallery-mirror": 0,
            "court-mirror": 0,
            "forecourt-prism": False,
            "gallery-prism": False,
            "guardian-prism": False,
            "sentinel-shield": 0,
            "sentinel-deflector": 0,
            "sentinel-sensor": False,
        }
        self.relic_x = 2050.0
        self.shield_x = 3000.0
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.beam_segments: list[dict[str, object]] = []
        self.update(0.0)

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        return self._make_devices()

    def _make_devices(self) -> tuple[PuzzleDevice, ...]:
        return (
            PuzzleDevice("forecourt-mirror", 760, 340, "Forecourt statue mirror"),
            PuzzleDevice("gallery-mirror", 2180, 340, "Gallery mirror"),
            PuzzleDevice("court-mirror", 3630, 340, "Guardian statue mirror"),
            PuzzleDevice("forecourt-magnet", 1100, 230, "Switch the forecourt magnetic coil"),
            PuzzleDevice("forecourt-magnetic-cradle", 1650, 420, "Forecourt iron cradle"),
            PuzzleDevice("forecourt-iron-relic", self.relic_x, 420, "Guide the iron relic to the cradle"),
            PuzzleDevice("forecourt-prism", 1450, 340, "Forecourt light receiver"),
            PuzzleDevice("gallery-prism", 2870, 340, "Gallery light receiver"),
            PuzzleDevice("guardian-prism", 4320, 340, "Guardian light receiver"),
            PuzzleDevice("sentinel-shield", self.shield_x, 320, "Slide the iron shield"),
            PuzzleDevice("sentinel-deflector", 3650, 280, "Aim the optional sentry deflector"),
            PuzzleDevice("sentinel-sensor", 3650, 430, "Optional sentry sensor"),
        )

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in SUNKEN_RUINS_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        complete = sum(self.states[key] == expected for key, expected in SUNKEN_RUINS_REQUIRED)
        return complete, len(SUNKEN_RUINS_REQUIRED)

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def _interactive(self, device: PuzzleDevice) -> bool:
        key = device.id
        if key in self._RECEIVERS or key == "forecourt-magnetic-cradle":
            return False
        if key == "forecourt-magnet":
            return self.states[key] != 1
        if key == "forecourt-iron-relic":
            return self.states[key] != 1
        if key == "sentinel-shield":
            return self.states[key] != 1
        if key in ("forecourt-mirror", "gallery-mirror", "court-mirror"):
            target = {"forecourt-mirror": 1, "gallery-mirror": 3, "court-mirror": 2}[key]
            return self.states[key] != target
        if key == "sentinel-deflector":
            return self.states[key] != 1
        return False

    def nearest(self, player: Player) -> PuzzleDevice | None:
        candidates = [device for device in self.devices if self._interactive(device)]
        best: PuzzleDevice | None = None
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
            self.last_hint = "Swim closer to a mirror, magnetic coil or movable relic."
            return self.last_hint

        key = device.id
        if key == "forecourt-magnet":
            self.states[key] = 1
            self.last_hint = "The forecourt magnetic coil is attracting the iron relic."
        elif key == "forecourt-iron-relic":
            if self.states["forecourt-magnet"] != 1:
                self.last_hint = "Switch on the forecourt magnetic coil before moving the iron relic."
                return self.last_hint
            self.relic_x = 1650.0
            self.states[key] = 1
            self.states["forecourt-magnetic-cradle"] = True
            self.last_hint = "The iron relic is seated in the magnetic cradle."
        elif key in ("forecourt-mirror", "gallery-mirror", "court-mirror"):
            if key == "forecourt-mirror" and not self.states["forecourt-magnetic-cradle"]:
                self.last_hint = "Use the magnetic coil to seat the iron relic in the forecourt cradle first."
                return self.last_hint
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = f"{device.label} rotated to position {self.states[key]}."
        elif key == "sentinel-shield":
            self.shield_x = 3200.0
            self.states[key] = 1
            self.last_hint = "The iron shield has moved. The statue eye beam is exposed."
        elif key == "sentinel-deflector":
            self.states[key] = (int(self.states[key]) + 1) % 4
            self.last_hint = f"Sentinel deflector aligned to position {self.states[key]}."

        self.update(0.0)
        return self.last_hint

    def _trace_source(
        self,
        *,
        source_id: str,
        origin_x: float,
        origin_y: float,
        direction_x: float,
        direction_y: float,
        maximum: float,
        colour: str,
        harmful: bool,
        width: float,
    ) -> None:
        length = math.hypot(direction_x, direction_y)
        if length <= 1e-9 or maximum <= 0:
            return
        dx, dy = direction_x / length, direction_y / length
        ox, oy = origin_x, origin_y
        remaining = maximum
        last_mirror: str | None = None

        for _ in range(self.max_bounces + 1):
            nearest: tuple[float, str, str] | None = None
            for mirror_id, (mx, my, _normals) in self._MIRRORS.items():
                if mirror_id == last_mirror:
                    continue
                distance = _ray_circle_distance(ox, oy, dx, dy, mx, my, 26.0, remaining)
                if distance is not None and (nearest is None or distance < nearest[0]):
                    nearest = (distance, "mirror", mirror_id)

            for receiver_id, (rx, ry, radius) in self._RECEIVERS.items():
                if self.states[receiver_id]:
                    continue
                distance = _ray_circle_distance(ox, oy, dx, dy, rx, ry, radius, remaining)
                if distance is not None and (nearest is None or distance < nearest[0]):
                    nearest = (distance, "receiver", receiver_id)

            shield_y = 320.0
            obstacle_distance = _ray_rect_distance(
                ox, oy, dx, dy,
                (self.shield_x, shield_y, 64.0, 48.0),
                remaining,
            )
            if obstacle_distance is not None and (
                nearest is None or obstacle_distance < nearest[0]
            ):
                nearest = (obstacle_distance, "obstacle", "sentinel-shield")

            travel = nearest[0] if nearest else remaining
            end_x, end_y = ox + dx * travel, oy + dy * travel
            self.beam_segments.append({
                "source": source_id,
                "from": (ox, oy),
                "to": (end_x, end_y),
                "colour": colour,
                "harmful": harmful,
                "width": width,
                "hit_type": nearest[1] if nearest else "range",
                "hit_id": nearest[2] if nearest else None,
            })
            remaining -= travel

            if nearest is None or nearest[1] in ("obstacle", "receiver"):
                if nearest and nearest[1] == "receiver":
                    self.states[nearest[2]] = True
                break

            mirror_id = nearest[2]
            _mx, _my, normals = self._MIRRORS[mirror_id]
            normal = normals[int(self.states[mirror_id]) % len(normals)]
            nx, ny = normal
            normal_length = math.hypot(nx, ny) or 1.0
            nx, ny = nx / normal_length, ny / normal_length
            dot = dx * nx + dy * ny
            dx, dy = dx - 2 * dot * nx, dy - 2 * dot * ny
            direction_length = math.hypot(dx, dy) or 1.0
            dx, dy = dx / direction_length, dy / direction_length
            ox, oy = end_x + dx * 0.05, end_y + dy * 0.05
            remaining = max(0.0, remaining - 0.05)
            last_mirror = mirror_id

    def update(self, delta_time: float) -> None:
        del delta_time
        # Receiver state is derived from the beam graph; it is never latched.
        for receiver_id in self._RECEIVERS:
            self.states[receiver_id] = False
        self.beam_segments = []
        for source in self._SOURCES:
            source_id, x, y, dx, dy, distance, colour, harmful, width = source
            self._trace_source(
                source_id=source_id,
                origin_x=x,
                origin_y=y,
                direction_x=dx,
                direction_y=dy,
                maximum=distance,
                colour=colour,
                harmful=harmful,
                width=width,
            )


# Sunken Ruins — Dive 2 (Flooded Archives)
SUNKEN_RUINS_LEVEL_FIVE_REQUIRED = (
    ("reservoir-gate", True),
    ("west-current-gate", True),
    ("archive-polarity-control", 2),
    ("archive-iron-relic", 1),
    ("archive-magnetic-cradle", True),
    ("east-waterwheel-gate", True),
    ("archive-weight", 2),
    ("archive-cradle", True),
)

class LevelFivePuzzle:
    """Port the flooded archive's sluice, magnetic relic and stone-weight route.

    Movable objects advance through the source-authored stops when interacted
    with. The source water-current gates and the three-position magnetic
    polarity control determine when the relic and archive weight can be moved.
    """

    interaction_radius = 112.0
    relic_stops = (3000.0, 2600.0)
    weight_stops = (3860.0, 4050.0, 4250.0)

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "reservoir-gate": False,
            "west-current-gate": False,
            "east-waterwheel-gate": False,
            "archive-weight": 0,
            "archive-cradle": False,
            "archive-polarity-control": 0,
            "archive-iron-relic": 0,
            "archive-magnetic-cradle": False,
        }
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""

    @property
    def relic_x(self) -> float:
        return self.relic_stops[int(self.states["archive-iron-relic"])]

    @property
    def weight_x(self) -> float:
        return self.weight_stops[int(self.states["archive-weight"])]

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        # Put each pressure cradle before its object so the object is drawn on top.
        return (
            PuzzleDevice("reservoir-gate", 720, 340, "Lower reservoir sluice"),
            PuzzleDevice("west-current-gate", 1900, 340, "Open the west current valve"),
            PuzzleDevice("archive-magnetic-cradle", 2600, 350, "Archive magnetic cradle"),
            PuzzleDevice("archive-iron-relic", self.relic_x, 350, "Guide the iron relic against the current"),
            PuzzleDevice("archive-polarity-control", 3250, 220, "Switch the archive magnetic polarity"),
            PuzzleDevice("east-waterwheel-gate", 3050, 340, "Open the east waterwheel sluice"),
            PuzzleDevice("archive-cradle", 4250, 350, "Archive pressure cradle"),
            PuzzleDevice("archive-weight", self.weight_x, 350, "Push the stone weight into the east current"),
        )

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in SUNKEN_RUINS_LEVEL_FIVE_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        complete = sum(
            self.states[key] == expected
            for key, expected in SUNKEN_RUINS_LEVEL_FIVE_REQUIRED
        )
        return complete, len(SUNKEN_RUINS_LEVEL_FIVE_REQUIRED)

    def update(self, delta_time: float) -> None:
        del delta_time

    def _is_interactive(self, device: PuzzleDevice) -> bool:
        if device.id == "archive-magnetic-cradle" or device.id == "archive-cradle":
            return False
        if device.id == "archive-iron-relic":
            return self.states[device.id] != 1
        if device.id == "archive-weight":
            return self.states[device.id] != 2
        if device.id in ("reservoir-gate", "west-current-gate", "east-waterwheel-gate"):
            return not bool(self.states[device.id])
        if device.id == "archive-polarity-control":
            return self.states[device.id] != 2
        return False

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best: PuzzleDevice | None = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if not self._is_interactive(device):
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
            self.last_hint = "Swim closer to a sluice, magnetic control or movable archive weight."
            return self.last_hint

        key = device.id
        if key in ("reservoir-gate", "west-current-gate"):
            self.states[key] = True
            self.last_hint = (
                "The reservoir sluice is open. A westbound current now crosses the gallery."
                if key == "reservoir-gate"
                else "The west current valve is open. The magnetic field can now reach the iron relic."
            )
        elif key == "archive-polarity-control":
            self.states[key] = (int(self.states[key]) + 1) % 3
            polarity = int(self.states[key])
            label = ("neutral", "attract", "repel")[polarity]
            self.last_hint = f"Archive magnetic polarity set to {label} ({polarity}/2)."
        elif key == "archive-iron-relic":
            if not self.states["west-current-gate"]:
                self.last_hint = "Open the west current valve before using the magnetic field."
                return self.last_hint
            if self.states["archive-polarity-control"] != 2:
                self.last_hint = "Set the archive magnetic control to repel before guiding the relic."
                return self.last_hint
            self.states[key] = 1
            self.states["archive-magnetic-cradle"] = True
            self.last_hint = "The iron relic reaches the archive magnetic cradle."
        elif key == "east-waterwheel-gate":
            if not self.states["archive-magnetic-cradle"]:
                self.last_hint = "Seat the iron relic in its magnetic cradle before opening the waterwheel sluice."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "The east waterwheel sluice opens. Its current drives the archive weight."
        elif key == "archive-weight":
            if not self.states["east-waterwheel-gate"]:
                self.last_hint = "Open the east waterwheel sluice before moving the stone weight."
                return self.last_hint
            self.states[key] = min(2, int(self.states[key]) + 1)
            if self.states[key] == 2:
                self.states["archive-cradle"] = True
                self.last_hint = "The stone weight is seated in the archive pressure cradle."
            else:
                self.last_hint = "The stone weight moves to the next current stop (1/2)."

        return self.last_hint

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        cx, cy = player.center_x, player.center_y
        currents = (
            (self.states["reservoir-gate"], 1050, 285, 760, 170, 115.0),
            (self.states["west-current-gate"], 1950, 285, 760, 170, -130.0),
            (self.states["east-waterwheel-gate"], 2850, 285, 720, 170, 145.0),
            (self.states["east-waterwheel-gate"], 4000, 280, 280, 175, 130.0),
        )
        for active, x, y, width, height, vx in currents:
            if active and x <= cx <= x + width and y <= cy <= y + height:
                player.current_flow_x = vx
                return


