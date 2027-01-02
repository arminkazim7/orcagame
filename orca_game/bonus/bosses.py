"""Echo guardians (bonus stages 1-7): port of src/enemies/bonusBosses.js plus the slice of
src/enemies/bosses.js and src/enemies/index.js that drives them (createBoss, patrol/dash movement,
damageBoss, player-projectile resolution).

Each rule owns three things: what the boss does (update), how much a player shot hurts it (hit),
and a HUD caption (hud) for whatever UI layer you draw with (pygame etc.). All rule state lives in
plain JSON-able dicts (boss.bonus), so encounters can still be saved and restored.

The `api` object passed to update/hit mirrors the JS one. Use `BossApi` or anything with:
    fire_projectile(x, y, vx, vy, opts: dict)   player_bounds {x,y,w,h}   rng() -> [0,1)
    arena {x,y,w,h}   player_projectiles: list[dict]   window_open: bool
Projectile dicts: {x, y, radius, damage, vx, vy, consumed}.


Requirements: OG-BONUS-101, OG-BONUS-102, OG-BONUS-103, OG-BONUS-104, OG-BONUS-105, OG-BONUS-106, OG-BONUS-107, OG-BONUS-108, OG-BONUS-109, OG-BONUS-110, OG-BONUS-111.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any, Callable, Optional

from .data import BONUS_BOSS_DEFS

CONVERGENCE_BOSS_DEF = {
    "id": "primordial-convergence", "world": 8, "name": "The Primordial Convergence",
    "shape": "sovereign", "color": "#26345c", "accent": "#f5bd72", "eyeColor": "#ffffff",
    "w": 174, "h": 150, "easyHealth": 260, "walkSpeed": 24, "attackInterval": 1.7,
    "pattern": "convergence", "bonusRule": "convergence-cycle",
    "projectile": {"kind": "radial", "color": "#9df5e7", "damage": 2, "gravity": 0, "speed": 330},
}

TAU = math.pi * 2
DEFEAT_ANIMATION_DURATION = 1.4


# --------------------------------------------------------------------------- helpers
def _clamp(v, lo, hi):
    return max(lo, min(hi, v))


def _sign(v):
    return (v > 0) - (v < 0)


def _js_round(v):
    """Math.round semantics (half rounds up), unlike Python's banker's rounding."""
    return math.floor(v + 0.5)


def _between(api, lo, hi):
    return lo + (api.rng() if api.rng else random.random()) * (hi - lo)


def _angle_gap(a, b):
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


def _band(arena):
    return {"top": 96, "bottom": arena["y"] - 28}


def _centre(boss):
    return {"x": boss.x + boss.w / 2, "y": boss.y + boss.h / 2}


def _player(api):
    b = api.player_bounds
    return {"x": b["x"] + b["w"] / 2, "y": b["y"] + b["h"] / 2}


def _enemy_shot(boss, **extra):
    proj = boss.defn["projectile"]
    return {"owner": "enemy", "damage": proj["damage"], "color": proj["color"],
            "gravity": 0, "radius": 6, "ttl": 5, **extra}


def _fire_ring(boss, api, x, y, count, speed, extra=None, offset=0.0):
    for i in range(count):
        a = offset + TAU * i / count
        api.fire_projectile(x, y, math.cos(a) * speed, math.sin(a) * speed, _enemy_shot(boss, **(extra or {})))


def _fire_at(boss, api, x, y, tx, ty, speed, extra=None):
    a = math.atan2(ty - y, tx - x)
    api.fire_projectile(x, y, math.cos(a) * speed, math.sin(a) * speed, _enemy_shot(boss, **(extra or {})))


def _consume_hits(targets, projectiles, damage=True):
    """Player shots touching boss-owned targets. Targets lose hp unless damage is False."""
    hits = []
    for shot in projectiles or []:
        if shot.get("consumed"):
            continue
        radius = shot.get("radius")
        radius = 4 if radius is None else radius
        index = next((i for i, t in enumerate(targets)
                      if math.hypot(shot["x"] - t["x"], shot["y"] - t["y"]) <= t["r"] + radius), -1)
        if index < 0:
            continue
        shot["consumed"] = True
        if damage:
            dmg = shot.get("damage")
            targets[index]["hp"] -= 1 if dmg is None else dmg
        hits.append({"target": targets[index], "index": index})
    return hits


def _dmg(proj):
    d = proj.get("damage")
    return 1 if d is None else d


# --------------------------------------------------------------------------- 1. Crown of Tides
def _tide_init(arena):
    return {"t": 0, "mode": "flood", "timer": 5.5, "wave": 1.1, "side": 1, "lob": 1, "targets": []}


def _tide_update(boss, dt, api):
    s, p2, arena = boss.bonus, boss.phase == 2, boss.arena
    top, bottom = _band(arena)["top"], _band(arena)["bottom"]
    s["t"] += dt
    s["timer"] -= dt
    for hit in _consume_hits(s["targets"], api.player_projectiles):
        if hit["target"]["kind"] == "pearl":
            s["timer"] += 1.5
    s["targets"] = [t for t in s["targets"] if t["hp"] > 0]
    if s["mode"] == "flood":
        s["wave"] -= dt
        if s["wave"] <= 0:
            s["wave"] = 1.5 if p2 else 1.9
            from_left, speed = s["side"] > 0, 260
            gap = _between(api, top + 70, bottom - 70)
            y = top
            while y <= bottom:
                if abs(y - gap) >= 60:
                    api.fire_projectile(arena["x"] - 20 if from_left else arena["x"] + arena["w"] + 20, y,
                                        (1 if from_left else -1) * speed, 0,
                                        _enemy_shot(boss, radius=7, ttl=arena["w"] / speed + 1.5))
                y += 34
            s["side"] *= -1
        if s["timer"] <= 0:
            s["mode"], s["timer"], s["lob"] = "ebb", 6, 0.7
            if p2:
                for _ in range(2):
                    s["targets"].append({
                        "kind": "pearl",
                        "x": _js_round(_between(api, arena["x"] + 120, arena["x"] + arena["w"] - 120)),
                        "y": _js_round(_between(api, top + 40, bottom - 40)), "r": 16, "hp": 1})
    else:
        s["lob"] -= dt
        if s["lob"] <= 0:
            s["lob"] = 1.8
            c, pl = _centre(boss), _player(api)
            for i in (-1, 1):
                api.fire_projectile(c["x"], boss.y, (pl["x"] - c["x"]) * 0.5 + i * 40,
                                    -abs(pl["y"] - c["y"]) * 0.4 - 120,
                                    _enemy_shot(boss, gravity=700, radius=7, ttl=6))
        if s["timer"] <= 0:
            s["mode"], s["timer"], s["wave"], s["targets"] = "flood", 5.5, 1, []


def _tide_hit(boss, proj, api):
    return {"damage": _dmg(proj) * 1.5 if boss.bonus["mode"] == "ebb" else 0}


def _tide_hud(boss, s):
    if s["mode"] == "flood":
        return "FLOOD · SHELL SEALED · DODGE THE GAP", "#9fe9ff"
    return "EBB · CRACK THE PEARL", "#ffe39a"


# --------------------------------------------------------------------------- 2. Echo Titan
def _echo_init(arena):
    return {"t": 0, "mode": "guard", "timer": 1.8, "sample": 0, "history": [], "markers": [], "hold": False}


def _echo_update(boss, dt, api):
    s, p2, c, pl = boss.bonus, boss.phase == 2, _centre(boss), None
    pl = _player(api)
    s["t"] += dt
    s["sample"] -= dt
    if s["sample"] <= 0:
        s["sample"] = 0.2
        s["history"].append({"x": _js_round(pl["x"]), "y": _js_round(pl["y"])})
        if len(s["history"]) > 40:
            s["history"].pop(0)
    for m in s["markers"]:
        if m["done"] or s["t"] < m["fireAt"]:
            continue
        m["done"] = True
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            api.fire_projectile(m["x"], m["y"], dx * 170, dy * 170, _enemy_shot(boss, ttl=1.1))
        _fire_at(boss, api, c["x"], c["y"], m["x"], m["y"], 330, {"ttl": 3})
        s["lastFire"] = s["t"]
    if s["mode"] == "guard":
        s["timer"] -= dt
        if s["timer"] <= 0:
            ages = [1.4, 2.2, 3.0, 4.2, 5.0] if p2 else [1.6, 2.4, 3.2]
            markers = []
            for i, age in enumerate(ages):
                idx = max(0, len(s["history"]) - 1 - _js_round(age / 0.2))
                sample = s["history"][idx] if idx < len(s["history"]) else {"x": pl["x"], "y": pl["y"]}
                markers.append({"x": sample["x"], "y": sample["y"], "born": s["t"],
                                "fireAt": s["t"] + 0.75 + i * 0.28, "done": False})
            s["markers"] = markers
            s["mode"], s["lastFire"] = "recall", s["t"]
    elif s["mode"] == "recall":
        if s["markers"] and all(m["done"] for m in s["markers"]) and s["t"] - s["lastFire"] > 0.6:
            s["mode"], s["timer"], s["markers"], s["hold"] = "ring", 2.6, [], True
    else:
        s["timer"] -= dt
        if s["timer"] <= 0:
            s["mode"], s["timer"], s["hold"] = "guard", (1.4 if p2 else 1.9), False


def _echo_hit(boss, proj, api):
    return {"damage": _dmg(proj) if boss.bonus["mode"] == "ring" else 0}


def _echo_hud(boss, s):
    if s["mode"] == "ring":
        return "RINGING · STRIKE NOW", "#fff4c4"
    return ("RECALL · LEAVE YOUR OLD SPOTS" if s["mode"] == "recall" else "RESONANCE BARRIER"), boss.defn["accent"]


# --------------------------------------------------------------------------- 3. Void Crown
def _void_init(arena):
    return {"t": 0, "mode": "hidden", "veil": 1, "alpha": 0.07, "pulse": 1.6, "tp": 2.5,
            "wasOpen": False, "decoy": None, "hold": False}


def _void_update(boss, dt, api):
    s, p2, arena, is_open = boss.bonus, boss.phase == 2, boss.arena, api.window_open is True
    s["t"] += dt
    s["hold"] = is_open
    s["mode"] = "revealed" if is_open else "hidden"
    target, rate = (0 if is_open else 1), (7 if is_open else 1.6)
    s["veil"] = _clamp(s["veil"] + _sign(target - s["veil"]) * rate * dt, 0, 1)
    if abs(target - s["veil"]) < rate * dt:
        s["veil"] = target
    s["alpha"] = 1 - 0.93 * s["veil"]

    def teleport():
        top = _band(arena)["top"]
        boss.x = _between(api, arena["x"] + 16, arena["x"] + arena["w"] - boss.w - 16)
        boss.y = _between(api, top, max(top, arena["y"] - boss.h - 4))
        s["tp"] = 2.2 if p2 else 3.2
        s["decoy"] = ({"x": _js_round(2 * arena["x"] + arena["w"] - (boss.x + boss.w / 2)),
                       "y": _js_round(boss.y + boss.h / 2)} if p2 else None)

    if is_open:
        s["wasOpen"], s["decoy"] = True, None
        return
    if s["wasOpen"]:
        s["wasOpen"] = False
        teleport()
        s["pulse"] = max(s["pulse"], 1)
    s["tp"] -= dt
    if s["tp"] <= 0:
        teleport()
    if p2 and not s["decoy"]:
        teleport()
    s["pulse"] -= dt
    if s["pulse"] <= 0:
        s["pulse"] = 1.5 if p2 else 2.2
        c, speed = _centre(boss), boss.defn["projectile"]["speed"] * 0.82
        _fire_ring(boss, api, c["x"], c["y"], 12, speed)
        if s["decoy"]:
            _fire_ring(boss, api, s["decoy"]["x"], s["decoy"]["y"], 12, speed, {}, 0.26)


def _void_hit(boss, proj, api):
    return {"damage": _dmg(proj) if api.window_open is True else 0}


def _void_hud(boss, s):
    return ("REVEALED · STRIKE", "#f6c6ff") if s["mode"] == "revealed" else ("", boss.defn["accent"])


# --------------------------------------------------------------------------- 4. Thorn Sovereign
def _thorn_init(arena):
    return {"t": 0, "mode": "guarded", "pods": [], "cd": 1.5, "ring": 1.2}


def _thorn_update(boss, dt, api):
    s, p2, arena = boss.bonus, boss.phase == 2, boss.arena
    bottom, bloom = _band(arena)["bottom"], (5.5 if p2 else 7)
    s["t"] += dt
    _consume_hits(s["pods"], api.player_projectiles)
    s["pods"] = [p for p in s["pods"] if p["hp"] > 0]
    for pod in s["pods"]:
        pod["age"] += dt
        if pod["age"] >= bloom:
            pod["hp"] = 0
            _fire_ring(boss, api, pod["x"], pod["y"], 8, 230, {"radius": 5})
            if not boss.defeated:
                boss.health = min(boss.max_health, boss.health + boss.max_health * 0.03)
        elif p2:
            pod["fire"] -= dt
            if pod["fire"] <= 0:
                pod["fire"] = 2.4
                pl = _player(api)
                _fire_at(boss, api, pod["x"], pod["y"], pl["x"], pl["y"], 240, {"radius": 5})
    s["pods"] = [p for p in s["pods"] if p["hp"] > 0]
    if not s["pods"]:
        s["cd"] -= dt
        if s["cd"] <= 0:
            count = 4 if p2 else 3
            for i in range(count):
                s["pods"].append({
                    "x": _js_round(arena["x"] + arena["w"] * (i + 1) / (count + 1) + _between(api, -40, 40)),
                    "y": _js_round(bottom - 6), "r": 20, "hp": 2, "age": 0, "fire": 1.5 + i * 0.4})
            s["cd"] = 4.5
    s["mode"] = "guarded" if s["pods"] else "exposed"
    s["ring"] -= dt
    if s["ring"] <= 0:
        s["ring"] = boss.defn["attackInterval"] * (0.65 if p2 else 1) * 1.4
        c = _centre(boss)
        _fire_ring(boss, api, c["x"], c["y"], 10, boss.defn["projectile"]["speed"])


def _thorn_hit(boss, proj, api):
    return {"damage": 0 if boss.bonus["pods"] else _dmg(proj)}


def _thorn_hud(boss, s):
    if s["pods"]:
        return f"SEEDPODS {len(s['pods'])} · SEVER THEM BEFORE THEY BLOOM", "#d9ffb0"
    return "ROOTS SEVERED · STRIKE", "#fff2a6"


# --------------------------------------------------------------------------- 5. Whiteout
def _mirror_init(arena):
    return {"t": 0, "mode": "ward", "angle": -math.pi / 2, "target": -math.pi / 2, "step": 2.6, "atk": 1.8, "flash": 0}


def _mirror_update(boss, dt, api):
    s, p2, c, pl = boss.bonus, boss.phase == 2, _centre(boss), _player(api)
    s["t"] += dt
    s["flash"] = max(0, s["flash"] - dt)
    rate = 3
    if p2:
        s["target"] = math.atan2(pl["y"] - c["y"], pl["x"] - c["x"])
        rate = 1.1
    else:
        s["step"] -= dt
        if s["step"] <= 0:
            s["step"] = 2.6
            s["target"] += math.pi / 2
    diff = math.atan2(math.sin(s["target"] - s["angle"]), math.cos(s["target"] - s["angle"]))
    s["angle"] += _clamp(diff, -rate * dt, rate * dt)
    s["atk"] -= dt
    if s["atk"] <= 0:
        s["atk"] = boss.defn["attackInterval"] * (0.65 if p2 else 1)
        base, speed = math.atan2(pl["y"] - c["y"], pl["x"] - c["x"]), boss.defn["projectile"]["speed"]
        for i in range(-3, 4):
            a = base + i * 0.12
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed, _enemy_shot(boss))


def _mirror_hit(boss, proj, api):
    s, c = boss.bonus, _centre(boss)
    vx, vy = proj.get("vx"), proj.get("vy")
    moving = vx is not None and vy is not None and (vx or vy)
    src = math.atan2(-vy, -vx) if moving else math.atan2(proj["y"] - c["y"], proj["x"] - c["x"])
    if _angle_gap(src, s["angle"]) <= math.pi / 3:
        s["flash"] = 0.25
        if getattr(api, "fire_projectile", None) and getattr(api, "player_bounds", None):
            pl = _player(api)
            _fire_at(boss, api, proj["x"], proj["y"], pl["x"], pl["y"], 320, {"radius": 5})
        return {"damage": 0, "reflected": True}
    return {"damage": _dmg(proj) * 1.25}


def _mirror_hud(boss, s):
    return "MIRROR WARD · HIT THE FLANK", "#e8fbff"


# --------------------------------------------------------------------------- 6. Pressure King
def _pressure_init(arena):
    return {"t": 0, "mode": "cruise", "timer": 2.4, "mines": [], "order": [], "det": 0, "detT": 0,
            "drop": 0, "dir": 1, "bolt": 1.2, "hold": False}


def _pressure_update(boss, dt, api):
    s, p2, arena, c = boss.bonus, boss.phase == 2, boss.arena, _centre(boss)
    s["t"] += dt
    mode = s["mode"]
    if mode == "cruise":
        s["timer"] -= dt
        s["bolt"] -= dt
        if s["bolt"] <= 0:
            s["bolt"] = 1.5
            pl = _player(api)
            _fire_at(boss, api, c["x"], c["y"], pl["x"], pl["y"], boss.defn["projectile"]["speed"] * 0.75)
        if s["timer"] <= 0:
            s["mode"], s["timer"] = "telegraph", 0.7
            s["dir"] = 1 if c["x"] < arena["x"] + arena["w"] / 2 else -1
            boss.dash_state = {"phase": "telegraph", "timer": 0.7}
    elif mode == "telegraph":
        s["timer"] -= dt
        if s["timer"] <= 0:
            # Dash to the far wall only; the timer matches real travel so mines never pile up there.
            speed = 520
            distance = (arena["x"] + arena["w"] - 8 - (boss.x + boss.w)) if s["dir"] > 0 else boss.x - (arena["x"] + 8)
            boss.vx = s["dir"] * speed
            boss.dash_state = {"phase": "dashing", "timer": max(0.5, distance / speed)}
            s["mode"], s["drop"], s["mines"] = "dash", 0, []
            s["order"], s["det"], s["detT"] = [], 0, 0
    elif mode == "dash":
        s["drop"] -= dt
        if s["drop"] <= 0 and len(s["mines"]) < 20:
            s["drop"] = 0.2
            s["mines"].append({"x": _js_round(c["x"]), "y": _js_round(c["y"])})
        if not boss.dash_state:
            n = len(s["mines"])
            s["order"] = ([i // 2 if i % 2 == 0 else n - 1 - (i - 1) // 2 for i in range(n)] if p2 else list(range(n)))
            s["det"], s["detT"], s["mode"] = 0, 0.4, "wake"
    elif mode == "wake":
        s["detT"] -= dt
        while s["detT"] <= 0 and s["det"] < len(s["order"]):
            mine = s["mines"][s["order"][s["det"]]] if s["order"][s["det"]] < len(s["mines"]) else None
            if mine:
                api.fire_projectile(mine["x"], mine["y"], 0, -260, _enemy_shot(boss, radius=7, ttl=1.6))
                api.fire_projectile(mine["x"], mine["y"], 0, 260, _enemy_shot(boss, radius=7, ttl=1.6))
                mine["gone"] = True
            s["det"] += 1
            s["detT"] += 0.14
        if s["det"] >= len(s["order"]):
            s["mode"], s["timer"], s["mines"], s["hold"] = "spent", 2.8, [], True
    else:
        s["timer"] -= dt
        if s["timer"] <= 0:
            s["mode"], s["timer"], s["hold"] = "cruise", (1.6 if p2 else 2.2), False


def _pressure_hit(boss, proj, api):
    return {"damage": _dmg(proj) * 1.4 if boss.bonus["mode"] == "spent" else 0}


def _pressure_hud(boss, s):
    if s["mode"] == "spent":
        return "EXHAUSTED · STRIKE", "#aefcf4"
    if s["mode"] == "wake":
        return "PRESSURE COLUMNS · FIND THE GAPS", boss.defn["accent"]
    return "PRESSURE ARMOUR", boss.defn["accent"]


# --------------------------------------------------------------------------- 7. Ragnarok Jotunn
def _rune_init(arena):
    band = _band(arena)
    top, bottom = band["top"], band["bottom"]
    spots = [(0.18, bottom - 90), (0.5, top + 70), (0.82, (top + bottom) / 2)]
    return {"t": 0, "mode": "show", "timer": 0, "seq": [], "prog": 0,
            "runes": [{"x": _js_round(arena["x"] + arena["w"] * fx), "y": _js_round(y), "r": 20, "hp": 1, "flash": 0}
                      for fx, y in spots],
            "atk": 2.2, "hold": False, "fresh": True}


def _rune_update(boss, dt, api):
    s, p2, c, pl = boss.bonus, boss.phase == 2, _centre(boss), _player(api)
    s["t"] += dt
    for rune in s["runes"]:
        rune["flash"] = max(0, rune["flash"] - dt)

    def new_sequence():
        length, seq = (4 if p2 else 3), []
        if p2:  # never repeat a rune back to back, so a fixed rng cannot loop forever
            while len(seq) < length:
                if seq:
                    seq.append((seq[-1] + 1 + (math.floor(_between(api, 0, 2)) % 2)) % 3)
                else:
                    seq.append(math.floor(_between(api, 0, 3)) % 3)
        else:
            pool = [0, 1, 2]
            while pool:
                seq.append(pool.pop(math.floor(_between(api, 0, len(pool))) % len(pool)))
        s["seq"], s["prog"], s["mode"], s["timer"], s["hold"] = seq, 0, "show", 0, False

    if s["fresh"] or not s["seq"]:
        s["fresh"] = False
        new_sequence()
    if s["mode"] != "open":
        s["atk"] -= dt
        if s["atk"] <= 0:
            s["atk"] = boss.defn["attackInterval"] * (0.65 if p2 else 1) * 1.3
            base, speed = math.atan2(pl["y"] - c["y"], pl["x"] - c["x"]), boss.defn["projectile"]["speed"] * 0.85
            for i in range(-3, 4):
                a = base + i * 0.1
                api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed, _enemy_shot(boss))
    if s["mode"] == "show":
        s["timer"] += dt
        if s["timer"] >= len(s["seq"]) * 0.8:
            s["mode"], s["timer"] = "input", (7 if p2 else 8)
    elif s["mode"] == "input":
        s["timer"] -= dt
        for hit in _consume_hits(s["runes"], api.player_projectiles, False):
            if s["mode"] != "input":
                break
            if hit["index"] == s["seq"][s["prog"]]:
                s["runes"][hit["index"]]["flash"] = 0.4
                s["prog"] += 1
            else:
                s["mode"], s["timer"] = "broken", 1.4
                _fire_ring(boss, api, c["x"], c["y"], 12, boss.defn["projectile"]["speed"] * 0.8)
        if s["mode"] == "input" and s["prog"] >= len(s["seq"]):
            s["mode"], s["timer"], s["hold"] = "open", 4.5, True
        elif s["mode"] == "input" and s["timer"] <= 0:
            s["mode"], s["timer"] = "broken", 1.4
    else:
        s["timer"] -= dt
        if s["timer"] <= 0:
            new_sequence()


def _rune_hit(boss, proj, api):
    return {"damage": _dmg(proj) * 2 if boss.bonus["mode"] == "open" else 0}


def _rune_hud(boss, s):
    if s["mode"] == "show":
        return "WATCH THE RUNES", boss.defn["accent"]
    if s["mode"] == "input":
        return f"STRIKE THE RUNES IN ORDER {s['prog']}/{len(s['seq'])}", boss.defn["accent"]
    if s["mode"] == "open":
        return "HEART EXPOSED · STRIKE", "#ffffff"
    return "THE SEAL HOLDS", boss.defn["accent"]


# --------------------------------------------------------------------------- 8. Primordial Convergence
def _convergence_init(arena):
    return {"t": 0, "mode": "cycle", "timer": 0.7, "cycle": -1, "hold": False, "dash": 0, "dashVx": 0}


def _convergence_update(boss, dt, api):
    s, p2 = boss.bonus, boss.phase == 2
    s["t"] += dt
    if s["dash"] > 0:
        boss.x = _clamp(boss.x + s["dashVx"] * dt,
                        boss.arena["x"] + 10, boss.arena["x"] + boss.arena["w"] - boss.w - 10)
        s["dash"] = max(0, s["dash"] - dt)
        if s["dash"] == 0:
            s["hold"] = False
    s["timer"] -= dt
    if s["timer"] > 0:
        return
    s["timer"] = boss.defn["attackInterval"] * (0.65 if p2 else 1)
    s["cycle"] = (s["cycle"] + 1) % 7
    cycle = s["cycle"]
    colours = ["#ff9d73", "#f4d58d", "#cf8aff", "#a9ef83", "#d8f6ff", "#4ef6e6", "#f2caff"]
    speed = boss.defn["projectile"]["speed"] * (1.12 if p2 else 1)
    c, pl = _centre(boss), _player(api)
    if cycle == 0:
        direction = _sign(pl["x"] - c["x"]) or 1
        for i in (-1, 0, 1):
            api.fire_projectile(c["x"], c["y"], direction * speed, i * 95,
                                _enemy_shot(boss, damage=1, color=colours[0], gravity=180, ttl=5))
    elif cycle == 1:
        angle = math.atan2(pl["y"] - c["y"], pl["x"] - c["x"])
        for i in range(-2, 3):
            a = angle + i * 0.22
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed,
                                _enemy_shot(boss, damage=1, color=colours[1], gravity=0, ttl=5))
    elif cycle == 2:
        s["hold"], s["dash"], s["dashVx"] = True, 0.55, (_sign(pl["x"] - c["x"]) or 1) * 360
        api.fire_projectile(c["x"], c["y"], (_sign(pl["x"] - c["x"]) or 1) * speed, 0,
                            _enemy_shot(boss, damage=1, color=colours[2], gravity=0, ttl=4))
    elif cycle in (3, 5):
        count = 10 if cycle == 3 else 14
        offset = math.pi / count if cycle == 5 else 0
        for i in range(count):
            a = math.tau * i / count + offset
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed,
                                _enemy_shot(boss, damage=1, color=colours[cycle], gravity=0, ttl=5))
    elif cycle == 4:
        boss.x = _clamp(pl["x"] - boss.w / 2, boss.arena["x"] + 10,
                        boss.arena["x"] + boss.arena["w"] - boss.w - 10)
        c = _centre(boss)
        for i in range(8):
            a = math.tau * i / 8
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed,
                                _enemy_shot(boss, damage=1, color=colours[4], gravity=0, ttl=4))
    else:
        angle = math.atan2(pl["y"] - c["y"], pl["x"] - c["x"])
        for i in range(-2, 3):
            a = angle + i * 0.32
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed, math.sin(a) * speed,
                                _enemy_shot(boss, damage=1, color=colours[6], gravity=0, ttl=5))
        for i in range(8):
            a = math.tau * i / 8
            api.fire_projectile(c["x"], c["y"], math.cos(a) * speed * 0.72, math.sin(a) * speed * 0.72,
                                _enemy_shot(boss, damage=1, color=colours[5], gravity=0, ttl=4))


def _convergence_hit(boss, proj, api):
    return {"damage": _dmg(proj)}


def _convergence_hud(boss, s):
    return "SEVEN REALMS · CONVERGENCE", "#b8fff0"


# --------------------------------------------------------------------------- rule registry
@dataclass(frozen=True)
class Rule:
    modes: tuple
    init: Callable
    update: Callable
    hit: Callable
    hud: Callable


RULES = {
    "tide-cycle": Rule(("flood", "ebb"), _tide_init, _tide_update, _tide_hit, _tide_hud),
    "echo-recall": Rule(("guard", "recall", "ring"), _echo_init, _echo_update, _echo_hit, _echo_hud),
    "void-veil": Rule(("hidden", "revealed"), _void_init, _void_update, _void_hit, _void_hud),
    "thorn-regrowth": Rule(("guarded", "exposed"), _thorn_init, _thorn_update, _thorn_hit, _thorn_hud),
    "mirror-ward": Rule(("ward",), _mirror_init, _mirror_update, _mirror_hit, _mirror_hud),
    "pressure-wake": Rule(("cruise", "telegraph", "dash", "wake", "spent"),
                          _pressure_init, _pressure_update, _pressure_hit, _pressure_hud),
    "rune-sequence": Rule(("show", "input", "broken", "open"), _rune_init, _rune_update, _rune_hit, _rune_hud),
    "convergence-cycle": Rule(("cycle",), _convergence_init, _convergence_update, _convergence_hit, _convergence_hud),
}
BONUS_RULES = tuple(RULES)
BONUS_RULE_FOR = {d["id"]: d["bonusRule"] for d in BONUS_BOSS_DEFS.values() if d.get("bonusRule")}
BONUS_RULE_FOR["primordial-convergence"] = "convergence-cycle"

_RULE_STATE_KEYS = {
    "tide-cycle": ({"t", "mode", "timer", "wave", "side", "lob", "targets"}, set()),
    "echo-recall": ({"t", "mode", "timer", "sample", "history", "markers", "hold"}, {"lastFire"}),
    "void-veil": ({"t", "mode", "veil", "alpha", "pulse", "tp", "wasOpen", "decoy", "hold"}, set()),
    "thorn-regrowth": ({"t", "mode", "pods", "cd", "ring"}, set()),
    "mirror-ward": ({"t", "mode", "angle", "target", "step", "atk", "flash"}, set()),
    "pressure-wake": ({"t", "mode", "timer", "mines", "order", "det", "detT", "drop", "dir", "bolt", "hold"}, set()),
    "rune-sequence": ({"t", "mode", "timer", "seq", "prog", "runes", "atk", "hold", "fresh"}, set()),
    "convergence-cycle": ({"t", "mode", "timer", "cycle", "hold", "dash", "dashVx"}, set()),
}


def _finite_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _records_valid(records: Any, required: set[str], optional: set[str] = frozenset()) -> bool:
    return (
        isinstance(records, list) and len(records) <= 64
        and all(isinstance(item, dict) and required.issubset(item)
                and set(item).issubset(required | set(optional)) for item in records)
    )


def create_bonus_state(rule: str, arena: dict) -> dict:
    if type(rule) is not str or rule not in RULES:
        raise ValueError(f'Unknown bonus boss rule "{rule}"')
    if (
        not isinstance(arena, dict)
        or not {"x", "y", "w", "h"}.issubset(arena)
        or any(not _finite_number(arena[key]) for key in ("x", "y", "w", "h"))
        or arena["w"] <= 0 or arena["h"] <= 0
    ):
        raise ValueError("Bonus rule arena must contain finite coordinates and positive dimensions.")
    return RULES[rule].init(arena)


def resolve_bonus_hit(boss: "Boss", proj: dict, api) -> dict:
    """What a player shot does to a bonus boss: {damage, reflected?}. Damage 0 means shielded."""
    return RULES[boss.defn["bonusRule"]].hit(boss, proj, api)


def bonus_hud(boss: "Boss"):
    """(caption, colour) for the boss's current rule state, or None. Draw it above the boss."""
    rule = RULES.get(boss.defn.get("bonusRule"))
    if not rule or not boss.bonus or boss.defeated:
        return None
    return rule.hud(boss, boss.bonus)


def validate_bonus_state(boss: "Boss", state) -> bool:
    """Validate an exact registered rule-state schema and bounded JSON values."""
    rule_id = boss.defn.get("bonusRule") or BONUS_RULE_FOR.get(boss.id)
    rule = RULES.get(rule_id)
    if rule is None or not isinstance(state, dict):
        return False
    required, optional = _RULE_STATE_KEYS[rule_id]
    if (
        not required.issubset(state) or not set(state).issubset(required | optional)
        or type(state.get("mode")) is not str or state["mode"] not in rule.modes
    ):
        return False

    def safe(value, depth):
        if value is None or type(value) is bool:
            return True
        if type(value) in (int, float):
            return math.isfinite(value)
        if isinstance(value, str):
            return len(value) <= 40
        if depth > 3:
            return False
        if isinstance(value, list):
            return len(value) <= 64 and all(safe(v, depth + 1) for v in value)
        if isinstance(value, dict):
            return (len(value) <= 24 and all(
                type(key) is str and len(key) <= 40 and safe(item, depth + 1)
                for key, item in value.items()
            ))
        return False

    if not safe(state, 0):
        return False

    numeric_fields = {
        "tide-cycle": ("t", "timer", "wave", "lob"),
        "echo-recall": ("t", "timer", "sample", "lastFire"),
        "void-veil": ("t", "veil", "alpha", "pulse", "tp"),
        "thorn-regrowth": ("t", "cd", "ring"),
        "mirror-ward": ("t", "angle", "target", "step", "atk", "flash"),
        "pressure-wake": ("t", "timer", "detT", "drop", "bolt"),
        "rune-sequence": ("t", "timer", "atk"),
        "convergence-cycle": ("t", "timer", "dash", "dashVx"),
    }[rule_id]
    if any(key in state and not _finite_number(state[key]) for key in numeric_fields):
        return False

    bool_fields = {
        "echo-recall": ("hold",),
        "void-veil": ("wasOpen", "hold"),
        "pressure-wake": ("hold",),
        "rune-sequence": ("hold", "fresh"),
        "convergence-cycle": ("hold",),
    }.get(rule_id, ())
    if any(type(state.get(key)) is not bool for key in bool_fields):
        return False

    record_specs = {
        "tide-cycle": (("targets", {"kind", "x", "y", "r", "hp"}, set()),),
        "echo-recall": (("history", {"x", "y"}, set()), ("markers", {"x", "y", "born", "fireAt", "done"}, set())),
        "thorn-regrowth": (("pods", {"x", "y", "r", "hp", "age", "fire"}, set()),),
        "pressure-wake": (("mines", {"x", "y"}, {"gone"}),),
        "rune-sequence": (("runes", {"x", "y", "r", "hp", "flash"}, set()),),
    }.get(rule_id, ())
    for field_name, fields, optional_fields in record_specs:
        if not _records_valid(state.get(field_name), fields, optional_fields):
            return False

    if rule_id == "echo-recall":
        if "lastFire" in state and not _finite_number(state["lastFire"]):
            return False
        if any(type(item["done"]) is not bool for item in state["markers"]):
            return False
    elif rule_id == "void-veil":
        decoy = state["decoy"]
        if decoy is not None and (
            not isinstance(decoy, dict) or set(decoy) != {"x", "y"}
            or not all(_finite_number(decoy[key]) for key in ("x", "y"))
        ):
            return False
    elif rule_id == "pressure-wake":
        if (
            len(state["mines"]) > 20 or len(state["order"]) > 20
            or type(state["dir"]) is not int or state["dir"] not in (-1, 1)
            or type(state["det"]) is not int or not 0 <= state["det"] <= 20
            or any(type(index) is not int or not 0 <= index < 20 for index in state["order"])
            or len(set(state["order"])) != len(state["order"])
            or (state["mode"] == "wake" and any(index >= len(state["mines"]) for index in state["order"]))
            or (state["mode"] == "dash" and state["order"])
            or (state["mode"] == "spent" and (state["mines"] or state["det"] != len(state["order"])))
            or state["det"] > len(state["order"])
            or any(not all(_finite_number(mine[key]) for key in ("x", "y"))
                   or ("gone" in mine and type(mine["gone"]) is not bool) for mine in state["mines"])
        ):
            return False
    elif rule_id == "rune-sequence":
        if (
            len(state["runes"]) != 3 or len(state["seq"]) not in (0, 3, 4)
            or any(type(index) is not int or not 0 <= index < 3 for index in state["seq"])
            or (len(state["seq"]) == 3 and len(set(state["seq"])) != 3)
            or any(left == right for left, right in zip(state["seq"], state["seq"][1:]))
            or type(state["prog"]) is not int or not 0 <= state["prog"] <= len(state["seq"])
            or any(not all(_finite_number(rune[key]) for key in ("x", "y", "r", "flash"))
                   or rune["r"] <= 0 or type(rune["hp"]) is not int or rune["hp"] < 0
                   for rune in state["runes"])
        ):
            return False
    elif rule_id == "tide-cycle":
        if (
            len(state["targets"]) > 2
            or any(item["kind"] != "pearl" or not all(_finite_number(item[key]) for key in ("x", "y", "r"))
                   or item["r"] <= 0 or type(item["hp"]) is not int or item["hp"] < 1
                   for item in state["targets"])
            or type(state["side"]) is not int or state["side"] not in (-1, 1)
        ):
            return False
    elif rule_id == "thorn-regrowth":
        if (
            len(state["pods"]) > 4
            or any(not all(_finite_number(item[key]) for key in ("x", "y", "r", "age", "fire"))
                   or item["r"] <= 0 or type(item["hp"]) is not int or item["hp"] < 1
                   for item in state["pods"])
        ):
            return False
    elif rule_id == "convergence-cycle":
        if type(state["cycle"]) is not int or not -1 <= state["cycle"] <= 6:
            return False
    return True


# --------------------------------------------------------------------------- boss object + loop
@dataclass
class Boss:
    id: str
    defn: dict
    arena: dict
    x: float
    y: float
    w: float
    h: float
    health: float
    max_health: float
    world: int = 1
    vx: float = 0.0
    vy: float = 0.0
    dir: int = -1
    attack_timer: float = 0.0
    dash_state: Optional[dict] = None
    phase: int = 1
    defeated: bool = False
    defeat_timer: float = 0.0
    hit_flash: float = 0.0
    bonus: Optional[dict] = None


def create_boss(boss_id: str, arena: dict, difficulty: str = "easy") -> Boss:
    """createBoss() for the echo guardians. Hard health is exactly 2x easy, as in the JS."""
    if type(boss_id) is not str:
        raise ValueError("Bonus boss ID must be a string.")
    if (
        not isinstance(arena, dict)
        or not {"x", "y", "w", "h"}.issubset(arena)
        or any(not _finite_number(arena[key]) for key in ("x", "y", "w", "h"))
        or arena["w"] <= 0 or arena["h"] <= 0
    ):
        raise ValueError("Bonus boss arena must contain finite coordinates and positive dimensions.")
    defn = BONUS_BOSS_DEFS.get(boss_id) or (CONVERGENCE_BOSS_DEF if boss_id == "primordial-convergence" else None)
    if defn is None:
        raise ValueError(f"No bonus boss defined for ID {boss_id}.")
    # Keep the rule registry authoritative if generated level data omits the
    # rule field (the final arena intentionally stores only its boss identity).
    rule_id = defn.get("bonusRule") or BONUS_RULE_FOR.get(boss_id)
    if rule_id:
        defn = {**defn, "bonusRule": rule_id}
    if type(difficulty) is not str or difficulty not in ("easy", "hard", "explorer"):
        raise ValueError(f'Unknown difficulty "{difficulty}". Use "easy", "hard" or "explorer".')
    if arena["w"] <= defn["w"] + 16:
        raise ValueError("Bonus boss arena must be wider than the guardian plus patrol margins.")
    max_health = defn["easyHealth"] * (2 if difficulty == "hard" else 1)
    return Boss(
        id=defn["id"], defn=defn, arena=arena, world=defn["world"],
        x=arena["x"] + arena["w"] / 2 - defn["w"] / 2, y=arena["y"] - defn["h"],
        w=defn["w"], h=defn["h"], health=max_health, max_health=max_health,
        attack_timer=defn["attackInterval"] * 0.6,
        bonus=create_bonus_state(rule_id, arena) if rule_id else None,
    )


def damage_boss(boss: Boss, amount: float) -> bool:
    """damageBoss(): returns True when this hit defeats the boss. Phase 2 starts at half health."""
    if not _finite_number(amount) or amount <= 0:
        raise ValueError("Bonus boss damage must be a finite positive number.")
    if boss.defeated:
        return False
    boss.health = max(0, boss.health - amount)
    boss.hit_flash = 0.12
    if boss.health <= boss.max_health / 2:
        boss.phase = 2
    if boss.health <= 0:
        boss.defeated, boss.defeat_timer, boss.vx = True, DEFEAT_ANIMATION_DURATION, 0
        return True
    return False


@dataclass
class BossApi:
    """Concrete `api` for rules. Wire fire_projectile into your projectile system."""
    fire_projectile: Callable[[float, float, float, float, dict], Any]
    player_bounds: dict
    arena: dict
    rng: Callable[[], float] = random.random
    player_projectiles: list = field(default_factory=list)
    window_open: bool = True


def update_boss(boss: Boss, dt: float, api: BossApi) -> None:
    """One frame of boss logic: defeat timer, patrol/dash movement, rule update, then player-shot hits.

    Port of the update loop in src/enemies/index.js. `api.window_open` is the JS `world.bossVulnerable !== false`
    (the sonar weak-point window; keep True if your game has no such window).
    """
    if not isinstance(boss, Boss) or not _finite_number(dt) or dt < 0:
        raise ValueError("Bonus boss update requires a Boss and finite and non-negative delta_time.")
    if (
        not callable(getattr(api, "fire_projectile", None))
        or not isinstance(getattr(api, "player_bounds", None), dict)
        or not isinstance(getattr(api, "arena", None), dict)
        or (getattr(api, "rng", None) is not None and not callable(api.rng))
        or type(getattr(api, "window_open", None)) is not bool
        or not isinstance(getattr(api, "player_projectiles", None), list)
        or len(api.player_projectiles) > 512
    ):
        raise ValueError("Bonus boss API has invalid callback, bounds, RNG, window or projectile collection.")
    for bounds in (api.player_bounds, api.arena):
        if (
            not {"x", "y", "w", "h"}.issubset(bounds)
            or any(not _finite_number(bounds[key]) for key in ("x", "y", "w", "h"))
            or bounds["w"] <= 0 or bounds["h"] <= 0
        ):
            raise ValueError("Bonus boss API bounds must be finite with positive dimensions.")
    for projectile in api.player_projectiles:
        if (
            not isinstance(projectile, dict)
            or any(not _finite_number(projectile.get(key)) for key in ("x", "y", "radius"))
            or projectile["radius"] <= 0
            or ("damage" in projectile and (not _finite_number(projectile["damage"]) or projectile["damage"] < 0))
            or any(key in projectile and not _finite_number(projectile[key]) for key in ("vx", "vy"))
            or ("consumed" in projectile and type(projectile["consumed"]) is not bool)
        ):
            raise ValueError("Bonus boss player projectile has invalid geometry or damage.")
    if (
        not isinstance(getattr(boss, "defn", None), dict)
        or not isinstance(getattr(boss, "arena", None), dict)
        or any(not _finite_number(getattr(boss, key, None))
            for key in ("x", "y", "w", "h", "health", "max_health", "vx", "vy",
                        "attack_timer", "defeat_timer", "hit_flash"))
        or boss.w <= 0 or boss.h <= 0 or boss.max_health <= 0
        or not 0 <= boss.health <= boss.max_health
        or (boss.defeated != (boss.health == 0))
        or boss.defeat_timer < 0 or boss.hit_flash < 0
        or type(boss.dir) is not int or boss.dir not in (-1, 1)
        or type(boss.phase) is not int or boss.phase not in (1, 2)
        or type(boss.defeated) is not bool
        or not validate_bonus_state(boss, boss.bonus)
        or (boss.dash_state is not None and (
            not isinstance(boss.dash_state, dict)
            or set(boss.dash_state) != {"phase", "timer"}
            or boss.dash_state.get("phase") not in ("telegraph", "dashing")
            or not _finite_number(boss.dash_state.get("timer"))
            or boss.dash_state["timer"] < 0
        ))
    ):
        raise ValueError("Bonus boss state is invalid.")
    dt = min(float(dt), 0.25)
    boss.hit_flash = max(0, boss.hit_flash - dt)
    if boss.defeated:
        boss.defeat_timer = max(0, boss.defeat_timer - dt)
        return
    arena = boss.arena
    patrolling = not boss.dash_state and not (boss.bonus and boss.bonus.get("hold"))
    if patrolling:  # echo guardians can stand still (stunned, ringing, exhausted)
        boss.x += boss.defn["walkSpeed"] * boss.dir * dt
        if boss.x <= arena["x"] + 8:
            boss.dir = 1
        if boss.x + boss.w >= arena["x"] + arena["w"] - 8:
            boss.dir = -1
    elif boss.dash_state and boss.dash_state["phase"] == "dashing":
        boss.dash_state["timer"] -= dt
        boss.x += boss.vx * dt
        boss.x = max(arena["x"] + 8, min(boss.x, arena["x"] + arena["w"] - boss.w - 8))
        if boss.dash_state["timer"] <= 0:
            boss.vx, boss.dash_state = 0, None
    elif boss.dash_state and boss.dash_state["phase"] == "telegraph":
        boss.dash_state["timer"] -= dt

    RULES[boss.defn["bonusRule"]].update(boss, dt, api)

    for proj in api.player_projectiles:
        if proj.get("consumed"):
            continue
        r = proj["radius"]
        overlaps = (boss.x < proj["x"] + r and boss.x + boss.w > proj["x"] - r and
                    boss.y < proj["y"] + r and boss.y + boss.h > proj["y"] - r)
        if overlaps:
            proj["consumed"] = True
            hit = resolve_bonus_hit(boss, proj, api)
            if api.window_open and hit["damage"] > 0:
                damage_boss(boss, hit["damage"])
