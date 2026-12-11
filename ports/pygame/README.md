# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10.

| Area | Pygame implementation | Port / verification status |
|---|---|---|
| Runtime | pygame-ce, fixed 60 Hz simulation and Pygbag-compatible asynchronous loop. | Implemented; desktop launch and Pygbag/browser execution still need verification. |
| Campaign | 21 campaign levels across seven worlds, plus seven Echo bonus encounters and The Convergence finale. Each campaign level displays its source-authored title, world and narrative briefing before play. | Content and briefing flow implemented; full campaign playthrough and source-parity review pending. |
| World map | Interactive seven-realm expedition atlas with connected level routes, clear/ready/locked states, guardian seals, mouse selection and keyboard navigation. | Implemented; visual, input and accessibility acceptance pending. |
| Expedition Journal | 22 creature and guardian records grouped by realm; sonar discoveries, field notes, source references, saved discovery IDs and seven realm-completion pod markings. Open with `J` from the title/map. | Implemented; persistence, navigation and assistive-technology acceptance pending. |
| Core systems | Swimming, currents, collisions, hazards, pickups, power-ups, checkpoints, lives, puzzle devices and camera. | Broad implementation present; full pytest execution and end-to-end gameplay verification pending. |
| Gameplay HUD | Compact, wrapping icon chips for world/level, difficulty, lives, score, deaths, power-ups, objectives and contextual air/pressure/guardian status; concise key hints remain at the screen edge. | Automated regression coverage executed in the 2026-12-11 suite; no HUD test failure reported. Visual comparison and in-game acceptance remain pending. |
| Enemies and guardians | All 15 regular enemy types and all seven campaign guardians, with source-authored behaviours, co-op targeting, per-world enemy hue filters and the saturated/contrasted hard-mode look. | Ported; automated regression coverage for sprite filters, hard-mode composition and alpha preservation passed in the reported suite. Full encounter playthrough/source-parity and visual acceptance remain pending. |
| Level content | Authored campaign layouts and puzzle runtimes; see the source modules and [migration status](MIGRATION_STATUS.md) for the detailed implementation inventory. | Campaign level slices are implemented; end-to-end level playthroughs and source-parity acceptance pending. Level 18's authored engine, pressure and boss-station sequence is ported; runtime verification remains pending. |
| Bonus content | Seven Echo routes and guardian rule engines, plus Convergence. Echo objects use continuous swimmer/gravity movement and bounded light tracing; visual/gameplay and source-parity acceptance remain pending. | Implemented; all-stage gameplay, visual and guardian source-parity acceptance pending. |
| Local co-op | Same-device two-player play with independent controls and player ownership, shared progression/objectives, per-diver effects and recovery. Online multiplayer is out of scope. | Implemented; complete two-player gameplay and regression verification pending. |
| Presentation and accessibility | Customization, palettes, reduced-motion-aware effects, touch controls, remappable inputs and supported speech/Braille output. Native reader support depends on the platform. | Implemented; desktop/browser visual acceptance and platform-specific assistive-technology checks pending. |
| Audio | Runtime-synthesized music and sound effects, independent music/effects settings, positional sonar-return ticks, independent Sound Radar and Sonar Captions options, direction/distance captions and off-screen edge indicators. | Implemented; audio-device, settings and gameplay acceptance pending. |
| Save portability | Pygame progression migration, JavaScript profile/progression import and a strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; co-op, ambiguous legacy saves, active encounters, progressed puzzle state and unsupported environmental state fall back to profile/progression import while preserving the existing Pygame resume. | Partial; supported-subset validation and transactional persistence tests are included in the executed suite. Full cross-runtime gameplay parity and end-to-end acceptance remain outstanding. |
| Environmental systems | Reusable bounded light, breath and pressure systems. Levels 16 and 18 now include sustained, device-gated directional pressure fields in addition to the existing one-shot pressure bursts; broader cross-world authoring and visual tuning still need acceptance. | Implemented in selected levels; broader authoring remains incomplete and existing-level visual/gameplay acceptance pending. |
| Daily Tide Trials | Deterministic daily challenges, source-compatible layouts/seeds, bounded solver/replay validation and saved best times. Desktop/browser visual acceptance remains pending. | Regression coverage executed in the reported suite; no related failure reported. Desktop/browser visual acceptance remains pending. |
| Movable-object physics | Bounded continuous swimmer-push and magnetic-field movement for the Level 2 pearl shell, Level 4 relic/shield, Level 5 relic/weight, Level 6 core and Level 9 crystal. Purpose-built models provide continuous movement and contact-driven puzzle activation; this is not a general-purpose rigid-body solver. | Purpose-built level-specific models implemented; physics feel, collision and puzzle acceptance pending. |

## Ported feature verification status

The latest committed full-suite report is from 2026-12-11, against main commit
`7f08789b28504c04f42b506ab735015512323a5e`: **757 tests executed, 756 passed,
1 failed, 0 errors and 0 skipped**. The suite therefore did not pass overall.
The one failure is the Arctic solid-ice return case in
`tests.test_surface::test_ballistic_return_cannot_pass_through_solid_ice`.
A fix is proposed in [PR #131](https://github.com/testuserforme123777-byte/orcagame/pull/131);
that change has not yet been included in this report or confirmed by a new test run.

The table separates automated evidence from remaining manual acceptance. “No
related failure reported” means the tests ran in the recorded suite without a
reported failure; it does not mean that every behaviour or platform has been
fully accepted.

| Feature | Automated verification recorded | Remaining verification / acceptance |
|---|---|---|
| Level introductions | Briefing rendering and navigation tests are present; the briefing-render test passed in the reported suite. | Full campaign-flow acceptance across all 21 levels; desktop/browser presentation review. |
| World tint and hard-mode enemy look | Ported: per-world enemy hue filters and the hard-mode saturation/contrast treatment are implemented. Sprite-filter tables, hard-mode composition and alpha-preservation regression tests passed in the reported suite. | Desktop/browser visual comparison against the JavaScript reference. |
| Compact icon HUD | World glyphs, level counters, difficulty and campaign/bonus/trial HUD variants are covered; no related failure was reported. | In-game layout and visual comparison with the JavaScript HUD, including narrow/browser layouts. |
| F-05 The Surface | Dedicated surface tests ran, but `test_ballistic_return_cannot_pass_through_solid_ice` failed in the recorded suite. | Re-run focused and full pytest suites after PR #131; then verify desktop and Pygbag/browser gameplay and complete the source-side parity review. This remains a Pygame-side extension: the JavaScript reference defines breath zones, not surface traversal. |
| Valve-gated water volumes | Parameterized Level 14 tests independently verify all three basins lower, recover, apply buoyancy/drag and preserve their waterlines through resume; Level 16 covers basin buoyancy, waves, co-op forces and waterline resume; Level 18 covers pressure-coil-gated intake transitions, co-op water forces and intake-waterline resume. | Complete desktop/browser visual and gameplay acceptance for waterline visibility, route safety and force tuning. |
| Level 18 Pressure Throne puzzle | The authored-layout test and Level 18 puzzle-runtime integration tests ran without a reported failure. | Full desktop/browser playthrough, pressure and boss timing checks, co-op acceptance and source-parity review. |
| Level 7 regression fixes | Builder-selection and sonar-buffer regression tests are present, including the corrected bounded-buffer origin expectation (`2300`). The focused and full pytest suites have not been rerun since that correction, so no passing result is established yet. | Use the Pygame PR workflow to run the full suite; confirm the Level 7 tests pass in that exact run, then complete desktop/Pygbag browser acceptance. |
| Entity-group currents | Level 11 spore-school, companion, anchor and current regression coverage is present; no related failure was reported. | Desktop/browser gameplay acceptance and review of member interactions in the authored level. |
| JavaScript live-save import | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage. | Partial feature only: arbitrary active JavaScript `gameplayState` is not fully imported. Puzzle, campaign-encounter, Echo/Convergence guardian and co-op partner state still need explicit validated adapters and end-to-end migration tests. |

Automated coverage is not the same as complete acceptance. In particular, a
passing unit or integration test does not establish a full level playthrough,
visual parity, desktop input/audio behaviour or Pygbag/browser compatibility.

## F-06 ecosystem behaviour backlog

The existing Pygame port includes the source-authored whistle-led glowfish attraction, creature-only plates, school routing and companion commands. The following broader ecosystem behaviours are documented as future F-06 work, but are **not implemented in the JavaScript reference game either**. They are therefore upstream design/implementation backlog, not missing Pygame port features.

| Behaviour | Status in JavaScript reference | Potential future work |
|---|---|---|
| General attractor/repeller fields, including flee-light | Not implemented; the F-06 handoff explicitly lists these behaviours as outstanding. | Define authored field types, influence/range rules, creature responses and puzzle use cases before implementing in either runtime. |
| Predator/prey behaviours | Not implemented; the F-06 handoff explicitly lists these behaviours as outstanding. | Define species relationships, pursuit/avoidance rules, safe recovery and solo/co-op gameplay expectations before implementation. |

See [the F-06 handoff](../../project/architecture/handoffs/AGENT_HANDOFF_F06.md) for the source-side scope and [the Zone 4 creature-cooperation design](../../docs/level-design/ZONE_4_CREATURE_COOPERATION.md) for the existing creature interaction design.

## Known gaps and acceptance

Only genuinely incomplete or unported source features belong in this section.

| Area | Remaining work |
|---|---|
| Campaign and bonus acceptance | Complete end-to-end playthroughs and visual acceptance for Levels 1–21, Echo 1–7 and Convergence; finish source-parity review. |

### Verification still required

- Re-run the focused Surface tests and the full pytest suite after the fix in [PR #131](https://github.com/testuserforme123777-byte/orcagame/pull/131); update the report with the new commit and result.
- Launch the desktop build and verify representative campaign, guardian, co-op and bonus encounters.
- Package and run Pygbag in a browser; record runtime and visual acceptance.
- Complete the source-vs-Python behaviour review across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.

The [migration status checklist](MIGRATION_STATUS.md) tracks the detailed implementation inventory. The latest recorded suite ran 757 tests and reported 756 passes plus one Surface failure; desktop playthroughs and Pygbag/browser acceptance are still not recorded as complete. Do not treat regression coverage as a substitute for execution or gameplay acceptance.

## Requirements and setup

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install the port and its test/browser dependencies from this directory:

```powershell
py -m pip install -e ".[test,web]"
```

Node.js and npm are not required for the Python test suite.

## Run and verify

Run the desktop game:

```powershell
py main.py
```

Run the tests:

```powershell
py -m pytest
```

Package for the browser:

```powershell
py -m pygbag .
```

Pygbag serves the local build at the address it reports (normally `http://localhost:8000`). The app uses an asynchronous `main()` loop and yields with `await asyncio.sleep(0)` each frame. Source sprite sheets are stored under `assets/`; the runtime does not request remote game assets.

## Developer shortcuts

These are development shortcuts for selecting content directly; the normal title and stage selectors remain available.

| Shortcut | Starts |
|---|---|
| F1–F21 | Campaign Levels 1–21, respectively |
| Ctrl+B, Ctrl+N, Ctrl+M, Ctrl+G, Ctrl+H, Ctrl+J, Ctrl+K | Echo 1–7, respectively |

For gameplay controls and in-game menu instructions, use the [main README](../../README.md).

## Technical references

- [Porting guide](PORTING_GUIDE.md) — source-to-Python workflow, architecture, implementation rules and contribution checklist.
- [Migration status](MIGRATION_STATUS.md) — implementation checklist and verification record.
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)

## Migration principles

1. Preserve original game behaviour, data and stable identifiers where practical.
2. Keep the JavaScript game playable until the Python version has passed feature-parity checks.
3. Port systems in small, testable slices.
4. Reuse original artwork and authored level data; convert assets only when required by the Python/browser runtime.
5. Keep desktop and browser builds on the same Python simulation code.
