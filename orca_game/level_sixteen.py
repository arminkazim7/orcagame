"""Hadal Depths Dive 1: pressure-station puzzle and bounded pressure physics.

Requirements: OG-L16-001, OG-L16-002.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .models import Player
from .environment import DirectionalPressureField, apply_pressure_fields


@dataclass(slots=True)
class LevelSixteenDevice:
    """Mutable world-space puzzle prop; shared PuzzleDevice instances are frozen."""

    id: str
    x: float
    y: float
    label: str
    hidden: bool = False
    shootable: bool = False


LEVEL_SIXTEEN_PRESSURE_FIELDS = (
    DirectionalPressureField(
        "sponge-gallery-pressure", 1900.0, 280.0, 820.0, 180.0,
        92.0, -12.0, device_id="hidden-sponge-receiver", device_value=True,
    ),
)


LEVEL_SIXTEEN_REQUIRED = (
    ("north-station-valve", True),
    ("north-pressure-core", 1),
    ("north-pressure-cradle", True),
    ("north-deflector", 2),
    ("hidden-sponge-receiver", True),
    ("lower-lock-valve", True),
    ("transit-relief-wheel", 1),
)


class LevelSixteenPuzzle:
    """Open the north station, propel its core into the cradle, then route transit."""

    interaction_radius = 112.0
    sonar_range = 900.0
    emitter = (700.0, 340.0, 760.0, 0.48, 300.0)

    @property
    def enemy_pressure_burst(self) -> dict[str, object]:
        x, y, radius, half_angle, strength = self.emitter
        return {
            "x": x, "y": y, "radius": radius, "direction": (1.0, 0.0),
            "half_angle": half_angle, "strength": strength,
        }

    water_volume = (920.0, 280.0, 520.0, 180.0)
    water_buoyancy = 48.0
    water_drag = 2.2
    core_half_width = 27.0
    core_half_height = 22.0
    core_mass = 2.4
    core_restitution = 0.18
    core_bounds = (1000.0, 1320.0, 320.0, 360.0)
    water_surface_sample_count = 17
    water_wave_speed = 76.0
    water_wave_damping = 2.8
    water_wave_max_offset = 22.0
    water_wave_max_velocity = 150.0
    resume_state_fields = (
        "version", "core_position", "core_velocity", "core_angle", "core_angular_velocity",
        "water_surface_y", "water_surface_offsets", "water_surface_velocities",
    )

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "north-station-valve": False,
            "north-pressure-core": 0,
            "north-pressure-cradle": False,
            "north-deflector": 0,
            "hidden-sponge-receiver": False,
            "lower-lock-valve": False,
            "transit-relief-wheel": 0,
        }
        self.devices = (
            LevelSixteenDevice("north-station-valve", 700, 340, "Open the north station valve"),
            LevelSixteenDevice("north-pressure-core", 1000, 340, "Ride the pressure burst into the north cradle"),
            LevelSixteenDevice("north-pressure-cradle", 1320, 340, "North pressure cradle"),
            LevelSixteenDevice("north-deflector", 1450, 335, "Align the north pressure deflector"),
            LevelSixteenDevice("hidden-sponge-receiver", 2500, 330, "Wake the sponge gallery receiver", hidden=True),
            LevelSixteenDevice("lower-lock-valve", 3500, 340, "Open the lower transit lock"),
            LevelSixteenDevice("transit-relief-wheel", 4250, 330, "Set the transit relief wheel"),
        )
        self.revealed: set[str] = set()
        self.nearby: LevelSixteenDevice | None = None
        self.last_hint = ""
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.core_vx = 0.0
        self.core_vy = 0.0
        self.core_angle = 0.0
        self.core_angular_velocity = 0.0
        self.water_surface_y = 395.0
        self.water_surface_offsets = [0.0] * self.water_surface_sample_count
        self.water_surface_velocities = [0.0] * self.water_surface_sample_count

    @staticmethod
    def _matches_state(actual: object, expected: bool | int) -> bool:
        """Keep boolean device states distinct from integer puzzle orientations."""
        return type(actual) is type(expected) and actual == expected

    @property
    def pressure_field_render_data(self) -> tuple[dict[str, object], ...]:
        return tuple({
            "id": field.id, "x": field.x, "y": field.y,
            "width": field.width, "height": field.height,
            "vx": field.vx, "vy": field.vy,
            "active": self._matches_state(self.states.get(field.device_id), field.device_value),
        } for field in LEVEL_SIXTEEN_PRESSURE_FIELDS)

    @property
    def water_render_data(self) -> tuple[dict[str, object], ...]:
        x, y, width, height = self.water_volume
        return ({
            "id": "north-station-basin", "x": x, "y": y, "width": width,
            "height": height, "surface_y": self.water_surface_y,
            "points": self.water_surface_points,
        },)

    @property
    def water_surface_points(self) -> tuple[tuple[float, float], ...]:
        """World-space samples for the bounded, one-dimensional free surface."""
        x, _, width, _ = self.water_volume
        spacing = width / (self.water_surface_sample_count - 1)
        return tuple(
            (x + index * spacing, self.water_surface_y + self.water_surface_offsets[index])
            for index in range(self.water_surface_sample_count)
        )

    def _water_interpolate(self, samples: list[float], x: float) -> float:
        water_x, _, width, _ = self.water_volume
        position = max(0.0, min(self.water_surface_sample_count - 1,
                                (x - water_x) / width * (self.water_surface_sample_count - 1)))
        index = min(int(position), self.water_surface_sample_count - 2)
        fraction = position - index
        return samples[index] * (1.0 - fraction) + samples[index + 1] * fraction

    def water_surface_height_at(self, x: float) -> float:
        return self.water_surface_y + self._water_interpolate(self.water_surface_offsets, x)

    def water_surface_velocity_at(self, x: float) -> float:
        return self._water_interpolate(self.water_surface_velocities, x)

    @staticmethod
    def _clip_polygon_to_convex(
        subject: list[tuple[float, float]],
        clipper: list[tuple[float, float]],
    ) -> list[tuple[float, float]]:
        """Clip a polygon against a convex polygon using oriented half-planes."""
        if len(subject) < 3 or len(clipper) < 3:
            return []
        signed_area = sum(
            clipper[index][0] * clipper[(index + 1) % len(clipper)][1]
            - clipper[(index + 1) % len(clipper)][0] * clipper[index][1]
            for index in range(len(clipper))
        )
        orientation = 1.0 if signed_area >= 0 else -1.0
        output = subject[:]
        for index, edge_start in enumerate(clipper):
            edge_end = clipper[(index + 1) % len(clipper)]
            edge_x = edge_end[0] - edge_start[0]
            edge_y = edge_end[1] - edge_start[1]

            def distance(point: tuple[float, float]) -> float:
                return orientation * (
                    edge_x * (point[1] - edge_start[1])
                    - edge_y * (point[0] - edge_start[0])
                )

            if not output:
                break
            clipped: list[tuple[float, float]] = []
            previous = output[-1]
            previous_distance = distance(previous)
            previous_inside = previous_distance >= -1e-8
            for current in output:
                current_distance = distance(current)
                current_inside = current_distance >= -1e-8
                if current_inside != previous_inside:
                    denominator = previous_distance - current_distance
                    fraction = 0.0 if abs(denominator) < 1e-10 else previous_distance / denominator
                    clipped.append((
                        previous[0] + (current[0] - previous[0]) * fraction,
                        previous[1] + (current[1] - previous[1]) * fraction,
                    ))
                if current_inside:
                    clipped.append(current)
                previous, previous_distance, previous_inside = current, current_distance, current_inside
            output = clipped
        return output

    def _submerged_core_geometry(self) -> tuple[float, tuple[float, float]]:
        """Integrate the rotated core against each piecewise-linear water column."""
        water_x, water_y, water_width, water_height = self.water_volume
        bottom = water_y + water_height
        surface = self.water_surface_points
        core_polygon = self._core_polygon()
        total_area = weighted_x = weighted_y = 0.0
        for index in range(len(surface) - 1):
            x0, y0 = surface[index]
            x1, y1 = surface[index + 1]
            if x1 <= water_x or x0 >= water_x + water_width:
                continue
            column = self._clip_polygon_to_convex(
                core_polygon,
                [(x0, y0), (x1, y1), (x1, bottom), (x0, bottom)],
            )
            area, centre = self._polygon_area_centroid(column)
            if area <= 0:
                continue
            total_area += area
            weighted_x += centre[0] * area
            weighted_y += centre[1] * area
        if total_area <= 1e-8:
            return 0.0, (self.core.x, self.core.y)
        return total_area, (weighted_x / total_area, weighted_y / total_area)

    def _disturb_water_surface(self, x: float, vertical_impulse: float) -> None:
        """Inject a bounded local wave impulse into the surface samples."""
        water_x, _, water_width, _ = self.water_volume
        spacing = water_width / (self.water_surface_sample_count - 1)
        radius = spacing * 3.0
        for index in range(self.water_surface_sample_count):
            sample_x = water_x + index * spacing
            weight = max(0.0, 1.0 - abs(sample_x - x) / radius)
            if weight <= 0:
                continue
            self.water_surface_velocities[index] = max(
                -self.water_wave_max_velocity,
                min(self.water_wave_max_velocity,
                    self.water_surface_velocities[index] + vertical_impulse * weight),
            )

    def _update_water_surface(self, dt: float) -> None:
        """Advance the valve-driven mean waterline and damped basin wave strip."""
        target_surface = 350.0 if self._matches_state(self.states["north-station-valve"], True) else 395.0
        self.water_surface_y += max(
            -75.0 * dt,
            min(75.0 * dt, target_surface - self.water_surface_y),
        )
        spacing = self.water_volume[2] / (self.water_surface_sample_count - 1)
        previous = self.water_surface_offsets[:]
        speed_squared = self.water_wave_speed * self.water_wave_speed
        damping = math.exp(-self.water_wave_damping * dt)

        # The basin walls pin the two ends of the free surface. Interior samples
        # follow the one-dimensional wave equation with bounded propagation.
        self.water_surface_offsets[0] = 0.0
        self.water_surface_offsets[-1] = 0.0
        self.water_surface_velocities[0] = 0.0
        self.water_surface_velocities[-1] = 0.0
        for index in range(1, self.water_surface_sample_count - 1):
            curvature = (
                previous[index - 1] - 2.0 * previous[index] + previous[index + 1]
            ) / (spacing * spacing)
            velocity = (self.water_surface_velocities[index] + speed_squared * curvature * dt) * damping
            offset = previous[index] + velocity * dt
            if abs(offset) > self.water_wave_max_offset:
                offset = math.copysign(self.water_wave_max_offset, offset)
                velocity = 0.0
            self.water_surface_offsets[index] = offset
            self.water_surface_velocities[index] = max(
                -self.water_wave_max_velocity,
                min(self.water_wave_max_velocity, velocity),
            )

    @property
    def core(self) -> LevelSixteenDevice:
        return next(item for item in self.devices if item.id == "north-pressure-core")

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_SIXTEEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._matches_state(self.states[key], expected)
                for key, expected in LEVEL_SIXTEEN_REQUIRED
            ),
            len(LEVEL_SIXTEEN_REQUIRED),
        )

    def _requirements_met(self, key: str) -> bool:
        if key == "north-pressure-core":
            return self._matches_state(self.states["north-station-valve"], True)
        if key == "north-deflector":
            return (
                self._matches_state(self.states["north-station-valve"], True)
                and self._matches_state(self.states["north-pressure-cradle"], True)
            )
        dependencies = {
            "hidden-sponge-receiver": ("north-deflector", 2),
            "lower-lock-valve": ("hidden-sponge-receiver", True),
            "transit-relief-wheel": ("lower-lock-valve", True),
        }
        requirement = dependencies.get(key)
        return requirement is None or self._matches_state(
            self.states[requirement[0]], requirement[1]
        )

    def _blocked_hint(self, key: str) -> str:
        return {
            "north-pressure-core": "Open the north station valve to release a pressure burst.",
            "north-deflector": "Seat the pressure core in its cradle before turning the pressure deflector.",
            "hidden-sponge-receiver": "Align the north pressure deflector to send flow into the sponge gallery.",
            "lower-lock-valve": "Use sonar to find and activate the sponge gallery relay first.",
            "transit-relief-wheel": "Open the lower transit lock before setting the relief wheel.",
        }.get(key, "The pressure station is not ready.")

    def nearest(self, player: Player) -> LevelSixteenDevice | None:
        best = None
        best_distance = self.interaction_radius
        for device in self.devices:
            key = device.id
            if device.hidden and key not in self.revealed:
                continue
            if key == "north-pressure-cradle":
                continue
            if key == "north-pressure-core" and self._matches_state(self.states[key], 1):
                continue
            if key == "north-deflector" and self._matches_state(self.states[key], 2):
                continue
            if key == "transit-relief-wheel" and self._matches_state(self.states[key], 1):
                continue
            distance = math.hypot(player.center_x - device.x, player.center_y - device.y)
            if distance <= best_distance:
                best, best_distance = device, distance
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Open the north valve, let its pressure burst seat the core, align the deflector, then wake the hidden sponge relay and open transit."
            return self.last_hint
        key = device.id
        if not self._requirements_met(key):
            self.last_hint = self._blocked_hint(key)
            return self.last_hint
        if key == "north-pressure-core":
            self.last_hint = "The core is pressure-reactive. Stand to its left and swim into it after opening the north valve."
            return self.last_hint
        if key == "north-station-valve":
            current = self.states[key] if type(self.states[key]) is bool else False
            self.states[key] = not current
            if self._matches_state(self.states[key], True) and self.pressure_cooldown_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.35
            elif not self.states[key]:
                self.pressure_warning_seconds = 0.0
            self.last_hint = ("NORTH STATION OPEN — pressure warning. Clear the emitter lane."
                              if self._matches_state(self.states[key], True) else "NORTH STATION CLOSED — the pressure basin is settling.")
        elif key == "north-deflector":
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "North pressure deflector aligned." if self._matches_state(self.states[key], 2) else f"Deflector orientation {self.states[key]}; align it to 2."
        elif key == "hidden-sponge-receiver":
            self.states[key] = True
            self.last_hint = "SPONGE GALLERY AWAKENED — the transit pressure field is flowing."
        elif key == "lower-lock-valve":
            current = self.states[key] if type(self.states[key]) is bool else False
            self.states[key] = not current
            self.last_hint = ("LOWER TRANSIT LOCK OPEN — lower current engaged."
                              if self._matches_state(self.states[key], True) else "LOWER TRANSIT LOCK CLOSED — lower current sealed.")
        elif key == "transit-relief-wheel":
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "Transit relief wheel set." if self._matches_state(self.states[key], 1) else f"Relief wheel orientation {self.states[key]}; align it to 1."
        return self.last_hint

    def sonar(self, player: Player) -> tuple[str, ...]:
        distance = math.hypot(player.center_x - 2500.0, player.center_y - 330.0)
        if (self._matches_state(self.states["north-deflector"], 2)
                and distance <= self.sonar_range
                and not self._matches_state(self.states["hidden-sponge-receiver"], True)):
            self.revealed.add("hidden-sponge-receiver")
            self.last_hint = "SONAR REVEAL — Hidden sponge gallery receiver detected."
        elif not self._matches_state(self.states["north-deflector"], 2):
            self.last_hint = "Sonar detects a sealed sponge gallery. Align the north pressure deflector first."
        else:
            self.last_hint = "Sonar traces the Hadal pressure network."
        return tuple(self.revealed)

    @staticmethod
    def _inside_cone(origin_x: float, origin_y: float, target_x: float, target_y: float,
                     direction_x: float, direction_y: float, radius: float, half_angle: float) -> bool:
        dx, dy = target_x - origin_x, target_y - origin_y
        distance = math.hypot(dx, dy)
        if distance > radius:
            return False
        return distance < 1 or (dx * direction_x + dy * direction_y) / distance >= math.cos(half_angle)

    def _fire_pressure_burst(
        self, player: Player | None = None, partner: Player | None = None
    ) -> None:
        # The authored emitter targets the north-pressure-core and any diver
        # standing in its visible warning cone.
        ox, oy, radius, half_angle, strength = self.emitter
        self.pressure_pulse_seconds = 0.26
        for actor in (player, partner):
            if actor is not None and self._inside_cone(
                ox, oy, actor.center_x, actor.center_y, 1, 0, radius, half_angle
            ):
                actor.vx = max(-360.0, min(360.0, actor.vx + strength))
        if self._inside_cone(ox, oy, self.core.x, self.core.y, 1, 0, radius, half_angle):
            impulse = min(360.0, max(-360.0, strength))
            self.core_vx = max(-360.0, min(360.0, self.core_vx + impulse))
            lever_y = -self.core_half_height * 0.72
            inertia = self.core_mass * (self.core_half_width ** 2 + self.core_half_height ** 2) / 3
            self.core_angular_velocity = max(-2.8, min(2.8, self.core_angular_velocity - lever_y * impulse / max(inertia, 1.0)))
            self._disturb_water_surface(self.core.x, -impulse * 0.035)
        self.pressure_cooldown_seconds = 1.2
        self.last_hint = "PRESSURE BURST — the north core is moving toward its cradle."
    def _sync_cradle(self) -> None:
        self.states["north-pressure-cradle"] = (
            self.core.x > 1241 and abs(self.core.y - 340) < 48
        )
        at_authored_stop = math.hypot(self.core.x - 1320, self.core.y - 340) <= 34
        self.states["north-pressure-core"] = 1 if at_authored_stop else 0
        if at_authored_stop:
            self.core.x, self.core.y = 1320.0, 340.0
            self.core_vx = self.core_vy = self.core_angular_velocity = 0.0
            self.core_angle = 0.0

    def _core_polygon(self) -> list[tuple[float, float]]:
        """Return the rotated core corners in world coordinates."""
        cosine, sine = math.cos(self.core_angle), math.sin(self.core_angle)
        return [
            (self.core.x + x * cosine - y * sine,
             self.core.y + x * sine + y * cosine)
            for x, y in (
                (-self.core_half_width, -self.core_half_height),
                (self.core_half_width, -self.core_half_height),
                (self.core_half_width, self.core_half_height),
                (-self.core_half_width, self.core_half_height),
            )
        ]

    @staticmethod
    def _clip_below_surface(polygon: list[tuple[float, float]], surface_y: float) -> list[tuple[float, float]]:
        """Clip a convex polygon to the submerged half-plane y >= surface_y."""
        if not polygon:
            return []
        clipped: list[tuple[float, float]] = []
        previous = polygon[-1]
        previous_inside = previous[1] >= surface_y
        for current in polygon:
            current_inside = current[1] >= surface_y
            if current_inside != previous_inside:
                dy = current[1] - previous[1]
                fraction = 0.0 if abs(dy) < 1e-9 else (surface_y - previous[1]) / dy
                clipped.append((previous[0] + (current[0] - previous[0]) * fraction, surface_y))
            if current_inside:
                clipped.append(current)
            previous, previous_inside = current, current_inside
        return clipped

    @staticmethod
    def _polygon_area_centroid(polygon: list[tuple[float, float]]) -> tuple[float, tuple[float, float]]:
        """Return absolute area and centroid for a simple polygon."""
        if len(polygon) < 3:
            return 0.0, (0.0, 0.0)
        twice_area = cx = cy = 0.0
        for index, point in enumerate(polygon):
            nxt = polygon[(index + 1) % len(polygon)]
            cross = point[0] * nxt[1] - nxt[0] * point[1]
            twice_area += cross
            cx += (point[0] + nxt[0]) * cross
            cy += (point[1] + nxt[1]) * cross
        if abs(twice_area) < 1e-8:
            return 0.0, (0.0, 0.0)
        return abs(twice_area) / 2, (cx / (3 * twice_area), cy / (3 * twice_area))

    @staticmethod
    def _project_polygon(polygon: list[tuple[float, float]], axis: tuple[float, float]) -> tuple[float, float]:
        values = [point[0] * axis[0] + point[1] * axis[1] for point in polygon]
        return min(values), max(values)

    def _resolve_player_contact(self, player: Player) -> None:
        """SAT collision and angular impulse between the rotated core and diver."""
        if self._matches_state(self.states["north-pressure-core"], 1):
            return
        core_polygon = self._core_polygon()
        actor_polygon = [
            (player.x, player.y), (player.x + player.width, player.y),
            (player.x + player.width, player.y + player.height),
            (player.x, player.y + player.height),
        ]
        cosine, sine = math.cos(self.core_angle), math.sin(self.core_angle)
        axes = [(1.0, 0.0), (0.0, 1.0), (cosine, sine), (-sine, cosine)]
        minimum_overlap = math.inf
        normal = (0.0, 0.0)
        for axis in axes:
            a0, a1 = self._project_polygon(core_polygon, axis)
            b0, b1 = self._project_polygon(actor_polygon, axis)
            overlap = min(a1, b1) - max(a0, b0)
            if overlap <= 0:
                return
            if overlap < minimum_overlap:
                minimum_overlap = overlap
                ac = self.core.x * axis[0] + self.core.y * axis[1]
                bc = player.center_x * axis[0] + player.center_y * axis[1]
                sign = 1.0 if bc >= ac else -1.0
                normal = (axis[0] * sign, axis[1] * sign)

        nx, ny = normal
        total_mass = self.core_mass + 1.0
        player.x += nx * minimum_overlap * self.core_mass / total_mass
        player.y += ny * minimum_overlap * self.core_mass / total_mass
        self.core.x -= nx * minimum_overlap / total_mass
        self.core.y -= ny * minimum_overlap / total_mass

        support = max(core_polygon, key=lambda point: point[0] * nx + point[1] * ny)
        rx, ry = support[0] - self.core.x, support[1] - self.core.y
        cross = rx * ny - ry * nx
        inertia = self.core_mass * (self.core_half_width ** 2 + self.core_half_height ** 2) / 3
        contact_vx = self.core_vx - self.core_angular_velocity * ry
        contact_vy = self.core_vy + self.core_angular_velocity * rx
        relative_speed = (player.vx - contact_vx) * nx + (player.vy - contact_vy) * ny
        if relative_speed < 0:
            inverse_mass = 1.0 + 1.0 / self.core_mass + cross * cross / inertia
            impulse = -(1.0 + self.core_restitution) * relative_speed / inverse_mass
            player.vx += impulse * nx
            player.vy += impulse * ny
            self.core_vx -= impulse * nx / self.core_mass
            self.core_vy -= impulse * ny / self.core_mass
            self.core_angular_velocity -= cross * impulse / inertia
        self.core_angular_velocity = max(-3.2, min(3.2, self.core_angular_velocity))

    def _apply_player_water(self, dt: float, player: Player | None) -> None:
        """Apply local water-surface buoyancy and velocity coupling to a diver."""
        if player is None:
            return
        x, y, width, height = self.water_volume
        if (player.x + player.width <= x or player.x >= x + width
                or player.y + player.height <= self.water_surface_height_at(player.center_x)
                or player.y >= y + height):
            return
        surface_y = self.water_surface_height_at(player.center_x)
        submerged = max(
            0.0,
            min(1.0, (player.y + player.height - max(player.y, surface_y)) / player.height),
        )
        if submerged <= 0:
            return
        # Match the authored waterVolume force: buoyancy and drag act on
        # the diver, while the Pygame-only wave strip remains a visual detail.
        player.vy = max(-260.0, min(260.0,
            player.vy - self.water_buoyancy * submerged * dt))
        damping = math.exp(-self.water_drag * submerged * dt)
        player.vx *= damping
        player.vy *= damping

    def _apply_core_water(self, dt: float) -> float:
        """Apply polygon-area buoyancy, angular torque and relative fluid drag."""
        submerged_area, buoyancy_centre = self._submerged_core_geometry()
        full_area = 4.0 * self.core_half_width * self.core_half_height
        submerged_fraction = max(0.0, min(1.0, submerged_area / full_area))
        if submerged_fraction <= 0:
            return 0.0

        # Match the authored waterVolume buoyancy (48) and drag (2.2);
        # the free-surface wave strip remains a Pygame-only visual/interaction detail.
        buoyancy_acceleration = self.water_buoyancy * submerged_fraction
        self.core_vy -= buoyancy_acceleration * dt
        rx = buoyancy_centre[0] - self.core.x
        inertia = self.core_mass * (self.core_half_width ** 2 + self.core_half_height ** 2) / 3
        self.core_angular_velocity += (
            rx * (-self.core_mass * buoyancy_acceleration) / inertia * dt
        )

        local_fluid_velocity = self.water_surface_velocity_at(buoyancy_centre[0])
        damping = math.exp(-self.water_drag * submerged_fraction * dt)
        self.core_vx *= damping
        self.core_vy = local_fluid_velocity + (self.core_vy - local_fluid_velocity) * damping
        self.core_angular_velocity *= math.exp(-3.2 * submerged_fraction * dt / self.core_mass)

        # The moving core displaces the local surface and sheds a small trailing wave.
        cosine, sine = math.cos(self.core_angle), math.sin(self.core_angle)
        projected_half_width = (
            self.core_half_width * abs(cosine) + self.core_half_height * abs(sine)
        )
        for index, (sample_x, _) in enumerate(self.water_surface_points):
            normalized = (sample_x - self.core.x) / max(projected_half_width, 1.0)
            weight = max(0.0, 1.0 - abs(normalized))
            if weight <= 0:
                continue
            wave_acceleration = (
                -0.22 * self.core_vy - 0.12 * self.core_vx * normalized
            ) * weight
            self.water_surface_velocities[index] = max(
                -self.water_wave_max_velocity,
                min(self.water_wave_max_velocity,
                    self.water_surface_velocities[index] + wave_acceleration * dt),
            )
        return submerged_fraction

    def _apply_water(self, dt: float, player: Player | None = None) -> None:
        """Compatibility helper applying the basin fluid to one diver and the core."""
        self._apply_player_water(dt, player)
        self._apply_core_water(dt)

    def _resolve_basin_walls(self) -> None:
        """Resolve rotated-box wall contacts with point velocity and angular impulses."""
        min_x, max_x, min_y, max_y = self.core_bounds
        # core_bounds describe the unrotated centre travel range; these are the
        # corresponding fixed wall planes for the actual rotated rectangle.
        walls = (
            ("left", min_x - self.core_half_width, (1.0, 0.0)),
            ("right", max_x + self.core_half_width, (-1.0, 0.0)),
            ("top", min_y - self.core_half_height, (0.0, 1.0)),
            ("bottom", max_y + self.core_half_height, (0.0, -1.0)),
        )
        inertia = self.core_mass * (self.core_half_width ** 2 + self.core_half_height ** 2) / 3
        for side, wall, normal in walls:
            polygon = self._core_polygon()
            nx, ny = normal
            if side in ("left", "right"):
                edge_x = (min if side == "left" else max)(point[0] for point in polygon)
                edge = [point for point in polygon if abs(point[0] - edge_x) <= 1e-7]
                contact = (edge_x, sum(point[1] for point in edge) / len(edge))
                penetration = wall - edge_x if side == "left" else edge_x - wall
            else:
                edge_y = (min if side == "top" else max)(point[1] for point in polygon)
                edge = [point for point in polygon if abs(point[1] - edge_y) <= 1e-7]
                contact = (sum(point[0] for point in edge) / len(edge), edge_y)
                penetration = wall - edge_y if side == "top" else edge_y - wall
            if penetration <= 0:
                continue

            old_x, old_y = self.core.x, self.core.y
            rx, ry = contact[0] - old_x, contact[1] - old_y
            self.core.x += nx * penetration
            self.core.y += ny * penetration

            contact_vx = self.core_vx - self.core_angular_velocity * ry
            contact_vy = self.core_vy + self.core_angular_velocity * rx
            normal_speed = contact_vx * nx + contact_vy * ny
            if normal_speed >= 0:
                continue

            normal_arm = rx * ny - ry * nx
            inverse_mass = 1.0 / self.core_mass + normal_arm * normal_arm / inertia
            impulse = -(1.0 + self.core_restitution) * normal_speed / inverse_mass
            self.core_vx += impulse * nx / self.core_mass
            self.core_vy += impulse * ny / self.core_mass
            self.core_angular_velocity += normal_arm * impulse / inertia

            # A modest Coulomb friction impulse exchanges tangential motion with
            # the fixed wall without artificially erasing all angular velocity.
            tangent = (-ny, nx)
            tangent_speed = contact_vx * tangent[0] + contact_vy * tangent[1]
            tangent_arm = rx * tangent[1] - ry * tangent[0]
            tangent_inverse_mass = 1.0 / self.core_mass + tangent_arm * tangent_arm / inertia
            friction_impulse = max(
                -0.28 * impulse,
                min(0.28 * impulse, -tangent_speed / tangent_inverse_mass),
            )
            self.core_vx += friction_impulse * tangent[0] / self.core_mass
            self.core_vy += friction_impulse * tangent[1] / self.core_mass
            self.core_angular_velocity += tangent_arm * friction_impulse / inertia

        self.core_angular_velocity = max(-3.2, min(3.2, self.core_angular_velocity))

    def update(
        self,
        delta_time: float,
        player: Player | None = None,
        partner: Player | None = None,
    ) -> None:
        step = max(0.0, min(float(delta_time), 0.05))
        actors = tuple(actor for actor in (player, partner) if actor is not None)
        apply_pressure_fields(LEVEL_SIXTEEN_PRESSURE_FIELDS, self.states, actors, step)
        self.pressure_cooldown_seconds = max(0.0, self.pressure_cooldown_seconds - step)
        if self.pressure_cooldown_seconds <= 1e-9:
            self.pressure_cooldown_seconds = 0.0
        if self.pressure_warning_seconds > 0:
            self.pressure_warning_seconds = max(0.0, self.pressure_warning_seconds - step)
            if self.pressure_warning_seconds <= 1e-9:
                self.pressure_warning_seconds = 0.0
                if self._matches_state(self.states["north-station-valve"], True):
                    self._fire_pressure_burst(player, partner)
        self.pressure_pulse_seconds = max(0.0, self.pressure_pulse_seconds - step)

        current_regions = (
            (self._matches_state(self.states["north-deflector"], 2), 820, 280, 820, 180, 120, 0),
            (self._matches_state(self.states["hidden-sponge-receiver"], True), 1900, 280, 820, 180, 105, 0),
            (self._matches_state(self.states["lower-lock-valve"], True), 3000, 280, 900, 180, 115, 0),
        )
        for active, x, y, width, height, vx, vy in current_regions:
            if not active:
                continue
            for actor in actors:
                if (actor.x < x + width and actor.x + actor.width > x
                        and actor.y < y + height and actor.y + actor.height > y):
                    actor.vx = max(-300.0, min(300.0, actor.vx + vx * step))
                    actor.vy = max(-260.0, min(260.0, actor.vy + vy * step))
            core_polygon = self._core_polygon()
            core_left = min(point[0] for point in core_polygon)
            core_right = max(point[0] for point in core_polygon)
            core_top = min(point[1] for point in core_polygon)
            core_bottom = max(point[1] for point in core_polygon)
            if (core_left < x + width and core_right > x and core_top < y + height
                    and core_bottom > y and self._matches_state(self.states["north-station-valve"], True)):
                self.core_vx = max(-220.0, min(220.0, self.core_vx + vx * step))

        for actor in actors:
            self._apply_player_water(step, actor)
        self._apply_core_water(step)
        self._update_water_surface(step)
        if self.core_vx or self.core_vy or self.core_angular_velocity:
            self.core.x += self.core_vx * step
            self.core.y += self.core_vy * step
            self.core_angle = (self.core_angle + self.core_angular_velocity * step + math.pi) % (2 * math.pi) - math.pi
            damping = math.exp(-0.9 * step / self.core_mass)
            self.core_vx *= damping
            self.core_vy *= damping
            self.core_angular_velocity *= math.exp(-1.25 * step / self.core_mass)
            if math.hypot(self.core_vx, self.core_vy) < 2:
                self.core_vx = self.core_vy = 0.0
            if abs(self.core_angular_velocity) < 0.015:
                self.core_angular_velocity = 0.0
        # Resolve static contacts too: a swimmer can push a resting core.
        self._resolve_basin_walls()
        for actor in actors:
            self._resolve_player_contact(actor)
        # A diver may push the core into a wall during SAT resolution.
        self._resolve_basin_walls()
        self._sync_cradle()


    def resume_state(self) -> dict[str, object]:
        """Capture the pressure core and basin surface for a mid-level resume."""
        return {
            "version": 1,
            "core_position": [self.core.x, self.core.y],
            "core_velocity": [self.core_vx, self.core_vy],
            "core_angle": self.core_angle,
            "core_angular_velocity": self.core_angular_velocity,
            "water_surface_y": self.water_surface_y,
            "water_surface_offsets": self.water_surface_offsets[:],
            "water_surface_velocities": self.water_surface_velocities[:],
        }

    @classmethod
    def validate_resume_state(cls, value: object) -> bool:
        if not isinstance(value, dict) or set(value) != {
            "version", "core_position", "core_velocity", "core_angle",
            "core_angular_velocity", "water_surface_y",
            "water_surface_offsets", "water_surface_velocities",
        }:
            return False
        if type(value.get("version")) is not int or value["version"] != 1:
            return False

        def finite_number(number: object) -> bool:
            return type(number) in (int, float) and math.isfinite(number)

        position, velocity = value.get("core_position"), value.get("core_velocity")
        if (not isinstance(position, list) or len(position) != 2
                or not all(finite_number(item) for item in position)
                or not isinstance(velocity, list) or len(velocity) != 2
                or not all(finite_number(item) for item in velocity)):
            return False
        min_x, max_x, min_y, max_y = cls.core_bounds
        if not (min_x - 1 <= position[0] <= max_x + 1
                and min_y - 1 <= position[1] <= max_y + 1
                and abs(velocity[0]) <= 420 and abs(velocity[1]) <= 420):
            return False
        if (not finite_number(value.get("core_angle"))
                or not -math.pi <= value["core_angle"] <= math.pi
                or not finite_number(value.get("core_angular_velocity"))
                or abs(value["core_angular_velocity"]) > 3.2
                or not finite_number(value.get("water_surface_y"))
                or not 350.0 <= value["water_surface_y"] <= 395.0):
            return False
        offsets, velocities = value.get("water_surface_offsets"), value.get("water_surface_velocities")
        if (not isinstance(offsets, list) or len(offsets) != cls.water_surface_sample_count
                or not isinstance(velocities, list) or len(velocities) != cls.water_surface_sample_count
                or not all(finite_number(item) and abs(item) <= cls.water_wave_max_offset for item in offsets)
                or not all(finite_number(item) and abs(item) <= cls.water_wave_max_velocity for item in velocities)
                or abs(offsets[0]) > 1e-8 or abs(offsets[-1]) > 1e-8
                or abs(velocities[0]) > 1e-8 or abs(velocities[-1]) > 1e-8):
            return False
        return True

    def restore_resume_state(self, value: dict[str, object]) -> None:
        if not self.validate_resume_state(value):
            raise ValueError("Invalid Level 16 pressure-core resume state.")
        self.core.x, self.core.y = map(float, value["core_position"])
        self.core_vx, self.core_vy = map(float, value["core_velocity"])
        self.core_angle = float(value["core_angle"])
        self.core_angular_velocity = float(value["core_angular_velocity"])
        self.water_surface_y = float(value["water_surface_y"])
        self.water_surface_offsets = [float(item) for item in value["water_surface_offsets"]]
        self.water_surface_velocities = [float(item) for item in value["water_surface_velocities"]]
        # Warning, burst and cooldown windows are intentionally transient.
        self.pressure_warning_seconds = 0.0
        self.pressure_pulse_seconds = 0.0
        self.pressure_cooldown_seconds = 0.0
        self.nearby = None

    def update_currents(self, player: Player) -> None:
        # These authored lanes apply force directly; no surf bonus is defined.
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
