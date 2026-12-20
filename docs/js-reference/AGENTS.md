# src/ (root files) — implemented requirements

> **Archived (JavaScript era).** Paths such as `src/...` refer to tag `javascript-final`. The Python/Pygame port is the current implementation; see the repository `AGENTS.md`.


Read the repository-level `AGENTS.md` first. This file records what each top-level JavaScript file in `src/` implements today, derived from the code. Subdirectories have their own `AGENTS.md`. If this file and the code disagree, the code wins; fix this file in the same change.

## main.js — runtime composition (`createGameRuntime`)
Requirements implemented:
- **One runtime, one bus.** `createGameRuntime({ canvas, uiRoot, profile, audioEnabled, onStartLevel, onStartBonusLevel, onMainMenu, onInput, onRuntimeError })` creates a private `EventBus` and wires `Orca`, `PowerUpManager`, `LifeManager`, `ScoreManager`, `CheckpointManager`, `ProgressionManager`, `SaveManager`, `AudioManager`, the UI manager and `WorldSystem`. All cross-module traffic goes through that bus.
- **Fixed-step simulation.** A `FixedStepper` runs `GAME_CONFIG.physics.maxStep` (1/60 s) steps, frame time capped at 1/15 s (slow motion below 15 fps), at most 5 sub-steps per frame. Systems are updated as `system.update(stepDt, state, bus, input)` and rendered as `system.render(ctx, state, bus, input)`. `registerSystem()` adds extra systems and returns an unregister function.
- **Runtime fault isolation.** An exception in a frame sets `runtimeFault`, pauses the game, releases input, resets the stepper, pauses audio and reports through `onRuntimeError` (or `console.error`). The DOM UI stays responsive. `resume`/`recover` UI actions clear the fault.
- **Profile.** `playerProfile` is a live view over the player: `name`, `colour` (hex mapped to the five palette ids, unknown → `classic`), `characterType`, `cheatUnlocked`, `badges` (unique integers 1..21) and `journalSpecies` (sanitised by `progression/species.js`).
- **Two-player co-op.** `setPlayerCount(1|2)` lazily creates player 2 (`createCoopPlayer`), releases all input, calls `world.setCoop`, and emits `players.changed`. Player 2 is not saved; after a restore `world.alignCoop()` stands them beside player 1.
- **Input.** Keyboard listeners are registered in the capture phase. `Escape` toggles pause (only while a level is loaded). Gameplay keys are ignored while paused, when the level is complete, or when the event target is an `input/textarea/select/contenteditable`. `keyup` clears the key under both the 1-player and 2-player layouts so a key held across a player-count change cannot stick. `blur` and `visibilitychange` (hidden) release input; hiding also opens the pause menu and pauses audio.
- **Audio wiring.** Bus events drive sounds (`player.jump`, `player.shoot`, `player.call`, `enemy.defeated`, `powerup.collected`, `checkpoint.activated`, `boss.*`, `level.completed`, puzzle call/response, seedshot, acoustic-memory events). Sonar pings are panned by horizontal offset over the sonar range and are suppressed when `settings.soundRadarEnabled === false`; sonar captions are suppressed when `sonarCaptionsEnabled === false`. `level.started` selects normal, bonus or Convergence music; `boss.started` selects boss music.
- **Level motifs.** The runtime tracks which motif devices are solved (`puzzle.deviceChanged`), pushes progress to the audio manager and UI (`showMotifProgress`), completes the motif on `puzzle.completed`, and rebuilds the solved set on `puzzle.stateRestored`. Bonus stages use `echo-<index>` motif ids; Convergence and tide trials have none.
- **Save integration.** `SaveManager` receives `getGameplayState` (player count, elapsed time, camera, pause flag, player kinematics, `world.serializeState()`), `validateGameplayState` (`world.validateSnapshot`) and `setGameplayState` (releases input, restores player count and world, emits `puzzle.stateRestored`, clamps the player inside the level, resets transient physics, realigns co-op, refreshes the HUD or returns to the main menu).
- **State mirrors.** `score.changed`, `life.*`, `player.recovered`, `checkpoint.activated`, `difficulty.changed` and `level.completed` keep the UI-facing `state` snapshot in step with the managers.
- **Lifecycle.** `start()` returns false without `requestAnimationFrame`; `stop()` cancels the frame and releases input; `dispose()` removes every listener, disposes world, co-op, UI and audio, and clears the bus. `unlockAudio()` must be called from a user gesture.
Invariants other code relies on: `startLevel`, `startBonusLevel`, `startFinalLevel`, `startTideTrial` all release input first; world code must not add level-number checks here.
Tests: `tests/integration/runtime.test.mjs`, `runtime-error-recovery.test.mjs`, `integration/coop.test.mjs`, `integration/adaptive-level-song.test.mjs`, `integration/sound-radar.test.mjs`, `integration/acoustic-memory-audio.test.mjs`.

## game-config.js — canonical configuration
Requirements implemented:
- `GAME_CONFIG` (deep-frozen): title/version/`stateVersion`; canvas 960×540; physics (gravity 1550, world 24000×840, `groundY` 480, `maxStep` 1/60, `fallMargin` 120); progression (21 levels, 7 bonus stages, 3 starting lives, bonus life every 10 000 points, `orcalordRequiresAllHard`); gameplay (level start (80, 300), enemy defeat 250 points, camera lead 0.36, level-start invulnerability 900 ms, respawn 1500 ms invulnerable / 750 ms freeze, void fall 1100 / 600 ms).
- Seven regular worlds with stable ids, three levels each, boss id and palette: coral-coast (1–3), sunken-ruins (4–6), deep-sea-trench (7–9), kelp-forest (10–12), arctic-ice-shelf (13–15), hadal-depths (16–18), nordic-realms (19–21). World 8 (bonus stages) is **not** a regular world and must not be added to `worlds`.
- Seven boss ids, five player colour ids, four playable characters (`orca`, `raccoon`, `octopus`, `fox`, all unlocked, each with description and backstory), four power-up ids.
- `CHARACTER_TYPES` is the single source for character-id validation; `BOSS_UNLOCKS` maps levels 3, 6, 9, 12, 15, 18, 21 to their boss id.
Invariants: ids are stored in saves and used by levels, bosses and UI; renaming them is a save-breaking change.
Tests: `tests/worlds/levels.test.mjs`, `tests/progression/progression.test.mjs`, `tests/save/save.test.mjs`.

## game-state.js — shared state snapshot
- `createGameState(overrides)` returns `{ version, status:'menu', player, progression, checkpoint, bonusLife, settings, gameplay }`. Defaults: 3 lives, score 0, level 1 unlocked, easy difficulty, empty records for easy/hard, bonus life threshold 10 000, settings `musicEnabled`, `soundEnabled`, `showLevelIntroductions`, `soundRadarEnabled`, `sonarCaptionsEnabled` all true.
- It is a UI-facing mirror; managers own the real domain state (see `main.js`).

## event-bus.js — synchronous event bus
- `EventBus` with `on` (returns an unsubscribe function; throws `TypeError` unless type is a string and callback a function), `once`, `off`, `emit`, `clear`, `listenerCount`.
- Listeners run in registration order over a snapshot of the set. A throwing listener never starves the others: errors are collected and rethrown after dispatch (one error as-is, several as `AggregateError`).
- The exported `events` global is deprecated; new code must use the runtime's bus.
Tests: `tests/integration/runtime.test.mjs` (bus behaviour is exercised through the runtime).

## browser-entry.js — browser bootstrap
- Requires `#game` and `#ui-root` (throws otherwise), creates the runtime, starts it, unlocks audio on the first `pointerdown` in the UI or first `keydown`, disposes on `pagehide`, and exposes `window.orcaAdventure`. This is the esbuild entry point.

## build.mjs — standalone build
- Needs `esbuild`. Bundles `browser-entry.js` (ESM, es2020, minified), minifies `ui/ui.css`, inlines the script into `../index.html` in place of `<script type="module" src="./src/browser-entry.js">` and the CSS before `</head>`, and writes `../dist/orca-adventure.html`. Fails loudly if the placeholder script tag is missing. Sprite sheets are not inlined and are fetched by URL at runtime.

## check-all.mjs — syntax check
- Runs `node --experimental-default-type=module --check` on every `.js`/`.mjs` under `src/` and `tests/`, prints failures per file and exits 1 on any failure. This is `npm run check`.

## run-tests.mjs — test runner and agent report
- Collects every `*.test.js`/`*.test.mjs` under `tests/`, fails when none exist, runs them with `node --test` using the spec reporter (stdout) and the junit reporter (`test-reports/js/junit.xml`), then runs `tools/test_report.py` to write `REPORT.md` and `report.json`. A missing summary only warns; the exit code is the test run's exit code.

## Module map
- `main.js`, `game-state.js`, `game-config.js` — runtime composition and shared configuration
- `player/` — Orca, Raccoon, Octopus and Fox rendering, physics, animation and projectiles
- `worlds/` — 21-level campaign, puzzles and world lifecycle
- `enemies/` — enemy and boss encounters
- `progression/` — score, lives, checkpoints, power-ups and unlocks
- `ui/` — menus, character selection, map, HUD, recovery and victory screens
- `audio/` — synthesized music and sound effects
- `save/` — portable JSON save/load
- `engine/` — reusable engine modules; only `FixedStepper` is on the campaign path
- `assets/` — sprite sheets and their generators

Each module's `AGENTS.md` holds its requirements, invariants, tests and API reference. Commands (run, test, check, build) are in the repository `AGENTS.md` §2.
