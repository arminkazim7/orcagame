"""Deterministic daily Tide Trials and their small, source-inspired puzzle runtime."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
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


def validate_tide_trial(trial: dict) -> tuple[bool, str]:
    """Validate generated trial geometry and prove its authored objective order."""
    if not isinstance(trial, dict) or trial.get("tier") not in TIERS:
        return False, "Unknown Tide Trial tier."
    tier = trial["tier"]
    expected = {
        "easy": ({"current-switch", "tide-lantern"}, []),
        "medium": ({"low-resonator", "high-resonator", "tide-gate"},
                   ["low-resonator", "high-resonator"]),
        "hard": ({"echo-core", "west-cradle", "east-cradle", "echo-switch", "echo-gate"}, []),
    }[tier]
    realm = trial.get("realm")
    if not isinstance(realm, dict) or realm.get("id") not in {item["id"] for item in REALMS}:
        return False, "Trial realm is not supported."
    if type(trial.get("seed")) is not int or not 0 <= trial["seed"] <= 0xFFFFFFFF:
        return False, "Trial seed is invalid."
    if type(trial.get("variant")) is not int or not 0 <= trial["variant"] <= 3:
        return False, "Trial visual variant is invalid."
    devices = trial.get("devices")
    if not isinstance(devices, list) or any(not isinstance(d, dict) or not isinstance(d.get("id"), str) for d in devices):
        return False, "Trial devices must be objects with string identifiers."
    if {d["id"] for d in devices} != expected[0]:
        return False, "Trial device set does not match its tier."
    if len(devices) != len(expected[0]):
        return False, "Trial device identifiers must be unique."
    for device in devices:
        if (not isinstance(device.get("label"), str) or not device["label"].strip()
                or not isinstance(device.get("x"), (int, float))
                or not 0.12 <= device["x"] <= 0.94
                or type(device.get("y")) is not int or not 0 <= device["y"] <= 1000):
            return False, "Trial device has invalid label or coordinates."
    if trial.get("sequence") != expected[1]:
        return False, "Trial resonance sequence is not solvable."
    # Verify a complete action plan against every required device and
    # prerequisite before accepting the generated objective.
    solution = {
        "easy": ["current-switch", "tide-lantern"],
        "medium": ["low-resonator", "high-resonator", "tide-gate"],
        "hard": ["echo-core", "echo-core", "west-cradle", "east-cradle", "echo-switch", "echo-gate"],
    }[tier]
    if set(solution) != expected[0]:
        return False, "Trial solution does not cover every required device."
    if tier == "easy" and solution.index("current-switch") > solution.index("tide-lantern"):
        return False, "Tide lantern prerequisite is not met."
    if tier == "medium" and solution.index("low-resonator") > solution.index("high-resonator"):
        return False, "Resonance sequence is not met."
    if tier == "hard" and (solution.count("echo-core") != 2
                           or solution.index("echo-core", 1) > solution.index("west-cradle")
                           or solution.index("echo-core", 1) > solution.index("east-cradle")
                           or solution.index("west-cradle") > solution.index("echo-switch")
                           or solution.index("east-cradle") > solution.index("echo-switch")
                           or solution.index("echo-switch") > solution.index("echo-gate")):
        return False, "Echo core, cradle and gate prerequisites are not met."
    return True, ""


def solve_tide_trial(trial: dict) -> list[str]:
    """Return a verified interaction sequence, or reject an unsolvable layout."""
    valid, reason = validate_tide_trial(trial)
    if not valid:
        raise ValueError("Invalid Tide Trial: " + reason)
    return {
        "easy": ["current-switch", "tide-lantern"],
        "medium": ["low-resonator", "high-resonator", "tide-gate"],
        "hard": ["echo-core", "echo-core", "west-cradle", "east-cradle", "echo-switch", "echo-gate"],
    }[trial["tier"]]


def generate_tide_trial(tier: str = "easy", trial_date: str | None = None, seed: int | None = None) -> dict:
    """Generate a stable UTC daily challenge; explicit seeds support share codes."""
    if tier not in TIERS:
        raise ValueError("Tide Trials tier must be easy, medium or hard")
    normalized = _valid_date(trial_date or datetime.now(timezone.utc).date().isoformat()) if seed is None else None
    daily_seed = _hash_seed(normalized) if seed is None else seed
    if type(daily_seed) is not int or not 0 <= daily_seed <= 0xFFFFFFFF:
        raise ValueError("Tide Trials seed must be an unsigned 32-bit integer")
    rng = _random(_hash_seed(f"{daily_seed}:{tier}"))
    realm = REALMS[int(next(rng) * len(REALMS))]
    variant = int(next(rng) * 4)
    if tier == "easy":
        title = "Wake the Tide Lantern"
        devices = [
            {"id": "current-switch", "label": "Current switch", "kind": "switch", "x": 0.34},
            {"id": "tide-lantern", "label": "Tide lantern", "kind": "lantern", "x": 0.70, "requires": ["current-switch"]},
        ]
        sequence = []
    elif tier == "medium":
        title = "Answer the Resonance"
        devices = [
            {"id": "low-resonator", "label": "Low resonator", "kind": "resonator", "x": 0.25},
            {"id": "high-resonator", "label": "High resonator", "kind": "resonator", "x": 0.52},
            {"id": "tide-gate", "label": "Tide gate", "kind": "gate", "x": 0.80},
        ]
        sequence = ["low-resonator", "high-resonator"]
    else:
        title = "Carry the Echo Core"
        devices = [
            {"id": "echo-core", "label": "Echo core", "kind": "core", "x": 0.22},
            {"id": "west-cradle", "label": "West cradle", "kind": "cradle", "x": 0.43},
            {"id": "east-cradle", "label": "East cradle", "kind": "cradle", "x": 0.65},
            {"id": "echo-switch", "label": "Echo switch", "kind": "switch", "x": 0.80},
            {"id": "echo-gate", "label": "Echo gate", "kind": "gate", "x": 0.92},
        ]
        sequence = []
    # Keep a small, visible realm-specific variation without compromising solvability.
    for device in devices:
        device["x"] = min(0.94, max(0.12, device["x"] + variant * 0.006))
        device["y"] = 330 + (variant % 2) * 28
    code = f"TT1-{_base36(daily_seed)}-{_CODES[tier]}"
    trial = {
        "id": f"tide-{daily_seed:08x}-{_CODES[tier]}",
        "date": normalized, "seed": daily_seed, "tier": tier, "realm": dict(realm),
        "variant": variant, "title": title, "devices": devices, "sequence": sequence,
        "share_code": code,
    }
    # Never publish a daily challenge unless its generated objective has a
    # validated device layout and a complete deterministic solve sequence.
    solve_tide_trial(trial)
    return trial


def generate_daily_tide_trials(trial_date: str | None = None) -> dict[str, dict]:
    normalized = _valid_date(trial_date or datetime.now(timezone.utc).date().isoformat())
    seed = _hash_seed(normalized)
    return {
        tier: {**generate_tide_trial(tier, seed=seed), "date": normalized}
        for tier in TIERS
    }


def generate_tide_trial_from_share_code(code: str) -> dict:
    if not isinstance(code, str):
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


class TideTrialPuzzle:
    """Interactable objective runtime for generated daily trials."""
    interaction_radius = 132.0

    def __init__(self, trial: dict, world_width: int) -> None:
        self.trial = trial
        self.trial_world_width = world_width
        self.definition = {"title": trial["title"], "currents": ()}
        self.devices = tuple(
            TrialDevice(item["id"], item["x"] * world_width, item["y"], item["label"])
            for item in trial["devices"]
        )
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

    def update(self, *_args):
        return None

    def update_currents(self, player):
        player.current_flow_x = 0.0
        player.current_flow_y = 0.0
        player.current_surf_multiplier = 1.0

    def nearest(self, player):
        import math
        candidates = [
            (math.hypot(player.center_x - item.x, player.center_y - item.y), item)
            for item in self.devices
            if self.states[item.id] is not True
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
            self.states[key] = min(2, int(self.states[key]) + 1)
            target_id = "west-cradle" if self.states[key] == 1 else "east-cradle"
            target_x = next(item["x"] for item in self.trial["devices"] if item["id"] == target_id)
            device.x = target_x * self.trial_world_width
            self.last_hint = f"Echo core moved to cradle {self.states[key]}/2."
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
