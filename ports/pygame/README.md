# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10. This single status table combines implementation scope, automated evidence and outstanding work. “Missing?” is **Yes** whenever implementation, test execution or acceptance is still incomplete; it does not necessarily mean the feature itself is absent.

The latest recorded full-suite report is from 2026-12-11, against main commit
`286318eee6a054fe55c5f253ba9ff78d1dd21417` (merge of [PR #138](https://github.com/testuserforme123777-byte/orcagame/pull/138)):
**767 tests executed, 767 passed, 0 failed, 0 errors and 0 skipped**. The JUnit
report includes both Journal integration tests added in PR #138. “No related
failure reported” means only that the relevant tests did not report a failure
in the cited run; it does not establish complete gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Missing? | Missing work / acceptance |
|---|---|---|---|---|
| Campaign and level introductions | 21 campaign levels across seven worlds, with source-authored titles, world names and narrative briefings; seven Echo bonus encounters and The Convergence finale. | Briefing rendering and navigation tests are present; the briefing-render test passed in the reported suite. | Yes | Play through all 21 campaign levels and confirm the correct briefing appears on every entry, including after victory/continue and when returning to the atlas. Verify start, Escape/back navigation and the setting that skips introductions. Compare all 21 titles, world names and story text with the JavaScript source. Check desktop and Pygbag/browser layout. |
| World map | Interactive seven-realm expedition atlas with connected level routes, clear/ready/locked states, geometric guardian seals, mouse selection and keyboard navigation. | Regression tests cover progression unlocks, map hit targets at desktop/browser sizes, pointer selection, locked-node rejection, screen-reader narration, and high-contrast/reduced-motion rendering. The new tests have not yet been run. | Yes | First run the new world-map regression tests, then the full pytest suite, and record the results. Fix any failures. After tests pass, manually verify on desktop and Pygbag/browser: unlocked/locked route states, mouse selection, keyboard focus/selection and Enter-to-dive, map scaling at supported sizes, high-contrast/reduced-motion appearance, and spoken realm/level/guardian announcements with a supported screen reader. |
| Core systems | Swimming, currents, collisions, hazards, pickups, power-ups, checkpoints, lives, puzzle devices and camera. | Broad test coverage exists; the recorded full suite had one Surface failure, fixed later by PR #131. | Yes | Run and record a current focused and full pytest suite after the Surface fix. Then play through representative levels to verify swimming and current forces, solid collisions and hazards, pickup/power-up effects, checkpoint activation, life loss/respawn, puzzle-device interaction and camera tracking. Include edge cases such as falling, recovery and level transitions; fix any mismatch with the JavaScript reference. |
| Enemies and guardians | All 15 regular enemy types and all seven campaign guardians, with source-authored behaviours, co-op targeting, per-world enemy hue filters and the saturated/contrasted hard-mode look. | Existing regression tests cover enemy type bands, AI attacks, nearest-diver targeting, damage, all seven guardian attack families/phase-two patterns, source-definition values and sprite filters. New visible-pixel render and guardian lifecycle tests have not yet been executed. | Yes | Run the new enemy/guardian render and lifecycle tests, then the full pytest suite; record results and fix failures. Manually fight each of the seven campaign guardians through every phase to defeat, checking attack timing, hit/damage feedback, targeting in solo and co-op, defeat transitions and reward/progression. Compare all 15 enemy sprites and seven guardian sheets at desktop and Pygbag/browser sizes against the reference; use [the encounter visual acceptance checklist](ENCOUNTER_VISUAL_ACCEPTANCE.md). |
| Level content and Level 18 Pressure Throne | Authored campaign layouts and puzzle runtimes. Level 18's authored engine, pressure and boss-station sequence is ported. | Level 18 authored-layout and puzzle-runtime integration tests ran without a reported failure in the recorded suite. | Yes | Play through Levels 1–21 and verify each authored layout, route, puzzle device and progression transition against the JavaScript reference. For Level 18 specifically, verify engine activation, pressure-field direction/range and gating, boss-station sequence, timing, checkpoint/recovery and solo/co-op behaviour. Record desktop and browser results; fix missing or divergent content. |
| Level 7 regression fixes | Builder-selection and sonar-buffer fixes are represented in regression tests; bounded-buffer origin expectation is `2300`. | Tests are present, but focused and full pytest suites have not been rerun since the correction; no passing result is established for that correction. | Yes | Run the Level 7 builder-selection and sonar-buffer regression tests and the full pytest suite; record the exact command, commit and pass/fail counts. Confirm the bounded-buffer origin is `2300` in the relevant scenario. Then manually verify builder selection and sonar-buffer behaviour in Level 7 on desktop and Pygbag/browser. |
| Bonus content | Seven Echo routes and guardian rule engines, plus Convergence. Echo objects use continuous swimmer/gravity movement and bounded light tracing. | Implementation is present; all-stage gameplay and guardian parity are not fully verified. | Yes | Complete a playthrough of Echo stages 1–7 and The Convergence finale. Verify each stage's objectives, movement/physics, light tracing, guardian phases, defeat/reward and unlock/return flow. Compare guardian rules and stage content with the JavaScript reference, including any differences in solo/co-op. Record desktop and Pygbag/browser results. |
| Presentation and accessibility | Customization, palettes, reduced-motion-aware effects, touch controls, remappable inputs and supported speech/Braille output. Native reader support depends on the platform. | Automated coverage is partial; platform-specific acceptance is not recorded. | Yes | Identify and run the remaining presentation/accessibility tests, then record results. Manually verify palette/customization changes, reduced-motion settings, touch controls, input remapping and persistence. Test speech and Braille output with the supported desktop assistive technology; separately verify what is supported in Pygbag/browser and document platform limitations rather than assuming parity. |
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage in the reported suite. | Yes | The active-run importer is intentionally incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each supported snapshot, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Document any JavaScript runtime states that remain unsupported. |
| Environmental systems and valve-gated water | Reusable bounded light, breath and pressure systems. Levels 16 and 18 include sustained, device-gated directional pressure fields. Level 14 has three valve-gated basins. | Level 14/16/18 coverage exists; the newly added Level 14 and Level 18 resume-waterline tests have not yet been confirmed by a test run. | Yes | Run the new Level 14 and Level 18 resume-waterline tests plus the full pytest suite; record results and fix failures. Manually verify all three Level 14 valves control only their own basins, and check waterline restoration after pause/resume or save/load where supported. Verify Level 16/18 pressure-field direction, range and device gating, buoyancy/drag, co-op forces, route safety and visible waterline. Broader cross-world environmental authoring and visual tuning are still unfinished; identify and implement the missing authored cases before calling this complete. |
| F-05 The Surface | Pygame-side solid-ice traversal and return behaviour; the JavaScript reference defines breath zones, not surface traversal. | The baseline failed `test_ballistic_return_cannot_pass_through_solid_ice`; PR #131 contains the fix, but no post-merge full-suite result is recorded. | Yes | Re-run `test_ballistic_return_cannot_pass_through_solid_ice` and the focused Surface tests against current main, then run the full pytest suite and record the results. Manually verify ballistic return cannot pass through solid ice, surface traversal and return behave consistently, and the fix works on desktop and Pygbag/browser. |

## User trying out

User trying out: Runtime

User trying out: Campaign and level introductions

User trying out: World map

User trying out: Expedition Journal and sonar discovery

User trying out: Core systems

User trying out: Gameplay HUD

User trying out: Enemies and guardians

User trying out: Level content and Level 18 Pressure Throne

User trying out: Bonus content

User trying out: Local co-op

User trying out: Presentation and accessibility

User trying out: Audio

User trying out: Save portability and JavaScript live-save import

User trying out: Environmental systems and valve-gated water

User trying out: F-05 The Surface

User trying out: Entity-group currents

User trying out: Daily Tide Trials

User trying out: Movable-object physics

“Missing?” flags outstanding work, not necessarily absent implementation. Automated
coverage is not complete acceptance: passing unit or integration tests do not
establish full level playthroughs, visual parity, desktop input/audio behaviour
or Pygbag/browser compatibility.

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

- Complete desktop and Pygbag/browser acceptance for the Journal, including spoken output with supported assistive technology and visual layout/navigation.
- Launch the desktop build and verify representative campaign, guardian, co-op and bonus encounters.
- Package and run Pygbag in a browser; record runtime and visual acceptance.
- Complete the source-vs-Python behaviour review across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.

The [migration status checklist](MIGRATION_STATUS.md) tracks the detailed implementation inventory. The latest recorded full suite ran 767 tests and passed all 767, including both Journal integration tests added in PR #138. Desktop playthroughs and Pygbag/browser acceptance are still not recorded as complete. Do not treat regression coverage as a substitute for execution or gameplay acceptance.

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
