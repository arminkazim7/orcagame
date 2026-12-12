"""Live, deterministic school-member scatter/reform runtime for the Pygame port.

This runtime is deliberately opt-in. It does not register the protected Level 2
glowfish school as prey or change any existing puzzle progression.
"""
from __future__ import annotations

import math
import re
from typing import Mapping

from .predator_prey import (
    plan_school_scatter_destinations,
    step_school_member_movement,
    step_school_scatter_reform,
)

_ID = re.compile(r"[a-z0-9][a-z0-9._:-]{0,63}")
_MAX_MEMBERS = 32
_MAX_POINTS = 64
_MAX_TIMER = 10.0


def _valid_id(value):
    return isinstance(value, str) and bool(_ID.fullmatch(value))


def _finite(value):
    return type(value) in (int, float) and math.isfinite(value)


class SchoolMemberRuntime:
    """Own a bounded member roster and its deterministic scatter/reform lifecycle."""

    def __init__(
        self, *, school_id, members, safe_points, bounds, home_positions=None,
        scatter_seconds=1.5, reform_seconds=1.0, move_speed=110.0,
    ):
        if (not _valid_id(school_id) or not isinstance(members, (list, tuple)) or
                not 1 <= len(members) <= _MAX_MEMBERS or
                not isinstance(safe_points, (list, tuple)) or
                len(members) > len(safe_points) or len(safe_points) > _MAX_POINTS or
                not isinstance(bounds, (list, tuple)) or len(bounds) != 4 or
                any(not _finite(value) for value in bounds) or
                bounds[0] > bounds[2] or bounds[1] > bounds[3] or
                not _finite(scatter_seconds) or not 0 <= scatter_seconds <= _MAX_TIMER or
                not _finite(reform_seconds) or not 0 <= reform_seconds <= _MAX_TIMER or
                not _finite(move_speed) or not 0 <= move_speed <= 260):
            raise ValueError("invalid school member runtime definition")
        self.school_id = school_id
        self.bounds = tuple(float(value) for value in bounds)
        self.scatter_seconds = float(scatter_seconds)
        self.reform_seconds = float(reform_seconds)
        self.move_speed = float(move_speed)
        self.safe_points = self._normalize_points(safe_points, "safe points")
        self.members = self._normalize_members(members)
        self.home_positions = self._normalize_home(home_positions)
        self.state = "schooling"
        self.scatter_remaining = 0.0
        self.reform_remaining = 0.0
        self.assignments = {}

    def _normalize_points(self, points, label):
        result = []
        for point in points:
            if (not isinstance(point, Mapping) or not _valid_id(point.get("id")) or
                    not _finite(point.get("x")) or not _finite(point.get("y"))):
                raise ValueError(f"invalid school {label}")
            x, y = float(point["x"]), float(point["y"])
            if not self.bounds[0] <= x <= self.bounds[2] or not self.bounds[1] <= y <= self.bounds[3]:
                raise ValueError(f"school {label} must remain inside bounds")
            result.append({"id": point["id"], "x": x, "y": y})
        if len({point["id"] for point in result}) != len(result):
            raise ValueError(f"school {label} IDs must be unique")
        return tuple(sorted(result, key=lambda point: point["id"]))

    def _normalize_members(self, members):
        result = []
        for member in members:
            if (not isinstance(member, Mapping) or not _valid_id(member.get("id")) or
                    not _finite(member.get("x")) or not _finite(member.get("y"))):
                raise ValueError("invalid school member")
            x, y = float(member["x"]), float(member["y"])
            if not self.bounds[0] <= x <= self.bounds[2] or not self.bounds[1] <= y <= self.bounds[3]:
                raise ValueError("school member must remain inside bounds")
            result.append({"id": member["id"], "x": x, "y": y})
        if len({member["id"] for member in result}) != len(result):
            raise ValueError("school member IDs must be unique")
        return sorted(result, key=lambda member: member["id"])

    def _normalize_home(self, positions):
        if positions is None:
            return {member["id"]: {"x": member["x"], "y": member["y"]} for member in self.members}
        if not isinstance(positions, Mapping) or set(positions) != {m["id"] for m in self.members}:
            raise ValueError("home positions must cover every school member")
        result = {}
        for member_id, point in positions.items():
            if (not isinstance(point, Mapping) or not _finite(point.get("x")) or
                    not _finite(point.get("y"))):
                raise ValueError("invalid school home position")
            x, y = float(point["x"]), float(point["y"])
            if not self.bounds[0] <= x <= self.bounds[2] or not self.bounds[1] <= y <= self.bounds[3]:
                raise ValueError("school home position must remain inside bounds")
            result[member_id] = {"x": x, "y": y}
        return result

    def scatter(self, threat):
        """Start or renew a scatter hold and assign each member a distinct safe point."""
        if (not isinstance(threat, Mapping) or not _finite(threat.get("x")) or
                not _finite(threat.get("y"))):
            raise ValueError("invalid school threat position")
        self.assignments = {
            item["member_id"]: {"destination_id": item["destination_id"],
                                "x": item["x"], "y": item["y"]}
            for item in plan_school_scatter_destinations(
                members=self.members, safe_points=self.safe_points, threat=threat,
            )
        }
        self.state = "scattered"
        self.scatter_remaining = self.scatter_seconds
        self.reform_remaining = 0.0
        return {key: dict(value) for key, value in self.assignments.items()}

    def update(self, dt, *, threat_present=False, obstacles=()):
        """Advance timers and member movement; return a stable snapshot of positions."""
        if type(dt) not in (int, float) or not math.isfinite(dt) or not 0 < dt <= 0.25:
            raise ValueError("school update dt must be in (0, 0.25]")
        if type(threat_present) is not bool:
            raise ValueError("threat_present must be a boolean")
        if not isinstance(obstacles, (list, tuple)):
            raise ValueError("school obstacles must be a sequence")
        transition = step_school_scatter_reform(
            state=self.state, dt=dt, threat_present=threat_present,
            scatter_remaining=self.scatter_remaining, reform_remaining=self.reform_remaining,
            scatter_seconds=self.scatter_seconds, reform_seconds=self.reform_seconds,
        )
        self.state = transition["state"]
        self.scatter_remaining = transition["scatter_remaining"]
        self.reform_remaining = transition["reform_remaining"]
        if self.state == "schooling":
            self.assignments = {}
        elif self.state == "scattered" and not self.assignments:
            # A threat can enter through update() as well as scatter().
            if threat_present:
                centre = self.centroid
                self.scatter(centre)
        targets = self.assignments if self.state == "scattered" else self.home_positions
        for member in self.members:
            target = targets.get(member["id"])
            if target is None:
                continue
            movement = step_school_member_movement(
                member=member, target=target, bounds=self.bounds, dt=dt,
                speed=self.move_speed, obstacles=obstacles,
            )
            member["x"], member["y"] = movement["x"], movement["y"]
        return self.snapshot()

    @property
    def centroid(self):
        return {
            "x": sum(member["x"] for member in self.members) / len(self.members),
            "y": sum(member["y"] for member in self.members) / len(self.members),
        }

    def snapshot(self):
        return {
            "school_id": self.school_id,
            "members": [dict(member) for member in self.members],
            "state": self.state,
            "scatter_remaining": self.scatter_remaining,
            "reform_remaining": self.reform_remaining,
            "assignments": {key: dict(value) for key, value in sorted(self.assignments.items())},
        }

    def validate_snapshot(self, snapshot):
        if not isinstance(snapshot, Mapping) or snapshot.get("school_id") != self.school_id:
            raise ValueError("saved school state does not match this school")
        members = self._normalize_members(snapshot.get("members", ()))
        if {m["id"] for m in members} != {m["id"] for m in self.members}:
            raise ValueError("saved school members do not match authored roster")
        state = snapshot.get("state")
        timers = (snapshot.get("scatter_remaining"), snapshot.get("reform_remaining"))
        if (state not in ("schooling", "scattered", "reforming") or
                any(not _finite(value) or not 0 <= value <= _MAX_TIMER for value in timers)):
            raise ValueError("invalid saved school lifecycle state")
        assignments = snapshot.get("assignments")
        if not isinstance(assignments, Mapping) or len(assignments) > _MAX_MEMBERS:
            raise ValueError("invalid saved school destinations")
        if state == "scattered":
            if set(assignments) != {m["id"] for m in members}:
                raise ValueError("scattered school requires one destination per member")
            valid_points = {point["id"]: point for point in self.safe_points}
            for member_id, assignment in assignments.items():
                if (not isinstance(assignment, Mapping) or
                        assignment.get("destination_id") not in valid_points):
                    raise ValueError("saved school destination is not authored")
                point = valid_points[assignment["destination_id"]]
                if (assignment.get("x") != point["x"] or assignment.get("y") != point["y"]):
                    raise ValueError("saved school destination coordinates do not match")
        elif assignments:
            raise ValueError("only a scattered school may retain destinations")
        return {"members": members, "state": state,
                "scatter_remaining": float(timers[0]), "reform_remaining": float(timers[1]),
                "assignments": {key: dict(value) for key, value in assignments.items()}}

    def restore(self, snapshot):
        validated = self.validate_snapshot(snapshot)
        self.members = validated["members"]
        self.state = validated["state"]
        self.scatter_remaining = validated["scatter_remaining"]
        self.reform_remaining = validated["reform_remaining"]
        self.assignments = validated["assignments"]
        return True
