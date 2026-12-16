# AGENTS.md — Pygame level editor (`orca_game/editor/`, port-only)

The editor and the custom-level runtime have **no JavaScript counterpart**; the `src/` AGENTS files do not apply. Port-wide rules are in `ports/pygame/AGENTS.md`. User controls and the file reference are in `LEVEL_EDITOR.md`; the original requirement baseline (B1–B14), defect log (D-xx) and open work (RW-x) are in `LEVEL_EDITOR_AGENT_BRIEF.md`. This file holds the requirements an agent must keep true when touching the editor, and the code layout.

## Requirements
1. **Never modify authored content.** The 21 campaign levels, Echo/Convergence stages, boss definitions and enemy AI are read-only inputs; `from_campaign_level` imports them as starting points and must not change them. Custom levels run as internal level number `0`.
2. **No new dependencies** beyond `pygame-ce` (and CairoSVG for sprites). No native file dialogs (absent under Pygbag): the editor has its own file browser. It must not crash when the SVG rasteriser or audio is missing.
3. **Keyboard-complete.** All core actions (create, select, cycle with Tab/Shift+Tab, nudge, resize, edit properties, save, play-test) work without a mouse. Tab cycling must reach every object class, including puzzle devices, mechanic fields, moving platforms, nested predator/prey and light objects. Native profile canvas objects must also participate: Acoustic Memory bounds/console, Shade plates, companion actor/task anchors, breath zones/pockets and pressure zones/domes/fields/emitters/relays.
4. **File format `orca-level` v1** (`custom_level.FORMAT`/`VERSION`), UTF-8 JSON, extension `.orcalevel.json`, at most 16 MiB. Width 1600–20000, height 540–2000. A schema change needs a `VERSION` bump plus a migration test.
   - Core keys: `format, version, name, author, description, realm, width, height, start, exit, background, theme, objective, boss, platforms, hazards, decorations, enemies, collectibles`.
   - Mechanic sections: `puzzle_devices, movable_objects, movable_fields, ecosystem_fields, current_zones, echo_surfaces, gravity_fields, moving_platforms, kelp_fields, predator_prey, light_network, breath_profile, pressure_profile` (plus `surface_profile`, which carries its own `schema_version: 1`; unknown explicit versions are rejected).
   - Objective types: `reach_exit, collect_all_badges, collect_n, defeat_boss, defeat_all_enemies, complete_devices, sequence_devices, complete_sequence`.
   - Vocabulary: 15 enemy types, 7 boss ids, 4 power-ups, collectible kinds `powerup|life|checkpoint|badge`, hazard kinds `spikes|vent`.
5. **Round-trip safety.** Unknown top-level keys and unknown kinds are preserved on load/save (unknown kinds show a validation warning, never a crash). Objects are referenced by id (platforms by id, not index); deleting or moving a referenced object keeps references valid or detaches them with a warning. A bad file yields a readable error list, never a traceback. Native profile tools edit the existing v1 schema in place; keep Shade/device and Acoustic Memory/echo-surface references validated, and keep generated profile IDs unique.
6. **Atomic saves.** `save_level` writes a temp file and renames it, keeping one `.bak` of the previous file. `*.autosave.json` files are never committed.
7. **Undo/redo** is bounded snapshot history of 250 steps (`commands.py`).
8. **Validation** (`custom_level.validate_level`, shown live in the validation panel, entries jump to their object): errors, plus warnings such as outside-world, near start/exit, density, same-height platform gaps (`platform_gap_seconds`, default 1.68 s of swimming at baseline speed) and checkpoints more than 80 px from support; dependency-cycle and reference checks.
9. **Runtime.** `to_campaign_level(doc)` + `custom_puzzle.py` run a custom level through `Game(custom_level=…, custom_objective=…)` with exactly one enemy per placed spawn (no random extras) and a data-driven objective. Light networks, breath/pressure, currents, echo surfaces, gravity, kelp, moving platforms, ecosystem fields and predator/prey reuse the shared runtime systems instead of duplicating them.
10. **Docs truthfulness.** Update `LEVEL_EDITOR_AGENT_BRIEF.md` Part A/C4 in the same change as behaviour, and state what was run and what was not.
11. **Accessible focus output.** Route standalone editor focus transitions through `orca_game.narration.Narrator`, the same desktop screen-reader/Braille and browser speech adapter used by the game. Announce palette/search, canvas selection, inspector rows and choices, menus/context menus, draw-order navigation and dialogs. Keep speech opt-in, persist the setting, and provide Ctrl+Alt+N to toggle it.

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
`tests/test_custom_level*.py`, `test_custom_environment.py`, `test_level_document_io.py`, `test_editor_architecture.py`, `test_editor_references.py`, `test_editor_design_errors.py`, `test_editor_native_profile_authoring.py`, `test_editor_predator_prey_inspector.py`, `test_editor_school_companion_inspector.py`, `test_editor_space_pan.py`, `test_editor_smoke.py`, `test_editor_accessibility.py`, `test_editor_acceptance.py` (four window sizes 960×540–2560×1440, UI-scale bounds, sprite-preview failures), `test_editor_fuzz.py` (8 fixed seeds × 30 generated events through the real `Editor`, exceptions not swallowed), `test_import_all_levels_playable.py` (every authored level imports and runs in the custom runtime), `test_wp7_engine_hardening.py`. The uploaded full-suite report generated 2026-12-15 10:08 UTC on `f4f13dd` records 1,358/1,358 tests passing, including the editor architecture, reference, design-error, accessibility, acceptance, fuzz, smoke, custom-level and document-I/O suites listed above. The native-profile-authoring feature branch adds its own focused regression file; that file has not yet been executed. No GitHub Actions run/status was returned for that commit. These headless automated results do not replace native desktop, browser, physical HiDPI or assistive-technology acceptance.

## Remaining implementation packages
Only code and authoring capability still to be written is listed here (test execution, playtests, platform acceptance and CI administration are tracked elsewhere). Basis, reviewed 2026-12-16: the real importer was run over all 21 campaign levels (`from_campaign_level` + `validate_level`, importable without pygame) — all 21 import with 0 validation errors — and `custom_puzzle.py`, `custom_level.py` and `editor/*.py` were searched for each level-specific field. "Editor support" below means a palette tool, canvas handle or typed inspector field; a raw-JSON inspector field counts as *not yet structured*.

### What exists today (do not redo)
Typed, validated, round-tripped and editable in the editor: puzzle devices and ordered sequences, movable objects and fields, ecosystem fields, current zones, echo surfaces, gravity fields, moving platforms, kelp fields, predator/prey, light networks (with mirror-normal handles and ray preview), breath/pressure profiles (palette tools for zones, pockets, domes, fields, emitters, relays), surface profile with openings, acoustic memory chambers, Norn's Shade plates, companion anchors and tasks, boss stations. Validation also performs warning, cycle and reference checks.

### Package EP-1 — Structured level-specific runtime blocks (`authored_puzzle.campaign_runtime`)
**Gap.** `from_campaign_level` exports bespoke per-level runtime data that `custom_puzzle.py` executes, but **no editor code references any of these fields**, so they cannot be authored, inspected, drawn or validated beyond a shape check, and a new custom level cannot use them. Present in the current import:

| Level | `campaign_runtime.kind` data | Needed authoring surface |
|---|---|---|
| 11 | `fan_device`, `fan_cycle`, `fan_orientation`, `sequence` | Rotating-fan object: device link, orientation cycle list, ordered sequence; draw its flow cone |
| 12 | `deflector_device`, `deflector_cycle`, `deflector_orientation`, `first_step_requires`, `base_light_segments`, `aligned_light_segments`, `sequence` | Deflector object with orientation cycle; the two light-segment sets expressed as `light_network` sources/mirrors instead of raw segment lists |
| 15 | `beacon_sequence`, `base_light_segments`, `aligned_light_segments`, `aligned_orientation`, `frost_profile` | Ordered beacon list; frost profile (zones, timing) as typed objects |
| 17 | `current_regions`, `phase_period_seconds`, `phase_active_seconds`, `pressure_origin`, `pressure_range`, `pressure_half_angle`, `pressure_impulse`, `pressure_cooldown_seconds`, warning time | Phased current regions (period/active window per region) and a directional pressure pulse emitter with cone preview |
| 20 | `root_objects`, west/east weight gates, `weight_speed`, `mirror_gate` | Weighted root objects with gates, start/target positions and speed; link to gravity routing |
| 21 | `root_objects`, `anchor_start`, `anchor_target_x`, `anchor_speed` | Anchor object with start/target/speed |

Work items:
1. Audit `custom_puzzle.py` for how each key is consumed (`fan_device`, `east_weight_gate`/`west_weight_gate`, `weight_speed`, `mirror_gate` and `anchor_speed` appear only in the importer, `custom_level.py`, and not in `custom_puzzle.py` — decide per field whether the runtime must consume it or the importer should stop emitting it) and define one typed, versioned schema per `kind` (section name, e.g. `rotating_fans`, `deflectors`, `phased_currents`, `pressure_pulses`, `root_weights`, `anchors`); keep `campaign_runtime` as the importer output of these typed sections, not a parallel format.
2. Importer emits the typed sections; `validate_level` checks ids, device references, cycle lengths, non-negative timings and cone/range bounds; unknown versions rejected as for `surface_profile`.
3. Palette tools, canvas drawing with handles (cone/range/target markers), inspector forms, Tab cycling, nudge/resize, reference-safe deletion and undo for every new object class.
4. Runtime executes the typed sections identically to the campaign versions (no level-number branch; extend the `test_wp7_engine_hardening.py` audit).
Done when a level built from scratch in the editor can reproduce each mechanic above, and an imported Level 11/12/15/17/20/21 contains no `campaign_runtime` data that is not also visible and editable in the editor.

### Package EP-2 — Structured actors: school, companion prerequisites, duet, diver plates
**Gap.** These are edited only as raw JSON text fields in the inspector (`objective.school`, `objective.duet`, `objective.diver_plates`, companion prerequisites). The school route, member offsets, call radius, follow time and entity current (Levels 2 and 11) are not editable on the canvas at all (`route`, `member_offsets`, `call_radius`, `follow_seconds`, `entity_current` have no editor references).
1. School object: place/select a school, drag route waypoints, set member count and offsets (preview ring), speed, bounds, call radius, follow seconds, lure and field tags, and scatter behaviour as the runtime (`school_runtime.py`) defines it.
2. Duet: role plates (dawn/dusk/cache) as placeable devices with a "solo release" link and `min_players`; remove the JSON field.
3. Diver plates: placeable plates with id, bounds, required player index and required dwell; canvas drawing and validation (reachable, unique ids).
4. Companion task prerequisites: pick devices from a list; no free-text JSON.
Done when no `(JSON)` field remains for these four blocks and every field round-trips through the typed form.

### Package EP-3 — Remove remaining raw-JSON editing
The inspector still exposes `Breath Profile (JSON)`, `Pressure Profile (JSON)`, `Sequence steps (JSON)` and `Boss station (JSON)`. Replace each with typed forms (numbers, enums, device pickers, region handles on the canvas) that show validation inline. Boss station needs on-canvas radius/position handles and a picker for `trigger`, `requires_complete`, `window_seconds`, `cooldown_seconds` and, for the Level 15/18 forms, `min_safe_seconds` and `requires_boss_recovery` (only `safe_recovery_bounds` currently has an inspector reference). Sequence steps need an ordered list editor with insert, reorder and delete that keeps device references valid.

### Package EP-4 — Retire the inert source snapshot (`campaign_mechanics`)
**Gap.** Every imported level also carries `campaign_mechanics`: an *inert* copy of the Python source modules (`puzzle.py` or `level_*.py`, `environment.py`, `light_beams.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py`, `predator_prey.py`, `surface.py`, with hashes). Its own notice states that it is not executed and not editable; it only keeps authored behaviour from disappearing silently, and it makes each saved file large.
1. After EP-1…EP-3, build a per-level coverage table (source behaviour → typed section) and add a validator warning for any level whose behaviour is still represented only by the snapshot.
2. Stop embedding shared-module source (`environment.py`, `light_beams.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py`, `predator_prey.py`, `surface.py`) in every document; keep, at most, the level-module hash and campaign level number for provenance.
3. Keep the loader tolerant of old files that contain the snapshot (read, preserve on save, never execute).
Done when importing any campaign level produces a document with no source text, and nothing a level does is unrepresented.

### Package EP-5 — Campaign-specific optical and ordered-completion effects
**Gap (from the brief).** Some campaign puzzles use ordered completion sequences and optical side effects that the generic device/dependency model and the generic `light_network` cannot express (Level 12 deflector steps and Level 15 aligned-beam states are carried by EP-1 data today). Define the missing primitives rather than adding level-specific code: a per-device ordered-state machine (state list, transitions, per-transition requirements and effects, recovery/reset rule) and light-network element effects triggered by device states (enable/disable source, swap mirror normal, gate receiver). Preserve each level's source prerequisites, transitions and recovery behaviour; do not flatten them into decorative devices.

### Package EP-6 — Active JavaScript run-state import adapters
Extend the strict partial importer (`javascript_live_import.py`, contract in `ports/pygame/AGENTS.md`) with validated adapters for: progressed puzzle state (translate by authored device/object id, reject unknown ids), campaign encounter state (explicit per-entity adapters into `WalkerSystem`/`BossSystem` snapshots), Echo/Convergence guardian and RNG state (dedicated adapter into `EchoEncounter`), and the co-op partner (restore both actors or fail). Any unsupported or ambiguous snapshot must keep failing safely to the profile/progression-only fallback without touching existing resume data.

### Package EP-7 — Standalone-editor quality-of-life still missing
Items that the requirement baseline lists but the code does not yet provide as first-class features: none are known from this review beyond EP-1…EP-6. Any new gap found while implementing them is added here with its evidence, not to the brief.

## Where editor documents live
All level-editor material is inside `ports/pygame/` (the editor exists only in the port): user guide `ports/pygame/LEVEL_EDITOR.md`, requirements brief `ports/pygame/LEVEL_EDITOR_AGENT_BRIEF.md`, per-agent change log and handoffs in `ports/pygame/orca_game/editor/handoffs/` (append new editor handoffs there, not to `project/architecture/handoffs/`).
