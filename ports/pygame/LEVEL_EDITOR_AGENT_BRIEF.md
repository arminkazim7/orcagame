# Agent Brief — GUI Level Editor for the Orca Adventure Pygame Port

- Repo: `arminkazim7/orcagame`, work inside `ports/pygame/` (Python 3.10+, `pygame-ce>=2.5.8`).
- Verified against `main` at commit `c7e7712` (2026-12-12). Re-check the line references below if `main` has moved.
- Goal: a mouse-and-keyboard GUI editor that lets a designer build complete, playable levels (platforms, enemies, power-ups, hazards, decorations, start/exit, boss, theme), save them to a file, and play-test them immediately in the real game.

Read this whole file before writing code. Section 2 lists facts about the current code that make this more than "just a GUI": **levels are hard-coded Python and the game has no level file format**, so the deliverable includes a data format, a loader and small engine changes, not only a UI.

---

## 1. Deliverables

1. **Level file format** (JSON, versioned) and a documented schema. See §4.
2. **Loader/validator module** `orca_game/custom_level.py` that turns a level file into the existing `CampaignLevel` dataclass (`orca_game/world.py`) and reports validation errors/warnings. No pygame dependency in this module, so it is unit-testable.
3. **Engine integration** so a custom level can be played with all normal gameplay (movement, enemies, power-ups, checkpoints, lives, boss, exit). See §5.
4. **The editor**: package `orca_game/editor/` started with `python -m orca_game.editor [file.json]` and from `main.py --editor`. See §6–§8.
5. **Icons** for every placeable element, generated procedurally at runtime (no new binary assets required). See §7.
6. **Play-test from the editor** (one key) and return to the editor at the same view/selection afterwards.
7. **Tests** under `ports/pygame/tests/` (headless, `SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`). See §10.
8. **Docs**: a short `docs`-style section in `ports/pygame/README.md` plus `ports/pygame/LEVEL_EDITOR.md` (usage, shortcuts, file format) and a handoff file in `project/architecture/handoffs/AGENT_HANDOFF_PYGAME_LEVEL_EDITOR.md` following the style of the existing handoffs (what changed, what was verified, what was *not* verified).
9. Add the new packages to `[tool.setuptools] packages` in `pyproject.toml` (currently only `orca_game` and `orca_game.bonus`; a new `orca_game.editor` package will not be installed otherwise).

## 2. Facts about the current code that drive the design

Do not assume; these were checked in the repo.

| # | Fact | Where | Consequence |
|---|---|---|---|
| 1 | Every campaign level is a hand-written function (`_create_coral_level_two()` …, 21 of them) returning a frozen `CampaignLevel`. There is no external level file. | `orca_game/world.py` (`create_campaign_level`) | A file format and loader are required (§4). Do **not** convert or edit the 21 authored levels. |
| 2 | `CampaignLevel` fields: `number, id, name, world_id, world_name, width, height, start, exit_bounds, background, theme, platforms, hazards, decorations, enemy_spawn_points, collectibles, boss_id, surface_profile`. | `world.py` | The editor must be able to produce all of these except `surface_profile` (v2). |
| 3 | `EnemySpawnPoint(x, y, platform_index)` carries **no enemy type**. Types are chosen randomly from a table gated by `level.number` (`WalkerSystem._choose_type`), and the count is computed (`BASE_ENEMY_COUNT=4 + number//3`, ×1.5 on hard, repeated across spawn points). | `enemies.py` ~lines 233–425 | For an editor, "place a lionfish here" must spawn exactly a lionfish. **Engine change required**: optional explicit type per spawn point and an "exact placement" mode (§5.2). |
| 4 | There are 15 regular enemy types: walker, flyer, shooter, razorfin, electricRay, undertowEel, bubbleMine, frostWisp, angelfish, clownfish, piranha, swordfish, lionfish, lanternfish, barracuda. Sprites in `assets/enemies/<type>/`. | `enemies.py` `ENEMY_PALETTES`, `AERIAL_TYPES` | Icons/previews can reuse the real enemy sprite sheets via `EnemySpriteSheets` (`orca_game/enemy_sprites.py`). |
| 5 | The puzzle object is chosen by level number (`LevelOnePuzzle` … `LevelTwentyOnePuzzle`), and `Game._check_exit` refuses the exit until `puzzle.completed`. Boss spawn also waits for `puzzle.completed`. About 88 places in `game.py`/`puzzle.py` branch on level number. | `game.py` ~lines 95–120, `_check_exit` ~1189 | Custom levels need a **generic puzzle** (§5.3) and a way to avoid every level-number branch (§5.1). There is a precedent: `Game(tide_trial=...)` swaps `self.world` and uses `TideTrialPuzzle` (`tide_trials.py`). Follow that pattern. |
| 6 | Boss arena = the **last non-one-way platform**, arena rect `(x, y, width, 210)`. `BossSystem.spawn` raises `ValueError` if `arena[2] <= definition.width` or the boss id is unknown. | `game.py` ~157, `bosses.py` ~185 | The editor must enforce/validate: a boss needs a wide solid last platform (§9). |
| 7 | Boss ids (7 campaign): coral-warden, ruin-colossus, abyss-emperor, kelp-guardian, ice-leviathan, hadal-sovereign, frost-jotunn. Sprites exist for them in `assets/bosses/<id>/sheet.svg` (4×6 grid, 512 px frames, loaded by `BossSpriteSheets`, requires an SVG rasterizer). | `boss_sprites.py` | Boss icon in the palette can use frame (row 0, col 0) of the real sheet. If loading fails, fall back to a drawn placeholder; never crash. |
| 8 | Collectible kinds: `powerup` (with `power_up` in `sea-berry`, `golden-krill`, `bubble-shell`, `double-shot`), `life`, `checkpoint`, `badge`. Collectibles have unique string ids; collected state is tracked by id. | `world.py`, `game.py` ~984, `renderer.py` `_draw_collectibles` | Editor must generate unique ids. Power-ups, life, checkpoint, badge are all in scope. |
| 9 | Hazard kinds in authored data: `spikes`, `vent`. Hazard = `(id, kind, x, y, width, height)`. | `world.py` | Support exactly these two in v1. |
| 10 | Decoration kinds in authored data (all purely cosmetic): coral, fan, shell, coral-arch, reef-fan, shell-bed, coral-tower, bubble-column, kelp, kelp-arch, root-pillar, root-tree, vine-wall, leaf-canopy, forest-flower, flower, pillar, statue, urn, mosaic, broken-column, ruin-arch, sunken-vault, seal, rune-stones, rune-arch, crystal, ice-crystal, iceberg, ice-arch, glacier-spire, frozen-cave, snowflake, aurora-ribbon, fjord-bridge, angler, angler-lantern, glow-sponge, biolume-pillar, abyss-crystal, vent, vent-stack, trench-rock, hadal-chimney, pressure-rift, rift-portal, rift-spire. `(kind, x, y, scale)`. Derive this list from `world.py` at runtime (scan authored levels) instead of hard-coding it, so it stays correct. | `world.py` | The game draws decorations **procedurally** (`Renderer._draw_decorations`, a few shape families keyed by substring such as "bubble"/"shell"). There are no decoration image assets. |
| 11 | Theme = 5 pairs: `terrain`, `trim`, `accent`, `detail` colours (hex) and `style` ∈ {coral, ruins, trench, kelp, arctic, hadal, nordic}. Background = `(top_hex, bottom_hex)` gradient. | `world.py` | Provide colour pickers/presets (copy presets from the 7 realms). |
| 12 | `Platform(x, y, width, height, one_way, id, angle)`; width/height must be > 0, angle finite (radians). `GROUND_Y=480`, `WORLD_WIDTH=4800`, `WORLD_HEIGHT=840`, window 960×540, player 66×43. | `models.py`, `config.py` | Use these as defaults and for sanity checks. |
| 13 | Many authored levels also have special mechanics that live in per-level modules: currents, water volumes, pressure domes, movable objects, light beams, devices/puzzles, moving ice floes, surface profile. | `level_*.py`, `puzzle.py`, `environment.py`, `renderer.py` | **Out of scope for v1** (§11). Do not try to expose them. |
| 14 | Progress/saves/badges/journal/resume data are keyed by campaign level number 1–21 and are strictly validated. | `save_data.py`, `resume_data.py`, `journal.py` | Custom levels must **never write to campaign progression, badges, journal or resume data** (§5.4). |
| 15 | The app renders at a fixed 960×540 logical surface scaled to a resizable window (`display_scale.py`: `map_event`, `present`). F1–F21 jump to levels. | `app.py` | The editor is a separate window/loop. It may be larger (suggest 1280×720 default, resizable). F-keys are already taken in the game — don't reuse them in the game loop. |
| 16 | The test suite is 800+ tests and passes; tests construct `Presentation()` and `Game(...)` directly. | `tests/` | Existing tests must keep passing with **no edits** except where a test legitimately needs updating (explain in the handoff). |

## 3. Non-goals and hard constraints

- Do not modify or regenerate the 21 authored levels, the Echo/Convergence stages, boss definitions, or enemy AI.
- Do not add dependencies beyond `pygame-ce` (already required). No tkinter-only features; no native file dialogs (they are unreliable under pygame and absent in the Pygbag/web build). Build an in-app file browser instead (§6.7).
- Keep the style of the codebase: `from __future__ import annotations`, frozen/slotted dataclasses for data, type hints, small modules, comments only where they explain non-obvious behaviour.
- Everything must work with `pygame-ce` on Windows/macOS/Linux and must not crash when the SVG rasterizer or audio is missing.
- The editor must be fully usable **without a mouse** for core actions (the project cares about accessibility). See §6.5.

## 4. Level file format (v1)

JSON, UTF-8, extension `.orcalevel.json`. Default folder: `ports/pygame/custom_levels/` (create on first save; add to `.gitignore` only the `*.autosave.json` files).

```jsonc
{
  "format": "orca-level",
  "version": 1,
  "name": "My Reef Run",
  "author": "",
  "description": "",
  "realm": "coral-coast",            // theme preset id, informational
  "width": 4800,                      // 1600..20000, step 10
  "height": 840,                      // 540..2000
  "start": {"x": 80, "y": 432},
  "exit": {"x": 4690, "y": 390, "w": 70, "h": 90},
  "background": {"top": "#0b7189", "bottom": "#43c6ac"},
  "theme": {"terrain": "#a94f54", "trim": "#ffb36b", "accent": "#ff6f91",
            "detail": "#ffe0a8", "style": "coral"},
  "objective": {"type": "reach_exit"},   // see §5.3
  "boss": null,                       // or {"id": "coral-warden"}
  "platforms": [
    {"id": "p1", "x": 0, "y": 480, "w": 760, "h": 80, "one_way": false, "angle": 0.0}
  ],
  "hazards":      [{"id": "h1", "kind": "spikes", "x": 690, "y": 458, "w": 70, "h": 22}],
  "decorations":  [{"kind": "coral", "x": 350, "y": 470, "scale": 1.2}],
  "enemies": [
    {"id": "e1", "type": "walker", "x": 300, "y": 360, "platform": "p1"}
  ],
  "collectibles": [
    {"id": "c1", "kind": "powerup", "power_up": "sea-berry", "x": 520, "y": 350},
    {"id": "c2", "kind": "life", "x": 4200, "y": 410},
    {"id": "c3", "kind": "checkpoint", "x": 2200, "y": 465},
    {"id": "c4", "kind": "badge", "x": 2740, "y": 378}
  ]
}
```

Rules:
- Platforms are referenced by **id** in the file (not by index); the loader converts to `platform_index` for `EnemySpawnPoint`. Moving/deleting platforms must keep references valid (deleting a platform detaches its enemies and warns).
- Unknown top-level keys are preserved on load/save (forward compatibility). Unknown `kind`/`type` values load as a visible "unknown" placeholder and raise a validation **warning**, not a crash.
- A bad file must produce a readable error list in the editor, never a traceback.
- Write atomically (temp file + rename) and keep one `.bak` of the previous save.
- Provide `to_campaign_level(data) -> CampaignLevel` and `from_campaign_level(level) -> dict` (the second lets the editor **import any of the 21 authored levels as a starting point** — a very useful feature; simple fields only, mechanics from §2 row 13 are dropped with a notice).

## 5. Engine integration (keep changes minimal and covered by tests)

### 5.1 Entry point
Add a way to start a game from a custom level without touching level-number branches: for example `Game(custom_level=<CampaignLevel + objective info>, difficulty=..., coop=...)` modelled on how `tide_trial` is handled in `Game.__init__`. Use a reserved level number for internal logic (suggest `0` or a high sentinel such as `900`) and make sure that **no** level-number-specific code (puzzle classes, `PressureDepthSystem` for 18, surface/breath systems, walker type gating) is triggered by it. Audit the ~88 `number ==` / `level_number ==` sites and list in the handoff which you checked.

### 5.2 Explicit enemy placement
- Add optional `enemy_type: str | None = None` to `EnemySpawnPoint` (default `None` keeps every existing level byte-for-byte identical — assert this with a test that compares the spawn roll results of all 21 levels before/after).
- In `WalkerSystem._spawn_level_walkers`, when the level is a custom/exact level: create **exactly one enemy per placed spawn point** with its declared type, at the placed `x, y`, with patrol bounds from the referenced platform, no random extra enemies, no difficulty count multiplier (hard mode still applies speed/damage via `DIFFICULTY`). Make sure the shared `self.rng` consumption stays deterministic.

### 5.3 Generic objective/puzzle
Create `CustomLevelPuzzle` implementing exactly the attributes/methods that `Game` uses on `self.puzzle` (see the list below) with a data-driven objective:
- `reach_exit` (default): `completed = True` immediately.
- `collect_all_badges`, `collect_n` (count of badges or power-ups), `defeat_boss` (requires a boss), `defeat_all_enemies`.
`Game` accesses on `self.puzzle`: `last_hint, update, states, progress, completed, sonar, update_boss_station, is_boss_vulnerable, floe_transform, emit_call, update_environment, update_entities_current, update_companion, update_anchor, thermal_warning, player_is_riding_floe, nearest, light_obstacles, interact, interact_from_shade, gate_blocked, devices, definition, update_shade_occupancy, update_floes`. Match the signatures by reading `TideTrialPuzzle` and a simple authored puzzle; no-op the ones that do not apply. `progress` must return `(solved, total)` so the existing "route is sealed (x/y)" message works.
- If the level has a boss, the boss must spawn when the objective prerequisites are met (default: on first reaching the boss arena start, or immediately when objective is `reach_exit`/`defeat_boss`) and the exit must stay locked until the boss-defeat event, as in authored levels. Reuse `_start_boss_if_ready`; document the chosen trigger.

### 5.4 Isolation from campaign progress
Custom runs must not: unlock levels, award campaign badges, write the Expedition Journal, create/overwrite the campaign resume snapshot, or appear in the world map atlas. Easiest: a `custom` flag on `Game` that the app/progress code checks before saving. Verify with a test that completing a custom level leaves the save data unchanged.

### 5.5 Launching custom levels outside the editor
Add a minimal "Custom Levels" entry to the title/atlas flow (or a command line `main.py --level path.orcalevel.json`) that lists files in `custom_levels/` and plays one. Keep it small; the editor's play-test is the primary path. (Note: another change is in flight so that campaign navigation routes to the atlas rather than the text "worlds" menu — do not depend on the `worlds` screen.)

## 6. Editor UX specification

### 6.1 Layout (default 1280×720, resizable, minimum 960×540)
```
┌──────────────────────────────────────────────────────────────────────────┐
│ Menu bar: File  Edit  View  Level  Play  Help                            │
├────────┬─────────────────────────────────────────────────┬───────────────┤
│ Tool   │                                                 │ Properties    │
│ palette│                 Canvas (scrollable world view)  │ (selected     │
│ (icons │                                                 │  object / or  │
│ grid)  │                                                 │  level props) │
│        │                                                 │               │
├────────┴─────────────────────────────────────────────────┴───────────────┤
│ Status bar: cursor world x,y | zoom | snap | selection | validation count│
└──────────────────────────────────────────────────────────────────────────┘
        + mini-map (bottom-right of canvas), + validation panel (toggle)
```
The canvas draws the level as the game would: the vertical gradient background, platforms in theme colours (reuse the game's drawing code where practical — `Renderer._draw_platforms`, `_draw_hazards`, `_draw_decorations`, `_draw_collectibles`, `_draw_exit` — by refactoring them to accept a camera/world; if reuse is invasive, write editor-specific draw code that matches the look). Enemies are drawn with their real sprites (frame 0 of the idle row). Overlay (toggle): grid, platform ids, enemy patrol ranges, boss arena rectangle, player jump-reach guide, camera-viewport rectangle (960×540) at the cursor.

### 6.2 Palette (left) — every placeable thing has an icon, name and tooltip
Tabs or collapsible groups, 40×40 px icons (see §7), searchable (type to filter):
1. **Select / Move** (default), **Pan**, **Erase**
2. **Terrain**: solid platform, one-way platform, slope (one-way with angle)
3. **Hazards**: spikes, vent
4. **Enemies**: all 15 types
5. **Collectibles**: sea-berry, golden-krill, bubble-shell, double-shot, extra life, checkpoint, badge
6. **Decorations**: all kinds (scrollable grid)
7. **Markers**: player start, exit zone
8. **Boss**: 7 guardians (single boss max; placing replaces)

### 6.3 Mouse controls
| Action | Input |
|---|---|
| Place selected item | Left click (platforms/hazards/exit: click-drag a rectangle; shows live size) |
| Select | Left click on object; Shift-click adds/removes; drag empty space = box select |
| Move | Drag selection (snaps to grid; hold Alt to disable snap) |
| Resize rectangle objects | Drag the 8 handles |
| Rotate sloped platform | Drag rotate handle (snap 5°; Shift = free) |
| Pan | Middle-mouse drag, or Space + left drag, or right-drag on empty space |
| Zoom | Mouse wheel (zoom to cursor), Ctrl+wheel = horizontal scroll, Shift+wheel = vertical scroll |
| Context menu | Right-click on object: Duplicate, Delete, Bring to front, Properties… |
| Erase | Erase tool click, or Delete key on selection |
| Palette | Click icon to arm tool; double-click an object in canvas to arm the same kind |
| Tooltips | Hover 0.5 s over any icon or button |

### 6.4 Keyboard shortcuts (all must appear in a Help overlay on `F1` or `?`)
| Key | Action |
|---|---|
| `Ctrl+N/O/S`, `Ctrl+Shift+S` | New / Open / Save / Save as |
| `Ctrl+Z`, `Ctrl+Y` / `Ctrl+Shift+Z` | Undo / Redo (unlimited within session, ≥200 steps) |
| `Ctrl+C/X/V`, `Ctrl+D` | Copy / Cut / Paste (at cursor) / Duplicate |
| `Delete`/`Backspace` | Delete selection |
| `Ctrl+A`, `Esc` | Select all / Clear selection or cancel tool |
| Arrow keys | Nudge selection by one grid step; `Shift` = 10 steps; `Alt` = 1 px |
| `G` | Toggle grid; `Shift+G` cycle grid size (10/20/40/80) |
| `S` | Toggle snap |
| `+` / `-` / `0` | Zoom in / out / reset (1:1) |
| `Home`, `End` | Jump to start marker / exit marker |
| `Tab` / `Shift+Tab` | Cycle selection through objects in x order (keyboard-only editing) |
| `1`–`8` | Switch palette group; `[` `]` cycle item within group |
| `Enter` | Place the armed item at the canvas centre/cursor (keyboard-only placement) |
| `F5` | Play-test from the start; `Shift+F5` play-test from the cursor/selected checkpoint |
| `F6` | Toggle validation panel; `F7` toggle overlays; `F8` toggle mini-map |
| `Ctrl+L` | Level properties (name, size, theme, objective, boss) |
| `PageUp/PageDown` | Move selection forward/back in draw order (decorations) |

### 6.5 Keyboard-only and accessibility requirements
- Every command reachable by mouse is reachable by keyboard (menus open with `Alt+letter` or `F10`, arrow-navigable, Enter to activate, Esc to close).
- Visible focus ring on the focused widget; text fields support typing numbers, `Tab` to next field, `Enter` to commit, `Esc` to revert.
- Sufficient contrast, UI scalable with `Ctrl+Shift++` / `Ctrl+Shift+-` (UI scale 100–200%), colour-blind-safe validation markers (use icon + shape, not colour alone).
- Optional: announce selection/validation changes through the same spoken-output hook the game already uses for accessibility if one exists (`accessibility` extra in `pyproject.toml`: `accessible-output3`, `pyttsx3`); degrade silently if unavailable.

### 6.6 Properties panel (right)
Shows editable fields for the selection (numeric fields with drag-scrub and typed entry, dropdowns, colour pickers with hex entry and the 7 realm presets, checkboxes):
- Platform: x, y, w, h, one-way, angle, id
- Hazard: kind, x, y, w, h
- Enemy: type, x, y, host platform (dropdown or "nearest"), read-only patrol range
- Collectible: kind / power-up, x, y (auto-generated id shown read-only)
- Decoration: kind, x, y, scale (0.5–3.0)
- Start/exit: x, y, (exit) w, h
- Level (nothing selected): name, author, description, width, height, background gradient, theme colours + style, objective type/target, boss
- Multi-selection: shared fields only (x/y offset, delete, align left/right/top/bottom/centre, distribute evenly)

### 6.7 File handling
- In-app file browser dialog (list of `custom_levels/*.orcalevel.json`, new-name field, delete/rename, preview thumbnail optional).
- "Import authored level…" lists the 21 campaign levels; creates an editable copy (see §4).
- Autosave every 60 s to `<name>.autosave.json`; offer recovery on next launch after a crash.
- Dirty-flag in the title bar (`*`); confirm dialog (Save / Discard / Cancel) on New, Open, Quit.

### 6.8 Play-test
- `F5` saves a temp copy, validates (errors block play with a clear message and select the offending object; warnings do not), launches the real `Game` in the same window using the existing renderer/controls/display scaling, and on `Esc` → "Return to editor" (or on level complete/quit) restores the editor state exactly (view, selection, undo history).
- `Shift+F5` starts from the selected checkpoint or the cursor position (set the player start for that run only).
- Play-test must not touch campaign saves (§5.4).

## 7. Icons

No external art is required. Generate every icon procedurally into a cache at startup (lazy, per palette group) and keep them crisp at 40×40 and 24×24:
- **Enemies**: crop the idle frame from the real sheets in `assets/enemies/<type>/` via `EnemySpriteSheets`; fall back to a coloured circle using `ENEMY_PALETTES[type]` with the first letter if loading fails.
- **Boss**: first frame of `assets/bosses/<id>/sheet.svg` (guarded; fallback silhouette with the boss colour).
- **Collectibles**: reuse the colours/shapes in `Renderer._draw_collectibles` (sea-berry `(255,183,109)`, golden-krill `(255,220,111)`, bubble-shell `(141,225,238)`, life `(255,139,158)`, checkpoint `(128,232,198)`, badge `(255,232,151)`) with a small glyph per kind so they are distinguishable without colour.
- **Terrain/hazards/markers**: simple vector glyphs drawn with `pygame.draw` (solid block, thin one-way bar with arrows, slope, spike triangles, vent with bubbles, flag for start, door/portal for exit).
- **Decorations**: render each kind with the game's own decoration drawer onto a small surface and scale to fit; since that drawer only has a few shape families, add a small per-kind tint/label so e.g. `iceberg` and `kelp` look different in the palette.
- Optional extra: a script `tools/export_editor_icons.py` that dumps all icons to `custom_levels/icons/*.png` for documentation.

## 8. Architecture suggestions (adapt if the code suggests better)

```
orca_game/
  custom_level.py          # schema, load/save, validate, to/from CampaignLevel (no pygame)
  custom_puzzle.py         # CustomLevelPuzzle (generic objectives)
  editor/
    __init__.py, __main__.py   # `python -m orca_game.editor`
    app.py                 # main loop, window, mode switch (edit <-> playtest)
    model.py               # EditorDocument: mutable level model, ids, selection
    commands.py            # undo/redo command objects (add/remove/move/resize/edit-prop/batch)
    canvas.py              # world view, camera, zoom, hit-testing, handles, overlays
    palette.py             # tool groups, icon grid, search
    icons.py               # procedural icon cache
    panels.py              # properties panel, validation panel, mini-map
    widgets.py             # button, text/number field, dropdown, colour picker, menu, dialog, tooltip
    files.py               # in-app file browser, autosave, recovery
    input_map.py           # all key/mouse bindings in one table (also feeds the Help overlay)
```
Keep all editing operations as undoable commands operating on the document model, with the canvas/panels as views. Hit-testing and snapping must be unit-testable without a display.

## 9. Validation (shown live in a panel; click an entry to jump to the object)

**Errors (block play-test/save-as-playable; saving the file itself is always allowed):**
- Missing start/exit; start or exit outside the world bounds
- No platform under the start position within 200 px (player would fall out immediately)
- Exit rectangle not reachable-ish: no platform within 300 px horizontally of it
- Platform with w/h ≤ 0 or non-finite angle; duplicate ids
- Enemy referencing a missing platform
- Boss selected but the **last non-one-way platform** is narrower than the boss width (`BOSS_DEFINITIONS[id].width`, e.g. Coral Warden 96) — message must name the rule from §2 row 6; offer a one-click "add boss arena platform at the end" fix
- Objective `defeat_boss` without a boss; `collect_*` with fewer items than required

**Warnings (play-test allowed):**
- Gap between consecutive platforms larger than a conservative jump/swim reach (make this a configurable constant; the game is a swimming platformer, so be generous)
- Enemy overlapping start position (within 150 px); hazard overlapping start/exit
- Collectible embedded inside a solid platform; checkpoint not supported by a platform
- More than N (suggest 60) enemies, or very dense clusters
- Unknown element kinds from a newer file version
- Objects outside the world bounds

## 10. Tests and verification

Add focused tests (do not rely on a display; use SDL dummy drivers and `pygame.Surface`):
1. **Format**: round-trip load/save is lossless (including unknown keys); malformed files give error lists; every authored level 1–21 survives `from_campaign_level → to_campaign_level` for the supported fields.
2. **Loader**: `to_campaign_level` produces a valid `CampaignLevel` (frozen dataclasses, correct `platform_index`, `exit_bounds` tuple, theme tuple-of-pairs).
3. **Engine**: a custom level starts via `Game(custom_level=...)` for each objective type; placed enemies spawn exactly as authored (types, counts, positions); level-number-gated random enemies do not appear; boss arena validation; exit locked/unlocked by objective; hard mode still works.
4. **Regression**: all 21 authored levels produce identical enemy spawn lists before/after the `enemy_type` field (capture a golden snapshot first); **the whole existing suite still passes** (report the exact count before and after).
5. **Isolation**: completing a custom level does not change save data, badges, journal, resume snapshot or the atlas.
6. **Editor logic (headless)**: undo/redo for every command type, hit-testing, snapping, resize handles, copy/paste, multi-select align/distribute, validation rules, palette filtering, keyboard-only placement (`Tab`/`Enter`/arrows).
7. **Smoke**: instantiate the editor app, feed synthetic `pygame.event.Event`s (place a platform, enemy, collectible, set start/exit, save, press F5, return), assert the document and saved file.
8. **Icons**: every palette entry has a non-empty icon surface, including when enemy/boss sprite loading is forced to fail.

In the handoff file state honestly what was and was not run (as the existing handoffs do). Run the full suite (`py -m pytest` from `ports/pygame/`) and include the result.

## 11. Phases (suggested order; each phase should leave the repo green)

1. **Format + loader + validation** (§4, §9, tests 1–2). No UI.
2. **Engine hooks** (§5; tests 3–5). Prove a hand-written JSON level is playable via `main.py --level`.
3. **Editor core**: window, canvas, camera, select/move/place for platforms, start/exit, undo/redo, save/load.
4. **Palette + icons + all element types** (enemies, collectibles, hazards, decorations, boss) and the properties panel.
5. **Productivity**: multi-select, copy/paste, align/distribute, snapping options, mini-map, overlays, validation panel, import authored level.
6. **Play-test round-trip**, autosave/recovery, help overlay, UI scale, polish, docs, handoff.

**Out of scope for v1 (list as "future work" in the handoff, do not half-build):** currents and water volumes, pressure domes, surface/breath zones, light beams, movable objects, ice floes, puzzle devices and sequences, per-level bespoke boss rules, Echo/Convergence stages, co-op-specific placement, undo history persisted across sessions, multi-level campaigns/world packs, sharing/export to the web build.

## 12. Acceptance criteria

- A person can launch the editor, place a start, platforms, an exit, several enemy types, every power-up kind, a checkpoint, a life, a badge, hazards and decorations using only the mouse, save, press `F5`, and play the level to completion in the real game.
- The same level can be built **keyboard-only** (documented in `LEVEL_EDITOR.md`).
- Placing e.g. one lionfish and one piranha on a custom level yields exactly those two enemies in the game.
- Every palette entry has an icon and tooltip; the Help overlay lists every shortcut from `input_map.py`.
- Invalid levels never crash the editor or the game; they produce readable messages.
- Authored levels 1–21, Echo stages, Tide Trials and all existing tests behave exactly as before.
- Custom play leaves campaign progression untouched.

## 13. Open decisions (use these defaults unless the project owner says otherwise)

| Question | Default |
|---|---|
| Editor window size | 1280×720 resizable; UI scale persisted in a small settings file next to `custom_levels/` |
| Grid size | 20 px (cycle 10/20/40/80); snap on |
| Reserved level number for custom runs | `0` (verify nothing indexes arrays by it) |
| Boss trigger | Boss spawns when the objective prerequisites are met; for `reach_exit`/`defeat_boss` it spawns when the player enters the arena's left edge |
| Max level width | 20 000 px (camera and world assumptions: verify nothing breaks above the authored 4 800) |
| Where custom levels live | `ports/pygame/custom_levels/` (gitignored autosaves, committed examples allowed) |
| Include 2–3 example levels | Yes: `examples/tutorial_reef.orcalevel.json`, one with a boss, one enemy showcase (used by tests too) |

## 14. File map for quick orientation

- Level data & dataclasses: `orca_game/world.py`, `orca_game/models.py`, `orca_game/config.py`
- Game construction and level-number branches: `orca_game/game.py` (`Game.__init__`, `_check_exit`, `_start_boss_if_ready`)
- Enemies and spawn logic: `orca_game/enemies.py` (`ENEMY_PALETTES`, `_choose_type`, `_spawn_level_walkers`, `WalkerSystem`)
- Enemy / boss art loaders: `orca_game/enemy_sprites.py`, `orca_game/boss_sprites.py`, `orca_game/svg_spritesheet.py`; assets in `assets/enemies/`, `assets/bosses/`
- Bosses: `orca_game/bosses.py` (`BOSS_DEFINITIONS`, `BossSystem.spawn`)
- Drawing of level elements: `orca_game/renderer.py` (`_draw_platforms`, `_draw_hazards`, `_draw_decorations`, `_draw_collectibles`, `_draw_exit`)
- Generic-puzzle precedent and data-driven level precedent: `orca_game/tide_trials.py` (`TideTrialPuzzle`) and the `tide_trial` branch of `Game.__init__`
- App loop, scaling, key map: `orca_game/app.py`, `orca_game/display_scale.py`, `orca_game/presentation.py`
- Save/progress (must not be touched by custom play): `orca_game/save_data.py`, `orca_game/resume_data.py`, `orca_game/journal.py`
- Handoff style to imitate: `project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_BOSS.md`
- Run locally from `ports/pygame/`: `py -m pip install -e ".[test]"`, `py -m pytest`, `py main.py`
