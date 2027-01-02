# AGENTS.md — Pygame level editor (`orca_game/editor/`, port-only)

The editor and the custom-level runtime have **no JavaScript counterpart**; the `src/` AGENTS files do not apply. Port-wide rules are in `AGENTS.md`. This is the single file for the editor: requirements, code layout, remaining implementation packages (EP-x), the user guide and control reference, the original requirement baseline (B1–B14), campaign parity (Part C) and the defect log (D-xx).

## Requirements

All existing OG-EDITOR-REQ-001 through OG-EDITOR-REQ-018 entries below describe implemented editor baseline behavior and have status implemented-unverified unless the source-review ledger and candidate-commit checks provide stronger evidence. They authorize preservation and conformance fixes for the exact described behavior, not additional unlisted editor capabilities. New editor features require an approved requirement ID and acceptance criteria before implementation.
1. [OG-EDITOR-REQ-001] **Never modify authored content.** The 21 campaign levels, Echo/Convergence stages, boss definitions and enemy AI are read-only inputs; `from_campaign_level` imports them as starting points and must not change them. Custom levels run as internal level number `0`.
2. [OG-EDITOR-REQ-002] **No new dependencies** beyond `pygame-ce` (and CairoSVG for sprites). No native file dialogs (absent under Pygbag): the editor has its own file browser. It must not crash when the SVG rasteriser or audio is missing.
3. [OG-EDITOR-REQ-003] **Keyboard-complete.** All core actions (create, select, cycle with Tab/Shift+Tab, nudge, resize, edit properties, save, play-test) work without a mouse. Tab cycling must reach every object class, including puzzle devices, mechanic fields, moving platforms, nested predator/prey and light objects. Native profile canvas objects must also participate: Acoustic Memory bounds/console, Shade plates, companion actor/task anchors and occupancy plates, breath zones/pockets and pressure zones/domes/fields/emitters/relays.
4. [OG-EDITOR-REQ-004] **File format `orca-level` v1** (`custom_level.FORMAT`/`VERSION`), UTF-8 JSON, extension `.orcalevel.json`, at most 16 MiB. Width 1600–20000, height 540–2000. A schema change needs a `VERSION` bump plus a migration test.
   - Core keys: `format, version, name, author, description, realm, width, height, start, exit, background, theme, objective, boss, platforms, hazards, decorations, enemies, collectibles`.
   - Mechanic sections: `puzzle_devices, movable_objects, movable_fields, ecosystem_fields, current_zones, echo_surfaces, gravity_fields, moving_platforms, kelp_fields, predator_prey, light_network, breath_profile, pressure_profile` (plus `surface_profile`, which carries its own `schema_version: 1`; unknown explicit versions are rejected).
   - Objective types: `reach_exit, collect_all_badges, collect_n, defeat_boss, defeat_all_enemies, complete_devices, sequence_devices, complete_sequence`.
   - Vocabulary: 15 enemy types, 7 boss ids, 4 power-ups, collectible kinds `powerup|life|checkpoint|badge`, hazard kinds `spikes|vent`.
5. [OG-EDITOR-REQ-005] **Round-trip safety.** Unknown top-level keys and unknown kinds are preserved on load/save (unknown kinds show a validation warning, never a crash). Objects are referenced by id (platforms by id, not index); deleting or moving a referenced object keeps references valid or detaches them with a warning. A bad file yields a readable error list, never a traceback. Native profile tools edit the existing v1 schema in place; keep Shade/device and Acoustic Memory/echo-surface references validated, and keep generated profile IDs unique.
6. [OG-EDITOR-REQ-006] **Atomic saves.** `save_level` writes a temp file and renames it, keeping one `.bak` of the previous file. `*.autosave.json` files are never committed.
7. [OG-EDITOR-REQ-007] **Undo/redo** is bounded snapshot history of 250 steps (`commands.py`).
8. [OG-EDITOR-REQ-008] **Validation** (`custom_level.validate_level`, shown live in the validation panel, entries jump to their object): errors, plus warnings such as outside-world, near start/exit, density, same-height platform gaps (`platform_gap_seconds`, default 1.68 s of swimming at baseline speed) and checkpoints more than 80 px from support; dependency-cycle and reference checks.
9. [OG-EDITOR-REQ-009] **Runtime.** `to_campaign_level(doc)` + `custom_puzzle.py` run a custom level through `Game(custom_level=…, custom_objective=…)` with exactly one enemy per placed spawn (no random extras) and a data-driven objective. Light networks, breath/pressure, currents, echo surfaces, gravity, kelp, moving platforms, ecosystem fields and predator/prey reuse the shared runtime systems instead of duplicating them.
10. [OG-EDITOR-REQ-010] **Docs truthfulness.** Update the remaining packages and C4 in this file in the same change as behaviour, and state what was run and what was not.
11. [OG-EDITOR-REQ-011] **Accessible focus output.** Route standalone editor focus transitions through `orca_game.narration.Narrator`, the same desktop screen-reader/Braille and browser speech adapter used by the game. Announce palette/search, canvas selection, inspector rows and choices, menus/context menus, draw-order navigation and dialogs. Keep speech opt-in, persist the setting, and provide Ctrl+Alt+N to toggle it.

## Launch, runtime rules and campaign-adapter notes
- Run: `python main.py --editor [path]` opens the editor; `python main.py --level path.orcalevel.json` plays a custom level. CI for the editor: `.github/workflows/editor-acceptance.yml` (plus the import check in `pygame-port.yml`).
- Custom levels use internal level number `0`; never add a `level_number ==` branch a custom run can reach without recording it in `tests/test_wp7_engine_hardening.py`.
- Campaign-adapter notes moved from the general port file: The custom-level adapter now also carries the Level 11 ordered bell sequence and fan gate, plus Level 12's tide-valve/deflector optical prerequisite, ordered root pillars and seed-stone cradle side effect. The current now uses the source-authored entity-group member mass/drag, shared speed cap, exclusion zone, bounds and school obstacle; the source Level 11 group contains no pushable-object member (the JavaScript engine supports such members generically).  Custom-level exports now preserve finite orientation cycles for imported light mirrors and the three-position fjord gravity controller, so repeated interactions wrap at the campaign-defined state instead of leaving the valid state range.

## Code layout
- `model.py` — versioned document factory, stable object ids, selection state.
- `commands.py` — undo/redo history.
- `geometry.py` — coordinate transforms, snapping, hit-testing, object bounds and resize handles. Centre-authored objects (movable objects, moving platforms, ecosystem/magnetic/gravity fields) use centre-aware drag, nudge and resize. Light-network bounds and hit radii (7 px source, 20 px or authored for mirrors/receivers) come from here only.
- `validation_panel.py`, `widgets.py` — deterministic, display-independent validation and layout helpers.
- `shared.py` — the dependency/constant boundary imported by the shell and mixins; it never initialises a display.
- `rendering.py` (canvas, world, help, thumbnails, error screen), `inspector.py` (property editing, layers, `predator_prey_inspector.py` for the ecosystem block), `dialogs.py` (text entry, campaign import, modals), `menus.py` (menu/context actions, UI-scale settings), `editing.py` (file workflows, placement, reference-safe deletion, play-test), `icons.py`.
- `app.py` — the compact `Editor` composition root, headless/window initialization, document/model properties and public module entry point. `Editor(path, create_window=False)` builds the model without a display. Keep it under 1,000 lines.
- `accessibility.py` — narration settings and focus announcements; `events.py` — keyboard/pointer dispatch; `recovery.py` — autosave and recovery; `palette.py` — palette cache/filter/cycling; `lifecycle.py` — runtime loop and recoverable error handling.
- Controller mixins import their dependencies from `shared.py`, never from `app.py`; keep public `Editor` methods available through mixin composition.
- Entry points: `python main.py --editor [file]`, `python -m orca_game.editor`; in the game, Custom Levels (key `U`) and `python main.py --level file`.

## Tests
Latest uploaded full-suite report: 2026-12-20 20:17 UTC on `5a3fd83`, 1,780 tests, 1,762 passed, 9 failed, 0 errors and 9 skipped. PR #532 merged the runtime fixes for headless PNG loading, editor event state access and complete start/exit keyboard traversal, alongside the stale campaign, journal and prism-test corrections. This follow-up corrects the traversal regression's cycle accounting and isolates the cross-type ordering test from the newly traversable fixed anchors; journal tests resolve the guardian by catalogue ID. No fresh full-suite or CI result is available yet, so the uploaded report remains the latest verified count. The 9 skips are source-contract limitations (the JavaScript source was removed and the extended puzzle parity fixture is absent), not test failures. Require a fresh CI/full-suite run before treating the suite as green; see `AGENTS.md` (PP-0). Headless results do not replace native desktop, browser/Pygbag, physical HiDPI or assistive-technology acceptance.

## Current implementation state and remaining packages
Reviewed 2026-12-18 against `main`. Evidence: the real importer was run over all 21 campaign levels on 2026-12-18 (`from_campaign_level` + `validate_level`, importable without pygame): **0 validation errors**; every document carries `campaign_provenance` and none carries `campaign_mechanics`; the live-import adapter was read for the EP-6 list. Headless results only; desktop, browser/Pygbag, HiDPI and assistive-technology acceptance are tracked separately.

### Implemented (do not redo)
- **Core authoring:** puzzle devices and ordered sequences, movable objects and fields, ecosystem fields, current zones, echo surfaces, gravity fields, moving platforms, kelp fields, predator/prey profiles, light networks (sources, mirrors, receivers, editable prisms, ray preview, mirror-normal handles; prisms participate in keyboard cycling, layer listing, copy/paste and deletion), breath/pressure profiles (zones, pockets, domes, fields, emitters, relays), surface profile with openings, acoustic memory chambers, Norn's Shade plates, companion anchors and tasks.
- **Campaign runtime (EP-1).** Campaign imports store `objective.campaign_runtime` as one typed, versioned schema (`schema_version: 1`; older flat payloads stay readable through the adapter in `custom_puzzle.py`). Typed sections and the levels that use them: `ordered_sequences` and `rotating_fans` (11); `ordered_sequences` and `deflectors` (12); `ordered_sequences`, `frost_zones` and `aligned_orientation` (15); `phased_currents`, `pressure_pulses` and `thermal_fields` (17); `root_weights` and `mirror_requirements` (20); `anchors` (21). Each has palette tools, canvas geometry (flow and pulse cones, range arcs, target routes, cradle markers), inspector properties with device/object pickers, selection, nudging, resizing, undo, unique IDs and reference-aware deletion; `validate_level` rejects unknown schema versions and kinds, missing or duplicate references and invalid cycles, sizes, bounds, speeds and timings. The runtime consumes fan force, optical prerequisites, independent frost-zone timers, phase window plus device gate for currents, pressure pulses, root and anchor movement and mirror requirements, without level-number branches.
- **Structured actors (EP-2).** School (start, route waypoints, bounds, lure, school plate, entity current, member offsets, call radius, follow, scatter and reform timings), duet (Dawn/Dusk plates, cache marker, solo release, `min_players` 2), diver plates (stable IDs, role, actor slot, bounds, required dwell, per-plate dwell timers persisted in resume data) and companion prerequisites (device picker plus expected state) have canvas records, palette tools, typed inspector rows, linked-device movement and cleanup on deletion.
- **No whole-object JSON rows for breath, pressure, boss station or sequences (EP-3).** Sequence steps use device pickers with insert, reorder and remove (mouse and keyboard); the boss station has typed trigger, gate, timing, position, radius (draggable handle) and safe-recovery fields.
- **No embedded source (EP-4).** Imports keep only `campaign_provenance` (campaign number and level-module SHA-256). `CAMPAIGN_MECHANIC_COVERAGE` in `custom_level.py` maps each level's behaviour to typed sections; `CAMPAIGN_MECHANIC_SNAPSHOT_ONLY` is empty, and `validate_level` warns for any behaviour registered there. Legacy `campaign_mechanics` snapshots load, validate as inert text and round-trip unchanged; nothing executes them.
- **Reusable ordered/cyclic state and optical effects (EP-5).** `campaign_state_machines.py` runs ordered and cyclic device machines (prerequisites, per-step effects, reset or block on wrong order, recovery hints) from the existing device-state map; the light tracer supports state-triggered source enable/disable, mirror-normal overrides and receiver gating via the network `effects` list. Levels 12 and 15 use them; legacy payloads are adapted.

The coverage table in Part C (C4) lists each mechanic family with its editor and runtime status.

### Package EP-6 — Active JavaScript run-state import (port package PP-3)
**Status: complete for the currently authored JavaScript save format; no active editor-side implementation gaps remain.** The converter (`orca_game/javascript_live_import.py`) maps supported live state by stable ID, including puzzle state and sequence cursors, Level 14 floes, Level 10 kelp, plate dwell, the Level 1 Seedshot timer, Level 17 and Echo 3/6 phases, authored school anchors/routes, Levels 10–12 companions, all 15 regular enemy types, projectiles with firing-entity identity, campaign guardians, Echo/Convergence guardians (with deterministic snapshot-derived Pygame RNG), Level 13 breath, Level 18 pressure depth, Level 19 shade traces and the documented JavaScript co-op restore rule. Echo/Convergence regular enemies and enemy-owned projectiles are also restored through the walker adapter and validated `echo_walkers` checkpoint state.

The previously listed cases are **source-format constraints or future-proofing**, not missing current-source adapters:
1. The source does not author per-school member/scatter rosters or lure-arrival member state; school actor anchors/routes are mapped. Unsupported extra member payloads safely use profile/progression-only fallback.
2. The current campaign source authors one timed Seedshot target, not multiple simultaneous shootable-device timers; its timer is mapped.
3. Campaign guardian creation fixes `vy=0`, `teleportCooldown=0`, `bonus=null`, and dimensions match the Pygame definitions. Non-default future values remain guarded by fallback checks.
4. Echo/Convergence regular-enemy and enemy-owned-projectile state is implemented and regression-covered.
5. The current source authors companions only on Levels 10–12; all three actors are mapped.

Not representable in the standard source save: Player 2 (recreated beside Player 1 by the documented restore rule), JavaScript `Math.random` internal state (Pygame uses a deterministic snapshot-derived seed), and firing-entity identity in legacy hostile-projectile snapshots that omit it. Unsupported or ambiguous state returns an actionable profile/progression-only fallback and never replaces existing resume data. See PP-3 in `AGENTS.md` for the canonical source constraints and acceptance notes.
### Package EP-7 — Typed collection inspector

**Status: implemented (merged in #234); no open implementation work.** The inspector exposes typed numeric, boolean and text controls, device/object/species pickers, and bounded add/remove/reorder actions across the structured collections listed below. The later light-network regression—keeping obstacle controls visible while a source or mirror is selected—was fixed in #443. The kelp gate width/height guard and imported-authored-device transition creation are covered by focused regression tests. Interactive desktop, browser/Pygbag and assistive-technology acceptance remain separate manual gates.

The structured inspector fields cover:
- `movable_objects`: bounds, movement stops, field-response tags and prerequisites; `movable_fields`: object references and prerequisites.
- `current_zones`: prerequisites and excluded rectangles; `moving_platforms`: optional water-basin and current-lane profiles; `kelp_fields`: optional gate rectangle with strictly positive width and height.
- `ecosystem_fields`: center, response-tag targets and optional device condition.
- `pressure_emitters` and `pressure_relays`: editable non-zero direction vectors.
- `puzzle_devices` and imported `authored_puzzle_devices`: prerequisite references and timed transitions (maximum 16, with typed from/to state and delay fields). Device pickers include both custom and imported authored puzzle devices.
- `light_network`: typed source, mirror, receiver and obstacle records, including direction vectors, mirror normals and movable-object references. Obstacle controls remain available while an individual source or mirror is selected.
- Level properties: Predator/prey species, hunt relationships, roster, refuges, occluders, recovery targets and tags; companion advanced settings and task prerequisites.

The editor continues to read and write `orca-level` v1. Unknown legacy structured values remain preserved and read-only rather than being coerced into editable JSON text. Numeric values receive finite/integer checks where applicable, direction vectors reject zero length, kelp gate dimensions must be positive, and bounded collection failures retain their specific inline message. Focused tests cover typed editing, imported-device references and transition creation, the 16-transition limit, kelp gate validation, and save/reload round-tripping.

**Verification:** `tests/test_editor_typed_collection_inspector.py` is included in `editor-acceptance.yml`. It could not be run in the authoring sandbox (needs pygame); confirm it on CI. No implementation work remains in this package.

## User guide and control reference

### Launch

From the repository root after installing the project:

```sh
py -m pip install -e ".[test]"
py -m orca_game.editor
py -m orca_game.editor examples/tutorial_reef.orcalevel.json
py main.py --editor
py main.py --level examples/tutorial_reef.orcalevel.json
```

For the Pygbag build, open the game URL with `?editor=1` (for example,
`http://localhost:8000/?editor=1`) to launch the editor instead of the game.
The browser editor uses a cooperative asynchronous frame loop so Pygbag can
continue dispatching input and painting frames. The desktop `--editor` launch
and the default browser game launch remain unchanged.

The `--level` command starts the real game directly from a custom level. Custom runs do not update campaign progression, badges, journal, or campaign resume data. The editor's F5 play-test runs the same `Game` and `Renderer` in the editor window; Esc returns to the editor with the document, camera and selection retained. Shift+F5 starts at the cursor or the selected checkpoint.

### Playing custom levels from the game

The title screen has a **Custom Levels** entry (shortcut `U`); the Expedition Atlas also opens the same catalog with `U` or its bottom-center **Customs** link. The catalog scans `custom_levels/*.orcalevel.json`, displays each level's name, author and validation status, and keeps malformed or structurally invalid files visible as **Invalid** rather than crashing. Use Up/Down to select, Enter to play a valid level, and Esc to return to the title screen or atlas that opened the catalog. From a custom run, pause and choose Menu, or finish and press Enter/Esc, to return to the custom-level list.

The catalog excludes autosave/recovery artifacts and backup files. Custom runs do not update campaign badges, completion records, journal discoveries or the campaign resume snapshot. The direct launch option remains available: `py main.py --level custom_levels/my-level.orcalevel.json`.

### Editor controls

- Ctrl+S save; Ctrl+Shift+S save as; Ctrl+O open the in-app custom-level browser.
- Ctrl+N new document; Ctrl+I opens the authored campaign picker (21 levels, arrow-key selection, Enter to import).
- Ctrl+Z / Ctrl+Y undo and redo; Ctrl+C / Ctrl+X / Ctrl+V copy, cut and paste; Ctrl+D duplicate.
- Ctrl+L opens the native level text editor for name, author, description and realm; Tab cycles fields. Press P with an object selected to edit string properties in the native text editor. Numeric and structured properties retain the advanced `field=value` editor.
- Palette group 6 (**Decor**) includes all 21 realm-specific background flora tools, named **Background flora: ...**. Select one and click the canvas to place it; select, drag, delete, copy/paste or change its `scale` in the inspector like other decorations. Flora is rendered with its realm-specific silhouette and palette in the editor canvas.
- Arrow keys nudge the selection; Shift+Arrow nudges by ten grid steps; Alt+Arrow nudges by one pixel. I/J/K/L move the placement cursor by one grid step (Shift for ten); Enter places the active palette tool at the cursor. Tab/Shift+Tab cycle through all selectable canvas objects in horizontal order, including nested mechanics and start/exit/boss markers.
- Enter places the armed palette item at the last cursor position. G toggles the grid; Shift+G cycles 10/20/40/80 px; S toggles snapping.
- Home/End jump the camera to the start/exit; +/- zoom; 0 resets zoom.
- F1 or ? opens the shortcut overlay; F5 play-tests; Shift+F5 starts at the cursor/checkpoint; F6 toggles validation; F7 overlays; F8 mini-map.
- 1–8 switch palette groups; [ / ] cycle items within the active group and show a visible focus outline; Ctrl+K focuses the palette search field, which shows a high-contrast focus border and text caret; Enter selects the first filtered item and Esc leaves search; the search field filters the active group. F10 or Alt+letter opens keyboard-navigable menus; use arrows and Enter.
- Shift-click adds/removes objects; drag empty canvas space to box-select. Drag platforms, hazards and the exit to size them; use the eight handles to resize and the platform rotation knob to rotate (5° snap, Shift for free rotation).
- The palette includes Pan and Erase. Draggable horizontal and vertical scrollbars sit on the canvas bottom and right edges when the document exceeds the visible area; drag a thumb to pan or click its track to jump. Mouse wheel zooms around the cursor; Ctrl+wheel scrolls horizontally; Shift+wheel scrolls vertically. Clicking the mini-map navigates to that world position.
- The properties inspector has inline boolean toggles, numeric +/- and drag-scrub controls, enum dropdowns and colour swatches. Click a field or use Ctrl+Tab to focus it; Tab moves between fields, arrows adjust values, Space toggles booleans and Enter opens a selector/editor. Focused palette entries, inspector controls, menus, import rows and text inputs use a visible high-contrast outline. Text fields support caret movement, Home/End, Shift+Arrow selection and Ctrl+A/C/X/V (clipboard support depends on the platform). ID relationships such as enemy platforms, magnetic-field controllers/targets, and mechanic prerequisites use pickers populated from the current document. Deleting a referenced object lists its dependents and offers to detach those references before deletion.
- Multi-selection exposes align/distribute buttons; Shift+A aligns left and Shift+D distributes horizontally.
- PageUp/PageDown moves the selected object(s) one step forward/backward in draw order. Right-click also offers Bring to front, Send to back, Move forward and Move backward.
- Ctrl+Plus/Minus changes the persistent UI scale; Ctrl+0 resets it. UI scale is clamped to 0.75–1.25 (75–125%); this intentionally differs from the original 100–200% target to keep the current layout within the available panels.
- F9 opens the Draw order panel; Up/Down moves its keyboard focus, Enter selects the focused object, and Esc closes the panel. The focused row has a high-contrast outline; drag rows to reorder objects within a category. Ctrl+Up/Down moves the selected object within its draw-order category.
- Right-click an object for Duplicate, Delete, Bring to front, Send to back, Move forward, Move backward and Properties. F7 overlays show platform IDs, enemy patrol ranges, jump reach, camera viewport and the boss arena when present.
- In the file browser, F2 renames the selected level and Delete starts its delete confirmation; the selected level has a cached thumbnail preview. New/Open/Quit prompt to Save, Discard or Cancel when the document is dirty.
- Recovery copies are kept per document. If multiple autosaves exist at startup, use Up/Down to choose one and Enter to recover it; Esc skips recovery without deleting the copies. Delete opens a confirmation to remove the selected recovery copy; C confirms cleanup of recovery files older than 30 days.
- When validation reports a boss arena width error, click **Fix boss arena** beside the Validation heading to widen the last solid platform or create a missing arena platform.
- The Validation panel warns about long same-height platform gaps and checkpoints without a support platform. Click a warning to select and navigate to the affected platform or checkpoint; a checkpoint is considered supported when its marker is above a platform top within 80 px, including one-way platforms.
- The platform-gap warning is a configurable authoring heuristic: callers of `validate_level(document, platform_gap_seconds=...)` can set the expected uninterrupted traversal time (0.1–60 seconds). The default is 1.68 seconds at the baseline 250 px/s movement speed; this does not change game physics or invalidate a level.

The editor includes procedural palette glyphs with original enemy/guardian sprite previews and fallbacks, searchable palette groups, drag placement, box/multi-selection, resize/rotate handles, align/distribute and draw-order controls, editable properties, menus, validation feedback, per-document periodic recovery autosaves and a multi-document recovery chooser. Validation includes a one-click boss-arena platform fix. Files are stored under `custom_levels/`; only autosave artifacts are git-ignored.

### Accessibility

The standalone editor uses the same narration adapter as the game front end. When spoken feedback is enabled, changes to palette focus, canvas selection, inspector fields and choices, menus, context menus, draw-order navigation and editor dialogs are announced through the available desktop screen-reader/Braille output or browser speech backend.

- Press **Ctrl+Alt+N** to enable or disable spoken editor feedback.
- The setting is saved in the editor settings file and restored on the next launch.
- Core editing remains keyboard-operable when speech output is unavailable; the shortcut only controls announcements.

### Keyboard-only walkthrough

This walkthrough describes a keyboard-only authoring sequence. Its regression, `tests/test_editor_accessibility.py::test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics`, is included in the 1,496/1,496 passing full-suite report on `2b28f20` (2026-12-16). This is synthetic-event/headless verification, not a human-operated desktop acceptance session.

#### Start and place

1. Launch the editor with `py -m orca_game.editor`.
2. Press `8` to open the Boss/Mechanics palette group.
3. Press `Ctrl+K`, type `movable object`, then press `Enter` to arm that tool.
4. Press `Enter` again to place the object at the placement cursor.
5. Press `Ctrl+K`, `Ctrl+A`, type `movable stop`, then `Enter`. Press `L` twice and `I` once; press `Enter` to add the first stop. Press `L` twice and `K` once; press `Enter` to add the second stop.
6. Use the same palette-search sequence for `magnetic field`, then press `Enter` to place it. If needed, the editor creates its controller and target object prerequisites.
7. Search for `current zone`, move the cursor with `L` three times, and press `Enter`.
8. Search for `surface profile`, move the cursor with `I` twice, and press `Enter`.

#### Save and play

- Press `F6` to inspect validation; fix any structural errors before play-testing.
- Press `Ctrl+Shift+S`, type a filename, and press `Enter` to save.
- Press `F5` to play-test; press `Esc` to return to the editor.
- `I/J/K/L` move the placement cursor by one grid step; hold `Shift` for ten grid steps. `Enter` places the active tool. Arrow keys continue to nudge the selected object.
- Hold `Space` and left-drag to pan the canvas.

#### Text editing and import

- `Ctrl+L` edits level name, author, description and realm. `Tab` moves between fields.
- `P` on an object opens native editing for string properties. Use caret arrows, `Home`/`End`, `Shift+Arrow`, `Ctrl+A`, `Ctrl+C`, `Ctrl+X`, and `Ctrl+V`. Clipboard access depends on the desktop platform.
- `Ctrl+I` opens all 21 authored campaign levels. Use arrow keys to inspect realm/name and the summary of preserved mechanic source versus currently editable geometry; press `Enter` to import.
- `Esc` closes the active dialog or exits a focused control.

#### Accessibility and verification notes

- Focused palette entries, inspector fields, menu items, import rows and text inputs use a high-contrast outline.
- UI scale is intentionally clamped to 0.75–1.25 (75–125%) so the current fixed side panels remain usable; it does not claim 100–200% support.
- The game front end has optional narration adapters: desktop screen-reader output through `accessible-output3`, desktop speech synthesis fallback through `pyttsx3`, and browser speech through the Web Speech API. These are optional/not bundled in the base install; install `.[accessibility]` for the desktop adapters. `tests/test_narration.py` tests the adapter routes with fakes, not a physical assistive-technology session.
- The standalone editor is connected to `orca_game.narration.Narrator` through `EditorAccessibilityMixin` and the event dispatcher: focus changes announce palette/search, canvas selection, inspector rows and choices, menus/context menus, draw-order navigation and dialogs. Speech is opt-in, persisted in `.editor-settings.json`, and toggled with Ctrl+Alt+N. `tests/test_editor_accessibility.py::test_standalone_editor_announces_palette_menu_inspector_and_selection` verifies the announcement path with a recording narrator. The test does not exercise a real screen reader, Braille display, desktop speech engine or browser speech backend; those remain manual acceptance tasks.
- The scripted keyboard-only regression exercises tool search, placement, validation, save/reload and construction of the playable runtime using synthetic keyboard events. It is not a human-operated desktop acceptance session.

### File format

Files use UTF-8 JSON with the `.orcalevel.json` extension. The root object has `format: "orca-level"` and `version: 1`. Its main fields are:

- `name`, `author`, `description`, `realm`
- `width`, `height`, `start: {x,y}`, `exit: {x,y,w,h}`
- `background: {top,bottom}` and `theme: {terrain,trim,accent,detail,style}`
- `objective: {type,count?,target?}` and optional `boss: {id}`
- `platforms`: `{id,x,y,w,h,one_way,angle}`; enemy platform references use platform IDs
- `hazards`: `{id,kind,x,y,w,h}`
- `decorations`: `{kind,x,y,scale}`
- `enemies`: `{id,type,x,y,platform}`
- `collectibles`: `{id,kind,power_up?,x,y}`

Supported objectives are `reach_exit`, `collect_all_badges`, `collect_n` (target `badge`, `powerup`, or `either`), `defeat_boss`, and `defeat_all_enemies`. A custom level with a boss starts that encounter when the player reaches the boss arena and the selected objective is complete. `defeat_boss` is the deliberate exception: the guardian starts when the player reaches the arena even though that objective is still incomplete, and the objective completes when the guardian is defeated. Thus a collect objective plus a boss requires the collection first and the guardian second. The loader/validator reports structural errors separately from warnings. Unknown top-level fields are retained when the document is loaded and saved, allowing forward-compatible extensions.

The pure-Python conversion and IO functions live in `orca_game.custom_level`: `loads_level`, `load_level`, `dumps_level`, `save_level`, `validate_level`, `to_campaign_level`, and `from_campaign_level`. Saving uses a temporary file and atomic replacement, retaining the previous version as `.bak`. Level files are limited to 16 MiB and must be valid UTF-8 JSON objects; invalid encoding, excessive nesting and malformed JSON are reported as readable file errors. A failed open leaves the current document and its recovery copy untouched.

#### Mechanic sections and objectives

Beyond the core fields, a document may carry these optional mechanic sections. Absent collections are filled with empty lists on load, and unknown top-level keys are preserved on save. Field-level detail and the implementation status of each family are in Part C below.

| Section | Purpose | Editor support |
|---|---|---|
| `puzzle_devices` | Switch-like devices with states, dependencies (`requires`) and timed transitions | palette tool, inspector, `puzzle_devices=<JSON>` |
| `movable_objects`, `movable_fields` | Pushable bodies with stops; magnetic fields driven by a device | tools for object, stop and field |
| `ecosystem_fields`, `current_zones` | Attract/repel fields and flow rectangles gated by device state | tools / inspector |
| `echo_surfaces` | Sonar-revealed surfaces with material labels | inspector |
| `light_network` | Light sources, mirrors, receivers, blockers | inspector, canvas source/mirror/receiver tools; traced rays execute in the custom runtime |
| `surface_profile` | Waterline, ice cover and authored air openings | Surface profile/opening canvas tools, numeric waterline and JSON opening inspector fields; custom surface and breath runtime |
| `breath_profile`, `pressure_profile` | Air and crush-depth environments | Dedicated zone/pocket/dome/field/emitter/relay canvas tools, typed tuning fields and object inspector |
| `objective.acoustic_memory` | Bounded sonar chamber, console, echo requirements and reveal behavior (Level 7) | Chamber rectangle, console point tool, numeric inspector and echo-surface multi-select |
| `objective.shade` | Norn's Shade allowed interactions and memory plates (Level 19) | Interaction-device multi-select, Shade plate rectangle tool and plate inspector |
| `objective.companion` | Companion actor start, task target, occupancy plates and movement/recovery tuning | Companion actor/task point tools, occupancy-plate rectangle tool, canvas markers/regions and typed objective inspector |
| `predator_prey` | Explicit custom-authored species, directed hunt relationships, creature roster, refuges, occluders and recovery targets | profile inspector JSON fields; Predator actor, Prey actor, Prey refuge and Hunt occluder canvas tools, including keyboard selection cycling |
| `kelp_fields` | Growing kelp with linked devices, current response, a thresholded gate platform and entanglement (Level 10) | palette tool, linked-device inspector, canvas overlay/resize, native gate controls |
| `gravity_fields` | Gated attract/repel fields acting on the player (Levels 19–21) | gravity tool, inspector, overlay |
| `moving_platforms` | Moving ice floes with buoyancy, basin water, valve currents and mooring (Level 14) | moving-platform/floe tool, inspector |
| `sonar_range` | Distance at which sonar reveals echo surfaces and hidden devices | level inspector |
| `authored_puzzle`, `campaign_provenance`, legacy `campaign_mechanics` | Preserved campaign data from imports (read-only; provenance is a campaign number plus hash; legacy source snapshots are inert) | read-only markers, settings inspector |

Additional objective types beyond the five above: `complete_devices` (inspector syntax `objective=complete_devices:device-id=true,other-id=2`), and `sequence_devices` (alias `complete_sequence`; ordered steps with an optional deadline, inspector syntax `sequence_devices:device-a=true,device-b=2:12`). A `defeat_boss` objective may carry a `boss_station` configuration. Optional `acoustic_memory`, `shade` and `companion` profiles are authored under `objective`; breath and pressure settings live in their top-level profiles.

### Mechanics authoring

The level inspector's advanced property editor accepts `objective=complete_devices:device-id=true,other-id=2`. Each entry names a puzzle device and the exact boolean or integer state required before the exit is enabled. The referenced IDs must exist in the level's puzzle-device collection. Imported campaign levels use this rule when the authored puzzle snapshot exposes required device states; those device records are imported alongside the rule. The original `authored_puzzle` and `campaign_mechanics` snapshots remain preserved.

This required-state rule can coexist with imported boss-station profiles. The seven guardian levels (3, 6, 9, 12, 15, 18 and 21) import their authored sonar/device trigger, completion prerequisite, weakness window, cooldown and station geometry. Level 1's legacy station profile is retained. The generic station runtime also preserves Level 15's frost-recovery requirement and Level 18's guardian-recovery gate. The original campaign snapshots remain inert provenance; the imported profile is the executable custom-level representation.

#### Acoustic Memory, Norn's Shade and companion authoring

Use palette group 8 for these profile tools. **Acoustic chamber** draws the Level 7 chamber bounds; **Acoustic console** places its console marker. Select either object to move it, and resize the chamber with its handles. The level inspector exposes the chamber rectangle, console position/radius, pulse and replay limits, reveal timing, and minimum origin separation. **Acoustic required surfaces** is a multi-select of existing echo-surface IDs; the reveal-device field references an existing puzzle device.

**Norn's Shade plate** draws a plate rectangle in the canvas. Select the plate to edit its puzzle-device reference, bounds and active/inactive states. At level properties, **Norn's Shade interactions** is a multi-select of the puzzle devices that the Shade is allowed to activate. References are validated against the level's puzzle-device collection.

Choose **Hunt occluder** and click or drag to add a rectangular obstacle that blocks predator/prey perception and movement visibility. Select, move, resize, copy, paste or delete it like other profile geometry; its record is stored in `predator_prey.occluders`.

Choose **Companion actor** and click to place the companion's initial spawn marker. The marker is drawn as an actor glyph, can be selected and dragged on the canvas, and is reachable with Tab/Shift+Tab. The objective inspector exposes the actor name, spawn coordinates, movement speed, bounds, enabled/recovery settings, command radius, follow/recovery distances and task range. Choose **Companion task** to place its target; the task marker is also selectable and draggable, and its inspector exposes the linked puzzle device, state, hint and prerequisites. The task device must reference an existing puzzle device.

Choose **Companion occupancy plate** and click or drag on the canvas to add a rectangular area that the companion can hold. The editor creates a linked puzzle device and selects the new plate. Move or resize it directly on the canvas; its inspector lets you change the device link and the boolean or integer device states used while occupied and unoccupied. The plate is stored in `objective.companion.plates`, so it works with the existing custom-level runtime and requires no file-format version change.

#### Breath and pressure authoring

**Breath zone** draws/resizes the active zone and **Air refill pocket** adds a refill rectangle. The inspector exposes maximum air, drain/refill rates, warning threshold, grace time and damage interval.

For pressure, **Pressure zone** draws/resizes the zone; **Pressure safety dome** adds a device-gated or ungated refuge; **Directional pressure field** adds a rectangular force field with editable velocity and strength. **Pressure emitter** and **Pressure relay** place point markers with editable direction/range/cone and strength settings; place an emitter before its relay. Select, drag, nudge, resize and delete the canvas objects as with other mechanic objects. The inspector exposes the profile thresholds, exposure/recovery rates, grace period and damage interval.

These tools edit the existing `orca-level` v1 `objective`, `breath_profile` and `pressure_profile` fields. They do not rewrite imported campaign source snapshots or require a format-version bump.

#### Surface profiles

Choose **Surface profile** in the mechanics palette and click the canvas to set the
waterline. The profile inspector exposes `waterline_y` and the authored surface
tuning values. Choose **Surface opening** and click to add an opening in the ice
cover. Each opening is an independent canvas object: select it to edit numeric
`x`, `y`, `w` and `h`; drag or nudge it to move it, use resize handles to
change its bounds, or delete it. The saved file retains the compatible nested
`surface_profile.holes` representation.

The surface section uses `schema_version: 1`. Existing files that omit the
version are treated as legacy v1 and remain loadable; editor-created or edited
profiles are written as v1. A custom level with a surface profile uses the same
surface-crossing system as the Arctic campaign and derives refill pockets from
the authored openings. When both `surface_profile` and `breath_profile` exist,
the active runtime breath-zone rectangle follows `surface_profile.waterline_y`;
the explicit breath profile still supplies its other tuning values and pocket
records, while its exported `breath_profile.zone` snapshot is preserved. The
campaign-vs-custom runtime and editor undo/redo/save/reload regressions passed
in the uploaded 2026-12-15 full-suite report on `f4f13dd`.

#### Predator/prey authoring

The Predator/prey profile is optional and applies only to custom-authored levels;
campaign import does not invent a creature roster. At level properties, edit the
**Predator/prey profile (JSON)** field and enter an empty object to seed the
starter `reef-hunter` and `reef-minnow` species plus an explicit hunt
relationship. The inspector then exposes bounds, species, hunt relationships,
roster, refuges, occluders, puzzle tags, prey recovery targets and recovery
speed as structured JSON/numeric fields.

Species and relationship records use the version-1 schema enforced by the
custom-level validator. Species define an ecosystem role and behaviour/movement
parameters; relationships explicitly connect a predator species to a prey
species and choose an outcome and prey-recovery policy. The editor validates
JSON shape and bounds while editing, and the level validation panel reports
semantic errors such as invalid role/capability combinations, unknown species,
missing device references or missing recovery targets.

After defining a predator and prey species, choose **Predator actor** or
**Prey actor** in palette group 8 and click the canvas to place an actor.
Actors are selectable and movable; their inspector exposes species, active,
protected and huntable state. **Prey refuge** creates a resizable refuge
rectangle. Use the profile JSON fields to configure occluders, puzzle tags and
per-actor recovery targets. The runtime advances the authored roster during
custom gameplay and draws active/lifecycle states. A custom level must include
at least one species and one explicit hunt relationship before it can be
played. See `tests/test_editor_predator_prey_inspector.py` and the existing
predator/prey runtime tests for coverage.

#### Light-network inspector

Imported optical networks expose bounce and segment limits as native numeric
inspector controls. Sources, mirrors, receivers and light-blocking obstacle
references are separated into their own collections. The canvas supports source,
mirror and receiver placement, selection, movement and deletion. It also draws
the bounded traced-ray preview and provides draggable, state-indexed mirror-normal
handles. Collection-level advanced edits remain available in the inspector.

#### Canvas optical-component authoring

The Light mirror and Light receiver tools create canvas objects together with their required puzzle-device records. Mirrors use the schema's `deviceId` reference and a default horizontal normal; receivers use their puzzle-device ID. Both render distinct selection markers, can be selected, dragged or nudged, and delete their linked puzzle-device record with the optical component. Their geometry and device coordinates stay synchronized during editor movement. The editor also exposes draggable, state-indexed mirror-normal handles and a bounded optical ray-tracing preview; these are authoring aids, while the custom runtime remains responsible for evaluating the live network.

#### Boss-station canvas authoring

Choose **Boss station** in palette group 8 (Boss/Mechanics), then click the canvas to place the station at that world position. The ring previews its activation radius. Select and drag the marker to reposition it; Delete removes the station profile. The inspector exposes trigger type (sonar or device), device reference, active state, objective-completion prerequisite, weakness-window duration, cooldown and station coordinates/radius. For device-triggered stations, add the referenced puzzle device first and choose it from the inspector. Imported guardian stations retain their source-authored coordinates, recovery requirements and timing values after JSON save/reload. The dedicated regression in `tests/test_custom_level.py` exercises place/select/hit-test, typed station configuration, movement and JSON round-trip before deletion; the guardian parity matrix drives both campaign and imported custom encounters through activation and expiry, with explicit rejection cases for an attacking, defeated or not-yet-recovered Level 18 guardian. These headless tests do not replace manual desktop/browser visual and gameplay acceptance.

#### Canvas light-source authoring

The palette now includes a Light source tool. Clicking the canvas places a light emitter with a default rightward direction, range and color. Emitters render a direction/range guide, can be selected and moved/nudged, and can be deleted. This overlay is an authoring guide rather than a full optical ray-tracing preview.

#### Currents, echo surfaces, kelp and gravity

The Current zone tool creates a directional rectangle. Select a current to edit
its flow vector, centre/overlap test, device requirements and speed multiplier.
Imported campaign zones preserve each source level's geometry rule: Levels
1–3, 5, 6, 8 and 19–21 use diver-centre tests, while Levels 10–12 and 14 use
player-body overlap.
Level 11's exclusion rectangle belongs to its school/companion entity-current
simulation and does not suppress the player's current. These distinctions are
covered by `tests/test_campaign_current_echo_parity.py`, which also checks
inactive gates and exact edge-touch behaviour.

The Echo Surface tool creates a sonar-return rectangle. Its material can be
selected from the inspector; surfaces are resizable from the canvas. Imported
Level 7, 8, 9 and 19 surfaces are used by the custom sonar systems. Level 7's
acoustic-memory recorder models stone, hollow and absorbing responses, including
attenuation from intersecting surfaces and occlusion by the absorbing wall. Its
chamber and console appear as a canvas overlay; bounds, console position/radius,
recording limits, replay timing, reveal duration, required surface IDs and cache
device can be adjusted in the objective inspector. The material/obstruction
campaign-vs-custom matrix is in `tests/test_campaign_current_echo_parity.py`.

The Kelp field tool requires at least one puzzle device. It creates a bounded
growth/entanglement field linked to the nearest device, and the linked device
can be changed in the inspector. Kelp fields can be selected and resized on the
canvas; the overlay indicates current growth and whether the linked controller
is active. The inspector exposes native gate controls: enable/disable the
blocking gate, edit its X/Y/width/height independently, and set its growth
threshold from 0 to 1. Gate width and height must be positive. The runtime
advances growth, applies current response and damps actors that contact grown
kelp; a gate platform is present exactly while its field growth meets the
configured threshold.

The Gravity field tool creates an attract/repel region. Its gate and polarity
devices are selectable from existing puzzle-device IDs. The overlay displays
whether the field is active, attracting or repelling. The custom runtime applies
the configured force and velocity limits to each active diver.

Campaign import also gives Levels 20–21 their source-authored root objects.
Level 20 has separate western and eastern weights: the World Tree anchor
attracts only the western weight after the root current opens, while the second
rune's repel anchor drives only the eastern weight after the hidden rune is
restored. Each weight is bounded and linked to its own cradle. Level 21's
Ragnarok gravity anchor attracts the final root anchor only after the World Root
valve opens; the sanctum wheel and aurora seal remain gated by the linked cradle.
These are real movable objects using the shared collision-aware magnetic
simulation, not timed position interpolation. Checkpoint snapshots retain their
physical positions and restore them into the movable-object simulation.

Imported Level 14 moving floes are editable as moving-platform objects. Their
water and current profiles are retained in the object inspector, while the
custom runtime simulates buoyancy, valve-driven drift and mooring.

#### Breath and pressure profiles

Campaign import extracts the authored Level 13 breath zone and five air pockets,
Level 16's device-gated directional pressure field, and Level 18's crush-depth
zone, conditional safety domes, directional fields and pressure-coil/relay network.
The custom runtime builds the shared breath and pressure systems from these
versioned profile records. Their canvas authoring tools are **Breath zone**,
**Air refill pocket**, **Pressure zone**, **Pressure safety dome**,
**Directional pressure field**, **Pressure emitter** and **Pressure relay**.
Zones and rectangular records are placed by dragging; emitters and relays are
placed with a click. All are selectable, draggable/nudgeable and included in
Tab/Shift+Tab cycling. The typed inspector remains the place to edit profile
thresholds, rates, directions, references and other tuning values. See the
native-profile interaction and keyboard-navigation regressions in
`tests/test_editor_native_profile_authoring.py`, plus the RW-4 runtime
coverage in `tests/test_custom_level.py`.

### Examples

- [`examples/tutorial_reef.orcalevel.json`](examples/tutorial_reef.orcalevel.json) — compact platforming tutorial.
- [`examples/guardian_arena.orcalevel.json`](examples/guardian_arena.orcalevel.json) — Coral Warden boss arena.
- [`examples/ruin_colossus_arena.orcalevel.json`](examples/ruin_colossus_arena.orcalevel.json) — second boss arena (Ruin Colossus).
- [`examples/enemy_showcase.orcalevel.json`](examples/enemy_showcase.orcalevel.json) — all 15 regular enemy types with representative collectibles and hazards.
- [`examples/switchgate_reef.orcalevel.json`](examples/switchgate_reef.orcalevel.json) — device-based `complete_devices` objective with an interactive switch.
- [`examples/mechanics_showcase.orcalevel.json`](examples/mechanics_showcase.orcalevel.json) — combined authoring reference for ordered device sequences, movable/magnetic objects, ecosystem and current fields, echo surfaces, gravity, moving platforms, gated kelp, predator/prey, light routing, breath and pressure profiles.

These are format examples, not evidence of runtime, desktop, browser or screen-reader acceptance. The mechanics showcase is a combined schema example and includes a sonar-triggered boss station; it does not replace per-family interactive play-test evidence.

### Automated editor acceptance checks

Run the following from the repository root:

```bash
py -m pytest -q \
  tests/test_editor_acceptance.py \
  tests/test_editor_browser.py \
  tests/test_editor_accessibility.py \
  tests/test_editor_architecture.py \
  tests/test_editor_fuzz.py \
  tests/test_editor_native_profile_authoring.py \
  tests/test_editor_predator_prey_inspector.py \
  tests/test_editor_typed_collection_inspector.py \
  tests/test_editor_school_companion_inspector.py \
  tests/test_narration.py
```

The acceptance tests cover resizable-layout drawing at 960×540, 1280×720,
1920×1080 and 2560×1440; both UI-scale limits and persistence; and procedural
palette icons when enemy/guardian sprite preview loading is forced to fail.
The existing keyboard-only walkthrough and narration-adapter tests are included
in the CI acceptance job.

A dedicated GitHub Actions workflow runs these headless checks on Ubuntu,
Windows and macOS and builds the Pygbag package on Ubuntu. The OS matrix uses
SDL's dummy video/audio drivers: it is automated cross-platform regression
coverage, not a real native-window or physical HiDPI session. A successful
Pygbag build is not a browser play-test.

### Automated editor interaction fuzzing

Run `py -m pytest -q tests/test_editor_fuzz.py` from the repository root to
exercise the real window-backed editor under SDL's dummy video driver. The
regression runs eight fixed random seeds with 30 events per seed, mixing mouse
motion/buttons, wheel scrolling, keyboard down/up and text input. It calls
`Editor.handle()` and `Editor.draw()` after every event. It deliberately avoids
the production `Editor.run()` exception catcher so unexpected errors fail the
test directly. This automated headless regression is not a substitute for
desktop, browser, assistive-technology or cross-platform acceptance.

### Verification status

This document is an implementation and control reference, not a platform acceptance report. The latest uploaded full-suite report was generated 2026-12-20 at 20:17 UTC on `5a3fd83`: **1,762 passed, 9 failed, 0 errors and 9 skipped (1,780 total)**. PR #532 has merged its report-driven runtime fixes; the follow-up test-harness corrections on `fix/test-report-followup-2026-12-20` await a fresh CI/full-suite run. The prior 2026-12-16 green baseline is historical only. Passing headless tests do not establish native desktop, browser/Pygbag, physical HiDPI or assistive-technology acceptance.

- **Windows desktop — Verified on:** No manual window session recorded; no Actions matrix result was returned for this commit.
- **macOS desktop — Verified on:** No manual window session recorded; no Actions matrix result was returned for this commit.
- **Linux desktop/headless — Verified on:** The prior green headless suite passed 1,496/1,496 on `2b28f20` (2026-12-16). The latest 2026-12-20 report is not green and awaits rerun after PR #532 and this follow-up. No interactive desktop session is recorded.
- **Resize/layout — Verified on:** All four simulated sizes (960×540 through 2560×1440) passed in the prior 2026-12-16 green report. Native monitor DPI scaling is not certified.
- **UI scale — Verified on:** Both 0.75 and 1.25 limits plus persisted settings passed in the prior 2026-12-16 green report.
- **Keyboard-only — Verified on:** The synthetic-event authoring/save/play-runtime walkthrough passed in the prior 2026-12-16 green report. It is not a human-operated desktop session.
- **Pygbag/web — Verified on:** A packaging workflow is configured, but no workflow run or browser play-test is recorded for this commit.
- **Screen reader — Verified on:** Standalone editor focus announcements use the shared narrator adapter and have synthetic regression coverage. No physical screen-reader/Braille session or browser speech acceptance is recorded.
- **Sprite fallback — Verified on:** Forced enemy/guardian preview-failure coverage for the palette passed in the prior 2026-12-16 green report.

For remaining gaps see "Current implementation state and remaining packages" above. Do not treat the automated report as a native desktop, browser or source-parity sign-off.

## Part B — Requirements baseline

These are the original requirements. Numbering B1–B14 equals the old §1–§14, so a reference such as "§6.4" in older commits and handoffs means B6.4. Unless the remaining packages or C4 list an item as open, treat these as satisfied.

### B1. Deliverables

1. **Level file format** (JSON, versioned) and a documented schema. See §4.
2. **Loader/validator module** `orca_game/custom_level.py` that turns a level file into the existing `CampaignLevel` dataclass (`orca_game/world.py`) and reports validation errors/warnings. No pygame dependency in this module, so it is unit-testable.
3. **Engine integration** so a custom level can be played with all normal gameplay (movement, enemies, power-ups, checkpoints, lives, boss, exit). See §5.
4. **The editor**: package `orca_game/editor/` started with `python -m orca_game.editor [file.json]` and from `main.py --editor`. See §6–§8.
5. **Icons** for every placeable element, generated procedurally at runtime (no new binary assets required). See §7.
6. **Play-test from the editor** (one key) and return to the editor at the same view/selection afterwards.
7. **Tests** under `tests/` (headless, `SDL_VIDEODRIVER=dummy`, `SDL_AUDIODRIVER=dummy`). See §10.
8. **Docs**: the user guide section of this file (usage, shortcuts, file format) and a handoff file in `orca_game/editor/handoffs/AGENT_HANDOFF_PYGAME_LEVEL_EDITOR.md` following the style of the existing handoffs (what changed, what was verified, what was *not* verified).
9. Add the new packages to `[tool.setuptools] packages` in `pyproject.toml` (currently only `orca_game` and `orca_game.bonus`; a new `orca_game.editor` package will not be installed otherwise).

### B2. Facts about the code that drove the design (written for the original brief; several rows are now historical — see the current-state section for the present status)

These were checked in the repo when the brief was written.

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

**Historical brief clarification:** Part B records the editor's original design assumptions, not the current implementation contract. In particular, B2 row 13 and the earlier B4 conversion note saying campaign imports expose simple fields only are superseded by the current mechanic-section catalogue and OG-CUSTOM-005/006 in `orca_game/REQUIREMENTS.md`. Campaign imports now expose supported mechanics through typed v1 sections; source-only/unsupported mechanics remain inert provenance and are reported as uncovered rather than executed.

### B3. Non-goals and hard constraints

- Do not modify or regenerate the 21 authored levels, the Echo/Convergence stages, boss definitions, or enemy AI.
- Do not add dependencies beyond `pygame-ce` (already required). No tkinter-only features; no native file dialogs (they are unreliable under pygame and absent in the Pygbag/web build). Build an in-app file browser instead (§6.7).
- Keep the style of the codebase: `from __future__ import annotations`, frozen/slotted dataclasses for data, type hints, small modules, comments only where they explain non-obvious behaviour.
- Everything must work with `pygame-ce` on Windows/macOS/Linux and must not crash when the SVG rasterizer or audio is missing.
- The editor must be fully usable **without a mouse** for core actions (the project cares about accessibility). See §6.5.

### B4. Level file format (v1)

JSON, UTF-8, extension `.orcalevel.json`. Default folder: `custom_levels/` (create on first save; add to `.gitignore` only the `*.autosave.json` files).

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
- Unknown top-level JSON-safe keys are preserved on load/save (forward compatibility). In the current v1 runtime conversion, unknown enemy types, hazard kinds and collectible kinds produce validation warnings and those unsupported records are omitted from the runtime model; they are not rendered as runtime placeholders. An unknown power-up ID is warned about but remains on its supported collectible record, and the runtime dispatcher ignores that ID. Structural errors and invalid typed mechanic sections block conversion. Keep editor display/preservation behavior distinct from runtime conversion.
- A bad file must produce a readable error list in the editor, never a traceback.
- Write atomically (temp file + rename) and keep one `.bak` of the previous save.
- Provide `to_campaign_level(data) -> CampaignLevel` and `from_campaign_level(level) -> dict` (the second lets the editor **import any of the 21 authored levels as a starting point**). Supported mechanics are exported through typed v1 sections; behavior without typed coverage is reported as a warning and retained only as inert provenance where applicable, not silently executed.

### B5. Engine integration (keep changes minimal and covered by tests)

#### B5.1 Entry point
Add a way to start a game from a custom level without touching level-number branches: for example `Game(custom_level=<CampaignLevel + objective info>, difficulty=..., coop=...)` modelled on how `tide_trial` is handled in `Game.__init__`. Use a reserved level number for internal logic (suggest `0` or a high sentinel such as `900`) and make sure that **no** level-number-specific code (puzzle classes, `PressureDepthSystem` for 18, surface/breath systems, walker type gating) is triggered by it. Audit the ~88 `number ==` / `level_number ==` sites and list in the handoff which you checked.

#### B5.2 Explicit enemy placement
- Add optional `enemy_type: str | None = None` to `EnemySpawnPoint` (default `None` keeps every existing level byte-for-byte identical — assert this with a test that compares the spawn roll results of all 21 levels before/after).
- In `WalkerSystem._spawn_level_walkers`, when the level is a custom/exact level: create **exactly one enemy per placed spawn point** with its declared type, at the placed `x, y`, with patrol bounds from the referenced platform, no random extra enemies, no difficulty count multiplier (hard mode still applies speed/damage via `DIFFICULTY`). Make sure the shared `self.rng` consumption stays deterministic.

#### B5.3 Generic objective/puzzle
Create `CustomLevelPuzzle` implementing exactly the attributes/methods that `Game` uses on `self.puzzle` (see the list below) with a data-driven objective:
- `reach_exit` (default): `completed = True` immediately.
- `collect_all_badges`, `collect_n` (count of badges or power-ups), `defeat_boss` (requires a boss), `defeat_all_enemies`.
`Game` accesses on `self.puzzle`: `last_hint, update, states, progress, completed, sonar, update_boss_station, is_boss_vulnerable, floe_transform, emit_call, update_environment, update_entities_current, update_companion, update_anchor, thermal_warning, player_is_riding_floe, nearest, light_obstacles, interact, interact_from_shade, gate_blocked, devices, definition, update_shade_occupancy, update_floes`. Match the signatures by reading `TideTrialPuzzle` and a simple authored puzzle; no-op the ones that do not apply. `progress` must return `(solved, total)` so the existing "route is sealed (x/y)" message works.
- If the level has a boss, the boss must spawn when the objective prerequisites are met (default: on first reaching the boss arena start, or immediately when objective is `reach_exit`/`defeat_boss`) and the exit must stay locked until the boss-defeat event, as in authored levels. Reuse `_start_boss_if_ready`; document the chosen trigger.

#### B5.4 Isolation from campaign progress
Custom runs must not: unlock levels, award campaign badges, write the Expedition Journal, create/overwrite the campaign resume snapshot, or appear in the world map atlas. Easiest: a `custom` flag on `Game` that the app/progress code checks before saving. Verify with a test that completing a custom level leaves the save data unchanged.

#### B5.5 Launching custom levels outside the editor
Add a minimal "Custom Levels" entry to the title/atlas flow (or a command line `main.py --level path.orcalevel.json`) that lists files in `custom_levels/` and plays one. Keep it small; the editor's play-test is the primary path. (Note: another change is in flight so that campaign navigation routes to the atlas rather than the text "worlds" menu — do not depend on the `worlds` screen.)

### B6. Editor UX specification

#### B6.1 Layout (default 1280×720, resizable, minimum 960×540)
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

#### B6.2 Palette (left) — every placeable thing has an icon, name and tooltip
Tabs or collapsible groups, 40×40 px icons (see §7), searchable (type to filter):
1. **Select / Move** (default), **Pan**, **Erase**
2. **Terrain**: solid platform, one-way platform, slope (one-way with angle)
3. **Hazards**: spikes, vent
4. **Enemies**: all 15 types
5. **Collectibles**: sea-berry, golden-krill, bubble-shell, double-shot, extra life, checkpoint, badge
6. **Decorations**: all kinds (scrollable grid)
7. **Markers**: player start, exit zone
8. **Boss**: 7 guardians (single boss max; placing replaces)

#### B6.3 Mouse controls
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

#### B6.4 Keyboard shortcuts (all must appear in a Help overlay on `F1` or `?`)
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

#### B6.5 Keyboard-only and accessibility requirements
- Every command reachable by mouse is reachable by keyboard (menus open with `Alt+letter` or `F10`, arrow-navigable, Enter to activate, Esc to close).
- Visible focus ring on the focused widget; text fields support typing numbers, `Tab` to next field, `Enter` to commit, `Esc` to revert.
- Sufficient contrast, UI scalable with `Ctrl+Shift++` / `Ctrl+Shift+-` (UI scale 100–200%), colour-blind-safe validation markers (use icon + shape, not colour alone).
- Optional: announce selection/validation changes through the same spoken-output hook the game already uses for accessibility if one exists (`accessibility` extra in `pyproject.toml`: `accessible-output3`, `pyttsx3`); degrade silently if unavailable.

#### B6.6 Properties panel (right)
Shows editable fields for the selection (numeric fields with drag-scrub and typed entry, dropdowns, colour pickers with hex entry and the 7 realm presets, checkboxes):
- Platform: x, y, w, h, one-way, angle, id
- Hazard: kind, x, y, w, h
- Enemy: type, x, y, host platform (dropdown or "nearest"), read-only patrol range
- Collectible: kind / power-up, x, y (auto-generated id shown read-only)
- Decoration: kind, x, y, scale (0.5–3.0)
- Start/exit: x, y, (exit) w, h
- Level (nothing selected): name, author, description, width, height, background gradient, theme colours + style, objective type/target, boss
- Multi-selection: shared fields only (x/y offset, delete, align left/right/top/bottom/centre, distribute evenly)

#### B6.7 File handling
- In-app file browser dialog (list of `custom_levels/*.orcalevel.json`, new-name field, delete/rename, preview thumbnail optional).
- "Import authored level…" lists the 21 campaign levels; creates an editable copy (see §4).
- Autosave every 60 s to `<name>.autosave.json`; offer recovery on next launch after a crash.
- Dirty-flag in the title bar (`*`); confirm dialog (Save / Discard / Cancel) on New, Open, Quit.

#### B6.8 Play-test
- `F5` saves a temp copy, validates (errors block play with a clear message and select the offending object; warnings do not), launches the real `Game` in the same window using the existing renderer/controls/display scaling, and on `Esc` → "Return to editor" (or on level complete/quit) restores the editor state exactly (view, selection, undo history).
- `Shift+F5` starts from the selected checkpoint or the cursor position (set the player start for that run only).
- Play-test must not touch campaign saves (§5.4).

### B7. Icons

No external art is required. Generate every icon procedurally into a cache at startup (lazy, per palette group) and keep them crisp at 40×40 and 24×24:
- **Enemies**: crop the idle frame from the real sheets in `assets/enemies/<type>/` via `EnemySpriteSheets`; fall back to a coloured circle using `ENEMY_PALETTES[type]` with the first letter if loading fails.
- **Boss**: first frame of `assets/bosses/<id>/sheet.svg` (guarded; fallback silhouette with the boss colour).
- **Collectibles**: reuse the colours/shapes in `Renderer._draw_collectibles` (sea-berry `(255,183,109)`, golden-krill `(255,220,111)`, bubble-shell `(141,225,238)`, life `(255,139,158)`, checkpoint `(128,232,198)`, badge `(255,232,151)`) with a small glyph per kind so they are distinguishable without colour.
- **Terrain/hazards/markers**: simple vector glyphs drawn with `pygame.draw` (solid block, thin one-way bar with arrows, slope, spike triangles, vent with bubbles, flag for start, door/portal for exit).
- **Decorations**: render each kind with the game's own decoration drawer onto a small surface and scale to fit; since that drawer only has a few shape families, add a small per-kind tint/label so e.g. `iceberg` and `kelp` look different in the palette.
- Optional extra: a script `tools/export_editor_icons.py` that dumps all icons to `custom_levels/icons/*.png` for documentation.

### B8. Architecture suggestions (adapt if the code suggests better)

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

### B9. Validation (shown live in a panel; click an entry to jump to the object)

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

### B10. Tests and verification

Add focused tests (do not rely on a display; use SDL dummy drivers and `pygame.Surface`):
1. **Format**: round-trip load/save is lossless (including unknown keys); malformed files give error lists; every authored level 1–21 survives `from_campaign_level → to_campaign_level` for the supported fields.
2. **Loader**: `to_campaign_level` produces a valid `CampaignLevel` (frozen dataclasses, correct `platform_index`, `exit_bounds` tuple, theme tuple-of-pairs).
3. **Engine**: a custom level starts via `Game(custom_level=...)` for each objective type; placed enemies spawn exactly as authored (types, counts, positions); level-number-gated random enemies do not appear; boss arena validation; exit locked/unlocked by objective; hard mode still works.
4. **Regression**: all 21 authored levels produce identical enemy spawn lists before/after the `enemy_type` field (capture a golden snapshot first); **the whole existing suite still passes** (report the exact count before and after).
5. **Isolation**: completing a custom level does not change save data, badges, journal, resume snapshot or the atlas.
6. **Editor logic (headless)**: undo/redo for every command type, hit-testing, snapping, resize handles, copy/paste, multi-select align/distribute, validation rules, palette filtering, keyboard-only placement (`Tab`/`Enter`/arrows).
7. **Smoke**: instantiate the editor app, feed synthetic `pygame.event.Event`s (place a platform, enemy, collectible, set start/exit, save, press F5, return), assert the document and saved file.
8. **Icons**: every palette entry has a non-empty icon surface, including when enemy/boss sprite loading is forced to fail.

In the handoff file state honestly what was and was not run (as the existing handoffs do). Run the full suite (`py -m pytest` from the repository root) and include the result.

### B11. Phases (suggested order; each phase should leave the repo green)

1. **Format + loader + validation** (§4, §9, tests 1–2). No UI.
2. **Engine hooks** (§5; tests 3–5). Prove a hand-written JSON level is playable via `main.py --level`.
3. **Editor core**: window, canvas, camera, select/move/place for platforms, start/exit, undo/redo, save/load.
4. **Palette + icons + all element types** (enemies, collectibles, hazards, decorations, boss) and the properties panel.
5. **Productivity**: multi-select, copy/paste, align/distribute, snapping options, mini-map, overlays, validation panel, import authored level.
6. **Play-test round-trip**, autosave/recovery, help overlay, UI scale, polish, docs, handoff.

**Out of scope for v1 (list as "future work" in the handoff, do not half-build):** currents and water volumes, pressure domes, surface/breath zones, light beams, movable objects, ice floes, puzzle devices and sequences, per-level bespoke boss rules, Echo/Convergence stages, co-op-specific placement, undo history persisted across sessions, multi-level campaigns/world packs, sharing/export to the web build.

### B12. Acceptance criteria

- A person can launch the editor, place a start, platforms, an exit, several enemy types, every power-up kind, a checkpoint, a life, a badge, hazards and decorations using only the mouse, save, press `F5`, and play the level to completion in the real game.
- The same level can be built **keyboard-only** (documented in the user guide section of this file).
- Placing e.g. one lionfish and one piranha on a custom level yields exactly those two enemies in the game.
- Every palette entry has an icon and tooltip; the Help overlay lists every shortcut from `input_map.py`.
- Invalid levels never crash the editor or the game; they produce readable messages.
- Authored levels 1–21, Echo stages, Tide Trials and all existing tests behave exactly as before.
- Custom play leaves campaign progression untouched.

### B13. Open decisions (use these defaults unless the project owner says otherwise)

| Question | Default |
|---|---|
| Editor window size | 1280×720 resizable; UI scale persisted in a small settings file next to `custom_levels/` |
| Grid size | 20 px (cycle 10/20/40/80); snap on |
| Reserved level number for custom runs | `0` (verify nothing indexes arrays by it) |
| Boss trigger | Boss spawns when the objective prerequisites are met; for `reach_exit`/`defeat_boss` it spawns when the player enters the arena's left edge |
| Max level width | 20 000 px (camera and world assumptions: verify nothing breaks above the authored 4 800) |
| Where custom levels live | `custom_levels/` (gitignored autosaves, committed examples allowed) |
| Include 2–3 example levels | Yes: `examples/tutorial_reef.orcalevel.json`, one with a boss, one enemy showcase (used by tests too) |

### B14. File map for quick orientation

- Level data & dataclasses: `orca_game/world.py`, `orca_game/models.py`, `orca_game/config.py`
- Game construction and level-number branches: `orca_game/game.py` (`Game.__init__`, `_check_exit`, `_start_boss_if_ready`)
- Enemies and spawn logic: `orca_game/enemies.py` (`ENEMY_PALETTES`, `_choose_type`, `_spawn_level_walkers`, `WalkerSystem`)
- Enemy / boss art loaders: `orca_game/enemy_sprites.py`, `orca_game/boss_sprites.py`, `orca_game/svg_spritesheet.py`; assets in `assets/enemies/`, `assets/bosses/`
- Bosses: `orca_game/bosses.py` (`BOSS_DEFINITIONS`, `BossSystem.spawn`)
- Drawing of level elements: `orca_game/renderer.py` (`_draw_platforms`, `_draw_hazards`, `_draw_decorations`, `_draw_collectibles`, `_draw_exit`)
- Generic-puzzle precedent and data-driven level precedent: `orca_game/tide_trials.py` (`TideTrialPuzzle`) and the `tide_trial` branch of `Game.__init__`
- App loop, scaling, key map: `orca_game/app.py`, `orca_game/display_scale.py`, `orca_game/presentation.py`
- Save/progress (must not be touched by custom play): `orca_game/save_data.py`, `orca_game/resume_data.py`, `orca_game/journal.py`
- Handoff style to imitate: `docs/project/HANDOFF_ARCHIVE.md`
- Run locally from the repository root: `py -m pip install -e ".[test]"`, `py -m pytest`, `py main.py`

---

## Part C — Campaign parity

### C1. Requirement and definition of done

**Requirement.** For each of the 21 authored levels, a person must be able to *import it into the editor, edit it, save it, and play it in the custom runtime with the same gameplay mechanics as the campaign* (puzzle graph, completion rule, currents, light, movable objects, breath/pressure, floes, boss encounter rules, etc.), and a level built from scratch must be able to use the same mechanics. Geometry-only import is **not** parity.

Constraints (unchanged from B5): no campaign level-number branches for custom levels; campaign behaviour and the 21 authored factories must not change; custom runs never touch campaign saves; unknown or not-yet-editable data must survive load/save (preserve-but-warn).

**Definition of done for a mechanic family** (all required before the family is called "supported"):
1. Typed, versioned schema section with IDs and references; validation of references, ranges, ordering and cycles; migration note from v1.
2. Importer fills it from the authored level (and keeps the raw snapshot as a fallback).
3. Editor: a palette tool or inspector section to create, move, resize, link and delete the objects, plus a canvas overlay that shows them. No field that can only be edited by hand-typing JSON.
4. Runtime: a generic, data-driven system built from the document (no `number ==` branches) with the same constants as the campaign source.
5. Tests: unit tests for schema/validation, an editor test (place, edit, undo, save, reload), and a **parity test** that drives the campaign `Game` and the imported custom `Game` with the same scripted inputs and asserts equal puzzle states / completion / boss-trigger results for at least one authored level using the family.

### C2. Source inventory — level by level

Source-level inventory from the 2026-12-12 audit (level layout factories in `world.py`; puzzle sources: levels 1–4 in `puzzle.py`, levels 5–21 in `level_five.py` … `level_twenty_one.py`; shared mechanics in `environment.py`, `light_beams.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py`, `predator_prey.py`, `surface.py`). It lists what each stage contains; it is **not** a statement of what the editor already covers (that is C4).

| Level | Authored layout source | Puzzle / mechanic source | Mechanic families identified in source |
|---:|---|---|---|
| 1 | `world.py` — default branch of `create_campaign_level(1)` | `puzzle.py` — `LevelOnePuzzle` | Ordered coral devices and prerequisites; shootable timed seedshot bud; required-device completion; state-gated directional currents and swim-surface multipliers; Coral Warden weakness window. |
| 2 | `world.py` — `_create_coral_level_two` | `puzzle.py` — `LevelTwoPuzzle` | Ordered anemone sequence; pressure plate; movable pearl-shell weight with discrete stops; directional current; attract/flee ecosystem fields with source links, target tags and solid-geometry occlusion; school route and optional ecosystem/predator-prey behaviours. |
| 3 | `world.py` — `_create_coral_level_three` | `puzzle.py` — `LevelThreePuzzle` | Four-heart dependency chain; hidden device revealed by sonar; required-state completion; restored current field; timed boss vulnerability window. |
| 4 | `world.py` — `_create_sunken_ruins_level_four` | `puzzle.py` — `LevelFourPuzzle` | Multi-stage light reflection; mirror normals/orientations; prisms and receivers; bounce limits; magnetic relic, magnetic field and cradle; optional shield and harmful beam; required receiver/device states. |
| 5 | `world.py` — `_create_sunken_ruins_level_five` | `level_five.py` — `LevelFivePuzzle` | Required relic/weight puzzle; movable objects; magnetic field; object cradles and stop positions; light/device progression (full constants and transitions require detailed extraction). |
| 6 | `world.py` — `_create_sunken_ruins_level_six` | `level_six.py` — `LevelSixPuzzle` | Multi-field movable core; discrete core fields/stops; west/east cradles; required state sequence; magnetic/field-driven object movement. |
| 7 | `world.py` — `_create_deep_trench_level_seven` | `level_seven.py` — `LevelSevenPuzzle` | Required trench puzzle states; authored echo surfaces/material interactions; sonar/light or sound study interactions (exact data fields to extract). |
| 8 | `world.py` — `_create_deep_trench_level_eight` | `level_eight.py` — `LevelEightPuzzle` | Echo surfaces; vent currents; required echo/device progression; timed or state-dependent current effects. |
| 9 | `world.py` — `_create_deep_trench_level_nine` | `level_nine.py` — `LevelNinePuzzle` | Rift echo surfaces; crystal object and relay plate; movable/relay interactions; required puzzle states. |
| 10 | `world.py` — `_create_kelp_forest_level_ten` | `level_ten.py` — `LevelTenPuzzle` | Ordered seedling/root-switch sequence; kelp ecosystem fields; root anchors; root currents; field source/target configuration. |
| 11 | `world.py` — `_create_kelp_forest_level_eleven` | `level_eleven.py` — `LevelElevenPuzzle` | Ordered spore-bell sequence; garden anchors and current; living-school entity group/members; glowfish route and route devices. |
| 12 | `world.py` — `_create_kelp_forest_level_twelve` | `level_twelve.py` — `LevelTwelvePuzzle` | Ordered spore-pillar sequence; cathedral anchors/currents; companion task and its target/state requirements. |
| 13 | `world.py` — `_create_arctic_ice_shelf_level_thirteen` | `level_thirteen.py` — `LevelThirteenPuzzle` | Breath holes/safe pockets; ice mirrors and light-reflection puzzle; required mirror/device states; Arctic surface/breath interactions. |
| 14 | `world.py` — `_create_arctic_ice_shelf_level_fourteen` | `level_fourteen.py` — `LevelFourteenPuzzle` | Moving ice floes; floe routes/stops; ice currents; water basins; buoyancy stiffness, water drag, angular drag, maximum speed and mooring radius. |
| 15 | `world.py` — `_create_arctic_ice_shelf_level_fifteen` | `level_fifteen.py` — `LevelFifteenPuzzle` | Ordered low/vault/crown beacon sequence; required beacon states; Arctic progression and boss/puzzle gating. |
| 16 | `world.py` — `_create_hadal_depths_level_sixteen` | `level_sixteen.py` — `LevelSixteenPuzzle` | Explicit device definitions; pressure fields; ordered device prerequisites; deep-pressure environment interactions. |
| 17 | `world.py` — `_create_hadal_depths_level_seventeen` | `level_seventeen.py` — `LevelSeventeenPuzzle` | Explicit Hadal device definitions; required state sequence; level-specific interaction and reveal rules (full transitions require detailed extraction). |
| 18 | `world.py` — `_create_hadal_depths_level_eighteen` | `level_eighteen.py` — `LevelEighteenPuzzle`; `PressureDepthSystem` | Pressure-zone bounds; pressure domes; emitter and relay; directional pressure fields; max exposure, exposure/recovery rates, warning threshold, grace period, damage interval and pulse timings. |
| 19 | `world.py` — `_create_nordic_realms_level_nineteen` | `level_nineteen.py` — `LevelNineteenPuzzle`; `NornsShadeSystem` | Ordered runes and fjord gate; hidden/revealed devices; echo surfaces with material profiles; current and player gravity field; light source/mirror/receiver network; bounded recorded shade actor with allowed interactions and timing/sample limits. |
| 20 | `world.py` — `_create_nordic_realms_level_twenty` | `level_twenty.py` — `LevelTwentyPuzzle` | West/east movable weights and stop positions; root current fields; player gravity field; level-specific state/dependency rules. |
| 21 | `world.py` — `_create_nordic_realms_level_twenty_one` | `level_twenty_one.py` — `LevelTwentyOnePuzzle` | Ordered fjord runes; root valve/anchor/cradle; player and root gravity fields; root current and anchor speed; hidden aurora receiver; sanctum wheel/prism; boss station; boss weakness window and cooldown; solo/duet state rules. |

### C3. Shared runtime mechanic catalogue

These modules are part of the authored-level data contract and must be represented by the schema and inspectors; they are not mere renderer effects.

| Runtime module | Data / behaviour that the editor must expose |
|---|---|
| `puzzle.py` | Device IDs, positions, labels, required flags/values, prerequisite references, hidden/shootable flags, ordered sequences, interaction radius, sonar range, timers, boss weakness windows, current rectangles/vectors/surface multipliers, light mirror normals and receiver requirements. |
| `level_five.py`–`level_twenty_one.py` | Each stage's complete device graph, object specs, fields, anchors, routes, echo surfaces, state counters, hidden conditions, cooldowns and puzzle-specific transition rules. Do not flatten these to a generic list of decorative devices. |
| `environment.py` | Breath zone bounds and pockets; air capacity/drain/refill/warning/grace/damage values; directional pressure field geometry/vector/strength; pressure dome bounds; glow-source and light-propagation configuration. |
| `light_beams.py` | Light source origin/direction/range; mirror positions/radii/orientation normals; prism/receiver/blocker definitions; maximum bounces/segments; occlusion and resulting beam path. |
| `movable_objects.py` | Object IDs, dimensions, allowed movement bounds, authored stops, snap radius, magnetic field IDs/radii/targets and initial/current discrete state. |
| `ecosystem_fields.py` | Field IDs/types/shapes/centres/radii/strength/falloff/target tags/source IDs/occlusion/max acceleration. |
| `school_runtime.py`, `predator_prey.py` | Entity group/member definitions, species/relationships, routes, response tags, attraction/flee/hunt settings and deterministic runtime state that is part of authored gameplay. |
| `surface.py` | Surface profile, waterline/openings, ice cover/breach configuration and surface-action settings; distinguish authored profile data from runtime-derived state. |
| `game.py`, `bosses.py` | Level-number-selected puzzle system, boss identity/station/arena, prerequisites, vulnerability windows/cooldowns/weakness labels and trigger conditions. |

### C4. Coverage today, by mechanic family

<!-- state-review-2026-12-20 -->
> **Automated verification status (2026-12-20).** The latest uploaded full-suite report records **1,762 passed, 9 failed, 0 errors and 9 skipped (1,780 total)** on `5a3fd83`, generated at 20:17 UTC. PR #532 has merged its report-driven runtime fixes; the remaining test-harness corrections on `fix/test-report-followup-2026-12-20` require a fresh CI/full-suite run. The 9 skips are source-contract limitations, not failures. This status does not certify native desktop, browser/Pygbag, physical HiDPI or assistive-technology acceptance.

The following is a source review of the implementation plus the RW-5 follow-up changes. Rectangle selection and Select All enumerate the supported top-level and nested canvas collections. Keyboard nudging translates authored centre coordinates for magnetic, ecosystem and gravity fields; Tab/Shift+Tab includes fixed start/exit anchors alongside nested mechanics and boss markers. "Runtime" means a generic custom-level path exists; a green scripted parity test is not a substitute for end-to-end playthroughs or platform acceptance.

| Family | Imported for | Editor | Custom runtime | Remaining gap |
|---|---|---|---|---|
| Base geometry, enemies, collectibles, boss id | 1–21 | yes | yes | — |
| Completion rule `complete_devices` | 1–21 | inspector + typed sequence authoring | yes; EP-5 adds reusable ordered/cyclic device state machines for Levels 12 and 15 | Any further source-specific transition found by the coverage review must be added to the typed adapter and its coverage row. |
| Puzzle devices and timed transitions | 1–21 | palette + inspector | generic switch/dependency model plus EP-5 ordered/cyclic state machines | Add a typed adapter only where the source-to-typed coverage review identifies an actual unrepresented transition. |
| Movable objects + magnetic fields | L2, L4–L6, L20–L21 | object/stop/field tools; campaign import adds the two Yggdrasil weights and Ragnarok root anchor with one-to-one cradles | shared push physics, bounds/collision checks, source-gated per-object attract/repel wells and saved physical positions | Fresh runtime report plus desktop/browser interaction acceptance. |
| Ecosystem fields | L2, L6 | tool + inspector | attract/flee/lure field evaluation | The campaign defines no predator/prey roster; optional custom-profile predator/prey support is separate. School-route parity is covered for the authored L2/L11 profiles. |
| Kelp fields | L10 | palette + linked-device inspector + canvas overlay/resize + native gate enabled/X/Y/width/height/threshold controls | growth, current response, thresholded gate platform and entanglement | The relevant editor/import regressions pass in the 2026-12-15 full-suite report; desktop/browser acceptance remains. |
| Current zones | L1–L3, L5–L6, L8, L10–L12, L14, L19–L21 | tool + inspector + rectangle resize | centre/overlap tests, device gates and surface multipliers | New parity matrix covers all 13 levels with imported diver-current zones plus all eight levels without such zones. For each zone it compares campaign/custom flow and surf multiplier with gates enabled/disabled, diver-centre vs body-overlap boundaries and exact edge-touch. Level 8 is centre-tested; L10–L12 and L14 use body overlap. Level 11's school/companion exclusion is not a diver-current exclusion. The parity matrix is included in the 1,496/1,496 passing full-suite run on `2b28f20`; desktop/browser acceptance remains. |
| Echo surfaces / sonar | L7–L9, L19 | tool + material inspector + canvas resize | material-labelled sonar returns and hidden-device reveal | Existing material-return cases cover each imported surface in L8, L9 and L19. The added Level 7 matrix checks four origins across the absorbing wall, stone and hollow surfaces, including unobstructed, occluded and cross-surface attenuated returns against the campaign recorder. The Level 7 attenuation/occlusion matrix is included in the 1,496/1,496 passing full-suite run on `2b28f20`; timed acoustic recording/replay remains a separate mechanic. |
| Level 7 acoustic memory | L7 | Acoustic chamber/console canvas tools, typed profile inspector and echo-surface multi-select | bounded pulse recording, spaced-origin validation, timed replay and cache reveal | Native desktop/browser visual and assistive-technology acceptance. |
| Light network | L4, L12–L13, L15, L19 | inspector + canvas source/mirror/receiver/prism tools, ray preview and normal handles | typed ray tracing, blockers, receiver states and EP-5 state-driven campaign optical effects | Desktop/browser visual comparison and light-range tuning. |
| Surface profile | L13–L15 | Surface profile/opening tools + inspector | SurfaceSystem and derived breath behaviour | Import/schema/editor regressions pass in the 2026-12-15 full-suite report; desktop/browser acceptance remains. |
| Breath / pressure profiles | L13, L16, L18 | Typed profile inspector; canvas zones, refill pockets, safety domes, directional fields, emitters and relays | shared breath, pressure, field and emitter/relay systems; imported Level 13 runtime derives its breath-zone boundary from the surface-profile waterline while preserving the original exported breath-profile zone | Campaign-specific parity and desktop/browser light-range/visual tuning. |
| Boss station | L3, L6, L9, L12, L15, L18, L21 (all seven guardians); legacy L1 profile retained | Boss/Mechanics palette: dedicated station marker, range ring, hit-test, drag, delete, copy/paste and typed inspector | sonar- or device-triggered weakness windows; imported guardian completion, station-radius, cooldown and recovery gates | Regression matrix compares campaign/custom activation, mid-window exposure and expiry for all seven guardian levels; it checks source constants for L15/L18/L21, L15 frost recovery, L18 rejection while dashing/defeated/below its recovery threshold, and cooldown lockout. Legacy L1 import has a round-trip regression. Canvas test covers place/select/hit-test/configure/move/save-reload/delete. The regression matrix and canvas authoring test are included in the 1,496/1,496 passing full-suite run on `2b28f20`; desktop/browser visual acceptance remains pending. |
| Moving ice floes | L14 | moving-platform/floe tool + inspector | buoyancy, basin water, valve currents, drift and mooring | Scripted campaign/custom parity now covers pushes from both directions on all three floes, rider translation/rotation and detachment, each mooring/valve gate, and diver fall recovery. Desktop/browser acceptance remains. |
| Norn's Shade | L19 | Shade interaction-device multi-select; plate canvas placement, selection and typed plate inspector | bounded recording/playback actor and allowed device interactions | Scripted campaign/custom parity covers shade-only plate occupancy and independent co-op trace/playback; native desktop/browser and assistive-technology acceptance. |
| Gravity fields | L19–L21 (player wells); L20–L21 (root-object wells) | gravity tool + inspector + overlay; campaign import exports separate player and allowlisted root-object wells | gated attract/repel forces for active divers and the specifically linked root weights/anchor; object polarity, prerequisite gates and physical positions remain separate from player gravity | Fresh runtime report plus desktop/browser interaction acceptance. |
| School / entity group | L2, L11 | objective school profile + entity-group runtime | route/lure/plate dwell, obstacles and gated mass/drag currents | Campaign/custom scripted parity covers the authored L2 and L11 school progression. |
| Companion / co-op | L10–L12; L21 role occupancy | Companion start/task markers and occupancy-plate rectangle tool, drag/resize, linked-device state inspector and typed behaviour controls | follow/wait/assist tasks, per-level recovery policies, slot-specific plates and solo-release cache; the generic imported Level 21 adapter reveals the sanctum cache on duet readiness but activates it only through the solo fallback | Campaign/custom automated regressions pass in the 2026-12-15 report; manual co-op and native visual acceptance remain. |
| Authored puzzle inventory (`authored_puzzle`) | 1–21 | read-only markers, settings inspector, "convert to editable device" | typed sections are authoritative; inventory is not executed | Retained as data-only reference/legacy editing support; source-only behaviour is called out by validator warnings. |
| Campaign provenance (`campaign_provenance`) | 1–21 | read-only metadata | no runtime behaviour | Campaign number plus level-module SHA-256 only; no Python source text. Legacy `campaign_mechanics` snapshots are load/save compatible but never executed. |

### C5. Implemented slices (condensed log of the former parity document)

| Slice | What it added | Limits stated at the time |
|---|---|---|
| Campaign source provenance | Compact `campaign_provenance`: campaign number and level-module SHA-256 only; legacy `campaign_mechanics` source snapshots remain inert and round-trip unchanged; typed `surface_profile` (waterline, identified openings, breach speed, air gravity, airtime, spyhop, drag). | No embedded source text; provenance is read-only. Legacy snapshots are retained inertly for compatibility. |
| Device graph | `puzzle_devices`: id, label, position, initial state (bool/int), required flag, interaction radius, `requires` as `{"id","state"}` objects, hidden/shootable flags, up to 16 timed transitions (`from_state`, `to_state`, `after_seconds` 0.1–600). Validation of duplicates, self/missing references, bounds. Palette tool, inspector, runtime with dependency gating. `object:<movable-id>` references a movable object's stop index. | Generic switch behaviour only. |
| Authored inventory | `authored_puzzle` snapshot from instantiating the campaign puzzle class: devices (ids, labels, positions, states, flags, dependencies), initial states, required-state requirements, public settings and module constants. Amber markers, hit-testing, settings/constants inspector, convert-to-editable. | Read-only reference; cannot infer completion logic that is not declarative. |
| Movable objects | `movable_objects` (position, size, bounds, stops, snap radius, response tags and device prerequisites) with the shared `MovableObjectSet` push simulation, nearest-stop tracking (`Game.movable_object_stops`), renderer (bodies, routes, stops), and exact object-position checkpoints. | Campaign-specific object families still need source-by-source parity review. |
| Magnetic fields | `movable_fields` (controller device, position, radius, strength, stop radius, target ids, optional field-level `requires`); editor tool; radial `MagneticFieldSpec` extraction for L4 and L5 (L5 gate `west-current-gate`). | Only the simple radial family. |
| Root weights and cradle routing | Level 20 exports independent West/East root weights, source-defined bounds/stops, a valve-gated attract well and a second-rune-gated repel well; each weight drives only its own cradle. Level 21 exports the final root anchor, its root-valve movement prerequisite, the source-defined root gravity well and its linked sanctum cradle. Root object stops/plate overlap now derive from actual collision-aware `MovableObjectSet` positions, not elapsed-time interpolation; checkpoint restore writes the exact saved position back into the simulator. | Added physics, interaction-gate, linked-cradle and position-resume regressions; execution is pending on this branch. Native desktop/browser acceptance remains separate. |
| Ecosystem fields and currents | L2 attract/flee fields and L6 `CORE_FIELDS` → `ecosystem_fields`; typed source/target validation and custom movable-object field runtime; custom predator/prey profiles now advance from the main `Game._step` loop with solid-platform occluders. | Campaign Level 2 has no authored predator/prey roster to import. Optional custom school/companion/predator checkpoints are now persisted through a per-document resume sidecar (or browser local storage), autosaved during play, restored only when the source-level SHA-256 identity matches, and cleared on completion. Campaign-authored predator/prey data remains unavailable and is not fabricated. |
| Echo surfaces | L7 (5), L8 (3), L9 and L19 → `echo_surfaces`; imported custom runtime reveals material-labelled returns through sonar; L7 acoustic-memory configuration is retained separately. Regression coverage exercises L9/L19 after JSON save/reload. | Campaign-specific timed acoustic recording/replay, attenuation and occlusion remain distinct from basic material-return surfaces. |
| Light network | L4, L13, L19 → `light_network`; inspector fields, canvas source/mirror/receiver authoring, direct hit-testing, rendered bounds, box selection, bounded ray preview and draggable state-indexed mirror-normal handles. | Campaign-specific optical effects beyond the typed graph remain out of scope. |
| Completion rules | Objective types: `reach_exit`, `collect_all_badges`, `collect_n`, `defeat_boss`, `defeat_all_enemies`, plus `complete_devices` (import promotes authored `required_states`) and `sequence_devices` / alias `complete_sequence` (ordered steps, ≤64, optional 0–600 s deadline, reset to initial states). | Campaign-specific side effects not reproduced. |
| Boss station | `defeat_boss` objective may carry `boss_station` with sonar/device trigger, station coordinates/radius, completion gate, device state, weakness window and cooldown; Level 15 frost recovery and Level 18 boss recovery gates are imported. | All seven guardian encounters (L3, L6, L9, L12, L15, L18, L21) import station profiles and have a scripted campaign/custom activation-and-expiry matrix. The legacy L1 profile is also round-trip tested. The canvas authoring regression exercises placement, selection, hit-testing, typed configuration, movement, JSON save/reload and deletion. Current-branch execution plus manual desktop/browser acceptance are still separate verification gates. |
| Breath and pressure | `breath_profile` (zone, refill pockets, capacity/drain/refill, warning, grace, damage interval) and `pressure_profile` (crush zone, device-gated domes, per-diver exposure/recovery, directional fields) on the shared `BreathSystem` / `PressureDepthSystem`; typed inspector tuning and native canvas editing for zones, pockets, domes, fields, emitters and relays. Campaign import exports Level 13 breath data, Level 16 directional pressure and Level 18 crush-depth/safety/pressure-network data. On imported Level 13 runtime, the active breath zone follows `surface_profile.waterline_y` without mutating the authored/exported `breath_profile.zone`. |
| Companion / co-op | Optional `objective.companion`, `objective.duet`, and `objective.diver_plates` profiles are editable in the objective inspector; companion start and task locations also have native canvas markers. Follow/wait/assist tasks, per-level recovery policies, co-op recovery and shared devices are executed by the custom runtime. | Campaign/custom progression regressions cover L10–L12 and L21 occupancy; the generic imported Level 21 adapter reveals the sanctum cache on co-op duet readiness while keeping cache activation solo-only. Native Level 21 behavior is separate. |

### C6. Document sections (schema reference)

Top-level keys of the `orca-level` v1 document as implemented. Core: `format`, `version`, `name`, `author`, `description`, `realm`, `width`, `height`, `start`, `exit`, `background`, `theme`, `objective`, `boss`, `platforms`, `hazards`, `decorations`, `enemies`, `collectibles`. Mechanics: `puzzle_devices`, `movable_objects`, `movable_fields`, `ecosystem_fields`, `current_zones`, `echo_surfaces`, `gravity_fields`, `moving_platforms`, `kelp_fields`, `light_network`, `surface_profile`, `breath_profile`, `pressure_profile`. Objective extension sections used by campaign imports include `required_states`, `steps`, `boss_station`, `acoustic_memory`, `shade`, `companion` (including companion occupancy `plates`), `school`, `diver_plates` and `duet`. These are additive optional fields within v1; older files remain valid because `load_level` fills absent optional collections and unknown fields are preserved. `new_document()` produces the current normalized shape.

---

## Part D — History, rules and reproduction

### D1. Resolved defects (kept so they are not reintroduced)

| ID | Defect | Resolution |
|---|---|---|
| D-01 | `editor/app.py` did not import (`IndentationError`, half-merged edit in `b1733d03`). | Fixed in `ddeed85a`. |
| D-02 | `Editor.__init__` never set `ui_scale`/`settings_path` (crash on first draw). | Fixed in `ddeed85a`. |
| D-03 | `hit_test` raised `KeyError` on documents without optional keys (all shipped examples). | Fixed; documents are normalised on load. |
| D-04 | `validate_level` unpacked platform dicts as tuples (broke F5 on nearly every level). | Fixed. |
| D-05 | Editor tests used `Editor.__new__` fixtures, stale expectations. | Fixed over several PRs; last four corrections applied by `patch_editor_final.py`. |
| D-06 | 12 failures in campaign, ecosystem-field, level-six, level-two and predator-prey tests. | Gone in the current suite (only RW-1's test fails). |
| D-07, D-10 | Tracked `*.bak` files and one-off patch scripts. | Backups removed in `dbfd0902`; **two patch scripts are again at the repo root** (RW-1). |
| D-08 | CI not gating merges. | **Open** (RW-1). |
| D-09 | No test drove the real `Editor`. | `tests/test_editor_smoke.py`, `test_editor_design_errors.py`, `test_editor_architecture.py` exist. |
| R-01 | Importer wrote requirements as `[id, state]` pairs; levels 1, 3, 18 failed to import. | Objects `{"id","state"}`. |
| R-02 | `new_document()` lacked optional keys, so save/reload changed the document. | Complete document. |
| R-03 | Deep JSON relied on `RecursionError` (Python-version dependent). | Explicit nesting limit (100). |
| R-04 | Tab in the level-text dialog discarded the typed field. | Commits before switching. |
| R-05 | "Detach and delete" left the dialog open. | Closes it. |
| R-06 | `convert_authored_device()` missing. | Added with context-menu entry. |
| R-07 | Any validation error replaced the editor with a repair screen and ignored input (including undo). | Only malformed documents (`Invalid level document:`) block; design errors go to the validation panel. |
| R-08 | Timers compared floats with `== 0`. | Epsilon. |
| RW-2 | Level 3 imported as `reach_exit` despite its four-heart puzzle gating completion. | `LevelThreePuzzle.required` explicitly exposes all four hearts as required true states; campaign-import regression test verifies the imported objective and custom-runtime completion. |

<!-- state-review-2026-12-14 -->
### D1a. Defects found in the 2026-12-14 review

| ID | Defect | Resolution |
|---|---|---|
| D-11 | Level 2 could not be imported or played: the importer activated the garden ecosystem fields (`garden-cache-school-attractor`, `garden-flee-lamp-field`) although their target, the glowfish school, is not imported; the validator correctly rejects inert fields, so `to_campaign_level` raised. | R-09 (interim): only fields with a compatible movable target are activated; the others stay preserved in `authored_puzzle["ecosystem_fields"]`. Remove the filter once the school import lands and its tests pass. |
| D-12 | `test-reports/{junit.xml,report.json,REPORT.md}` are tracked although `AGENTS.md` says the directory is git-ignored. Every local run rewrites them, and the committed copy went stale (claimed 1,162 tests / 0 failures while the real result was 1,317 / 44). | Untrack `junit.xml` and `report.json` (`git rm --cached`) and ignore them; quote CI results instead. `REPORT.md` may stay only if it is explicitly labelled historical. |
| D-13 | At least 25 PRs merged while the suite was red (first red: #166, 11:15; 44 failures at head). | Required status check; no xfail without a recorded reason. |
| D-14 | `test_game_level_number_branches_are_fully_audited` expected 10 sites in `custom_level.py`; there are 44, all inside `_campaign_puzzle_snapshot` (import time, authored level number). | T-08. |
| D-15 | This brief overclaimed ("implementation complete", "scripted parity covers …") for families whose parity tests fail. | the C4 status override; keep claims tied to a green run. |
| D-16 | Level 14 custom-imported floes received an extra global linear damping factor (`exp(-3.6 * dt)`) that the campaign floe simulation does not apply; only basin drag is applied to linear velocity. This caused campaign/custom motion parity drift. | PR #385 sets imported Level 14 floe linear damping to `0.0`, preserving basin drag and the existing campaign/custom parity assertions. The Level 14 campaign/custom regression passed in the 2026-12-15 uploaded full-suite report on `f4f13dd`; desktop/browser acceptance remains separate. |
| D-17 | Custom predator/prey actors could enter the runtime without the persisted `lifecycle_state` field, although lifecycle transitions, recovery and checkpoints consume it. Invalid supplied states were also not rejected at roster construction. | Runtime initialization now defaults the field to `active` and rejects values outside the lifecycle state vocabulary; regression coverage checks defaults and invalid values. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-18 | Multi-object align/distribute treated nested canvas objects (surface openings, predator/prey actors, light-network objects and boss stations) as top-level arrays or dictionaries. This could create unrelated top-level keys, leave nested objects unmoved, or shift centre-based coordinates incorrectly. | Selection editing now resolves the authored record for each supported canvas object and translates it by the change in its rendered bounds, preserving centre-based anchors and linked light-device positions. Regression coverage aligns and distributes a predator/prey actor and light source alongside a platform. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-21 | Select All omitted multiple native canvas objects that keyboard cycling and the layer panel could reach, including profile geometry, authored puzzle devices and start/exit/boss anchors. Multi-object operations therefore depended on the selection entry point. | Select All now uses the same native profile, authored-device and singleton-anchor coverage as keyboard traversal, alongside the existing platform, mechanic, predator/prey and light-network collections. Entries are included only when they have drawable bounds. Regression coverage checks authored devices, light prisms and the start anchor; desktop/browser acceptance remains a separate gate. |
| D-20 | Hit-testing for movable and gravity fields read only legacy `x`/`y` coordinates, although centre-authored fields are positioned by `center`. Their visible marker could not be selected at its rendered location and could instead be selected near the origin. | Hit-testing now uses the authored `center` pair, with the legacy `x`/`y` fallback retained. Regression coverage checks both field families and ensures the origin is not treated as their location. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-19 | Keyboard nudging wrote `x`/`y` keys onto ecosystem fields, whose authored position is stored in `center`, and did not move the nested boss-station record. The visible object therefore stayed in place despite the editor accepting the nudge. | Keyboard nudge now updates the ecosystem field centre and `objective.boss_station` coordinates directly. Regression coverage checks both objects and asserts that no stray position keys are introduced. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-22 | Copy/paste offset centre-authored magnetic, ecosystem and gravity fields by writing legacy `x`/`y` keys instead of changing `center`, so pasted fields retained their original visible positions. | Paste now offsets the authored `center` pair for these field families and retains the legacy coordinate path for other objects. Regression coverage copies and pastes all three families and checks that no stray `x`/`y` keys are added. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-23 | Canvas dragging treated centre-authored magnetic, ecosystem and gravity fields as top-left-origin objects and accessed nonexistent `x`/`y` keys, raising an error instead of moving the selected field. | Drag now translates the authored `center` pair for these field families. Regression coverage drives the mouse-release drag path for all three and checks that no stray coordinate keys are created. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-24 | Rectangle (box) selection only enumerated the original platforming objects and predator/prey actors/refuges, so visible mechanic collections, surface openings, light-network objects and boss stations could not join a box-selected group. | Box selection now enumerates the same copyable collections as Select All and additionally includes the boss-station singleton, while preserving the existing start/exit/boss handling. Regression coverage exercises a real mouse-release selection over top-level and nested mechanic objects. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-25 | Boss stations were selectable, movable, alignable and deletable as nested objective objects, but the generic clipboard path looked for a top-level `boss_station` list. Copying silently skipped the selected station. | Copy now resolves `objective.boss_station`; paste offsets its position, gives an authored ID a fresh unique value, and restores the nested objective record. Regression coverage checks the copied settings, offset coordinates and selection state. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |

### D1b. Defects found in the 2026-12-15 report

| ID | Defect | Resolution |
|---|---|---|
| D-26 | A repelling magnetic field approached an authored terminal bound asymptotically, leaving the Level 20 eastern root weight 0.146 px short after the regression's fixed simulation window. | `clamp_to_bounds` now snaps only sub-quarter-pixel residuals to the exact authored bound. The existing Level 20 regression covers the terminal position; rerun it and the full suite before claiming the fix verified. |
| D-27 | The companion-task inspector included `none` even though a task must reference a real puzzle device. | Companion-task `device_id` choices now contain only existing puzzle-device IDs. Optional `none` values remain available only on fields whose schema supports them. |
| D-28 | The air-pocket palette tool supported rectangle-drag placement but not single-click/keyboard placement, so the all-palette smoke test found no document change. | Single-click/keyboard placement now creates a bounded 100×80 refill pocket centred on the cursor; rectangle-drag placement remains available for custom sizing. |

### D2. Rules for every agent

- **Run the code.** Compile, run the full suite and a headless smoke before every PR; paste real counts. If you could not run something, say so; never write "should pass".
- One concern per PR. Do not mix refactors with behaviour changes.
- Do not edit the 21 authored levels, boss definitions, enemy AI or save formats without a regression test first.
- Never leave a half-merged edit (D-01, D-02 were exactly that). Re-read your own diff.
- Never commit backups, generated reports or one-off patch scripts.
- The `orca-level` v1 format stays backward compatible; a schema change needs a `version` bump and a migration test. Preserve unknown data and show a "preserved but not editable" notice.
- Custom levels use internal level number `0`; never add a `level_number ==` branch that a custom run could reach without recording it in `tests/test_wp7_engine_hardening.py`.
- Update the remaining packages and C4 in the same PR that changes what is implemented.

### D3. How to reproduce the checks

```bash
cd .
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

| D-26 | Light-network sources, mirrors and receivers were drawn on the canvas and included in box-selection enumeration, but geometry had no corresponding object bounds or point hit-testing. Clicking these visible objects could not select them, and box selection silently skipped them because their bounds were `None`. | Added rendered-size bounds for sources and radius-based bounds for mirrors/receivers, plus point hit-testing in topmost draw order. Regression coverage checks all three object types, their bounds and a nearby miss. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |
| D-27 | The resize-handle whitelist excluded movable objects and moving platforms, even though both have editable width/height and canvas bounds. Their authored `x/y` values represent centres, so applying the generic top-left resize math would also corrupt their positions. | Enabled resize handles for both families and converted the resized rectangle back to centre-based `x/y` while preserving width/height. Regression coverage verifies expansion from the east handle and the resulting bounds. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |

| D-28 | The editor shell overrode geometry's light-network bounds with a fixed default radius of 10, while point hit-testing and the geometry bounds used the authored/default light radius (7 for sources; authored or 20 for mirrors/receivers). Rectangle selection could therefore use a smaller box than the actual selectable/rendered region. | The editor now delegates all object bounds to the shared geometry helper, so point hit-testing and box selection use the same light-object extents. Regression coverage compares the editor bounds against geometry for sources, mirrors and receivers. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |

| D-29 | Keyboard nudging updated the authored centre for ecosystem fields only. Centre-authored magnetic and gravity fields fell through to the generic x/y path, leaving their visible positions unchanged while adding stray coordinates. | Keyboard nudge now handles movable, ecosystem and gravity fields together, translating their centre pair and retaining the legacy x/y fallback. Regression coverage nudges all three families and checks that no stray coordinates are introduced. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |


| D-30 | Tab/Shift+Tab selection cycling only enumerated the original platforming collections and surface openings. Puzzle devices, mechanic fields, moving platforms, nested predator/prey and light objects, and singleton markers were unreachable through keyboard selection. | Selection cycling now gathers all supported top-level and nested canvas objects, adds authored puzzle markers and singleton start/exit/boss/boss-station objects, and orders them by rendered horizontal centre. Reverse cycling from an empty selection starts at the last item. Regression coverage verifies a full cycle and reverse-start behaviour. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |


| D-31 | The editor's own point hit-test intercepted light-network objects using a generic minimum 14px/default 10px radius, while shared geometry and rendered bounds use 7px for sources and 20px (or the authored radius) for mirrors/receivers. This made click selection disagree with visible object bounds. | Removed the duplicate light-network shortcut and delegated all point hit-testing to the shared geometry implementation. Added regression checks for source misses outside its 7px radius and mirror/receiver hits within their 20px default radii. The associated regression is covered by the 2026-12-15 full-suite report on `f4f13dd` (1,358/1,358 passed); desktop/browser acceptance remains a separate gate. |

## Custom-runtime notes moved from the general port checklist
- [x] Imported custom-runtime parity fixes (PR #192): Level 13's running custom breath zone derives its upper boundary from the imported `surface_profile.waterline_y`, while the authored/exported `breath_profile.zone` remains unchanged for snapshot parity. The generic imported Level 21 puzzle reveals `sanctum-duet-cache` when duet readiness or the solo fallback is active, while the cache's activated output remains solo-only; the native Level 21 puzzle path is unchanged.
- **F-06 (custom-runtime side) Ecosystem puzzles — authored custom-runtime integration implemented; campaign content remains opt-in and no campaign predator roster is fabricated.** The shared field evaluators and Level 2 school integration remain unchanged. Authored custom predator/prey profiles now advance in the main fixed-step Game loop with deterministic exclusive hunt ownership, field-influenced pursuit/evasion, solid-geometry-aware refuge selection, capture/lifecycle commits and bounded recovery. A scatter capture dispatches only to prey carrying the matching authored school group ID; individual school members move to deterministic refuge destinations, remain scattered while a compatible predator is in perception range, then reform toward their saved anchor. The custom ecosystem checkpoint now persists the live predator/prey roster, assignments, hunt timers, event ledger, school member positions, destinations, lifecycle timers and reform anchor; restore validates into candidate runtimes before committing. Regression coverage was added for custom capture-to-school scatter and deterministic checkpoint continuation. The refuge selector intentionally uses directly reachable authored refuge approaches, not general multi-waypoint pathfinding. All ecosystem behavior is optional; mandatory objectives remain independently solvable in solo play. New tests have not yet been executed on this branch, and desktop/Pygbag play acceptance plus JS/Pygame fixture execution remain required.

## Where editor documents live
Everything about the level editor is in this file and in `handoffs/` next to it (per-agent change log; append new editor handoffs there). The former `LEVEL_EDITOR.md` and `LEVEL_EDITOR_AGENT_BRIEF.md` were merged into this file.


Friendly ambient creatures are available in the Decor palette as named `Friendly creature: ...` tools. They can be placed as decorations and support selection, movement, deletion, copy/paste, scale editing and save/reload. The editor canvas draws species-coloured silhouettes.


Pearl clam collectibles are available in the Items palette as `Pearl clam`. They use the pearl collectible kind and support the standard collectible selection, movement, deletion, copy/paste and save/reload workflows.


The Draw order layer panel lists every drawable canvas object, including native mechanic/profile objects (predator/prey roster, refuges and occluders; light-network objects; profile geometry; authored puzzle devices and anchors). Keyboard focus and Enter selection must work for those objects just as for legacy platforms, hazards, decorations, enemies and collectibles.


Light-network state effects keep their `when` requirements synchronized with puzzle-device deletion. Deleting a referenced device removes only that requirement and preserves the effect and any requirements for other devices.



Standalone rectangular light-network obstacles are native canvas objects in the Mechanics palette as **Light obstacle**. They are placed as 64×48 rectangles, visibly rendered, and participate in hit-testing, box selection, Select All, Tab/Shift+Tab cycling, layer listing, drag, keyboard nudge, resize, copy/paste, deletion and per-object inspector editing. The global `light_network.obstacles` JSON inspector remains available for advanced editing and for blockers linked to existing movable objects; linked-object blockers are not duplicated as standalone canvas rectangles.


## Additional existing editor requirements (2027-01-01)

12. [OG-EDITOR-REQ-012] Recovery copies deep-copy the document and record source path, timestamp, optional-key presence and mechanic snapshots. Recovery parses JSON without applying editor defaults, restores optional-key presence, and reattaches a source path only when it exists and its derived per-document recovery filename matches the candidate. Malformed metadata must not crash recovery; malformed or missing recovery data must leave the current document untouched. Successful recovery marks the result dirty.
13. [OG-EDITOR-REQ-013] Recovery cleanup removes only files older than the requested threshold; per-file OS errors must not prevent cleanup of other files. Candidate ordering is deterministic and selection indices are clamped after cleanup.
14. [OG-EDITOR-REQ-014] Fatal-error diagnostics/recovery copies are distinct from periodic dirty-only autosave. Do not claim the autosave interval or filesystem failure behavior is verified unless tested.
15. [OG-EDITOR-REQ-015] Typed inspector edits preserve orca-level v1, unknown legacy properties and malformed/non-object records read-only. Use bounded actions/path-aware mutation, preserve stable indices/references, and reject invalid edits atomically.
16. [OG-EDITOR-REQ-016] Reference pickers include imported authored-puzzle IDs from top-level and nested objective containers. Deletion of referenced objects must detach with confirmation/warning or safely rebind; never leave dangling references.
17. [OG-EDITOR-REQ-017] The 250-step history bound and keyboard-complete navigation are separate from proving every command/compound gesture undoable. Narration, focus traversal, desktop usability and real-browser interaction need separate evidence.
18. [OG-EDITOR-REQ-018] **Dialog clipboard text encoding.** Copy/cut writes the selected dialog text to Pygame's `SCRAP_TEXT` clipboard as UTF-8 bytes terminated by NUL. Paste reads the first NUL-terminated byte sequence and decodes UTF-8 with replacement for malformed sequences; unavailable clipboard data must fail safely without crashing.


## Per-file editor requirements (traceability)

| Requirement ID | File | Requirement | Existing status note |
|---|---|---|---|
| OG-EDITOR-MOD-001 | `orca_game/editor/__init__.py` | Keep editor package import lightweight and side-effect free. | Requirement added here; import smoke check. |
| OG-EDITOR-MOD-002 | `orca_game/editor/__main__.py` | Delegate module execution to the editor entry point without duplicating bootstrap behavior. | Requirement added here; desktop editor launch acceptance. |
| OG-EDITOR-MOD-003 | `orca_game/editor/accessibility.py` | Provide editor focus narration and accessible selection feedback without duplicate announcements. | Requirement added here; editor accessibility tests. |
| OG-EDITOR-MOD-004 | `orca_game/editor/app.py` | Provide standalone editor bootstrap and compose editor mixins; keep desktop event loop and browser async loop entry paths correct. | Requirement added here; editor smoke/browser tests. |
| OG-EDITOR-MOD-005 | `orca_game/editor/commands.py` | Maintain bounded snapshot undo/redo history with deterministic restoration and no Pygame dependency. | Requirement added here; editor command tests. |
| OG-EDITOR-MOD-006 | `orca_game/editor/dialogs.py` | Own text-entry/import/modal workflows; validate input and preserve cancellation/no-mutation semantics. | Requirement added here; editor dialog tests. |
| OG-EDITOR-MOD-007 | `orca_game/editor/editing.py` | Implement placement, drag, selection, duplication, deletion and file workflows; preserve unique IDs, exact drag deltas and one-item layer enumeration. | Mapped cross-cutting; editor acceptance/smoke tests. |
| OG-EDITOR-MOD-008 | `orca_game/editor/events.py` | Route keyboard/pointer events deterministically; support Tab/Shift+Tab traversal and avoid event leakage across editor/game modes. | Mapped cross-cutting; editor event tests. |
| OG-EDITOR-MOD-009 | `orca_game/editor/geometry.py` | Provide pure snapping, coordinate, bounds, resize and hit-test helpers shared by draw and pointer interactions. | Requirement added here; geometry/editor tests. |
| OG-EDITOR-MOD-010 | `orca_game/editor/icons.py` | Generate deterministic procedural icons at requested sizes without external raster assets or mutation of shared surfaces. | Requirement added here; editor rendering tests. |
| OG-EDITOR-MOD-011 | `orca_game/editor/inspector.py` | Edit validated object properties and layers through typed controls; preserve references, defaults and authored document schema. | Mapped; typed inspector tests. |
| OG-EDITOR-MOD-012 | `orca_game/editor/lifecycle.py` | Own editor frame loop, shutdown and recoverable error presentation; keep browser execution cooperative and non-blocking. | Mapped cross-cutting; browser/editor acceptance. |
| OG-EDITOR-MOD-013 | `orca_game/editor/menus.py` | Route menu/context actions and display-scale settings without bypassing document validation or undo history. | Requirement added here; editor smoke tests. |
| OG-EDITOR-MOD-014 | `orca_game/editor/model.py` | Own window-independent document/selection state and unique object ID allocation; avoid Pygame imports. | Requirement added here; editor architecture tests. |
| OG-EDITOR-MOD-015 | `orca_game/editor/palette.py` | Filter/cycle palette tools and cache icon artwork without changing authored object definitions. | Requirement added here; editor palette tests. |
| OG-EDITOR-MOD-016 | `orca_game/editor/predator_prey_inspector.py` | Author structured predator/prey profiles with validated species, roster, relationship and refuge references. | Mapped; predator/prey inspector tests. |
| OG-EDITOR-MOD-017 | `orca_game/editor/recovery.py` | Save recoverable autosaves and restore document lifecycle safely without overwriting newer valid work. | Requirement added here; editor recovery tests. |
| OG-EDITOR-MOD-018 | `orca_game/editor/rendering.py` | Render editor canvas, overlays, selection and error screens from model state; rendering must not mutate document data. | Requirement added here; editor rendering/acceptance tests. |
| OG-EDITOR-MOD-019 | `orca_game/editor/shared.py` | Provide shared editor constants/document helpers without introducing duplicate ownership or divergent defaults. | Requirement added here; editor architecture tests. |
| OG-EDITOR-MOD-020 | `orca_game/editor/typed_collections.py` | Edit structured collections through typed controls while preserving v1 schema, references, validation and stable collection indices. | Mapped cross-cutting; typed collection tests. |
| OG-EDITOR-MOD-021 | `orca_game/editor/validation_panel.py` | Present validation issues with stable severity/labels and no window dependency. | Requirement added here; editor validation tests. |
| OG-EDITOR-MOD-022 | `orca_game/editor/widgets.py` | Keep pure UI scale/window layout helpers bounded and consistent with the editor's logical coordinate model. | Requirement added here; editor widget tests. |
| OG-EDITOR-MOD-023 | `orca_game/editor/AGENTS.md` | Define editor contributor rules for custom-level schema authority, editor/runtime boundaries, accessibility, browser/desktop constraints, validation, tests and handoff evidence. | File/path identified; payload-level or runtime verification remains pending. |
| OG-EDITOR-MOD-024 | `orca_game/editor/handoffs/2026-12-14-pygame-editor-rw7-configurable-gap.md` | Preserve the dated RW7 configurable-gap handoff's implementation context, affected-file references, decisions and follow-up history; apply the shared handoff-record contract in `docs/REQUIREMENTS.md`. | File/path identified; payload-level or runtime verification remains pending. |
| OG-EDITOR-MOD-025 | `orca_game/editor/handoffs/AGENT_HANDOFF_PYGAME_LEVEL_EDITOR.md` | Preserve the editor agent handoff's current scope, contributor guidance, requirement links and outstanding work; apply the shared handoff-record contract in `docs/REQUIREMENTS.md`. | File/path identified; payload-level or runtime verification remains pending. |


## Requirements-first generation gate

Follow the repository requirements-first policy in docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md and the core package guidance at orca_game/AGENTS.md. Editor features require an approved OG-EDITOR requirement in this file before code is generated or changed. The per-file IDs in the traceability table allocate ownership but do not authorize any additional behavior.

For every new or changed editor feature, specify user trigger, focus/keyboard behavior, selection and mutation semantics, validation/error feedback, undo/redo behavior, persistence/recovery impact, desktop/browser behavior and acceptance tests. Add a stable OG-EDITOR-NNN ID and link test assertions to it. Do not infer a new editor capability from an inspector field, JSON key, widget or generic collection helper. Every newly editable property/device must have a schema rule, validation rule, conversion/runtime consumer, reference policy and save/load behavior requirement. Mark missing or unverified pieces explicitly; do not silently ship a partial authoring surface.
