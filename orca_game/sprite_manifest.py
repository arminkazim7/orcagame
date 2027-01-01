"""Pure character sprite metadata shared by rendering and headless tests.

Requirements: OG-SPRITE-001.
"""

from __future__ import annotations

import math

FRAME_WIDTH = 384
FRAME_HEIGHT = 256
COLUMNS = 4
FPS = 8

SUPPORTED_CHARACTERS = ("orca", "raccoon", "octopus", "fox")

CHARACTER_SHEETS = {
    "orca": {
        "rows": 7,
        "states": {
            "idle": 0, "swim": 1, "swimUp": 2, "swimDown": 3,
            "attack": 4, "hurt": 5, "victory": 6,
        },
        "fallbacks": {"jump": "swimUp", "fall": "swimDown"},
        "fps": 8,
        "attack_fps": 8,
    },
    "raccoon": {
        "rows": 6,
        "states": {
            "idle": 0, "swim": 1, "jump": 2,
            "fall": 3, "attack": 4, "hurt": 5,
        },
        "fallbacks": {"swimUp": "jump", "swimDown": "fall", "victory": "idle"},
        "fps": 7,
        "attack_fps": 10,
    },
    "octopus": {
        "rows": 6,
        "states": {
            "idle": 0, "swim": 1, "jump": 2,
            "fall": 3, "attack": 4, "hurt": 5,
        },
        "fallbacks": {"swimUp": "jump", "swimDown": "fall", "victory": "idle"},
        "fps": 7,
        "attack_fps": 12,
    },
    "fox": {
        "rows": 6,
        "states": {
            "idle": 0, "swim": 1, "jump": 2,
            "fall": 3, "attack": 4, "hurt": 5,
        },
        "fallbacks": {"swimUp": "jump", "swimDown": "fall", "victory": "idle"},
        "fps": 7,
        "attack_fps": 10,
    },
}


def resolve_character_state(character_type: str, state: str) -> str:
    """Resolve a semantic state to a row present in the selected character sheet."""
    manifest = CHARACTER_SHEETS.get(character_type)
    if manifest is None:
        raise ValueError(f"Unknown playable character: {character_type}")
    if state in manifest["states"]:
        return state
    fallback = manifest["fallbacks"].get(state)
    if fallback in manifest["states"]:
        return fallback
    return "idle"


def frame_index(animation_time: float, fps: int = FPS) -> int:
    """Return a deterministic looping frame index in the range 0..3."""
    return math.floor(max(0.0, animation_time) * fps) % COLUMNS


def animation_state(
    player,
    character_type: str | None = None,
    shooting: bool = False,
) -> str:
    """Choose the same movement/attack row as the source JavaScript player."""
    character_type = character_type or player.character_type
    if character_type not in CHARACTER_SHEETS:
        raise ValueError(f"Unknown playable character: {character_type}")
    if shooting:
        return "attack"
    if player.invulnerability_seconds > 0:
        return "hurt"
    if character_type == "orca":
        if player.vy < -12:
            return "swimUp"
        if player.vy > 12:
            return "swimDown"
    else:
        if player.vy < -12:
            return "jump"
        if player.vy > 12:
            return "fall"
    if abs(player.vx) > 12:
        return "swim"
    return "idle"
