"""Mouse-and-keyboard level editor shell for custom Orca levels.

Requirements: OG-EDITOR-REQ-001, OG-EDITOR-REQ-002, OG-EDITOR-REQ-004, OG-EDITOR-REQ-009.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
import time
import traceback
from functools import lru_cache
import uuid
from pathlib import Path

import pygame

from ..bosses import BOSS_DEFINITIONS
from ..light_beams import trace_light_network
from ..custom_level import (
    BOSS_IDS, ENEMY_TYPES, LevelFileError, from_campaign_level, load_level, loads_level,
    normalize_document, save_level, to_campaign_level, validate_level,
)
from ..world import create_campaign_level
from .icons import make_icon
from .model import EditorModel, new_document as model_new_document
from .commands import EditorHistory
from . import geometry
from .validation_panel import visible_issues, issue_is_error, issue_label
from .widgets import clamp_ui_scale, visible_window

new_document = model_new_document

WIDTH, HEIGHT = 1280, 720
SIDEBAR, INSPECTOR, STATUS = 190, 250, 28
GRID = 20
def _decoration_kinds() -> list[str]:
    kinds: set[str] = set()
    for number in range(1, 22):
        try:
            kinds.update(item.kind for item in create_campaign_level(number).decorations)
        except (NotImplementedError, ValueError):
            continue
    return sorted(kinds)


PALETTE = [
    ("Select / Move", "select"), ("Pan", "pan"), ("Erase", "erase"), ("Platform", "platform"),
    ("One-way platform", "one_way"), ("Slope", "slope"),
    ("Spikes", "spikes"), ("Vent hazard", "vent"),
    *[(f"Enemy: {kind}", kind) for kind in sorted(ENEMY_TYPES)],
    ("Power-up: Sea berry", "sea-berry"),
    ("Power-up: Golden krill", "golden-krill"),
    ("Power-up: Bubble shell", "bubble-shell"),
    ("Power-up: Double shot", "double-shot"),
    ("Extra life", "life"), ("Checkpoint", "checkpoint"), ("Badge", "badge"), ("Pearl clam", "pearl"),
    ("Player start", "start"), ("Exit zone", "exit"), ("Puzzle device", "puzzle_device"),
    ("Magnetic field", "magnetic_field"), ("Light source", "light_source"),
    ("Light mirror", "light_mirror"), ("Light receiver", "light_receiver"), ("Light prism", "light_prism"), ("Light obstacle", "light_obstacle"),
    ("Movable object", "movable_object"), ("Movable stop", "movable_stop"),
    ("Moving platform / Floe", "moving_platform"),
    ("Current zone", "current_zone"), ("Echo surface", "echo_surface"),
    ("Ecosystem field", "ecosystem_field"), ("Kelp field", "kelp_field"),
    ("Gravity field", "gravity_field"), ("Boss station", "boss_station"),
    ("Predator actor", "predator_actor"), ("Prey actor", "prey_actor"),
    ("Prey refuge", "predator_prey_refuge"), ("Hunt occluder", "predator_prey_occluder"),
    ("Surface profile", "surface_profile"), ("Surface opening", "surface_opening"),
    ("Acoustic chamber", "acoustic_chamber"), ("Acoustic console", "acoustic_console"),
    ("Norn's Shade plate", "shade_plate"),
    ("Companion actor", "companion_start"), ("Companion task", "companion_task"),
    ("Companion occupancy plate", "companion_plate"),
    ("School start", "school_start"), ("School waypoint", "school_waypoint"),
    ("School lure", "school_lure"), ("School occupancy plate", "school_plate"),
    ("School entity current", "school_entity_current"),
    ("Diver occupancy plate", "diver_plate"), ("Duet role plate", "duet_role_plate"),
    ("Breath zone", "breath_zone"), ("Air refill pocket", "air_pocket"),
    ("Pressure zone", "pressure_zone"), ("Pressure safety dome", "pressure_dome"),
    ("Directional pressure field", "pressure_field"),
    ("Pressure emitter", "pressure_emitter"), ("Pressure relay", "pressure_relay"),
    ("Tide-memory pool", "tide_pool"),
    ("Campaign sequence", "campaign_sequence"),
    ("Rotating campaign fan", "campaign_fan"), ("Campaign deflector", "campaign_deflector"),
    ("Frost zone", "campaign_frost_zone"), ("Phased current", "campaign_phased_current"),
    ("Directional pressure pulse", "campaign_pressure_pulse"), ("Thermal field", "campaign_thermal_field"),
    ("Campaign root weight", "campaign_root_weight"), ("Campaign root anchor", "campaign_anchor"),
    *[(f"Boss: {boss}", f"boss:{boss}") for boss in sorted(BOSS_IDS)],
    *[
        (
            f"Background flora: {kind.removeprefix('flora-').replace('-', ' ').title()}"
            if kind.startswith("flora-") else (
                f"Friendly creature: {kind.removeprefix('friendly-').replace('-', ' ').title()}"
                if kind.startswith("friendly-") else f"Decoration: {kind}"
            ),
            f"decoration:{kind}",
        )
        for kind in _decoration_kinds()
    ],
]


def new_document() -> dict:
    """Compatibility wrapper for callers importing the editor document factory."""
    return model_new_document()


