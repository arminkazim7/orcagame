# AGENTS.md — Pygame level editor (`orca_game/editor/`, port-only)

The editor and the custom-level runtime have **no JavaScript counterpart**; the `src/` AGENTS files do not apply. Port-wide rules are in `ports/pygame/AGENTS.md`. User controls and the file reference are in `LEVEL_EDITOR.md`; the original requirement baseline (B1–B14), defect log (D-xx) and open work (RW-x) are in `LEVEL_EDITOR_AGENT_BRIEF.md`. This file holds the requirements an agent must keep true when touching the editor, and the code layout.

## Requirements
1. **Never modify authored content.** The 21 campaign levels, Echo/Convergence stages, boss definitions and enemy AI are read-only inputs; `from_campaign_level` imports them as starting points and must not change them. Custom levels run as internal level number `0`.
2. **No new dependencies** beyond `pygame-ce` (and CairoSVG for sprites). No native file dialogs (absent under Pygbag): the editor has its own file browser. It must not crash when the SVG rasteriser or audio is missing.
3. **Keyboard-complete.** All core actions (create, select, cycle with Tab/Shift+Tab, nudge, resize, edit properties, save, play-test) work without a mouse. Tab cycling must reach every object class, including puzzle devices, mechanic fields, moving platforms, nested predator/prey and light objects.
4. **File format `orca-level` v1** (`custom_level.FORMAT`/`VERSION`), UTF-8 JSON, extension `.orcalevel.json`, at most 16 MiB. Width 1600–20000, height 540–2000. A schema change needs a `VERSION` bump plus a migration test.
   - Core keys: `format, version, name, author, description, realm, width, height, start, exit, background, theme, objective, boss, platforms, hazards, decorations, enemies, collectibles`.
   - Mechanic sections: `puzzle_devices, movable_objects, movable_fields, ecosystem_fields, current_zones, echo_surfaces, gravity_fields, moving_platforms, kelp_fields, predator_prey, light_network, breath_profile, pressure_profile` (plus `surface_profile`, which carries its own `schema_version: 1`; unknown explicit versions are rejected).
   - Objective types: `reach_exit, collect_all_badges, collect_n, defeat_boss, defeat_all_enemies, complete_devices, sequence_devices, complete_sequence`.
   - Vocabulary: 15 enemy types, 7 boss ids, 4 power-ups, collectible kinds `powerup|life|checkpoint|badge`, hazard kinds `spikes|vent`.
5. **Round-trip safety.** Unknown top-level keys and unknown kinds are preserved on load/save (unknown kinds show a validation warning, never a crash). Objects are referenced by id (platforms by id, not index); deleting or moving a referenced object keeps references valid or detaches them with a warning. A bad file yields a readable error list, never a traceback.
6. **Atomic saves.** `save_level` writes a temp file and renames it, keeping one `.bak` of the previous file. `*.autosave.json` files are never committed.
7. **Undo/redo** is bounded snapshot history of 250 steps (`commands.py`).
8. **Validation** (`custom_level.validate_level`, shown live in the validation panel, entries jump to their object): errors, plus warnings such as outside-world, near start/exit, density, same-height platform gaps (`platform_gap_seconds`, default 1.68 s of swimming at baseline speed) and checkpoints more than 80 px from support; dependency-cycle and reference checks.
9. **Runtime.** `to_campaign_level(doc)` + `custom_puzzle.py` run a custom level through `Game(custom_level=…, custom_objective=…)` with exactly one enemy per placed spawn (no random extras) and a data-driven objective. Light networks, breath/pressure, currents, echo surfaces, gravity, kelp, moving platforms, ecosystem fields and predator/prey reuse the shared runtime systems instead of duplicating them.
10. **Docs truthfulness.** Update `LEVEL_EDITOR_AGENT_BRIEF.md` Part A/C4 in the same change as behaviour, and state what was run and what was not.

## Code layout
- `model.py` — versioned document factory, stable object ids, selection state.
- `commands.py` — undo/redo history.
- `geometry.py` — coordinate transforms, snapping, hit-testing, object bounds and resize handles. Centre-authored objects (movable objects, moving platforms, ecosystem/magnetic/gravity fields) use centre-aware drag, nudge and resize. Light-network bounds and hit radii (7 px source, 20 px or authored for mirrors/receivers) come from here only.
- `validation_panel.py`, `widgets.py` — deterministic, display-independent validation and layout helpers.
- `shared.py` — the dependency/constant boundary imported by the shell and mixins; it never initialises a display.
- `rendering.py` (canvas, world, help, thumbnails, error screen), `inspector.py` (property editing, layers, `predator_prey_inspector.py` for the ecosystem block), `dialogs.py` (text entry, campaign import, modals), `menus.py` (menu/context actions, UI-scale settings), `editing.py` (file workflows, placement, reference-safe deletion, play-test), `icons.py`.
- `app.py` — the compact `Editor` composition root and event-loop shell; mixins import from `shared.py`, never from `app.py`. `Editor(path, create_window=False)` builds the model without a display. Keep `app.py` under 1,000 lines.
- Entry points: `python main.py --editor [file]`, `python -m orca_game.editor`; in the game, Custom Levels (key `U`) and `python main.py --level file`.

## Tests
`tests/test_custom_level*.py`, `test_custom_environment.py`, `test_level_document_io.py`, `test_editor_architecture.py`, `test_editor_references.py`, `test_editor_design_errors.py`, `test_editor_predator_prey_inspector.py`, `test_editor_school_companion_inspector.py`, `test_editor_space_pan.py`, `test_editor_smoke.py`, `test_editor_accessibility.py`, `test_editor_acceptance.py` (four window sizes 960×540–2560×1440, UI-scale bounds, sprite-preview failures), `test_editor_fuzz.py` (8 fixed seeds × 30 generated events through the real `Editor`, exceptions not swallowed), `test_import_all_levels_playable.py` (every authored level imports and runs in the custom runtime), `test_wp7_engine_hardening.py`. None of these could be run in the authoring sandbox (no pygame-ce); no current result is recorded.
