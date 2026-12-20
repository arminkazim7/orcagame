# Archive of agent handoffs

> Consolidated on 2026-12-20 from 17 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [Acoustic Memory Chambers — Progress Handoff](#acoustic-memory-chambers--progress-handoff) — `docs/project/architecture/handoffs/ACOUSTIC_MEMORY_CHAMBERS_HANDOFF.md`
- [Specialist Agent Handoff](#specialist-agent-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_CURRENT_SURFING.md`
- [Specialist Agent Handoff](#specialist-agent-handoff-1) — `docs/project/architecture/handoffs/AGENT_HANDOFF_NEXT_MECHANICS.md`
- [Python/Pygame Port — Coral Warden and Guardian Art Handoff](#pythonpygame-port--coral-warden-and-guardian-art-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_BOSS.md`
- [Python/Pygame Port — Enemy Sprite Catalogue Handoff](#pythonpygame-port--enemy-sprite-catalogue-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_ENEMY_SPRITES.md`
- [Python/Pygame Port — Slice 1 Handoff](#pythonpygame-port--slice-1-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S1.md`
- [Python/Pygame Port — Slice 2 Handoff](#pythonpygame-port--slice-2-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S2.md`
- [Python/Pygame Port — Slice 3 Handoff](#pythonpygame-port--slice-3-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S3.md`
- [Python/Pygame Port — Slice 4 Handoff](#pythonpygame-port--slice-4-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S4.md`
- [Python/Pygame Port — Sunken Ruins Slices 2–4 Handoff](#pythonpygame-port--sunken-ruins-slices-24-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S9.md`
- [Python/Pygame Port — Slice 10 Handoff: Echo Caverns](#pythonpygame-port--slice-10-handoff-echo-caverns) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S10.md`
- [Python/Pygame Port — Slice 11 Handoff: Level 7 sonar-buffer test correction](#pythonpygame-port--slice-11-handoff-level-7-sonar-buffer-test-correction) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S11.md`
- [Python/Pygame Port — Character Sprite Slice Handoff](#pythonpygame-port--character-sprite-slice-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_SPRITES.md`
- [Python/Pygame Port — Original Character Sprite Integration](#pythonpygame-port--original-character-sprite-integration) — `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_SPRITES.md`
- [Sound Radar Integration Handoff](#sound-radar-integration-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_SOUND_RADAR.md`
- [F-05 The Surface — implementation handoff](#f-05-the-surface--implementation-handoff) — `docs/project/architecture/handoffs/F05_SURFACE_HANDOFF.md`
- [Gravity Wells — Specialist Handoff](#gravity-wells--specialist-handoff) — `docs/project/architecture/handoffs/GRAVITY_WELLS_HANDOFF.md`

---

## Acoustic Memory Chambers — Progress Handoff

*Source: `docs/project/architecture/handoffs/ACOUSTIC_MEMORY_CHAMBERS_HANDOFF.md`*

- Feature branch: `feature/acoustic-memory-chambers`
- Base: `main`
- Feature status: First optional Level 7 implementation slice authored; verification pending.
- Required campaign status: Unchanged. The memory cache is optional and is not included in Level 7 required devices.
- Pull request: [Draft PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86) — open, unmerged, mergeable. Repository review checkpoint: PR head `3dfc2ee6d81867ab0e9caf16cc052f016aa5cc4c` (2026-12-08; documentation checkpoint). Refresh the PR head before any further edits. Do not merge until local automated and browser verification gates pass. Per user preference, do not use GitHub Actions; record local command results instead.

### Completed steps

| Step | Scope | Status |
|---|---|---|
| 1 | Extend PuzzleSystem with bounded in-chamber sonar recording, multi-origin pulse metadata, ordered visual replay, memory-only solution check, cancellation and one-per-update replay timing | Implemented; regression coverage authored for large-dt timing; execution pending |
| 2 | Author optional Level 7 Echo Caverns memory chamber, required material surfaces and locked cache | Implemented; level-authoring regression test authored |
| 2a | Keep the revealed cache interactable after the main three-beacon objective is complete | Implemented; post-completion interaction regression authored |
| 3 | Integrate replay audio through existing AudioManager sonar pings/call-response and Sound Radar setting | Implemented; audio integration test authored |
| 4 | Update mechanic brief, puzzle runtime contract, World 3 / Level 7 design, mechanic backlog, event contract and verification plan | Documented |

### Source files created/modified

- Modified `src/worlds/PuzzleSystem.js`
- Modified `src/worlds/puzzle-data.js`
- Modified `src/main.js`
- Created `tests/worlds/AcousticMemoryChambers.test.mjs`
- Created `tests/integration/acoustic-memory-audio.test.mjs`
- Created `docs/level-design/MECHANICS.md`
- Modified `docs/level-design/PUZZLE_SYSTEMS.md`
- Modified `docs/level-design/CAMPAIGN_STAGES.md`
- Modified `docs/BACKLOG.md`
- Modified `docs/project/ARCHITECTURE.md`
- Modified `docs/project/ARCHITECTURE.md`
- Modified `docs/project/ACCEPTANCE_AND_VERIFICATION.md`
- Modified `README.md` (Deep Sea Trench world description)
- `docs/project/HANDOFF_ARCHIVE.md` — current resumption point.

### Review checkpoint (2026-12-08)

- Inspected the current PR head `f81b83b` across `PuzzleSystem`, Level 7 puzzle data, composition-root audio handlers, renderer, tests and authored documentation.
- Confirmed the console/chamber boundary and replay waves/traces are rendered by `PuzzleSystem.render`; replay uses copied records and emits distinct acoustic-memory events rather than calling live sonar propagation.
- Confirmed the memory cache is not in the Level 7 required-device list and its post-completion interaction has a regression test.
- No code blocker was established by static review. This is not a substitute for executing the test suite or playing the level.
- Attempted to obtain a local checkout for test execution; the clone failed because this environment could not resolve `github.com`. No tests, checks, build or browser acceptance are claimed.
- Updated the feature brief and verification plan to use local test/check/build only. GitHub Actions are intentionally excluded per user preference.

### Public API and events

No exported API was added. Puzzle data may include an `acousticMemory` object.

Events:
- `puzzle.acousticMemoryRecorded`: `puzzleId`, `memoryId`, `playerIndex`, current `pulseCount`, `echoCount`.
- `puzzle.acousticMemoryPlaybackStarted`: `puzzleId`, `memoryId`, `actorIndex`, `pulseCount`.
- `puzzle.acousticMemoryPulseReplayed`: `puzzleId`, `memoryId`, `pulseIndex`, original `playerIndex`, `originX`, `originY`, `range`, `echoCount`.
- `puzzle.acousticMemoryPlaybackCompleted`: `puzzleId`, `memoryId`, `solved`, `pulseCount`.
- `puzzle.acousticMemoryPlaybackCancelled`: `puzzleId`, `memoryId`, `actorIndex`.
- `puzzle.acousticMemorySolved`: `puzzleId`, `memoryId`, `deviceId`, `pulseCount`, `distinctOrigins`.

### State and invariants

- Per-PuzzleSystem shared memory buffer, bounded by authored `maxPulses` (2–5).
- Each pulse stores origin, player slot, range, timestamp and bounded copies of in-bounds acoustic surface echoes.
- Only pulses originating within the configured chamber bounds are recorded.
- Playback copies the recorded sequence and runs in deterministic order at the authored interval.
- Replay never reruns sonar propagation, never emits `player.sonarPulse` and never activates puzzle devices.
- Interact at the console toggles replay; cancellation clears only replay effects and preserves the recording buffer.
- Memory-locked hidden target cannot be revealed by normal sonar while its reveal timer is zero.
- Recording/playback/waves are transient and clear on start/restore; they do not alter the portable save schema.
- Level 7's memory cache is optional and not part of `required`.

### Tests and verification

Focused commands authored in the plan:

```sh
node --experimental-default-type=module --test tests/worlds/AcousticMemoryChambers.test.mjs tests/integration/acoustic-memory-audio.test.mjs tests/worlds/PuzzleSystem.test.mjs tests/worlds/PuzzleLevels.test.mjs
```

- Tests actually executed: None. The current environment has no local checkout; an attempted shallow clone failed because `github.com` could not be resolved. GitHub Actions are intentionally not used, per user preference.
- Passed / failed / not run: Not run. No claim of passing.
- Full test/check/build: Not run; execute locally from `src/` when the branch is checked out.
- Browser acceptance: Not run.
- Audio: The existing synthesized call-response and sonar ping path is wired, but timing, pan and mix have not been listened to in a browser.

### Known limits / next work

1. Check out the latest PR branch and run the focused tests; fix any failures before broader work.
2. Run `cd src && npm test`, `npm run check`, and `npm run build` locally. Do not use GitHub Actions.
3. Browser-test Level 7 reachability and chamber prompt; record from two distinct positions; confirm correct/failing solution cases; test playback order and E cancellation.
4. Test co-op recording from both players, audio panning and Sound Radar mute; verify that no replay creates live sonar/device side effects.
5. Regressions also cover large-update playback spacing and interacting with the revealed optional cache after main puzzle completion.
6. Test save/restore during recording/playback and activate the revealed cache; finish the main three-beacon objective without using the optional chamber.
7. Only after verification should the backlog concept be promoted to an implemented/verified status. Do not mark the feature Done or make it mandatory yet.

### Resume instructions

Fetch the latest `feature/acoustic-memory-chambers` branch and [PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86) first, then read this handoff and `docs/level-design/MECHANICS.md`. Begin with the focused test command above. Run verification locally only; do not invoke GitHub Actions. Preserve the transient recording/save policy and optional Level 7 scope unless the user changes those requirements.

---

## Specialist Agent Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_CURRENT_SURFING.md`*

- Agent number and module: Step 1 — Current surfing (Levels 1–3)
- Source files created/modified: `src/player/Orca.js`; `src/audio/AudioManager.js`; `src/main.js`; `tests/player/Orca.test.mjs`; `tests/audio/AudioManager.test.mjs`; `docs/BACKLOG.md`; runtime event/audio feedback extended. Main also adds `src/worlds/LevelRenderer.js` contextual HUD coaching and renderer integration coverage in `tests/worlds/CurrentSurfing.test.mjs`, alongside co-op and lifecycle coverage in `tests/worlds/PuzzleSystem.test.mjs` and `tests/worlds/CurrentSurfing.test.mjs`.
- Public API (exports, args, return values, events): No exported API or save schema changed. Adds the internal event `player.currentSurfStarted` on the transition into active surfing.
- Dependencies and expected interfaces: Existing `PuzzleSystem.update(dt, actors)` current-field behaviour, per-player transient flow fields, Orca event bus, and `AudioManager.playSound`.
- State fields read: Player position/bounds and current flow/surf fields.
- State fields this module may mutate: Orca's existing transient surf flag is observed to detect entry; no new persistent state is introduced.
- Setup and usage instructions: Run focused tests from the repository root with `node --experimental-default-type=module --test tests/player/Orca.test.mjs tests/audio/AudioManager.test.mjs tests/worlds/CurrentSurfing.test.mjs tests/worlds/PuzzleSystem.test.mjs`; then run `npm test`, `npm run check`, and `npm run build` from `src/`.
- Test command: Focused Orca, AudioManager, CurrentSurfing and PuzzleSystem tests, followed by `npm test`, `npm run check`, and `npm run build` from `src/`.
- Tests actually executed: None in this environment. A local clone attempt failed because the execution environment could not resolve `github.com`.
- Passed / failed / not run: Not run locally; no GitHub Actions run was available when the pull request was checked.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Added co-op regression coverage asserting both players receive independent surf-flow vectors, a player leaving a current loses its derived flow and multiplier, and both players have transient surf state cleared on level transition and save restoration. A renderer integration test checks the HUD teaches swimming with the flow for speed and steering against it to turn. Orca/audio tests cover the one-shot surf-entry event and sound setting behaviour. Test implementation is unverified until CI runs.
- Known issues and limitations: The new audio cue, existing wake and contextual HUD require browser tuning; automated event/audio, renderer, co-op and lifecycle tests have not been executed locally. Browser feel and actual co-op playthrough remain unverified. Audio balance and mute behaviour require browser confirmation.
- Integration notes and initialization order: Orca detects the false-to-true transition after its physics update and emits `player.currentSurfStarted` once per entry. `createGameRuntime` maps that event to the synthesized audio manager. Both co-op Orca instances use the same event bus. The test drives the existing public `PuzzleSystem.update` API with two actors. No save format, persistent state, gameplay API, initialization order, or co-op ownership behaviour changes.

---

## Specialist Agent Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_NEXT_MECHANICS.md`*

- Agent number and module: Work checkpoint — Advanced echo navigation (Levels 7–9)
- Source files created/modified: `tests/worlds/EchoNavigation.test.mjs` adds same-frame two-player sonar regression tests for a synthetic room and each authored Deep Sea Trench level (7–9), plus a release/re-press test with actor-order reversal; `docs/BACKLOG.md` records the new coverage and remaining acceptance gates; this handoff file records the resumable state.
- Public API (exports, args, return values, events): No public API or runtime event contract changes. The test observes the existing `puzzle.sonar` event and each player's pulse origin.
- Dependencies and expected interfaces: `PuzzleSystem.update(dt, actors)`, actor entries with stable player indices and independent input objects, data-authored acoustic surfaces and echo traces.
- State fields read: Per-player sonar-held state, shared acoustic surface definitions and transient echo traces.
- State fields this module may mutate: Test-only `PuzzleSystem` state through the public update path; no production state changes.
- Setup and usage instructions: Continue on branch `work/next-mechanics`. Read `AGENTS.md`, `docs/project/ARCHITECTURE.md`, and the focused tests before changing runtime code. Keep each follow-up in a separate commit.
- Test command: Focused: `node --experimental-default-type=module --test tests/worlds/EchoNavigation.test.mjs` from the repository root. Full checks from `src/`: `npm test`, `npm run check`, then `npm install --no-audit --no-fund` and `npm run build`.
- Tests actually executed: None. GitHub connector can inspect repository content but no local checkout is available in this environment.
- Passed / failed / not run: The new synthetic-room and authored-Level 7–9 tests are committed but unexecuted. The latest main commit `169b36194cd946f31db40f1b081e259cd1bcb43a` had no Actions runs and no commit status checks when checked. No test, check, build or browser result is claimed.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Advanced echo navigation is implemented with acoustic surface signatures, absorbing-rock occlusion, bounded resonant relays, temporary traces, hidden receiver reveals, strict data validation and legacy-save coverage. The co-op regressions assert that two players can pulse sonar in the same update, emit separate `puzzle.sonar` events with their own origins, and create traces from both origins. The edge-tracking regression also verifies independent release/re-press behaviour while the partner holds sonar and actor order changes. Mechanic remains in progress pending test execution and browser acceptance.
- Known issues and limitations: Browser visual/audio/accessibility feedback, performance and actual co-op play remain unverified. Current surfing and magnetic fields also remain in progress pending their own full verification and browser acceptance. The test is coverage, not proof of runtime correctness until executed.
- Integration notes and initialization order: No runtime or save-schema changes. Each player's sonar edge is already tracked by player index in `sonarHeld`; the test exercises the public update path with independent controls. Continue to preserve solo solvability and data-driven level authoring.

---

## Python/Pygame Port — Coral Warden and Guardian Art Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_BOSS.md`*

- Branch: `feature/pygame-port`.
- Scope: Coral Coast Dive 3 puzzle, Coral Warden campaign encounter, guardian sprite assets and timed sonar weak-point.
- Source files changed:
  - `orca_game/puzzle.py`: Level 3 four-heart puzzle, sonar reveal and timed guardian vulnerability.
  - `orca_game/bosses.py`: seven campaign guardian definitions, phase health, five attack families, projectile damage and defeat lifecycle.
  - `orca_game/boss_sprites.py`: lazy loader and state-local animation timing for guardian sprites; manifest includes seven main bosses, seven empowered Echo guardians and Convergence.
  - `orca_game/game.py`: Level 3 puzzle, Coral Warden spawn, damage gating, defeat/exit progression.
  - `orca_game/renderer.py`: original guardian sprite, health/phase bar, shielded/exposed HUD message and boss projectile drawing.
  - `orca_game/app.py`: F3 starts Coral Coast Dive 3.
  - Original boss sheets in `assets/bosses/`: 7 campaign bosses + 7 Echo bosses + Primordial Convergence.
  - Level 3 and boss regression tests under `tests/`.
  - `README.md`, `MIGRATION_STATUS.md`, root `README.md`.
- Source behaviour retained:
  - Level 3 devices/coordinates: Tide Heart (820,260), Glow Heart (2250,390), hidden Deep Echo Shell (3200,340), Root Heart (3650,265); hidden shell requires the Tide and Glow Hearts; Root Heart requires the shell.
  - Sonar radius 800; after puzzle completion a sonar pulse opens the Coral Warden core for 2200 ms.
  - Coral Warden: 96 × 92, 32 easy HP, 64 hard HP, walk speed 40, 2.2 s normal attack interval, fire-lob projectiles with source colour/damage/gravity/speed.
  - Boss defeat animation is 1.4 seconds; exit remains locked until the defeat event has been emitted after that interval.
  - The shared boss system contains initial implementations for all seven main guardian patterns and easy/hard health tuning.
- Verification:
  - Regression tests have been added for the four-heart sequence, sonar reveal, window duration, blocked/exposed damage, all seven boss definitions/pattern families, guardian art structure and actual Coral Warden SVG rasterization.
  - The committed tests have **not** been run from this branch in the current environment. pygame-ce is unavailable in this execution environment; actual SVG rasterization, desktop display and Pygbag browser execution remain unverified.
  - No GitHub Actions workflow was triggered.
- Not implemented:
  - Only Coral Warden is attached to a playable stage.
  - The other six campaign guardians' stage integration, seven Echo boss rule engines, Convergence multi-phase finale, other 18 campaign levels, co-op, save/load, full UI/audio remain.
- Run locally from the repository root:
  - `py -m pip install -e ".[test,web]"`
  - `py -m pytest`
  - `py main.py` (F3 starts Dive 3)
  - `py -m pygbag .`

---

## Python/Pygame Port — Enemy Sprite Catalogue Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_ENEMY_SPRITES.md`*

- Agent number and module: Python migration, original enemy sprite integration (continuation of Level 1 gameplay).
- Branch: `feature/pygame-port`.
- Source files created/modified:
  - `orca_game/enemy_sprites.py` — shared, lazy-loaded sprite-sheet system for all 15 standard enemy types.
  - Original enemy SVG sheets copied unchanged under `assets/enemies/<type>/sheet.svg` for walker, flyer, shooter, angelfish, clownfish, piranha, swordfish, barracuda, razorfin, lionfish, lanternfish, electricRay, undertowEel, bubbleMine and frostWisp.
  - `tests/test_enemy_sprites.py` — verifies all source sheets and their five-row template.
  - `tests/test_enemy_sprite_loading.py` — tests rasterization/slicing under SDL's dummy video driver.
  - `tests/test_enemy_animation_states.py` — exercises state-to-row mapping for attack/telegraph types.
  - `MIGRATION_STATUS.md`, `README.md`, root `README.md`.
- Public API (exports, args, return values, events):
  - `ENEMY_TYPES` lists the 15 source enemy IDs.
  - `choose_enemy_state(enemy)` maps each type's attack fields/timers to `idle`, `move`, `telegraph`, `attack` or `hurt`.
  - `EnemySpriteSheets.ready(enemy_type)`, `error_for(enemy_type)` and `draw(target, enemy, camera_x=0, camera_y=0)` expose asset status and drawing.
  - `WalkerSpriteSheet` remains as a backward-compatible alias to the generic loader.
- Sprite behaviour:
  - All 15 sheets use the source 4-column × 5-row layout with 256 px frames.
  - The loader selects the enemy-specific attack/telegraph row, uses hurt while its hit flash is active, caches scaled frames and mirrors left-facing enemies.
  - Source art is loaded from files local to `assets`, with no runtime network dependency.
- Dependencies:
  - Python 3.10+ and pygame-ce 2.5.8+.
  - Tests use pytest and SDL's dummy video driver for the actual SVG rasterization check.
- Tests added:
  - All 15 sheet files have the expected canvas, 20 frame viewports and state labels.
  - Actual loader test checks five rows of four 256 × 256 Pygame surfaces for every enemy sheet.
  - State mapping tests cover movement, fire telegraphs, swordfish charge, barracuda dash, piranha bite, eel lunge, frost-wisp blink, razorfin dash and bubble-mine burst.
- Tests actually executed:
  - The current branch's pytest suite has not been run in this environment. It does not have pygame-ce installed and cannot execute the actual SVG rasterizer.
  - No GitHub Actions workflow was triggered, per the user's preference.
- Requirement status:
  - Implemented: all source enemy artwork is present, and the shared loader understands the source five-state enemy animation contract.
  - Partial: the active Level 1 WalkerSystem is rendered through the shared loader.
  - Not implemented: movement/attack/collision/encounter logic for the remaining 14 enemy types, enemy projectiles and full boss encounters.
- Integration notes:
  - The JavaScript game under `src/` and its source assets remain unchanged.
  - Existing walker gameplay uses `WalkerSpriteSheet` compatibility alias. Its `Walker` object defaults to the `walker` sprite ID.
  - The next runtime slice should port the remaining enemy state machines from `src/enemies/index.js` and `src/enemies/entities.js`, then connect these sprite rows to each enemy's live combat state.
  - On Windows, from the repository root: `py -m pip install -e ".[test,web]"`, `py -m pytest`, `py main.py`, or `py -m pygbag .`.

---

## Python/Pygame Port — Slice 1 Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S1.md`*

- Agent number and module: Python migration, slice 1 (engine foundation and first campaign level data).
- Source files created/modified:
  - `pyproject.toml`, `main.py`
  - `orca_game/__init__.py`, `config.py`, `models.py`, `controls.py`, `physics.py`, `camera.py`, `world.py`, `game.py`, `renderer.py`, `app.py`
  - `tests/test_physics.py`, `test_camera.py`, `test_controls.py`, `test_campaign.py`
  - `README.md`, `MIGRATION_STATUS.md`, root `README.md`
- Public API (exports, args, return values, events):
  - `SwimPhysics.update(player, delta_time, controls, platforms=())` advances the buoyant player simulation and resolves horizontal / vertical platform contact.
  - `Game.update(delta_time)` bounds frame delta and advances simulation in fixed 1/60-second substeps.
  - `InputState` tracks held keyboard keys and resolves them to game actions.
  - `Camera.follow(player)` updates clamped world-space camera offsets.
  - `create_campaign_level(1)` returns immutable Level 1 metadata. Other level numbers currently raise `NotImplementedError`.
  - No event bus or portable save API has been ported in this slice.
- Dependencies and expected interfaces:
  - Runtime: Python 3.10+, pygame-ce.
  - Tests: pytest.
  - Browser packaging: pygbag.
  - Simulation modules avoid importing Pygame so they can be tested headlessly.
- State fields read:
  - Player size / swim scaling, current flow and surf multiplier; held input actions; platform rectangles and one-way flags.
- State fields this module may mutate:
  - Player x/y, vx/vy, facing, grounded, current-surfing flag and animation state.
- Setup and usage instructions:
  - From the repository root: `py -m pip install -e ".[test,web]"`
  - Desktop: `py main.py`
  - Tests: `py -m pytest`
  - Browser: `py -m pygbag .`
- Test command:
  - `py -m pytest` from the repository root.
- Tests actually executed:
  - A temporary headless validation copy of the migrated model, physics, camera, controls and Level 1 data modules was created in the available local runtime. The equivalent 20 test cases passed with `python -m pytest -q`.
  - The temporary validation copy is not the GitHub checkout. The committed test suite has not yet been executed directly from the branch.
- Passed / failed / not run:
  - Passed: 20 focused headless validation checks in the temporary local harness.
  - Not run: committed `py -m pytest` in the repository checkout; Pygame desktop launch/rendering; Pygbag build/browser run; full gameplay and visual acceptance.
  - Reason: this environment could not clone the branch from GitHub and does not have pygame-ce installed.
- Requirement status (implemented and tested / implemented untested / partial / not implemented):
  - Partial: separate Pygame application foundation, buoyant movement, platform collision, camera and the static authored data for Coral Coast — Dive 1.
  - Not implemented: hazard damage, collectible pickup behaviour, checkpoint activation, exit completion, enemies, bosses, combat, puzzles, progression, co-op, save/load, full UI, audio and remaining 20 campaign levels / bonus stages / finale.
- Known issues and limitations:
  - The renderer uses procedural placeholder orca artwork; original SVG animation sheets have not been converted.
  - Level 1 hazards, collectibles and exit are rendered as static markers only; their gameplay interactions are not wired.
  - The prototype currently starts directly in Level 1 and has no menus.
  - Desktop and browser rendering still require hands-on verification after installing the dependencies.
- Integration notes and initialization order:
  - The port lives entirely under the repository root; the JavaScript game under `src/` remains unchanged and is still the reference implementation.
  - Pygbag requires the asynchronous frame loop to yield with `await asyncio.sleep(0)`; this is implemented in `orca_game/app.py`.
  - Current Level 1 world width is 4,800 units, matching the authored level catalogue. The 24,000-unit value in global game physics is not the width of each regular campaign level.

---

## Python/Pygame Port — Slice 2 Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S2.md`*

- Agent number and module: Python migration, slice 2 (original Orca sprites, Level 1 puzzle and basic gameplay).
- Source files created/modified:
  - `assets/characters/orca/sheet-classic.svg` (copied unchanged from the JavaScript asset).
  - `orca_game/sprites.py`, `models.py`, `puzzle.py`, `game.py`, `renderer.py`.
  - `tests/test_puzzle.py`, `test_gameplay.py`, `test_sprites.py`; expanded prior gameplay tests.
  - `README.md`, `MIGRATION_STATUS.md`, root `README.md`.
- Public API (exports, args, return values, events):
  - `OrcaSpriteSheet(path=SPRITE_PATH)` loads the original 4 × 7 Orca SVG sheet, extracts the 28 frames, and draws a state-appropriate frame. `draw(..., shooting=False)` selects the attack row while shooting.
  - `LevelOnePuzzle` owns the six required Level 1 device states, prerequisite checks, four current fields and the optional temporary seedshot bud.
  - `Game.update(delta_time)` runs fixed 1/60-second simulation steps; Level 1 now resolves interactions, projectiles, pickups, hazards, damage, lives, checkpoint recovery and exit gating.
  - There is not yet a shared Python event bus or portable save API.
- Dependencies and expected interfaces:
  - Python 3.10+ and pygame-ce 2.5.8+ for the game.
  - pytest for automated tests; pygbag for browser packaging.
  - Pygame renderer and SVG loader are separate from pure simulation and data modules where practical.
  - The sprite asset is stored inside `assets/` so Pygbag includes it in the application package.
- State fields read:
  - Player coordinates, dimensions, velocities, facing, current flow and surf multiplier; shield/power-up state; held input actions; authored platform, hazard, decoration, device and collectible definitions.
- State fields this module may mutate:
  - Player movement and animation selection; current field force; projectiles; power-up and protection state; lives, deaths, collected IDs, badge set, checkpoint, puzzle states, active platform list, level completion and status text.
- Setup and usage instructions:
  - From the repository root: `py -m pip install -e ".[test,web]"`
  - Desktop: `py main.py`
  - Tests: `py -m pytest`
  - Browser: `py -m pygbag .`
- Test command:
  - `py -m pytest` from the repository root.
- Tests actually executed:
  - No new tests in this slice have been run directly from the branch. Tests for the sprite sheet, puzzle logic, pickups, hazards, checkpoint recovery and exit gating were added but remain unverified in a local installation.
  - The earlier first-slice 20-check temporary harness result does not cover this slice and must not be used as evidence for it.
- Passed / failed / not run:
  - Implemented but untested: original sprite loader/drawing, Level 1 device puzzle, current fields, temporary seedshot shelf, projectile firing, pickups, hazard damage, lives and support-surface checkpoint recovery.
  - Not run: committed `py -m pytest`; Pygame desktop launch and SVG loading; Pygbag packaging and real browser run; end-to-end playthrough.
  - Reason: this execution environment has no pygame-ce package and could not clone the branch from GitHub. Browser gameplay acceptance requires a real run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented):
  - Partial: the first campaign level has basic playable objectives and actual Orca artwork.
  - Not implemented: all remaining 20 campaign levels, enemy AI/encounters, all bosses and echoes, advanced puzzle/environment systems, co-op, full progression/save format, character selection/other character sprites, complete UI, music and SFX.
- Known issues and limitations:
  - Only the classic Orca sheet is wired. The other Orca palettes and Raccoon/Octopus/Fox sheets are not yet integrated.
  - Level 1 regular enemy spawn points are imported as data but no enemy encounters spawn yet.
  - The current puzzle implementation covers the six required Level 1 coral devices and a limited optional seedshot device/current route; it is not the complete JavaScript PuzzleSystem.
  - The current score value is a placeholder (no enemy defeats or score milestones yet).
  - SVG rasterization depends on the SDL_image/NanoSVG support included with the installed pygame-ce build. The renderer shows an explicit warning if the sprite cannot be loaded; it does not draw a placeholder Orca.
  - Desktop and WebAssembly performance, visual sizing, sprite cropping and gameplay tuning all require playtesting.
- Integration notes and initialization order:
  - All new work remains under the repository root; the original JavaScript game under `src/` is unchanged.
  - Pygbag's documented requirements are an `async def main()` loop and `await asyncio.sleep(0)` during each frame; implemented in `orca_game/app.py`.
  - Pygbag requires assets to live inside the game project folder; the Orca SVG has been copied to `assets/characters/orca/`.
  - Individual campaign levels use 4,800 world units; the global 24,000-unit physics bound is not a single level's playable width.

---

## Python/Pygame Port — Slice 3 Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S3.md`*

- Agent number and module: Python migration, slice 3 (original reef-walker art and Level 1 encounter/combat).
- Source files created/modified:
  - `assets/enemies/walker/sheet.svg` (copied unchanged from the JavaScript asset).
  - `orca_game/enemies.py`, `enemy_sprites.py`, `game.py`, `renderer.py`.
  - `tests/test_enemies.py`, `test_enemy_sprites.py`, `test_walker_gameplay.py`; expanded the size-upgrade tests in `test_gameplay.py`.
  - `README.md`, `MIGRATION_STATUS.md`, root `README.md`.
- Public API (exports, args, return values, events):
  - `WalkerSystem(level, difficulty='easy', rng=None)` spawns the Level 1 source-authored walker encounter.
  - `WalkerSystem.update(delta_time, player, platforms, gravity=1550.0)` advances gravity, platform landing, patrol and contact/stomp detection; returns `('contact'|'stomp', Walker)` events for the owning game.
  - `WalkerSystem.hit_by_projectile(x, y, radius=5.0, damage=1)` returns `(hit, defeated)` and damages one living walker at most.
  - `WalkerSpriteSheet(path=SPRITE_PATH)` loads the original 4 × 5 walker SVG animation sheet and draws move/hurt frames.
  - `Game` owns the walker system, awards 250 points for a stomp or defeat, and routes contact through the Level 1 damage/recovery code.
- Dependencies and expected interfaces:
  - Python 3.10+ and pygame-ce 2.5.8+ for the game.
  - pytest for tests; pygbag for browser packaging.
  - Enemy simulation is pure Python; SVG loading/rendering is isolated in `enemy_sprites.py`.
  - All Pygbag assets are placed inside `assets/`.
- State fields read:
  - Player position, dimensions, vertical velocity and invulnerability timer; platform rectangles; authored spawn point/platform indices.
- State fields this module may mutate:
  - Walker x/y, vx/vy, patrol direction, hp, hit flash, contact cooldown, elapsed animation time and dead state; player bounce velocity/grounded state; game score/lives/status and projectile life state.
- Setup and usage instructions:
  - From the repository root: `py -m pip install -e ".[test,web]"`
  - Desktop: `py main.py`
  - Tests: `py -m pytest`
  - Browser: `py -m pygbag .`
- Test command:
  - `py -m pytest` from the repository root.
- Tests actually executed:
  - No new tests in this slice have been run directly from the branch. Tests for the walker sprite sheet, four authored spawns, movement/landing, contact grace, stomp, two-hit defeat and score integration were added but remain unverified in a local installation.
  - The earlier 20-check temporary harness result covered the first migration slice only; it is unrelated to these new tests.
- Passed / failed / not run:
  - Implemented but untested: four Level 1 walker spawn points, easy/hard spawn counts and speeds, gravity/platform patrol, contact damage events, stomp, seedshot damage/defeat, score reward and original walker sprite rendering.
  - Not run: committed `py -m pytest`; Pygame desktop launch and sprite rasterization; Pygbag packaging/browser run; a complete game playthrough.
  - Reason: this execution environment has no pygame-ce package and could not clone the branch from GitHub.
- Requirement status (implemented and tested / implemented untested / partial / not implemented):
  - Partial: Level 1 now includes the four basic walker enemies from the source encounter system. The Orca and walker sprite sheets are copied from the original project and wired to Pygame.
  - Not implemented: the other 14 enemy species/attacks, bosses, bonus/final encounters, all other levels, full campaign progression, co-op and save/load.
- Known issues and limitations:
  - Only Level 1's walker type is migrated; other source enemy types and attack state machines are not present.
  - No enemy death particle system or event bus is ported; defeated walkers currently disappear and award score.
  - The game currently uses Easy difficulty by default; the walker spawner accepts Hard for testing, but there is no difficulty selection UI.
  - Sprite rasterization depends on the pygame-ce SDL_image/NanoSVG build; the renderer displays an explicit warning if a sprite fails to load, not a fallback blob.
  - Actual sprite sizing, animation, movement/combat tuning and browser performance need playtesting.
- Integration notes and initialization order:
  - The port stays under the repository root; original JavaScript files under `src/` remain untouched.
  - Level 1 enemy count is four on Easy, matching `enemyCountFor(1, 'easy')`; source spawn coordinates/platform indices are used.
  - Pygbag's async loop and in-project asset requirements are documented in the Python README.

---

## Python/Pygame Port — Slice 4 Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S4.md`*

- Agent number and module: Python migration, slice 4 (all playable character sprites and selection).
- Source files created/modified:
  - Copied original assets:
    - `assets/characters/orca/sheet-classic.svg`
    - `assets/characters/raccoon/sheet-classic.svg`
    - `assets/characters/octopus/sheet-classic.svg`
    - `assets/characters/fox/sheet-classic.svg`
  - Shared sprite loader: `orca_game/sprites.py`.
  - Player data/selection and app key handling: `orca_game/models.py`, `game.py`, `app.py`.
  - Rendering and HUD: `orca_game/renderer.py`.
  - Tests: `tests/test_character_selection.py`, `test_character_sprites.py`; expanded original animation tests.
  - Documentation: `README.md`, `MIGRATION_STATUS.md`, root `README.md`.
- Public API (exports, args, return values, events):
  - `SUPPORTED_CHARACTERS` lists `orca`, `raccoon`, `octopus`, `fox`.
  - `CharacterSpriteSheets.draw(target, player, screen_x, screen_y, animation_time, shooting=False)` selects and draws the source sheet frame for `player.character_type`.
  - `animation_state(player, character_type, shooting=False)` maps movement to each sheet's animation rows.
  - `Game.select_character(character_type)` validates and switches between the four character IDs.
  - The Pygame app handles keys 1–4 to select Orca, Raccoon, Octopus or Fox.
- Dependencies and expected interfaces:
  - Runtime: Python 3.10+ and pygame-ce 2.5.8+.
  - Tests: pytest. Browser package: pygbag.
  - Assets use the original 4-column × (6 or 7) row 384×256 SVG sheet layout from `src/player/characterManifests.js`.
- State fields read:
  - `Player.character_type`, x/y/width/height, vx/vy/facing, invulnerability_seconds and current shooting state.
- State fields this module may mutate:
  - The selection method updates `Player.character_type`; sprite loader caches rasterized frame surfaces and scaled/flipped frames.
- Setup and usage instructions:
  - From the repository root: `py -m pip install -e ".[test,web]"`
  - Desktop: `py main.py`; switch character with 1–4.
  - Tests: `py -m pytest`.
  - Browser: `py -m pygbag .`.
- Test command:
  - `py -m pytest` from the repository root.
- Tests actually executed:
  - No tests from this slice have been run directly from the branch. Tests for selection validation, animation row selection and all four original SVG layouts were added but remain unverified in a local Pygame installation.
  - Previous 20-check temporary harness result does not cover this slice.
- Passed / failed / not run:
  - Implemented but untested: all four original character sprite loaders, shared row selection, keyboard switching and HUD label.
  - Not run: committed `py -m pytest`; actual SVG rasterization and render; full Pygame desktop start; Pygbag build/browser run.
  - Reason: pygame-ce is not installed in the available execution environment; cannot verify SDL_image/NanoSVG or browser rendering here.
- Requirement status (implemented and tested / implemented untested / partial / not implemented):
  - Partial: the four source character sheets are packaged and the renderer can select them, but only the classic palette is wired; character-specific profiles, victory pose effects, and animation pose transforms from the original JavaScript implementation remain unported.
- Known issues and limitations:
  - Character switching is currently via keys 1–4, not a menu.
  - Only the classic palette sheet per character is included; other Orca colour palettes are not yet integrated.
  - The shared renderer plays the source sheet's frame rows, but does not yet port the complete JavaScript `OrcaAnimation` victory pose/effect layer.
  - Character artwork is unverified until tested with the installed pygame-ce SDL_image/NanoSVG build.
- Integration notes and initialization order:
  - All new work remains under the repository root; the original JS game is still untouched.
  - The source's attack state takes precedence over hurt/invulnerability when shooting; the shared Python state selection has been aligned to that priority.
  - Pygbag assets must stay under the project directory; all four sheets are copied under `assets/characters/`.

---

## Python/Pygame Port — Sunken Ruins Slices 2–4 Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S9.md`*

- Agent number and module: Python migration, campaign levels 4–6.
- Source files created/modified:
  - `orca_game/world.py` — authored layouts for Sunken Ruins Dives 1–3.
  - `orca_game/puzzle.py` — Level 4 mirror/receiver and magnetic-relic puzzle.
  - `orca_game/level_five.py` — Level 5 sluice/current/magnetic relic/archive-weight puzzle.
  - `orca_game/level_six.py` — Level 6 magnetic-core/mirror/valve puzzle and timed boss weakness.
  - `orca_game/game.py` — Level 4–6 composition, current/hazard integration and Ruin Colossus encounter wiring.
  - `orca_game/renderer.py` — mirror beams, currents, sluices, magnetic controls, relic/core, weights, cradles and pressure valves.
  - `orca_game/app.py` — F4/F5/F6 level shortcuts.
  - `tests/test_level_four.py`, `test_level_five.py`, `test_level_six.py`.
  - `README.md`, `MIGRATION_STATUS.md`.
- Public API (exports, args, return values, events):
  - `create_campaign_level(4|5|6)` returns immutable authored campaign layout metadata.
  - `LevelFourPuzzle`, `LevelFivePuzzle` and `LevelSixPuzzle` expose `devices`, `states`, `progress`, `completed`, `nearest(player)`, `interact(player)`, `update(dt)` and `update_currents(player)`.
  - `LevelSixPuzzle` additionally exposes `sonar(player)` and `is_boss_vulnerable()`; the latter returns true only during the 1.8-second exposure window after the full sanctuary puzzle is complete.
  - `Game(level_number=4|5|6)` composes the corresponding world and puzzle; Level 6 connects the source boss ID `ruin-colossus` to the shared boss system.
  - No JavaScript APIs or save format are changed.
- Dependencies and expected interfaces:
  - Python 3.10+, pygame-ce, pytest; Pygbag for web packaging.
  - Simulation/puzzle modules are designed to remain usable without creating a Pygame window.
- State fields read:
  - Player position/centre/flow state; authored platform, hazard and spawn records; puzzle device states; boss vulnerability timer.
- State fields this module may mutate:
  - Player current-flow vector; puzzle device states and movable-object stop indices; puzzle beam records; timed Ruin Colossus weakness window; Game's active boss state.
- Setup and usage instructions:
  - From the repository root: `py -m pip install -e ".[test,web]"`
  - Tests: `py -m pytest`
  - Desktop: `py main.py`
  - Browser: `py -m pygbag .`
  - F4 starts Sunken Ruins Dive 1; F5 starts Dive 2; F6 starts Dive 3.
- Test command:
  - `py -m pytest` from the repository root.
- Tests actually executed:
  - No committed pytest test has been executed in this environment.
  - New regression coverage is committed for each level's authored geometry, pickups/checkpoints/badges, puzzle prerequisite sequence, currents, beam reflection/damage, boss spawn and weak-point timing.
- Passed / failed / not run:
  - Not run: committed `py -m pytest`, Pygame desktop launch, real SVG rasterization, visual playtesting, Pygbag packaging and browser execution.
  - Reason: pygame-ce is not installed in the available runtime and the environment could not resolve `github.com` to clone the branch for local test execution.
  - No GitHub Actions workflow was run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented):
  - Implemented but unverified: static layouts and primary puzzle/encounter logic for Sunken Ruins Dives 1–3.
  - Level 4: three reflected guardian lantern paths, three receivers, magnet/relic cradle, optional sentinel deflector and shield, harmful exposed statue-eye beam.
  - Level 5: reservoir and west-current sluices, 3-position polarity, gated iron relic/cradle, east waterwheel sluice, two-step archive weight/pressure plate and four player-current fields.
  - Level 6: sanctuary weight/pressure plate, west attractor/east repeller, magnetic core moved to both cradles, mirror/prism path, two pressure valves/current regions, Ruin Colossus encounter and sonar-gated 1.8-second weak point.
  - Original player/enemy/guardian SVG sprites continue to be loaded from the migrated asset bundle. The player renderer does not use a procedural blob fallback.
  - Not implemented: continuous rigid-body/magnetic force simulation for movable objects; the current port uses authored stop positions and E interactions.
  - Remaining campaign levels 7–21, other guardian integrations, Echo encounters, Convergence, full progression/save, co-op, full UI/audio remain outstanding.
- Known issues and limitations:
  - Level 4/5/6 movable objects snap between authored stops on E rather than following full continuous magnetic/physics forces.
  - Level 6 source layout has no one-way ledges; a reachable badge is placed on its broad solid floor instead of applying the source's middle-one-way-platform placement formula.
  - Beam tracing for Level 4 and Level 6 currently covers the authored core routes; it is not a general port of every JavaScript LightBeamSystem blocker/mirror feature.
  - Pygame CE SVG rasterization and display rendering have not been verified visually in this environment.
- Integration notes and initialization order:
  - All new work remains under the repository root; the original JavaScript game and existing browser build remain the source of truth.
  - `Game._step` updates the active puzzle, currents, physics, interactions, boss, hazards and exit gating in the same fixed-step loop.
  - Level 6 boss damage is gated through `LevelSixPuzzle.is_boss_vulnerable()`; Q pulses the sonar and opens the temporary vulnerability window only after all required sanctuary states are active.

---

## Python/Pygame Port — Slice 10 Handoff: Echo Caverns

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S10.md`*

- Feature branch: `feature/pygame-trench-levels-7-9`
- Base branch: `feature/pygame-port`
- Scope: campaign Level 7 — Deep Sea Trench / Echo Caverns, including its optional Acoustic Memory Chamber.
- Status: implementation and regression tests authored; execution and visual acceptance pending.
- Main JavaScript game: unchanged.

### Files created or modified

- Added `orca_game/level_seven.py`:
  - Three sonar-revealed campaign beacons.
  - Resonant crystal relay that activates the gallery receiver.
  - Optional acoustic memory chamber with a four-pulse bounded buffer.
  - Material-tagged stone/hollow return capture, replay ordering, cancellation, two-origin threshold and temporary optional-cache reveal.
  - Recording/playback remain transient; no save schema change.
- Modified `orca_game/world.py` with the authored Level 7 layout, hazards, decorations, spawn points, pickups, checkpoint, badge and Trench theme.
- Modified `orca_game/game.py` to compose LevelSevenPuzzle, provide level guidance and use the correct world name for badge feedback.
- Modified `orca_game/renderer.py` to draw the memory chamber bounds, stone/hollow surfaces, console, recording origins and replay pulse cue.
- Modified `orca_game/app.py` to add F7.
- Added `tests/test_level_seven.py`.
- Updated `tests/test_campaign.py`, `README.md` and `MIGRATION_STATUS.md`.

### Controls and gameplay

- F7 starts Echo Caverns.
- Q reveals nearby beacons. Inside the authored chamber bounds, Q also records a pulse origin and the material surfaces within sonar range.
- E activates a revealed beacon or moves the resonant crystal.
- E at the chamber console starts replay; E again cancels replay without deleting recordings.
- The optional cache appears after replay when the recordings contain both required material returns from sufficiently separated origins. The cache must still be interacted with.
- The memory cache is not part of the four-step required campaign objective.

### Deliberate simplifications / remaining work

- The Python acoustic memory implementation captures material-tagged surface hits by range; it does not yet port the JavaScript runtime's full ray/surface propagation, attenuation, signature traces or 256-trace cap.
- Replay currently shows the recorded pulse origins as simple wave cues. It does not yet render the full copied echo trace animation.
- No synthesized replay audio, panning, Sound Radar setting integration or co-op player-slot attribution is implemented.
- The Deep Sea Trench's bioluminescence darkness/occlusion system is not yet ported.
- Level 8 Vent Labyrinth, Level 9 Rift Below and the Abyss Emperor encounter remain unported.
- No save fields were added. Recording and playback are transient and are discarded when a new Game instance is created.

### Verification

Focused command from the repository root:

```powershell
py -m pytest tests/test_level_seven.py tests/test_campaign.py
```

Then run the full `py -m pytest`, desktop launch, and Pygbag build/browser smoke test. These have **not** been run in this environment. No GitHub Actions workflow was triggered, consistent with the existing migration handoff's local-verification preference.

Do not mark the slice verified or merge it until the tests, desktop launch and browser smoke test have been run. In particular, verify Level 7 movement through the memory chamber, Q recording from two distinct origins, replay cancellation, optional cache interaction and main-objective completion without using the cache.

---

## Python/Pygame Port — Slice 11 Handoff: Level 7 sonar-buffer test correction

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_S11.md`*

- Feature branch: `fix/pygame-level7-sonar-origin-test`
- Base branch: `main`
- Scope: correct a stale expected coordinate in the Level 7 acoustic-memory buffer regression test and its port README status.
- Status: code/documentation change committed; pytest execution and gameplay acceptance pending.
- Main JavaScript game: unchanged.

### Files changed

- `tests/test_level_seven.py`
  - Corrected the bounded-buffer assertion from 2333 to 2300.
  - The test helper `player_at(center_x, center_y)` subtracts half the player dimensions before constructing the player, so the supplied x coordinate is already the player's centre. `LevelSevenPuzzle.sonar()` records `Player.center_x`; the oldest retained pulse after six recordings is therefore centred at 2300.
  - No gameplay implementation change was required.
- `README.md`
  - Replaced the stale claim that the current implementation records the swimmer's left edge with the actual test-fixture mismatch.

### Verification

- Inspected `Player.center_x` in `orca_game/models.py`, the sonar origin in `orca_game/level_seven.py`, and the test fixture in `tests/test_level_seven.py`.
- **Not run:** `python -m pytest tests/test_level_seven.py`, full `python -m pytest`, desktop launch, Pygbag build/browser smoke test.
- No GitHub Actions workflow was triggered, following the existing Pygame migration handoff's local-verification preference.
- Do not claim the test passes until it is run in an environment with the port's dependencies installed.

### Remaining work

- Run the focused and full pytest suites from the repository root when the Pygame CE environment is available.
- Continue with the confirmed parity gaps in `README.md` and `MIGRATION_STATUS.md`; the next substantial source gap currently documented is the Level 18 Pressure Throne puzzle and its valve-gated water, pressure fields, relay and boss-station dependencies.
- Desktop and Pygbag/browser visual acceptance remain outstanding.

---

## Python/Pygame Port — Character Sprite Slice Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_PORT_SPRITES.md`*

- Agent number and module: Python migration, character sprite integration (continuation of the Level 1 port).
- Branch: `feature/pygame-port`.
- Source files created/modified:
  - `orca_game/sprites.py` — shared lazy-loaded character sprite-sheet system.
  - `orca_game/models.py` — selected character identifier on player state.
  - `orca_game/game.py` — validated `select_character(character_type)` method.
  - `orca_game/app.py` — number-key character selection.
  - `orca_game/renderer.py` — shared character rendering, explicit missing-art warning and active-character HUD label.
  - Original art copied unchanged into `assets/characters/{orca,raccoon,octopus,fox}/sheet-classic.svg`.
  - `tests/test_character_selection.py`, `test_character_sprite_loading.py`, and expanded `test_sprites.py`.
  - `README.md`, `MIGRATION_STATUS.md`, root `README.md`.
- Public API (exports, args, return values, events):
  - `SUPPORTED_CHARACTERS` lists the four supported player character IDs.
  - `animation_state(player, character_type, shooting=False)` selects the authored animation row for each character.
  - `CharacterSpriteSheets.ready(character_type)`, `error_for(character_type)` and `draw(...)` expose loading and rendering status.
  - `Game.select_character(character_type)` switches character art and rejects unknown IDs with `ValueError`.
  - Keys 1–4 select Orca, Raccoon, Octopus and Fox respectively.
  - No campaign save schema or browser game API was changed.
- Dependencies and expected interfaces:
  - Python 3.10+ and pygame-ce 2.5.8+.
  - Tests use pytest. The SVG-loading test uses SDL's dummy video driver and does not open a visible window.
  - Original sprite sheets are 4 columns × 384 × 256 pixels per frame. Orca has seven rows; Raccoon, Octopus and Fox have six.
- Art / runtime behaviour:
  - Sprite frames are loaded lazily from local SVG files and cached after rasterization.
  - The renderer chooses the correct state row, cycles the four authored frames, flips for facing direction, and draws damage blinking / shield overlay.
  - No procedural body substitute is drawn when an art sheet fails; the renderer reports an explicit sprite-load warning instead.
  - Only the classic palette is wired in this slice. Other authored colour palette files and palette selection remain future work.
- Tests added:
  - Asset tests assert the four character SVGs exist and have the expected canvas dimensions, frame count and animation labels.
  - Character-selection tests cover all IDs and reject unknown IDs.
  - SVG loader tests rasterize and slice the original sheets under SDL's dummy display driver.
- Tests actually executed:
  - No current branch tests were executed in this environment. It does not have pygame-ce installed, and repository checkout/network access is unavailable in the container.
  - No GitHub Actions workflow was triggered, per the user's preference.
- Passed / failed / not run:
  - Implemented: original classic character artwork is present, referenced by the shared loader and selected by runtime state.
  - Not run: committed `py -m pytest`, actual desktop render, SVG rasterization on the user's target machine, Pygbag build/browser run and visual acceptance.
  - Do not claim sprite rasterization or tests passed until those commands have been run with pygame-ce installed.
- Requirements implemented and remaining:
  - Implemented: Orca, Raccoon, Octopus and Fox sprite-sheet integration; number-key selection; animation row mapping; asset structure and loader tests.
  - Still not implemented: other four palette variants and palette menu; distinct character balance/stat tuning; full menu-driven character selection; additional campaign levels and puzzle content; remaining enemy species and boss families; co-op; full progression and save/load; complete UI and audio.
- Integration notes:
  - All changes are under the repository root (plus migration documentation). The original JavaScript game and its source assets under `src/` remain untouched.
  - Level 1 is still the only playable ported campaign stage. It already includes the first walker encounter, basic coral-device puzzle, seedshots, pickups, hazards, lives, checkpoints and exit gate from prior migration slices.
  - On Windows, install from the repository root with `py -m pip install -e ".[test,web]"`; run `py -m pytest`, `py main.py` and `py -m pygbag .`.

---

## Python/Pygame Port — Original Character Sprite Integration

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_PYGAME_SPRITES.md`*

- Agent number and module: Python migration, original player sprite rendering.
- Source files created/modified:
  - `orca_game/sprite_manifest.py`
  - `orca_game/sprites.py`
  - `orca_game/renderer.py`
  - `orca_game/models.py` (deduplicated player/projectile fields)
  - `orca_game/game.py` (restored six-stage campaign controller after an incompatible simplified controller edit; game imports pure sprite metadata rather than importing Pygame)
  - `tests/test_character_sprite_loading.py`
  - `orca_game/combat.py` was removed because it duplicated pickup, damage, life and checkpoint behaviour already owned by the campaign `Game` controller.
- Public API:
  - `CharacterSpriteSheets.ready(character_type)` loads/caches the original classic SVG sheet and splits all 4×rows frames.
  - `CharacterSpriteSheets.error_for(character_type)` describes load failures.
  - `CharacterSpriteSheets.draw(target, player, screen_x, screen_y, animation_time, shooting=False)` renders one animated source-art frame and returns whether the sheet was drawn.
  - `SUPPORTED_CHARACTERS` lists Orca, Raccoon, Octopus and Fox.
  - `animation_state(player, character_type, shooting=False)` selects the source animation row.
- Art reuse:
  - Uses the original files in `assets/characters/{orca,raccoon,octopus,fox}/sheet-classic.svg`; no replacement or newly fabricated character silhouette is used.
  - Orca uses its seven authored rows (idle, swim, swimUp, swimDown, attack, hurt, victory). The other three use their six authored rows (idle, swim, jump, fall, attack, hurt).
  - Pygame CE rasterizes the SVG source through `pygame.image.load_sized_svg`, with `pygame.image.load` fallback for builds without the sized helper.
  - The renderer displays an explicit asset-load warning rather than a procedural body if the source sheet cannot be loaded.
  - The renderer continues using the existing source-art loaders for all 15 enemies and all campaign/Echo/finale guardians.
- Dependencies and expected interfaces:
  - pygame-ce 2.5.8+ with SDL_image SVG support; pytest for tests; pygbag for browser packaging.
  - The game controller is still independent of Pygame and imports only pure sprite metadata.
- Tests added/updated:
  - Existing tests validate sheet dimensions, state mappings, SVG loading and frame slicing.
  - Added a regression test that rasterizes and draws all four source sheets to an alpha surface and asserts non-empty visible pixels.
- Tests actually executed:
  - Not run in this environment. pygame-ce is not installed and network access to install it is unavailable.
  - The committed SDL rasterization tests, full pytest suite, desktop rendering and Pygbag/browser build remain unverified.
- Requirement status: implemented, verification pending.
- Integration and campaign preservation:
  - The existing six-stage controller (Levels 1–6), puzzle systems, enemy encounters, Coral Warden/Ruin Colossus encounters and progression behaviour remain in `game.py`.
  - The current Python project remains in the repository root on `feature/pygame-port`; the original JavaScript browser game is unchanged.
- Known limitation: only the classic character palette sheets are packaged for the Python port at this stage. Additional palette selection, character-specific victory effects and complete parity checks are still outstanding.

---

## Sound Radar Integration Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_SOUND_RADAR.md`*

- Agent number and module: Cross-cutting F-03 Sound Radar integration (audio, UI and runtime event path)
- Source files created/modified:
  - Created `tests/integration/sound-radar.test.mjs`
  - Updated `docs/BACKLOG.md`
  - Updated `docs/AUDIO_API.md`
  - Updated `docs/project/ARCHITECTURE.md`
  - Updated `docs/project/ACCEPTANCE_AND_VERIFICATION.md`
- Public API (exports, args, return values, events): No public API changes. The test drives the existing `createGameRuntime()` and `puzzle.sonarTarget` event.
- Dependencies and expected interfaces: Existing AudioManager, EventBus, UIManager and world sonar target payload.
- State fields read: `settings.soundRadarEnabled`, `settings.sonarCaptionsEnabled`, AudioManager sound-enabled state.
- State fields this module may mutate: Tests only toggle the existing in-memory settings and audio mute flag; no persistent schema change.
- Setup and usage instructions: Run the focused test from repository root with `node --experimental-default-type=module --test tests/integration/sound-radar.test.mjs`.
- Test command: Focused integration test, then `npm test`, `npm run check`, and `npm run build` from `src/`.
- Tests actually executed: None in this environment. The GitHub repository was accessed through the repository connector; there is no checked-out working tree available for running Node or browser tests.
- Passed / failed / not run: Not run. No claim of passing.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Sound Radar runtime already merged in PRs #51–#53. This change adds deterministic composition-root regression coverage for left/right stereo pan and independent radar/caption/effects-mute settings; test is authored but unexecuted. Manual browser acceptance remains outstanding.
- Known issues and limitations:
  - Real browser audio unlock and stereo direction have not been listened to.
  - Levels 7–9 have not been played through with headphones/speakers, Sound Radar disabled, captions-only, or sound effects muted.
  - Co-op sonar from both player positions and colour-independent visual accessibility still need browser acceptance.
  - GitHub Actions status for the current main commit was not reported by the repository workflow endpoint.
- Integration notes and initialization order: No runtime wiring changed. The new test injects a deterministic Web Audio stub before constructing `createGameRuntime()`, then emits the existing `puzzle.sonarTarget` event through the shared bus. Save schema remains unchanged.

---

## F-05 The Surface — implementation handoff

*Source: `docs/project/architecture/handoffs/F05_SURFACE_HANDOFF.md`*

- Agent number and module: Shared Pygame environmental mechanics; integrated Arctic surface traversal slice.
- Source files created/modified: `orca_game/surface.py`, `environment.py`, `world.py`, `game.py`, `camera.py`, `renderer.py`, `resume_data.py`, `tests/test_surface.py`, `README.md`, and `MIGRATION_STATUS.md`.
- Public API: `SurfaceProfile`, `SurfaceSystem`, `arctic_surface_profile()`, per-diver `state_for()`, `update_after_swim()`, `update_airborne()`, `camera_lookahead()`, `resume_state()`, `validate_resume_state()`, and `restore_resume_state()`.
- Dependencies and expected interfaces: Existing `Player`, `InputState`, `SwimPhysics`, `BreathSystem`, `Camera`, and `CampaignLevel` data models. The surface system is opt-in via `CampaignLevel.surface_profile`.
- Authored integration: Campaign Levels 13–15 use the five existing under-ice breath-pocket coordinates as openings in a waterline at Y=70. Non-Arctic campaign levels and Tide Trials do not instantiate surface traversal.
- Behavior: Ice cover blocks upward crossings outside openings. An upward crossing through an opening requires the authored minimum vertical momentum; a successful breach follows a bounded ballistic arc with water/air drag; re-entry is permitted only through an authored opening, while solid ice blocks other returns. Low-speed upward contact at an opening supports a held-input spyhop. Camera look-ahead is updated during play and restored with the run.
- Per-diver state: Breath, grace and damage timers are independent for P1/P2. Surface airborne/spyhop state is also independent. Checkpoint and void-fall recovery reset the affected diver's air and surface state.
- Persistence: Resume snapshots include validated per-diver breath timers and surface airborne/spyhop timers/flags, in addition to the player's motion state. Validation rejects malformed, non-finite, out-of-range and unowned co-op state. JavaScript live-save import remains unchanged and does not claim support for this Pygame-only extension.
- Test command: `python -m pytest tests/test_surface.py tests/test_environment.py` from the repository root.
- Tests actually executed: Not run in this environment; GitHub Actions has no run for the current feature head.
- Passed / failed / not run: Not run; no test result is claimed.
- Requirement status: Intentional Pygame-only Arctic traversal extension; its scope is documented in `AGENTS.md` under *Port-only features*. This is not a pending source-parity feature.
- Source parity decision: The JavaScript reference defines under-ice breath zones but no waterline crossing, breach, ballistic re-entry or spyhop. Pygame owns these additional actions; no JavaScript behavior is implied or required.
- Remaining acceptance: Run focused and full pytest suites, inspect the desktop build, and package/run Pygbag in a browser. These are runtime-quality gates, not PP-6 documentation or source-parity gates.

---

## Gravity Wells — Specialist Handoff

*Source: `docs/project/architecture/handoffs/GRAVITY_WELLS_HANDOFF.md`*

- Agent number and module: Gravity Wells / shared PuzzleSystem mechanic
- Source files created/modified:
  - `src/worlds/PuzzleSystem.js`
  - `src/worlds/puzzle-data.js`
  - `tests/worlds/PuzzleSystem.test.mjs`
  - `README.md`
  - `docs/level-design/MECHANICS.md`
  - `docs/level-design/PUZZLE_SYSTEMS.md`
  - `docs/level-design/CAMPAIGN_STAGES.md`
  - `docs/BACKLOG.md`
  - `docs/project/ACCEPTANCE_AND_VERIFICATION.md`
  - `docs/project/ARCHITECTURE.md`
- Public API (exports, args, return values, events): No public API or event changes. The existing `PuzzleSystem.update(dt, actors, bossState, sensorEnemies, collisionRects)` contract is reused.
- Dependencies and expected interfaces: Existing polarity devices, puzzle state/object-position maps, magnetic pushable device definitions, the supplied level platform rectangles and the normal player physics/collision step.
- State fields read: Polarity controller states, field prerequisites, allowlisted object definitions and positions, player position/velocity/alive state, authored object bounds/stops and collision rectangles.
- State fields this module may mutate: Player `vx/vy`; allowlisted object positions and their existing stop-state values. No new persistent state is introduced.
- Setup and usage instructions: Interact with a rune anchor to cycle dormant → attract → repel. Fields are data-authored in `magneticFields`; object targets must be explicitly allowlisted magnetic pushables. Player fields opt in with `affectsPlayers: true`.
- Test command: From `src/`, run `node --experimental-default-type=module --test ../tests/worlds/PuzzleSystem.test.mjs`, then `npm test`, `npm run check`, and `npm run build`.
- Tests actually executed: None. This environment provided repository file/PR operations but no repository shell. GitHub Actions had no run/status associated with the latest PR head at the time of handoff.
- Passed / failed / not run: Not run. Do not treat authored regression tests as passing until the commands above run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Implemented, untested. Added aggregate player acceleration capped at 260 units/s²; aggregate object displacement capped at 16 world units per tick; deterministic object substeps of at most 8 units; solid-platform collision and downward one-way-platform landing; Level 20's distinct attract/repel root-weight routes; Level 21's final root-anchor route; regression coverage for force caps, collisions, authored routes and save/restore.
- Known issues and limitations:
  - Full automated test/check/build verification and real-browser solo/co-op acceptance remain outstanding.
  - Gravity does not affect enemies, companions or projectiles and does not interrupt guardian attacks. The existing recovery-gated Frost Jötunn station remains the encounter vulnerability control.
  - Tune field strength, platform clearances, player control feel and object-route timing in browser.
  - The seven Echo Trials and The Convergence retain their existing object-only gravity-well puzzles.
- Integration notes and initialization order: No new system or initialization dependency. `WorldSystem` already passes level platform rectangles into `PuzzleSystem.update`; player forces are applied before the subsequent normal player physics update, while object motion resolves against those rectangles inside `PuzzleSystem`. Co-op actors are processed independently. Polarity and object positions use the existing puzzle snapshot; force accumulators and velocities remain transient.
