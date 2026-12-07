# Orca Adventure Integration Status

**Contract:** 1.0.0 · **Build status:** Not release-ready · **Last reviewed:** 2026-12-07

This file describes the integrated application in `src/`. Specialist prompts in `agents/` and older `src/AGENT_*_HANDOFF.md` files are historical planning records; they do not override the current source tree or this status.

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
| Puzzle mechanics | Gravity Wells now use gated player fields, deterministic overlapping-force caps and collision-aware allowlisted object routing across Nordic Levels 19–21 and the existing Echo/Convergence stages. | Focused regression coverage added; full test/check/build and solo/co-op browser acceptance remain outstanding. |
| Enemies / bosses | Fifteen regular enemy types (including seven fish), seven campaign guardians, seven empowered echo encounters and the Primordial Convergence finale. | Automated encounter tests; verify collision, combat feel and every boss pattern in browser. |
| Progression | Lives, score milestones, checkpoints, power-ups, difficulty records, campaign badges, the 22-entry Expedition Journal catalogue, seven derived realm-completion rewards, audited Journal facts and habitat-grouping disclaimer, boss progression, bonus unlocks and final-stage completion. | Catalogue, guardian scan, realm-reward and Journal disclaimer tests added; verify sonar discovery, reward display and save/load end-to-end in browser. |
| UI / map | Setup, character selection, seven-realm Expedition Journal with completion bars and earned pod-marking crests in the Expedition Atlas, HUD, pause, profile/badges, victory, recovery, save/load and touch controls, including WHISTLE and LOW PULSE touch controls. | DOM tests; browser visual, keyboard, accessibility and device acceptance outstanding. |
| Audio | Synthesized music/effects, guardian tracks, bonus-stage remixes, Convergence music, Orca Voice calls, spatial sonar returns and accessible captions are integrated. F-02 adds data-authored adaptive motifs for Coral Coast levels 1–3: solved puzzle devices add synthesized note layers, puzzle completion resolves a cadence, and motif progress is rebuilt from saved device states without a save-schema change. Non-colour HUD pips expose motif progress when music is muted. | Focused audio and composition-root regression tests added for motif scheduling, completion, event wiring and restore reconstruction; automated suites/check/build and browser audio acceptance remain unverified. The other campaign levels and echo remixes are not yet authored. |
| Save / load | Portable JSON save/load preserves profile, campaign progression, managers and validated active-world/encounter state. | Automated validation and round-trip tests; manual browser download/file-picker acceptance outstanding. |
| Build / delivery | Standalone HTML build and GitHub Actions artifact workflow. | Verify the workflow run for the exact current `main` commit; artifact generation is not browser acceptance. |
| QA | Repository-level Node tests, syntax checks and standalone build. Runtime frame-error recovery now has a focused regression test. | Run the full suite/build for this branch; performance profiling and browser acceptance are still outstanding. |

## Product feature roadmap

`docs/FEATURE_BACKLOG.md` is the canonical backlog for cross-cutting product features. F-01 Orca Voice is Implemented (verification pending) across merged whistle, low-pulse and contact-call slices ([PR #47](https://github.com/testuserforme123777-byte/orcagame/pull/47), [PR #48](https://github.com/testuserforme123777-byte/orcagame/pull/48), [PR #49](https://github.com/testuserforme123777-byte/orcagame/pull/49)) plus the low-pulse small-fish response ([PR #66](https://github.com/testuserforme123777-byte/orcagame/pull/66)). F-02 Adaptive Level Song is In progress after the first slice merged in [PR #87](https://github.com/arminkazim7/orcagame/pull/87), with its first Coral Coast levels 1–3 slice: solved puzzle devices add synthesized note layers, completion resolves the motif, restored device states rebuild progress, and the HUD shows non-colour pips. A follow-up in [PR #90](https://github.com/arminkazim7/orcagame/pull/90) hardens movable-device state reversals and completed-save restoration. The remaining campaign motifs, echo remixes, automated verification and browser acceptance are outstanding. Features are not Done until their runtime implementation, tests, save/restore, accessible visual and audio feedback, documentation, and browser acceptance are complete. Per-level and per-world puzzle mechanics remain tracked separately in `docs/level-design/MECHANIC_BACKLOG.md`.

## Verification procedure

Run from `src/`:

```sh
npm test
npm run check
npm run build
```

The tests live in the repository-level `tests/` directory and are run by `src/run-tests.mjs`. Use the GitHub Actions run for the exact current `main` commit as the authoritative CI result. Do not copy old pass counts from specialist handoffs into current status reports.

## Architecture notes

- `architecture/INTERFACES.md` defines the current shared contracts; implementation details in source are authoritative where the application has evolved.
- `src/main.js` and `src/worlds/WorldSystem.js` are the integrated runtime path. The standalone `src/engine/` modules are reusable engine code and are not necessarily the active campaign loop, camera or collision implementation.
- Performance work should be measurement-led: capture update/render timings on representative large levels before adding spatial indexing or other complexity.
- Agent briefs under `agents/` are work specifications, not a record of completed implementation.
- `docs/` describes public APIs; update it when signatures, defaults, schema versions, paths or behavior change.
- Handoff files under `src/` record earlier specialist snapshots. Treat them as historical unless explicitly refreshed against current source and tests.

## Release gates

Do not label the game release-ready until browser acceptance verifies movement and collision, enemy contact/stomp behavior, all character/victory animations, all seven worlds and guardians, all bonus echoes and the final boss, keyboard/touch controls, audio, save/load, responsive layout and no critical browser console errors.
