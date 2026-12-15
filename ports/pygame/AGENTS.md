# AGENTS.md — Python/Pygame port

Scope: everything under `ports/pygame/`. The root `AGENTS.md` rules still apply (code wins over docs, never claim an unrun test passed, small commits). The JavaScript game in `src/` is the **behavioural reference**: its requirements live in `src/AGENTS.md` and `src/<module>/AGENTS.md`. This file records, per JS module, where the port implements it, what differs, and what is port-only. It is the single agent file for the port; the level editor has its own module file, `orca_game/editor/AGENTS.md`, and the bonus package keeps `orca_game/bonus/AGENTS.md`.

Last reviewed against code at `main` after PR #188 (2026-12-15). Re-verify before relying on any row: the port moves faster than its docs.

## Rules for port work
1. **Parity target.** When the port and `src/` disagree, `src/` is right unless this file lists the difference as deliberate. Change JS and port together, or record the gap in the gap table below.
2. **Vocabulary.** World = themed region (seven regular worlds, plus World 8 = Echo 1–7 and The Convergence). Level = one playable course. Campaign level numbers 1–21 are never world numbers. Custom levels use internal level number `0`; never add a `level_number ==` branch a custom run can reach without recording it in `tests/test_wp7_engine_hardening.py`.
3. **Data.** Stable source IDs, authored coordinates in world space, mutable puzzle state per active level, never mutate catalogue data. Simplifications must be documented here, never described as parity.
4. **Simulation.** Fixed 1/60 s steps (`SIMULATION_STEP`), frame deltas clamped (`MAX_PHYSICS_STEP` 1/30 s), deterministic update order independent of rendering. Input goes through `InputState` (`controls.py`); event handlers translate keys, they do not implement rules.
5. **Assets.** SVG sheets are copied unchanged from `src/assets/` to `ports/pygame/assets/`; frames are rasterised once and cached; a missing sheet shows an explicit asset error, never a substitute placeholder.
6. **Tests.** Every new behaviour gets a deterministic headless test, including blocked paths. Headless runs use `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy`. `tests/conftest.py` imports pygame, so without pygame-ce only modules that do not import it can be tested, with `--noconftest`.
7. **Docs.** Update this file, `MIGRATION_STATUS.md` and the README status table in the same change that alters behaviour. Report exact commands and results; acceptance has three separate gates (automated tests, desktop play, Pygbag/browser) and passing one never implies another.

## Commands (from `ports/pygame/`)
- Install: `python -m pip install -e ".[test,web]"` (`pygame-ce>=2.5.8`, `CairoSVG>=2.7.1`, Python ≥ 3.10).
- Check: `python -m compileall -q main.py orca_game tests` then `python -m pytest`.
- Run: `python main.py` (`--level path.orcalevel.json` plays a custom level; `--editor [path]` opens the editor). Browser: `python -m pygbag .`
- Developer shortcuts: F1–F21 start campaign levels 1–21; Ctrl+B/N/M/G/H/J/K start Echo 1–7.
- CI workflows in `.github/workflows/`: `python-port.yml`, `pygame-port.yml`, `bonus-port.yml`, `editor-acceptance.yml`. No run result is recorded here.

## Module map and parity status
Left column is the JS module; the requirements are in its `AGENTS.md`.

| JS module | Port implementation | Status and known differences |
|---|---|---|
| `main.js`, `game-state.js`, `game-config.js` | `main.py`, `app.py`, `game.py`, `config.py` | Canvas 960×540, 60 fps, camera lead 0.36, level-start invulnerability 0.9 s match. Authored campaign levels are 4,800 px wide in both runtimes (JS `AUTHORED_SEGMENT_WIDTH`; the 24000 `worldWidth` is only the fallback for non-puzzle layouts). Starting lives are 3 (`Game.lives`), capped at 99. Difficulty is `easy`/`hard` only, as in the JS records. |
| `engine/` | `physics.py`, `camera.py`, `config.py` | Only the fixed-step idea is shared; the JS generic engine is unused by the game and has no port. |
| `input/` | `controls.py`, `display_scale.py` | Both divers have independent keyboard/touch bindings. **Port-only:** per-action key remapping and separately calibrated touch layouts for each co-op player. |
| `player/` | `models.py`, `physics.py`, `sprites.py`, `sprite_manifest.py`, `svg_spritesheet.py` | Orca, Raccoon, Octopus and Fox sheets copied unchanged; keys 1–4 select. Source swim acceleration, drag, current bonus and facing are ported. Power-ups sea-berry, golden-krill, bubble-shell and double-shot exist (`Game._apply_power_up`). |
| `progression/` | `game.py`, `save_data.py`, `presentation.py`, `journal.py` | Lives, score, checkpoints, badges and Echo unlock (all 21 badges, `Presentation.bonus_unlocked`) exist. **Gap:** no extra life every 10,000 points (JS `ScoreManager`/`scoreLifeThreshold`); the port only grants lives from life pickups. **Gap:** no Orcalord unlock; `orcalord-arena` in `world.py` is only a platform id. Journal has 22 stable creature/guardian IDs. |
| `save/` | `save_data.py`, `save_transfer.py`, `resume_data.py`, `import_transaction.py`, `javascript_live_import.py` | Port progress is `SAVE_VERSION` 10 (the README/migration docs that still say version 8 are stale). Imports JS SaveManager v1–v3 profile/progression; migrates older port formats; portable JSON (`PORTABLE_FORMAT_VERSION` 1, Ctrl+I/E); resume snapshots (`RESUME_VERSION` 1). JS `gameplayState` import is a strict subset: solo, pristine puzzle, no live enemies/projectiles/bosses, no breath/pressure/shade state. |
| `ui/` | `presentation.py`, `hud.py`, `renderer.py`, `world_map.py`, `level_introductions.py`, `journal.py`, `narration.py` | Title/atlas/map, introductions, icon HUD, Journal and Badge Collection exist. Palettes, cosmetics, swim trails and victory celebrations exist in both runtimes. **Port-only:** screen-reader narration and Braille output (native backends, system speech, browser Web Speech), Custom Levels catalog (key `U`). |
| `enemies/` | `enemies.py`, `bosses.py`, `enemy_sprites.py`, `boss_sprites.py`, `bonus/bosses.py`, `bonus_runtime.py` | 15 regular enemy types and 7 campaign guardians use source stats and patterns; Echo guardians run the seven fight rules (tide-cycle, echo-recall, void-veil, thorn-regrowth, mirror-ward, pressure-wake, rune-sequence) and the Convergence has its seven-motif cycle. Guardian resume snapshots are validated and bounded. |
| `worlds/` | `world.py`, `puzzle.py`, `level_five.py` … `level_twenty_one.py`, `light_beams.py`, `environment.py`, `movable_objects.py`, `moving_platforms.py`, `ecosystem_fields.py`, `predator_prey.py`, `predator_prey_runtime.py`, `school_runtime.py`, `tide_trials.py`, `sonar_radar.py`, `bonus/` | Levels 1–21, Echo 1–7 and The Convergence are playable (Level 18 included). Puzzles are per-level Python modules plus shared primitives; JS is data-driven, so a JS puzzle change needs a matching port change by hand. Ecosystem fields and predator/prey follow the JS contracts but are marked partial in `MIGRATION_STATUS.md` (F-06); Sound Radar and captions are ported (F-03). Daily Tide Trials are ported. |
| `audio/` | `audio.py` | Synthesised tracks for the seven realms, Echo stages, guardians and the Convergence, plus SFX, independent persisted music/effects settings. |
| `assets/` | `ports/pygame/assets/` | Copies of the JS sheets; boss and enemy sheet loaders are shared and cached. |

## Port-only features (no JS counterpart; JS AGENTS files do not apply)
- **Level editor and custom levels:** see `orca_game/editor/AGENTS.md`. Runtime pieces: `custom_level.py` (versioned `orca-level` v1 format, validation, atomic IO), `custom_level_catalog.py`, `custom_puzzle.py` (data-driven objectives), `examples/*.orcalevel.json` (six files).
- **The Surface (F-05):** `surface.py` waterline/air regions with ice openings and ballistic breach, used by Levels 13–15; `waterline` does not exist anywhere in `src/`, so parity is not defined.
- **Narration/Braille**, key remapping and touch layout calibration (above).

## Known gaps (verified in code)
1. No score-based extra life (10,000-point rule) — JS `src/progression/AGENTS.md`.
2. No Orcalord unlock or banner (JS `orcalordUnlocked`).
3. Level 2's flee-light lamp, creature-plate and coral-baffle shadow exist in the port, but the README lists their live acceptance as open, and JS Level 2 recently changed (baffle platform, flee-light field); re-check the two against each other before claiming parity.
4. Active-run import from JS saves is partial (see save row).
5. F-06 ecosystem puzzles are partial; the README `F-06` list is the authoritative to-do.
6. Acceptance gates are open: full-level playthroughs, guardian visual acceptance, desktop input/audio, Pygbag runtime and a full source-vs-port review (`MIGRATION_STATUS.md`).

## Verification record
- pygame-ce is not installed in the authoring sandbox, so the full suite (1,020 `def test_` functions in `tests/`) has not been run in this review. The last recorded full run (814 tests) predates the editor and is historical, not a baseline.
- Run on 2026-12-15 with `pytest --noconftest` (pygame-free modules only): `test_save_data`, `test_ecosystem_fields`, `test_predator_prey`, `test_javascript_live_import`, `test_resume_data`, `test_import_transaction`, `test_tide_trials` → **187 passed**; `test_surface` 22, `test_light_beams` 5, `test_school_runtime` 5 → all passed. `test_custom_level*`, `test_custom_environment` and `test_editor_architecture` need pygame at collection and did not run.

## Documents kept alongside
`README.md` (status table, player pointers), `MIGRATION_STATUS.md` (implemented/not-yet-ported checklist), `PORTING_GUIDE.md` (level-port workflow), `JAVASCRIPT_LIVE_SAVE_IMPORT.md`, `ENCOUNTER_VISUAL_ACCEPTANCE.md`, `LEVEL_EDITOR.md` (user/control reference) and `LEVEL_EDITOR_AGENT_BRIEF.md` (editor requirement baseline and defect log). If any of these contradicts this file or the code, fix the document.
