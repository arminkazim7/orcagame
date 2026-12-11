# src/worlds/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Authoritative design docs: `docs/level-design/PUZZLE_RUNTIME.md` (what is and is not implemented), `docs/level-design/MECHANIC_BACKLOG.md`, `docs/AUTHORED_CAMPAIGN.md`. Puzzles and levels are **data-driven**: behaviour belongs in a generic primitive here and authoring in `puzzle-data.js`; never add level-number checks to `WorldSystem`. The code wins over this file.

## WorldSystem.js — level lifecycle and simulation
Requirements implemented:
- **Composition.** Owns the active level, `PuzzleSystem`, `LightBeamSystem`, `BioluminescenceSystem`, `BreathSystem`, `PressureDomeSystem`, per-slot `NornsShadeSystem`, `EncounterSystem`, `CombatResolver` and `LevelRenderer`. Communication is via the bus.
- **Starting levels.** `startLevel(1..21)`, `startBonusLevel(1..7)` (requires all 21 badges), `startFinalLevel()` (requires all seven echoes), `startTideTrial(trial)` (needs a solver-verified generated trial; layout re-validated). Starting resets puzzle, beams, gates, shades, breath/pressure state and emits `level.started` and `world.entered`.
- **Per step** (`update(dt, state, events, input)`; skipped while paused/completed): move players (per-slot input; co-op slots, camera follows the leading player, others kept on screen); Norn's Shade record/play toggles; puzzle update with actors, boss combat state, enemies and platforms; sync **puzzle gates** (authored gates and kelp/growth platforms added/removed as collision rectangles, kelp gates never trap a player or spawn); trace light beams and push receiver states back to the puzzle; update bioluminescence; start the boss only when the puzzle is complete **and** a player reaches the arena (`boss.started`); update enemies/boss with `bossVulnerable` from the puzzle; per slot air, depth pressure, hazards (including harmful beams), void falls, enemy blocking and pickups; level completes at the exit when the puzzle is complete and the boss (if any) is defeated; `hud.updated` every 0.25 s.
- **Damage and survival events.** `player.damaged` with sources `hazard`, `sentinel-beam`, `fall`, `air-depletion`, `depth-pressure`; `player.breathWarning`, `player.pressureWarning`.
- **Pickups.** Power-ups, checkpoints, lives and badges (`badge.collected`); checkpoints are world-space.
- **Scoring/journal.** `enemy.defeated` adds 250 points; sonar pulses scan for species (`journal.speciesLogged`); `puzzle.pressureBurst` is forwarded to enemies; `puzzle.deviceInteracted` feeds shade recording.
- **Completion.** `#completeLevel` records progression (difficulty, score, time, boss), awards the badge, unlocks the bonus campaign when all badges are owned and emits `level.completed` and `level.completionScreen` (kind `victory`, `boss-victory`, `bonus-victory`, `final-ending` or `tide-trial-victory`).
- **Co-op.** `setCoop`, `alignCoop`, `coopActive`; respawn offsets of 72 px; shared checkpoints and lives.
- **Save.** `serializeState()` / `validateSnapshot()` / `restore()`: level identity and bonus/final flags, elapsed, camera, collectibles, puzzle, encounter, breath, pressure, shades. Validation rejects snapshots that disagree with the active level (wrong puzzle, pressure/breath zone, shade traces, collectibles or boss), a completed level with an incomplete puzzle, and a boss before puzzle completion — **before** mutating anything.
Tests: `tests/worlds/*.test.mjs`, `tests/integration/*.test.mjs`.

## EcosystemFields.js — pure environmental influence evaluation
- `createFieldSpec(data)` strictly validates/freeze-copies one authored circle field (`attract`, `repel`, `lure`, `flee_light`); `evaluateFields(fields, targets, options)` returns deterministic, capped acceleration vectors keyed by target ID.
- The evaluator does not move actors, resolve collision, mutate puzzle state or persist transient forces. `PuzzleSystem` integrates optional `ecosystemFields` into explicitly tagged schools as bounded acceleration; route/follow steering, speed caps, obstacle checks and recovery remain authoritative. No campaign field instances or flee-light gameplay are implied by this integration.
- Matching Python implementation: `ports/pygame/orca_game/ecosystem_fields.py`; tests: `tests/worlds/EcosystemFields.test.mjs` and `ports/pygame/tests/test_ecosystem_fields.py`.

## levels.js and level-data.js — campaign layouts
- `AUTHORED_LEVELS` (21 deep-frozen, individually authored 4 800 px layouts: bottom terrain `floor(...)` rectangles, hazards, decorations, enemy spawn points, pickups) and `WORLD_THEMES` (seven themes). Keep the `p`/`floor` helpers defined: a missing helper makes the whole module (and the game) fail to import.
- `createLevel(n)` (RangeError outside 1..21) clones a layout and builds: bottom-terrain platforms only (campaign levels are swim-through), enemy spawn points snapped to solid floor with ≥ 250 px clearance from puzzle devices, collectibles (power-ups, checkpoints, lives) snapped to floor and away from hazards, one Double Shot per world (levels 2, 5, 8, 11, 14, 17, 20), a badge at mid-level, start/exit, boss arena for levels 3, 6, 9, … 21, the level's puzzle, **breath zone** (levels 13–15: under-ice air with five breathing holes) and **pressure zone** (levels 16–18: authored domes, optionally powered by puzzle devices through `when`), bioluminescence (levels 7–9).
- `createBonusLevel(1..7)` derives each Echo from campaign level 3·n with a backdrop, bonus puzzle, a boss id from `BONUS_BOSS_IDS` and no badge, breath or pressure zone; `createFinalLevel()` builds the Convergence arena (world 8). `LEVELS` is the frozen catalogue for menus/tests; runtime code calls `createLevel`.
- Guard tests: `tests/worlds/levels.test.mjs` (platform and spawn counts, clearance, reachability, distinct layouts, badge placement). Run them after any layout change.

## level-introductions.js
- 21 frozen story briefings (`title`, `world`, `text`, companion) shown before each campaign level when introductions are enabled.

## PuzzleSystem.js — the shared puzzle runtime (one system for all levels)
Requirements implemented (all data-authored via `puzzle-data.js`, validated in `start(config)`, bounded):
- **Devices:** `activate`, `toggle`, `rotate`, `move` (stepped positions, pushable, magnetic), `plate` (pressure plates accepting players, objects, enemies, schools, companions by opt-in), `polarity` (off/attract/repel), `receiver` (externally driven), `object`, `school` (scripted glowfish route) and `companion`. State prerequisites (`requiresDevices`, `requiresSequence`, `blockedHint`) block interaction with a hint instead of changing state. Hidden devices are revealed by sonar. Solved puzzles lock their devices (the boss station stays usable).
- **Completion:** `required` list, optional ordered `sequence`, `gateTarget`, periodic `phases` (deterministic SURGE/QUIET windows), `isComplete()`, `getProgress()`.
- **Player voice and sonar:** per-player edge-triggered interact, sonar pulse (range per puzzle, material profiles stone/hollow/absorbing/crystal/soft, echo relays and surfaces, positional `puzzle.sonarTarget`), whistle / low pulse / contact calls with cooldowns, seedshot hits on shootable devices.
- **Environment:** `currents` (conditional, entity groups and exclusion zones), kelp fields and anchors, thermal fields/controls, ice floes (bounded linear/angular motion, buoyancy, mooring), water volumes (valve-gated eased surface, buoyancy and drag; ≤ 8), sustained pressure fields (≤ 8), pressure emitters (≤ 12) with relays (≤ 16) that emit `puzzle.pressureBurst`, magnetic/gravity fields (polarity-controlled, bounded steps, solid-aware), harmony gates, cooperative role-plate groups (≤ 8), creature companions (follow/wait/assist) and acoustic-memory chambers (record and replay sonar).
- **Boss hooks:** `bossWeakness` timed window (levels 3, 6, 9) or an authored `bossStation` (levels 12, 15, 18, 21: station id, boss id, radius, window, cooldown, safe states such as `recovery`, minimum safe time). `isBossVulnerable()` feeds `WorldSystem`.
- **Shades:** `interactFromShade` lets a replayed Norn's Shade operate only allowlisted devices.
- **Save:** `serialize`/`validateSnapshot`/`restore` cover device states, sequence progress, object positions, water level, phase time, kelp growth, floe state, companions and completion; invalid snapshots are rejected with no partial mutation. **Device ids are persisted**: renaming or removing one breaks saves.
- **Render:** `render(ctx)` draws devices, call waves, hints, phase indicators, water, fields and boss-station cues using only standard 2D calls.
Rules: use the event bus for outcomes (`puzzle.deviceChanged`, `puzzle.deviceInteracted`, `puzzle.completed`, `puzzle.stateRestored`, `puzzle.pressureBurst`, `puzzle.sonarTarget`); update `PUZZLE_RUNTIME.md` and the backlog when a mechanic ships.
Tests: `tests/worlds/PuzzleSystem.test.mjs` and the many topic files in `tests/worlds/`.

## puzzle-data.js — authored puzzles
- `PUZZLE_LEVELS` (1–21), `BONUS_PUZZLE_LEVELS` (echo stages 1–7) and `FINAL_CONVERGENCE_PUZZLE`. Titles: 1 Awaken the Reef Gate, 2 Anemone lantern, 3 Three Reef Hearts, 4 Guardian Mirrors, 5 Archive Lift, 6 Colossus, 7 Echo Beacons, 8 Rift Gate, 9 Rift Anchors, 10 Root Gates, 11 Mooncap Bloom, 12 Root Pillars, 13 Iceflow Mirrors, 14 Moor the Ice Floes, 15 Aurora Vault, 16 Hadal Stations, 17 Black Smokers, 18 Abyssal Engine, 19 Fjord Runes, 20 Yggdrasil Roots, 21 Ragnarok Sanctum.
- Helpers `device(...)`, `all(...)`, `beamNormals(...)` keep entries compact. Level 18 (Abyssal Engine): intake valve → intake deflector (mirror, target 2) → hidden echo receiver (sonar) → pressure coil (burst, relay, water volume, lift field) → light coil (mirror, target 3, crossflow field) → engine heart; `PRESSURE_DOMES` in `levels.js` are powered by `intake-deflector == 2`, `pressure-coil`, `engine-heart`; boss station `hadal-sovereign-station`.
Tests: `tests/worlds/PuzzleSolver.test.mjs` (solvability), `tests/worlds/levels.test.mjs`.

## PuzzleSolver.js — development/test planner
- `solvePuzzle(config, limits)` is a bounded best-first search (defaults 50 000 states, depth 64, 120 push frames, 8 000 ms wait) over interact, call, push, move and wait actions, driven through real `PuzzleSystem` and `LightBeamSystem`; returns `{solved, verified, actions, length, expanded, ...}` or a reason. `replayPuzzleSolution(config, actions, limits)` independently replays a solution. Throws `TypeError`/`RangeError` for bad config or limits. Used to prove puzzles and Tide Trials are solvable solo.

## TideTrials.js — offline daily puzzles
- Three tiers (`easy` switch+gate, `medium` ordered resonators, `hard` echo-core through two cradles), seven realms, one fixed 960×840 layout. `generateTideTrial`, `generateDailyTideTrials(date)` (seed from the **UTC** date), `generateTideTrialFromShareCode('TT1-<seed36>-<E|M|H>')`, `tideTrialSeedForUtcDate`, `validateTideTrialLayout`. Every trial is validated, solved within tier length bounds (easy 2–5, medium 3–7, hard 3–9) and independently replayed before it is returned; failures throw. No network or server state.

## LightBeamSystem.js — shared light tracer
- `traceLightNetwork(network, states, obstacles)` is deterministic and stateless: sources, state-driven mirrors (vector reflection by `beamNormals`), refracting prisms (2–4 outputs, relative angles, colour/intensity), receivers, harmful sentinel beams with `hazardId`, solid-rectangle occlusion and authored movable blockers. `LightBeamSystem` wraps it (`configure`, `update(states, dynamicObstacles)`, `getHazardContacts(bounds)`, `render`). Other systems must extend this, not create a second beam tracer.

## BreathSystem.js, PressureDomeSystem.js, SurvivalZoneGeometry.js — survival zones
- Both per-player systems take a validated zone config (bounds + holes/domes, ≤ 32, inside the bounds) and settings, update per player index 0/1, serialize/validate/restore, and return a status object. Breath: 100 air, −4/s, +40/s in a breathing hole or outside the zone, warning ≤ 30, 5 s grace, damage every 2.5 s. Pressure: exposure 0–100, +16/s, −32/s in a **powered** dome or outside the zone, warning ≥ 60, same grace/damage cadence; a dome is powered when its `when` device state matches. Invalid config throws `TypeError`. `SurvivalZoneGeometry` supplies `isFiniteRect`, `intersectsRect`, `validateSurvivalBounds`, `findSafePocket`.

## BioluminescenceSystem.js — dark-water lighting (levels 7–9)
- At most 12 lights: up to 2 player lanterns (reserved first), 8 authored sources, glow-spore lights from seedshots; radii capped (280 / 112); ambient darkness ≤ 0.82; rays are cast only toward authored obstacle corners (`traceLightVisibility`), so cost is bounded. Render uses an offscreen mask and safe 2D calls.

## NornsShadeSystem.js — Norn's Shade replay
- Records up to 8 s at 50 ms samples (≤ 160 frames, ≤ 24 interactions) per player; replay creates a transient actor that can operate only allowlisted devices; `configure(allowedDeviceIds)` clears traces; `serialize`/`validateSnapshot`/`restore` reject invalid frames (non-increasing time, oversize, unknown device) with `TypeError`.

## CombatResolver.js
- Turns `player.damaged` into life loss via `LifeManager.loseLife`; when the last life is lost it pauses gameplay, grants 1.5 s invulnerability and emits `recovery.required`. `dispose()` unsubscribes.

## LevelRenderer.js — drawing the world
- `LevelRenderer.render(world, ctx)` draws the backdrop (bonus backdrops included), terrain, hazards, decorations, pickups, puzzle layer, beams, enemies, players (including Norn's Shade actors), darkness mask, HUD overlays (air, pressure, shade) and a bonus objective hint and current-surf hint. `getSonarEdgeIndicator(target, cameraX, cameraY, w, h, margin)` returns an edge-clamped marker for off-screen sonar targets, or null when visible. Must tolerate the recording-canvas Proxy in tests.
