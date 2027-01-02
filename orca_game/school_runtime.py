"""Bounded live school-member runtime for the Pygame puzzle port.

The runtime owns a finite authored roster, deterministic scatter destinations,
collision-aware member movement, timed reformation and validated snapshots.
It is intentionally independent of rendering and predator decision-making.


Requirements: OG-ECOLOGY-005, OG-ECOLOGY-006.
"""
from __future__ import annotations

import math
from copy import deepcopy
from collections.abc import Mapping

from .predator_prey import (
    MAX_PROCESSED_EVENT_IDS,
    plan_school_scatter_destinations,
    step_school_member_movement,
    step_school_scatter_reform,
)


_CAMPAIGN_ANCHOR_SCHOOLS = {
    1: {
        "id": "reef-companion-school", "x": 620.0, "y": 326.0, "speed": 210.0,
        "follow_device": "outer-bud", "follow_speed": 230.0,
        "follow_distance": 108.0, "follow_height": -14.0,
    },
    3: {
        "id": "reef-heart-companion-school", "x": 820.0, "y": 205.0, "speed": 210.0,
        "follow_device": "tide-heart", "follow_speed": 230.0,
        "follow_distance": 108.0, "follow_height": -14.0,
    },
}

_ECHO_ANCHOR_SCHOOLS = {
    1: {
        "id": "tidal-chorus-school", "x": 360.0, "y": 280.0, "speed": 165.0,
        "route": ((650.0, 345.0), (1650.0, 330.0), (2920.0, 345.0),
                  (3550.0, 330.0), (4100.0, 330.0)),
        "route_devices": ("echo-pearl-a", "echo-pearl-b", "echo-pearl-c",
                          "tidal-vane", "coral-crown-mirror"),
        "expected_states": {"tidal-vane": 1, "coral-crown-mirror": 2},
    },
    4: {
        "id": "thornheart-glowfish", "x": 300.0, "y": 270.0, "speed": 155.0,
        "route": ((620.0, 340.0), (1680.0, 335.0), (2820.0, 335.0),
                  (3340.0, 330.0), (3900.0, 345.0)),
        "route_devices": ("thorn-bloom-a", "thorn-bloom-b", "thorn-bloom-c",
                          "thornheart-fan", "thornheart-seed"),
        "expected_states": {"thornheart-fan": 2, "thornheart-seed": 1},
    },
}


class AuthoredSchoolRuntime:
    """Single-anchor school actors that follow a diver or an authored device route."""

    def __init__(self, definition):
        self.school_id = str(definition["id"])
        self.x = float(definition["x"])
        self.y = float(definition["y"])
        self.speed = float(definition["speed"])
        self.follow_device = definition.get("follow_device")
        self.follow_speed = float(definition.get("follow_speed", self.speed))
        self.follow_distance = float(definition.get("follow_distance", 105.0))
        self.follow_height = float(definition.get("follow_height", -12.0))
        self.route = tuple((float(x), float(y)) for x, y in definition.get("route", ()))
        self.route_devices = tuple(definition.get("route_devices", ()))
        self.expected_states = dict(definition.get("expected_states", {}))
        self.bounds = (0.0, 0.0, 4800.0, 720.0)
        if (not self.school_id or len(self.school_id) > 64
                or not math.isfinite(self.x) or not math.isfinite(self.y)
                or not 0 <= self.x <= 4800 or not 0 <= self.y <= 720
                or not 0 < self.speed <= 300 or not 0 < self.follow_speed <= 300
                or not 0 <= self.follow_distance <= 400
                or not -300 <= self.follow_height <= 300):
            raise ValueError("invalid authored school definition")
        if len(self.route) > 16 or len(self.route_devices) > len(self.route):
            raise ValueError("invalid authored school route")
        if any(not (0 <= x <= 4800 and 0 <= y <= 720) for x, y in self.route):
            raise ValueError("authored school route is outside world bounds")

    @classmethod
    def for_campaign_level(cls, level):
        definition = _CAMPAIGN_ANCHOR_SCHOOLS.get(level)
        return cls(definition) if definition is not None else None

    @classmethod
    def for_echo_stage(cls, stage):
        definition = _ECHO_ANCHOR_SCHOOLS.get(stage)
        return cls(definition) if definition is not None else None

    def update(self, dt, states, players=()):
        """Advance toward the next route stop or the owner diver's follow position."""
        if type(dt) not in (int, float) or not math.isfinite(dt) or dt < 0:
            raise ValueError("invalid authored school timestep")
        if not isinstance(states, dict):
            raise ValueError("invalid authored school puzzle states")
        if not isinstance(players, (tuple, list)):
            players = (players,) if players is not None else ()
        player = next((actor for actor in players if actor is not None), None)
        target = None
        speed = self.speed
        if self.follow_device and states.get(self.follow_device) is True:
            if player is None:
                return
            facing = -1 if getattr(player, "facing", 1) < 0 else 1
            target = (
                player.x + player.width / 2 - facing * self.follow_distance,
                player.y + player.height / 2 + self.follow_height,
            )
            speed = self.follow_speed
        elif self.route:
            route_index = next((
                index for index, device_id in enumerate(self.route_devices)
                if states.get(device_id) != self.expected_states.get(device_id, True)
            ), len(self.route) - 1)
            target = self.route[min(route_index, len(self.route) - 1)]
        if target is None:
            return
        target_x = min(self.bounds[2], max(self.bounds[0], float(target[0])))
        target_y = min(self.bounds[3], max(self.bounds[1], float(target[1])))
        dx, dy = target_x - self.x, target_y - self.y
        distance = math.hypot(dx, dy)
        if distance <= 1e-9:
            self.x, self.y = target_x, target_y
            return
        # Puzzle updates may receive large wall-clock deltas in tests and paused
        # frames; mirror the source runtime's bounded 100 ms movement step.
        travel = min(distance, speed * min(float(dt), 0.1))
        self.x += dx / distance * travel
        self.y += dy / distance * travel

    def resume_state(self):
        return {"school_id": self.school_id, "x": float(self.x), "y": float(self.y)}

    def validate_resume_state(self, state):
        return (
            isinstance(state, dict)
            and set(state) == {"school_id", "x", "y"}
            and state.get("school_id") == self.school_id
            and type(state.get("x")) in (int, float)
            and math.isfinite(state["x"])
            and type(state.get("y")) in (int, float)
            and math.isfinite(state["y"])
            and self.bounds[0] <= state["x"] <= self.bounds[2]
            and self.bounds[1] <= state["y"] <= self.bounds[3]
        )

    def restore_resume_state(self, state):
        if not self.validate_resume_state(state):
            raise ValueError("Invalid authored school resume state.")
        self.x, self.y = float(state["x"]), float(state["y"])
        return True

    def restore_source_anchor(self, x, y):
        state = {"school_id": self.school_id, "x": x, "y": y}
        return self.restore_resume_state(state)


class SchoolMemberRuntime:
    """Runtime state for one authored school with at most 32 stable members."""

    def __init__(
        self, *, school_id, members, safe_points, bounds, anchor,
        speed=92.0, scatter_seconds=1.5, reform_seconds=1.0,
    ):
        if not isinstance(school_id, str) or not school_id or len(school_id) > 64:
            raise ValueError("invalid school ID")
        self.school_id = school_id
        self.bounds = self._bounds(bounds)
        self.anchor = self._point(anchor)
        self.speed = self._number(speed, 0, 260)
        self.scatter_seconds = self._number(scatter_seconds, 0, 10)
        self.reform_seconds = self._number(reform_seconds, 0, 10)
        self.members = self._members(members)
        self.safe_points = self._points(safe_points)
        if any(not (self.bounds[0] <= point["x"] <= self.bounds[2]
                    and self.bounds[1] <= point["y"] <= self.bounds[3])
               for point in self.safe_points):
            raise ValueError("school safe point is outside authored bounds")
        if len(self.safe_points) < len(self.members):
            raise ValueError("school requires at least one safe point per member")
        for member in self.members:
            if not (self.bounds[0] <= member["x"] <= self.bounds[2]
                    and self.bounds[1] <= member["y"] <= self.bounds[3]):
                raise ValueError("school member is outside authored bounds")
        if not (self.bounds[0] <= self.anchor["x"] <= self.bounds[2]
                and self.bounds[1] <= self.anchor["y"] <= self.bounds[3]):
            raise ValueError("school anchor is outside authored bounds")
        self.state = "schooling"
        self.scatter_remaining = 0.0
        self.reform_remaining = 0.0
        self.destinations = {}
        self.elapsed = 0.0
        self.processed_event_ids = []

    @staticmethod
    def _number(value, minimum, maximum):
        if type(value) not in (int, float) or not math.isfinite(value) or not minimum <= value <= maximum:
            raise ValueError("invalid school runtime number")
        return float(value)

    @classmethod
    def _point(cls, point):
        if not isinstance(point, Mapping):
            raise ValueError("invalid school point")
        return {"x": cls._number(point.get("x"), -1e7, 1e7),
                "y": cls._number(point.get("y"), -1e7, 1e7)}

    @classmethod
    def _bounds(cls, bounds):
        if not isinstance(bounds, (tuple, list)) or len(bounds) != 4:
            raise ValueError("invalid school bounds")
        values = tuple(cls._number(value, -1e7, 1e7) for value in bounds)
        if values[0] > values[2] or values[1] > values[3]:
            raise ValueError("invalid school bounds")
        return values

    @classmethod
    def _members(cls, members):
        if not isinstance(members, (tuple, list)) or not 1 <= len(members) <= 32:
            raise ValueError("school roster must contain 1 to 32 members")
        result = []
        for member in members:
            if not isinstance(member, Mapping):
                raise ValueError("invalid school member")
            member_id = member.get("id")
            if not isinstance(member_id, str) or not member_id or len(member_id) > 64:
                raise ValueError("invalid school member ID")
            point = cls._point(member)
            vx = cls._number(member.get("vx", 0.0), -260, 260)
            vy = cls._number(member.get("vy", 0.0), -260, 260)
            arrived = member.get("arrived", False)
            if type(arrived) is not bool:
                raise ValueError("invalid school member arrival state")
            result.append({"id": member_id, **point, "vx": vx, "vy": vy, "arrived": arrived})
        if len({member["id"] for member in result}) != len(result):
            raise ValueError("school member IDs must be unique")
        return sorted(result, key=lambda member: member["id"])

    @classmethod
    def _points(cls, points):
        if not isinstance(points, (tuple, list)) or not 1 <= len(points) <= 64:
            raise ValueError("invalid school safe points")
        result = []
        for point in points:
            if not isinstance(point, Mapping):
                raise ValueError("invalid school safe point")
            point_id = point.get("id")
            if not isinstance(point_id, str) or not point_id or len(point_id) > 64:
                raise ValueError("invalid school safe point ID")
            result.append({"id": point_id, **cls._point(point)})
        if len({point["id"] for point in result}) != len(result):
            raise ValueError("school safe point IDs must be unique")
        return sorted(result, key=lambda point: point["id"])

    def scatter_school(self, threat, *, obstacles=()):
        """Assign members to deterministic safe points and renew the scatter hold."""
        planned = plan_school_scatter_destinations(
            members=self.members, safe_points=self.safe_points, threat=threat,
            obstacles=obstacles,
        )
        self.destinations = {
            item["member_id"]: {"id": item["destination_id"], "x": item["x"], "y": item["y"]}
            for item in planned
        }
        self.state = "scattered"
        self.scatter_remaining = self.scatter_seconds
        self.reform_remaining = 0.0
        self.elapsed = 0.0
        return deepcopy(self.destinations)

    def record_processed_event(self, event_id: str) -> bool:
        """Remember a scatter event, retaining only the newest bounded event IDs."""
        if not isinstance(event_id, str) or not event_id or len(event_id) > 128:
            raise ValueError("invalid processed school event ID")
        if event_id in self.processed_event_ids:
            return False
        self.processed_event_ids.append(event_id)
        if len(self.processed_event_ids) > MAX_PROCESSED_EVENT_IDS:
            del self.processed_event_ids[:-MAX_PROCESSED_EVENT_IDS]
        return True

    def update(self, dt, *, obstacles=(), threat_present=False):
        """Advance one bounded step; returns the current school lifecycle state."""
        if type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25:
            raise ValueError("invalid school runtime timestep")
        self.elapsed += dt
        transition = step_school_scatter_reform(
            state=self.state, dt=dt, threat_present=threat_present,
            scatter_remaining=self.scatter_remaining,
            reform_remaining=self.reform_remaining,
            scatter_seconds=self.scatter_seconds,
            reform_seconds=self.reform_seconds,
        )
        self.state = transition["state"]
        self.scatter_remaining = transition["scatter_remaining"]
        self.reform_remaining = transition["reform_remaining"]
        if self.state == "scattered":
            for member in self.members:
                target = self.destinations.get(member["id"])
                if target is None:
                    continue
                moved = step_school_member_movement(
                    member=member, target=target, bounds=self.bounds, dt=dt,
                    speed=self.speed, obstacles=obstacles,
                )
                member.update(moved)
        elif self.state == "reforming":
            count = len(self.members)
            for index, member in enumerate(self.members):
                angle = (2 * math.pi * index / count) - math.pi / 2
                target = {"x": self.anchor["x"] + math.cos(angle) * 18,
                          "y": self.anchor["y"] + math.sin(angle) * 18}
                moved = step_school_member_movement(
                    member=member, target=target, bounds=self.bounds, dt=dt,
                    speed=self.speed, obstacles=obstacles,
                )
                member.update(moved)
        else:
            for member in self.members:
                member["vx"] = member["vy"] = 0.0
        return self.state

    def snapshot(self):
        return {
            "school_id": self.school_id,
            "anchor": deepcopy(self.anchor),
            "members": deepcopy(self.members),
            "state": self.state,
            "scatter_remaining": self.scatter_remaining,
            "reform_remaining": self.reform_remaining,
            "destinations": deepcopy(self.destinations),
            "elapsed": self.elapsed,
            "processed_event_ids": list(self.processed_event_ids),
        }

    def restore(self, snapshot):
        """Validate all persisted fields before applying any state."""
        expected_keys = {
            "school_id", "anchor", "members", "state", "scatter_remaining",
            "reform_remaining", "destinations", "elapsed", "processed_event_ids",
        }
        legacy_keys = expected_keys - {"processed_event_ids"}
        if (
            not isinstance(snapshot, Mapping)
            or set(snapshot) - expected_keys
            or not legacy_keys.issubset(snapshot)
            or snapshot.get("school_id") != self.school_id
        ):
            raise ValueError("invalid school runtime snapshot")
        anchor = self._point(snapshot.get("anchor"))
        if not (self.bounds[0] <= anchor["x"] <= self.bounds[2]
                and self.bounds[1] <= anchor["y"] <= self.bounds[3]):
            raise ValueError("saved school anchor is outside bounds")
        members = self._members(snapshot.get("members"))
        if [item["id"] for item in members] != [item["id"] for item in self.members]:
            raise ValueError("saved school roster does not match authored roster")
        state = snapshot.get("state")
        if state not in ("schooling", "scattered", "reforming"):
            raise ValueError("invalid saved school state")
        scatter = self._number(snapshot.get("scatter_remaining"), 0, 10)
        reform = self._number(snapshot.get("reform_remaining"), 0, 10)
        elapsed = self._number(snapshot.get("elapsed"), 0, 1e9)
        processed_event_ids = snapshot.get("processed_event_ids", [])
        if (not isinstance(processed_event_ids, (list, tuple)) or len(processed_event_ids) > MAX_PROCESSED_EVENT_IDS or
                any(not isinstance(item, str) or not item or len(item) > 128 for item in processed_event_ids) or
                len(set(processed_event_ids)) != len(processed_event_ids)):
            raise ValueError("invalid saved hunt event ledger")
        destinations = snapshot.get("destinations")
        if not isinstance(destinations, Mapping) or len(destinations) > 32:
            raise ValueError("invalid saved school destinations")
        checked = {}
        for member_id, target in destinations.items():
            if member_id not in {item["id"] for item in members} or not isinstance(target, Mapping):
                raise ValueError("invalid saved school destination")
            point = self._point(target)
            point_id = target.get("id")
            if not isinstance(point_id, str) or point_id not in {item["id"] for item in self.safe_points}:
                raise ValueError("invalid saved school destination")
            if not (self.bounds[0] <= point["x"] <= self.bounds[2]
                    and self.bounds[1] <= point["y"] <= self.bounds[3]):
                raise ValueError("saved school destination is outside bounds")
            checked[member_id] = {"id": point_id, **point}
        if state == "scattered" and len(checked) != len(members):
            raise ValueError("scattered school snapshot requires every destination")
        for member in members:
            if not (self.bounds[0] <= member["x"] <= self.bounds[2]
                    and self.bounds[1] <= member["y"] <= self.bounds[3]):
                raise ValueError("saved school member is outside bounds")
        self.anchor = anchor
        self.members = members
        self.state, self.scatter_remaining, self.reform_remaining = state, scatter, reform
        self.destinations, self.elapsed = checked, elapsed
        self.processed_event_ids = list(processed_event_ids)
        return True
