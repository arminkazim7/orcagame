"""Hadal Depths Dive 3: authored Abyssal Engine puzzle and pressure survival.

Requirements: OG-L18-001, OG-L18-002.
"""
from __future__ import annotations

import math

from .models import Player
from .light_beams import trace_light_network
from .puzzle import PuzzleDevice
from .environment import (
    DirectionalPressureField, PressureDepthSystem as _PressureDepthSystem,
    PressureDome, PressureEmitter, PressureRelay, PressureNetwork,
    apply_pressure_fields,
)


PRESSURE_ZONE_BOUNDS = (0.0, 70.0, 4800.0, 410.0)
PRESSURE_DOMES = (
    PressureDome("hadal-18-entry-dome", 80, 220, 260, 170),
    PressureDome("hadal-18-intake-dome", 1320, 220, 260, 170, "intake-deflector", 2),
    PressureDome("hadal-18-coil-dome", 2870, 220, 260, 170, "pressure-coil", True),
    PressureDome("hadal-18-engine-dome", 4100, 220, 260, 170, "engine-heart", True),
)
PRESSURE_MAX_EXPOSURE = 100.0
PRESSURE_EXPOSURE_PER_SECOND = 16.0
PRESSURE_RECOVERY_PER_SECOND = 32.0
PRESSURE_WARNING_AT = 60.0
PRESSURE_GRACE_SECONDS = 5.0
PRESSURE_DAMAGE_INTERVAL_SECONDS = 2.5

# Level 18 source-authored emitter and its single downstream crossflow relay.
PRESSURE_EMITTER = {
    "id": "engine-pressure-coil", "x": 3000.0, "y": 340.0,
    "direction": (0.0, -1.0), "range": 760.0, "half_angle": 0.52,
    "strength": 190.0, "cooldown": 1.4,
}
PRESSURE_RELAY = {
    "id": "engine-crossflow-relay", "x": 3000.0, "y": 280.0,
    "direction": (1.0, 0.0), "range": 620.0, "half_angle": 0.8,
    "strength_multiplier": 0.82,
}
PRESSURE_WARNING_SECONDS = 0.35
PRESSURE_PULSE_SECONDS = 0.26


LEVEL_EIGHTEEN_PRESSURE_FIELDS = (
    DirectionalPressureField(
        "engine-lift-pressure", 2200.0, 280.0, 850.0, 180.0,
        0.0, -125.0, device_id="pressure-coil", device_value=True,
    ),
    DirectionalPressureField(
        "engine-crossflow-pressure", 3200.0, 280.0, 850.0, 180.0,
        100.0, 0.0, strength=0.9, device_id="light-coil", device_value=3,
    ),
)


class LevelEighteenPuzzle:
    """Complete authored Level 18 engine sequence and Hadal Sovereign station."""

    sonar_range = 900.0
    interaction_radius = 112.0
    water_volume = (2200.0, 250.0, 850.0, 220.0)
    water_surface_y = 440.0
    water_target_y = 315.0
    water_transition_speed = 110.0
    water_buoyancy = 165.0
    water_drag = 1.9
    resume_state_fields = (
        "pressure_warning_seconds", "pressure_pulse_seconds",
        "pressure_cooldown_seconds", "pressure_bursts",
        "boss_window_seconds", "boss_station_cooldown_seconds",
        "boss_station_ready", "boss_started", "boss_station_opened",
    )
    required = (
        ("intake-valve", True), ("intake-deflector", 2),
        ("hidden-echo-receiver", True), ("pressure-coil", True),
        ("light-coil", 3), ("intake-prism", True),
        ("engine-prism", True), ("engine-heart", True),
    )
    boss_station = {
        "id": "hadal-sovereign-station", "x": 4480.0, "y": 335.0,
        "radius": 132.0, "window_ms": 1700.0, "cooldown_ms": 3000.0,
        "min_safe_ms": 500.0,
    }
    light_network = {
        "maxBounces": 2,
        "sources": (
            {"id": "intake-lantern", "x": 700.0, "y": 205.0,
             "direction": (750.0, 130.0), "maxDistance": 1800.0},
            {"id": "engine-lantern", "x": 3000.0, "y": 205.0,
             "direction": (600.0, 130.0), "maxDistance": 1800.0},
        ),
        "mirrors": (
            {"deviceId": "intake-deflector", "x": 1450.0, "y": 335.0,
             "radius": 26.0, "normals": ((1.0, 0.0), (1.0, 0.0),
                (-0.086, 0.996), (1.0, 0.0))},
            {"deviceId": "light-coil", "x": 3600.0, "y": 335.0,
             "radius": 26.0, "normals": ((1.0, 0.0), (1.0, 0.0),
                (1.0, 0.0), (-0.113, 0.994))},
        ),
        "receivers": (
            {"id": "intake-prism", "x": 1900.0, "y": 335.0, "radius": 28.0},
            {"id": "engine-prism", "x": 4400.0, "y": 335.0, "radius": 28.0},
        ),
    }

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "intake-valve": False, "intake-deflector": 0,
            "hidden-echo-receiver": False, "pressure-coil": False,
            "light-coil": 0, "intake-prism": False,
            "engine-prism": False, "engine-heart": False,
        }
        self._devices = (
            PuzzleDevice("intake-valve", 700, 340, "Open the engine intake valve"),
            PuzzleDevice("intake-deflector", 1450, 335, "Align the intake deflector",
                         (("intake-valve", True),)),
            PuzzleDevice("hidden-echo-receiver", 2300, 330, "Wake the hidden echo coil",
                         (("intake-prism", True),), hidden=True),
            PuzzleDevice("pressure-coil", 3000, 340, "Open the pressure coil",
                         (("hidden-echo-receiver", True),)),
            PuzzleDevice("light-coil", 3600, 335, "Focus the engine light coil",
                         (("pressure-coil", True),)),
            PuzzleDevice("intake-prism", 1900, 335, "Intake prism"),
            PuzzleDevice("engine-prism", 4400, 335, "Engine prism"),
            PuzzleDevice("engine-heart", 4250, 330, "Restart the abyssal engine heart",
                         (("light-coil", 3), ("engine-prism", True))),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.last_interaction_id: str | None = None
        self.revealed: set[str] = set()
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.pressure_bursts: list[dict[str, object]] = []
        self.pressure_network = PressureNetwork(
            PressureEmitter(
                id=str(PRESSURE_EMITTER["id"]),
                x=float(PRESSURE_EMITTER["x"]), y=float(PRESSURE_EMITTER["y"]),
                direction=PRESSURE_EMITTER["direction"],
                range=float(PRESSURE_EMITTER["range"]),
                half_angle=float(PRESSURE_EMITTER["half_angle"]),
                strength=float(PRESSURE_EMITTER["strength"]),
                cooldown=float(PRESSURE_EMITTER["cooldown"]),
            ),
            (PressureRelay(
                id=str(PRESSURE_RELAY["id"]),
                x=float(PRESSURE_RELAY["x"]), y=float(PRESSURE_RELAY["y"]),
                direction=PRESSURE_RELAY["direction"],
                range=float(PRESSURE_RELAY["range"]),
                half_angle=float(PRESSURE_RELAY["half_angle"]),
                strength_multiplier=float(PRESSURE_RELAY["strength_multiplier"]),
            ),),
        )
        self.water_surface_y = 440.0
        self.beam_segments: tuple[dict[str, object], ...] = ()
        self.boss_window_seconds = 0.0
        self.boss_station_cooldown_seconds = 0.0
        self.boss_station_ready = False
        self.boss_started = False
        self.boss_station_opened = False
        self._refresh_light_network()

    @property
    def devices(self) -> tuple[PuzzleDevice, ...]:
        station = ()
        if self.boss_started:
            station = (PuzzleDevice(
                "hadal-sovereign-station", self.boss_station["x"],
                self.boss_station["y"], "Pressure Core Station",
            ),)
        return self._devices + station

    @staticmethod
    def _same_typed_state(actual: object, expected: object) -> bool:
        """Match authored state by exact type and value, not Python coercion."""
        return type(actual) is type(expected) and actual == expected

    @property
    def completed(self) -> bool:
        return all(
            self._same_typed_state(self.states.get(device_id), value)
            for device_id, value in self.required
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._same_typed_state(self.states.get(device_id), value)
                for device_id, value in self.required
            ),
            len(self.required),
        )

    @property
    def pressure_field_render_data(self) -> tuple[dict[str, object], ...]:
        fields = (
            ("intake-current", 820.0, 280.0, 820.0, 180.0, 115.0, 0.0,
             "intake-deflector", 2),
            ("engine-lift-pressure", 2200.0, 280.0, 850.0, 180.0, 0.0, -125.0,
             "pressure-coil", True),
            ("engine-crossflow-pressure", 3200.0, 280.0, 850.0, 180.0, 100.0, 0.0,
             "light-coil", 3),
        )
        return tuple({
            "id": item[0], "x": item[1], "y": item[2], "width": item[3],
            "height": item[4], "vx": item[5], "vy": item[6],
            "active": self._same_typed_state(self.states.get(item[7]), item[8]),
        } for item in fields)

    @property
    def water_render_data(self) -> tuple[dict[str, object], ...]:
        x, y, width, height = self.water_volume
        return ({
            "id": "engine-intake-water", "x": x, "y": y, "width": width,
            "height": height, "surface_y": self.water_surface_y,
            "points": ((x, self.water_surface_y), (x + width, self.water_surface_y)),
        },)

    def _refresh_light_network(self) -> None:
        result = trace_light_network(self.light_network, self.states)
        self.beam_segments = tuple(result["segments"])
        for receiver in result["receivers"]:
            self.states[receiver["id"]] = bool(receiver["active"])

    def update(self, delta_time: float, player: Player | None = None,
               partner: Player | None = None) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - step)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - step)
        if self.pressure_warning_seconds > 0.0:
            self.pressure_warning_seconds = max(0.0, self.pressure_warning_seconds - step)
            if (self.pressure_warning_seconds <= 1e-9 and self._same_typed_state(self.states["pressure-coil"], True)):
                self.pressure_warning_seconds = 0.0
                self._fire_pressure_network(player, partner)
        target = self.water_target_y if self._same_typed_state(self.states["pressure-coil"], True) else 440.0
        delta = target - self.water_surface_y
        self.water_surface_y += math.copysign(
            min(abs(delta), self.water_transition_speed * step), delta
        ) if abs(delta) > 1e-9 else target
        x, y, width, height = self.water_volume
        actors = (player, partner)
        for actor in actors:
            if actor is None or actor.x + actor.width <= x or actor.x >= x + width:
                continue
            if actor.y + actor.height <= self.water_surface_y or actor.y >= y + height:
                continue
            submerged = max(0.0, min(1.0,
                (actor.y + actor.height - max(actor.y, self.water_surface_y)) / actor.height))
            if submerged <= 0.0:
                continue
            actor.vy = max(-260.0, min(260.0,
                actor.vy - self.water_buoyancy * submerged * step))
            damping = math.exp(-self.water_drag * submerged * step)
            actor.vx *= damping
            actor.vy *= damping
        apply_pressure_fields(LEVEL_EIGHTEEN_PRESSURE_FIELDS, self.states, actors, step)
        # Three source-authored lanes: intake, vertical lift and east crossflow.
        currents = (
            (self._same_typed_state(self.states["intake-deflector"], 2), 820.0, 280.0, 820.0, 180.0, 115.0, 0.0),
            (self.states["pressure-coil"] is True, 2200.0, 280.0, 850.0, 180.0, 0.0, -115.0),
            (self._same_typed_state(self.states["light-coil"], 3), 3200.0, 280.0, 850.0, 180.0, 120.0, 0.0),
        )
        for active, rx, ry, rw, rh, flow_x, flow_y in currents:
            if not active:
                continue
            for actor in actors:
                if actor is not None and actor.x < rx + rw and actor.x + actor.width > rx and actor.y < ry + rh and actor.y + actor.height > ry:
                    actor.vx = max(-300.0, min(300.0, actor.vx + flow_x * step))
                    actor.vy = max(-260.0, min(260.0, actor.vy + flow_y * step))
        self._refresh_light_network()

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def sonar(self, player: Player) -> bool:
        distance = math.hypot(player.center_x - 2300.0, player.center_y - 330.0)
        if distance <= self.sonar_range and not self._same_typed_state(self.states["hidden-echo-receiver"], True):
            self.revealed.add("hidden-echo-receiver")
            self.last_hint = "Sonar reveals a hidden echo coil beyond the intake prism."
            return True
        self.last_hint = "Sonar pulse emitted."
        return False

    def nearest(self, player: Player):
        best, distance = None, math.inf
        for device in self.devices:
            if device.id in ("intake-prism", "engine-prism"):
                continue
            if device.hidden and device.id not in self.revealed:
                continue
            candidate = math.hypot(player.center_x - device.x, player.center_y - device.y)
            radius = (self.boss_station["radius"]
                      if device.id == "hadal-sovereign-station" else self.interaction_radius)
            if candidate <= radius and candidate <= distance:
                best, distance = device, candidate
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        self.last_interaction_id = None
        if device is None:
            self.last_hint = "Swim closer to an engine control or the Pressure Core Station."
            return self.last_hint
        device_id = device.id
        if device_id == "hadal-sovereign-station":
            if not self.boss_station_ready:
                self.last_hint = "Wait for the Hadal Sovereign's recovery; then activate the Pressure Core Station."
            elif self.boss_station_cooldown_seconds > 0:
                self.last_hint = "The Pressure Core Station is recharging."
            else:
                self.boss_window_seconds = self.boss_station["window_ms"] / 1000.0
                self.boss_station_cooldown_seconds = self.boss_station["cooldown_ms"] / 1000.0
                self.boss_station_opened = True
                self.last_hint = "PRESSURE CORE EXPOSED — Strike the Hadal Sovereign now!"
                self.last_interaction_id = device_id
            return self.last_hint
        unmet = next(((required_id, value) for required_id, value in device.requires
                      if not self._same_typed_state(self.states.get(required_id), value)), None)
        if unmet is not None:
            hints = {
                "intake-deflector": "Open the engine intake valve before turning the intake deflector.",
                "hidden-echo-receiver": "Align the intake deflector until the intake prism lights before waking the echo coil.",
                "pressure-coil": "Use sonar to locate and wake the hidden echo coil before opening the pressure coil.",
                "light-coil": "Open the pressure coil before focusing the engine light coil.",
                "engine-heart": "Focus the light coil until the engine prism is illuminated.",
            }
            self.last_hint = hints.get(device_id, "Complete the previous engine step first.")
            return self.last_hint
        if device_id == "intake-valve":
            self.states[device_id] = not self._same_typed_state(self.states[device_id], True)
            self.last_hint = "Engine intake valve opened." if self.states[device_id] else "Engine intake valve closed."
        elif device_id == "intake-deflector":
            current = self.states[device_id]
            if type(current) is not int or current not in range(4):
                current = 0
            self.states[device_id] = (current + 1) % 4
            self.last_hint = ( "Intake deflector aligned; the intake current is flowing."
                               if self._same_typed_state(self.states[device_id], 2) else
                               f"Intake deflector turns to {self.states[device_id]}; align it to 2." )
        elif device_id == "hidden-echo-receiver":
            self.states[device_id] = True
            self.last_hint = "The hidden echo coil awakens. The pressure coil is powered."
        elif device_id == "pressure-coil":
            self.states[device_id] = not self._same_typed_state(self.states[device_id], True)
            if self.states[device_id]:
                if self.pressure_cooldown_seconds <= 1e-9:
                    self.pressure_warning_seconds = PRESSURE_WARNING_SECONDS
                    self.pressure_cooldown_seconds = PRESSURE_EMITTER["cooldown"]
                self.last_hint = "The pressure coil opens; warning! Clear the emitter and crossflow lanes."
            else:
                self.pressure_warning_seconds = 0.0
                self.last_hint = "The pressure coil closes; the intake basin refills and the lift field fades."
        elif device_id == "light-coil":
            current = self.states[device_id]
            if type(current) is not int or current not in range(4):
                current = 0
            self.states[device_id] = (current + 1) % 4
            self.last_hint = ("The light coil aligns to 3; the engine crossflow field engages."
                              if self._same_typed_state(self.states[device_id], 3) else
                              f"The light coil turns to orientation {self.states[device_id]}; align it to 3.")
        elif device_id == "engine-heart":
            self.states[device_id] = True
            self.last_hint = "The abyssal engine restarts. The Hadal Sovereign's Pressure Core Station is online."
        self.last_interaction_id = device_id
        self._refresh_light_network()
        return self.last_hint

    def update_boss_station(self, delta_time: float, boss: object | None) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        self.boss_station_cooldown_seconds = max(0.0, self.boss_station_cooldown_seconds - step)
        self.boss_window_seconds = max(0.0, self.boss_window_seconds - step)
        self.boss_started = boss is not None and not getattr(boss, "defeated", False)
        if not self.boss_started:
            self.boss_station_ready = False
            self.boss_window_seconds = 0.0
            return
        dash_state = getattr(boss, "dash_state", None)
        recovery_ms = float(getattr(boss, "attack_timer", 0.0)) * 1000.0
        safe = dash_state is None and recovery_ms >= self.boss_station["min_safe_ms"]
        self.boss_station_ready = safe and self.boss_station_cooldown_seconds <= 0.0
        if self.boss_window_seconds > 0.0 and not safe:
            self.boss_window_seconds = 0.0

    def is_boss_vulnerable(self) -> bool:
        return self.boss_window_seconds > 0.0

    @staticmethod
    def _inside_pressure_cone(source: dict[str, object], target: tuple[float, float]) -> bool:
        """Compatibility facade over the shared pressure-network cone test."""
        direction = source["direction"]
        assert isinstance(direction, tuple)
        emitter = PressureEmitter(
            id=str(source.get("id", "compat-source")),
            x=float(source["x"]), y=float(source["y"]), direction=direction,
            range=float(source["range"]), half_angle=float(source["half_angle"]),
            strength=float(source.get("strength", 0.0)),
        )
        return PressureNetwork.inside_cone(emitter, target)

    def _fire_pressure_network(self, player: Player | None, partner: Player | None) -> None:
        """Fire the shared primary emitter and its authored downstream relay."""
        self.pressure_pulse_seconds = PRESSURE_PULSE_SECONDS
        self.pressure_bursts = self.pressure_network.fire((player, partner))

class PressureDepthSystem(_PressureDepthSystem):
    """Level 18 configuration of the reusable pressure-survival system."""

    def __init__(self) -> None:
        super().__init__(
            PRESSURE_ZONE_BOUNDS,
            PRESSURE_DOMES,
            max_exposure=PRESSURE_MAX_EXPOSURE,
            exposure_per_second=PRESSURE_EXPOSURE_PER_SECOND,
            recovery_per_second=PRESSURE_RECOVERY_PER_SECOND,
            warning_at=PRESSURE_WARNING_AT,
            grace_seconds=PRESSURE_GRACE_SECONDS,
            damage_interval_seconds=PRESSURE_DAMAGE_INTERVAL_SECONDS,
        )
