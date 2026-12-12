# Pygame Level Editor — Implementation Handoff

- Current branch: `feature/pygame-level-editor-custom-runtime`.
- Merged predecessors: [PR #274](https://github.com/arminkazim7/orcagame/pull/274), [PR #275](https://github.com/arminkazim7/orcagame/pull/275), [PR #278](https://github.com/arminkazim7/orcagame/pull/278), and [PR #279](https://github.com/arminkazim7/orcagame/pull/279).
- Scope: continuation of the Pygame-only editor feature in `ports/pygame/LEVEL_EDITOR_AGENT_BRIEF.md`. Runtime/editor changes remain inside `ports/pygame/`; this handoff is the only required repository-level document.

## Implemented

- Version 1 JSON parsing/serialization, structural validation, gameplay warnings, bidirectional `CampaignLevel` conversion, atomic saves and backups in `orca_game.custom_level`.
- Explicit custom enemy placement on reserved world number `0`; one enemy per authored spawn point with exact type and coordinates. Existing campaign spawn points retain `enemy_type=None` and the original random/difficulty spawn path.
- Generic custom objectives: `reach_exit`, `collect_all_badges`, `collect_n`, `defeat_boss`, `defeat_all_enemies`. Boss arena validation checks the actual selected `BOSS_DEFINITIONS[id].width`.
- Custom `Game` construction and objective status text. Defeat-all-enemies progress updates as enemies are removed. Boss spawning uses the existing arena trigger and the exit remains locked until the guardian is defeated.
- Custom runtime launch via `py main.py --level path.orcalevel.json`. Custom mode does not load or write the campaign save store (avoiding legacy-save migration writes), skips campaign `Presentation.observe`, resume loading/writes/clears, save import/export and campaign victory/menu routing. F1–F21 campaign jumps are disabled during a custom run.
- Editor entry points: `py -m orca_game.editor`, `py main.py --editor`, and optional level-file argument. F5/Shift+F5 runs the real `Game`/`Renderer` in the editor window and returns without replacing the editor document, camera or undo stack.
- Editor includes original enemy/boss sprite previews with procedural fallback, searchable palette, interactive properties inspector, multi-selection, box/marquee selection, resize and platform rotation handles, drag-to-size platform/hazard placement, align/distribute commands, clickable mini-map, authored-level import, file list, undo/redo, validation feedback, periodic recovery autosave and recovery prompt.
- Additional polish in this branch: dirty Save/Discard/Cancel prompt for Ctrl+N, minimum 960×540 editor window size, keyboard Ctrl+Arrow resize and R/Shift+R platform rotation, patrol/boss/jump guide overlays, toggleable mini-map, visible/selectable boss marker, and custom-mode event isolation after victory.
- Examples: tutorial reef, guardian arena, and 15-enemy showcase. Tests cover JSON conversion, custom objectives, boss gate, campaign-save default immutability, example schemas, palette icons, exact enemy placements, deterministic campaign spawn replays, inspector editing, selection/transform commands and custom level-zero system isolation.

## Compatibility and audit

- No JavaScript port, root/shared implementation, authored campaign level function, Echo/Convergence definition, enemy AI or boss definition was changed.
- A source scan of `game.py` checked explicit `level_number ==`, `world.number ==`, and `world.number in (...)` branches in construction and simulation methods. Custom sentinel `0` does not match the authored branches for levels 1–21, level 18 pressure depth, level 19 shade systems, level 14 floes, or authored puzzle updates; it falls through to the generic puzzle update. This was a targeted source audit, not a proof of every indirect level-number dependency.
- Custom app mode is not connected to the atlas or campaign stores. It can still mutate transient in-memory game state. Save isolation currently has a unit test for unchanged default save data; a full instrumented app-store test remains outstanding.

## Verification

- Tests and compile checks have **not yet been run in this execution environment**. No passing result is claimed. GitHub Actions should be checked after this PR is opened.
- Manual Windows/macOS/Linux play-test, actual editor play-test round-trip, SVG fallback, resize behaviour, screen-reader output and keyboard-only acceptance remain unverified.

## Remaining against the full brief

- Drag-to-size placement for start/exit and custom-shaped hazards, mouse rotation handles for non-platform objects, context menus and richer transform constraints.
- Palette category tabs, full per-element icon semantics/tooltips and complete numeric/dropdown/colour/objective/boss properties inspector.
- File rename/delete, dirty prompts on open/exit, named per-document autosave/recovery history and preview thumbnails.
- Validation-click navigation, one-click boss-arena quick-fix, UI scaling and full keyboard menu navigation/focus-ring/screen-reader acceptance.
- Golden before/after enemy-spawn snapshots for all 21 authored levels, comprehensive level-number branch audit, instrumented save-store isolation test and manual acceptance.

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
