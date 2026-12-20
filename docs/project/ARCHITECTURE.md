# Architecture: integration status, interfaces and terrain handoff

> Consolidated on 2026-12-20 from 3 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [Orca Adventure Integration Status](#orca-adventure-integration-status) — `docs/project/architecture/INTEGRATION_STATUS.md`
- [Orca Adventure Shared Interface Contract](#orca-adventure-shared-interface-contract) — `docs/project/architecture/INTERFACES.md`
- [Campaign Terrain: Swim-Through Layout — Handoff](#campaign-terrain-swim-through-layout--handoff) — `docs/project/architecture/CAMPAIGN_TERRAIN_SWIM_THROUGH_HANDOFF.md`

---

## Orca Adventure Integration Status

*Source: `docs/project/architecture/INTEGRATION_STATUS.md`*

**Contract:** 1.0.0 · **Build status:** Not release-ready · **Last reviewed:** 2026-12-08

This file describes the Pygame port's integrated application. Behavioral source requirements are represented in `AGENTS.md`, `docs/PARITY_AND_ACCEPTANCE.md`, and the matching Pygame modules. The archived JavaScript source may be consulted at tag `javascript-final`, but it does not override the current Pygame source tree.

### Current campaign shape

The canonical configuration is `src/game-config.js`:

- **21 regular campaign levels** across **seven worlds**, three levels per world.
- **Seven campaign guardians**, one at the end of each three-level chapter.
- **Seven bonus guardian-echo stages**, unlocked by collecting all 21 campaign badges.
- **The Convergence**, a separate final stage unlocked after all seven echoes are completed.
- The regular campaign courses use five 4,800-unit sections (24,000 world units total); bonus and final stages are separate level types.

### Integration status

| Area | Current implementation | Verification / remaining gap |
|---|---|---|
| Runtime / composition | `src/main.js` composes player, progression, audio, save, UI and campaign world systems under one application loop. Frame failures now pause simulation and audio, release controls, report through `onRuntimeError`, and keep the DOM UI responsive until `runtime.resume()` is called. | Add a browser-level fault-injection check; browser acceptance remains outstanding. |
| Player / characters | Orca, Raccoon, Octopus and Fox are configured as selectable characters. Fox artwork remains pending. | Automated player tests; verify animation appearance and character movement in browser. |
| Worlds / levels | `src/worlds/WorldSystem.js` manages 21 campaign levels, seven world themes, bonus echoes and the final Convergence stage. | Automated level/layout/runtime tests; visual level-by-level review remains outstanding. |
| Puzzle mechanics | F-06 now includes an optional, data-driven ecosystem-field acceleration layer for explicitly tagged creature schools, in addition to the Anemone Gardens whistle-led route: a whistle-attracted glowfish school follows its authored waypoint path onto a creature-only, latching pressure plate that opens a hidden grotto gate. The route reuses existing school, call, plate and gate primitives and does not gate campaign completion. W-3 Bioluminescence adds a bounded darkness mask to Deep Sea Trench levels 7–9, with player lanterns, authored glowfish/crystal/sponge lights, seedshot glow-spores, solid-platform occlusion and faint hazard outlines; W-2 Sentinel beams extend dynamic light tracing with visible harmful statue-eye rays, pushable relic shadow blockers and mirror-routed sentry sensors in the optional Level 4 Sunken Ruins route. Gravity Wells use gated player fields, deterministic overlapping-force caps and collision-aware allowlisted object routing. Pressure plates support optional persistent latching for sequential object cradles. Level 13's glacier lip remains solid to movement but passes light to the authored refraction receivers. F-07 includes a bounded authored-puzzle solver plus deterministic UTC Tide Trials generation, three difficulty tiers, safe-layout/solution validation, seed+tier share codes and a playable standalone arena. | Regression coverage covers F-06 field steering/source gating/response tags/immunity, the school-call/creature-plate/gate path and authored optionality, alongside the 29-puzzle catalogue, daily seed/tier reproducibility, share-code round trips and unsafe-layout rejection. The solver abstracts travel between devices; generated arenas are currently compact and hazard-free. Focused W-2 ray/blocker/mirror/Level 4 authoring coverage and runtime solo/co-op beam-damage integration tests are added; focused/full test/check/build, exact Actions results and browser/co-op acceptance remain pending. W-3 includes focused visibility/occlusion/render tests plus live solo/co-op world integration tests for lantern ownership, Trench-only activation and cleanup outside the Trench; full automated gates, same-SHA Actions, browser, performance and accessibility acceptance remain pending. |
| Acoustic memory | Optional Level 7 Echo Caverns chamber reuses PuzzleSystem's acoustic surfaces: it records a bounded shared buffer of in-bounds sonar pulses with player origins, then replays them visually with synthesized panned sonar pings. A multi-origin material-signature check reveals a hidden optional cache; replay is non-interactive and transient. | Unit/level-authoring and audio integration regression tests are authored. Focused/full test, check/build, exact-SHA Actions, Level 7 reachability, solo/co-op playback, Sound Radar mute, save/restore and browser audio acceptance remain pending. |
| Enemies / bosses | Fifteen regular enemy types (including seven fish), seven campaign guardians, seven empowered echo encounters and the Primordial Convergence finale. | Automated encounter tests; verify collision, combat feel and every boss pattern in browser. |
| Progression | Lives, score milestones, checkpoints, power-ups, difficulty records, campaign badges, the 22-entry Expedition Journal catalogue, seven derived realm-completion rewards, audited Journal facts and habitat-grouping disclaimer, boss progression, bonus unlocks and final-stage completion. | Catalogue, guardian scan, realm-reward and Journal disclaimer tests added; verify sonar discovery, reward display and save/load end-to-end in browser. |
| UI / map | Setup, character selection, seven-realm Expedition Journal with completion bars and earned pod-marking crests in the Expedition Atlas, HUD, pause, profile/badges, victory, recovery, save/load and touch controls, including WHISTLE and LOW PULSE touch controls. | DOM tests; browser visual, keyboard, accessibility and device acceptance outstanding. |
| Audio | Synthesized music/effects, guardian tracks, bonus-stage remixes, Convergence music, Orca Voice calls, spatial sonar returns and accessible captions are integrated. F-02 adds data-authored adaptive motifs for all 21 campaign levels and seven Echo Trials: Coral Coast levels 1–3 use hand-authored phrases, later levels derive bounded notes from required puzzle devices and realm scales, and each Echo has a distinct remix layered over its Echo music track. Solved devices add synthesized note layers, puzzle completion resolves a cadence, and motif progress/completion is rebuilt from saved device states without a save-schema change. Non-colour HUD pips expose motif progress when music is muted. | Focused audio and composition-root regression tests added for motif scheduling, completion, event wiring and restore reconstruction; automated suites/check/build and browser audio acceptance remain unverified. The seven Echo remixes are implemented; automated verification and browser audio acceptance remain outstanding. |
| Save / load | Portable JSON save/load preserves profile, campaign progression, managers and validated active-world/encounter state. | Automated validation and round-trip tests; manual browser download/file-picker acceptance outstanding. |
| Build / delivery | Standalone HTML build and GitHub Actions artifact workflow. | Verify the workflow run for the exact current `main` commit; artifact generation is not browser acceptance. |
| QA | Repository-level Node tests, syntax checks and standalone build. Focused regressions cover the F-07 solver, 29 authored puzzles, daily UTC seeding, all three tier plans, share-code recreation and generated-layout rejection. | Automated suites, syntax checks, build and GitHub Actions have intentionally not been run in this implementation pass. Browser acceptance for daily tiers, share-code entry, co-op and campaign-save isolation remains outstanding. |

### Product feature roadmap

`docs/BACKLOG.md` is the canonical backlog for cross-cutting product features. F-01 Orca Voice is Implemented (verification pending); F-02 Adaptive Level Song is implemented (verification pending) in [PR #92](https://github.com/arminkazim7/orcagame/pull/92): authored motifs now cover all 21 campaign levels and seven Echo Trials, with solved-device note layers, completion cadences, Echo-track integration, restore reconstruction and non-colour HUD progress. Automated verification and browser acceptance remain outstanding. F-07 Tide Trials is Implemented (verification pending): the bounded authored-puzzle solver, deterministic UTC daily generator, three tiers, generated-layout and solver-action bounds, share-code reproduction and playable menu/runtime integration are implemented. See `docs/level-design/PUZZLE_SYSTEMS.md` and `docs/level-design/PUZZLE_SYSTEMS.md`. Automated suites, build, GitHub Actions and browser/co-op acceptance remain outstanding. Features are not Done until their runtime implementation, tests, save/restore, accessible visual and audio feedback, documentation, and browser acceptance are complete. Per-level and per-world puzzle mechanics remain tracked separately in `docs/BACKLOG.md`.

### Verification procedure

Run from `src/`:

```sh
npm test
npm run check
npm run build
```

The tests live in the repository-level `tests/` directory and are run by `src/run-tests.mjs`. Use the GitHub Actions run for the exact current `main` commit as the authoritative CI result. Do not copy old pass counts from specialist handoffs into current status reports.

### Architecture notes

- `docs/project/ARCHITECTURE.md` defines the current shared contracts; implementation details in source are authoritative where the application has evolved.
- `src/main.js` and `src/worlds/WorldSystem.js` are the integrated runtime path. The standalone `src/engine/` modules are reusable engine code and are not necessarily the active campaign loop, camera or collision implementation.
- Performance work should be measurement-led: capture update/render timings on representative large levels before adding spatial indexing or other complexity.
- W-4 Anchor and Slingshot adds data-authored, per-player kelp grips to Kelp Forest Levels 10–12. Holding Interact pins a player and suppresses current force; release applies a bounded impulse along the active, condition-gated flow. Visible hold/release cues and transient reset handling are integrated. `tests/worlds/KelpAnchorSystem.test.mjs` covers grip, flow-aligned bounded release, co-op independence, invalid authoring, level scope, physics pinning and stale-hold cleanup; `tests/integration/kelp-anchors.test.mjs` adds live Level 10 solo/co-op coverage. Full automated gates, same-SHA Actions, browser collision/feel, save/restore, recovery and accessibility acceptance remain pending.
- `docs/` describes public APIs; update it when signatures, defaults, schema versions, paths or behavior change.
- Handoff files under `src/` record earlier specialist snapshots. Treat them as historical unless explicitly refreshed against current source and tests.

### Release gates

Do not label the game release-ready until browser acceptance verifies movement and collision, enemy contact/stomp behavior, all character/victory animations, all seven worlds and guardians, all bonus echoes and the final boss, keyboard/touch controls, audio, save/load, responsive layout and no critical browser console errors.

---

## Orca Adventure Shared Interface Contract

*Source: `docs/project/architecture/INTERFACES.md`*

**Contract:** 1.0.0 · **Runtime state version:** 1 · **Portable save version:** 3

This contract describes the integrated game in `src/`. Source code is authoritative when an implementation detail changes; update this document alongside public contract changes.

### Runtime composition

- Browser application: HTML Canvas 2D, CSS and JavaScript ES modules.
- Composition root: `createGameRuntime()` in `src/main.js`.
- One shared `EventBus`, one mutable app-state snapshot from `createGameState()`, and one requestAnimationFrame loop.
- The campaign runtime is composed from the player, progression managers, save manager, audio manager, UI manager and `WorldSystem`.
- The reusable modules in `src/engine/` are not automatically the active campaign loop, camera or collision implementation.
- No subsystem should create a second application loop.

### Canonical campaign identifiers

The canonical configuration is `src/game-config.js`.

- Regular level IDs: integers **1–21**.
- World IDs, in campaign order: `coral-coast`, `sunken-ruins`, `deep-sea-trench`, `kelp-forest`, `arctic-ice-shelf`, `hadal-depths`, `nordic-realms`.
- Three regular levels belong to each world; each world has one guardian encounter.
- Guardian IDs: `coral-warden`, `ruin-colossus`, `abyss-emperor`, `kelp-guardian`, `ice-leviathan`, `hadal-sovereign`, `frost-jotunn`.
- Bonus campaign: seven echo stages, separate from regular level IDs and campaign badge rewards.
- Final stage ID: `final-convergence`; final boss ID: `primordial-convergence`.
- Difficulty IDs: `easy`, `hard`.
- Character IDs: `orca`, `raccoon`, `octopus`, `fox`. Fox is selectable in `GAME_CONFIG`; its final sprite artwork is still pending.
- Power-up IDs: `sea-berry`, `golden-krill`, `bubble-shell`, `double-shot`.

#### Power-up composition

- Sea Berry and Golden Krill are mutually exclusive size/jump upgrade tiers; collecting one replaces the other.
- Bubble Shell is an independent one-hit protection effect and overlays the active upgrade, including Double Shot.
- Every power-up pickup refreshes protection to one hit. Double Shot fires two normal-damage projectiles with a slight vertical spread for each player shot.
- Consuming protection clears only the shield. Active Sea Berry, Golden Krill or Double Shot effects remain.
- `clearPowerUp()` and all-lives-lost recovery clear all effects. The manager's serialized state retains the `active` and `protectionHits` fields.

### Coordinate and simulation rules

- World coordinates use pixels, origin at the world top-left, positive X right and positive Y down.
- Physics values use pixels and seconds.
- The canonical physics tuning (including world dimensions and maximum sub-step) is in `GAME_CONFIG.physics`; do not duplicate numeric tuning in new systems.
- Camera offsets are render/world-view state, not a second source of player world coordinates.
- `main.js` bounds frame delta and divides simulation updates into sub-steps using `GAME_CONFIG.physics.maxStep`.

### Ownership

- `game-state.js` creates the shared application snapshot. Domain managers remain authoritative for their own serializable state; the composition root synchronizes UI-facing mirrors at integration boundaries.
- `event-bus.js` owns synchronous event dispatch. `on` returns an unsubscribe function; `off`, `once`, `emit`, `clear` and listener counting are supported.
- The player owns movement/animation state; progression managers own lives, score, checkpoints, power-ups and campaign progression.
- `WorldSystem` owns active-level lifecycle, collectibles, encounters and world serialization/restoration.
- `SaveManager` validates the complete portable save before applying it. Pass the same live manager instances used by the runtime; do not construct duplicate managers for save operations.
- UI and audio consume the runtime and shared events; they must not maintain competing campaign progression state.

### Event contract

Event names are dotted identifiers. Producers emit plain payload objects, not a redundant `{ type, ...payload }` envelope. Important shared events include:

`player.jump`, `player.shoot`, `player.damaged`, `player.protectionConsumed`, `player.recovered`, `puzzle.deviceChanged`, `puzzle.completed`, `enemy.defeated`, `powerup.collected`, `powerup.applied`, `powerup.consumed`, `powerup.cleared`, `bonusLife.collected`, `checkpoint.activated`, `score.changed`, `life.gained`, `life.lost`, `difficulty.changed`, `level.started`, `level.completed`, `boss.started`, `boss.damaged`, `boss.defeated`, `boss.unlocked`, `bonus.unlocked`, `bonus.level.completed`, `final-stage.unlocked`, `final-stage.completed`.

- `player.damaged` represents applied damage, not a blocked hit while invulnerable or a hit absorbed by protection.
- Progression consumes each actual damage occurrence once.
- Bonus Life uses `bonusLife.collected`, not `powerup.collected`.
- `level.started` identifies normal, bonus and final-stage starts so audio can select the appropriate track and reset any level-scoped transient motif.
- `puzzle.deviceChanged` carries `puzzleId`, `deviceId` and the new `state`; adaptive music layers are added only for authored active-device states.
- `puzzle.completed` is emitted once when all required devices are satisfied and may trigger a one-shot level-motif cadence.
- Acoustic memory chambers emit `puzzle.acousticMemoryRecorded` (`memoryId`, `playerIndex`, bounded `pulseCount` and `echoCount`), `puzzle.acousticMemoryPlaybackStarted`, `puzzle.acousticMemoryPulseReplayed` (original slot/origin and trace count), `puzzle.acousticMemoryPlaybackCompleted` (`solved` result), `puzzle.acousticMemoryPlaybackCancelled` and `puzzle.acousticMemorySolved` (`deviceId`, pulse and distinct-origin counts). Playback events describe visual replay only; they do not represent a new live sonar pulse or a puzzle-device activation.
- `puzzle.stateRestored` is a composition-root restore notification carrying the active level, optional bonus index, final-stage flag, restored device-state map and puzzle completion flag; consumers rebuild transient motif state without adding save fields or replaying an already-earned completion cadence.
- Completion and unlock events must be idempotent where repeated frame/update paths could otherwise duplicate progression.

### Runtime construction

The composition root creates one shared set of instances in dependency order: state/input/event bus; player; checkpoint and power-up managers; life and score managers; progression manager; profile/audio/save services; world; then UI. Audio playback is unlocked from a user gesture. The root owns the sole animation loop and disposes listeners, systems and services together.

Public entry point:

```js
import { createGameRuntime } from './src/main.js';
import { generateTideTrial } from './src/worlds/TideTrials.js';

const game = createGameRuntime({
  canvas,                 // optional Canvas element
  uiRoot,                 // optional UI mount element
  profile,                // optional name, color, characterType and badges
  audioEnabled: true,
  onStartLevel,
  onStartBonusLevel,
  onMainMenu,
  onInput,
  onRuntimeError // optional callback for an unrecoverable frame exception
});

game.startLevel(1);
// Optional daily challenge:
game.startTideTrial(generateTideTrial({ tier: 'hard' }));
game.start();
game.dispose();
```

The runtime also exposes `startBonusLevel(index)`, `startFinalLevel()` and `startTideTrial(trial)` (a generated offline challenge that does not alter campaign progression or portable campaign saves), `stop()`, `unlockAudio()`, `registerSystem(system)`, `resume()`, `runtimeError`, the shared managers/state/event bus and the input controller. If an update or render system throws, the runtime pauses simulation and audio, releases held controls and calls `onRuntimeError`; the animation loop keeps the DOM UI responsive. Call `resume()` after addressing the fault to resume audio and retry simulation.

### Save contract

- `GAME_CONFIG.stateVersion` is the in-memory runtime snapshot version (currently 1).
- `SAVE_VERSION` in `src/save/SaveManager.js` is the portable JSON format version (currently 3). These versions are distinct and must not be conflated.
- Save validation completes before mutation. Unknown save versions and inconsistent state are rejected.
- Runtime pause state is transient and is not included in portable saves.
- Active-world state is serialized through `WorldSystem.serializeState()` and restored through its validated, side-effect-free restore path.
- Do not silently migrate an unknown future save version. Update `orca_game/save_data.py`, `orca_game/resume_data.py`, and the save documentation whenever the schema changes.

### Verification

Run from `src/`:

```sh
npm test
npm run check
npm run build
```

Automated success does not replace browser acceptance of movement, collisions, UI, audio, save/load, responsive layout and all campaign/bonus/final encounters.

---

## Campaign Terrain: Swim-Through Layout — Handoff

*Source: `docs/project/architecture/CAMPAIGN_TERRAIN_SWIM_THROUGH_HANDOFF.md`*

- Date: 2026-12-08
- Branch: `main`
- Status: Static authored jump-and-run ledges removed from all 21 campaign layouts. Local verification is still pending.

### User request

The raised platforms were part of the old jump-and-run design and are no longer useful. Keep the bottom terrain/floor layer and remove the old elevated platforms.

### Completed

1. Removed all 190 static `p(...)` jump-platform entries from `src/worlds/level-data.js`.
2. Kept each level's authored bottom-floor sections, including the gaps and world-specific floor geometry.
3. Updated `createLevel()` in `src/worlds/levels.js` to expose only solid bottom terrain in campaign runtime geometry.
4. Remapped enemy spawn-point platform indices to the nearest retained floor and clamped their X positions into supported floor sections.
5. Moved authored pickups, checkpoints and badges onto the retained floor sections so they are not left floating at former ledge heights.
6. Relocated enemy spawns to retained floors while maintaining at least 250 px clearance from non-receiver puzzle devices; moved pickups away from floor hazards.
7. Kept temporary puzzle-created platforms (for example, Seedshot's timed coral shelf) intact; these are puzzle mechanics, not obsolete traversal ledges.
8. Replaced the old jump-reachability tests with checks that campaign levels contain only bottom terrain and that pickups/enemy spawns remain supported. Updated the final-arena platform-count expectation.
9. Removed empty array slots left during static platform deletion.

### Files changed

- `src/worlds/level-data.js`
- `src/worlds/levels.js`
- `tests/worlds/levels.test.mjs`
- `tests/worlds/PuzzleLevels.test.mjs`

Latest implementation commits: `ec90791`, `3f22544`, `8f62d27`, `49d122e`, `861ad89`, `8971f26`, `e42b0d5`, `8886fb6`, `cccb9d3`, `e59e78a`, `73417a0`.

### Verification

- Static source review: confirmed there are no remaining authored `p(...)` platform calls or empty platform-array slots in `level-data.js`.
- Static geometry review: all 21 levels retain four bottom-floor sections; pickup positions were checked against hazards, and enemy spawn candidates were checked against puzzle-device clearance.
- Test files updated, but tests have **not** been executed in this environment.
- Do not claim the build or tests pass until run locally.

Run from the repository root:

```sh
cd src
node --experimental-default-type=module --test ../tests/worlds/levels.test.mjs ../tests/worlds/PuzzleLevels.test.mjs
npm test
npm run check
npm run build
```

### Next step

Run the focused tests first. Fix any failures caused by changed terrain geometry. Then open the game and inspect representative levels from each world, checking enemy positions, checkpoint/pickup height, boss arenas, and any puzzle that intentionally creates temporary platforms. Verify that the retained bottom-floor gaps still behave as designed.

### Important scope distinction

This change removes the static raised platforms authored for jump-and-run traversal. It does not remove:
- bottom floor sections or their gaps;
- temporary platforms created by puzzle mechanics;
- solid puzzle gates and other authored collision objects;
- decorations, hazards, puzzle devices, enemies or bosses.


### Follow-up: remove Docker and Fly.io deployment files

- Date: 2026-12-08
- Deleted root-level `Dockerfile` and `fly.toml` from `main` at the user's request.
- This removes the repository's Docker image build recipe and Fly.io app/deployment configuration. It does not remove application source code or the existing `deploy/nginx.conf` file.
- Verification: both file-deletion operations were accepted by GitHub. No application tests or build were run because this change only removes deployment configuration.


### Follow-up: move verification plan into project folder

- Date: 2026-12-08
- Moved `docs/project/ACCEPTANCE_AND_VERIFICATION.md` from the repository root to `docs/project/ACCEPTANCE_AND_VERIFICATION.md`.
- Updated the plan's relative links to the feature and mechanic backlogs so they resolve from the new location.
- Updated the Bioluminescence design document to point to `docs/project/ACCEPTANCE_AND_VERIFICATION.md`.
- The original root-level file was deleted after the new copy and reference update were committed.
- Verification: the GitHub operations completed successfully; no application tests were run because this was a documentation-only relocation.


### Follow-up: remove obsolete scripts folder

- Date: 2026-12-08
- Deleted `scripts/apply-bonus-bosses.mjs`. It was a one-off, marker-based migration script for wiring the Echo-boss rules into the source, not a runtime or build script.
- Confirmed the migration's resulting implementation is already present in `src/enemies/bonusBosses.js`, `src/enemies/bosses.js` and `src/enemies/index.js`.
- Repository code search found no other references to the migration script; `src/package.json` defines the current test, check and build commands independently.
- The now-empty `scripts/` directory is removed from the repository automatically with its only tracked file.
- Verification: the script deletion and this handoff update were committed to `main`. No application tests or build were run because this was removal of an unused maintenance script.


### Follow-up: remove obsolete deploy folder

- Date: 2026-12-08
- Deleted `deploy/nginx.conf`, the only tracked file in `deploy/`.
- The file configured an Nginx container serving the built game and a simple health endpoint. The Dockerfile that consumed this configuration was already removed in the earlier deployment cleanup.
- Repository search found no remaining active references to `deploy/nginx.conf`; the only match was in the historical deleted Dockerfile.
- The now-empty `deploy/` directory is removed from the repository automatically.
- Verification: GitHub accepted the file deletion and this handoff update. No application tests or build were run because this was removal of an unused deployment configuration file.


### Follow-up: consolidate browser demos with the test suite

- Date: 2026-12-08
- Moved the standalone engine, player, progression, save/load and UI browser harnesses from `demo/` into `tests/manual/`, grouped by subsystem.
- Moved the reusable engine demo scene into `tests/manual/engine/DemoScene.js`; the automated engine demo test now imports that location.
- Moved the production game launcher from `demo/orca-adventure.html` to the repository-root `index.html`. Updated its browser-entry module path and changed the build script to use the root entry point.
- Updated the automated test import, syntax-check roots, README files, agent instructions, engine/progression documentation and verification plan to use the new paths.
- Added `tests/manual/README.md` as the index for the five interactive harnesses and moved the engine's automated regression test to `tests/engine/DemoScene.test.js`.
- Manual browser harnesses remain separate from automated Node tests, but are now grouped under the single `tests/` tree. `npm test` still discovers only `.test.js` and `.test.mjs` files.
- Verification status: files and references were reorganized; tests, syntax check, build and browser smoke tests have not yet been run.


### Follow-up: organise architecture handoffs and clarify project documentation

- Date: 2026-12-08
- Kept `docs/project/` and `docs/project/architecture/` as separate top-level areas because they serve different purposes: project scope, rules and acceptance live in `docs/project/`; technical contracts and integration status remain in `docs/project/architecture/`.
- Created `docs/project/architecture/handoffs/` and moved all seven handoff/template documents there. The architecture root now contains only its shared technical references and this current terrain handoff.
- Updated the root README repository guide, `AGENTS.md` template reference, `docs/project/PROJECT_STRUCTURE.txt`, and the acoustic-memory handoff's verification-plan path.
- Verification: checked the GitHub tree and confirmed the handoff folder contains the moved documents. Documentation-only change; application tests, syntax checks, build and browser acceptance were not run.


### Follow-up: move specialist agent briefs into project

- Date: 2026-12-08
- Moved all eleven specialist role and level-design briefs from the root `agents/` directory into `docs/project/agents/`, preserving filenames and file contents.
- Kept the root `AGENTS.md` in place as the repository-wide entry point for coding-agent instructions.
- Updated the README, root agent instructions, project structure map and architecture integration status to use the new location and explain the distinction.
- Verification: the GitHub tree was checked after the move; all eleven destination files are present and the old root `agents/` directory is absent. Documentation-only relocation; application tests and build were not run.


### Follow-up: consolidate project and architecture documentation

- Date: 2026-12-08
- Moved the complete architecture documentation tree from the repository root into `docs/project/architecture/`, preserving the existing files and handoff subdirectory.
- `docs/project/agents/` remains alongside it for specialist role briefs. The project directory now groups project rules, acceptance criteria, verification, agent briefs, technical contracts, integration status and handoffs.
- Kept root `AGENTS.md` as the repository-wide instruction entry point.
- Updated repository guidance, source documentation, specialist references and this handoff to use the consolidated paths.
- Verification: the GitHub tree was checked for the new paths and the old root architecture directory. Documentation-only relocation; application tests and build were not run.
