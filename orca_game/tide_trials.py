"""Deterministic daily Tide Trials with validated arenas and solver-proof generation.

Requirements: OG-TIDE-001, OG-TIDE-002, OG-TIDE-003, OG-TIDE-004, OG-TIDE-005, OG-TIDE-006.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
import math
import re

TIERS = ("easy", "medium", "hard")
REALMS = (
    {"id": "coral-coast", "name": "Coral Coast", "level": 2, "accent": "#ff9b83"},
    {"id": "sunken-ruins", "name": "Sunken Ruins", "level": 4, "accent": "#e9c27c"},
    {"id": "deep-sea-trench", "name": "Deep Sea Trench", "level": 7, "accent": "#b79aff"},
    {"id": "kelp-forest", "name": "Kelp Forest", "level": 11, "accent": "#8fdb9b"},
    {"id": "arctic-ice-shelf", "name": "Arctic Ice Shelf", "level": 13, "accent": "#a8e8f4"},
    {"id": "hadal-depths", "name": "Hadal Depths", "level": 17, "accent": "#66d9d0"},
    {"id": "nordic-realms", "name": "Nordic Realms", "level": 20, "accent": "#c7d7ff"},
)
_CODES = {"easy": "E", "medium": "M", "hard": "H"}
_FROM_CODE = {value: key for key, value in _CODES.items()}


def _finite_number(value) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _hash_seed(value: str) -> int:
    result = 2166136261
    for char in value:
        result ^= ord(char)
        result = (result * 16777619) & 0xFFFFFFFF
    return result or 0x6D2B79F5


def _random(seed: int):
    state = seed & 0xFFFFFFFF or 0x6D2B79F5
    while True:
        state ^= (state << 13) & 0xFFFFFFFF
        state ^= state >> 17
        state ^= (state << 5) & 0xFFFFFFFF
        state &= 0xFFFFFFFF
        yield state / 4294967296


def _valid_date(value: str) -> str:
    try:
        parsed = date.fromisoformat(value)
    except (TypeError, ValueError) as error:
        raise ValueError("Tide Trials date must be a real YYYY-MM-DD date") from error
    if parsed.isoformat() != value:
        raise ValueError("Tide Trials date must use YYYY-MM-DD")
    return value


def _base36(value: int) -> str:
    alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if value == 0:
        return "0"
    digits = []
    while value:
        value, remainder = divmod(value, 36)
        digits.append(alphabet[remainder])
    return "".join(reversed(digits))



TRIAL_WIDTH, TRIAL_HEIGHT = 960, 840
SOLUTION_BOUNDS = {"easy": (2, 5), "medium": (3, 7), "hard": (3, 9)}


def _build_puzzle(tier, realm, variant):
    x = lambda value: value + variant * 14
    puzzle = {"realmId": realm["id"], "realmName": realm["name"], "devices": [], "required": []}
    if tier == "easy":
        puzzle.update({"id": "tide-trial-current-switch", "title": "Wake the Tide Lantern"})
        puzzle["devices"] = [
            {"id": "current-switch", "type": "toggle", "x": x(310), "y": 350, "label": "Current switch"},
            {"id": "tide-lantern", "type": "activate", "x": x(650), "y": 350, "label": "Tide lantern",
             "requiresDevices": [{"deviceId": "current-switch", "value": True}]},
        ]
        puzzle["required"] = [{"deviceId": "current-switch", "value": True}, {"deviceId": "tide-lantern", "value": True}]
    elif tier == "medium":
        puzzle.update({"id": "tide-trial-resonance-sequence", "title": "Answer the Resonance",
                       "sequence": ["low-resonator", "high-resonator"]})
        puzzle["devices"] = [
            {"id": "low-resonator", "type": "activate", "x": x(230), "y": 350, "label": "Low resonator"},
            {"id": "high-resonator", "type": "activate", "x": x(480), "y": 350, "label": "High resonator"},
            {"id": "tide-gate", "type": "activate", "x": x(730), "y": 350, "label": "Tide gate", "requiresSequence": True},
        ]
        puzzle["required"] = [{"deviceId": "low-resonator", "value": True}, {"deviceId": "high-resonator", "value": True}, {"deviceId": "tide-gate", "value": True}]
    else:
        puzzle.update({"id": "tide-trial-echo-cradles", "title": "Carry the Echo Core"})
        puzzle["devices"] = [
            {"id": "echo-core", "type": "move", "x": x(220), "y": 350, "label": "Echo core", "positions": 3,
             "pushable": True, "magnetic": True, "w": 56, "h": 46,
             "stops": [{"x": x(220), "y": 350}, {"x": x(450), "y": 350}, {"x": x(680), "y": 350}],
             "bounds": {"minX": 120, "maxX": 840, "minY": 310, "maxY": 390}},
            {"id": "west-cradle", "type": "plate", "x": x(450), "y": 350, "label": "First echo cradle", "w": 100, "h": 62, "linkedObject": "echo-core", "latch": True},
            {"id": "east-cradle", "type": "plate", "x": x(680), "y": 350, "label": "Second echo cradle", "w": 100, "h": 62, "linkedObject": "echo-core", "latch": True},
            {"id": "echo-switch", "type": "toggle", "x": x(790), "y": 350, "label": "Wake the echo switch"},
            {"id": "echo-gate", "type": "activate", "x": x(840), "y": 350, "label": "Echo gate",
             "requiresDevices": [{"deviceId": "west-cradle", "value": True}, {"deviceId": "east-cradle", "value": True}, {"deviceId": "echo-switch", "value": True}]},
        ]
        puzzle["required"] = [{"deviceId": "echo-core", "value": 2}, {"deviceId": "west-cradle", "value": True},
                              {"deviceId": "east-cradle", "value": True}, {"deviceId": "echo-switch", "value": True},
                              {"deviceId": "echo-gate", "value": True}]
    return puzzle



def _display_devices(puzzle):
    return [{
        "id": item["id"], "label": item["label"],
        "kind": ("core" if item["type"] == "move" else "cradle" if item["type"] == "plate"
                 else "switch" if item["type"] == "toggle" else "lantern" if item["id"] == "tide-lantern"
                 else "resonator" if item["id"] in ("low-resonator", "high-resonator") else "gate"),
        "x": item["x"] / TRIAL_WIDTH, "y": item["y"],
        "requires": [req["deviceId"] for req in item.get("requiresDevices", [])],
    } for item in puzzle["devices"]]

def _create_layout():
    return {"width": 960, "height": 840,
            "platforms": [{"id": "tide-trial-floor", "x": 0, "y": 480, "w": 960, "h": 360, "oneWay": False}],
            "hazards": [], "start": {"x": 72, "y": 420},
            "exit": {"x": 900, "y": 412, "w": 34, "h": 52}}


def _rect(device):
    w = device.get("w", 100 if device.get("type") == "plate" else 42)
    h = device.get("h", 62 if device.get("type") == "plate" else 42)
    return (device["x"] - w / 2, device["y"] - h / 2, w, h)


def _overlap(a, b):
    return a[0] < b[0] + b[2] and a[0] + a[2] > b[0] and a[1] < b[1] + b[3] and a[1] + a[3] > b[1]


def validate_tide_trial_layout(config, layout):
    errors = []
    if not isinstance(config, dict) or not isinstance(config.get("devices"), list) or not 2 <= len(config["devices"]) <= 12:
        return False, ["Puzzle must contain between 2 and 12 devices"]
    if (not isinstance(layout, dict) or layout.get("width") != 960 or layout.get("height") != 840
            or not isinstance(layout.get("platforms"), list) or not 1 <= len(layout["platforms"]) <= 32
            or not isinstance(layout.get("hazards"), list) or len(layout["hazards"]) > 16
            or not isinstance(layout.get("start"), dict) or not isinstance(layout.get("exit"), dict)):
        return False, ["Layout dimensions or geometry are invalid"]
    for field in ("platforms", "hazards"):
        for rect in layout[field]:
            if (not isinstance(rect, dict) or not all(type(rect.get(k)) in (int, float) and math.isfinite(rect[k]) for k in ("x", "y", "w", "h"))
                    or rect["w"] <= 0 or rect["h"] <= 0 or rect["x"] < 0 or rect["y"] < 0
                    or rect["x"] + rect["w"] > 960 or rect["y"] + rect["h"] > 840):
                errors.append("Invalid or out-of-bounds arena rectangle")
    if errors:
        return False, errors
    ids = set()
    for device in config["devices"]:
        if not isinstance(device, dict) or not isinstance(device.get("id"), str) or not device["id"] or device["id"] in ids:
            errors.append("Device IDs must be unique non-empty strings")
            continue
        ids.add(device["id"])
        if (not all(type(device.get(k)) in (int, float) and math.isfinite(device[k]) for k in ("x", "y"))
                or not 54 <= device["x"] <= 906 or not 48 <= device["y"] <= 720
                or (device.get("w") is not None and (type(device["w"]) not in (int, float) or not math.isfinite(device["w"]) or not 0 < device["w"] <= 220))
                or (device.get("h") is not None and (type(device["h"]) not in (int, float) or not math.isfinite(device["h"]) or not 0 < device["h"] <= 160))):
            errors.append("Device is outside the safe playfield")
            continue
        box = _rect(device)
        if any(_overlap(box, (r["x"], r["y"], r["w"], r["h"])) for r in layout["hazards"]):
            errors.append("Device intersects a hazard")
        if any(_overlap(box, (r["x"], r["y"], r["w"], r["h"])) for r in layout["platforms"]):
            errors.append("Device intersects solid platform geometry")
    if errors:
        return False, errors
    required = config.get("required")
    if not isinstance(required, list) or not required or len(required) > 12 or any(not isinstance(item, dict) or item.get("deviceId") not in ids for item in required):
        errors.append("Required objectives must reference known devices")
    sequence = config.get("sequence")
    if sequence is not None and (not isinstance(sequence, list) or len(sequence) > 12 or any(i not in ids for i in sequence) or len(set(sequence)) != len(sequence)):
        errors.append("Sequence must contain unique known device IDs")
    for device in config["devices"]:
        reqs = device.get("requiresDevices")
        if reqs is not None and (not isinstance(reqs, list) or any(not isinstance(i, dict) or i.get("deviceId") not in ids for i in reqs)):
            errors.append("Device has an invalid prerequisite reference")
        if device.get("type") == "plate":
            linked = device.get("linkedObjects", [device.get("linkedObject")] if device.get("linkedObject") else [])
            if not isinstance(linked, list) or any(item not in ids for item in linked):
                errors.append("Plate links to an unknown object")
    if errors:
        return False, errors
    for index, left in enumerate(config["devices"]):
        for right in config["devices"][index + 1:]:
            left_links = left.get("linkedObjects", [left.get("linkedObject")] if left.get("linkedObject") else [])
            right_links = right.get("linkedObjects", [right.get("linkedObject")] if right.get("linkedObject") else [])
            linked = ((left.get("type") == "plate" and right["id"] in left_links)
                      or (right.get("type") == "plate" and left["id"] in right_links))
            if _overlap(_rect(left), _rect(right)) and not linked:
                errors.append("Unlinked devices overlap")
    start = layout["start"]
    exit_data = layout["exit"]
    start_values = (start.get("x"), start.get("y"))
    exit_values = (exit_data.get("x"), exit_data.get("y"), exit_data.get("w", 36), exit_data.get("h", 52))
    if (not all(type(value) in (int, float) and math.isfinite(value) for value in start_values + exit_values)
            or exit_values[2] <= 0 or exit_values[3] <= 0):
        return False, errors + ["Start or exit geometry is invalid"]
    start_box = (start_values[0], start_values[1] - 12, 56, 54)
    exit_box = exit_values
    if (start_box[0] < 0 or start_box[1] < 0 or start_box[0] + start_box[2] > 960 or start_box[1] + start_box[3] > 840
            or exit_box[0] < 0 or exit_box[1] < 0 or exit_box[0] + exit_box[2] > 960 or exit_box[1] + exit_box[3] > 840):
        errors.append("Start or exit is outside the playfield")
    if any(_overlap(start_box, (r["x"], r["y"], r["w"], r["h"])) or _overlap(exit_box, (r["x"], r["y"], r["w"], r["h"])) for r in layout["hazards"]):
        errors.append("Start or exit intersects a hazard")
    if any(_overlap(_rect(d), start_box) or _overlap(_rect(d), exit_box) for d in config["devices"]):
        errors.append("A device overlaps the start or exit")
    if abs(exit_values[0] - start_values[0]) < 400:
        errors.append("Start and exit must be meaningfully separated")
    if not any(start_values[0] >= p["x"] and start_values[0] <= p["x"] + p["w"] and abs(start_values[1] + 24 - p["y"]) <= 48 for p in layout["platforms"]):
        errors.append("Start has no nearby supporting platform")
    if not any(exit_values[0] >= p["x"] and exit_values[0] <= p["x"] + p["w"] and abs(exit_values[1] + 26 - p["y"]) <= 64 for p in layout["platforms"]):
        errors.append("Exit has no nearby supporting platform")
    return not errors, errors

def generate_tide_trial(tier: str = "easy", trial_date: str | None = None, seed: int | None = None) -> dict:
    """Generate a deterministic arena, validate it, solve it, and replay the proof."""
    if type(tier) is not str or tier not in TIERS:
        raise ValueError("Tide Trials tier must be easy, medium or hard")
    if seed is None:
        normalized = _valid_date(datetime.now(timezone.utc).date().isoformat() if trial_date is None else trial_date)
        daily_seed = _hash_seed(normalized)
    else:
        daily_seed = seed
        normalized = _valid_date(trial_date) if trial_date is not None else None
        if normalized is not None and _hash_seed(normalized) != daily_seed:
            raise ValueError("Tide Trials date and explicit seed must identify the same daily challenge.")
    if type(daily_seed) is not int or not 0 <= daily_seed <= 0xFFFFFFFF:
        raise ValueError("Tide Trials seed must be an unsigned 32-bit integer")
    rng = _random(_hash_seed(f"{daily_seed}:{tier}"))
    selected_realm = REALMS[int(next(rng) * len(REALMS))]
    realm = {key: selected_realm[key] for key in ("id", "name", "accent", "level")}
    variant = int(next(rng) * 4)
    puzzle = _build_puzzle(tier, realm, variant)
    layout = _create_layout()
    devices = _display_devices(puzzle)
    code = f"TT1-{_base36(daily_seed)}-{_CODES[tier]}"
    trial = {
        "id": f"tide-{_base36(daily_seed).lower()}-{_CODES[tier]}",
        "date": normalized, "seed": daily_seed, "tier": tier, "realm": dict(realm),
        "variant": variant, "title": puzzle["title"], "template_id": puzzle["id"],
        "puzzle": puzzle, "layout": layout, "devices": devices,
        "sequence": list(puzzle.get("sequence", [])), "share_code": code, "shareCode": code,
    }
    valid, errors = validate_tide_trial_layout(puzzle, layout)
    if not valid:
        raise ValueError("Generated Tide Trial layout failed validation: " + "; ".join(errors))
    valid, reason = validate_tide_trial(trial)
    if not valid:
        raise ValueError("Generated Tide Trial failed validation: " + reason)
    actions = solve_tide_trial(trial)
    replay = replay_tide_trial_solution(trial, actions)
    if not replay["solved"]:
        raise ValueError("Generated Tide Trial failed independent solution replay")
    trial["solution"] = {"verified": True, "replayed": True, "actions": actions, "length": len(actions)}
    return trial


def validate_tide_trial(trial: dict) -> tuple[bool, str]:
    """Validate metadata, template references, objective order and arena geometry."""
    required_fields = {
        "id", "date", "seed", "tier", "realm", "variant", "title", "template_id",
        "puzzle", "layout", "devices", "sequence", "share_code", "shareCode",
    }
    if (
        not isinstance(trial, dict)
        or not required_fields.issubset(trial)
        or not set(trial).issubset(required_fields | {"solution"})
        or type(trial.get("tier")) is not str or trial.get("tier") not in TIERS
    ):
        return False, "Unknown Tide Trial tier or metadata schema."
    if not isinstance(trial.get("realm"), dict) or trial["realm"].get("id") not in {item["id"] for item in REALMS}:
        return False, "Trial realm is not supported."
    if type(trial.get("seed")) is not int or not 0 <= trial["seed"] <= 0xFFFFFFFF:
        return False, "Trial seed is invalid."
    if type(trial.get("variant")) is not int or not 0 <= trial["variant"] <= 3:
        return False, "Trial visual variant is invalid."
    expected_rng = _random(_hash_seed(f"{trial['seed']}:{trial['tier']}"))
    expected_realm = REALMS[int(next(expected_rng) * len(REALMS))]
    expected_variant = int(next(expected_rng) * 4)
    expected_realm = {key: expected_realm[key] for key in ("id", "name", "accent", "level")}
    if trial["realm"] != expected_realm or trial["variant"] != expected_variant:
        return False, "Realm or variant does not match the deterministic seed stream."
    expected_code = f"TT1-{_base36(trial['seed'])}-{_CODES[trial['tier']]}"
    if trial.get("share_code") != expected_code or trial.get("shareCode") != expected_code:
        return False, "Tide Trial share code is inconsistent."
    if trial.get("id") != f"tide-{_base36(trial['seed']).lower()}-{_CODES[trial['tier']]}":
        return False, "Tide Trial identifier is inconsistent."
    if trial.get("date") is not None:
        try:
            if _hash_seed(_valid_date(trial["date"])) != trial["seed"]:
                return False, "UTC date does not match the daily seed."
        except (TypeError, ValueError):
            return False, "Tide Trial date is invalid."
    puzzle, layout = trial.get("puzzle"), trial.get("layout")
    if not isinstance(puzzle, dict) or puzzle.get("id") != trial.get("template_id"):
        return False, "Trial puzzle template is missing or inconsistent."
    if trial.get("title") != puzzle.get("title"):
        return False, "Trial title does not match the authored puzzle template."
    if puzzle.get("realmId") != trial["realm"]["id"]:
        return False, "Trial puzzle realm does not match challenge metadata."
    if puzzle != _build_puzzle(trial["tier"], trial["realm"], trial["variant"]):
        return False, "Puzzle template, device geometry or objective prerequisites differ from the authored tier template."
    if layout != _create_layout():
        return False, "Trial arena geometry differs from the supported layout."
    valid, errors = validate_tide_trial_layout(puzzle, layout)
    if not valid:
        return False, errors[0]
    expected_ids = {
        "easy": {"current-switch", "tide-lantern"},
        "medium": {"low-resonator", "high-resonator", "tide-gate"},
        "hard": {"echo-core", "west-cradle", "east-cradle", "echo-switch", "echo-gate"},
    }[trial["tier"]]
    if {item["id"] for item in puzzle["devices"]} != expected_ids:
        return False, "Puzzle devices do not match the selected tier."
    expected_sequence = ["low-resonator", "high-resonator"] if trial["tier"] == "medium" else []
    if puzzle.get("sequence", []) != expected_sequence or trial.get("sequence", []) != expected_sequence:
        return False, "Trial sequence does not match its tier."
    display_devices = trial.get("devices")
    if not isinstance(display_devices, list) or display_devices != _display_devices(puzzle):
        return False, "Display devices do not match the puzzle template or normalized geometry."
    if "solution" in trial:
        solution = trial["solution"]
        minimum, maximum = SOLUTION_BOUNDS[trial["tier"]]
        if (
            not isinstance(solution, dict) or set(solution) != {"verified", "replayed", "actions", "length"}
            or type(solution["verified"]) is not bool or solution["verified"] is not True
            or type(solution["replayed"]) is not bool or solution["replayed"] is not True
            or not isinstance(solution["actions"], list)
            or type(solution["length"]) is not int
            or solution["length"] != len(solution["actions"])
            or not minimum <= solution["length"] <= maximum
        ):
            return False, "Tide Trial solver proof metadata is invalid."
        for action in solution["actions"]:
            if (
                not isinstance(action, dict)
                or action.get("type") not in ("interact", "push")
                or type(action.get("deviceId")) is not str
                or (action["type"] == "interact" and set(action) != {"type", "deviceId"})
                or action["deviceId"] not in expected_ids
                or (action["type"] == "push" and (
                    set(action) != {"type", "deviceId", "targetState"}
                    or action["deviceId"] != "echo-core"
                    or type(action["targetState"]) is not int or action["targetState"] not in (1, 2)
                ))
            ):
                return False, "Tide Trial solver proof contains an invalid action."
        solver_state = _initial_solver_state(trial["tier"])
        for action in solution["actions"]:
            solver_state = _solver_step(trial["tier"], solver_state, action)
            if solver_state is None:
                return False, "Tide Trial solver proof contains an impossible action."
        goal = (
            (trial["tier"] == "easy" and solver_state == (True, True))
            or (trial["tier"] == "medium" and solver_state[:3] == (True, True, True))
            or (trial["tier"] == "hard" and solver_state == (2, True, True, True, True))
        )
        if not goal:
            return False, "Tide Trial solver proof does not reach the objective."
    return True, ""


def _initial_solver_state(tier):
    if tier == "easy":
        return (False, False)
    if tier == "medium":
        return (False, False, False, 0)
    return (0, False, False, False, False)


def _solver_step(tier, state, action):
    if tier == "easy":
        switch, lantern = state
        if action == {"type": "interact", "deviceId": "current-switch"} and not switch:
            return (True, lantern)
        if action == {"type": "interact", "deviceId": "tide-lantern"} and switch and not lantern:
            return (switch, True)
    elif tier == "medium":
        low, high, gate, progress = state
        if action == {"type": "interact", "deviceId": "low-resonator"} and progress == 0:
            return (True, high, gate, 1)
        if action == {"type": "interact", "deviceId": "high-resonator"} and progress == 1:
            return (low, True, gate, 2)
        if action == {"type": "interact", "deviceId": "tide-gate"} and progress == 2:
            return (low, high, True, progress)
    else:
        core, west, east, switch, gate = state
        if action.get("type") == "push" and action.get("deviceId") == "echo-core":
            target = action.get("targetState")
            if target == core + 1 and target in (1, 2):
                return (target, west or target == 1, east or target == 2, switch, gate)
        if action == {"type": "interact", "deviceId": "echo-switch"} and not switch:
            return (core, west, east, True, gate)
        if action == {"type": "interact", "deviceId": "echo-gate"} and west and east and switch and not gate:
            return (core, west, east, switch, True)
    return None


def solve_tide_trial(trial, max_states=50000, max_depth=16):
    """Bounded breadth-first search over the same authored trial primitives."""
    if (
        type(max_states) is not int or not 1 <= max_states <= 100000
        or type(max_depth) is not int or not 1 <= max_depth <= 32
    ):
        raise ValueError("Tide Trial solver bounds must be positive bounded integers.")
    valid, reason = validate_tide_trial(trial)
    if not valid:
        raise ValueError("Invalid Tide Trial: " + reason)
    tier = trial["tier"]
    start = _initial_solver_state(tier)
    queue = [(start, [])]
    visited = {start}
    cursor = 0
    while cursor < len(queue) and len(visited) <= max_states:
        state, actions = queue[cursor]
        cursor += 1
        goal = ((tier == "easy" and state == (True, True)) or
                (tier == "medium" and state[:3] == (True, True, True)) or
                (tier == "hard" and state == (2, True, True, True, True)))
        if goal:
            minimum, maximum = SOLUTION_BOUNDS[tier]
            if not minimum <= len(actions) <= maximum:
                raise ValueError("Tide Trial solution is outside its tier bounds")
            return actions
        if len(actions) >= max_depth:
            continue
        if tier == "easy":
            candidates = [{"type": "interact", "deviceId": key} for key in ("current-switch", "tide-lantern")]
        elif tier == "medium":
            candidates = [{"type": "interact", "deviceId": key} for key in ("low-resonator", "high-resonator", "tide-gate")]
        else:
            candidates = [
                {"type": "push", "deviceId": "echo-core", "targetState": 1},
                {"type": "push", "deviceId": "echo-core", "targetState": 2},
                {"type": "interact", "deviceId": "echo-switch"},
                {"type": "interact", "deviceId": "echo-gate"},
            ]
        for action in candidates:
            next_state = _solver_step(tier, state, action)
            if next_state is not None and next_state not in visited:
                if len(visited) >= max_states:
                    raise ValueError("Tide Trial solver exhausted its bounded search")
                visited.add(next_state)
                queue.append((next_state, actions + [action]))
    raise ValueError("Tide Trial solver exhausted its bounded search")


def replay_tide_trial_solution(trial, actions, world_width=960):
    """Replay the abstract plan in a fresh game puzzle instance."""
    if not isinstance(actions, (list, tuple)):
        raise ValueError("Tide Trial replay requires a bounded action sequence.")
    puzzle = TideTrialPuzzle(trial, world_width)
    if len(actions) > SOLUTION_BOUNDS[trial["tier"]][1]:
        raise ValueError("Tide Trial replay exceeds the tier action bound.")
    for action in actions:
        if action["deviceId"] not in puzzle.required_ids:
            raise ValueError("Tide Trial replay references an unknown device.")
        if (
            not isinstance(action, dict)
            or action.get("type") not in ("interact", "push")
            or type(action.get("deviceId")) is not str
            or (action["type"] == "interact" and set(action) != {"type", "deviceId"})
            or (action["type"] == "push" and (
                set(action) != {"type", "deviceId", "targetState"}
                or type(action["targetState"]) is not int or action["targetState"] not in (1, 2)
            ))
        ):
            raise ValueError("Tide Trial replay contains an invalid action record.")
    for action in actions:
        if action["type"] == "push":
            puzzle.apply_solver_push(action["deviceId"], action["targetState"])
        else:
            device = next(item for item in puzzle.devices if item.id == action["deviceId"])
            actor = type("SolverDiver", (), {"center_x": device.x, "center_y": device.y})()
            puzzle.interact(actor)
    return {"solved": puzzle.completed, "states": dict(puzzle.states), "puzzle": puzzle}


def solve_tide_trial_legacy_ids(trial):
    """Compatibility helper returning the interaction/device sequence."""
    return [action["deviceId"] for action in solve_tide_trial(trial)]

def generate_daily_tide_trials(trial_date: str | None = None) -> dict[str, dict]:
    normalized = _valid_date(datetime.now(timezone.utc).date().isoformat() if trial_date is None else trial_date)
    seed = _hash_seed(normalized)
    return {
        tier: {**generate_tide_trial(tier, seed=seed), "date": normalized}
        for tier in TIERS
    }


def generate_tide_trial_from_share_code(code: str) -> dict:
    if type(code) is not str:
        raise ValueError("Tide Trials share code must be text")
    match = re.fullmatch(r"TT1-([0-9A-Z]{1,7})-([EMH])", code.strip().upper())
    if not match:
        raise ValueError("Invalid Tide Trials share code")
    return generate_tide_trial(_FROM_CODE[match.group(2)], seed=int(match.group(1), 36))


@dataclass(slots=True)
class TrialDevice:
    id: str
    x: float
    y: float
    label: str
    hidden: bool = False
    shootable: bool = False
    kind: str = "activate"
    w: float = 42.0
    h: float = 42.0
    pushable: bool = False
    stops: tuple[tuple[float, float], ...] = ()
    bounds: tuple[float, float, float, float] | None = None
    linked_object: str | None = None
    latch: bool = False


class TideTrialPuzzle:
    """Interactable objective runtime for generated daily trials."""
    interaction_radius = 132.0

    def __init__(self, trial: dict, world_width: int, *, world_scale_y: float = 1.0) -> None:
        valid, reason = validate_tide_trial(trial)
        if not valid:
            raise ValueError("Invalid Tide Trial runtime definition: " + reason)
        if not _finite_number(world_width) or world_width <= 0 or not _finite_number(world_scale_y) or world_scale_y <= 0:
            raise ValueError("Tide Trial runtime scale must be finite and positive.")
        self.trial = trial
        self.trial_world_width = world_width
        self.world_scale_x = world_width / TRIAL_WIDTH
        self.world_scale_y = world_scale_y
        self.definition = {"title": trial["title"], "currents": ()}
        source_devices = {item["id"]: item for item in trial["puzzle"]["devices"]}
        runtime_devices = []
        for item in trial["devices"]:
            source = source_devices.get(item["id"], {})
            stops = tuple((stop["x"] * self.world_scale_x, stop["y"] * world_scale_y)
                          for stop in source.get("stops", []))
            source_bounds = source.get("bounds")
            bounds = None if source_bounds is None else (
                source_bounds["minX"] * self.world_scale_x,
                source_bounds["maxX"] * self.world_scale_x,
                source_bounds["minY"] * world_scale_y,
                source_bounds["maxY"] * world_scale_y,
            )
            pushable = source.get("pushable") is True
            runtime_devices.append(TrialDevice(
                item["id"], item["x"] * world_width, item["y"] * world_scale_y, item["label"],
                kind=source.get("type", "activate"),
                w=source.get("w", 42) * self.world_scale_x,
                h=source.get("h", 42) * world_scale_y,
                pushable=pushable, stops=stops, bounds=bounds,
                linked_object=source.get("linkedObject"), latch=source.get("latch") is True,
            ))
        self.devices = tuple(runtime_devices)
        self.states = {device.id: 0 if device.id == "echo-core" else False for device in self.devices}
        self.sequence = list(trial["sequence"])
        self.sequence_progress = 0
        self.nearby = None
        self.last_hint = trial["title"] + ". Swim to the marked devices and press E."
        self.last_interaction_id = None
        self.revealed = {device.id for device in self.devices}
        self.beam_segments = ()
        self.phase_active = False

    @property
    def required_ids(self):
        return tuple(device.id for device in self.devices)

    @property
    def progress(self):
        complete = sum(
            (value >= 2 if key == "echo-core" else value is True)
            for key, value in self.states.items()
        )
        return complete, len(self.states)

    @property
    def completed(self):
        return self.progress[0] == self.progress[1]

    def update(self, dt=0.0, player=None, partner=None):
        """Apply swimmer push, authored stop detection and latched cradle occupancy."""
        if not _finite_number(dt) or dt < 0:
            raise ValueError("Tide Trial update delta must be finite and non-negative.")
        dt = min(float(dt), 0.25)
        for actor in (player, partner):
            if actor is None:
                continue
            if (
                any(not _finite_number(getattr(actor, key, None))
                    for key in ("x", "y", "width", "height"))
                or getattr(actor, "width", 0) <= 0 or getattr(actor, "height", 0) <= 0
                or any(not _finite_number(getattr(actor, key, 0.0)) for key in ("vx", "vy"))
                or (hasattr(actor, "alive") and type(actor.alive) is not bool)
            ):
                raise ValueError("Tide Trial swimmer has invalid geometry or velocity.")
        core = next((item for item in self.devices if item.pushable), None)
        if core is None or core.bounds is None:
            return
        min_x, max_x, min_y, max_y = core.bounds
        for actor in (player, partner):
            if actor is None or getattr(actor, "alive", True) is False:
                continue
            vx = float(getattr(actor, "vx", 0.0))
            vy = float(getattr(actor, "vy", 0.0))
            if abs(vx) < 1 and abs(vy) < 1:
                continue
            touching = (
                actor.x < core.x + core.w / 2
                and actor.x + actor.width > core.x - core.w / 2
                and actor.y < core.y + core.h / 2
                and actor.y + actor.height > core.y - core.h / 2
            )
            if not touching:
                continue
            dx = max(-180 * self.world_scale_x, min(180 * self.world_scale_x, vx * 0.55 * self.world_scale_x)) * dt
            dy = max(-150 * self.world_scale_y, min(150 * self.world_scale_y, vy * 0.45 * self.world_scale_y)) * dt
            core.x = max(min_x, min(max_x, core.x + dx))
            core.y = max(min_y, min(max_y, core.y + dy))
        if core.stops:
            nearest_index, nearest_distance = -1, 34 * self.world_scale_x
            for index, (stop_x, stop_y) in enumerate(core.stops):
                distance = math.hypot(core.x - stop_x, core.y - stop_y)
                if distance <= nearest_distance:
                    nearest_index, nearest_distance = index, distance
            if nearest_index >= 0:
                self.states[core.id] = nearest_index
        for plate in (item for item in self.devices if item.kind == "plate" and item.linked_object == core.id):
            overlaps = (
                core.x + core.w / 2 > plate.x - plate.w / 2
                and core.x - core.w / 2 < plate.x + plate.w / 2
                and core.y + core.h / 2 > plate.y - plate.h / 2
                and core.y - core.h / 2 < plate.y + plate.h / 2
            )
            if plate.latch and self.states[plate.id] is not True and overlaps:
                self.states[plate.id] = True
                self.last_hint = plate.label + " latched."

    def update_currents(self, player):
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def nearest(self, player):
        import math
        if not _finite_number(getattr(player, "center_x", None)) or not _finite_number(getattr(player, "center_y", None)):
            raise ValueError("Tide Trial interaction requires finite player centre coordinates.")
        candidates = [
            (math.hypot(player.center_x - item.x, player.center_y - item.y), item)
            for item in self.devices
            if item.kind != "plate" and self.states[item.id] is not True
            and not (item.id == "echo-core" and self.states[item.id] >= 2)
        ]
        distance, device = min(candidates, default=(self.interaction_radius + 1, None), key=lambda pair: pair[0])
        self.nearby = device if distance <= self.interaction_radius else None
        return self.nearby

    def interact(self, player):
        device = self.nearest(player)
        if device is None:
            self.last_hint = "Swim closer to a Tide Trial device."
            return self.last_hint
        key = device.id
        self.last_interaction_id = key
        if key == "echo-core":
            self.last_hint = "Swim into the Echo core to push it through both cradles."
        elif key in ("west-cradle", "east-cradle"):
            if self.states.get("echo-core", 0) < 2:
                self.last_hint = "Move the Echo core into the far cradle first."
            else:
                self.states[key] = True
                self.last_hint = device.label + " aligned."
        elif key == "echo-switch":
            self.states[key] = True
            self.last_hint = "Echo switch awakened."
        elif key == "echo-gate":
            if not all(self.states.get(item) is True for item in ("west-cradle", "east-cradle", "echo-switch")):
                self.last_hint = "Align both cradles and awaken the Echo switch first."
            else:
                self.states[key] = True
                self.last_hint = "Echo gate opened."
        elif key == "tide-lantern":
            if not self.states.get("current-switch"):
                self.last_hint = "Wake the current switch first."
            else:
                self.states[key] = True
                self.last_hint = "Tide lantern awakened."
        elif key == "tide-gate":
            if self.sequence_progress < len(self.sequence):
                self.last_hint = "Resonate in the displayed order first."
            else:
                self.states[key] = True
                self.last_hint = "Tide gate opened."
        elif key in self.sequence:
            expected = self.sequence[self.sequence_progress] if self.sequence_progress < len(self.sequence) else None
            if key != expected:
                self.sequence_progress = 0
                self.states["low-resonator"] = self.states["high-resonator"] = False
                self.last_hint = "Wrong resonance. Sequence reset: low, then high."
            else:
                self.states[key] = True
                self.sequence_progress += 1
                self.last_hint = f"{device.label} resonated ({self.sequence_progress}/2)."
        else:
            self.states[key] = True
            self.last_hint = device.label + " activated."
        return self.last_hint

    def apply_solver_push(self, device_id: str, target_state: int) -> None:
        """Apply one pushable-object stop and latch its linked cradle."""
        if type(device_id) is not str or device_id != "echo-core" or type(target_state) is not int or target_state not in (1, 2) or target_state != self.states.get(device_id, 0) + 1:
            raise ValueError("Invalid Tide Trial push action")
        self.states[device_id] = target_state
        target_id = "west-cradle" if target_state == 1 else "east-cradle"
        target = next(item for item in self.trial["devices"] if item["id"] == target_id)
        core = next(item for item in self.devices if item.id == device_id)
        core.x = target["x"] * self.trial_world_width
        self.update(0.0)
        if self.states.get(target_id) is not True:
            raise ValueError("Echo core stop does not overlap its linked cradle")
        self.last_interaction_id = device_id
        self.last_hint = "Echo core seated in " + target_id.replace("-", " ") + "."

    def sonar(self, *_args, **_kwargs):
        self.last_hint = "Tide Trial devices are marked. Follow their objective order."
        return self.last_hint

    def emit_call(self, *_args, **_kwargs):
        return False

    def activate_projectile(self, *_args):
        return False

    def activate_seedshot_bud(self):
        return False

    def is_boss_vulnerable(self):
        return True
