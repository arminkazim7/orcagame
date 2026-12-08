"""Level 7 Echo Caverns puzzle and optional acoustic-memory secret."""

from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_SEVEN_REQUIRED = (
    ("mouth-beacon", True),
    ("gallery-beacon", True),
    ("vault-beacon", True),
    ("resonant-crystal", 1),
)

ECHO_SURFACES = (
    ("cavern-stone-return", 900.0, 255.0, 90.0, 150.0, "stone"),
    ("resonance-hollow-return", 1120.0, 250.0, 120.0, 160.0, "hollow"),
    ("sound-absorbing-wall", 1940.0, 270.0, 70.0, 140.0, "absorbing"),
    ("memory-west-stone", 2110.0, 245.0, 100.0, 150.0, "stone"),
    ("memory-east-hollow", 2520.0, 245.0, 120.0, 150.0, "hollow"),
)


class LevelSevenPuzzle:
    """Three-beacon campaign objective plus a transient optional memory chamber.

    Recordings are deliberately transient and are not part of save state.
    """

    interaction_radius = 112.0
    sonar_range = 760.0
    chamber_bounds = (2050.0, 200.0, 660.0, 230.0)
    console = (2380.0, 370.0, 120.0)
    max_pulses = 4
    max_echoes_per_pulse = 12
    replay_interval = 0.65
    reveal_duration = 9.0
    min_origin_separation = 220.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "mouth-beacon": False,
            "gallery-beacon": False,
            "vault-beacon": False,
            "memory-cache": False,
            "resonant-crystal": 0,
        }
        self.devices = (
            PuzzleDevice("mouth-beacon", 760, 340, "Mouth echo receiver", hidden=True),
            PuzzleDevice("gallery-beacon", 2220, 335, "Resonance gallery receiver", hidden=True),
            PuzzleDevice("vault-beacon", 3820, 330, "Beacon vault receiver", hidden=True),
            PuzzleDevice("memory-cache", 2600, 360, "Open the forgotten echo cache", hidden=True),
            PuzzleDevice("resonant-crystal", 1700, 445, "Move the resonant crystal into the relay notch"),
        )
        self.revealed: set[str] = set()
        self.recordings: list[dict[str, object]] = []
        self.playback: list[dict[str, object]] = []
        self.playback_elapsed = 0.0
        self.playback_index = 0
        self.playback_wave: tuple[float, float, float] | None = None
        self.cache_reveal_remaining = 0.0
        self.last_hint = ""
        self.nearby: PuzzleDevice | None = None
        self.last_replayed: dict[str, object] | None = None

    @property
    def completed(self) -> bool:
        return all(self.states[key] == expected for key, expected in LEVEL_SEVEN_REQUIRED)

    @property
    def progress(self) -> tuple[int, int]:
        return sum(self.states[key] == expected for key, expected in LEVEL_SEVEN_REQUIRED), len(LEVEL_SEVEN_REQUIRED)

    @property
    def recording_count(self) -> int:
        return len(self.recordings)

    @property
    def playback_active(self) -> bool:
        return bool(self.playback)

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def update(self, delta_time: float) -> None:
        dt = max(0.0, float(delta_time))
        self.cache_reveal_remaining = max(0.0, self.cache_reveal_remaining - dt)
        if self.cache_reveal_remaining == 0.0 and not self.states["memory-cache"]:
            self.revealed.discard("memory-cache")

        if not self.playback:
            self.playback_wave = None
            return
        self.playback_elapsed += dt
        # A while loop preserves deterministic ordering when a frame is delayed.
        while self.playback and self.playback_elapsed >= self.replay_interval:
            self.playback_elapsed -= self.replay_interval
            pulse = self.playback.pop(0)
            self.playback_index += 1
            self.last_replayed = pulse
            ox, oy = pulse["origin"]  # type: ignore[misc]
            self.playback_wave = (float(ox), float(oy), 0.0)
        if not self.playback:
            self.playback_wave = None
            self._evaluate_memory_solution()
            self.last_hint = (
                "The stone and hollow echoes align. A memory cache has appeared."
                if "memory-cache" in self.revealed
                else "The recorded echoes fade. Try two separated positions and capture both return types."
            )

    def sonar(self, player: Player) -> tuple[str, ...]:
        origin = (player.center_x, player.center_y)
        newly_revealed = []
        for device in self.devices:
            if not device.hidden or device.id == "memory-cache" or device.id in self.revealed:
                continue
            if math.hypot(origin[0] - device.x, origin[1] - device.y) <= self.sonar_range:
                self.revealed.add(device.id)
                newly_revealed.append(device.id)

        left, top, width, height = self.chamber_bounds
        if left <= origin[0] <= left + width and top <= origin[1] <= top + height:
            echoes = []
            for surface_id, x, y, w, h, material in ECHO_SURFACES:
                cx, cy = x + w / 2, y + h / 2
                distance = math.hypot(origin[0] - cx, origin[1] - cy)
                if distance <= self.sonar_range and len(echoes) < self.max_echoes_per_pulse:
                    echoes.append({"surface_id": surface_id, "material": material, "distance": distance})
            self.recordings.append({
                "origin": origin,
                "player_index": 0,
                "range": self.sonar_range,
                "echoes": tuple(echoes),
            })
            self.recordings = self.recordings[-self.max_pulses:]
            self.last_hint = f"Echo recorded ({len(self.recordings)}/{self.max_pulses}). Return to the console to replay."
        elif newly_revealed:
            self.last_hint = "Sonar reveals an echo beacon. Swim closer and interact."
        else:
            self.last_hint = "Sonar sweep complete. No new beacon or chamber recording."
        return tuple(newly_revealed)

    def nearest(self, player: Player) -> PuzzleDevice | None:
        candidates = []
        for device in self.devices:
            if self.states[device.id] is True:
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            if device.id == "resonant-crystal" and int(self.states[device.id]) >= 1:
                continue
            candidates.append(device)
        best = None
        best_distance = self.interaction_radius
        for device in candidates:
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        # The console is a separate interaction target; E toggles replay/cancel.
        distance_to_console = math.hypot(
            player.center_x - self.console[0], player.center_y - self.console[1]
        )
        if distance_to_console <= self.console[2]:
            if self.playback:
                self.playback.clear()
                self.playback_wave = None
                self.last_hint = "Acoustic memory playback cancelled. Recordings are preserved."
                return self.last_hint
            if not self.recordings:
                self.last_hint = "Record sonar pulses inside the marked chamber before replaying."
                return self.last_hint
            self.playback = list(self.recordings)
            self.playback_elapsed = 0.0
            self.playback_index = 0
            self.last_hint = f"Replaying {len(self.playback)} recorded sonar pulses."
            return self.last_hint

        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a revealed echo beacon or the resonant crystal."
            return self.last_hint
        key = device.id
        if key == "resonant-crystal":
            self.states[key] = 1
            # The crystal relay routes a return into the gallery receiver.
            self.states["gallery-beacon"] = True
            self.revealed.add("gallery-beacon")
            self.last_hint = "The resonant crystal locks into the relay notch. The gallery beacon answers."
        elif key == "memory-cache":
            self.states[key] = True
            self.last_hint = "Forgotten echo cache opened. Optional memory recovered."
        else:
            self.states[key] = True
            self.last_hint = f"{device.label} activated."
        return self.last_hint

    def _evaluate_memory_solution(self) -> bool:
        if self.states["memory-cache"]:
            return True
        if len(self.recordings) < 2:
            return False
        captured = {
            echo["surface_id"]
            for pulse in self.recordings
            for echo in pulse["echoes"]  # type: ignore[union-attr]
        }
        if not {"memory-west-stone", "memory-east-hollow"}.issubset(captured):
            return False
        origins = [pulse["origin"] for pulse in self.recordings]
        distinct = any(
            math.hypot(a[0] - b[0], a[1] - b[1]) >= self.min_origin_separation
            for index, a in enumerate(origins)
            for b in origins[index + 1:]
        )
        if not distinct:
            return False
        self.revealed.add("memory-cache")
        self.cache_reveal_remaining = self.reveal_duration
        return True
