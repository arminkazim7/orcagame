# AGENTS.md — Python/Pygame port

Scope: everything under `ports/pygame/`. The root `AGENTS.md` rules still apply (code wins over docs, never claim an unrun test passed, small commits). The JavaScript game in `src/` is the **behavioural reference**: its requirements live in `src/AGENTS.md` and `src/<module>/AGENTS.md`. This file records, per JS module, where the port implements it, what differs, and what is port-only. It is the single agent file for the port; the bonus package keeps `orca_game/bonus/AGENTS.md`.

Reviewed against `main` at `1ae3fe57` (2026-12-16); remaining implementation work re-reviewed against `d1b00ed0` with a full local test run (see *Remaining implementation work*): version constants, the Level 2 platform and the gap list were checked in code. The module map is not a substitute for feature-by-feature source review; keep automated-test, desktop and browser acceptance as separate gates.

## Rules for port work
1. **Parity target.** When the port and `src/` disagree, `src/` is right unless this file lists the difference as deliberate. Change JS and port together, or record the gap in the gap table below.
2. **Vocabulary.** World = themed region (seven regular worlds, plus World 8 = Echo 1–7 and The Convergence). Level = one playable course. Campaign level numbers 1–21 are never world numbers.
3. **Data, simulation and assets.** Follow the *Data and identity*, *Simulation and gameplay parity* and *Asset and animation* sections below; they are the only statement of those rules.
4. **Tests.** Every new behaviour gets a deterministic headless test, including blocked paths. Headless runs use `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy`. `tests/conftest.py` imports pygame, so without pygame-ce only modules that do not import it can be tested, with `--noconftest`.
5. **Docs.** Update this file, the migration checklist below and the README status table in the same change that alters behaviour. Report exact commands and results; acceptance has three separate gates (automated tests, desktop play, Pygbag/browser) and passing one never implies another.

## Commands (from `ports/pygame/`)
- Install: `python -m pip install -e ".[test,web]"` (`pygame-ce>=2.5.8`, `CairoSVG>=2.7.1`, Python ≥ 3.10).
- Check: `python -m compileall -q main.py orca_game tests` then `python -m pytest`.
- Run: `python main.py`. Browser: `python -m pygbag .`
- Developer shortcuts: F1–F21 start campaign levels 1–21; Ctrl+B/N/M/G/H/J/K start Echo 1–7.
- CI workflows in `.github/workflows/`: `python-port.yml`, `pygame-port.yml`, `bonus-port.yml`. No run result is recorded here.

## Module map and parity status
Left column is the JS module; the requirements are in its `AGENTS.md`.

| JS module | Port implementation | Status and known differences |
|---|---|---|
| `main.js`, `game-state.js`, `game-config.js` | `main.py`, `app.py`, `game.py`, `config.py` | Canvas 960×540, 60 fps, camera lead 0.36, level-start invulnerability 0.9 s match. Authored campaign levels are 4,800 px wide in both runtimes (JS `AUTHORED_SEGMENT_WIDTH`; the 24000 `worldWidth` is only the fallback for non-puzzle layouts). Starting lives are 3 (`Game.lives`), capped at 99. Difficulty is `easy`/`hard` only, as in the JS records. |
| `engine/` | `physics.py`, `camera.py`, `config.py` | Only the fixed-step idea is shared; the JS generic engine is unused by the game and has no port. |
| `input/` | `controls.py`, `display_scale.py` | Both divers have independent keyboard/touch bindings. **Port-only:** per-action key remapping and separately calibrated touch layouts for each co-op player. |
| `player/` | `models.py`, `physics.py`, `sprites.py`, `sprite_manifest.py`, `svg_spritesheet.py` | Orca, Raccoon, Octopus and Fox sheets copied unchanged; keys 1–4 select. Source swim acceleration, drag, current bonus and facing are ported. Power-ups sea-berry, golden-krill, bubble-shell and double-shot exist (`Game._apply_power_up`). |
| `progression/` | `game.py`, `save_data.py`, `presentation.py`, `journal.py` | Lives, score, checkpoints, badges, Echo unlock and Orcalord unlock exist. Orcalord permanently unlocks after hard clears of all 21 campaign levels; hard-clear IDs and the unlock flag persist in progress saves. Journal and atlas expose unlock state. Journal has 22 stable creature/guardian IDs. |
| `save/` | `save_data.py`, `save_transfer.py`, `resume_data.py`, `import_transaction.py`, `javascript_live_import.py` | Port progress is `SAVE_VERSION` 11; portable JSON (`PORTABLE_FORMAT_VERSION` 1, Ctrl+I/E); resume snapshots (`RESUME_VERSION` 1). EP-6 maps JS SaveManager v1–v3 primary-player snapshots, supported puzzle progress by authored ID, regular enemy and campaign guardian entities, projectiles, and Echo/Convergence guardians into existing validated resume DTOs. Co-op follows the JS restore contract: `playerCount` recreates Player 2 and realigns them beside Player 1 because the standard JS save omits Player 2; an optional explicit partner snapshot is also mapped. All currently authored companion actors (Levels 10–12) are mapped with position/mode/task/owner state; Level 2 and Level 11 school anchor/lure state, Level 13 breath timers, Level 18 pressure-depth state, Level 19 Norn's Shade recordings, Level 17 `smoker-pulse` phase state, Echo 3 `void-tide` and Echo 6 `deep-pressure-pulse` phase cursors are also translated into validated Pygame resume DTOs. Current JavaScript puzzle data does not author per-school member rosters, so member/scatter import is not an active authored-save gap. Other authored school anchors, unmatched Echo-stage phase IDs, predator/prey state outside its Level 2 adapter, legacy hostile projectiles without a source identity remain ambiguous when both a guardian and a firing enemy are active; new JavaScript snapshots preserve the firing enemy/guardian ID and route each projectile to its matching Pygame runtime. Unmatched IDs still fall back without replacing existing resume data. JS RNG state is not saved; imported encounters use a deterministic snapshot-derived Pygame RNG seed. |
| `ui/` | `presentation.py`, `hud.py`, `renderer.py`, `world_map.py`, `level_introductions.py`, `journal.py`, `narration.py` | Title/atlas/map, introductions, icon HUD, Journal and Badge Collection exist. Palettes, cosmetics, swim trails and victory celebrations exist in both runtimes. **Port-only:** screen-reader narration and Braille output (native backends, system speech, browser Web Speech),. |
| `enemies/` | `enemies.py`, `bosses.py`, `enemy_sprites.py`, `boss_sprites.py`, `bonus/bosses.py`, `bonus_runtime.py` | 15 regular enemy types and 7 campaign guardians use source stats and patterns; Echo guardians run the seven fight rules (tide-cycle, echo-recall, void-veil, thorn-regrowth, mirror-ward, pressure-wake, rune-sequence) and the Convergence has its seven-motif cycle. Guardian resume snapshots are validated and bounded. |
| `worlds/` | `world.py`, `puzzle.py`, `level_five.py` … `level_twenty_one.py`, `light_beams.py`, `environment.py`, `movable_objects.py`, `moving_platforms.py`, `ecosystem_fields.py`, `predator_prey.py`, `predator_prey_runtime.py`, `school_runtime.py`, `tide_trials.py`, `sonar_radar.py`, `bonus/` | Levels 1–21, Echo 1–7 and The Convergence are playable (Level 18 included). Puzzles are per-level Python modules plus shared primitives; each JS puzzle change still needs a matching hand-edited port change, with PP-5 drift checks for device IDs, required states, named sequences and selected sonar ranges. Ecosystem fields and predator/prey follow the JS contracts but are marked partial in the migration checklist below (F-06); Sound Radar and captions are ported (F-03). Daily Tide Trials are ported. The Surface is an intentional Pygame-only Arctic traversal extension (F-05; contract below), not a parity gap. |
| `audio/` | `audio.py` | Synthesised tracks for the seven realms, Echo stages, guardians and the Convergence, plus SFX, independent persisted music/effects settings. |
| `assets/` | `ports/pygame/assets/` | Copies of the JS sheets; boss and enemy sheet loaders are shared and cached. |

## Port-only features (no JS counterpart; JS AGENTS files do not apply)
- **The Surface (F-05) — canonical contract.** This is an intentional Pygame-only Arctic traversal extension; the JavaScript source defines under-ice breath zones but no surface crossing, breach, re-entry or spyhop behavior, and no source parity is expected. `CampaignLevel.surface_profile` opts a level into the feature; authored custom-level documents serialize this profile with `schema_version: 1`. Arctic campaign Levels 13–15 use a waterline at Y=70 and five openings aligned to the existing under-ice breath pockets; non-Arctic levels and Tide Trials do not opt in. Solid ice blocks upward crossings outside openings. Crossing upward through an opening requires the profile minimum vertical speed and starts a bounded ballistic arc with air gravity, surface drag and maximum airtime; return to the water is allowed only through an authored opening, while solid ice blocks other re-entry. Low-speed held-up contact at an opening supports spyhop, with camera look-ahead while breaching or spyhopping. Breath/grace/damage timers and surface airborne/spyhop state are per diver; resume snapshots validate and restore bounded state for one or two divers, and recovery resets the affected diver. The authored profile validates finite tuning, positive opening dimensions and a maximum of 16 openings. This feature is not imported from JavaScript active-run saves.
- **Narration/Braille**, key remapping and touch layout calibration (above).

## Known gaps (verified in code)
These were confirmed against the code on 2026-12-15; the longer, older *Not yet ported* checklist further down complements them.
1. Level 2: the flee-light lamp, glowfish school fields and the `garden-flee-light-baffle` platform (3350, 330, 20×26, non-one-way) match the JS data (`puzzle-data.js`, `level-data.js`); only live acceptance of the route is open.
2. JS active-run import remains intentionally partial where the source save omits equivalent state: the standard format does not serialize the co-op partner or JavaScript RNG state. Remaining source-backed adapter gaps include school anchors outside Levels 2 and 11, predator/prey snapshots outside Level 2 and legacy hostile projectile snapshots without firing-entity identity (see save row). Current authored school definitions do not include serialized member rosters. Package PP-3.
3. F-06 ecosystem puzzles are partial; package PP-4 under *Remaining implementation work* is the to-do.
4. Acceptance gates are open: full-level playthroughs, guardian visual acceptance, desktop input/audio, Pygbag runtime and a full source-vs-port review (migration checklist below).

## Verification record
- 2026-12-16: PP-1 score milestones implemented on `feat/pygame-score-extra-life`; focused boundary, cap, validation and resume regressions added. Execution is pending the PP-0 green-suite gate.
- 2026-12-16: full suite run locally on `d1b00ed0` with pygame-ce 2.5.8 and SDL dummy drivers: **1,518 tests, 15 failing** (listed in package PP-0), matching the uploaded report for `cc265425`.
- Run on 2026-12-15 with `pytest --noconftest` (pygame-free modules only): `test_save_data`, `test_ecosystem_fields`, `test_predator_prey`, `test_javascript_live_import`, `test_resume_data`, `test_import_transaction`, `test_tide_trials` → **187 passed**; `test_surface` 22, `test_light_beams` 5, `test_school_runtime` 5 → all passed. The pygame-dependent tests did not run.

## Porting workflow for each level
1. **Identify it.** Record campaign number, stable ID, display name, owning world ID/name, guardian (if any), and puzzle/runtime dependencies. Never derive a world index from a shortcut or treat a world as a level.
2. **Trace the source.** Read the matching `AUTHORED_LEVELS` entry, `src/worlds/levels.js`, relevant `puzzle-data.js` records and `WorldSystem` branches. Follow referenced systems such as light beams, breath, pressure, bioluminescence, shades, Tide Trials and companions.
3. **Write a behavior inventory before coding.** Capture world-space coordinates, dimensions, platform types, hazards, enemy spawns, pickups, checkpoints, exit bounds, puzzle IDs/dependencies, timers, current fields, boss arena bounds and completion conditions. Include player-visible hints and failure/recovery behavior.
4. **Port data faithfully.** Preserve stable IDs and authored values. Make explicit conversions only where Python's model differs, and document why. Do not copy a neighboring level and merely rename it.
5. **Implement runtime logic.** Separate immutable layout data from mutable puzzle/game state. Make prerequisites, interactions, timers, collision effects and completion rules explicit. Reuse shared systems where possible; isolate genuinely level-specific rules.
6. **Integrate.** Register data, puzzle/runtime, enemy spawns, guardian (if any), renderer/HUD requirements and completion path. Confirm selection loads the intended level and world, never a fallback.
7. **Add tests.** Cover catalogue metadata/layout, puzzle ordering and rejected interactions, movement/collision, hazards, pickups, checkpoints/recovery, enemy/guardian behavior, exit gating and regressions.
8. **Run checks and inspect.** Run the Python suite, compile check, desktop launch and Pygbag build. Visually compare against the JavaScript game. Record anything not verified as pending.
9. **Update docs.** Update `README.md` and the migration checklist below with exact world/level coverage and remaining differences. Data or sprite presence alone does not mean a level is playable.

## Data and identity rules
- Use stable source IDs for worlds, levels, puzzle devices, enemies, pickups and guardians wherever they exist.
- Keep numeric campaign level separate from world identity. Levels 4, 5 and 6 belong to Sunken Ruins; they are not worlds 4, 5 and 6.
- Store world identity explicitly on each Python `CampaignLevel`. Do not reconstruct it from display-name strings.
- Keep authored coordinates in world space; convert to screen coordinates only in the renderer using the camera.
- Preserve one-way/solid platform distinctions, dimensions, collision bounds and spawn platform references.
- Keep puzzle state mutable and per active level; never mutate shared catalogue data.
- Keep level completion distinct from world completion. A level can complete without its whole world being complete. World completion/unlock rules belong in progression logic and must follow the source design.
- Keep bonus content, empowered Echo encounters and the finale distinct from regular campaign levels unless the source explicitly registers them as regular levels.

## Simulation and gameplay parity rules
- Preserve fixed-step simulation intent. The Python game currently advances gameplay in 1/60-second substeps and clamps unusually large frame deltas.
- Normalize input through `InputState`; event handlers translate keys to actions rather than implementing gameplay rules.
- Keep update ordering deterministic: puzzle/environment state, currents, player physics, enemy updates, projectiles/combat, collectibles/checkpoints and exit/completion checks must not depend on rendering frame rate.
- Use source tuning and coordinate conventions as the starting point. Do not fix one behavior by changing unrelated global physics.
- Handle damage, invulnerability, protection power-ups, lives, checkpoint respawn and last-life recovery consistently.
- Puzzle interactions must validate prerequisites and provide useful feedback. Proximity alone must not bypass item, sonar, beam alignment, companion, pressure or sequence requirements.
- Guardian encounters must preserve source IDs, health/difficulty scaling, attack timing, vulnerability windows, arena constraints, defeat animation and exit gating.
- If Python deliberately simplifies a mechanic (for example, moving a magnetic object between authored stops instead of simulating continuous forces), document the difference. Never describe a simplified mechanic as source parity.

## Asset and animation rules
- Prefer original SVG assets from `src/assets/`; copy them unchanged into `ports/pygame/assets/` unless a documented technical conversion is required.
- Treat sprite sheets as data contracts: frame dimensions, columns, rows, semantic state-to-row mapping, frame rate, draw scale and facing must match the source manifest.
- Do not assume all characters share row counts or animation names. Use explicit manifests and documented fallbacks.
- Keep asset paths package-relative for desktop and Pygbag.
- Cache rasterized frames/surfaces; do not parse SVG files every frame.
- Missing required artwork should be visible in logs/tests or an explicit asset error, not silently replaced by an unrelated placeholder.
- Test manifest metadata and visible drawing. Reading a file successfully does not prove correct rendering.

## Minimum test coverage for a new level
- correct level number, stable ID, display name and owning world;
- geometry, hazards, decoration, spawns, pickups and checkpoint metadata;
- puzzle IDs, prerequisite order, invalid interactions and completion state;
- player physics/current/hazard behavior;
- collectibles, power-ups, lives and recovery;
- enemy and guardian behavior where applicable;
- exit remains locked until every required condition is satisfied;
- level selection/switching loads the correct level without stale mutable state.

Acceptance has three separate gates (automated tests, desktop visual/play, browser/Pygbag); passing one never implies another.

## Pull-request checklist
- [ ] The level belongs to the correct world and retains its stable ID.
- [ ] Source behavior/data were inspected, not guessed from a neighboring level.
- [ ] No source asset was unintentionally redrawn, renamed or omitted.
- [ ] New logic has deterministic tests (including blocked paths); existing Python tests and compile check were run.
- [ ] Desktop and browser acceptance are verified or explicitly pending.
- [ ] This file's module map, gap list and migration checklist, and the README status table, reflect what is actually implemented.
- [ ] Simplifications and known differences are documented.
- [ ] World unlock, level unlock and campaign completion are not conflated.

## JavaScript live-save import: conversion contract
Implementation: `orca_game/javascript_live_import.py` with `import_transaction.py` and `resume_data.py` (`RESUME_VERSION` 1). Current status is the strict partial subset described in the migration checklist (*Import JavaScript live gameplay state*); everything below is the contract any broader importer must meet. It records the source/target schema boundary so live imports never silently discard simulation state.

### Scope

The importer must recognize all JavaScript active-run families:

- Campaign levels 1–21
- Echo stages 1–7
- The Convergence finale (JavaScript bonus stage 8 / final-stage marker)
- Solo and local co-op profiles

The source is SaveManager v1–v3. The target is the Pygame resume schema in `orca_game.resume_data` (currently version 1).

### Source snapshot

A JavaScript save contains top-level run data (difficulty, score, lives, death count, checkpoint, power-up state), `gameplayState.player`, and optionally `gameplayState.world`.

The world snapshot contains level identity, elapsed time, camera position, completion, optional puzzle/breath/pressure/shade snapshots, collectible flags, and an encounter snapshot. The encounter schema (version 3) contains enemies, projectiles, particles, bosses, and active boss identity.

### Target snapshot

Pygame resume snapshots require a complete dataclass-shaped player (and partner for co-op), counters, collected IDs, projectile list, puzzle runtime state, and stage-specific state:

- Campaign: WalkerSystem and BossSystem snapshots; optional specialized puzzle state and Norn shade traces.
- Echo/Convergence: EchoEncounter guardian, projectile, and RNG state.
- All runs: exact Pygame world/stage identity and validated puzzle object shape.

### Conversion rules

1. Validate the entire JavaScript document before writing either progress or resume storage.
2. Never reinterpret JavaScript enemy/boss/projectile objects as Pygame entities by copying dictionaries. Their identifiers, required fields, AI timers, colors, and encounter validators differ.
3. Preserve source difficulty, score, lives, deaths, checkpoint, player pose, and character selection only after validating their ranges and mapping them to target fields.
4. Map world level identity explicitly. JavaScript final-stage and Echo stage markers must not be inferred solely from the numeric level (Echo levels can overlap campaign level numbers).
5. Translate puzzle state by authored device/object IDs and target puzzle definitions. Reject unknown IDs, missing required devices, or unsupported dynamic fields; do not silently reset puzzle progress.
6. Translate campaign encounter state only through explicit per-entity adapters that produce a valid Pygame WalkerSystem/BossSystem snapshot. Particles may be safely omitted only if the Pygame runtime treats them as non-gameplay visual effects.
7. Echo and Convergence imports require a dedicated adapter for guardian AI and RNG state. A JavaScript boss snapshot is not an EchoEncounter snapshot.
8. Co-op must restore both player actors or fail with a clear message. Do not silently downgrade to solo.
9. A completed source world must map to a valid target victory state; otherwise reject it.
10. On any conversion/validation failure, retain the existing Pygame profile and resume stores unchanged. The profile-only import remains available as an explicit fallback.

### Current parity assessment

| Source data | Target mapping | Status |
| --- | --- | --- |
| Player pose and character | Pygame Player dataclass | Straightforward field adapter; still requires bounds and character validation |
| Score, lives, deaths, elapsed time | Pygame run counters | Straightforward after range validation |
| Checkpoint and collectibles | Pygame checkpoint / collected IDs | Requires coordinate and authored-ID mapping |
| Campaign puzzle devices and moving objects | Per-level Pygame puzzle classes | Not generic: device IDs and runtime state shapes differ by level |
| Breath / pressure systems | Pygame BreathSystem / PressureDepthSystem | Requires level-specific field mapping |
| Norn shade traces | Pygame NornsShadeSystem | Separate schema and validation |
| Campaign enemies and bosses | WalkerSystem / BossSystem | Separate entity schemas and AI state; explicit adapters required |
| Echo guardian and projectiles | EchoEncounter | Different guardian state and RNG representation |
| Convergence | Echo stage 8 runtime | Must be validated as final-stage identity, not campaign level 21 |
| Co-op partner | Pygame partner Player | Must be present and restored when source run is co-op |

### Acceptance criteria

- Fixtures from real JavaScript exports for every campaign level, each Echo stage, and Convergence.
- Solo and co-op fixtures.
- Round-trip tests asserting gameplay-relevant state, not just successful parsing.
- Negative fixtures for mismatched stage identity, missing puzzle devices, unknown enemy types, malformed RNG, and unsupported co-op state.
- Import failure must not mutate either existing persistent store.
- Desktop and browser import flows both tested.

## Enemy and guardian encounter acceptance (manual record)
This checklist is the manual acceptance record for the port's regular enemies and campaign guardians. Automated tests validate deterministic rules and sprite rasterisation; they do not prove the encounters are readable, fair or playable in the desktop and browser builds. Mark an item complete only after observing it in both builds, and record desktop and browser results separately. Related tests (run from `ports/pygame/`): `tests/test_enemy_encounters.py`, `tests/test_bosses.py`, `tests/test_enemy_sprite_loading.py`, `tests/test_boss_sprite_loading.py`; none has been run in the authoring sandbox (no pygame-ce).

This checklist is the manual acceptance record for the Pygame port. Automated tests validate deterministic rules and sprite rasterization; they do not prove that the encounters are readable, fair or playable in the desktop and browser builds.

### Source-parity review

Reference implementation: `the files described in `src/enemies/AGENTS.md`.

| Regular enemy | Source-authored behaviour to verify | Visual state to observe |
|---|---|---|
| Walker | Platform patrol, gravity/landing, contact damage and optional stomp defeat | Move, hurt and disappear on defeat |
| Flyer | Hovering patrol without gravity | Move and hurt |
| Shooter | Horizontal-range check and aimed projectile | Idle, telegraph and projectile release |
| Angelfish | Slow hovering patrol | Move |
| Clownfish | Fast zig-zag patrol | Direction changes and move |
| Piranha | Short wind-up followed by a targeted bite | Telegraph then attack |
| Swordfish | Targeted wind-up and fast charge | Telegraph then attack |
| Barracuda | Longer wind-up and targeted dash | Telegraph then dash |
| Razorfin | Periodic reversal and burst-speed dash | Telegraph and attack |
| Lionfish | Three-way venom-spine fan | Telegraph and projectile fan |
| Lanternfish | Single glowing lure projectile | Telegraph and projectile |
| Electric ray | Aimed electric bolt within its range | Idle/telegraph and projectile |
| Undertow eel | Nearest-diver selection, wind-up and lunge | Telegraph then lunge |
| Bubble mine | Pulsing six-way burst when a diver enters range | Idle then attack |
| Frost wisp | Vanish, reposition beside a diver, then three aimed shards | Vanish/attack and shard fan |

Verify the source-defined level bands, spawn counts, easy/hard speeds, hard-mode contact damage, projectile speed and fire-rate scaling. In co-op, move the two divers to different distances and confirm that targeting chooses the nearest active diver while contact/projectile damage can affect either diver independently.

| Campaign guardian | Level / realm | Source attack family | Additional encounter checks |
|---|---:|---|---|
| Coral Warden | 3 / 1 | Fire lob | Two aimed arcing fireballs; three in phase two |
| Ruin Colossus | 6 / 2 | Ice spread | Five aimed shards; retain spread and readable telegraph |
| Abyss Emperor | 9 / 3 | Dash charge | Projectile, telegraph, bounded horizontal dash and recovery |
| Kelp Guardian | 12 / 4 | Radial summon | Jittered radial volley and periodic minion summon |
| Ice Leviathan | 15 / 5 | Teleport barrage | Reposition within arena and radial barrage; two hops in phase two |
| Hadal Sovereign | 18 / 6 | Dash charge | Pressure-interruptible wind-up, bounded recovery and correct pressure response |
| Frost Jötunn | 21 / 7 | Ice spread | Five aimed shards, correct damage and hard-mode health |

For every guardian, verify the level's authored puzzle prerequisite (and guardian station where present), shielded-shot rejection, exposed-core damage, phase transition, defeat animation, one-time defeat event, exit unlock and correct boss identity/name. Confirm hard-mode health is exactly twice easy-mode health and that phase two uses the source attack cadence.

### Desktop and browser visual comparison

Use the same viewport and game state in both builds. Capture at 960×540 and 1280×720 where supported.

- [ ] All 15 regular enemy sheets and all seven campaign guardian sheets load; no `SPRITES FAILED TO LOAD` warning appears.
- [ ] Sprite scale, facing direction, animation timing and state transitions are consistent with the source build.
- [ ] Transparent edges remain clean; no opaque SVG background, clipping or visible colour-fringe appears.
- [ ] Each world hue filter matches the source world index; hard mode adds saturation and contrast without changing alpha.
- [ ] Enemy and boss projectiles retain their source colour, direction, speed, damage and gravity.
- [ ] Guardian telegraphs remain visible against every realm background and are not obscured by the boss sprite or HUD.
- [ ] Boss health/name UI identifies the matching guardian and remains legible at both viewport sizes.
- [ ] Arena bounds contain boss movement, teleport positions and dash recovery.
- [ ] Co-op targeting and per-diver damage behave the same in desktop and browser builds.
- [ ] No sustained frame-time drop occurs during the busiest multi-enemy and guardian projectile patterns.

## Remaining implementation work
<!-- port-packages-2026-12-16 -->
Implementation only: acceptance gates (full playthroughs, guardian visuals, desktop input/audio, Pygbag) stay in the sections below and are not packages. Re-reviewed on 2026-12-16 against `d1b00ed0`: every "Evidence" line below was checked in code or by running the suite (pygame-ce 2.5.8, SDL dummy drivers: **1,518 tests, 15 failing**, identical to the owner's uploaded report for `cc265425`). Anything marked *not verified* was not checked.

**How to use a package.** One package = one branch/PR that an agent can finish alone. Start with PP-0 (the gate); the others are independent unless a package lists a dependency. Change the package's status line in the same PR, and remove a package only when its acceptance holds on a **green full run** (CI plus a fresh uploaded report). Sizes are rough estimates (S ≈ a day, M ≈ several days, L ≈ a week or more).

| ID | Package | Size | Depends on | Status |
|---|---|---|---|---|
| PP-0 | Restore a green suite (gate) | M | — | open: 15 failing tests |
| PP-1 | Score-based extra life | S | PP-0 | implemented; awaiting PP-0 green-suite gate |
| PP-2 | Orcalord unlock, persistence and banner | M | PP-0 | implemented; awaiting PP-0 green-suite gate |
| PP-3 | Active-run JavaScript import: remaining categories | L | PP-0 (group A) | open: partial, tests red |
| PP-4 | F-06 ecosystem completion (audit first) | L | — | implementation added; automated verification pending |
| PP-5 | Puzzle-data parity guard (decision + test) | M | — | Option A implemented; automated verification pending |
| PP-6 | The Surface: record the contract | S | — | complete: intentionally Pygame-only |
| PP-7 | Source-vs-Python feature audit | M | — | open: not started |

If PP-1 and PP-2 both change a save format, land them one after the other and bump `SAVE_VERSION`/`RESUME_VERSION` once per PR with a migration test, as the data rules require.

### PP-0 — Restore a green suite (gate)
**Evidence.** The owner's uploaded report (`cc265425`, 15:00 UTC) and a local run on `d1b00ed0` both show **15 failures**; in the same three test files there were 23 failures at the "close EP-7" commit (`fcc55082`), falling to 15 after `c640cdba`/`2df1dd11`, so the branch merged red.
- **A. JavaScript live import (13)**, `tests/test_javascript_live_import.py`: the adapter returns `(False, "Unsupported … snapshot.")` where the tests expect `(True, "")` for the regular guardian snapshot, the two legacy-encounter/boss-ID cases and the eight Echo/Convergence guardian cases; two further assertions fail on message text (`"validated encounter entities"` is missing from the success message; the unmapped-object message says "object" where the test expects "objects"). The EP-6 contract in `orca_game/editor/AGENTS.md` says these snapshots are supported, so the likely defect is over-strict validation, but decide test-versus-code per test.
- **B. Kelp gate (1)**, `test_editor_places_and_inspects_kelp_growth_and_gate_fields`: the typed gate width/height control **stores `-3.0` instead of rejecting a non-positive value** with a "positive" message. This is a real editor defect (invalid data reaches the document).
- **C. Typed collection inspector (1)**, `test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls`: adding a transition to an imported authored device adds nothing (`len([]) == 0`). The test seeds `objective["authored_puzzle"]`; check whether the test or the editor reads the wrong location.

**Steps.** Fix groups A–C (each failing test either gets a code fix or a justified expectation change recorded in the PR); re-run the full suite locally and on CI; upload the new report. **Acceptance.** 0 failures in the full suite on CI and in the uploaded report; README/AGENTS status text regenerated from that report; no `xfail` without a package ID in its reason.

### PP-1 — Score-based extra life
**Evidence.** JS `ScoreManager.addScore` uses the 10,000-point threshold from `src/game-config.js`, awards once for every crossed boundary, and delegates to the shared `LifeManager`. The JS runtime composes one score manager for the run; Pygame likewise has one shared run score for local co-op. Pygame resume snapshots already persist `score` and `lives`.
**Implementation.** `Game.add_score` is the sole scoring entry point for enemy-defeat awards. It floors finite non-negative points, grants one life per crossed 10,000-point boundary (capped at 99), and emits the bonus-life audio event. Defeat feedback names the milestone. The next boundary is derived from the restored score, so no new resume field or version bump is needed and pre-feature snapshots do not retroactively grant lives.
**Verification.** Added deterministic coverage for 9,999 → 10,000, multiple boundaries in one award, the 99-life cap, invalid scores, both difficulties, resume round-trips and pre-feature resume snapshots. Tests have not yet been run; PP-1 remains pending the PP-0 green full-suite gate.
**Acceptance (tests).** All focused tests pass and the full Pygame suite is green on CI with a fresh uploaded report.

### PP-2 — Orcalord unlock, persistence and banner
**Source contract.** JS `ProgressionManager.js:51` unlocks Orcalord permanently once every level (21) has a hard completion (`orcalordRequiresAllHard`), emits `orcalord.unlocked`, stores `orcalordUnlocked` in `SaveManager`, shows "ORCALORD ACCESS UNLOCKED" (`UIManager.js:198`) and an Orcalord indicator on the world map (`src/ui/AGENTS.md`). The Pygame `orcalord-arena` platform (`world.py:856`, `bonus/data.py:1223`) remains an arena platform identifier only; this package ports the progression flag and UI, not a playable fight.
**Implementation.** `Presentation` tracks hard-cleared campaign level IDs and permanently unlocks Orcalord only when all 21 have a hard clear. The one-time unlock notice is narrated once; the title keeps a permanent banner, and the atlas and Journal show the unlock state. `SAVE_VERSION` 11 persists `hard_completed_levels` and `orcalord_unlocked`; v10 and older progress migrates forward, deriving the flag from any retained hard-clear IDs. JavaScript SaveManager v1–v3 profile imports preserve `progression.orcalordUnlocked` and derive the flag from `completedLevels[*].hard`. Portable JSON envelopes reuse the validated progress document, so both fields round-trip with the existing transfer path. The `orcalord-arena` platform remains non-playable; a new fight is out of scope.

**Verification.** Added deterministic coverage for easy-only rejection, the final hard-clear transition, permanent restore, one-shot narration, Journal narration, title/map indicator rendering, v10 migration, JavaScript profile import and portable JSON round-trip. Tests have not yet been run; PP-2 remains pending the PP-0 green full-suite gate.
**Out of scope.** Any playable Orcalord fight: the JS source has none, only the flag, the banner and the platform id.
**Acceptance (tests).** Unlock only with hard completions of all 21 levels (easy-only does not); permanent once set; migration of a save with all hard completions; export/import and JavaScript-profile-import round trips; banner and indicator render; narration emits the notice once.

### PP-3 — Active-run JavaScript import: remaining categories
**Evidence.** The EP-6 adapter (`javascript_live_import.py`) maps puzzle progress by ID, regular enemies, campaign guardians, projectiles and Echo/Convergence guardians, and co-op by the JS restore rule. Level 13 breath timers, Level 18 pressure-depth state and Level 19 Norn's Shade traces have explicit validated adapters; non-empty school/companion/predator-prey state still falls back to profile-only (see `orca_game/editor/AGENTS.md`, EP-6). **Depends on PP-0 group A**: the existing categories must be green first.
**Scope.** One validated adapter per remaining category, each translating by stable ID, rejecting unknown IDs, bounding collection sizes and failing closed (no partial write): (a) breath/pressure state, (b) Norn's Shade traces, (c) school/companion state, (d) predator-prey/phase state. Add JSON fixtures produced by the JavaScript `SaveManager` (record how they were produced; Python tests must not need Node).
**Acceptance (tests).** Per category: a supported snapshot restores exactly; an unknown ID, an out-of-range value and an ambiguous snapshot each fall back without touching existing resume data. Update the conversion contract in this file. A real browser-save hand test is recorded separately as acceptance.

### PP-4 — F-06 ecosystem completion (audit updated 2026-12-16)
**Evidence and audit.** The current implementation and tests establish the following status:

| Sub-item | Status | Evidence / remaining proof |
|---|---|---|
| Shared evaluator and Level 2 school integration | **Implemented** | `test_ecosystem_fields.py` covers falloff, stable additive vectors, source gating, field immunity, flee-light occlusion, Level 2 school steering and the creature-only plate. The school adapter passes its transient whistle-follow state as `lure_active`. |
| Tagged movable objects: simultaneous fields and solid-geometry occlusion | **Implemented in this slice** | Tests cover deterministic competing fields, wall-blocked flee-light, and a combined same-object fixture proving an occluded flee-light field is removed while the simultaneous attraction field still acts (`test_tagged_movable_object_combines_attraction_and_occluded_flee_light`). |
| Combined lure + flee-light and response-tag filtering | **Implemented; tests added** | The default Level 2 whistle-follow target now contributes a transient `lure` FieldSpec through the shared evaluator, alongside authored attract/flee-light fields. The original 230 px/s follow travel is preserved when the lure acts alone. Tests cover deterministic combined lure/attraction vectors, inactive lure and incompatible response tags. |
| Campaign (non-custom) field-control/puzzle/encounter save-resume | **Implemented; tests added** | Campaign Level 2 snapshots now include the validated school-member runtime, stable field-controller IDs/states and the pearl-shell object identity/position alongside existing puzzle and encounter snapshots. Restore validates controller, creature and object IDs, restores the school atomically, and recomputes transient field acceleration from restored source states and geometry rather than serializing vectors. |
| Predator/prey campaign parity | **Port-only by design** | The JavaScript campaign data authors no predator/prey roster (0 references in `level-data.js`/`puzzle-data.js`); custom-level authored rosters remain optional Pygame content until the source game authors campaign data. |

The predator/prey runtime is wired into `Game` (`game.py`) and custom-level ecosystem checkpoint/resume is implemented (`resume_data.py`, `ecosystem_state`). Do not fabricate campaign predator rosters or migrate the legacy Level 2 whistle route until the tagged-field and save/resume acceptance gaps above have deterministic coverage.
**Remaining steps.** The two implementation slices above are committed on the PP-4 branch with deterministic regressions. Run the focused and full Pygame suites and review CI before closing the package; desktop route/solo-plate and Pygbag acceptance remain separate gates. Keep predator/prey port-only until source-authored campaign rosters exist.
**Acceptance (tests).** One deterministic regression per remaining item, including occluded paths, incompatible response tags, invalid controller/creature/object IDs on restore, and a pre/post restore equivalence check for derived field acceleration.

### PP-5 — Puzzle-data parity guard (Option A)
**Evidence.** Each campaign level module transcribes `src/worlds/puzzle-data.js` by hand, so a JavaScript puzzle-data change can silently drift from the Python implementation.

**Decision.** Option A: retain the existing per-level Python modules and guard their authored contract with a checked-in JSON reference exported from the JavaScript data. Option B (loading shared records at runtime) is not used; it would be a larger runtime/data-model migration.

**Implementation.** `tools/export-puzzle-data-parity.mjs` imports the source `PUZZLE_LEVELS` object and writes `ports/pygame/tests/fixtures/puzzle-data-parity.json`. The fixture covers all 21 campaign levels: stable level IDs/titles, every source device ID, required device/value pairs, ordered sequences and the authored sonar-range constant where present. The Python test suite consumes only the fixture; Node is required only when intentionally regenerating it. A Git blob SHA for `src/worlds/puzzle-data.js` makes the test fail with a refresh instruction whenever the source file changes, even if the Python fixture was not updated.

**Parity assertions.** The regression test checks every source device ID is represented in the corresponding Python level module; compares required device IDs and values for all 21 levels; compares the named ordered-sequence constants for Levels 2, 10, 11, 12 and 15; and compares sonar ranges for Levels 3, 7, 8, 9, 13 and 15–21. Level 2 now exposes its authored required value for the movable shell weight as an explicit `LEVEL_TWO_REQUIRED_STATES` tuple, while the existing key-only runtime list is derived from it. Level 20's sonar range is now a named class constant and its sonar check uses that value.

**Deliberate exclusions.** This is a focused puzzle-data drift guard, not a full level-layout diff. It does not assert platform geometry, currents, school/actor rosters, light-network topology, boss tuning, optional devices' runtime behavior, bonus stages or the complete `level-data.js` layout. Those remain covered by their feature-specific tests/reviews. The exporter includes only campaign Levels 1–21.

**Verification.** Tests are added but have not been executed in this environment. Automated verification, desktop play and Pygbag/browser acceptance remain separate gates.

### PP-6 — The Surface: record the contract
**Decision.** The Surface is permanently an intentional Pygame-only Arctic traversal extension. No JavaScript parity work is requested by this package; any future request to add equivalent behavior to the JavaScript game must be scoped as a separate source-side feature.
**Implementation.** The canonical contract is recorded once in *Port-only features* above. The module map, PP-6 status and F-05 checklist now refer to that decision rather than listing source parity as pending. The F-05 handoff has been aligned with the same scope.
**Acceptance.** Documentation only: the contract appears once; the PP-6 decision is closed; neither Known gaps nor the F-05 checklist implies a pending parity task.

### PP-7 — Source-vs-Python feature audit
**Evidence.** The checklist item "Source-vs-Python feature audit" is unchecked; the module map is explicitly not a substitute for it.
**Scope.** For each `src/<module>/AGENTS.md` (player/physics, input, UI, audio, puzzle/environment, progression, persistence, encounters) review the JavaScript requirement list against the port and record each difference as a row with JavaScript file and port file references, the review date and the commit.
**Acceptance.** Every JS module has a reviewed row; each new difference becomes a Known-gaps entry and a package stub (or an accepted-difference note). Output is documentation, not code.

## Open acceptance work and port status table
Implementation-gap inventory last code-reviewed on 2026-12-10; test/report status refreshed on 2026-12-15 after PR #192. This table lists only features with known implementation gaps. Features whose implementation is present and only need automated-test execution or manual playtest/acceptance are listed under **User trying out** below.

The latest uploaded full-suite report was generated 2026-12-16 at 15:00 UTC against merge commit `cc26542599ffa84e607df208356a7434687ed934` (PR #235): **1,518 tests executed, 1,503 passed, 15 failed, 0 errors and 0 skipped** (13 in `test_javascript_live_import.py`, one kelp-gate editor test and one typed-inspector test; package PP-0). A local run on `d1b00ed0` reproduced exactly these 15. The report verifies the automated suite only; it does not establish desktop, Pygbag/browser, assistive-technology or full source-parity acceptance. See `test-reports/REPORT.md` for details. “No related failure reported” does not establish complete gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Playtests / acceptance still needed | Implementation gaps |
|---|---|---|---|---|
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have regression coverage in the uploaded 2026-12-15 full-suite report (1,484/1,484 passed). | Test supported imports, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Verify that unsupported states fail safely and that documented fallback behaviour is clear. | The active-run importer is incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each newly supported snapshot type. Document JavaScript runtime states that remain unsupported. |


### User trying out

The remaining hands-on checks are grouped by area to avoid repeating the same campaign levels across separate entries.

#### Campaign and level content
- Campaign flow, level introductions and world map.
- Levels 1–21, including the Level 18 Pressure Throne sequence.
- Echo 1–7 and The Convergence bonus content.
- Expedition Journal, sonar discovery and level-specific collectibles/routes; verify Journal layout/navigation and spoken output with supported assistive technology.

#### Gameplay systems
- Core movement, combat, checkpoints, lives and progression.
- HUD, enemies and guardians.
- Local co-op, including player-specific interactions and shared forces.
- Environmental systems: light range/intensity, breath and pressure behaviour, valve-gated water, waterline visibility and route safety.
- F-05 The Surface, entity-group currents and movable-object physics.
- Daily Tide Trials.
- Save portability and JavaScript live-save import, including supported cases and safe fallback behaviour.

##### F-06 predator/prey ecosystem

Remaining implementation and acceptance work:
- Complete live Level 2 acceptance: playtest the lamp switch, creature-plate dwell/latching and route stability; confirm the coral-baffle shadow remains legible and does not obscure the glowfish route.
- Expand tagged movable-object coverage for simultaneous/competing fields and solid-geometry occlusion. Verify deterministic steering, collision and recovery outcomes.
- Validate combined lure and flee-light behavior, source activation, response-tag filtering and recovery. Migrate any remaining legacy whistle-lure path only after the shared implementation is stable.
- Verify authored ecosystem fields are wired through the complete predator/prey encounter and population update in both runtimes. Playtest pursuit, prey evasion, refuge behavior, speed limits, world bounds and solid-geometry collision.
- Validate save/resume for authored field controls, puzzle latches and relevant encounter state. Recompute transient acceleration after restore; reject invalid field IDs, controller states and creature/object references safely.
- Run matching JavaScript and Pygame fixtures and gameplay scenarios for field direction, falloff, source gating, occlusion, collision and puzzle completion. Keep update ordering deterministic and compare outcomes within documented numeric tolerances.
- Run the full JavaScript/Node and Pygame test suites (including `py -m pytest` for Pygame), then complete browser and desktop playthroughs of the affected levels and predator/prey encounters.

F-06 is not complete until these remaining implementation checks and gameplay acceptance tasks pass in both runtimes. See the [authored behavior contract](../../project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md) and [Python/Pygame design contract](../../project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md) for detailed requirements.

#### Runtime, presentation and accessibility
- Desktop runtime and input behaviour; play representative campaign, guardian, co-op and bonus encounters.
- Presentation, accessibility and audio.
- Pygbag/browser runtime: package and run the build in a browser, then verify compatibility, visual layout and behaviour.
- Source-parity review against the JavaScript reference across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.


“Missing?” flags outstanding work, not necessarily absent implementation. Automated
coverage is not complete acceptance: passing unit or integration tests do not
establish full level playthroughs, visual parity, desktop input/audio behaviour
or Pygbag/browser compatibility.

## Migration checklist (carried over from the former MIGRATION_STATUS.md)
Target: Pygame Community Edition + Pygbag. Reference: the `src/` JavaScript game. Items below were written by earlier agents; where they conflict with the module map above or with the code, the code wins and the item must be fixed.

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Campaign structure:** Worlds 1–7 contain the 21 regular campaign levels (three per regular world). **World 8 — Bonus stages** is the separate seven-encounter Echo campaign plus The Convergence finale. The Python port implements regular levels 1–21 and the seven Echo stages/Convergence finale; these bonus encounters are not additional regular campaign levels. Level 10's Tangled Forest and Level 11's Spore Gardens puzzle runtimes are integrated; Level 11 includes its ordered spore bells, glowfish school, companion, crosswind current and anchor. Level 12 adds the Kelp Cathedral light route, ordered root pillars, seed-stone cradle, kelp sprite and two conditional currents. Level 13 adds the Frozen Labyrinth's three optical mirror paths, cyan/amber refraction, hidden frost receiver and five under-ice air pockets driven by the reusable per-diver breath system. Level 14 adds the Drifting Ice Fields sequence with three moored floes, linked crossing valves, current corridors and an optional refraction puzzle. Level 15 adds the Aurora Vault beacon sequence, hidden archive receiver, cyan/amber prism route and Ice Leviathan encounter. Level 16 adds the north-station pressure sequence, one-shot pressure emitter, wave-coupled buoyant basin with co-op core interaction, and a sustained sponge-gallery pressure field gated by its hidden receiver; Level 17 adds Black Smoker Fields with its one-shot pressure-reactive emitter/core and timed thermal/current network; Level 18 adds the complete Pressure Throne engine sequence: intake valve and deflector, sonar-revealed hidden echo receiver, two reflected light/prism paths, pressure-coil burst with one-hop crossflow relay, three conditional currents, engine-heart restart and a recovery-gated Hadal Sovereign Pressure Core Station weakness window, alongside reusable per-diver pressure-depth exposure/safe-dome runtime. Level 19 begins Nordic Realms with its ordered rune route, occlusion-aware fjord-gate ray tracing, two independently recorded/co-op Norn shade actors with validated resume playback, optional memory plate/cache, player gravity well and sonar material study. Level 20 adds Roots of Yggdrasil with twin root weights/cradles, ordered hidden runes, conditional currents, player polarity fields and the World Tree mirror/prism route. Level 21 adds Ragnarok Sanctum with ordered fjord runes, a sonar-revealed sky rune, player/root gravity wells, a moving World Root and cradle, the sanctum wheel/prism beam, hidden aurora seal and Frost Jötunn rune-heart vulnerability station. End-to-end acceptance remains pending.  
**Reference implementation:** `src/` JavaScript browser game  

### Implemented

- [x] Separate Python package and project metadata; original JavaScript browser game remains unchanged.
- [x] Seven-realm expedition world map with connected campaign route, per-level clear/available/locked states, guardian markers, mouse-to-dive selection, keyboard level navigation, and screen-reader announcement.
- [x] Expedition Journal: 22 stable creature/guardian IDs across seven realms, nearest-target sonar discovery, field notes and source references, per-realm progress/pod-marking rewards, Orcalord unlock status, accessible keyboard navigation, and persistent versioned saves with migration from older formats (current `SAVE_VERSION` is 11).
- [x] Pygame CE desktop entry point and Pygbag-compatible asynchronous browser loop.
- [x] Keyboard action mapping and F1–F21 level shortcuts (each function key selects the correspondingly numbered level).
- [x] Campaign level introductions: all 21 source-authored titles, world names and story texts are shown before campaign play, with keyboard/mouse start and Escape return to the atlas.
- [x] Player, platform, projectile, enemy and guardian models.
- [x] Source buoyant swimming acceleration, drag, directional current bonus, facing and fixed 1/60-second simulation steps.
- [x] Solid and one-way platform collision, lead camera and world-edge clamping.
- [x] Authored static geometry and collectible/checkpoint/badge metadata for Coral Coast Dives 1–3, Sunken Ruins Dives 1–3, Deep Sea Trench Dives 1–3, and Kelp Forest Dives 1–3.
- [x] Original Orca, Raccoon, Octopus and Fox classic SVG sprite sheets; correct animation-row mapping, lazy loading, frame scaling/caching and facing flips.
- [x] Number-key character selection (1–4); player renderer does not substitute a procedural blob when source art fails; it displays an asset error.
- [x] All 15 original regular-enemy SVG sheets copied unchanged; shared four-column frame loader with per-enemy idle/move/telegraph/attack/hurt state selection. Enemy frames also reproduce the JavaScript per-world hue-rotate/saturation filters and hard-mode saturation/contrast treatment, with the filter result cached by sprite state, size, world and difficulty.
- [x] Source-parity implementation for all 15 regular enemy IDs: authored definitions and section-scaled spawn counts; patrol/hover, bites, charges, dashes, lunge and blink state machines; exact ranged projectile families/cadence and source muzzle/facing; easy/hard count, speed and contact-damage scaling; nearest-diver AI, contact/stomp/projectile collision for either co-op diver; sonar-call fish nudges and Level 16/17 directional pressure-stun impulses. Regression tests cover the source-specific RNG/spawn cases, all attack families, co-op targeting/hits, and transient stun/damping.
- [x] Original SVG sheets for all seven main-campaign guardians, all seven empowered Echo guardians and the Primordial Convergence; shared six-row boss loader and animation state selection.
- [x] All seven source-authored campaign guardian definitions and per-boss attack configurations, Easy/Hard health, phase-two cadence/volley scaling, fire-lob, ice-spread, dash-charge, radial-summon and teleport-barrage patterns, seeded minion/radial RNG, bounded patrol/dash/teleport, puzzle-gated vulnerability and defeat timing. Boss AI targets the nearest active diver; authored boss-projectile damage and invulnerability checks apply independently to either diver.
- [x] Cross-system parity regressions also cover the shooter muzzle/fixed facing and RNG sequence; bubble-mine fixed facing; source spawn heights; and Kelp Guardian radial jitter/minion-side selection. Automated source-definition and attack-cycle regressions pass; end-to-end guardian playthrough and visual parity acceptance remain pending as tracked below.
- [x] Level 1 — The Living Reef: four authored reef walkers, six-device coral sequence, gate seal, current fields, optional seedshot shelf, seedshots, pickups, power-ups, one-hit protection, hazards, lives, checkpoint recovery and puzzle-gated exit.
- [x] Level 2 — Anemone Gardens: four authored reef flyers, ordered anemone puzzle, continuously swimmer-pushed pearl shell, contact-driven pressure plate, lantern unlock and current field.
- [x] Level 3 — Heart of the Reef: four-heart sequence, sonar reveal of the hidden echo shell, current field and puzzle-gated Coral Warden arena.
- [x] Level 3 Coral Warden encounter: source dimensions/health, patrol, fire-lob, health/phase display, damage, defeat animation and exit lock until the defeat animation finishes.
- [x] Coral Warden weak-point rule: after all four hearts are restored, sonar exposes the core for 2,200 ms; shots are consumed but do not damage the boss while its core is shielded.
- [x] Level 4 — Forgotten Entrance: three statue-mirror beam paths, receivers, continuously swimmer-pushed / magnetically attracted relic and cradle, optional sentinel shield/deflector and harmful statue-eye beam damage.
- [x] Level 5 — Flooded Archives: reservoir and west-current sluices, three-state magnetic polarity, continuously magnetized iron relic/cradle, east waterwheel sluice, continuously swimmer-pushed archive weight/pressure cradle and four authored current regions.
- [x] Level 6 — Colossus Sanctuary: sanctuary weight/pressure plate, attractor and repeller coils that continuously move the magnetic core through west/east cradles, observatory mirror/prism path, two pressure valves and two authored current regions.
- [x] Level 6 Ruin Colossus encounter is connected to its source boss ID and original SVG guardian sheet; its core remains shielded until sonar exposes it for the source 1,800 ms window.
- [x] Level 7 — Echo Caverns: authored Deep Sea Trench layout, three sonar-revealed beacons, resonant crystal relay, collectibles, checkpoint and exit gating.
- [x] Level 7 optional Acoustic Memory Chamber: bounded four-pulse co-op recording with per-diver attribution, source-style stone/hollow returns, ordered replay at one pulse per update, dashed replay echoes, synthesized sonar/material-return audio, replay/cancel, two-origin solution and temporary optional-cache reveal/open flow. Recording remains locked through the final replay wave; live/replay traces are bounded to 256, one-shot audio cues do not repeat after restore, and a deeply validated resume payload preserves recordings, queued/in-flight playback timing/waves, traces and the cache-reveal countdown.
- [x] Audio system: synthesized music tracks for all seven campaign realms, seven Echo stages, seven campaign guardians, seven Echo guardians and the Convergence finale; original synthesized SFX for combat, pickups, damage, checkpoints, calls, sonar, seedshots and guardian encounters; adaptive notes on puzzle-device state changes; Level 7 acoustic-return playback; independent persistent music/effects settings and pause/resume handling. Audio uses generated waveforms and requires no copied sound assets; optional equal-power stereo panning for sound effects from normalized pan values or source/listener world positions, with centered mono fallback. Regression coverage checks pan clamping, equal-power gains and event dispatch. Audio uses generated waveforms and requires no copied sound assets.
- [x] Level 8 Vent Labyrinth: four authored device states, three conditional current corridors, sonar range/material returns, revealed echo-surface rendering, and F8 runtime selection.
- [x] Level 8 authored static layout data: four Deep Sea Trench floor segments, three hazards, nine decorations, four enemy spawn points, pickups, checkpoint, Double Shot and campaign badge.
- [x] Level 9 — Rift Below: three rift anchors, sonar-revealed hidden current anchor, continuously swimmer-pushed resonant crystal relay, stone/hollow/absorbing echo returns, Abyss Emperor arena and 1,500 ms sonar weakness window.
- [x] Level 10 — Tangled Forest: seedling bud, gated four-position kelp fan, ordered side-root switch, kelp sprite follow/wait/assist commands and heart-root gate, growing/entangling kelp fields, two hold-and-launch root anchors, conditional currents and dynamic fan-gate collision.
- [x] Level 11 — Spore Gardens: ordered amber/teal/violet spore bells, four-position crosswind fan, moving glowfish school and optional garden lure response, spore sprite follow/wait/assist behavior, Mooncap Frond and central bloom, grouped current response and hold/release spore anchor.
- [x] Level 12 — Kelp Cathedral: tide valve and deflector light path, ordered three-spore-pillar sequence, pushable seed stone and root cradle, kelp sprite assist task, two conditional currents, dual hold-and-launch anchors, Kelp Guardian arena and sonar weakness window.
- [x] Level 14 — Drifting Ice Fields: ordered western/middle/eastern floe moorings, dependent crossing-current valves, three current corridors, optional refraction mirror and dynamic floe collision platforms. Pygame simulates bounded floe buoyancy, water drag, angular drift, floe-local diver push impulses and current forces; mooring progress is earned by reaching and settling at each authored target. Floe top surfaces now use rotated one-way collision geometry, riders are carried through translation and rotation, and mid-level resume snapshots preserve position, velocity and orientation.
- [x] Regression tests cover the compact icon HUD's world glyphs, level counters, difficulty and campaign/bonus/trial variants; all 21 source-authored campaign introductions, briefing navigation/rendering and the pre-game launch flow; enemy sprite filter tables, hard-mode composition and alpha preservation. PR #141 adds visible-pixel render checks for all 15 enemy types and all seven campaign guardian sprite sheets at 960×540 and 1280×720, plus each guardian's attack/phase-two/defeat lifecycle and source identity/projectile-colour parity assertions; these added tests are not yet executed.
- [x] Regression tests cover simulation, authored geometry, sprite assets/state mapping and actual visible-pixel drawing from all four player SVG sheets, enemy spawning/attacks, Levels 1–7 integrated puzzle sequences, Level 7 acoustic-memory resume round trips and validation, Levels 8–16 and Level 19 puzzle-runtime integration (including Level 16 water-wave/co-op/resume and Level 19 mirror reflection, platform occlusion, two-slot shade ownership and validated trace resume), shared ray-tracer prism branching, wavelength-matched receivers, opaque/non-blocking surfaces and bounded segment budgets, Level 10 companion/kelp/anchor/current and Level 11 spore-school/companion/anchor/current coverage, Level 21 cooperative-group/fallback/resume coverage and static layout metadata, boss patterns, Level 3/6 boss weak-point rules, JavaScript SaveManager v1–v3 progress migration, browser-storage adapters, portable JSON transfer files, and campaign enemy/guardian AI resume round trips and validation.

- [x] Level 16 — Hadal Depths Dive 1: north pressure station valve/core/cradle, orientation-2 deflector, sonar-revealed sponge gallery receiver, lower transit lock and orientation-1 relief wheel. A 350 ms warning precedes the directional pressure impulse. The core uses rotated rigid-body motion, polygon clipping against the segmented shallow-water surface for buoyancy/centroid torque, relative-fluid drag and local wave displacement; divers receive pressure impulses and co-op divers each receive water forces and SAT contact response. Rotated basin-wall contacts exchange linear and angular momentum with bounded friction. Core pose, linear/angular velocity, mean waterline and wave samples are preserved by a validated Level 16 resume payload; pressure warning/pulse/cooldown remain transient. This is a bounded one-core shallow-water model, not a general-purpose fluid solver.
- [x] Level 19 — Nordic Realms Dive 1: authored Rune Fjords layout and pickups; ordered shore/tide/sky runes; state-driven fjord-gate mirror and actual ray intersection against the fjord prism; solid platform rectangles occlude the beam. The optional gravity field and four sonar material returns remain. Norn's Shade now has independent P1/P2 recordings and playback actors, an allowlisted sigil interaction, a shade-only memory plate that accepts either playback actor, and an optional cache switch. Each trace is bounded to 8 seconds / 160 samples / 24 interactions, validated in resume snapshots, and automatically resumes playback after loading.
- [x] Level 18 — Hadal Depths Dive 3: complete `PUZZLE_LEVELS[18]` Pressure Throne sequence with intake valve, valve-gated four-position deflector, reflected intake/engine light paths and prism receivers, sonar-gated hidden echo coil, pressure-coil emitter and one-hop crossflow relay, three independently gated currents, engine-heart restart and recovery-gated Hadal Sovereign Pressure Core Station (1.7-second vulnerability window, 3-second cooldown, minimum 500 ms safe recovery). The four pressure domes are wired to the authored intake-deflector, pressure-coil and engine-heart states; co-op fluid/pressure effects apply to both divers. Regression tests cover the eight-step sequence, both light routes, sonar gating, currents, boss station timing and rendering. Automated and desktop/browser acceptance remain pending.
- [x] Level 17 — Hadal Depths Dive 2: authored midnight-rift, sponge-garden, vent-chasm and abyss-gate layout, three hazards, enemy spawns, pickups, checkpoint and badge. The puzzle includes the sonar-revealed smoker receiver, two ordered basalt baffles, pressure burst valve/core/cradle, 4.2-second SURGE/QUIET phase, thermal relay/exposure fields and three conditional currents.

- [x] Source-parity implementation and regression coverage for all 15 regular enemy movement/attack implementations and their shared combat interactions.
- [x] Source-parity implementation and regression coverage for all seven campaign guardians: exact authored per-boss stats/patterns, phase-two volleys/cadence, summon RNG, co-op target selection, partner projectile hits and authored damage.
- [x] Level 2 optional whistle-resonance crystal, whistle-led glowfish-school cooperation, creature-only pressure plate/cache and whistle/pulse harmony duet/cache with solo fallback. Regression coverage verifies resonance prerequisites/range, school call-follow and plate latch/cache reveal, different-player duet calls, solo fallback and optional-route independence.
- [x] Level 15 frost pocket: source 9-second exposure limit, 5-second recovery, periodic exposure damage, vault frost-relay activation with -30/-20 thermal-control hysteresis, and Ice Leviathan station gating on 500 ms of safe recovery plus its 3.2-second cooldown/1.9-second vulnerability window. Level 18 dome activation is handled separately by the authored engine sequence and its intake-deflector, pressure-coil and engine-heart device states.
- [x] Level 19 Norn's Shade: independent per-slot R/T-equivalent recorder/playback controls (P1 R/T; P2 Keypad 1/2), shade-only plate occupancy, validated per-slot trace snapshots and automatic replay on resume.
- [x] Reusable environmental systems: bounded geometric light propagation (shared tracer plus stateful facade), authored bioluminescent emitters with cached radial rendering, independent per-diver breath budgets and configurable pressure-depth/safe-dome exposure. Level 13 and Level 18 use the shared breath/pressure implementations; Level 19 and Echo routes use shared light propagation. Bioluminescent decoration palettes now cover authored landmarks across all seven campaign realms, with regression coverage for one representative level per realm. Remaining: add breath/light/pressure networks only where supported by source-authored level design, then complete visual/gameplay acceptance and tune light intensity/range in desktop and browser play.
- [x] Local co-op parity: both divers have independent keyboard/touch controls, interactions, sonar, calls, shooting, pickups, power-ups, invulnerability and recovery; shared lives, score, checkpoints, badges, puzzle state and exits; nearest-diver regular-enemy/campaign-guardian/Echo-guardian targeting and per-diver projectile/hazard damage; Player 2 companion and root-anchor ownership; both-player environmental currents, gravity, pressure, thermal, breath and floe interactions; independent Norn's Shade traces; and player-indexed Dawn/Dusk roles with solo fallback. Shared puzzle objects advance once per simulation step. Void falls by either diver now cost a shared life, independently respawn the falling diver, and trigger shared checkpoint recovery on the last life. Online multiplayer remains out of scope.
- [x] Compact icon-chip gameplay HUD matching the JavaScript HUD: source world glyphs and short level counters, difficulty, lives, score, deaths, power-ups, objectives, badges and contextual air/pressure/shade/guardian chips; responsive wrapping and concise control hints.
- [x] Presentation upgrades: four selectable realm-safe palettes plus five cached character sprite tints, saved diver title/name/character customization, optional cosmetic swim trails, selectable aurora/burst/bubble victory celebrations (suppressed by reduced motion), and daily Tide Trials with deterministic UTC seed, easy/medium/hard objectives, base-36 share codes and saved best times. Character cosmetics are validated and persisted in save schema v5; v4 and earlier saves and browser keys migrate forward. Tide Trial generation now mirrors the JavaScript template, realm/tier seed stream, 960×840 arena, start/exit/platform layout, device geometry, prerequisite/sequence metadata, layout-safety validation, bounded solver search, tier solution-length bounds and independent replay proof. Generated results include the puzzle/layout/solution contract and retain the Pygame display-device fields. Cross-runtime seed/template/share-code parity and solver/replay regressions are covered. In the live Pygame arena, the hard-tier Echo Core is continuously swimmer-pushable, follows authored stop positions/bounds, and latches its linked cradle plates on contact; the bounded solver plan is replay-tested against that runtime. Desktop/browser visual acceptance remains pending.
- [x] Accessibility and input: screen-reader narration/Braille announcements through supported native backends, system-speech fallback and browser Web Speech; independently remappable keyboard actions for both players; and separately calibrated/persisted touch layouts for both co-op players. Native reader availability depends on the platform and installed backend.
- [x] Save portability: imports JavaScript SaveManager v1–v3 profile/progression (not its JavaScript live `gameplayState`), migrates the original Pygame v1/v2/v3/v4/unversioned progress formats, upgrades browser progress keys v2/v3/v4 to v5, persists Pygame progress and resume snapshots in browser `localStorage`, and supports manual portable JSON import/export (Ctrl+I / Ctrl+E). Campaign regular-enemy and guardian AI/projectiles/RNG are included in resume snapshots. Echo bonus guardian AI, rule timers/markers, private RNG state and in-flight guardian projectiles are included in validated mid-fight resume snapshots. Transient Norn’s Shade recording traces remain outside encounter snapshots.
- [x] Tide Trials integration: deterministic UTC daily challenge generation, three difficulty templates, realm-themed campaign arenas, objective interaction, share-code reconstruction and per-day/tier best-time persistence. Generated layouts are validated before publication, and bounded source-compatible solve plans are regression-tested against the live puzzle runtime across multiple seeds. The hard-tier Echo Core uses continuous swimmer push and latched cradle occupancy. The solver remains specialized to the three authored trial templates; desktop/browser visual acceptance remains pending.

- [x] Continuous bounded movable-object physics: Level 2 pearl shell and Level 9 resonant crystal respond to swimmer impulses; Level 6 magnetic core is driven between its cradles by attractor/repeller fields. Level 4 relic and both Level 5 objects already use continuous swimmer/magnetic movement. Echo 1–7 objects, Level 14 floes and Level 16 pressure core also use continuous simulation. Authored stops now identify objective/resting states rather than teleport destinations. These are purpose-built bounded models, not a general-purpose rigid-body solver.

- [x] Level 21 — Ragnarok Sanctum: authored Nordic Realms Dive 3 layout, ordered fjord runes and sonar-revealed sky rune, attract gravity anchor, World Root movement into its linked cradle, sanctum wheel/prism beam, hidden aurora seal, player-indexed dawn/dusk role plates with a live co-op output, solo-only fallback activation, persistent fallback switch and transient occupancy reset on resume, Frost Jötunn guardian and timed rune-heart weakness station.
- [x] Echo 1–7 puzzle movement and routing: bonus objects use continuous swimmer push and attract/repel fields through the shared movable-object solver, with authored bounds, solid-platform collision and stop-based cradle-state detection. Echo light networks use bounded geometric ray tracing with orientation-dependent mirror reflection, receiver activation and platform occlusion; overlapping conditional currents combine as capped vector forces. The seven authored Echo courses and distinct empowered guardian rule engines remain subject to visual/gameplay and source-parity acceptance.

### Known simplifications

- Level 5 and Level 6 current zones apply the authored player flow after their corresponding sluice/valve is opened.
- Level 6's authored static layout has no one-way platforms. Its badge has been placed on the broad solid colossus-court floor to preserve a reachable campaign badge.

### Not yet ported / partial parity gaps

The checklist below separates genuinely missing source features from systems that already have a partial or substantial Pygame implementation. “Not ported” means the source behavior is not present in the Python runtime; “Partial” means a first slice exists but does not yet cover the reference scope. Do not remove an item merely because a related mechanic exists in one level.

#### Cross-cutting source features

- [x] **F-03 Sound radar.** Pygame now has independent, persistent Sound Radar and Sonar Captions options (both default on); revealed hidden-device returns produce distance-scaled stereo ticks and direction/distance HUD captions. Off-screen revealed targets are pinned to the nearest screen edge for three seconds. Captions remain active with Sound Radar off or sound effects muted. Legacy saves migrate both options to enabled. Regression tests cover settings migration, caption bearings/ranges, edge clamping and positional event dispatch.
- [x] **F-05 The Surface — intentional Pygame-only extension.** See the single canonical contract under *Port-only features* above. This is not a source-parity gap; runtime and desktop/browser acceptance remain separate from PP-6 documentation completion.
- [ ] **F-06 Ecosystem puzzles — partial.** The shared field evaluators (`ecosystem_fields.py`), predator/prey (`predator_prey.py`, `predator_prey_runtime.py`) and the Level 2 school (`school_runtime.py`) exist; no campaign predator roster exists. The remaining implementation items are in *Remaining implementation work*.
- [ ] **Source-vs-Python feature audit.** Review the active JavaScript runtime and authored data against the Pygame implementation by subsystem (player/physics, input, UI, audio, puzzle/environment, progression, persistence and encounters). Record any additional concrete behavioral differences here with a source file/feature reference before treating parity as complete.

#### Persistence and encounter continuity

- [x] **Import JavaScript live gameplay state — Strict partial subset.** SaveManager v1–v3 campaign/Echo/Convergence snapshots convert only when shared player/world fields are valid, the source puzzle is pristine, no enemies/projectiles/bosses are active, and no unsupported breath/pressure/shade state is present. Co-op, missing/ambiguous player-count metadata, and progressed puzzle/encounter state are rejected with an actionable profile-only fallback instead of silently downgrading or resetting gameplay. Collectible IDs are checked against the authored Pygame stage. Profile and resume persistence uses rollback across the separate stores. Full per-level puzzle, encounter, environmental-system and co-op adapters plus end-to-end parity acceptance remain outstanding.
- [x] **Resume Echo guardian encounters without restarting AI.** Validated, bounded snapshots now preserve guardian position/health/phase, movement and dash state, rule-specific timers/markers/history, private RNG state and in-flight guardian projectiles for Echo 1–7 and The Convergence. Restore rebuilds the guardian from authored stage data and applies runtime state without replaying encounter-start effects. Automated and manual end-to-end acceptance remains pending.

#### Acceptance and parity verification

- [ ] Complete end-to-end playthroughs of Levels 1–21 and source-parity reviews across the campaign.
- [ ] Complete end-to-end playthrough and visual acceptance for all seven campaign guardian encounters.
- [ ] Complete end-to-end playthrough and visual/gameplay acceptance for Echo 1–7 and The Convergence, including bonus guardian source-parity review.
- [ ] Full source-vs-Python movement, combat, puzzle, audio, accessibility, UI, save/restore and progression parity review.
- [ ] Run the committed pytest suite, desktop Pygame acceptance and Pygbag build/browser acceptance on the same commit; record exact commands and outcomes below.

#### Explicitly not a port defect

- Online multiplayer is out of scope; the port targets local same-device co-op.
- Level 18’s four pressure domes use the source-authored conditional device states; they are powered by the completed intake/engine puzzle sequence rather than treated as permanently unpowered optional zones.

### Bonus-content port boundary

The seven Echo level builders, seven Echo guardian rule engines and Primordial Convergence arena/attack cycle are now an internal `orca_game.bonus` subpackage. `orca_game.bonus_runtime` adapts its plain-data definitions to the typed Pygame world, puzzle, projectile and encounter models. Echo objects now move continuously under swimmer push and gravity fields, while light networks are geometrically traced through mirrors to receivers and occluded by platforms; overlapping currents are combined with a bounded vector result. The normal title/realm/stage flow launches Echo 1–7 only after all 21 campaign badges have been collected, and unlocks Convergence after all seven Echo guardians are cleared. Campaign badge IDs, Echo guardian clears and Convergence completion persist in versioned progression saves. Mid-encounter Echo guardian AI and in-flight guardian projectiles now resume from validated snapshots; full visual/gameplay acceptance and source-parity verification remain outstanding.

## Other documents
`README.md` (setup, run commands and shortcuts). The former `PORTING_GUIDE.md`, `MIGRATION_STATUS.md`, `JAVASCRIPT_LIVE_SAVE_IMPORT.md` and `ENCOUNTER_VISUAL_ACCEPTANCE.md` were merged into this file. If any document contradicts this file or the code, fix the document.
