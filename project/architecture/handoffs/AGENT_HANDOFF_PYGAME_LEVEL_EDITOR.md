# Pygame Level Editor — Implementation Handoff

- Current branch: `feature/pygame-level-editor-polish`.
- Predecessors: [PR #274](https://github.com/arminkazim7/orcagame/pull/274) and [PR #275](https://github.com/arminkazim7/orcagame/pull/275), both merged to `main`.
- Scope: continuation of the Pygame-only editor feature in `ports/pygame/LEVEL_EDITOR_AGENT_BRIEF.md`. Runtime/editor changes remain inside `ports/pygame/`; this handoff is the only required repository-level document.

## Implemented

- Version 1 JSON parsing/serialization, structural validation, gameplay warnings, bidirectional `CampaignLevel` conversion, atomic saves and backups in `orca_game/custom_level.py`.
- Explicit custom enemy placement on reserved world number `0`; one enemy per authored spawn point with exact type and coordinates. Existing campaign spawn points retain `enemy_type=None` and the original random/difficulty spawn path.
- Generic custom objectives: `reach_exit`, `collect_all_badges`, `collect_n`, `defeat_boss`, `defeat_all_enemies`. Boss arena validation checks the actual selected `BOSS_DEFINITIONS[id].width`.
- Custom `Game` construction and status text. The generic custom puzzle implements the interface consumed by `Game`; boss spawning uses the existing arena trigger and the exit remains locked until the guardian is defeated.
- Custom runtime launch via `py main.py --level path.orcalevel.json`. App custom mode skips campaign `Presentation.observe`, campaign progression writes, resume writes/clears, save import/export, and F1–F21 campaign jumps.
- Editor entry points: `py -m orca_game.editor`, `py main.py --editor`, and optional level-file argument. F5/Shift+F5 runs the real `Game`/`Renderer` in the editor window and returns without replacing the editor document, camera or undo stack.
- Editor functionality includes scrollable canvas, palette icons, palette text filter (/), object placement/movement, box selection, Shift-click multi-selection, keyboard nudge/resize/rotate, copy/cut/paste/duplicate/delete, basic property and level-property dialogs, undo/redo, grid/snap/zoom, palette text filter, validation panel, help overlay, patrol/boss/jump guides, mini-map, authored-level import, file list, and recovery autosave prompt.
- Examples: tutorial reef, guardian arena, and 15-enemy showcase. Tests cover JSON conversion, custom objectives, boss gate, campaign-save default immutability, all bundled example schemas, procedural palette icons, exact 15-enemy spawn placement, deterministic campaign spawn replays, keyboard editor selection/resize/rotate commands, and custom level-zero system isolation.

## Compatibility and audit

- No JavaScript port, root/shared implementation, authored campaign level function, Echo/Convergence definition, enemy AI or boss definition was changed.
- A source scan of `game.py` checked explicit `level_number ==`, `world.number ==`, and `world.number in (...)` branches in construction and simulation methods. Custom sentinel `0` does not match the authored branches for levels 1–21, level 18 pressure depth, level 19 shade systems, level 14 floes, or authored puzzle updates; it falls through to the generic puzzle update. This was a targeted source audit, not a proof of every indirect level-number dependency in the full codebase.
- Custom app mode does not load or write the campaign save store (avoiding legacy-save migration writes), skips campaign resume loading/writes, and is not connected to the atlas. It can still mutate transient in-memory game state. Save isolation currently has a unit test for unchanged default save data; a full instrumented app-store test remains outstanding.

## Verification

- Tests and compile checks have **not yet been run in this execution environment**. No passing result is claimed. GitHub Actions should be checked after the polish PR is opened.
- Manual Windows/macOS/Linux play-test, actual editor play-test round-trip, SVG fallback, resize behaviour, screen-reader output and keyboard-only acceptance remain unverified.

## Remaining against the full brief

- Full rectangle drag placement for platforms/hazards/start/exit, resize/rotate mouse handles, context menus, alignment/distribution and richer transform constraints.
- Real enemy/boss sprite frame previews and category tabs; richer tooltip and palette organization.
- Full properties inspector with dropdowns, colour picker, objective count/target editing, boss configuration and multi-field validation.
- File rename/delete, dirty Save/Discard/Cancel prompts, named per-document autosaves/recovery history and preview thumbnails.
- More overlays (viewport placement controls, validation-click navigation, boss arena quick-fix) and UI scaling/minimum-window handling.
- Golden before/after enemy-spawn snapshots for all 21 authored levels, comprehensive level-number branch audit, instrumented save-store isolation test, and manual acceptance.

Future work out of v1: currents, water volumes, pressure domes, surface/breath zones, light beams, movable objects, ice floes, puzzle devices/sequences, bespoke per-level boss rules, Echo/Convergence stages, co-op-specific placement, multi-level packs and web-build sharing.

## Local verification

From `ports/pygame/`:

```sh
py -m pip install -e ".[test]"
py -m compileall -q orca_game
py -m pytest
py -m orca_game.editor
py main.py --level examples/guardian_arena.orcalevel.json
```
