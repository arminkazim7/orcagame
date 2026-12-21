"""Bounded ray tracing for authored mirrors, prisms, receivers and occluders.

The geometry/state contract mirrors the browser game's LightBeamSystem while
keeping the Pygame renderer's world-space tuple format.
"""
from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any

_EPSILON = 1e-5


def _value(item: Any, key: str, default: Any = None) -> Any:
    if isinstance(item, Mapping):
        return item.get(key, default)
    return getattr(item, key, default)


def _finite_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _same_typed_state(actual: Any, expected: Any) -> bool:
    """Match puzzle states with JavaScript strict-equality semantics."""
    return type(actual) is type(expected) and actual == expected


def _normalize(vector: Any) -> tuple[float, float] | None:
    if isinstance(vector, Mapping):
        x, y = vector.get("x"), vector.get("y")
    elif isinstance(vector, Sequence) and len(vector) >= 2:
        x, y = vector[0], vector[1]
    else:
        return None
    if type(x) not in (int, float) or type(y) not in (int, float):
        return None
    if not math.isfinite(x) or not math.isfinite(y):
        return None
    length = math.hypot(x, y)
    return (x / length, y / length) if length > _EPSILON else None


def _ray_rectangle(
    origin: tuple[float, float],
    direction: tuple[float, float],
    rectangle: Any,
) -> float | None:
    x_value = _value(rectangle, "x")
    y_value = _value(rectangle, "y")
    width_value = _value(rectangle, "w", _value(rectangle, "width", 0.0))
    height_value = _value(rectangle, "h", _value(rectangle, "height", 0.0))
    if (not all(_finite_number(value) for value in (x_value, y_value, width_value, height_value))
            or width_value <= 0 or height_value <= 0):
        return None
    x, y = float(x_value), float(y_value)
    width, height = float(width_value), float(height_value)
    near, far = 0.0, math.inf
    for position, velocity, minimum, maximum in (
        (origin[0], direction[0], x, x + width),
        (origin[1], direction[1], y, y + height),
    ):
        if abs(velocity) < _EPSILON:
            if position < minimum or position > maximum:
                return None
            continue
        first = (minimum - position) / velocity
        second = (maximum - position) / velocity
        if first > second:
            first, second = second, first
        near = max(near, first)
        far = min(far, second)
        if near > far:
            return None
    return max(_EPSILON, near) if far > _EPSILON else None


def _ray_circle(
    origin: tuple[float, float],
    direction: tuple[float, float],
    circle: Any,
) -> float | None:
    x_value, y_value = _value(circle, "x"), _value(circle, "y")
    radius_value = _value(circle, "radius", 24.0)
    if (not all(_finite_number(value) for value in (x_value, y_value, radius_value))
            or radius_value <= 0):
        return None
    cx, cy, radius = float(x_value), float(y_value), float(radius_value)
    offset_x, offset_y = cx - origin[0], cy - origin[1]
    projection = offset_x * direction[0] + offset_y * direction[1]
    if projection <= _EPSILON:
        return None
    perpendicular_sq = offset_x * offset_x + offset_y * offset_y - projection * projection
    radius_sq = radius * radius
    if perpendicular_sq > radius_sq:
        return None
    half_chord = math.sqrt(max(0.0, radius_sq - perpendicular_sq))
    distance = projection - half_chord
    if distance <= _EPSILON:
        distance = projection + half_chord
    return distance if distance > _EPSILON else None


def _valid_prism(prism: Any) -> bool:
    outputs = _value(prism, "outputs", None)
    if not isinstance(outputs, (list, tuple)) or not 2 <= len(outputs) <= 4:
        return False
    if not isinstance(_value(prism, "id"), str):
        return False
    for key in ("x", "y", "radius"):
        number = _value(prism, key, 22.0 if key == "radius" else math.nan)
        if type(number) not in (int, float) or not math.isfinite(number):
            return False
        if key == "radius" and number <= 0:
            return False
    for output in outputs:
        angle = _value(output, "angle", math.nan)
        colour = _value(output, "color", None)
        if (type(angle) not in (int, float) or not math.isfinite(angle)
                or not isinstance(colour, str) or not colour):
            return False
        intensity = _value(output, "intensity", 1.0)
        if type(intensity) not in (int, float) or not math.isfinite(intensity):
            return False
    return True


def _state_requirements_met(requirements: Any, states: Mapping[str, Any]) -> bool:
    if not isinstance(requirements, (list, tuple)):
        return True
    return all(
        isinstance(item, Mapping)
        and isinstance(_value(item, "id", _value(item, "device_id", None)), str)
        and _same_typed_state(
            states.get(str(_value(item, "id", _value(item, "device_id", "")))),
            _value(item, "state", True),
        )
        for item in requirements
    )


def _network_with_state_effects(
    network: Mapping[str, Any], states: Mapping[str, Any],
) -> dict[str, Any]:
    """Apply declarative source/mirror/receiver effects to a copy of the graph."""
    result = dict(network)
    collections = {
        "source": "sources", "mirror": "mirrors", "receiver": "receivers",
    }
    copied = {
        key: [dict(item) for item in network.get(key, ())
              if isinstance(item, Mapping)]
        for key in collections.values()
    }
    for effect in network.get("effects", ()):
        if not isinstance(effect, Mapping) or not _state_requirements_met(effect.get("when", ()), states):
            continue
        target_type = effect.get("target")
        collection = collections.get(target_type)
        target_id = effect.get("target_id", effect.get("id"))
        if collection is None or not isinstance(target_id, str):
            continue
        target = next((item for item in copied[collection]
                       if item.get("id", item.get("deviceId")) == target_id), None)
        if target is None:
            continue
        action = effect.get("action")
        if action in {"enable", "disable"}:
            target["enabled"] = action == "enable"
        elif action == "set_normal" and target_type == "mirror":
            normal = effect.get("normal")
            if isinstance(normal, (list, tuple)) and len(normal) == 2 and all(_finite_number(v) for v in normal):
                target["normal_override"] = list(normal)
        elif action == "clear_normal" and target_type == "mirror":
            target.pop("normal_override", None)
    result.update(copied)
    return result


def trace_light_network(
    network: Mapping[str, Any] | None,
    states: Mapping[str, Any],
    obstacles: Sequence[Any] = (),
) -> dict[str, list[dict[str, Any]]]:
    """Trace bounded light rays and return segments plus derived receiver state."""
    if not isinstance(network, Mapping):
        return {"segments": [], "receivers": []}
    network = _network_with_state_effects(network, states)

    mirrors: list[dict[str, Any]] = []
    raw_mirrors = network.get("mirrors", ())
    for definition in raw_mirrors if isinstance(raw_mirrors, (list, tuple)) else ():
        device_id = _value(definition, "deviceId", "")
        x_value, y_value = _value(definition, "x"), _value(definition, "y")
        radius_value = _value(definition, "radius", 26.0)
        if (not isinstance(device_id, str)
                or not all(_finite_number(value) for value in (x_value, y_value, radius_value))
                or radius_value <= 0):
            continue
        state = states.get(device_id, 0)
        normals = _value(definition, "normals", ())
        if not isinstance(normals, (list, tuple)):
            normals = ()
        normal = None
        override = _value(definition, "normal_override", None)
        if isinstance(override, (list, tuple)) and len(override) == 2:
            normal = _normalize(override)
        elif type(state) is int and 0 <= state < len(normals):
            normal = _normalize(normals[state])
        mirrors.append({
            "definition": definition,
            "device_id": device_id,
            "normal": normal,
            "x": float(x_value),
            "y": float(y_value),
            "radius": float(radius_value),
        })

    prisms = list(network.get("prisms", ())) if isinstance(network.get("prisms", ()), (list, tuple)) else []
    receivers = []
    raw_receivers = network.get("receivers", ())
    if isinstance(raw_receivers, (list, tuple)):
        for receiver in raw_receivers:
            if not isinstance(receiver, Mapping):
                continue
            x_value, y_value = receiver.get("x"), receiver.get("y")
            radius_value = receiver.get("radius", 24.0)
            if (not isinstance(receiver.get("id"), str)
                    or not all(_finite_number(value) for value in (x_value, y_value, radius_value))
                    or radius_value <= 0):
                continue
            receivers.append({
                **dict(receiver),
                "active": False,
                "enabled": receiver.get("enabled", True) is not False
                    and _state_requirements_met(receiver.get("requires", ()), states),
            })
    requested_segments = network.get("maxSegments", 64)
    max_segments = max(1, min(128, int(requested_segments))) if type(requested_segments) in (int, float) and math.isfinite(requested_segments) else 64
    requested_bounces = network.get("maxBounces", len(mirrors) + len(prisms) + 1)
    max_bounces = max(0, min(32, int(requested_bounces))) if type(requested_bounces) is int else len(mirrors) + len(prisms) + 1

    pending: list[dict[str, Any]] = []
    raw_sources = network.get("sources", ())
    for source in raw_sources if isinstance(raw_sources, (list, tuple)) else ():
        if _value(source, "enabled", True) is False:
            continue
        requirements = _value(source, "requires", ())
        if isinstance(requirements, (list, tuple)) and any(
            not isinstance(requirement, Mapping)
            or not _same_typed_state(
                states.get(str(_value(requirement, "id", ""))),
                _value(requirement, "state", True),
            )
            for requirement in requirements
        ):
            continue
        direction = _normalize(_value(source, "direction"))
        remaining = _value(source, "maxDistance", network.get("maxDistance", 5000.0))
        sx, sy = _value(source, "x"), _value(source, "y")
        if (direction is None or type(sx) not in (int, float) or type(sy) not in (int, float)
                or not math.isfinite(sx) or not math.isfinite(sy)
                or type(remaining) not in (int, float) or not math.isfinite(remaining) or remaining <= _EPSILON):
            continue
        intensity = _value(source, "intensity", 1.0)
        intensity = max(0.0, min(1.0, float(intensity))) if type(intensity) in (int, float) and math.isfinite(intensity) else 1.0
        harmful = _value(source, "harmful", False) is True
        raw_hazard_width = _value(source, "hazardWidth", 18.0)
        hazard_width = (
            max(6.0, min(48.0, float(raw_hazard_width)))
            if _finite_number(raw_hazard_width) else 18.0
        )
        pending.append({
            "origin": (float(sx), float(sy)),
            "direction": direction,
            "remaining": float(remaining),
            "colour": _value(source, "color", "#9feaff"),
            "intensity": intensity,
            "last_mirror": None,
            "last_prism": None,
            "bounces": 0,
            "source": _value(source, "id", "light"),
            "harmful": harmful,
            "hazard_id": _value(source, "id") if harmful else None,
            "hazard_width": hazard_width,
        })

    segments: list[dict[str, Any]] = []
    while pending and len(segments) < max_segments:
        ray = pending.pop(0)
        origin = ray["origin"]
        direction = ray["direction"]
        remaining = ray["remaining"]
        last_mirror = ray["last_mirror"]
        last_prism = ray["last_prism"]
        bounces = ray["bounces"]

        while remaining > _EPSILON and len(segments) < max_segments:
            nearest: tuple[float, str, Any] | None = None

            def consider(distance: float | None, kind: str, item: Any) -> None:
                nonlocal nearest
                if distance is None or distance > remaining:
                    return
                if (nearest is None or distance < nearest[0] - _EPSILON
                        or (abs(distance - nearest[0]) <= _EPSILON and kind == "prism")):
                    nearest = (distance, kind, item)

            raw_obstacles = obstacles if isinstance(obstacles, (list, tuple)) else ()
            for obstacle in raw_obstacles:
                if _value(obstacle, "blocksLight", _value(obstacle, "blocks_light", True)) is False:
                    continue
                consider(_ray_rectangle(origin, direction, obstacle), "obstacle", obstacle)

            for mirror in mirrors:
                if mirror["normal"] is None or mirror["device_id"] == last_mirror:
                    continue
                consider(_ray_circle(origin, direction, mirror), "mirror", mirror)

            for prism in prisms:
                if not _valid_prism(prism) or _value(prism, "id") == last_prism:
                    continue
                consider(_ray_circle(origin, direction, prism), "prism", prism)

            for receiver in receivers:
                if receiver["active"] or not receiver["enabled"]:
                    continue
                consider(_ray_circle(origin, direction, receiver), "receiver", receiver)

            distance, hit_type, item = (
                (nearest[0], nearest[1], nearest[2]) if nearest is not None
                else (remaining, "range", None)
            )
            end = (origin[0] + direction[0] * distance, origin[1] + direction[1] * distance)
            segments.append({
                "source": ray["source"],
                "sourceId": ray["source"],
                "from": origin,
                "to": end,
                "hit_type": hit_type,
                "hit_id": (_value(item, "id", _value(item, "device_id")) if item is not None else None),
                "colour": ray["colour"],
                "intensity": ray["intensity"],
                "harmful": ray["harmful"],
                "hazard_id": ray["hazard_id"],
                "width": ray["hazard_width"] if ray["harmful"] else 4.0,
            })
            remaining -= distance

            if nearest is None or hit_type == "obstacle":
                break
            if hit_type == "receiver":
                required_colour = _value(item, "color")
                colour_match = (
                    required_colour is None or required_colour == ray["colour"]
                    or (isinstance(required_colour, (list, tuple)) and ray["colour"] in required_colour)
                )
                if colour_match:
                    item["active"] = True
                break
            if bounces >= max_bounces:
                break

            if hit_type == "mirror":
                nx, ny = item["normal"]
                dot = direction[0] * nx + direction[1] * ny
                direction = _normalize((direction[0] - 2 * dot * nx, direction[1] - 2 * dot * ny))
                if direction is None:
                    break
                origin = (end[0] + direction[0] * 0.05, end[1] + direction[1] * 0.05)
                remaining = max(0.0, remaining - 0.05)
                last_mirror = item["device_id"]
                bounces += 1
                continue

            prism = item
            branch_remaining = max(0.0, remaining - 0.05)
            for output in _value(prism, "outputs", ()):
                branch_direction = _normalize((
                    direction[0] * math.cos(float(_value(output, "angle")))
                    - direction[1] * math.sin(float(_value(output, "angle"))),
                    direction[0] * math.sin(float(_value(output, "angle")))
                    + direction[1] * math.cos(float(_value(output, "angle"))),
                ))
                if branch_direction is None or branch_remaining <= _EPSILON:
                    continue
                branch_intensity = _value(output, "intensity", 1.0 / len(prism["outputs"]))
                branch_intensity = max(0.0, min(1.0, float(branch_intensity))) if type(branch_intensity) in (int, float) and math.isfinite(branch_intensity) else 1.0 / len(prism["outputs"])
                if len(segments) + len(pending) >= max_segments:
                    continue
                pending.append({
                    **ray,
                    "origin": (end[0] + branch_direction[0] * 0.05, end[1] + branch_direction[1] * 0.05),
                    "direction": branch_direction,
                    "remaining": branch_remaining,
                    "colour": _value(output, "color"),
                    "intensity": ray["intensity"] * branch_intensity,
                    "last_mirror": None,
                    "last_prism": _value(prism, "id"),
                    "bounces": bounces + 1,
                })
            break

    return {"segments": segments, "receivers": receivers}
