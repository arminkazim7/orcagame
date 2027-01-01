"""Bonus (Echo) level builders: a port of createBonusLevel / createFinalLevel from src/worlds/levels.js.

Requirements: OG-BONUS-001, OG-BONUS-002, OG-BONUS-003, OG-BONUS-004.

Bonus stage n is built from campaign level n*3, so this module also contains the slice of
createLevel() that those seven source levels need (platform filtering, enemy/pickup snapping,
boss arena, world metadata). Everything returns plain dicts shaped like the JS objects.
"""
from __future__ import annotations

import copy
import math

from .data import (
    BONUS_BACKDROPS, BONUS_BOSS_IDS, BONUS_PUZZLE_LEVELS, CAMPAIGN_DEVICES,
    FINAL_CONVERGENCE_PUZZLE, SOURCE_LEVELS, WORLD_THEMES,
)

# --- GAME_CONFIG values used by the level builders -------------------------------------------
GRAVITY = 1550
WORLD_HEIGHT = 840
UPPER_BOUND = 48
GROUND_Y = 480
LEVEL_WIDTH = 4800  # levels 1-21 use their authored 4,800px layout directly
TOTAL_BONUS_STAGES = 7

WORLDS = [
    {"id": "coral-coast", "name": "Coral Coast", "levels": [1, 2, 3], "bossId": "coral-warden", "palette": ["#0b7189", "#43c6ac"]},
    {"id": "sunken-ruins", "name": "Sunken Ruins", "levels": [4, 5, 6], "bossId": "ruin-colossus", "palette": ["#725a3a", "#d6b36a"]},
    {"id": "deep-sea-trench", "name": "Deep Sea Trench", "levels": [7, 8, 9], "bossId": "abyss-emperor", "palette": ["#21134a", "#7950a8"]},
    {"id": "kelp-forest", "name": "Kelp Forest", "levels": [10, 11, 12], "bossId": "kelp-guardian", "palette": ["#075b4a", "#52b788"]},
    {"id": "arctic-ice-shelf", "name": "Arctic Ice Shelf", "levels": [13, 14, 15], "bossId": "ice-leviathan", "palette": ["#2b6f9c", "#bde0fe"]},
    {"id": "hadal-depths", "name": "Hadal Depths", "levels": [16, 17, 18], "bossId": "hadal-sovereign", "palette": ["#061b3a", "#176b83"]},
    {"id": "nordic-realms", "name": "Nordic Realms", "levels": [19, 20, 21], "bossId": "frost-jotunn", "palette": ["#173d57", "#9cc9d9"]},
]

# Deep Sea Trench (world 3) levels get a bioluminescence layer; bonus stage 3 inherits level 9's.
_BIOLUMINESCENCE_SOURCES = {
    7: [
        {"id": "trench-glowfish-west", "x": 520, "y": 300, "radius": 138, "kind": "glowfish"},
        {"id": "trench-glowfish-east", "x": 2360, "y": 270, "radius": 152, "kind": "glowfish"},
        {"id": "trench-glow-sponge", "x": 4210, "y": 250, "radius": 116, "kind": "sponge"},
    ],
    8: [
        {"id": "abyss-glowfish-west", "x": 960, "y": 315, "radius": 142, "kind": "glowfish"},
        {"id": "abyss-glow-crystal", "x": 2300, "y": 300, "radius": 126, "kind": "crystal"},
        {"id": "abyss-glow-sponge", "x": 4200, "y": 250, "radius": 118, "kind": "sponge"},
    ],
    9: [
        {"id": "rift-glowfish-west", "x": 1250, "y": 315, "radius": 144, "kind": "glowfish"},
        {"id": "rift-glow-crystal", "x": 2460, "y": 280, "radius": 132, "kind": "crystal"},
        {"id": "rift-glowfish-east", "x": 3830, "y": 300, "radius": 148, "kind": "glowfish"},
    ],
}


def _bioluminescence(number: int):
    world_index = (number - 1) // 3
    if world_index != 2:
        return None
    return {"enabled": True, "ambientAlpha": 0.72, "playerRadius": 184, "sporeRadius": 96,
            "sources": copy.deepcopy(_BIOLUMINESCENCE_SOURCES[number])}


def _near_floor(platforms, hazards, device_xs, authored_x, min_device_clearance=0,
                enemy_spawn=False, avoid_hazards=False):
    """Port of nearestFloor(): the closest standable x on any platform, honouring clearances."""
    if not isinstance(platforms, (list, tuple)) or not platforms:
        raise ValueError("Floor placement requires at least one solid platform.")
    inset = 20 if enemy_spawn else 12
    trailing = 50 if enemy_spawn else 42
    candidates = []

    def add(platform, x):
        clearance = min((abs(x - dx) for dx in device_xs), default=math.inf)
        hazard_clearance = math.inf
        for h in hazards:
            if x + 30 <= h["x"]:
                dist = h["x"] - (x + 30)
            elif x >= h["x"] + h["w"]:
                dist = x - (h["x"] + h["w"])
            else:
                dist = -1
            hazard_clearance = min(hazard_clearance, dist)
        candidates.append({"platform": platform, "x": x, "distance": abs(x - authored_x),
                           "clearance": clearance, "hazardClearance": hazard_clearance})

    for platform in platforms:
        min_x = platform["x"] + inset
        max_x = platform["x"] + platform["w"] - trailing
        if max_x < min_x:
            continue
        add(platform, max(min_x, min(max_x, authored_x)))
        x = min_x
        while x <= max_x:
            add(platform, x)
            x += 20

    if not candidates:
        raise ValueError("No solid platform is wide enough for safe floor placement.")
    safe = [c for c in candidates
            if c["clearance"] >= min_device_clearance and (not avoid_hazards or c["hazardClearance"] >= 0)]
    pool = safe or candidates
    # JS sort is stable: nearest first, ties broken by the larger device clearance.
    return sorted(pool, key=lambda c: (c["distance"], -c["clearance"]))[0]


def create_level(number: int) -> dict:
    """createLevel() for the campaign levels that feed the bonus stages (3, 6, ..., 21)."""
    if type(number) is not int or number not in SOURCE_LEVELS:
        raise ValueError(f"Only levels {sorted(SOURCE_LEVELS)} are bundled as bonus sources, got {number}")
    authored = copy.deepcopy(SOURCE_LEVELS[number])
    world_index = (number - 1) // 3
    # Builder results are mutable runtime documents; detach nested world/theme data
    # so editing one generated stage cannot mutate the module-level authoring catalog.
    world = copy.deepcopy(WORLDS[world_index])

    platforms = [p for p in authored["platforms"] if p and not p.get("oneWay")]
    if not platforms:
        raise ValueError(f"Source level {number} has no solid platform for placement or boss arena.")
    hazards, decorations, pickups = authored["hazards"], authored["decorations"], authored["pickups"]
    # Receivers don't occupy floor space, so enemy spawns only avoid the other devices.
    device_xs = [d["x"] for d in CAMPAIGN_DEVICES[number] if d["type"] != "receiver"]

    enemy_spawn_points = []
    for point in authored["enemySpawnPoints"]:
        support = _near_floor(platforms, hazards, device_xs, point["x"], 250, True)
        enemy_spawn_points.append({**point, "x": support["x"], "platform": platforms.index(support["platform"])})

    collectibles = []
    for index, (authored_x, _y, kind) in enumerate(pickups):
        support = _near_floor(platforms, hazards, [], authored_x, 0, False, True)
        item = {"id": f"{kind}-{number}-{index + 1}",
                "type": "checkpoint" if kind == "checkpoint" else "life" if kind == "life" else "powerup"}
        if kind not in ("checkpoint", "life"):
            item["powerUp"] = kind
        item["x"] = support["x"]
        item["y"] = support["platform"]["y"] - (15 if kind == "checkpoint" else 38)
        collectibles.append(item)
    # (Double Shot / badge pickups are skipped: Double Shot only appears on levels 2,5,8,... and
    # bonus stages strip the badge anyway.)

    boss_floor = [p for p in platforms if not p.get("oneWay")][-1]
    return {
        "id": f"level-{number:02d}", "number": number,
        "name": f"{world['name']} — Dive {(number - 1) % 3 + 1}",
        "world": world, "worldIndex": world_index + 1, "width": LEVEL_WIDTH,
        "height": WORLD_HEIGHT, "upperBound": UPPER_BOUND, "gravity": GRAVITY,
        "platforms": platforms, "hazards": hazards, "decorations": decorations,
        "enemySpawnPoints": enemy_spawn_points, "collectibles": collectibles,
        "breathZone": None, "pressureZone": None,  # campaign-only; bonus stages null these anyway
        "start": {"x": 80, "y": GROUND_Y - 48},
        "exit": {"x": LEVEL_WIDTH - 110, "y": GROUND_Y - 90, "w": 70, "h": 90},
        "bioluminescence": _bioluminescence(number),
        "boss": {"world": world_index + 1, "id": world["bossId"],
                 "arena": {"x": boss_floor["x"], "y": GROUND_Y, "w": boss_floor["w"], "h": 210}},
        "background": world["palette"], "theme": copy.deepcopy(WORLD_THEMES[world["id"]]),
    }


def create_bonus_level(index: int) -> dict:
    """Bonus stage 1-7 ("Echo" levels): campaign level index*3 with its own puzzle, boss and look."""
    if type(index) is not int or not 1 <= index <= TOTAL_BONUS_STAGES:
        raise ValueError("Bonus stage must be between 1 and 7")
    source = create_level(index * 3)
    # Backdrops contain nested palette/theme dictionaries; each returned stage owns them.
    backdrop = copy.deepcopy(BONUS_BACKDROPS[index - 1])
    level = dict(source)
    level.update({
        "id": f"bonus-{index:02d}", "bonus": True, "bonusIndex": index,
        "name": f"{source['world']['name']} — Echo {index}",
        "puzzle": copy.deepcopy(BONUS_PUZZLE_LEVELS[index]),
        "breathZone": None, "pressureZone": None,
        "collectibles": [{**item, "id": f"bonus-{index}-{item['id']}"}
                         for item in source["collectibles"] if item["type"] != "badge"],
        # Every other hazard is nudged 180px east so the route differs from the campaign level.
        "hazards": [{**h, "id": f"bonus-{index}-{h['id']}", "x": h["x"] + (180 if i % 2 == 0 else 0)}
                    for i, h in enumerate(source["hazards"])],
        # create_level deliberately retains only solid campaign platforms; Echo stages
        # preserve those records unchanged rather than applying a dead one-way offset.
        "platforms": [dict(p) for p in source["platforms"]],
        "enemySpawnPoints": [dict(p) for p in source["enemySpawnPoints"]],
        "boss": {**source["boss"], "id": BONUS_BOSS_IDS[index - 1], "arena": dict(source["boss"]["arena"])},
        "background": backdrop["palette"], "theme": backdrop["theme"], "bonusBackdrop": backdrop,
    })
    return level


def create_final_level() -> dict:
    """One-off endgame arena unlocked after all seven Echoes are defeated."""
    source = create_bonus_level(7)
    boss_floor = [p for p in source["platforms"] if not p.get("oneWay")][-1]
    palette = ["#090d2c", "#38285e"]
    theme = {"terrain": "#25284e", "trim": "#8ce9e4", "accent": "#f5bd72", "detail": "#fff2cf", "style": "convergence"}
    level = dict(source)
    level.update({
        "id": "final-convergence", "bonus": False, "finalStage": True,
        "name": "The Convergence — Heart of All Realms",
        "puzzle": copy.deepcopy(FINAL_CONVERGENCE_PUZZLE),
        "collectibles": [{**item, "id": f"final-{item['id']}"} for item in source["collectibles"]],
        "hazards": [{**h, "id": f"final-{h['id']}", "x": h["x"] + (140 if i % 2 else 260)}
                    for i, h in enumerate(source["hazards"])],
        "boss": {"world": 8, "id": "primordial-convergence",
                 "arena": {"x": boss_floor["x"], "y": GROUND_Y, "w": boss_floor["w"], "h": 250}},
        "background": palette, "theme": theme,
        "bonusBackdrop": {"style": "convergence", "palette": palette,
                          "theme": {k: v for k, v in theme.items() if k != "style"}, "glow": "#b8fff0",
                          "motif": "seven realm fragments orbiting a luminous central rift"},
    })
    return level


BONUS_LEVELS = [create_bonus_level(i) for i in range(1, TOTAL_BONUS_STAGES + 1)]
