# AGENTS.md — Python/Pygame port

Scope: everything under `ports/pygame/`. The root `AGENTS.md` rules still apply (code wins over docs, never claim an unrun test passed, small commits). The JavaScript game in `src/` is the **behavioural reference**: its requirements live in `src/AGENTS.md` and `src/<module>/AGENTS.md`. This file records, per JS module, where the port implements it, what differs, and what is port-only. It is the single agent file for the port; the bonus package keeps `orca_game/bonus/AGENTS.md`.

Reviewed 2026-12-18 against `main`: version constants (`SAVE_VERSION` 13, `RESUME_VERSION` 1, `PORTABLE_FORMAT_VERSION` 1), the live-import adapter, the Level 2 platform and PP-7 subsystem comparison were checked in code. The static parity audit is complete (three passes, 2026-12-19) and recorded in [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md); PP-9 through PP-12 implementation work is complete on merged feature branches; PP-12 visual acceptance remains pending. PP-13 adds focused enemy/guardian rendering-state regression coverage, with automated execution and desktop/browser visual acceptance pending. PP-14 adds Badge Collection and Journal presentation regression guards (merged PR #461); execution and visual acceptance remain pending. PP-15 records the repeatable runtime acceptance gates in [PP15_RUNTIME_ACCEPTANCE.md](PP15_RUNTIME_ACCEPTANCE.md); the Pygame CI workflow now includes a Pygbag package-build smoke job, but that is not browser runtime acceptance. PRs #247 and #249 are merged. The latest uploaded full-suite report (generated 2026-12-18 11:35:56 UTC against merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05`) records 1,645 passed, zero failed, zero errors and 8 skipped out of 1,653 tests. Automated test evidence, desktop play, Pygbag/browser and accessibility acceptance remain separate gates.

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
- CI workflows in `.github/workflows/`: `python-port.yml`, `pygame-port.yml`, `bonus-port.yml`. The Pygame workflow runs pytest and a separate Pygbag packaging build; check the current Actions run before reporting either as passed.

## Module map and parity status
Left column is the JS module; the requirements are in its `AGENTS.md`.

| JS module | Port implementation | Status and known differences |
|---|---|---|
| `main.js`, `game-state.js`, `game-config.js` | `main.py`, `app.py`, `game.py`, `config.py` | Canvas 960×540, 60 fps, camera lead 0.36, level-start invulnerability 0.9 s match. Authored campaign levels are 4,800 px wide in both runtimes (JS `AUTHORED_SEGMENT_WIDTH`; the 24000 `worldWidth` is only the fallback for non-puzzle layouts). Starting lives are 3 (`Game.lives`), capped at 99. Difficulty is `easy`/`hard` only, as in the JS records. |
| `engine/` | `physics.py`, `camera.py`, `config.py` | Only the fixed-step idea is shared; the JS generic engine is unused by the game and has no port. |
| `input/` | `controls.py`, `display_scale.py` | Both divers have independent keyboard/touch bindings; Player 2's default keyboard layout now matches the source arrows/Enter/keypad actions, and the Norn's Shade record/play shortcuts are wired for both divers. Existing default-layout saves migrate to the source-compatible keys. **Port-only:** per-action key remapping and separately calibrated touch layouts for each co-op player. |
| `player/` | `models.py`, `physics.py`, `sprites.py`, `sprite_manifest.py`, `svg_spritesheet.py` | Orca, Raccoon, Octopus and Fox sheets copied unchanged; keys 1–4 select. Source swim acceleration, drag, current bonus and facing are ported. Power-ups sea-berry, golden-krill, bubble-shell and double-shot exist (`Game._apply_power_up`). |
| `progression/` | `game.py`, `save_data.py`, `presentation.py`, `journal.py` | Lives, score, checkpoints, badges, Echo unlock and Orcalord unlock exist. Orcalord permanently unlocks after hard clears of all 21 campaign levels; hard-clear IDs and the unlock flag persist in progress saves. Journal and atlas expose unlock state. Journal has 22 stable creature/guardian IDs. |
| `save/` | `save_data.py`, `save_transfer.py`, `resume_data.py`, `import_transaction.py`, `javascript_live_import.py` | Port progress is `SAVE_VERSION` 13; portable JSON (`PORTABLE_FORMAT_VERSION` 1, Ctrl+I/E); resume snapshots (`RESUME_VERSION` 1). EP-6 maps JS SaveManager v1–v3 primary-player snapshots, supported puzzle progress by authored ID, regular enemy and campaign guardian entities, projectiles, and Echo/Convergence guardians into existing validated resume DTOs. Co-op follows the JS restore contract: `playerCount` recreates Player 2 and realigns them beside Player 1 because the standard JS save omits Player 2; an optional explicit partner snapshot is also mapped. All currently authored companion actors (Levels 10–12) are mapped with position/mode/task/owner state; Level 2 and Level 11 school anchor/lure state, Level 13 breath timers, Level 18 pressure-depth state, Level 19 Norn's Shade recordings, Level 17 `smoker-pulse` phase state, Echo 3 `void-tide` and Echo 6 `deep-pressure-pulse` phase cursors are also translated into validated Pygame resume DTOs. Current JavaScript puzzle data does not author per-school member rosters, so member/scatter import is not an active authored-save gap. Other authored school anchors, unmatched Echo-stage phase IDs, predator/prey state outside its Level 2 adapter, legacy hostile projectiles without a source identity remain ambiguous when both a guardian and a firing enemy are active; new JavaScript snapshots preserve the firing enemy/guardian ID and route each projectile to its matching Pygame runtime. Unmatched IDs still fall back without replacing existing resume data. JS RNG state is not saved; imported encounters use a deterministic snapshot-derived Pygame RNG seed. |
| `ui/` | `presentation.py`, `hud.py`, `renderer.py`, `world_map.py`, `level_introductions.py`, `journal.py`, `narration.py` | Title/atlas/map, introductions, icon HUD, Journal and Badge Collection exist. Palettes, cosmetics, swim trails and victory celebrations exist in both runtimes. **Port-only:** screen-reader narration and Braille output (native backends, system speech and browser Web Speech). |
| `enemies/` | `enemies.py`, `bosses.py`, `enemy_sprites.py`, `boss_sprites.py`, `bonus/bosses.py`, `bonus_runtime.py` | 15 regular enemy types and 7 campaign guardians use source stats and patterns; Echo guardians run the seven fight rules (tide-cycle, echo-recall, void-veil, thorn-regrowth, mirror-ward, pressure-wake, rune-sequence) and the Convergence has its seven-motif cycle. Guardian resume snapshots are validated and bounded. |
| `worlds/` | `world.py`, `puzzle.py`, `level_five.py` … `level_twenty_one.py`, `light_beams.py`, `environment.py`, `movable_objects.py`, `moving_platforms.py`, `ecosystem_fields.py`, `predator_prey.py`, `predator_prey_runtime.py`, `school_runtime.py`, `tide_trials.py`, `sonar_radar.py`, `bonus/` | Levels 1–21, Echo 1–7 and The Convergence are playable (Level 18 included). Puzzles are per-level Python modules plus shared primitives; each JS puzzle change still needs a matching hand-edited port change, with PP-5 drift checks for device IDs, required states, named sequences and selected sonar ranges. Ecosystem fields and predator/prey follow the authored JS contracts and are implemented (F-06); Level 2 route and ecosystem behaviour still require desktop/browser acceptance. Sound Radar and captions are ported (F-03). Daily Tide Trials are ported. Deep Sea Trench Levels 7–9 now use 0.72 ambient darkness, source-authored player/spore/scenery lights and platform-occluded visibility windows (PP-12); visual tuning/acceptance remains pending. The Surface is an intentional Pygame-only Arctic traversal extension (F-05; contract below), not a parity gap. |
| `audio/` | `audio.py` | Source-authored gameplay, seven campaign-boss, seven Echo-remix and Convergence tracks; source half-beat melody/bass scheduling; campaign/Echo adaptive motifs with authored device values and completion cadences; multi-note Orca calls; complete multi-note SFX/victory fanfare and positional sonar ping with source gain staging; independent persisted music/effects settings. |
| `assets/` | `ports/pygame/assets/` | Copies of the JS sheets; boss and enemy sheet loaders are shared and cached. |

## Port-only features (no JS counterpart; JS AGENTS files do not apply)
- **The Surface (F-05) — canonical contract.** This is an intentional Pygame-only Arctic traversal extension; the JavaScript source defines under-ice breath zones but no surface crossing, breach, re-entry or spyhop behavior, and no source parity is expected. `CampaignLevel.surface_profile` opts a level into the feature; authored custom-level documents serialize this profile with `schema_version: 1`. Arctic campaign Levels 13–15 use a waterline at Y=70 and five openings aligned to the existing under-ice breath pockets; non-Arctic levels and Tide Trials do not opt in. Solid ice blocks upward crossings outside openings. Crossing upward through an opening requires the profile minimum vertical speed and starts a bounded ballistic arc with air gravity, surface drag and maximum airtime; return to the water is allowed only through an authored opening, while solid ice blocks other re-entry. Low-speed held-up contact at an opening supports spyhop, with camera look-ahead while breaching or spyhopping. Breath/grace/damage timers and surface airborne/spyhop state are per diver; resume snapshots validate and restore bounded state for one or two divers, and recovery resets the affected diver. The authored profile validates finite tuning, positive opening dimensions and a maximum of 16 openings. This feature is not imported from JavaScript active-run saves.
- **Narration/Braille**, key remapping and touch layout calibration (above).

## Known gaps (reviewed 2026-12-18)
1. Level 2's flee-light route and Level 11's school/current route have matching runtime code; their remaining status is hands-on desktop/browser acceptance.
2. Source-authored anchor/route schools on campaign Levels 1 and 3 and Echo 1 and 4 now use `AuthoredSchoolRuntime` for movement, rendering, active-run import and validated checkpoint persistence. Level 2 and Level 11 school adapters remain in place. No per-school member/scatter roster is currently authored by the source.
3. Echo/Convergence regular-enemy live import and checkpoint persistence are on `main` (PR #242); PR #243 fixed the reported snapshot, restore-difficulty and school-timestep regressions. PR #249 fixed the three Player 2 interaction regressions in the subsequent report. The latest uploaded full-suite report, generated against PR #249's merge commit, records 1,645 passed, zero failures/errors and 8 skipped out of 1,653 tests. Campaign companion actors are currently authored only on Levels 10–12, which are mapped. The current source uses one timed Seedshot target, not multiple simultaneous shootable-device timers. Campaign boss creation currently fixes `vy=0`, `teleportCooldown=0`, `bonus=null`, and the authored dimensions match the Pygame definitions; non-default values remain guarded by fallback checks.
4. PP-5 now exports and checks the full authored source contract: campaign geometry, school/companion contracts, campaign and Echo light-network bindings, all guardian gameplay tuning and the Level 17/Echo 3/Echo 6 phase records. CI regenerates the source fixture on every relevant port or JS data change.
5. PP-7's static subsystem audit and the base-track, note-scheduling, adaptive-motif, SFX/victory-fanfare/sonar-ping, Orca-call, Player 2 control and Norn's Shade key-dispatch fixes are recorded in [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md) and merged PR #247. PR #249 is also merged and resolves the three Player 2 interaction failures. The latest uploaded full-suite report passes (1,645/1,653; 8 skipped); no separate GitHub Actions run is recorded. Full-level playthroughs, guardian visual acceptance, desktop input/audio, Pygbag runtime and accessibility acceptance remain open.

## Verification record
- Latest uploaded full-suite report: **2026-12-18 11:35:56 UTC**, tested commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05` (PR #249 merge), **1,653 tests: 1,645 passed, zero failures, zero errors and 8 skipped**.
- PR #249 merged at 11:35 UTC. The report confirms that the three remaining Player 2 interaction regressions from the preceding 1,652-test report are resolved. PR #247's audio and co-op parity changes are also included in the tested mainline history.
- The report-upload commit is `9fa07c00e090859334a7537c9e1a16836c23e5e4`; it updates the report artifacts after the tested merge commit. No separate GitHub Actions run/status is recorded for the tested commit.
- No desktop Pygame playthrough, Pygbag build/browser run or visual/accessibility source-parity acceptance is recorded.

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
Implementation packages only. Full playthroughs, guardian visuals, desktop input/audio and Pygbag acceptance are listed separately under *User trying out*. Reviewed 2026-12-18: PP-7 fixes are merged in PR #247 and the Player 2 interaction follow-up is merged in PR #249. The latest uploaded full-suite report is green; no separate GitHub Actions result is recorded. The report baseline and verification limits are in *Verification record*.

**How to use a package.** One package = one branch/PR that an agent can finish alone. Change its status line in the same PR and remove a package only when its acceptance holds on a green CI run with a fresh uploaded report. Sizes: S ≈ a day, M ≈ several days, L ≈ a week or more.

| ID | Package | Size | Status |
|---|---|---|---|
| PP-0 | Green-suite gate | S | Latest uploaded report green (1,645/1,653; 8 skipped) on PR #249 merge commit; separate Actions status not recorded |
| PP-1 | Score-based extra life | — | implemented (included in the latest 1,653-test report) |
| PP-2 | Orcalord unlock, persistence, banner | — | implemented (included in the latest 1,653-test report) |
| PP-3 | Active-run JavaScript import: remaining state | — | implemented for current source-authored state; automated regression coverage is included in the latest report; end-to-end import acceptance remains open |
| PP-4 | F-06 ecosystem completion | — | implemented; no campaign predator/prey roster is authored in JavaScript |
| PP-5 | Puzzle-data parity guard | — | implemented: 21 campaign layouts, puzzle requirements, actor contracts, light bindings, all 15 guardian definitions and three timed phase records guarded against live JS source |
| PP-6 | The Surface contract | — | complete: Pygame-only, no JS parity |
| PP-7 | Source-vs-Python feature audit | M | static audit complete (three passes through 2026-12-19); only the desktop/browser comparison is open |
| PP-8 | `GTA6` cheat-name unlock and `cheatUnlocked` | — | implemented: profile submission, separate access state, badges/Echo/Convergence unlock, save v13 migration and JS import; hard clears remain genuine |
| PP-9 | HUD next-life score meter | — | implemented: score chip narrates the next 10,000-point life milestone and renders a gold progress bar; no save change |
| PP-10 | Per-level best-time records | — | implemented: fastest finite completion time, optional save field, JS import and portable persistence; regression coverage added |
| PP-11 | Breath/pressure validation-bound parity | S | implemented: finite in-zone geometry, unique bounded pockets/domes, source settings limits and matching pressure recovery default; regression coverage added |
| PP-12 | Deep Sea Trench darkness and lantern lighting | M | implemented in merged PR #459; automated and desktop/browser visual acceptance remain pending |\n| PP-13 | Enemy and guardian rendering parity regression guards | S | implemented: source-equivalent enemy state rows, seven-world tint boundaries, guardian phase timing and Echo/Convergence sprite identities are covered by focused tests; execution and visual acceptance pending |\n| PP-14 | Badge Collection and Journal presentation regression guards | S | implemented in merged PR #461; automated execution and desktop/browser visual acceptance remain pending |\n| PP-15 | Runtime acceptance evidence and repeatable runbook | S | documented in PP15_RUNTIME_ACCEPTANCE.md; desktop/browser and accessibility checks are not yet performed |

### PP-0 — Green-suite gate
The latest uploaded report (`test-reports/REPORT.md`, 2026-12-18 11:35:56 UTC) records **1,645 passed / 1,653 tests**, zero failures, zero errors and 8 skipped on merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05` (PR #249). This report includes the merged PR #247 audio/co-op parity work and PR #249's Player 2 interaction fixes. No separate GitHub Actions workflow result is recorded for the tested commit; retain the uploaded report as the current test evidence. Do not mark desktop or browser acceptance complete based on this report. No `xfail` without a package ID in its reason.

### PP-1 / PP-2 — done; nothing to implement
Score milestones (`Game.add_score`, one life per crossed 10,000 boundary, cap 99, no new save field) and the Orcalord unlock (`SAVE_VERSION` 13 stores `hard_completed_levels` and `orcalord_unlocked`; banner on the title, atlas and Journal; JS profile import preserves the flag) are implemented. The `orcalord-arena` platform stays non-playable because the JS source has no Orcalord fight.

### PP-3 — Active-run JavaScript import: remaining state
Source of truth: `orca_game/javascript_live_import.py`. Unsupported or ambiguous runtime state returns a profile/progression-only fallback without replacing existing resume data. Already mapped: puzzle device/object state by stable ID, authored sequence cursors, Level 14 floe angles/water levels, Level 10 kelp growth, plate dwell, Level 1 Seedshot timer, Level 17 smoker phase, Echo 3/6 phases, school actors on Levels 1–3, Level 11 and Echo 1/4, the three authored companion actors (Levels 10–12), all 15 regular enemy types, projectiles with firing-entity identity, campaign guardians, Echo/Convergence guardians with deterministic snapshot-derived RNG, Level 13 breath, Level 18 pressure depth, Level 19 shade traces and the documented JS co-op restore rule. This branch adds Echo/Convergence regular-enemy and enemy-owned-projectile restore through the existing `WalkerSystem`, plus validated checkpoint capture/restore under `echo_walkers`.
- **3a. Authored school actors.** Implemented on this branch for campaign Levels 1 and 3 and Echo 1 and 4 using a shared bounded route/follow actor; Level 2 and Level 11 remain handled by their existing specialized actors. Active-run import and checkpoint state now preserve the anchor. Member-level scatter is not authored by the current source, and unsupported member/scatter payloads continue to trigger safe profile-only fallback.
- **3b. Multiple temporary-device timers.** The current campaign source authors only the Level 1 Seedshot timer; there is no authored level with multiple simultaneous shootable devices. The current single-timer mapping covers authored campaign data. Extend the DTO only when the source adds a second timed shootable device.
- **3c. Additional campaign guardian fields.** The current `createBoss` initializes `vy=0`, `teleportCooldown=0` and `bonus=null` for campaign guardians; authored dimensions match the Pygame definitions. These are explicit source invariants, not active parity gaps. Keep strict fallback checks for any future non-default value instead of persisting fields that current campaign bosses never use.
- **3d. Echo stages with regular enemies or enemy-owned projectiles.** Implemented on this branch: the existing walker runtime is initialized against each Echo world's spawn geometry with its source campaign level number for enemy tuning; live import routes enemy shots to it, and `echo_walkers` is validated and persisted in Pygame resume snapshots. All eight stages have parametrized regression coverage; CI is pending.
- **3e. Companion actors outside Levels 10–12.** The current JavaScript source authors companions only on Levels 10, 11 and 12; all three IDs are mapped. No additional companion adapter is currently required.
Source limits: the standard JS save omits Player 2 and JS `Math.random` state; old hostile-projectile snapshots without firing-entity identity remain ambiguous when a guardian and a firing enemy are both active. Those cases intentionally fall back. The campaign currently authors no predator/prey roster.
**Acceptance.** Each adapter must restore supported snapshots exactly and reject unknown IDs, out-of-range values and ambiguous snapshots. Keep fixtures JSON-based so Python tests do not require Node; add a captured SaveManager fixture when one can be produced from the source runtime.

### PP-4 — F-06 ecosystem completion
Implemented: shared field evaluator, Level 2 school integration, simultaneous tagged fields with occlusion, combined lure and flee-light through the shared evaluator, custom-level predator/prey lifecycle, and validated Level 2 campaign ecosystem resume state. The JavaScript campaign authors no predator/prey roster, so there is no campaign roster to invent or port. Remaining checks are source-data drift coverage (PP-5) and desktop/browser acceptance.

### PP-5 — Puzzle-data parity guard: remaining coverage
Implemented: `tools/export-puzzle-data-parity.mjs` exports a versioned source fixture from `level-data.js`, `puzzle-data.js` and `bosses.js`; CI regenerates it before pytest and runs the same checks against current JS source. Tests cover **5a** every source-authored platform, hazard, decoration and enemy spawn on campaign Levels 1–21 (allowing port-only extra geometry); **5b** campaign/Echo school routes, the Level 11 entity-group roster, all three companion task contracts, campaign mirror/receiver device references and exact Echo/Convergence light-network data; **5c** gameplay tuning for all 15 guardians, defeat duration and the exact Level 17/Echo 3/Echo 6 phase timing records. Echo 1–7 and Convergence puzzle device IDs, required states and ordered sequences are also guarded. The exporter normalizes checkout line endings before Git-blob hashing. Node is needed only to refresh the fixture; the Python test suite remains Node-free.

### PP-6 — complete
Documentation only; see *Port-only features*.

### PP-7 — Source-vs-Python feature audit
Static audit complete (three passes, last 2026-12-19); no further static review is pending. Its differences are PP-8 to PP-12; results and method are in [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md). Pass 1 (PR #247/#249) fixed the audio, motif, Orca-call, Player 2 default-control and shade-key deltas. Pass 2 (2026-12-18) compared constants and data by script: game config, physics, damage and power-ups, difficulty presets, all 15 regular enemies, all 7 campaign and 8 bonus guardian definitions and 9 generated Tide Trials match the JavaScript values; it found three implementation differences, now PP-8 to PP-10. Pass 3 (2026-12-19) matched all 15 enemy attack/AI definitions, every used guardian pattern, breath/pressure/shade constants and the Tide Trials, and found two more differences, now PP-11 and PP-12. **Open work:** a desktop/browser comparison of trajectories, collision windows and visuals. Record each observed difference with the JS file, the port file and the commit, and add a package if it needs code.

### PP-8 — `GTA6` cheat name — implemented
Submitting the profile name `GTA6` (case-insensitive) from Character & Profile enables the cheat, grants all 21 campaign badges, unlocks every campaign node, and separately unlocks The Convergence. Campaign and Echo access are represented independently from completion: `completed_levels`, `hard_completed_levels` and `echo_cleared` are not modified, so the cheat cannot fabricate clear records or satisfy the Orcalord Hard-clear requirement. `cheat_unlocked` is validated and persisted in save version 13; version 12 and earlier saves migrate it to false. Portable Pygame transfers preserve the flag, and JavaScript SaveManager v1–v3 profile imports map the top-level `cheatUnlocked` boolean. Regression tests cover activation, campaign/Echo/Convergence access, save migration, portable round-trip, JS import and the genuine-hard-clear boundary.

### PP-9 — HUD next-life meter — implemented
The score chip retains its star icon and formatted score value. Its semantic label now reads `SCORE: {score:,} · NEXT LIFE: {remaining:,} pts`. `score_life_meter` derives remaining points and progress from the shared `SCORE_LIFE_THRESHOLD` constant used by `Game.add_score`; the score chip renders a 2 px gold progress bar over the dark teal remainder track, inset 3 px from each side. At exactly 10,000 points progress resets to zero and the next-life distance is 10,000. No save schema or scoring behavior changed.

Regression tests cover progress and remaining values at 0, 4,999, 9,999, 10,000 and 25,000, and confirm the meter resets after crossing a life milestone. The tests and renderer change were authored but have not yet been executed in this environment.

### PP-10 — Per-level best-time records — implemented
Campaign completion records now retain `best_time` in seconds, initialized to `null` and updated to the fastest finite non-negative elapsed time on every completion. The save validator accepts the field when absent (older saves), `null`, or a finite non-negative number; malformed values are rejected. JavaScript SaveManager v1–v3 `records[mode][level].bestTime` values are imported as the fastest available time across Easy/Hard, and Pygame portable JSON round-trips the field without a schema bump. Regression coverage includes fastest-time updates, JS mode aggregation, malformed values, portable transfer and older records without a time. Display remains optional.

### PP-11 — Breath/pressure validation-bound parity — implemented
`BreathSystem` now requires finite positive zone geometry, 1–32 uniquely identified positive-area pockets wholly contained by the zone, positive refill, a warning threshold below max air, and grace/damage intervals of at least 1.0 second. `PressureDepthSystem` applies equivalent finite/contained geometry checks to 1–12 uniquely identified domes, requires positive exposure/recovery rates, a warning threshold below max exposure, and the same minimum 1.0-second grace/damage intervals. The pressure recovery default is aligned with JavaScript at 32 units/second. Seconds remain the Pygame API units; custom-level profile validation now applies the same strict thresholds and collection caps. No campaign tuning or save schema changes were made.

Regression tests cover rejected setting and geometry bounds, exact 1.0-second and 32/12 collection limits, 33/13 rejection, and the aligned pressure default. Automated execution and all-21-level runtime loading remain unverified in this environment.

### PP-12 — Deep Sea Trench darkness and lantern lighting — implemented in merged PR #459
Self-contained specification (derived from `BioluminescenceSystem.js`, `levels.js` and `LevelRenderer.js`; the JavaScript source is not needed). Visual only: no gameplay, save or scoring effect. Applies to levels 7, 8 and 9 (Deep Sea Trench); every other level has no darkness.

**Level configuration (per level 7–9):** `enabled` true, `ambient_alpha` 0.72, `player_radius` 184, `spore_radius` 96, plus these authored sources (world coordinates; `x`, `y` = light centre, kind is a label only):

| Level | id | x | y | radius | kind |
|---|---|---|---|---|---|
| 7 | trench-glowfish-west | 520 | 300 | 138 | glowfish |
| 7 | trench-glowfish-east | 2360 | 270 | 152 | glowfish |
| 7 | trench-glow-sponge | 4210 | 250 | 116 | sponge |
| 8 | abyss-glowfish-west | 960 | 315 | 142 | glowfish |
| 8 | abyss-glow-crystal | 2300 | 300 | 126 | crystal |
| 8 | abyss-glow-sponge | 4200 | 250 | 118 | sponge |
| 9 | rift-glowfish-west | 1250 | 315 | 144 | glowfish |
| 9 | rift-glow-crystal | 2460 | 280 | 132 | crystal |
| 9 | rift-glowfish-east | 3830 | 300 | 148 | glowfish |

**Per-frame light list (order matters, hard caps):** `MAX_LIGHTS` 12, `MAX_PLAYER_LIGHTS` 2, `MAX_AUTHORED_LIGHTS` 8, `MAX_RADIUS` 280.
1. Up to two player lanterns: for each living player in order, centre = player centre (`x + w/2`, `y + h/2`), radius = `clamp(player_radius, 1, 280)` (fallback 176 when not finite), id `player-lantern-{n}`. Dead players give no light.
2. Authored sources in order, only finite `x`, `y`, `radius > 0`, at most 8, radius capped at 280.
3. Then spores: each live player seedshot projectile (kind `seedshot`, not consumed, alive) while the list is under 12; centre = projectile position, radius = `clamp(spore_radius, 1, 112)` (fallback 92).
Ambient alpha = `clamp(ambient_alpha, 0, 0.82)` (fallback 0.66 when not finite); if it is 0 or there are no lights, draw nothing. Light obstacles are the level platforms, keeping only those with finite `x, y, w, h`, `w > 0`, `h > 0` and `blocksLight != false`.

**Visibility polygon per light (`traceLightVisibility`):** radius `r = min(280, radius)`. Start with 32 evenly spaced angles `i/32 × 2π`. For every obstacle corner add three angles: the corner angle from the light, −0.0001 and +0.0001. Sort angles ascending. For each angle cast a ray from the light centre; its distance is `r`, reduced to the nearest hit among all obstacles (slab ray-rectangle test, epsilon 1e-6; a ray starting inside a rectangle, or hitting only at distance ≤ epsilon, counts as no hit). The polygon vertex is `centre + direction × distance`. Fewer than three vertices means the light is skipped.

**Drawing (after the world and entities, before the HUD):** a viewport-sized layer filled with `rgba(1, 7, 24, ambient_alpha)`. For each light that overlaps the screen (centre ± radius intersecting the viewport): clip to its visibility polygon (camera-offset), then erase a circular radial gradient from the centre to `radius` with alpha stops 1.0 at 0, 0.88 at 0.72 and 0.0 at 1.0 (erase, i.e. destination-out). Blit the layer over the frame. Finally outline every level hazard rectangle in `rgba(235, 246, 255, 0.24)` with a 2 px line so hazards stay faintly visible in the dark (shape, not colour, carries the cue). In Pygame, build the darkness layer as an `SRCALPHA` surface and erase with a per-light alpha mask (precompute the radial alpha table per radius; apply the polygon clip as a polygon mask), and keep the per-frame cost bounded by the 12-light cap.

**Port changes:** add a `bioluminescence` block (with the sources above) to the level data for levels 7–9 and to the PP-5 fixture; add the light list, visibility polygon and darkness draw as a visual-only module with unit tests for the light caps and ordering, radius and ambient clamps, ray/rectangle visibility (a platform blocks light behind it; `blocksLight: false` does not) and an unchanged game state hash with darkness on or off. The existing decoration glows in `environment.py` remain for decoration kinds only and must not replace the darkness mask.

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

##### F-06 predator/prey ecosystem — acceptance only

The shared field evaluator, Level 2 school integration, custom-level predator/prey lifecycle and validated campaign ecosystem checkpoint state are implemented. Remaining hands-on checks:
- Play Level 2 on desktop and browser: test the lamp switch, creature-plate dwell/latching and route stability; confirm the coral-baffle shadow remains legible without obscuring the glowfish route.
- Play simultaneous/competing field scenarios and verify occlusion, steering, collision, recovery, pursuit, prey evasion, refuge behavior, speed limits and world bounds.
- Test combined lure/flee-light activation and response-tag filtering during the complete predator/prey encounter.
- Save and resume during the relevant encounter; verify field controls, puzzle latches and creature/object references remain valid and transient acceleration is recomputed.

Source-data drift checks belong to PP-5; matching-runtime behavior comparison belongs to PP-7. See the [authored behavior contract](../../project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md) and [Python/Pygame design contract](../../project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md) for detailed requirements.

#### Runtime, presentation and accessibility
- Retest previously reported presentation/interaction defects on the current build: interaction/gear prompts obscuring coral decoration in Levels 1–3; the Level 4 Forecourt statue mirror interaction becoming stuck after pressing `E`; Journal creature-icon/text overlap; and Badge Collection count consistency. These are retest items, not confirmed current-build failures; update this list with the observed result.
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
- [x] Expedition Journal: 22 stable creature/guardian IDs across seven realms, nearest-target sonar discovery, field notes and source references, per-realm progress/pod-marking rewards, Orcalord unlock status, accessible keyboard navigation, and persistent versioned saves with migration from older formats (current `SAVE_VERSION` is 13).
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
- [x] Audio system: source-authored gameplay and guardian music, seven Echo remixes, Convergence finale, adaptive campaign/Echo puzzle motifs, multi-note SFX and Orca calls; original synthesized SFX for combat, pickups, damage, checkpoints, calls, sonar, seedshots and guardian encounters; adaptive notes on puzzle-device state changes; Level 7 acoustic-return playback; independent persistent music/effects settings and pause/resume handling. Audio uses generated waveforms and requires no copied sound assets; optional equal-power stereo panning for sound effects from normalized pan values or source/listener world positions, with centered mono fallback. Regression coverage checks pan clamping, equal-power gains and event dispatch. Audio uses generated waveforms and requires no copied sound assets.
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
- [x] **F-06 Ecosystem puzzles.** The shared field evaluators (`ecosystem_fields.py`), Level 2 school and custom-level predator/prey systems are implemented; Level 2 campaign ecosystem state is validated and persisted. The JavaScript campaign authors no predator/prey roster. Level 2 route acceptance remains a separate desktop/browser gate.
- [x] **PP-7 static source-vs-Python feature audit.** Compared the active JavaScript runtime and authored contracts with Pygame by subsystem (player/physics, input, UI, audio, puzzle/environment, progression, persistence and encounters). Confirmed differences and their exact source/port references are recorded in [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md). This checks off the audit inventory only; the listed audio/control deltas and runtime acceptance gates remain open.

#### Persistence and encounter continuity

- [x] **Import JavaScript live gameplay state — validated supported subset.** SaveManager v1–v3 campaign/Echo/Convergence snapshots map supported player/world fields, authored puzzle and environment state, school/companion state where a Pygame runtime exists, regular enemies/projectiles, campaign guardians, Echo/Convergence guardians, breath/pressure/shade state and the documented co-op rule. Unsupported school member/scatter payloads, unknown IDs, invalid ranges and ambiguous legacy hostile-projectile ownership return an actionable profile/progression-only fallback without replacing an existing resume. Echo/Convergence regular enemies now use the shared walker adapter and are persisted in `echo_walkers` on this branch. JavaScript omits Player 2 and RNG state; Pygame recreates the partner beside Player 1 and derives a deterministic encounter seed. End-to-end parity acceptance remains separate.
- [x] **Resume Echo guardian encounters without restarting AI.** Validated, bounded snapshots now preserve guardian position/health/phase, movement and dash state, rule-specific timers/markers/history, private RNG state and in-flight guardian projectiles for Echo 1–7 and The Convergence. Restore rebuilds the guardian from authored stage data and applies runtime state without replaying encounter-start effects. Automated and manual end-to-end acceptance remains pending.

#### Acceptance and parity verification

- [ ] Complete end-to-end playthroughs of Levels 1–21 and source-parity reviews across the campaign.
- [ ] Complete end-to-end playthrough and visual acceptance for all seven campaign guardian encounters.
- [ ] Complete end-to-end playthrough and visual/gameplay acceptance for Echo 1–7 and The Convergence, including bonus guardian source-parity review.
- [x] Static source-vs-Python subsystem review for movement/physics, input, UI, audio, puzzles/environment, progression, persistence and encounters (PP-7; findings and follow-up fixes in PR #247).
- [ ] Runtime parity acceptance: complete campaign/Echo/Convergence playthroughs, compare guardian and player visuals, verify desktop/browser input and audio, and test accessibility with supported assistive technology.
- [x] Uploaded full-suite pytest report for merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05`: 1,645 passed, zero failures/errors and 8 skipped (1,653 total; report generated 2026-12-18 11:35:56 UTC).
- [ ] Run desktop Pygame acceptance and Pygbag build/browser acceptance on the same release-candidate commit; record exact commands, browser/desktop versions and outcomes.
- [ ] Complete visual comparison and supported assistive-technology acceptance; record observed differences and fixes.

#### Explicitly not a port defect

- Online multiplayer is out of scope; the port targets local same-device co-op.
- Level 18’s four pressure domes use the source-authored conditional device states; they are powered by the completed intake/engine puzzle sequence rather than treated as permanently unpowered optional zones.

### Bonus-content port boundary

The seven Echo level builders, seven Echo guardian rule engines and Primordial Convergence arena/attack cycle are now an internal `orca_game.bonus` subpackage. `orca_game.bonus_runtime` adapts its plain-data definitions to the typed Pygame world, puzzle, projectile and encounter models. Echo objects now move continuously under swimmer push and gravity fields, while light networks are geometrically traced through mirrors to receivers and occluded by platforms; overlapping currents are combined with a bounded vector result. The normal title/realm/stage flow launches Echo 1–7 only after all 21 campaign badges have been collected, and unlocks Convergence after all seven Echo guardians are cleared. Campaign badge IDs, Echo guardian clears and Convergence completion persist in versioned progression saves. Mid-encounter Echo guardian AI and in-flight guardian projectiles now resume from validated snapshots; full visual/gameplay acceptance and source-parity verification remain outstanding.

## Other documents
`README.md` (setup, run commands and shortcuts). The former `PORTING_GUIDE.md`, `MIGRATION_STATUS.md`, `JAVASCRIPT_LIVE_SAVE_IMPORT.md` and `ENCOUNTER_VISUAL_ACCEPTANCE.md` were merged into this file. If any document contradicts this file or the code, fix the document.


### PP-13 — Enemy and guardian rendering parity regression guards

The sprite loaders and source-equivalent state selection already existed; PP-13 adds a focused regression suite in `tests/test_rendering_parity.py` so changes cannot silently break attack telegraphs, hurt/defeat priority, world tint bands or guardian animation timing. The tests cover all eight special enemy phase mappings, ranged-enemy telegraphs and bubble-mine bursts, all seven world tint bands and hard-mode filter composition, guardian attack-window timing including phase two, hurt/defeat priority, and stable identities for all seven Echo guardians plus Convergence.

Run from `ports/pygame/`:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_rendering_parity.py tests/test_enemy_sprites.py tests/test_boss_sprites.py
python -m compileall -q main.py orca_game tests
```

The GitHub-only editing environment cannot execute these commands. Desktop and Pygbag/browser visual acceptance remain separate and unverified.
