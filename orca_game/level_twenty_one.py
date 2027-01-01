"""Nordic Realms — Ragnarok Sanctum (Level 21).

Ports the ordered fjord runes, sanctum gravity field, World Root cradle,
aurora receiver, prism route and Frost Jötunn weakness station.


Requirements: OG-L21-001, OG-L21-002, OG-L21-003.
"""
from __future__ import annotations

import math

from .models import Player
from .puzzle import PuzzleDevice


LEVEL_TWENTY_ONE_REQUIRED = (
    ("fjord-rune-a", True),
    ("fjord-rune-b", True),
    ("fjord-rune-c", True),
    ("root-valve", True),
    ("ragnarok-gravity-anchor", 1),
    ("root-anchor", 1),
    ("root-cradle", True),
    ("hidden-aurora-receiver", True),
    ("sanctum-wheel", 2),
    ("sanctum-prism", True),
)

ROOT_ANCHOR_START = (3000.0, 345.0)
ROOT_ANCHOR_TARGET_X = 3400.0
ROOT_CURRENT = (2940.0, 280.0, 500.0, 180.0, 105.0)
PLAYER_GRAVITY_FIELD = (3150.0, 345.0, 520.0, 160.0)
ROOT_GRAVITY_FIELD = (3400.0, 345.0, 520.0, 220.0)
ROOT_ANCHOR_SPEED = 220.0
BOSS_STATION = (4580.0, 330.0, 132.0)
BOSS_WEAKNESS_WINDOW_MS = 1600.0
BOSS_WEAKNESS_COOLDOWN_MS = 2900.0


def _same_typed_state(actual: object, expected: object) -> bool:
    """Compare authored state by exact type and value."""
    return type(actual) is type(expected) and actual == expected


class LevelTwentyOnePuzzle:
    """Deterministic implementation of the authored Ragnarok Sanctum puzzle."""

    interaction_radius = 112.0
    sonar_range = 900.0
    resume_state_fields = (
        "beam_segments", "boss_window_ms", "boss_cooldown_ms", "duet_ready",
    )

    def __init__(self) -> None:
        self.devices = (
            PuzzleDevice("fjord-rune-a", 700, 335, "First fjord rune"),
            PuzzleDevice("fjord-rune-b", 1500, 335, "Second fjord rune"),
            PuzzleDevice("fjord-rune-c", 2500, 335, "Hidden sky rune", hidden=True),
            PuzzleDevice("ragnarok-gravity-anchor", 2750, 330, "Sanctum gravity rune"),
            PuzzleDevice("root-valve", 2850, 340, "World Root current valve"),
            PuzzleDevice("root-anchor", 3000, 345, "World Root anchor"),
            PuzzleDevice("root-cradle", 3400, 345, "Sanctum root cradle"),
            PuzzleDevice("hidden-aurora-receiver", 3650, 330, "Hidden aurora seal", hidden=True),
            PuzzleDevice("sanctum-wheel", 4250, 330, "Ragnarok wheel"),
            PuzzleDevice("sanctum-prism", 4650, 330, "Sanctum prism"),
            PuzzleDevice("sanctum-dawn-role", 3750, 330, "Hold the dawn rune"),
            PuzzleDevice("sanctum-dusk-role", 4000, 330, "Hold the dusk rune"),
            PuzzleDevice("sanctum-solo-switch", 3875, 245, "Use the solo sanctum release"),
            PuzzleDevice("sanctum-duet-cache", 4160, 245, "Sanctum duet cache", hidden=True),
        )
        self.states: dict[str, bool | int] = {
            device.id: False for device in self.devices
        }
        self.states["ragnarok-gravity-anchor"] = 0
        self.states["sanctum-wheel"] = 0
        self.states["root-anchor"] = 0
        self._active_player_count: int | None = None
        self.root_anchor_x = ROOT_ANCHOR_START[0]
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.last_interaction_id: str | None = None
        self.revealed: set[str] = set()
        self.beam_segments: list[dict[str, object]] = []
        self.boss_window_ms = 0.0
        self.boss_cooldown_ms = 0.0
        self.duet_ready = False
        self._refresh_derived()

    @property
    def solo_release_used(self) -> bool:
        """Persistent fallback-switch state; the group only consumes it in solo mode."""
        return _same_typed_state(self.states["sanctum-solo-switch"], True)

    @property
    def completed(self) -> bool:
        return all(
            _same_typed_state(self.states[key], value)
            for key, value in LEVEL_TWENTY_ONE_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        solved = sum(
            _same_typed_state(self.states[key], value)
            for key, value in LEVEL_TWENTY_ONE_REQUIRED
        )
        return solved, len(LEVEL_TWENTY_ONE_REQUIRED)

    @property
    def root_anchor_position(self) -> tuple[float, float]:
        return self.root_anchor_x, ROOT_ANCHOR_START[1]

    def _position(self, device: PuzzleDevice) -> tuple[float, float]:
        if device.id == "root-anchor":
            return self.root_anchor_position
        return device.x, device.y

    def nearest(self, player: Player) -> PuzzleDevice | None:
        excluded = {
            "root-anchor", "root-cradle", "sanctum-prism",
            "sanctum-dawn-role", "sanctum-dusk-role", "sanctum-duet-cache",
        }
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            if device.id in excluded:
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            x, y = self._position(device)
            distance = math.hypot(player.center_x - x, player.center_y - y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        self.last_interaction_id = None
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a sanctum device."
            return self.last_hint

        key = device.id
        if key == "fjord-rune-a":
            self.states[key] = True
            self.last_hint = "First fjord rune restored."
        elif key == "fjord-rune-b":
            if not _same_typed_state(self.states["fjord-rune-a"], True):
                self.last_hint = "Activate the first fjord rune before the second."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "Second fjord rune restored. Sonar can reveal the sky rune."
        elif key == "fjord-rune-c":
            if not _same_typed_state(self.states["fjord-rune-b"], True):
                self.last_hint = "Activate the second fjord rune before the hidden sky rune."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "The three fjord runes are restored."
        elif key == "ragnarok-gravity-anchor":
            current = self.states[key]
            if type(current) is not int or current not in range(3):
                current = 0
            self.states[key] = (current + 1) % 3
            mode = ("dormant", "attract", "repel")[self.states[key]]
            self.last_hint = f"Sanctum gravity anchor: {mode}."
        elif key == "root-valve":
            if not _same_typed_state(self.states["fjord-rune-c"], True):
                self.last_hint = "Restore all three fjord runes before opening the World Root current."
                return self.last_hint
            self.states[key] = not _same_typed_state(self.states[key], True)
            self.last_hint = (
                "World Root current opened."
                if _same_typed_state(self.states[key], True)
                else "World Root current closed."
            )
        elif key == "hidden-aurora-receiver":
            if not (
                _same_typed_state(self.states["root-cradle"], True)
                and _same_typed_state(self.states["sanctum-prism"], True)
            ):
                self.last_hint = "Seat the World Root and illuminate the sanctum prism first."
                return self.last_hint
            self.states[key] = True
            self.last_hint = "Hidden aurora seal awakened."
        elif key == "sanctum-wheel":
            if not _same_typed_state(self.states["root-cradle"], True):
                self.last_hint = "Seat the World Root in its cradle before aligning the Ragnarok wheel."
                return self.last_hint
            current = self.states[key]
            if type(current) is not int or current not in range(4):
                current = 0
            self.states[key] = (current + 1) % 4
            self.last_hint = f"Ragnarok wheel rotated to orientation {self.states[key]}."
        elif key == "sanctum-solo-switch":
            self.states[key] = True
            if self._active_player_count == 1:
                self.states["sanctum-duet-cache"] = True
                self.revealed.add("sanctum-duet-cache")
                self.last_hint = "Solo release engaged. The optional sanctum cache opens."
            else:
                self.last_hint = "Solo release stored. It will work if only one diver remains."
        elif key == "sanctum-duet-cache":
            self.last_hint = "The cache responds automatically while both assigned runes are held."
        self._refresh_derived()
        return self.last_hint

    def sonar(self, player: Player, *, boss_active: bool = False) -> set[str]:
        found: set[str] = set()
        if _same_typed_state(self.states["fjord-rune-b"], True) and math.hypot(
            player.center_x - 2500.0, player.center_y - 335.0
        ) <= self.sonar_range:
            found.add("fjord-rune-c")
        if math.hypot(player.center_x - 3650.0, player.center_y - 330.0) <= self.sonar_range:
            found.add("hidden-aurora-receiver")
        self.revealed.update(found)

        sx, sy, radius = BOSS_STATION
        if boss_active is True and math.hypot(player.center_x - sx, player.center_y - sy) <= radius:
            if self.boss_cooldown_ms <= 0:
                self.boss_window_ms = BOSS_WEAKNESS_WINDOW_MS
                self.boss_cooldown_ms = BOSS_WEAKNESS_COOLDOWN_MS
                self.last_hint = "FROST JÖTUNN RUNE HEART EXPOSED — fire now."
            else:
                self.last_hint = "The rune station is recharging."
        elif found:
            self.last_hint = "Sonar reveals the hidden sanctum runes and aurora seal."
        else:
            self.last_hint = "Sonar returns a deep resonance from the sanctum."
        return found

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_ms > 0.0

    def _refresh_derived(self) -> None:
        self.states["root-anchor"] = int(self.root_anchor_x >= ROOT_ANCHOR_TARGET_X - 1)
        self.states["root-cradle"] = _same_typed_state(self.states["root-anchor"], 1)
        mirror_aligned = (
            _same_typed_state(self.states["sanctum-wheel"], 2)
            and _same_typed_state(self.states["root-cradle"], True)
        )
        self.states["sanctum-prism"] = mirror_aligned
        self.beam_segments = []
        if mirror_aligned:
            self.beam_segments = [
                {
                    "from": (2500.0, 205.0), "to": (4250.0, 330.0),
                    "width": 5, "harmful": False, "source": "Sanctum aurora lantern",
                    "colour": "#a7eaff",
                },
                {
                    "from": (4250.0, 330.0), "to": (4650.0, 330.0),
                    "width": 5, "harmful": False, "source": "Ragnarok wheel",
                    "colour": "#d9c7ff",
                },
            ]

    def update(
        self, delta_time: float, player: Player | None = None,
        partner: Player | None = None,
    ) -> None:
        dt = (
            max(0.0, min(float(delta_time), 0.1))
            if isinstance(delta_time, (int, float)) and math.isfinite(delta_time)
            else 0.0
        )
        dt_ms = dt * 1000.0
        window_remaining_ms = self.boss_window_ms - dt_ms
        cooldown_remaining_ms = self.boss_cooldown_ms - dt_ms
        self.boss_window_ms = 0.0 if window_remaining_ms <= 1e-6 else window_remaining_ms
        self.boss_cooldown_ms = 0.0 if cooldown_remaining_ms <= 1e-6 else cooldown_remaining_ms

        # Role occupancy is live state: slot 0 owns dawn and slot 1 owns dusk.
        # The fallback only powers the output when fewer than two player slots
        # are active, matching the source cooperative-group runtime.
        self._active_player_count = int(player is not None) + int(partner is not None)
        dawn_x, dawn_y = 3750.0, 330.0
        dusk_x, dusk_y = 4000.0, 330.0
        self.states["sanctum-dawn-role"] = bool(
            player is not None
            and abs(player.center_x - dawn_x) <= 55.0
            and abs(player.center_y - dawn_y) <= 27.0
        )
        self.states["sanctum-dusk-role"] = bool(
            partner is not None
            and abs(partner.center_x - dusk_x) <= 55.0
            and abs(partner.center_y - dusk_y) <= 27.0
        )
        was_ready = self.duet_ready
        was_active = _same_typed_state(self.states["sanctum-duet-cache"], True)
        self.duet_ready = (
            self._active_player_count >= 2
            and _same_typed_state(self.states["sanctum-dawn-role"], True)
            and _same_typed_state(self.states["sanctum-dusk-role"], True)
        )
        solo_mode = self._active_player_count < 2
        # The solo release is a fallback, not an alternate way to trigger
        # the two-player cache. A co-op pair may be duet-ready without the
        # solo-only cache becoming active.
        output_active = solo_mode and _same_typed_state(
            self.states["sanctum-solo-switch"], True
        )
        self.states["sanctum-duet-cache"] = output_active
        if output_active:
            self.revealed.add("sanctum-duet-cache")
        else:
            self.revealed.discard("sanctum-duet-cache")
        if output_active and not was_active:
            mode = "solo release" if solo_mode else "dawn and dusk"
            self.last_hint = f"{mode.title()} opens the optional sanctum cache!"
        elif was_active and not output_active:
            self.last_hint = "The sanctum cache's release condition is no longer active."
        elif self.duet_ready and not was_ready:
            self.last_hint = "Dawn and dusk resonate together. The sanctum duet is active."
        self._refresh_derived()

    def reset_transient_occupancy(self) -> None:
        """Clear live player-role occupancy after loading a resume snapshot."""
        self._active_player_count = None
        self.states["sanctum-dawn-role"] = False
        self.states["sanctum-dusk-role"] = False
        self.duet_ready = False
        self.states["sanctum-duet-cache"] = False
        self.boss_window_ms = 0.0
        self.boss_cooldown_ms = 0.0
        self.revealed.discard("sanctum-duet-cache")
        self._refresh_derived()

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        if not _same_typed_state(self.states["root-valve"], True):
            return
        x, y, width, height, vx = ROOT_CURRENT
        if x <= player.center_x <= x + width and y <= player.center_y <= y + height:
            player.current_flow_x = vx

    def update_environment(self, player: Player | tuple[Player, ...], delta_time: float) -> None:
        if not _same_typed_state(self.states["root-valve"], True):
            return
        actors = player if isinstance(player, (tuple, list)) else (player,)
        dt = (
            max(0.0, min(float(delta_time), 0.1))
            if isinstance(delta_time, (int, float)) and math.isfinite(delta_time)
            else 0.0
        )
        # The movable World Root is shared puzzle state and advances once.
        if _same_typed_state(self.states["ragnarok-gravity-anchor"], 1):
            self.root_anchor_x = min(
                ROOT_ANCHOR_TARGET_X,
                self.root_anchor_x + ROOT_ANCHOR_SPEED * dt,
            )
        x, y, radius, strength = PLAYER_GRAVITY_FIELD
        polarity = self.states["ragnarok-gravity-anchor"]
        if type(polarity) is not int or polarity not in (1, 2):
            polarity = 0
        for actor in actors:
            distance = math.hypot(actor.center_x - x, actor.center_y - y)
            if distance < radius and distance > 1:
                force = strength * (1.0 - distance / radius) * (1 if polarity == 1 else -1 if polarity == 2 else 0)
                actor.vx = max(-300.0, min(300.0, actor.vx + ((x - actor.center_x) / distance) * force * dt))
                actor.vy = max(-260.0, min(260.0, actor.vy + ((y - actor.center_y) / distance) * force * dt))
        self._refresh_derived()
