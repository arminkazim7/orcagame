"""Continuous floe physics for campaign level 14 — Drifting Ice Fields.

The three authored floes are dynamic, buoyant platforms. Players can push them,
enabled crossing currents impart drift, and each floe settles into its mooring.


Requirements: OG-L14-001, OG-L14-002.
"""
from __future__ import annotations

from dataclasses import dataclass
import math

from .models import Platform, Player
from .puzzle import PuzzleDevice

LEVEL_FOURTEEN_REQUIRED = (
    ("west-floe", 1), ("west-mooring", True), ("west-current-valve", True),
    ("middle-floe", 1), ("middle-mooring", True), ("middle-current-valve", True),
    ("east-floe", 1), ("east-mooring", True), ("east-current-valve", True),
)

@dataclass(frozen=True, slots=True)
class IceFloe:
    id: str
    start_x: float
    target_x: float
    y: float
    width: float
    height: float

FLOES = (
    IceFloe("west-floe", 900, 1220, 345, 58, 48),
    IceFloe("middle-floe", 2200, 2520, 345, 58, 48),
    IceFloe("east-floe", 3500, 3820, 345, 58, 48),
)
ICE_CURRENTS = (
    (1280.0, 285.0, 340.0, 175.0, 90.0, "west-current-valve"),
    (2580.0, 285.0, 240.0, 175.0, 90.0, "middle-current-valve"),
    (4180.0, 285.0, 420.0, 175.0, 100.0, "east-current-valve"),
)

# Authored JS waterVolumes: each current valve lowers only its own basin.
WATER_BASINS = (
    {"id": "west-ice-basin", "x": 840.0, "y": 260.0, "width": 780.0, "height": 210.0,
     "surface_y": 332.0, "active_surface_y": 305.0, "transition_speed": 90.0,
     "buoyancy": 105.0, "drag": 1.6, "valve": "west-current-valve", "object": "west-floe"},
    {"id": "middle-ice-basin", "x": 2140.0, "y": 260.0, "width": 680.0, "height": 210.0,
     "surface_y": 332.0, "active_surface_y": 305.0, "transition_speed": 90.0,
     "buoyancy": 105.0, "drag": 1.6, "valve": "middle-current-valve", "object": "middle-floe"},
    {"id": "east-ice-basin", "x": 3440.0, "y": 260.0, "width": 1160.0, "height": 210.0,
     "surface_y": 332.0, "active_surface_y": 305.0, "transition_speed": 90.0,
     "buoyancy": 105.0, "drag": 1.6, "valve": "east-current-valve", "object": "east-floe"},
)
BUOYANCY_STIFFNESS = 15.0
WATER_DRAG = 1.6
ANGULAR_DRAG = 3.6
MAX_FLOE_SPEED = 185.0
MOORING_RADIUS = 12.0

class LevelFourteenPuzzle:
    """Guide three independently simulated ice floes into their moorings."""

    interaction_radius = 112.0

    def __init__(self) -> None:
        self.states: dict[str, bool | int] = {
            "west-floe": 0, "west-mooring": False, "west-current-valve": False,
            "middle-floe": 0, "middle-mooring": False, "middle-current-valve": False,
            "east-floe": 0, "east-mooring": False, "east-current-valve": False,
            "refraction-mirror": 0, "ice-cyan-receiver": False,
            "ice-amber-receiver": False,
        }
        self.floe_motion: dict[str, dict[str, float]] = {
            floe.id: {"x": floe.start_x, "y": floe.y, "vx": 0.0, "vy": 0.0,
                      "angle": 0.0, "angular_velocity": 0.0}
            for floe in FLOES
        }
        self.devices = (
            PuzzleDevice("west-floe", 900, 345, "Push the western floe"),
            PuzzleDevice("west-mooring", 1220, 345, "Western floe mooring"),
            PuzzleDevice("west-current-valve", 1690, 340, "Open western crossing current"),
            PuzzleDevice("middle-floe", 2200, 345, "Push the middle floe"),
            PuzzleDevice("middle-mooring", 2520, 345, "Middle floe mooring"),
            PuzzleDevice("middle-current-valve", 2860, 340, "Open middle crossing current"),
            PuzzleDevice("east-floe", 3500, 345, "Push the eastern floe"),
            PuzzleDevice("east-mooring", 3820, 345, "Eastern floe mooring"),
            PuzzleDevice("east-current-valve", 4100, 340, "Open eastern crossing current"),
            PuzzleDevice("refraction-mirror", 3000, 300, "Optional refraction mirror"),
            PuzzleDevice("ice-cyan-receiver", 4400, 210, "Optional cyan ice receiver"),
            PuzzleDevice("ice-amber-receiver", 4400, 390, "Optional amber ice receiver"),
        )
        self.nearby: PuzzleDevice | None = None
        self.last_hint = ""
        self.beam_segments: list[dict[str, object]] = []
        self.water_surface_levels = {basin["id"]: basin["surface_y"] for basin in WATER_BASINS}
        self.update(0.0)

    @property
    def water_render_data(self) -> tuple[dict[str, object], ...]:
        return tuple({
            "id": basin["id"], "x": basin["x"], "y": basin["y"],
            "width": basin["width"], "height": basin["height"],
            "surface_y": self.water_surface_levels[basin["id"]],
            "points": ((basin["x"], self.water_surface_levels[basin["id"]]),
                       (basin["x"] + basin["width"], self.water_surface_levels[basin["id"]])),
        } for basin in WATER_BASINS)

    @staticmethod
    def _matches_state(actual: object, expected: bool | int) -> bool:
        """Keep boolean device states distinct from integer floe/mirror states."""
        return type(actual) is type(expected) and actual == expected

    @property
    def completed(self) -> bool:
        return all(
            self._matches_state(self.states[key], expected)
            for key, expected in LEVEL_FOURTEEN_REQUIRED
        )

    @property
    def progress(self) -> tuple[int, int]:
        return (
            sum(
                self._matches_state(self.states[key], expected)
                for key, expected in LEVEL_FOURTEEN_REQUIRED
            ),
            len(LEVEL_FOURTEEN_REQUIRED),
        )

    def floe_position(self, floe_id: str) -> tuple[float, float]:
        motion = self.floe_motion[floe_id]
        return motion["x"], motion["y"]

    def floe_angle(self, floe_id: str) -> float:
        return self.floe_motion[floe_id]["angle"]

    def floe_transform(self, floe_id: str) -> tuple[float, float, float]:
        """Return the floe centre and its world-space rotation."""
        motion = self.floe_motion[floe_id]
        return motion["x"], motion["y"], motion["angle"]

    def player_is_riding_floe(self, player: Player, floe_id: str) -> bool:
        """Check contact with the actual rotated upper platform edge."""
        if not player.grounded:
            return False
        floe = next(item for item in FLOES if item.id == floe_id)
        x, y, angle = self.floe_transform(floe_id)
        cosine, sine = math.cos(angle), math.sin(angle)
        centre = (
            x - sine * floe.height / 2,
            y + cosine * floe.height / 2,
        )
        tangent = (cosine, sine)
        normal = (sine, -cosine)
        corners = (
            (player.x, player.y),
            (player.x + player.width, player.y),
            (player.x + player.width, player.y + player.height),
            (player.x, player.y + player.height),
        )
        along = [
            (px - centre[0]) * tangent[0] + (py - centre[1]) * tangent[1]
            for px, py in corners
        ]
        above = [
            (px - centre[0]) * normal[0] + (py - centre[1]) * normal[1]
            for px, py in corners
        ]
        support_distance = min(above)
        overlaps_edge = max(along) >= -floe.width / 2 and min(along) <= floe.width / 2
        return overlaps_edge and -5.0 <= support_distance <= 5.0

    def carry_player_with_floe(
        self,
        player: Player,
        floe_id: str,
        previous_transform: tuple[float, float, float],
    ) -> None:
        """Carry a rider through both floe translation and angular drift."""
        old_x, old_y, old_angle = previous_transform
        new_x, new_y, new_angle = self.floe_transform(floe_id)
        relative_x = player.center_x - old_x
        relative_y = player.center_y - old_y
        rotation = new_angle - old_angle
        cosine, sine = math.cos(rotation), math.sin(rotation)
        carried_x = new_x + relative_x * cosine - relative_y * sine
        carried_y = new_y + relative_x * sine + relative_y * cosine
        player.x = carried_x - player.width / 2
        player.y = carried_y - player.height / 2

    def update_floe_runtime(self, dt: float, players: tuple[Player, ...]) -> None:
        """Advance the floes and carry any divers standing on their moving surfaces."""
        previous_transforms = {
            floe.id: self.floe_transform(floe.id) for floe in FLOES
        }
        riding: dict[int, tuple[str, tuple[float, float, float]]] = {}
        for player in players:
            for floe in FLOES:
                if self.player_is_riding_floe(player, floe.id):
                    riding[id(player)] = (floe.id, previous_transforms[floe.id])
                    break

        self.update_floes(dt, players)
        for player in players:
            ride = riding.get(id(player))
            if ride is not None:
                floe_id, previous_transform = ride
                self.carry_player_with_floe(player, floe_id, previous_transform)

    def _refresh_moorings(self) -> None:
        for side in ("west", "middle", "east"):
            floe_id = f"{side}-floe"
            floe = next(item for item in FLOES if item.id == floe_id)
            motion = self.floe_motion[floe_id]
            docked = abs(motion["x"] - floe.target_x) <= MOORING_RADIUS and abs(motion["vx"]) <= 22.0
            if docked:
                motion["x"] = floe.target_x
                motion["y"] = floe.y
                motion["vx"] = 0.0
                motion["vy"] = 0.0
                motion["angle"] = 0.0
                motion["angular_velocity"] = 0.0
            self.states[floe_id] = 1 if docked else 0
            self.states[f"{side}-mooring"] = docked

    def _unmet(self, device_id: str) -> str | None:
        requirements = {
            "west-current-valve": ("west-mooring", "Guide the western floe into its mooring before opening the crossing current."),
            "middle-floe": ("west-current-valve", "Open the western crossing current before moving the middle floe."),
            "middle-current-valve": ("middle-mooring", "Guide the middle floe into its mooring before opening its crossing current."),
            "east-floe": ("middle-current-valve", "Open the middle crossing current before moving the eastern floe."),
            "east-current-valve": ("east-mooring", "Guide the eastern floe into its mooring before opening the final crossing current."),
        }
        requirement = requirements.get(device_id)
        if requirement and not self._matches_state(self.states[requirement[0]], True):
            return requirement[1]
        return None

    def nearest(self, player: Player) -> PuzzleDevice | None:
        best, distance = None, self.interaction_radius
        for device in self.devices:
            if device.id.endswith("-mooring") or device.id.endswith("-receiver"):
                continue
            if device.id.endswith("-floe") and self._matches_state(self.states[device.id], 1):
                continue
            if device.id.endswith("-current-valve") and self._matches_state(self.states[device.id], True):
                continue
            if device.id == "refraction-mirror" and self._matches_state(self.states[device.id], 1):
                continue
            x, y = (self.floe_position(device.id) if device.id.endswith("-floe") else (device.x, device.y))
            candidate = math.hypot(player.center_x - x, player.center_y - y)
            if candidate <= distance:
                best, distance = device, candidate
        self.nearby = best
        return best

    def interact(self, player: Player) -> str:
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Push the floes toward their marked moorings; active currents help carry them."
            return self.last_hint
        key = device.id
        blocked = self._unmet(key)
        if blocked:
            self.last_hint = blocked
            return blocked
        if key.endswith("-floe"):
            motion = self.floe_motion[key]
            floe = next(item for item in FLOES if item.id == key)
            direction = 1.0 if floe.target_x >= motion["x"] else -1.0
            motion["vx"] += direction * 105.0
            motion["angular_velocity"] += direction * 0.28
            side = key.removesuffix("-floe")
            self.last_hint = f"You shove the {side} floe. Keep pushing; the ice carries its momentum."
        elif key.endswith("-current-valve"):
            self.states[key] = True
            self.last_hint = f"The {key.removesuffix('-current-valve')} ice current begins to flow."
        else:
            orientation = self.states[key]
            if type(orientation) is not int or orientation not in range(4):
                orientation = 0
            self.states[key] = (orientation + 1) % 4
            self.last_hint = "The optional refraction mirror aligns." if self.states[key] == 1 else f"Refraction mirror orientation {self.states[key]}; align it to 1."
        self.update(0.0)
        return self.last_hint

    def _apply_water_to_players(self, dt: float, players: tuple[Player, ...]) -> None:
        step = max(0.0, min(float(dt), 0.05))
        if step <= 0.0:
            return
        for basin in WATER_BASINS:
            surface = self.water_surface_levels[basin["id"]]
            for player in players:
                if (player.x + player.width <= basin["x"] or player.x >= basin["x"] + basin["width"]
                        or player.y + player.height <= surface
                        or player.y >= basin["y"] + basin["height"]):
                    continue
                submerged = max(0.0, min(1.0,
                    (player.y + player.height - max(player.y, surface)) / player.height))
                if submerged <= 0.0:
                    continue
                player.vy = max(-260.0, min(260.0,
                    player.vy - basin["buoyancy"] * submerged * step))
                damping = math.exp(-basin["drag"] * submerged * step)
                player.vx *= damping
                player.vy *= damping

    def update_floes(self, dt: float, players: tuple[Player, ...] = ()) -> None:
        """Integrate authored basin buoyancy, drag, current force and player pushes."""
        dt = max(0.0, min(float(dt), 1.0 / 30.0))
        self._apply_water_to_players(dt, players)
        if dt <= 0.0:
            self._refresh_moorings()
            return
        for floe in FLOES:
            motion = self.floe_motion[floe.id]
            if self._matches_state(self.states[floe.id], 1):
                continue
            x, y = motion["x"], motion["y"]
            ax = 0.0
            ay = (floe.y - y) * BUOYANCY_STIFFNESS
            basin = next(item for item in WATER_BASINS if item["object"] == floe.id)
            surface = self.water_surface_levels[basin["id"]]
            top, bottom = y - floe.height / 2, y + floe.height / 2
            submerged = max(0.0, min(1.0,
                (bottom - max(top, surface)) / floe.height))
            if (x + floe.width / 2 > basin["x"] and x - floe.width / 2 < basin["x"] + basin["width"]
                    and bottom > surface and top < basin["y"] + basin["height"]):
                ay -= basin["buoyancy"] * submerged
                water_damping = math.exp(-basin["drag"] * submerged * dt)
                motion["vx"] *= water_damping
                motion["vy"] *= water_damping
            torque = 0.0

            # Resolve diver pushes in the floe's local frame so rotated ice
            # responds along its actual sides rather than its old AABB.
            cosine, sine = math.cos(motion["angle"]), math.sin(motion["angle"])
            tangent = (cosine, sine)
            across = (-sine, cosine)
            for player in players:
                relative_x = player.center_x - x
                relative_y = player.center_y - y
                along_centre = relative_x * tangent[0] + relative_y * tangent[1]
                across_centre = relative_x * across[0] + relative_y * across[1]
                half_along = (
                    abs(tangent[0]) * player.width / 2
                    + abs(tangent[1]) * player.height / 2
                )
                half_across = (
                    abs(across[0]) * player.width / 2
                    + abs(across[1]) * player.height / 2
                )
                if not (
                    across_centre - half_across < floe.height * 0.45
                    and across_centre + half_across > -floe.height * 0.45
                ):
                    continue
                relative_speed = (
                    (player.vx - motion["vx"]) * tangent[0]
                    + (player.vy - motion["vy"]) * tangent[1]
                )
                left_gap = -floe.width / 2 - (along_centre + half_along)
                right_gap = (along_centre - half_along) - floe.width / 2
                if along_centre < 0 and -player.width <= left_gap <= 15.0 and relative_speed > 12.0:
                    impulse = min(520.0, relative_speed * 2.2)
                    ax += tangent[0] * impulse
                    ay += tangent[1] * impulse
                    torque += 0.45
                elif along_centre > 0 and -player.width <= right_gap <= 15.0 and relative_speed < -12.0:
                    impulse = max(-520.0, relative_speed * 2.2)
                    ax += tangent[0] * impulse
                    ay += tangent[1] * impulse
                    torque -= 0.45

            # Each crossing valve powers only its authored corridor.
            for cx, cy, width, height, speed, valve_id in ICE_CURRENTS:
                if self.states[valve_id] and x + floe.width / 2 > cx and x - floe.width / 2 < cx + width and y + floe.height / 2 > cy and y - floe.height / 2 < cy + height:
                    ax += speed * 2.0
                    torque += 0.06
                    break

            motion["vx"] = max(-MAX_FLOE_SPEED, min(MAX_FLOE_SPEED, motion["vx"] + ax * dt))
            motion["vy"] += ay * dt
            motion["x"] += motion["vx"] * dt
            motion["y"] += motion["vy"] * dt
            motion["angular_velocity"] = max(-1.25, min(1.25, motion["angular_velocity"] + torque * dt))
            motion["angular_velocity"] *= math.exp(-ANGULAR_DRAG * dt)
            motion["angle"] = max(-0.18, min(0.18, motion["angle"] + motion["angular_velocity"] * dt))

            # Keep each floe inside its authored basin; mooring is the only
            # point at which the state advances and the next valve unlocks.
            motion["x"] = max(floe.start_x - 90.0, min(floe.target_x + 90.0, motion["x"]))
            motion["y"] = max(basin["y"] + floe.height / 2,
                              min(basin["y"] + basin["height"] - floe.height / 2, motion["y"]))

        self._refresh_moorings()

    def update_currents(self, player: Player) -> None:
        player.current_flow_x = player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0
        for x, y, width, height, vx, device_id in ICE_CURRENTS:
            if self.states[device_id] and player.x < x + width and player.x + player.width > x and player.y < y + height and player.y + player.height > y:
                player.current_flow_x = vx
                break

    def _refresh_light_network(self) -> None:
        aligned = self._matches_state(self.states["refraction-mirror"], 1)
        self.states["ice-cyan-receiver"] = aligned
        self.states["ice-amber-receiver"] = aligned
        self.beam_segments = [{
            "from": (2600.0, 210.0), "to": (3000.0, 300.0),
            "colour": "#e8fbff", "width": 7.0, "harmful": False, "source": "ice-side lantern",
        }]
        if self.states["refraction-mirror"] == 1:
            self.beam_segments.extend((
                {"from": (3000.0, 300.0), "to": (3400.0, 300.0), "colour": "#d8f6ff", "width": 7.0, "harmful": False, "source": "refraction mirror"},
                {"from": (3400.0, 300.0), "to": (4400.0, 210.0), "colour": "#62e7ff", "width": 5.0, "harmful": False, "source": "cyan ice prism"},
                {"from": (3400.0, 300.0), "to": (4400.0, 390.0), "colour": "#ffb45e", "width": 5.0, "harmful": False, "source": "amber ice prism"},
            ))

    def update(self, dt: float) -> None:
        step = max(0.0, min(float(dt), 0.05))
        for basin in WATER_BASINS:
            target = basin["active_surface_y"] if self.states[basin["valve"]] else basin["surface_y"]
            current = self.water_surface_levels[basin["id"]]
            delta = target - current
            self.water_surface_levels[basin["id"]] = current + math.copysign(
                min(abs(delta), basin["transition_speed"] * step), delta
            ) if abs(delta) > 1e-9 else target
        self._refresh_moorings()
        self._refresh_light_network()


def sync_level_fourteen_geometry(puzzle, active_platforms, floe_platforms):
    """Replace collision surfaces with the current transforms of all authored floes."""
    for floe in FLOES:
        old_platform = floe_platforms[floe.id]
        if old_platform in active_platforms:
            active_platforms.remove(old_platform)
        x, y, angle = puzzle.floe_transform(floe.id)
        surface_x = x - math.sin(angle) * floe.height / 2
        surface_y = y + math.cos(angle) * floe.height / 2
        platform = Platform(
            surface_x - floe.width / 2, surface_y, floe.width, 16, True,
            "platform-" + floe.id, angle=angle,
        )
        floe_platforms[floe.id] = platform
        active_platforms.append(platform)


def create_level_fourteen_floe_platforms():
    """Build initial collision surfaces for the authored drifting floes."""
    from .models import Platform

    return {
        floe.id: Platform(
            floe.start_x - floe.width / 2, floe.y + floe.height / 2,
            floe.width, 16, True, "platform-" + floe.id,
        )
        for floe in FLOES
    }
