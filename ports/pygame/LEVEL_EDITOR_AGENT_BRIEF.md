# Agent Brief — GUI Level Editor for the Orca Adventure Pygame Port

- Repo: `arminkazim7/orcagame`, work inside `ports/pygame/` (Python 3.10+, `pygame-ce>=2.5.8`).
- Verified against `main` at commit `c7e7712` (2026-12-12). Re-check the line references below if `main` has moved.
- Goal: a mouse-and-keyboard GUI editor that lets a designer build complete, playable levels (platforms, enemies, power-ups, hazards, decorations, start/exit, boss, theme), save them to a file, and play-test them immediately in the real game.

> **REVISION 2 — 2026-12-13 (re-verified on `dbfd0902`, after the crash hot-fix and the junk-file cleanup landed).** The original brief (§1–§14) was implemented in part by earlier agents. This revision audits the code on `main` against it. **Start with §0, then §16–§19.** §1–§14 are kept as the requirement baseline; §16 says what is done, partial or missing.

## 0. Read this first (TL;DR for the next agent)

1. **The editor-crash defects D-01…D-04 (§17) were fixed on `main` in `ddeed85a`** and I re-verified the current head `dbfd0902` by running it: `import orca_game.editor` works, all three examples load, draw, take a click, validate with 0 errors and play. **`main` is still not green:** 5 editor tests and 12 non-editor tests fail (D-05, D-06), and CI is not gating merges (D-08). The junk files that `ddeed85a` committed were removed in `dbfd0902` (D-07, D-10); only the `*.bak` ignore rule is still missing. **Do WP-0 (§18) first.**
2. The editor, file format, loader, custom runtime, examples and docs already exist (≈4,400 lines). Do **not** rewrite them. Extend and harden them.
3. Earlier handoffs repeatedly state "tests were not run in this environment". That is how the breakage reached `main`. **Every work package below requires you to run the tests and paste the real result into the handoff.** No "should work" claims.
4. The repo's `LEVEL_EDITOR_PARITY_COVERAGE.md` cites a "§15 full parity requirement" of this brief that did not exist. It is now written (§15).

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
| Include example levels | Yes: `examples/tutorial_reef.orcalevel.json`, `examples/guardian_arena.orcalevel.json`, `examples/ruin_colossus_arena.orcalevel.json` (second boss), `examples/enemy_showcase.orcalevel.json`, and `examples/switchgate_reef.orcalevel.json` (WP-8 required-device objective). Add further per-family examples alongside each family’s schema/editor/runtime support; examples alone do not establish parity. |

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

---

## 15. Full campaign parity (previously referenced by repo docs, now defined)

**Requirement.** For each of the 21 authored levels, a person must be able to *import it into the editor, edit it, save it, and play it in the custom runtime with the same gameplay mechanics as the campaign* (puzzle graph, completion rule, currents, light, movable objects, breath/pressure, floes, boss encounter rules, etc.), and a level built from scratch must be able to use the same mechanics. Geometry-only import is **not** parity.

Constraints (unchanged from §5): no campaign level-number branches for custom levels; campaign behaviour and the 21 authored factories must not change; custom runs never touch campaign saves; unknown or not-yet-editable data must survive load/save (preserve-but-warn).

**What exists today** (measured by importing all 21 levels with `from_campaign_level`; reproduce with §20):

| Mechanic data in the document | Levels that carry it after import | Editable in the editor? | Runs in the custom runtime? |
|---|---|---|---|
| Base geometry, enemies, collectibles, boss id | 1–21 | Yes | Yes (verified: all 21 import, validate with 0 errors and run 30 ticks) |
| `puzzle_devices` (generic switch + dependencies) | 4, 5, 6 | Yes (place/move/inspect) | Yes, generic toggle only |
| `movable_objects` + `movable_fields` (magnetic) | 4, 5, 6 | Inspect/move/draw-order yes; **no tool to create a movable object** | Yes (push physics, stops) |
| `ecosystem_fields` | 6 | Inspector (enum controls) | Yes |
| `current_zones` | 6 | Inspector (valve requirement) | Yes |
| `surface_profile` (waterline, openings) | 13, 14, 15 | **No editor UI** | Typed + validated; runtime activation **unverified** |
| `authored_puzzle` read-only snapshot (device inventory) | 1–21 (4–14 devices each) | Read-only markers | **No** (inert reference data) |
| `campaign_mechanics` (module source as inert text + SHA-256) | 1–21 | No | **No** (preservation only) |
| Objective after import | all 21 = `reach_exit` | n/a | The campaign completion rule (e.g. "solve the puzzle, then beat the boss") is **not** reproduced: an imported puzzle level can be finished by walking to the exit |

**Mechanic families still missing end to end** (data model → editor tool/inspector → validation → runtime → parity test). Levels from `LEVEL_EDITOR_PARITY_COVERAGE.md` §2: (1) per-level completion rule and puzzle sequences/prerequisites (all 21); (2) directional currents beyond Level 6 (1, 2, 3, 8, 10–12, 14, 19–21); (3) light beams: mirrors, prisms, receivers, blockers (4, 13, 19); (4) movable objects beyond the magnetic case, cradles/stops/anchors (2, 5, 6, 20, 21); (5) breath holes, pressure fields and domes, Level 18 pressure system (13–15, 16–18); (6) moving ice floes, buoyancy, mooring (14); (7) echo surfaces, sonar reveal and hidden devices (3, 7, 8, 9, 19); (8) ecosystem fields, schools and predator/prey (2, 10, 11, 12); (9) boss stations, weakness windows, cooldowns (1, 3, 15, 21 and the other guardians); (10) Norn's Shade recorded actor (19); (11) companion/duet rules (12, 21); (12) player gravity fields (19, 20, 21).

**Definition of done for a mechanic family** (all required before the family is called "supported"):
1. Typed, versioned schema section with IDs and references; validation of references, ranges, ordering and cycles; migration note from v1.
2. Importer fills it from the authored level (and keeps the raw snapshot as a fallback).
3. Editor: a palette tool or inspector section to create, move, resize, link and delete the objects, plus a canvas overlay that shows them. No field that can only be edited by hand-typing JSON.
4. Runtime: a generic, data-driven system built from the document (no `number ==` branches) with the same constants as the campaign source.
5. Tests: unit tests for schema/validation, an editor test (place, edit, undo, save, reload), and a **parity test** that drives the campaign `Game` and the imported custom `Game` with the same scripted inputs and asserts equal puzzle states / completion / boss-trigger results for at least one authored level using the family.

## 16. Audit of the current implementation vs this brief (2026-12-13)

Method: cloned `main` at `c69b6375`, read the code, ran the test suite and drove the real `Editor`/`Game` headless with synthetic events (§20). "Verified" means I ran it. "Reported" means a repo doc claims it and I did not independently run it.

| Brief item | Status | Evidence / gap |
|---|---|---|
| §1.1–1.2 JSON format, loader/validator (`custom_level.py`) | **Done**, with v1 extensions | Verified: build in editor → save → reload gives an equal document. Unknown top-level keys are kept. |
| §1.3 engine integration (`Game(custom_level=…, custom_objective=…)`, reserved number 0) | **Done** | Verified: placed lionfish + piranha spawn exactly 2 enemies (normal and hard); 21 imported levels run in the custom runtime. |
| §5.2 explicit enemy placement | **Done** | Verified (above). *Missing:* a golden snapshot proving the 21 authored levels' spawn lists are unchanged (handoff lists it as outstanding). |
| §5.3 generic objectives | **Done** (5 types) | Unit tests exist; I only ran `reach_exit`. Boss trigger rule needs a documented, tested choice. |
| §5.4 campaign isolation | **Partial** | Tests exist ("save-default immutability"). Handoff says the instrumented-store test and the level-number branch audit are still outstanding. |
| §5.5 launch custom levels from the game | **Partial** | `main.py --level file` works. **No in-game Custom Levels list** (title/atlas). |
| §6.1–6.2 layout and palette (88 tools, searchable, icons) | **Partial** | Layout/palette exist. **No tool to create a movable object**, so the magnetic-field tool (which requires one) can only be used on imported levels. No tools for ecosystem fields, current zones or surface profiles. |
| §6.3 mouse | **Mostly done** | Middle-drag and right-drag pan exist. **Space + left-drag pan is missing.** |
| §6.4 keyboard shortcuts | **Mostly done** | Documented in `LEVEL_EDITOR.md`. Unverified on a real desktop. |
| §6.5 keyboard-only + accessibility | **Partial** | Menus/focus rings exist in many places. **No spoken output** at all. Free-text fields (name, author, description) still use a `field=value` dialog. Import authored level asks you to *type a number 1–21* instead of showing a list. A full keyboard-only acceptance pass was never done. |
| §6.6 properties panel | **Done/Partial** | Numeric, bool, enum, colour controls exist; free text via dialog. |
| §6.7 files (browser, import, autosave/recovery, dirty prompts) | **Done** (reported) | Not exercised by me; covered by tests that currently fail for fixture reasons (D-05). |
| §6.8 play-test (F5, Shift+F5, Esc returns) | **Implemented, blocked by D-04** | Every play-test raised an uncaught exception in `validate_level` until D-04 is fixed. |
| §7 icons | **Done** | Procedural glyphs + real enemy/boss sprites with fallback. *Unverified:* that the 47 decoration icons are visually distinct, and a test with sprite loading forced to fail. |
| §8 architecture | **Not followed** | One 2,580-line `editor/app.py` (+108-line `icons.py`). No `model/commands/canvas/panels/widgets` split. Undo is whole-document deep copy (fine: 0.2–0.4 ms for 170–230 KB imported documents, 250-step cap). Hit-testing/snapping are methods on a window-owning class, so tests build half-initialised editors with `Editor.__new__`, which is brittle (D-05). |
| §9 validation errors | **Done** | Rich error set incl. boss arena, objective, references, mechanic limits. |
| §9 validation warnings | **Mostly missing** | Only: platform outside world, unknown boss id, unknown collectible kind. Missing: platform gap too large, enemy/hazard near start or exit, collectible inside a solid, unsupported checkpoint, >60 enemies, any object outside world, unknown enemy/hazard/decoration kind, dependency cycles. |
| §10 tests | **Partial** | 122 tests in `tests/test_custom_level.py` (7 failing after the three crash fixes; see D-05). **Missing:** a smoke test through the real `Editor`; golden spawn snapshot; icon fallback test; isolation test with instrumented stores. |
| §11 docs/handoff | **Done**, but inaccurate in places | `LEVEL_EDITOR.md` and the handoff exist. The handoff admits no test run. |
| §12 acceptance | **Not demonstrated** | Before `ddeed85a` the editor did not start, crashed on click and on play-test. After it, the examples load/draw/play headless, but no real-desktop acceptance run exists and 17 tests still fail. |
| §15 campaign parity | **Early stage** | See the table in §15. |

## 17. Defect register (all reproduced on `main` `c69b6375`; status re-checked on `ddeed85a`)

**Status on `dbfd0902`:** D-01, D-02, D-03, D-04 **FIXED and verified**; D-07 and D-10 **FIXED** (files deleted in `dbfd0902`; only the `*.bak` line in `ports/pygame/.gitignore` is still missing). D-05, D-06, D-08, D-09 **OPEN**. The "Root cause / fix" column is kept so you can see what changed and avoid reintroducing it.

| ID | Severity | Defect | Root cause / fix |
|---|---|---|---|
| D-01 | Blocker | `orca_game/editor/app.py` fails to import: `IndentationError` at line ~974, so `python -m orca_game.editor`, `main.py --editor` and the whole of `tests/test_custom_level.py` fail at collection. Introduced by `b1733d03` ("Align movable-object selection bounds…"); every later commit inherits it. | In `Editor.object_bounds`, the generic branch lost its body. Restore `elif key in self.doc and isinstance(self.doc[key], list): item = self.doc[key][index]`. |
| D-02 | Blocker | `AttributeError: 'Editor' object has no attribute 'ui_scale'` on the first `draw()`. `_load_ui_scale`/`set_ui_scale` were added in `966cccc9` but `__init__` never sets `self.settings_path` or `self.ui_scale`. | In `__init__` after the fonts: `self.settings_path = self._recovery_directory() / ".editor-settings.json"` (the name already in `.gitignore`), `self.ui_scale = self._load_ui_scale()`, and rebuild the fonts if the scale ≠ 1.0. |
| D-03 | High | `KeyError: 'puzzle_devices'` on the first mouse click after opening **any** of the three shipped examples or any v1 file without the optional keys (`Editor.hit_test` indexes `self.doc[key]`). | Use `self.doc.get(key, [])`; better, normalise optional list keys on load (WP-1) and audit every `self.doc[...]` access. |
| D-04 | High | `validate_level` raises `ValueError: too many values to unpack (expected 4)` for essentially every document: the exit-proximity check iterates the raw platform **dicts** as 4-tuples (introduced by `6e1d573c`). This blocks load validation, F5 play-test, and many tests. | Collect `(x, y, w, h)` for all platforms in the loop and iterate that list. |
| D-05 | Medium | 5 editor tests still fail after D-01…D-04: palette group 7 test is stale (group now also holds *Puzzle device* and *Magnetic field*); boss-arena quick-fix test uses a 300 px platform that is already wide enough so `fix_boss_arena()` correctly returns `False`; native-inspector and draw-order tests build `Editor.__new__` without attributes the code now needs (`message`, …); draw-order expectation (`2`) is stale (now `5`); the movable-object render test builds `Renderer.__new__` without `height`. | Update tests; introduce a shared headless test factory (WP-0 step 5). Triage each: if the code is right, fix the test. |
| D-06 | Medium | **TEST TO BE DONE — not yet rerun on current `main`.** The historical audit recorded 12 failures across 5 non-editor files: `test_campaign.py` (the stale Level 2 platform-count assertion was corrected in PR #317 but remains unverified), `test_ecosystem_fields.py` (3), `test_level_six.py` (1), `test_level_two_gameplay.py` (2), and `test_predator_prey.py` (5). The 11 failures outside the Level 2 count assertion remain untriaged; the historical 888-test run is not a current result. | WP-0 step 6 remains pending: rerun the full suite, capture current failure output, then classify each failure as code regression or stale expectation before changing it. Do not update README counts until a current run is available. |
| D-07 | Low | Repo hygiene: `ports/pygame/orca_game/presentation.py.bak` and `ports/pygame/patch_atlas.py` are tracked (leftovers of the one-off atlas patch, which is already applied). | `git rm` both (see also D-10). |
| D-08 | Process | `.github/workflows/pygame-port.yml` runs `compileall` + `pytest`, which would have caught D-01 immediately, yet `main` is red and merges continue. | Require the check to pass before merge (branch protection) — repo owner action; WP-0 step 7. |
| D-09 | Process | No test constructs the real `Editor` and draws a frame, so D-02 and D-03 were invisible to the suite. | WP-0 step 4. |
| D-10 | Low | `ddeed85a` committed junk: `ports/pygame/orca_game/editor/app.py.bak` (2,580 lines), `ports/pygame/orca_game/custom_level.py.bak` (1,158 lines) and a root-level `patch_editor_hotfix.py`, on top of the older `presentation.py.bak` and `patch_atlas.py` (D-07). Backups from patch scripts were committed by accident. | Delete all of them and add `*.bak` to `.gitignore`. Future patch scripts must not leave tracked backups (use git for history). |

## 18. Work packages (execute in order; each ends green and with a handoff entry)

Every package: run `cd ports/pygame && python -m compileall -q orca_game && python -m pytest`, report **exact** counts (use `test-reports/junit.xml`), and list anything you could not run.

### WP-0 — Restore `main` (blocker, do first)
1. Confirm the crash fixes (D-01…D-04) are present on your checkout: `python -c "import orca_game.editor"` must work and the headless smoke in §20 must pass. They landed in `ddeed85a`; if your branch predates it, rebase onto `main`. Do not re-apply them by hand.
2. Run the editor headless smoke from §20 and confirm no exceptions.
3. Fix or update the 5 stale/fragile editor tests (D-05). Do not delete coverage; rewrite to the current behaviour.
4. Add `tests/test_editor_smoke.py`: for each file in `examples/*.orcalevel.json` **and** `from_campaign_level(create_campaign_level(n))` for n in 1..21: construct the real `Editor`, call `draw()` twice, `hit_test` at 5 positions, run `validate_level`, convert with `to_campaign_level`, start `Game(custom_level=…)` and run 60 ticks. Also place **every** palette tool via `place()`, save, reload, assert equality. This is the missing safety net (D-09).
5. Add a `make_editor()` test helper (in `tests/conftest.py`) that builds a real, display-less editor state (see WP-6) so tests stop using `Editor.__new__`.
6. Triage the 12 non-editor failures (D-06). For each, state in the handoff whether code or test was wrong and why. Update the README port-status line with the true suite counts.
7. Add `*.bak` to `ports/pygame/.gitignore` (the tracked junk was already deleted in `dbfd0902`; D-07, D-10) and make sure future patch scripts never commit backups. Ask the repo owner to make the Pygame workflow a required status check (D-08).
**Acceptance:** `compileall` clean; full suite green (or each remaining failure explicitly triaged with an issue); `py -m orca_game.editor` opens a window; F5 on every example plays.

### WP-1 — Document robustness (editor must never crash on a valid-or-invalid file)
1. Add `normalize_document(doc)` in `custom_level.py` that fills missing optional list keys (`puzzle_devices`, `movable_objects`, `movable_fields`, `ecosystem_fields`, `current_zones`, …) and is called by `load_level` and the editor's open/import/new paths. It must not drop unknown keys.
2. Audit every `self.doc[...]` access in `editor/app.py` (grep `self.doc\[`); required keys use a documented accessor, optional keys use `.get`.
3. Wrap the main loop's `handle()`/`draw()` in a guard that catches unexpected exceptions, shows an error dialog with a "copy details" action, writes a recovery copy, and keeps the window alive. Never swallow silently; log the traceback to `custom_levels/editor-errors.log`.
4. Fuzz test: for each example, randomly delete optional keys / corrupt numeric fields / truncate lists, then `load → draw → click → validate` must produce either a readable error list or a working editor, never a traceback.
**Acceptance:** fuzz test passes with a fixed seed set; no uncaught exceptions in the smoke suite.
**Implementation status (PR #321):** normalization and open/import/new wiring are in place; required editor fields now use _required_doc_value(), optional collections use .get(), validation converts malformed/truncated input into readable issues, invalid documents render a validation screen and ignore edit clicks, and the main-loop exception guard logs diagnostics and attempts recovery. Fixed-seed fuzz coverage now exercises every example. **Do not mark WP-1 complete until the Pygame workflow and full suite pass.**

### WP-2 — Missing authoring tools for the existing mechanic data
1. **Movable object tool** (Mechanics palette group): place, resize bounds, add/remove/reorder authored stops by clicking, set start position, snap radius, field response tags. Remove the circular dependency where *Magnetic field* needs an existing movable object.
2. **Current zone**, **Ecosystem field** and **Surface profile** tools/inspectors (rectangle/circle placement, vector/strength, valve/source references, openings list with ids), each with a canvas overlay (arrows for currents, radius ring for fields, waterline + openings for surface).
3. Reference pickers (dropdown listing valid ids) for every id-typed field instead of free text; deleting an object that is referenced shows what depends on it and offers to detach.
4. Show the read-only `authored_puzzle` devices with a clear "preserved, not editable" badge and an action "Convert to editable device" for simple toggle-like devices.
**Acceptance:** build, from an empty document using only editor actions, a level with a movable object, two stops, a magnetic field, a current zone and a surface profile; save/reload; play it; each is visible in play. Tests for each tool (place/edit/undo/save).
**Implementation status (WP-2 feature branch):** added palette actions for movable objects/stops, current zones, ecosystem fields, surface profiles/openings, automatic prerequisite creation for magnetic fields, route-stop add/remove/reorder by canvas clicks, surface overlays, source-device selection, and a read-only authored-device conversion action. Follow-up implementation adds valid-ID pickers for platform, controller, source, object-target and prerequisite relationships; deleting referenced objects now presents dependent paths and supports detach-and-delete. Added headless tests for mechanic authoring, save/reload, custom-runtime construction, authored-device conversion, reference selection and dependency deletion. **Acceptance remains pending until CI and the full Pygame suite pass; desktop visibility/play verification is not claimed.**

### WP-3 — Validation to the brief's §9 and beyond
1. Add the missing warnings listed in §16 (gaps, proximity, embedded collectibles, unsupported checkpoints, density, out-of-bounds for every object type, unknown kinds).
2. Dependency cycle detection for `puzzle_devices` and `movable_fields.requires`; ordered-sequence validation when WP-8 adds sequences.
3. Validation panel: every entry is clickable (select + centre camera), has an icon + shape (not colour only), and a one-click fix where safe (boss arena already exists; add "move start onto platform", "attach enemy to nearest platform").
4. Keep jump-reach constants configurable in one place; document the numbers and how they were derived from the player physics.
**Acceptance:** one unit test per rule (positive and negative), plus a screenshot-free UI test that clicking an issue selects the right object.
**Implementation status (WP-3 feature branch):** added advisory warnings for long same-height platform gaps, enemy/hazard proximity to start and exit, collectibles embedded in solid platforms, and out-of-world placement across authored object collections. Centralised the recommended traversal-gap threshold using the configured 250 px/s swim speed (1.68 s heuristic; this port has no ballistic jump arc). Validation issue selection now resolves additional mechanic object types, and safe one-click fixes are available for placing the start on a solid platform and attaching a selected enemy to its nearest platform. Added warning, selection-click, and quick-fix tests. Dependency-cycle detection for puzzle devices already existed and remains covered by its existing positive/negative tests. **WP-3 implementation follow-up (this branch):** added an explicit warning for decoration kinds not present in the supported campaign content, with an object id so the validation row selects the prop. Added regression coverage for bounds warnings across puzzle devices, current zones, magnetic fields, ecosystem fields, echo surfaces and surface openings. Checkpoint collectibles are supported by the custom runtime (confirmed by conversion/runtime model) and are tested as supported rather than incorrectly warned as unsupported. Existing warnings cover >60 enemies, unknown enemy/hazard/collectible kinds, proximity, embedded collectibles, platform gaps and authored geometry bounds. **CI/full-suite and desktop acceptance remain unverified.**

### WP-4 — Input, accessibility and keyboard-only completeness (§6.4–6.5)
**Implementation status (WP-4 feature branch):** Space + left-drag canvas pan was already present and is now covered by a camera-motion regression test. Added native text editing for level name/author/description/realm and selected string properties (caret, Home/End, Shift+Arrow selection, Ctrl+A/C/X/V with platform clipboard support); retained the structured field editor for numeric/complex properties. Ctrl+I now opens a keyboard-selectable 21-level campaign list showing realm/name and preserved mechanic-source versus currently editable content. Added I/J/K/L keyboard placement cursor and Enter placement so the complete mechanics authoring walkthrough can be performed without a mouse. Documented focus outlines, 75–125% UI scale, visible status announcements and the absence of a bundled screen-reader/TTS backend. Added headless tests for text editing, campaign import selection, space-pan and keyboard-only authoring/save/runtime construction. **CI/full-suite and manual platform/accessibility acceptance remain unverified.**

1. Add Space + left-drag pan.
2. Native single-line text fields for name/author/description and any string property (caret, selection, Home/End, paste); retire `field=value` for these.
3. Import-authored dialog shows a list of the 21 levels (realm, name, which mechanics will be preserved vs editable) with keyboard selection.
4. Keyboard-only audit: produce `LEVEL_EDITOR_KEYBOARD_ONLY.md` with a verified walkthrough that builds a complete level without the mouse; fix every dead end found. Every control shows a visible focus ring.
5. Spoken/announced output (optional but requested earlier): use the existing accessibility hook/extra if present; degrade silently when absent; announce selection, validation changes and play-test state.
6. Check contrast and scaling at UI scale 0.75–1.25 (note the code clamps to that range; the brief said 100–200%: decide and document).
**Acceptance:** the keyboard-only walkthrough is executed by a headless script that feeds only key events and produces a valid, playable level.

### WP-5 — Play custom levels from the game (§5.5)
1. Add a "Custom levels" entry reachable from the title screen and atlas flow, listing `custom_levels/*.orcalevel.json` (exclude autosave/recovery files), showing name, author, validation status; Enter plays, Esc returns. Keep campaign navigation on the atlas (the earlier atlas patch is already in `main`; do not reintroduce the text "worlds" menu).
2. Errors (invalid file) are shown in the list, never raised.
**Acceptance:** presentation tests for list, play, return; campaign saves unchanged after playing a custom level (instrumented store test, WP-7).

**WP-5 implementation status (feature branch):** Added a validated catalog for `custom_levels/*.orcalevel.json`, reachable by the title-screen Custom Levels item / U shortcut and by U or the Customs footer target on the Expedition Atlas. The catalog displays name, author, ready/warning/invalid status and a validation detail; malformed files remain visible and cannot be launched. Enter starts a valid custom runtime; Escape returns to the opening title/atlas; pause-menu Menu and custom victory return to the catalog. Campaign progress and resume writes now pass through explicit custom-mode guards. Added catalog, presentation navigation/draw, launch and recording-store isolation tests. Full-suite, CI and manual desktop acceptance remain unverified.


### WP-6 — Architecture and testability (§8)
Do this incrementally; behaviour must not change.
1. Extract pure logic out of `Editor` into modules testable without a window: `model.py` (document + selection + id generation), `commands.py` (undo/redo; keep snapshot strategy or switch to commands, but keep ≥250 steps), `geometry.py` (hit-testing, snapping, handles, bounds), `validation_panel.py`, `widgets.py`.
2. Make `Editor.__init__` split into `_init_state()` (no pygame window) and `_init_window()`, so tests can create a real object without `__new__` hacks.
3. Remove the 1-line `if …: …; return` compound statements in new/changed code; keep functions short enough to review.
**Acceptance:** `editor/app.py` < 1,200 lines or clearly justified; headless unit tests for geometry/commands with no `pygame.display`.

**WP-6 implementation note (2026-12-13):** Extracted document/selection/id generation to `editor/model.py`, bounded 250-step snapshot history to `editor/commands.py`, hit-testing/snapping/handles/bounds to `editor/geometry.py`, validation presentation helpers to `editor/validation_panel.py`, and scale/layout helpers to `editor/widgets.py`. `Editor` now has `_init_state()` and `_init_window()`; `Editor(create_window=False)` creates a real headless editor instance. Five focused headless architecture tests were added. `editor/app.py` remains about 3,265 lines: the remaining code is the integrated Pygame presentation, pointer/keyboard event routing, and editor workflows, which still share screen geometry and interaction state; this WP intentionally extracts pure logic without a broad UI rewrite that could alter behaviour. Tests could not be executed in the current environment because the GitHub repository could not be cloned, so runtime verification remains outstanding.

### WP-7 — Engine hardening and regression guarantees (§5, §10)
1. **Golden spawn snapshot:** record `WalkerSystem` spawn lists (types, x, y, patrol) for levels 1–21 on both difficulties from the *pre-editor* commit and assert they are unchanged now.
2. **Level-number branch audit:** list every `number ==`/`level_number ==` site that a custom level (`number == 0`) could reach, state why it is safe, and add a test that fails if a new branch is added without handling `0`.
3. **Isolation test** with instrumented stores: run and complete a custom level through `Game`, `App`, and the editor play-test with every save/journal/resume/badge store replaced by a recording fake; assert zero writes.
4. Document the boss trigger rule for custom levels and test all five objectives incl. boss + collect combinations.



**WP-7 implementation note (2026-12-13):** Added a regression comparison that runs the pre-editor `c7e7712` source in an isolated Git worktree and compares every campaign spawn (enemy type, position and patrol bounds) for levels 1–21 on easy and hard. The Pygame CI checkout now fetches full history so the baseline commit is available. Added an exact inventory test for all `level_number ==` and `self.world.number ==` branches in `game.py`; custom runs use number `0`, so each enumerated campaign-only equality is false. Custom App mode skips campaign observation and progress/resume writes; portable-save import is now rejected before either campaign store is touched. Recording-store tests cover progress, resume and import guards, and an editor play-test smoke test exercises the real custom `Game` loop without campaign stores. Parametrized tests cover all five objectives with bosses, including collect objectives followed by the boss. GitHub Actions has not reported a run for this PR head, and tests could not be run locally in this environment, so runtime verification remains outstanding.

**Number-branch audit (current source line numbers):** game.py has equality checks at lines 130–149, 155–156, 173, 222, 224, 226, 228, 230, 232, 234, 236, 238, 240, 242, 244–251, 269, 274–275, 432, 441, 446, 448, 453, 456, 461, 471, 475, 477, 508, 512–513, 517, 519, 703, 723, 731, 882, 925, 927, 929, 931, 933, 935, 937, 939, 941, 943–952. These compare level_number or self.world.number with campaign values 1–21. Game.__init__ sets custom runs to 0 before selecting a puzzle; the custom puzzle adapter takes precedence, and the campaign-only pressure, shade, floe and per-level message branches therefore do not match. enemies.py:382 is the sole self.level.number == 0 branch and is the intentional exact-placement path for custom enemies. The audit test scans every Python module in orca_game and pins this inventory (game.py: 83; enemies.py: 1), so a new matching branch fails until reviewed.

### WP-8 — Campaign parity, one mechanic family at a time (§15)
Order by value: (1) **completion rules and puzzle sequences/prerequisites**, because today every imported level finishes by walking to the exit; (2) **currents**; (3) **movable objects/cradles/anchors**; (4) **breath, pressure and surface**; (5) **light beams**; (6) **echo surfaces and sonar reveals**; (7) **ecosystem/school/predator**; (8) **boss stations and weakness windows**; (9) **floes**; (10) **Norn's Shade, companion, gravity fields**.
For each family follow the five-point definition of done in §15 and add the first parity test on the lowest-numbered level that uses it. Update the status table in §15 and `LEVEL_EDITOR_PARITY_COVERAGE.md` in the same PR. Keep the `campaign_mechanics` source snapshot until a family reaches parity, then keep it only as an "original source" attachment.

**WP-8 implementation note (2026-12-13, first slice):** Added a `complete_devices` objective backed by explicit required device ID/state pairs. Authored campaign import promotes the extracted `authored_puzzle.required_states` inventory into the custom objective where available; the custom puzzle adapter reports required-state progress and gates completion on all declared values. Validation checks non-empty requirements, unique IDs, supported bool/int states and device references. Regression tests cover state progression, completion after interaction, malformed references and campaign import. This is not yet full parity: ordered sequences, bespoke campaign transitions, boss stations/weakness windows and full editor authoring workflow remain outstanding. Levels whose snapshots expose no required-state list still use `reach_exit`. The inert `campaign_mechanics` source snapshot remains preserved. Tests have not been run in this environment; exact runtime results remain unverified.

**WP-9 implementation note (2026-12-13):** Updated `LEVEL_EDITOR.md` to replace the old limitations list with a pointer to this brief's §16 audit, state per-platform verification status without implying unrun checks, and link the example levels. Added a second boss example (`ruin_colossus_arena.orcalevel.json`) and a WP-8 required-device mechanics example (`switchgate_reef.orcalevel.json`). The keyboard-only walkthrough already existed; its wording now distinguishes an existing test from a test that has actually been run. This WP-9 handoff did not execute compile, pytest, desktop, Pygbag/web or screen-reader checks. Further mechanic-family examples remain due as those families become supported; no unsupported family is represented as complete.

### WP-9 — Docs and handoff truthfulness
1. `LEVEL_EDITOR.md`: remove claims you did not run; add a "verified on" line per platform; replace "Current limitations" with a pointer to this brief's §16.
2. Append to `project/architecture/handoffs/AGENT_HANDOFF_PYGAME_LEVEL_EDITOR.md`: what changed, exact test counts, what remains unverified (desktop, Pygbag/web, screen reader).
3. Add the keyboard walkthrough and the example levels listed in §13 (a second boss example and a mechanics example per family as WP-8 progresses).

## 19. Rules for every agent working on this

- **Run the code.** Compile, run the tests, and run the headless smoke (§20) before opening a PR. State exact numbers. If you could not run something, say so plainly and do not write "should pass".
- **One concern per PR**, small enough to review; do not mix refactors with behaviour changes.
- **Do not edit the 21 authored levels, bosses, enemy AI or save formats** unless a work package explicitly says so, and then add a regression test first.
- **Never leave a half-merged edit.** The D-01 breakage was a conflict that left `elif …:` with no body, and D-02 was a feature whose initialisation line never landed. Re-read your own diff for these before pushing.
- Keep the version `1` file format backward compatible; any schema change needs a `version` bump and a migration test.
- Preserve unknown data on load/save and surface a visible "preserved but not editable" notice.

## 20. How to reproduce this audit

```bash
cd ports/pygame
pip install -e ".[test]"
export SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy

# 1. Syntax / import check (failed before ddeed85a: D-01)
python -m compileall -q orca_game && python -c "import orca_game.editor"

# 2. Tests; counts are in test-reports/junit.xml
python -m pytest tests/test_custom_level.py            # editor + custom-level group (122 tests)
python -m pytest --ignore=tests/test_custom_level.py   # everything else (888 tests)

# 3. Headless editor smoke (failed before ddeed85a: D-02, D-03, D-04)
python - <<'EOF'
import pygame
from orca_game.editor.app import Editor
from orca_game import custom_level as cl
from orca_game.game import Game
ed = Editor("examples/tutorial_reef.orcalevel.json")
ed.draw(); ed.hit_test((100.0, 400.0))
issues = cl.validate_level(ed.doc)
g = Game(custom_level=cl.to_campaign_level(ed.doc), custom_objective=ed.doc["objective"])
for _ in range(120): g.update(1/60)
print("ok", len(g.walkers.enemies), "enemies")
EOF

# 4. Import every authored level and run it in the custom runtime
python - <<'EOF'
from orca_game import custom_level as cl
from orca_game.world import create_campaign_level
from orca_game.game import Game
for n in range(1, 22):
    d = cl.from_campaign_level(create_campaign_level(n))
    g = Game(custom_level=cl.to_campaign_level(d), custom_objective=d["objective"])
    for _ in range(30): g.update(1/60)
print("21/21 ran")
EOF
```

Results: on `c69b6375` the editor package did not import and `tests/test_custom_level.py` errored at collection. On `dbfd0902` (crash fixes in, junk removed): custom-level/editor group **122 tests, 5 failing** (D-05, all stale or fragile tests); everything else **888 tests, 12 failing** (D-06; the same 12 fail on the older clone `c7e7712`). Counts come from `test-reports/junit.xml` (pytest here prints no summary line because `addopts` sets `-q`).
