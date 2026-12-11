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
| Gameplay HUD | Compact, wrapping icon chips for world/level, difficulty, lives, score, deaths, power-ups, objectives and contextual air/pressure/guardian status; concise key hints remain at the screen edge. | Implemented and regression tests added; tests have not been run and visual comparison/in-game acceptance remain pending. |
| Enemies and guardians | All 15 regular enemy types and all seven campaign guardians, with source-authored behaviours, co-op targeting, per-world enemy hue filters and the saturated/contrasted hard-mode look. | Implemented with regression coverage; tests have not been run, and full encounter playthrough/source-parity and visual acceptance remain pending. |
| Level content | Authored campaign layouts and puzzle runtimes; see the source modules and [migration status](MIGRATION_STATUS.md) for the detailed implementation inventory. | Campaign level slices are implemented; end-to-end level playthroughs and source-parity acceptance pending. Known Level 18 source-data limitation remains documented below. |
| Bonus content | Seven Echo routes and guardian rule engines, plus Convergence. Echo objects use continuous swimmer/gravity movement and bounded light tracing; visual/gameplay and source-parity acceptance remain pending. | Implemented; all-stage gameplay, visual and guardian source-parity acceptance pending. |
| Local co-op | Same-device two-player play with independent controls and player ownership, shared progression/objectives, per-diver effects and recovery. Online multiplayer is out of scope. | Implemented; complete two-player gameplay and regression verification pending. |
| Presentation and accessibility | Customization, palettes, reduced-motion-aware effects, touch controls, remappable inputs and supported speech/Braille output. Native reader support depends on the platform. | Implemented; desktop/browser visual acceptance and platform-specific assistive-technology checks pending. |
| Audio | Runtime-synthesized music and sound effects, independent music/effects settings, positional sonar-return ticks, independent Sound Radar and Sonar Captions options, direction/distance captions and off-screen edge indicators. | Implemented; audio-device, settings and gameplay acceptance pending. |
| Save portability | Pygame progression migration, JavaScript profile/progression import and a strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; co-op, ambiguous legacy saves, active encounters, progressed puzzle state and unsupported environmental state fall back to profile/progression import while preserving the existing Pygame resume. | Partial; supported subset has validation and transactional persistence tests. Full cross-runtime gameplay parity and end-to-end acceptance remain outstanding. |
| Environmental systems | Reusable bounded light, per-diver breath, pressure-depth and Arctic surface systems. Levels 13–15 now have an authored waterline, five air holes, ice-cover collision, momentum-gated breach, ballistic re-entry and low-speed spyhop/camera look-ahead. Per-diver air/grace timers and active breach/spyhop state are validated in mid-level resume saves and reset on recovery. Levels 16 and 18 retain their device-gated pressure fields and bursts. | Implemented in selected levels; regression tests added but not run. Desktop/browser visual and gameplay acceptance pending; the current JavaScript reference still defines breath zones only, so F-05 surface behavior is a Pygame-side extension pending source-side parity review. |
| Daily Tide Trials | Deterministic daily challenges, source-compatible layouts/seeds, bounded solver/replay validation and saved best times. Desktop/browser visual acceptance remains pending. | Implemented with regression coverage; tests have not been run and desktop/browser visual acceptance remains pending. |
| Movable-object physics | Bounded continuous swimmer-push and magnetic-field movement for the Level 2 pearl shell, Level 4 relic/shield, Level 5 relic/weight, Level 6 core and Level 9 crystal. Purpose-built models provide continuous movement and contact-driven puzzle activation; this is not a general-purpose rigid-body solver. | Purpose-built level-specific models implemented; physics feel, collision and puzzle acceptance pending. |

## Ported features awaiting verification

The following source features have implementation in the Pygame port. They are listed here as ported—not as outstanding porting work—because their automated tests, visual comparison or end-to-end acceptance have not yet been completed.

| Feature | Ported implementation | Verification still pending |
|---|---|---|
| Level introductions | All 21 source-authored titles, world names and story briefings appear before campaign play; Enter starts the level and Escape returns to the atlas. | Test execution and full campaign-flow acceptance. |
| World tint and hard-mode enemy look | Enemy SVG frames use the source world-index hue-rotate/saturation filters and the hard-mode `saturate(1.35) contrast(1.1)` treatment. | Sprite-filter tests and desktop/browser visual comparison. |
| Compact icon HUD | Wrapping icon chips show world/level, difficulty, lives, score, deaths, power-ups, objectives and contextual status. | HUD tests and in-game comparison with the JavaScript HUD. |
| Valve-gated water volumes | Three independent Level 14 ice basins, the Level 16 north-station basin and the Level 18 engine-intake basin use authored transitions, fluid forces and shared water rendering. | Automated test execution and desktop/browser visual acceptance. |
| Level 18 pressure relay | The pressure-coil emitter supports its authored warning/pulse timing and one-hop downstream crossflow relay, including co-op impulses. | Automated test execution and encounter acceptance. |
| Level 7 regression fixes | Corrected the Level 7 builder selection and the stale sonar-buffer test expectation. | Run the committed regression tests and full suite. |
| Entity-group currents | Level 11's `spore-garden-living-school` group applies the authored per-member mass/drag, 145 px/s cap, fan gate, exclusion zone, member bounds and school obstacle to its two source-authored members (glowfish school and spore companion). The JavaScript engine supports pushable-object group members generically, but Level 11's authored group contains no pushables. | Run the focused and full pytest suites; complete desktop/browser gameplay acceptance. |
| JavaScript live-save import | Profile/progression import is supported. Active JavaScript `gameplayState` conversion is in progress; the source/target schema contract and acceptance matrix are documented in [the live-save import plan](JAVASCRIPT_LIVE_SAVE_IMPORT.md). Campaign puzzles, campaign encounters, Echo/Convergence guardian state and co-op partner state require explicit validated adapters; no lossy fallback is treated as a successful resume. |
| Arctic surface traversal | Levels 13–15 use data-authored surface profiles with five openings, per-diver breath refill, momentum-based breach arcs, ice-cover blocking and spyhop camera look-ahead. | Regression tests added but not run; desktop/browser visual acceptance and source-side parity review pending. |

These items are implemented in code; “verification pending” does not mean the feature is missing. Regression tests have been added for several of these slices, but have not been confirmed as passing in this environment.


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
| F-05 The Surface source parity | Pygame now implements Arctic surface traversal as a data-authored extension: surface crossing through five air holes, momentum-gated breach/ballistic re-entry, ice-cover blocking and spyhop/camera look-ahead. The current JavaScript reference has per-diver breath zones but does not yet implement these surface actions; do not claim cross-runtime parity until the source behavior is defined and matched. Automated tests are added but not run; desktop/browser acceptance remains pending. |
| Level 18 Pressure Throne puzzle | The JavaScript reference defines `PUZZLE_LEVELS[18]`. The Pygame port has the pressure-coil/light-coil controls, engine-intake water volume, lift/crossflow fields and one-hop pressure relay, but still lacks the full authored intake-valve/deflector and hidden-receiver/prism sequence, engine light network, three conditional currents, boss station and weakness window. |
| Campaign and bonus acceptance | Complete end-to-end playthroughs and visual acceptance for Levels 1–21, Echo 1–7 and Convergence; finish source-parity review. |

### Verification still required

- Run the full pytest suite from `ports/pygame/` and record the result.
- Launch the desktop build and verify representative campaign, guardian, co-op and bonus encounters.
- Package and run Pygbag in a browser; record runtime and visual acceptance.
- Complete the source-vs-Python behavior review across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.

The [migration status checklist](MIGRATION_STATUS.md) tracks the detailed implementation inventory. Tests exist under `tests/`, but the committed full suite, desktop playthroughs and Pygbag/browser runtime have not yet been recorded as passing. Do not treat regression coverage as a substitute for execution or gameplay acceptance.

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
