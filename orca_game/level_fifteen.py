"""Aurora Vault puzzle and Ice Leviathan encounter for campaign level 15.

Authored beacons, dependencies, optical route, frost exposure and boss-station
timing are transcribed from src/worlds/puzzle-data.js (level 15).


Requirements: OG-L15-001, OG-L15-002.
"""
from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice

LEVEL_FIFTEEN_SEQUENCE = ("low-beacon", "vault-beacon", "crown-beacon")
LEVEL_FIFTEEN_REQUIRED = (
    ("low-beacon", True),
    ("vault-beacon", True),
    ("hidden-archive-receiver", True),
    ("crown-beacon", True),
    ("prism-wheel", 2),
    ("aurora-prism", True),
    ("aurora-ice-prism", True),
)

class LevelFifteenPuzzle:
    """Restore the three aurora beacons, route split light and expose the Leviathan."""

    interaction_radius = 112.0
    sonar_range = 900.0
    boss_weakness_window_seconds = 1.9
    boss_station_position = (4480.0, 330.0)
    boss_station_radius = 132.0
    frost_bounds = (2760.0, 250.0, 520.0, 205.0)
    frost_max_exposure_seconds = 9.0
    frost_recovery_seconds = 5.0
    frost_damage_interval_seconds = 2.5
    frost_temperature = -42.0
    frost_control_activate_at = -30.0
    frost_control_release_at = -20.0
    boss_station_cooldown_seconds = 3.2
    boss_station_min_safe_seconds = 0.5

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "low-beacon": False,
            "vault-beacon": False,
            "hidden-archive-receiver": False,
            "crown-beacon": False,
            "prism-wheel": 0,
            "aurora-prism": False,
            "aurora-ice-prism": False,
            "vault-frost-relay": False,
        }
        self.devices = (
            PuzzleDevice("low-beacon", 760, 335, "Low aurora beacon"),
            PuzzleDevice("vault-beacon", 2240, 335, "Vault aurora beacon"),
            PuzzleDevice("hidden-archive-receiver", 4250, 330, "Hidden archive receiver", hidden=True),
            PuzzleDevice("crown-beacon", 3730, 335, "Crown aurora beacon"),
            PuzzleDevice("prism-wheel", 4050, 330, "Align the prism wheel"),
            PuzzleDevice("aurora-prism", 4600, 250, "Cyan aurora prism"),
            PuzzleDevice("aurora-ice-prism", 4600, 410, "Amber aurora prism"),
            PuzzleDevice("vault-frost-relay", 3000, 335, "Vault frost relay"),
        )
        self.revealed: set[str] = set()
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.sequence_progress = 0
        self.beam_segments: list[dict[str, object]] = []
        self.boss_window_seconds = 0.0
        self.frost_exposure_seconds = 0.0
        self.frost_recovery_remaining = 0.0
        self.frost_damage_cooldown = 0.0
        self.frost_damage_due = False
        self.frost_exposure_by_player = [0.0, 0.0]
        self.frost_recovery_by_player = [0.0, 0.0]
        self.frost_damage_cooldown_by_player = [0.0, 0.0]
        self.boss_station_safe_seconds = 0.0
        self.boss_station_safe_seconds_by_player = [0.0, 0.0]
        self.frost_control_active = False
        self.boss_station_cooldown = 0.0
        self._refresh_light_network()

    @staticmethod
    def _matches_state(actual: object, expected: bool | int) -> bool:
        """Keep boolean device states distinct from integer prism orientations."""
        return type(actual) is type(expected) and actual == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_FIFTEEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._matches_state(self.states[key], expected)
                for key, expected in LEVEL_FIFTEEN_REQUIRED
            ),
            len(LEVEL_FIFTEEN_REQUIRED),
        )

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in ("aurora-prism", "aurora-ice-prism"):
                continue
            if device.id == "vault-frost-relay" and self._matches_state(self.states[device.id], True):
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            if device.id == "hidden-archive-receiver" and self._matches_state(self.states[device.id], True):
                continue
            if device.id in LEVEL_FIFTEEN_SEQUENCE and self._matches_state(self.states[device.id], True):
                continue
            if device.id == "prism-wheel" and self._matches_state(self.states[device.id], 2):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Restore the three aurora beacons in order, focus the prism wheel, then use sonar to find the hidden archive receiver."
            return self.last_hint
        key = device.id
        if key in LEVEL_FIFTEEN_SEQUENCE:
            expected = LEVEL_FIFTEEN_SEQUENCE[self.sequence_progress] if self.sequence_progress < len(LEVEL_FIFTEEN_SEQUENCE) else None
            if key != expected:
                self.last_hint = {
                    "low-beacon": "Begin with the low aurora beacon.",
                    "vault-beacon": "Activate the low aurora beacon before the vault beacon.",
                    "crown-beacon": "Activate the vault aurora beacon before the crown beacon.",
                }[key]
                return self.last_hint
            self.states[key] = True
            self.sequence_progress += 1
            self.last_hint = f"{device.label} restored in the aurora sequence."
        elif key == "prism-wheel":
            if not self._matches_state(self.states["crown-beacon"], True):
                self.last_hint = "Restore all three aurora beacons before turning the prism wheel."
                return self.last_hint
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "The prism wheel focuses the aurora route." if self._matches_state(self.states[key], 2) else f"Prism wheel orientation {self.states[key]}; align it to 2."
        elif key == "vault-frost-relay":
            self.states[key] = True
            self.frost_control_active = self.frost_temperature <= self.frost_control_activate_at
            self.last_hint = "VAULT FROST RELAY ENGAGED — thermal control online."
        elif key == "hidden-archive-receiver":
            if not (self._matches_state(self.states["aurora-prism"], True)
                    and self._matches_state(self.states["aurora-ice-prism"], True)):
                self.last_hint = "Focus the prism wheel and light both aurora prisms before activating the archive receiver."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "The hidden archive receiver awakens. The vault is restored."
        self._refresh_light_network()
        return self.last_hint

    def sonar(self, player: Player, player_index: int = 0) -> tuple[str, ...]:
        if type(player_index) is not int or player_index not in (0, 1):
            raise ValueError("player_index must identify Player 1 or Player 2.")
        distance = math.hypot(player.center_x - 4250.0, player.center_y - 330.0)
        station_distance = math.hypot(
            player.center_x - self.boss_station_position[0],
            player.center_y - self.boss_station_position[1],
        )
        if distance <= self.sonar_range and not self._matches_state(self.states["hidden-archive-receiver"], True):
            self.revealed.add("hidden-archive-receiver")
            self.last_hint = "SONAR REVEAL — Hidden aurora archive receiver detected."
        elif self.completed and station_distance <= self.boss_station_radius:
            if self.boss_station_cooldown > 0:
                self.last_hint = "AURORA CORE STATION RECHARGING — hold in the recovery state."
            elif self.boss_station_safe_seconds_by_player[player_index] < self.boss_station_min_safe_seconds:
                self.last_hint = "AURORA CORE STATION UNSTABLE — recover from frost exposure before exposing the heart."
            else:
                self.boss_window_seconds = self.boss_weakness_window_seconds
                self.boss_station_cooldown = self.boss_station_cooldown_seconds
                self.boss_station_safe_seconds_by_player[player_index] = 0.0
                if player_index == 0:
                    self.boss_station_safe_seconds = 0.0
                self.last_hint = "ICE LEVIATHAN HEART EXPOSED — FIRE!"
        else:
            self.last_hint = "Sonar traces the aurora vault. Approach the Ice Leviathan core station in a stable recovery state to expose its heart."
        return tuple(self.revealed)

    @staticmethod
    def _segment(start: tuple[float, float], end: tuple[float, float], colour: str, source: str, width: float = 6.0) -> dict[str, object]:
        return {"from": start, "to": end, "colour": colour, "width": width, "harmful": False, "source": source}

    def _refresh_light_network(self) -> None:
        aligned = self._matches_state(self.states["prism-wheel"], 2)
        self.states["aurora-prism"] = aligned
        self.states["aurora-ice-prism"] = aligned
        self.beam_segments = [
            self._segment((3400.0, 205.0), (4050.0, 330.0), "#e8fbff", "vault lantern", 7)
        ]
        if self.states["prism-wheel"] == 2:
            self.beam_segments.extend((
                self._segment((4050.0, 330.0), (4300.0, 330.0), "#d8f6ff", "aurora prism wheel", 7),
                self._segment((4300.0, 330.0), (4600.0, 250.0), "#62e7ff", "cyan aurora refraction", 5),
                self._segment((4300.0, 330.0), (4600.0, 410.0), "#ffb45e", "amber aurora refraction", 5),
            ))

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def update_environment(
        self, player: Player | tuple[Player, ...], delta_time: float,
    ) -> bool | tuple[Player, ...]:
        """Advance independent frost exposure and safe recovery for each diver."""
        actors = player if isinstance(player, (tuple, list)) else (player,)
        dt = max(0.0, float(delta_time))
        x, y, width, height = self.frost_bounds
        if self._matches_state(self.states["vault-frost-relay"], True):
            if not self.frost_control_active and self.frost_temperature <= self.frost_control_activate_at:
                self.frost_control_active = True
            elif self.frost_control_active and self.frost_temperature >= self.frost_control_release_at:
                self.frost_control_active = False

        damage_actors = []
        for player_index in range(2):
            actor = actors[player_index] if player_index < len(actors) else None
            if actor is None:
                continue
            inside = (
                self._matches_state(self.states["vault-beacon"], True)
                and actor.x < x + width and actor.x + actor.width > x
                and actor.y < y + height and actor.y + actor.height > y
            )
            self.frost_damage_cooldown_by_player[player_index] = max(
                0.0, self.frost_damage_cooldown_by_player[player_index] - dt
            )
            if inside:
                self.frost_exposure_by_player[player_index] = min(
                    self.frost_max_exposure_seconds,
                    round(self.frost_exposure_by_player[player_index] + dt, 10),
                )
                self.frost_recovery_by_player[player_index] = self.frost_recovery_seconds
                if (self.frost_exposure_by_player[player_index] >= self.frost_max_exposure_seconds
                        and self.frost_damage_cooldown_by_player[player_index] <= 0):
                    damage_actors.append(actor)
                    self.frost_damage_cooldown_by_player[player_index] = self.frost_damage_interval_seconds
                self.boss_station_safe_seconds_by_player[player_index] = 0.0
            else:
                self.frost_recovery_by_player[player_index] = max(
                    0.0, self.frost_recovery_by_player[player_index] - dt
                )
                recovery_rate = self.frost_max_exposure_seconds / self.frost_recovery_seconds
                self.frost_exposure_by_player[player_index] = max(
                    0.0, round(self.frost_exposure_by_player[player_index] - recovery_rate * dt, 10)
                )
                recovering = (
                    self.frost_exposure_by_player[player_index] > 0.0
                    or self.frost_recovery_by_player[player_index] > 0.0
                )
                if recovering:
                    self.boss_station_safe_seconds_by_player[player_index] = 0.0
                else:
                    self.boss_station_safe_seconds_by_player[player_index] += dt

        # Preserve the Player 1 scalar attributes consumed by existing HUD/tests.
        self.frost_exposure_seconds = self.frost_exposure_by_player[0]
        self.frost_recovery_remaining = self.frost_recovery_by_player[0]
        self.frost_damage_cooldown = self.frost_damage_cooldown_by_player[0]
        self.frost_damage_due = bool(actors and actors[0] in damage_actors)
        self.boss_station_safe_seconds = self.boss_station_safe_seconds_by_player[0]
        if len(actors) <= 1:
            return self.frost_damage_due
        return tuple(damage_actors)

    def update(self, delta_time: float) -> None:
        dt = max(0.0, delta_time)
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - dt)
        self.boss_station_cooldown = max(0.0, self.boss_station_cooldown - dt)
        self._refresh_light_network()
