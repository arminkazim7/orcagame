# Orca Adventure Integration Status

**Contract:** 1.0.0 · **Build status:** Not release-ready · **Last reviewed:** 2026-12-08

This file describes the integrated application in `src/`. Specialist prompts in `project/agents/` and older `src/AGENT_*_HANDOFF.md` files are historical planning records; they do not override the current source tree or this status.

## Current campaign shape

The canonical configuration is `src/game-config.js`:

- **21 regular campaign levels** across **seven worlds**, three levels per world.
- **Seven campaign guardians**, one at the end of each three-level chapter.
- **Seven bonus guardian-echo stages**, unlocked by collecting all 21 campaign badges.
- **The Convergence**, a separate final stage unlocked after all seven echoes are completed.
- The regular campaign courses use five 4,800-unit sections (24,000 world units total); bonus and final stages are separate level types.

## Integration status

| Area | Current implementation | Verification / remaining gap |
|---|---|---|
| Runtime / composition | `src/main.js` composes player, progression, audio, save, UI and campaign world systems under one application loop. Frame failures now pause simulation and audio, release controls, report through `onRuntimeError`, and keep the DOM UI responsive until `runtime.resume()` is called. | Add a browser-level fault-injection check; browser acceptance remains outstanding. |
| Player / characters | Orca, Raccoon, Octopus and Fox are configured as selectable characters. Fox artwork remains pending. | Automated player tests; verify animation appearance and character movement in browser. |
| Worlds / levels | `src/worlds/WorldSystem.js` manages 21 campaign levels, seven world themes, bonus echoes and the final Convergence stage. | Automated level/layout/runtime tests; visual level-by-level review remains outstanding. |
| Puzzle mechanics | F-06 now includes an optional, data-driven ecosystem-field acceleration layer for explicitly tagged creature schools, in addition to the Anemone Gardens whistle-led route: a whistle-attracted glowfish school follows its authored waypoint path onto a creature-only, latching pressure plate that opens a hidden grotto gate. The route reuses existing school, call, plate and gate primitives and does not gate campaign completion. W-3 Bioluminescence adds a bounded darkness mask to Deep Sea Trench levels 7–9, with player lanterns, authored glowfish/crystal/sponge lights, seedshot glow-spores, solid-platform occlusion and faint hazard outlines; W-2 Sentinel beams extend dynamic light tracing with visible harmful statue-eye rays, pushable relic shadow blockers and mirror-routed sentry sensors in the optional Level 4 Sunken Ruins route. Gravity Wells use gated player fields, deterministic overlapping-force caps and collision-aware allowlisted object routing. Pressure plates support optional persistent latching for sequential object cradles. Level 13's glacier lip remains solid to movement but passes light to the authored refraction receivers. F-07 includes a bounded authored-puzzle solver plus deterministic UTC Tide Trials generation, three difficulty tiers, safe-layout/solution validation, seed+tier share codes and a playable standalone arena. | Regression coverage covers F-06 field steering/source gating/response tags/immunity alongside the school-call/creature-plate/gate path and authored optionality, alongside the 29-puzzle catalogue, daily seed/tier reproducibility, share-code round trips and unsafe-layout rejection. The solver abstracts travel between devices; generated arenas are currently compact and hazard-free. Focused W-2 ray/blocker/mirror/Level 4 authoring coverage and runtime solo/co-op beam-damage integration tests are added; focused/full test/check/build, exact Actions results and browser/co-op acceptance remain pending. W-3 includes focused visibility/occlusion/render tests plus live solo/co-op world integration tests for lantern ownership, Trench-only activation and cleanup outside the Trench; full automated gates, same-SHA Actions, browser, performance and accessibility acceptance remain pending. |
| Acoustic memory | Optional Level 7 Echo Caverns chamber reuses PuzzleSystem's acoustic surfaces: it records a bounded shared buffer of in-bounds sonar pulses with player origins, then replays them visually with synthesized panned sonar pings. A multi-origin material-signature check reveals a hidden optional cache; replay is non-interactive and transient. | Unit/level-authoring and audio integration regression tests are authored. Focused/full test, check/build, exact-SHA Actions, Level 7 reachability, solo/co-op playback, Sound Radar mute, save/restore and browser audio acceptance remain pending. |
| Enemies / bosses | Fifteen regular enemy types (including seven fish), seven campaign guardians, seven empowered echo encounters and the Primordial Convergence finale. | Automated encounter tests; verify collision, combat feel and every boss pattern in browser. |
| Progression | Lives, score milestones, checkpoints, power-ups, difficulty records, campaign badges, the 22-entry Expedition Journal catalogue, seven derived realm-completion rewards, audited Journal facts and habitat-grouping disclaimer, boss progression, bonus unlocks and final-stage completion. | Catalogue, guardian scan, realm-reward and Journal disclaimer tests added; verify sonar discovery, reward display and save/load end-to-end in browser. |
| UI / map | Setup, character selection, seven-realm Expedition Journal with completion bars and earned pod-marking crests in the Expedition Atlas, HUD, pause, profile/badges, victory, recovery, save/load and touch controls, including WHISTLE and LOW PULSE touch controls. | DOM tests; browser visual, keyboard, accessibility and device acceptance outstanding. |
| Audio | Synthesized music/effects, guardian tracks, bonus-stage remixes, Convergence music, Orca Voice calls, spatial sonar returns and accessible captions are integrated. F-02 adds data-authored adaptive motifs for all 21 campaign levels and seven Echo Trials: Coral Coast levels 1–3 use hand-authored phrases, later levels derive bounded notes from required puzzle devices and realm scales, and each Echo has a distinct remix layered over its Echo music track. Solved devices add synthesized note layers, puzzle completion resolves a cadence, and motif progress/completion is rebuilt from saved device states without a save-schema change. Non-colour HUD pips expose motif progress when music is muted. | Focused audio and composition-root regression tests added for motif scheduling, completion, event wiring and restore reconstruction; automated suites/check/build and browser audio acceptance remain unverified. The seven Echo remixes are implemented; automated verification and browser audio acceptance remain outstanding. |
| Save / load | Portable JSON save/load preserves profile, campaign progression, managers and validated active-world/encounter state. | Automated validation and round-trip tests; manual browser download/file-picker acceptance outstanding. |
| Build / delivery | Standalone HTML build and GitHub Actions artifact workflow. | Verify the workflow run for the exact current `main` commit; artifact generation is not browser acceptance. |
| QA | Repository-level Node tests, syntax checks and standalone build. Focused regressions cover the F-07 solver, 29 authored puzzles, daily UTC seeding, all three tier plans, share-code recreation and generated-layout rejection. | Automated suites, syntax checks, build and GitHub Actions have intentionally not been run in this implementation pass. Browser acceptance for daily tiers, share-code entry, co-op and campaign-save isolation remains outstanding. |

## Product feature roadmap

`docs/FEATURE_BACKLOG.md` is the canonical backlog for cross-cutting product features. F-01 Orca Voice is Implemented (verification pending); F-02 Adaptive Level Song is implemented (verification pending) in [PR #92](https://github.com/arminkazim7/orcagame/pull/92): authored motifs now cover all 21 campaign levels and seven Echo Trials, with solved-device note layers, completion cadences, Echo-track integration, restore reconstruction and non-colour HUD progress. Automated verification and browser acceptance remain outstanding. F-07 Tide Trials is Implemented (verification pending): the bounded authored-puzzle solver, deterministic UTC daily generator, three tiers, generated-layout and solver-action bounds, share-code reproduction and playable menu/runtime integration are implemented. See `docs/level-design/PUZZLE_SOLVER.md` and `docs/level-design/TIDE_TRIALS_API.md`. Automated suites, build, GitHub Actions and browser/co-op acceptance remain outstanding. Features are not Done until their runtime implementation, tests, save/restore, accessible visual and audio feedback, documentation, and browser acceptance are complete. Per-level and per-world puzzle mechanics remain tracked separately in `docs/level-design/MECHANIC_BACKLOG.md`.

## Verification procedure

Run from `src/`:

```sh
npm test
npm run check
npm run build
```

The tests live in the repository-level `tests/` directory and are run by `src/run-tests.mjs`. Use the GitHub Actions run for the exact current `main` commit as the authoritative CI result. Do not copy old pass counts from specialist handoffs into current status reports.

## Architecture notes

- `project/architecture/INTERFACES.md` defines the current shared contracts; implementation details in source are authoritative where the application has evolved.
- `src/main.js` and `src/worlds/WorldSystem.js` are the integrated runtime path. The standalone `src/engine/` modules are reusable engine code and are not necessarily the active campaign loop, camera or collision implementation.
- Performance work should be measurement-led: capture update/render timings on representative large levels before adding spatial indexing or other complexity.
- W-4 Anchor and Slingshot adds data-authored, per-player kelp grips to Kelp Forest Levels 10–12. Holding Interact pins a player and suppresses current force; release applies a bounded impulse along the active, condition-gated flow. Visible hold/release cues and transient reset handling are integrated. `tests/worlds/KelpAnchorSystem.test.mjs` covers grip, flow-aligned bounded release, co-op independence, invalid authoring, level scope, physics pinning and stale-hold cleanup; `tests/integration/kelp-anchors.test.mjs` adds live Level 10 solo/co-op coverage. Full automated gates, same-SHA Actions, browser collision/feel, save/restore, recovery and accessibility acceptance remain pending.
- Agent briefs under `project/agents/` are work specifications, not a record of completed implementation.
- `docs/` describes public APIs; update it when signatures, defaults, schema versions, paths or behavior change.
- Handoff files under `src/` record earlier specialist snapshots. Treat them as historical unless explicitly refreshed against current source and tests.

## Release gates

Do not label the game release-ready until browser acceptance verifies movement and collision, enemy contact/stomp behavior, all character/victory animations, all seven worlds and guardians, all bonus echoes and the final boss, keyboard/touch controls, audio, save/load, responsive layout and no critical browser console errors.
