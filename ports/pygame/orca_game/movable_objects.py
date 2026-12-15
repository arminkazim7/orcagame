"""Continuous movable-object physics shared by the puzzle levels.

Ports the JavaScript ``PuzzleSystem`` object model: pushable stones are moved by
swimmers that touch them, magnetic objects are displaced by attract/repel
fields, and an object's discrete puzzle state is whichever authored stop it is
currently resting on (``-1`` between stops). Positions are plain
``{"x": float, "y": float}`` dictionaries so they survive the resume snapshot.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Iterable, Mapping, Sequence

from .ecosystem_fields import FieldSpec, FieldTarget, evaluate_fields

MAX_MAGNETIC_STEP = 16.0
MAX_STEP_SECONDS = 0.05
PUSH_SPEED_X = 180.0
PUSH_SPEED_Y = 150.0


@dataclass(frozen=True, slots=True)
class ObjectSpec:
    """Authored definition of one movable puzzle object."""

    id: str
    w: float
    h: float
    bounds: tuple[float, float, float, float]  # min_x, max_x, min_y, max_y
    stops: tuple[tuple[float, float], ...] = ()
    snap_radius: float = 34.0
    field_response_tags: frozenset[str] = frozenset()
    initial_position: tuple[float, float] | None = None
    requires: tuple[tuple[str, bool | int], ...] = ()

    @property
    def start(self) -> tuple[float, float]:
        if self.initial_position is not None:
            return self.initial_position
        if not self.stops:
            raise ValueError(f"movable object {self.id!r} needs an initial position or at least one stop")
        return self.stops[0]


@dataclass(frozen=True, slots=True)
class MagneticFieldSpec:
    """A radial attract (polarity 1) / repel (polarity 2) field."""

    id: str
    controller_id: str
    x: float
    y: float
    radius: float
    strength: float
    object_ids: tuple[str, ...]
    stop_radius: float = 18.0
    requires: tuple[tuple[str, bool | int], ...] = ()


# (x, y, w, h, one_way)
Solid = tuple[float, float, float, float, bool]
Positions = dict[str, dict[str, float]]


def initial_positions(specs: Iterable[ObjectSpec]) -> Positions:
    return {spec.id: {"x": float(spec.start[0]), "y": float(spec.start[1])} for spec in specs}


def clamp_to_bounds(spec: ObjectSpec, position: dict[str, float]) -> None:
    """Clamp coordinates and remove sub-pixel drift at authored hard bounds."""
    min_x, max_x, min_y, max_y = spec.bounds
    position["x"] = max(min_x, min(max_x, position["x"]))
    position["y"] = max(min_y, min(max_y, position["y"]))
    # Repelling fields approach their terminal bound asymptotically. Snap only
    # within a quarter pixel so authored end stops remain deterministic without
    # changing the continuous movement profile at gameplay scale.
    bound_epsilon = 0.25
    if position["x"] - min_x <= bound_epsilon:
        position["x"] = min_x
    elif max_x - position["x"] <= bound_epsilon:
        position["x"] = max_x
    if position["y"] - min_y <= bound_epsilon:
        position["y"] = min_y
    elif max_y - position["y"] <= bound_epsilon:
        position["y"] = max_y


def nearest_stop(spec: ObjectSpec, position: dict[str, float]) -> int:
    """Index of the authored stop within the snap radius, else ``-1``."""
    best, found = spec.snap_radius, -1
    for index, (sx, sy) in enumerate(spec.stops):
        distance = math.hypot(position["x"] - sx, position["y"] - sy)
        if distance <= best:
            best, found = distance, index
    return found


def push_objects(positions: Positions, specs: Sequence[ObjectSpec], players: Iterable[object], dt: float,
                 locked: frozenset[str] = frozenset(), solids: Sequence[Solid] = ()) -> None:
    """Move objects that a moving swimmer is touching (JS: velocity * 0.55 / 0.45)."""
    step = max(0.0, min(dt, MAX_STEP_SECONDS))
    for spec in specs:
        if spec.id in locked:
            continue
        pos = positions[spec.id]
        for player in players:
            if player is None or (abs(player.vx) < 1 and abs(player.vy) < 1):
                continue
            touching = (
                player.x < pos["x"] + spec.w / 2 and player.x + player.width > pos["x"] - spec.w / 2
                and player.y < pos["y"] + spec.h / 2 and player.y + player.height > pos["y"] - spec.h / 2
            )
            if not touching:
                continue
            dx = max(-PUSH_SPEED_X, min(PUSH_SPEED_X, player.vx * 0.55)) * step
            dy = max(-PUSH_SPEED_Y, min(PUSH_SPEED_Y, player.vy * 0.45)) * step
            _move_axis(spec, pos, "x", dx, solids)
            _move_axis(spec, pos, "y", dy, solids)
            clamp_to_bounds(spec, pos)


def _move_axis(spec: ObjectSpec, pos: dict[str, float], axis: str, delta: float, solids: Sequence[Solid]) -> None:
    if not delta:
        return
    half_w, half_h = spec.w / 2, spec.h / 2
    min_x, max_x, min_y, max_y = spec.bounds
    steps = max(1, math.ceil(abs(delta) / 8))
    increment = delta / steps
    for _ in range(steps):
        nxt = pos[axis] + increment
        next_x = nxt if axis == "x" else pos["x"]
        next_y = nxt if axis == "y" else pos["y"]
        if next_x < min_x or next_x > max_x or next_y < min_y or next_y > max_y:
            break
        left, right = next_x - half_w, next_x + half_w
        top, bottom = next_y - half_h, next_y + half_h
        old_bottom = pos["y"] + half_h
        blocker = None
        for sx, sy, sw, sh, one_way in solids:
            if not (right > sx and left < sx + sw):
                continue
            if one_way:
                hit = axis == "y" and increment > 0 and old_bottom <= sy and bottom >= sy
            else:
                hit = bottom > sy and top < sy + sh
            if hit:
                blocker = (sx, sy, sw, sh)
                break
        if blocker is not None:
            bx, by, bw, bh = blocker
            if axis == "y" and increment > 0 and old_bottom <= by:
                pos["y"] = by - half_h
            elif axis == "y" and increment < 0 and pos["y"] - half_h >= by + bh:
                pos["y"] = by + bh + half_h
            break
        pos[axis] = nxt


def apply_magnetic_fields(positions: Positions, specs: dict[str, ObjectSpec],
                          active_fields: Iterable[tuple[MagneticFieldSpec, int]], dt: float,
                          solids: Sequence[Solid] = (), locked: frozenset[str] = frozenset()) -> None:
    """Sum every active field, cap the combined step, then move each object.

    ``active_fields`` holds ``(field, polarity)`` pairs whose ``when`` condition is
    already met; polarity 1 attracts, 2 repels, anything else is inert.
    """
    step = max(0.0, min(dt, MAX_STEP_SECONDS))
    if step <= 0:
        return
    totals: dict[str, list[float]] = {}
    for field, polarity in active_fields:
        if polarity not in (1, 2):
            continue
        for object_id in field.object_ids:
            pos = positions.get(object_id)
            if pos is None or object_id in locked:
                continue
            dx, dy = field.x - pos["x"], field.y - pos["y"]
            distance = math.hypot(dx, dy)
            if distance <= 1 or distance >= field.radius:
                continue
            falloff = 1 - distance / field.radius
            travel = min(field.strength * falloff * step, MAX_MAGNETIC_STEP)
            direction = 1 if polarity == 1 else -1
            amount = min(travel, max(0.0, distance - field.stop_radius)) if polarity == 1 else travel
            if amount <= 0:
                continue
            total = totals.setdefault(object_id, [0.0, 0.0])
            total[0] += dx / distance * amount * direction
            total[1] += dy / distance * amount * direction
    for object_id, (dx, dy) in totals.items():
        magnitude = math.hypot(dx, dy)
        scale = MAX_MAGNETIC_STEP / magnitude if magnitude > MAX_MAGNETIC_STEP else 1.0
        spec, pos = specs[object_id], positions[object_id]
        _move_axis(spec, pos, "x", dx * scale, solids)
        _move_axis(spec, pos, "y", dy * scale, solids)


def inside_plate(position: dict[str, float], plate: tuple[float, float, float, float]) -> bool:
    """True when the object centre rests on a pressure plate (centre x, centre y, w, h)."""
    cx, cy, width, height = plate
    return abs(position["x"] - cx) <= width / 2 and abs(position["y"] - cy) <= height / 2


class MovableObjectSet:
    """The movable objects, magnetic fields and positions of one puzzle level."""

    def __init__(self, specs: Iterable[ObjectSpec], fields: Iterable[MagneticFieldSpec] = ()) -> None:
        specs = tuple(specs)
        self.specs = {spec.id: spec for spec in specs}
        self.fields = tuple(fields)
        self.positions: Positions = initial_positions(specs)
        self.ecosystem_velocities: dict[str, list[float]] = {}

    def apply_ecosystem_fields(self, dt: float, fields: Sequence[FieldSpec],
                               source_states: Mapping[str, bool | int | float],
                               solids: Sequence[Solid] = (),
                               locked: frozenset[str] = frozenset()) -> None:
        """Apply shared field acceleration only to explicitly tagged movable objects."""
        step = max(0.0, min(float(dt), MAX_STEP_SECONDS))
        if step <= 0 or not fields:
            return
        targets = tuple(
            FieldTarget(object_id, self.positions[object_id]["x"], self.positions[object_id]["y"],
                        spec.field_response_tags)
            for object_id, spec in self.specs.items()
            if object_id not in locked and spec.field_response_tags
        )
        if not targets:
            return
        occluders = tuple((x, y, width, height) for x, y, width, height, _one_way in solids)
        accelerations = evaluate_fields(fields, targets, source_states=source_states, occluders=occluders)
        for target in targets:
            object_id = target.id
            spec, pos = self.specs[object_id], self.positions[object_id]
            velocity = self.ecosystem_velocities.setdefault(object_id, [0.0, 0.0])
            ax, ay = accelerations.get(object_id, (0.0, 0.0))
            drag = math.exp(-2.2 * step)
            velocity[0] = (velocity[0] + ax * step) * drag
            velocity[1] = (velocity[1] + ay * step) * drag
            speed = math.hypot(*velocity)
            if speed > 180.0:
                velocity[0] *= 180.0 / speed
                velocity[1] *= 180.0 / speed
            _move_axis(spec, pos, "x", velocity[0] * step, solids)
            _move_axis(spec, pos, "y", velocity[1] * step, solids)

    def reset(self) -> None:
        """Restore every movable object to its authored start and clear momentum."""
        self.positions = initial_positions(self.specs.values())
        self.ecosystem_velocities.clear()

    def x(self, object_id: str) -> float:
        return self.positions[object_id]["x"]

    def y(self, object_id: str) -> float:
        return self.positions[object_id]["y"]

    def step(self, dt: float, players: Iterable[object], controls: Mapping[str, object], *,
             field_active=lambda field: True, locked: frozenset[str] = frozenset(),
             solids: Sequence[Solid] = (), ecosystem_fields: Sequence[FieldSpec] = (),
             source_states: Mapping[str, bool | int | float] | None = None) -> dict[str, int]:
        """Push, apply legacy magnets and tagged ecosystem fields, then report resting stops."""
        players = tuple(players)
        push_objects(self.positions, tuple(self.specs.values()), players, dt, locked, solids)
        active = [
            (field, int(controls.get(field.controller_id, 0)))
            for field in self.fields if field_active(field)
        ]
        apply_magnetic_fields(self.positions, self.specs, active, dt, solids, locked)
        self.apply_ecosystem_fields(dt, ecosystem_fields, source_states or {}, solids, locked)
        result: dict[str, int] = {}
        for object_id, spec in self.specs.items():
            clamp_to_bounds(spec, self.positions[object_id])
            result[object_id] = nearest_stop(spec, self.positions[object_id])
        return result
