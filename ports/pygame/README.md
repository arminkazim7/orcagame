# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10. The table separates **playtests / acceptance still needed** from **implementation gaps**. A pending playtest or unrun test does not, by itself, mean the feature is unimplemented.

The latest recorded full-suite report is from 2026-12-11, against main commit
`286318eee6a054fe55c5f253ba9ff78d1dd21417` (merge of [PR #138](https://github.com/testuserforme123777-byte/orcagame/pull/138)):
**767 tests executed, 767 passed, 0 failed, 0 errors and 0 skipped**. The JUnit
report includes both Journal integration tests added in PR #138. “No related
failure reported” means only that the relevant tests did not report a failure
in the cited run; it does not establish complete gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Playtests / acceptance still needed | Implementation gaps |
|---|---|---|---|---|
| Campaign and level introductions | 21 campaign levels across seven worlds, with source-authored titles, world names and narrative briefings; seven Echo bonus encounters and The Convergence finale. | Briefing rendering and navigation tests are present; the briefing-render test passed in the reported suite. | Play through all 21 campaign levels. Confirm the correct briefing appears on every entry, including after victory/continue and when returning to the atlas. Verify start, Escape/back navigation and the setting that skips introductions. Compare all 21 titles, world names and story text with the JavaScript source. Check desktop and Pygbag/browser layout. | No specific missing briefing implementation is currently identified. Fix any content, flow or layout defects found during acceptance. |
| World map | Interactive seven-realm expedition atlas with connected level routes, clear/ready/locked states, geometric guardian seals, mouse selection and keyboard navigation. | Regression tests cover progression unlocks, map hit targets at desktop/browser sizes, pointer selection, locked-node rejection, screen-reader narration, and high-contrast/reduced-motion rendering. The new tests have not yet been run. | Run the new world-map regression tests, then the full pytest suite; record results and fix failures. Manually verify unlocked/locked route states, mouse selection, keyboard focus/selection and Enter-to-dive, map scaling, high-contrast/reduced-motion appearance, and spoken announcements with a supported screen reader. | No specific missing world-map implementation is currently identified. Address any defects exposed by tests or playtesting. |
| Core systems | Swimming, currents, collisions, hazards, pickups, power-ups, checkpoints, lives, puzzle devices and camera. | Broad test coverage exists; the recorded full suite had one Surface failure, fixed later by PR #131. | Run and record a current focused and full pytest suite after the Surface fix. Play representative levels to verify swimming/current forces, collisions/hazards, pickups/power-ups, checkpoint activation, life loss/respawn, puzzle interaction and camera tracking. Include falling, recovery and level transitions. | No specific missing core-system implementation is currently identified. Any parity defects discovered in playtesting remain to be fixed. |
| Enemies and guardians | All 15 regular enemy types and all seven campaign guardians, with source-authored behaviours, co-op targeting, per-world enemy hue filters and the saturated/contrasted hard-mode look. | Existing regression tests cover enemy type bands, AI attacks, nearest-diver targeting, damage, all seven guardian attack families/phase-two patterns, source-definition values and sprite filters. New visible-pixel render and guardian lifecycle tests have not yet been executed. | Run the new enemy/guardian render and lifecycle tests, then the full pytest suite. Manually fight each of the seven campaign guardians through every phase to defeat; check attack timing, hit/damage feedback, solo/co-op targeting, defeat transitions and rewards. Compare all 15 enemy sprites and seven guardian sheets at desktop and browser sizes using the [encounter visual acceptance checklist](ENCOUNTER_VISUAL_ACCEPTANCE.md). | No specific missing enemy or guardian system is currently identified. Implement fixes for any behaviour or visual-parity defects found during acceptance. |
| Level content and Level 18 Pressure Throne | Authored campaign layouts and puzzle runtimes. Level 18's authored engine, pressure and boss-station sequence is ported. | Level 18 authored-layout and puzzle-runtime integration tests ran without a reported failure in the recorded suite. | Play through Levels 1–21 and verify each authored layout, route, puzzle device and progression transition against the JavaScript reference. For Level 18, verify engine activation, pressure-field direction/range and gating, boss-station sequence, timing, checkpoint/recovery and solo/co-op behaviour. Record desktop and browser results. | No specific missing Level 18 implementation is currently identified. The completeness of the remaining level content must be established by the playthrough; implement any confirmed omissions or source divergences. |
| Level 7 regression fixes | Builder-selection and sonar-buffer fixes are represented in regression tests; bounded-buffer origin expectation is `2300`. | Tests are present, but focused and full pytest suites have not been rerun since the correction; no passing result is established for that correction. | Run the Level 7 builder-selection and sonar-buffer regression tests and the full pytest suite; record the exact command, commit and pass/fail counts. Confirm the bounded-buffer origin is `2300`. Then manually verify builder selection and sonar-buffer behaviour in Level 7 on desktop and browser. | No additional implementation gap is currently identified beyond correcting any regression exposed by the focused tests or playtest. |
| Bonus content | Seven Echo routes and guardian rule engines, plus Convergence. Echo objects use continuous swimmer/gravity movement and bounded light tracing. | Implementation is present; all-stage gameplay and guardian parity are not fully verified. | Complete a playthrough of Echo stages 1–7 and The Convergence finale. Verify objectives, movement/physics, light tracing, guardian phases, defeat/reward and unlock/return flow. Compare guardian rules and stage content with the JavaScript reference, including solo/co-op. Record desktop and browser results. | No specific missing bonus-stage implementation is currently identified. Implement any omissions or parity defects confirmed during the full playthrough. |
| Presentation and accessibility | Customization, palettes, reduced-motion-aware effects, touch controls, remappable inputs and supported speech/Braille output. Native reader support depends on the platform. | Automated coverage is partial; platform-specific acceptance is not recorded. | Identify and run the remaining presentation/accessibility tests, then record results. Manually verify palette/customization changes, reduced-motion settings, touch controls, input remapping and persistence. Test speech and Braille output with supported desktop assistive technology; separately verify Pygbag/browser support and document platform limitations. | No specific missing presentation feature is currently identified. Platform-specific limitations must be documented; implement any confirmed missing supported behaviour. |
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage in the reported suite. | Test supported imports, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Verify that unsupported states fail safely and that documented fallback behaviour is clear. | The active-run importer is incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each newly supported snapshot type. Document JavaScript runtime states that remain unsupported. |
| Environmental systems and valve-gated water | Reusable bounded light, breath and pressure systems. Levels 16 and 18 include sustained, device-gated directional pressure fields. Level 14 has three valve-gated basins. | Level 14/16/18 coverage exists; the newly added Level 14 and Level 18 resume-waterline tests have not yet been confirmed by a test run. | Run the new Level 14 and Level 18 resume-waterline tests plus the full pytest suite; record results and fix failures. Manually verify all three Level 14 valves control only their own basins, waterline restoration after pause/resume or save/load where supported, Level 16/18 pressure direction/range/device gating, buoyancy/drag, co-op forces, route safety and visible waterline. | Broader cross-world environmental authoring and visual tuning are unfinished. Identify and implement the missing authored cases and tune them before calling this complete. |
| F-05 The Surface | Pygame-side solid-ice traversal and return behaviour; the JavaScript reference defines breath zones, not surface traversal. | The baseline failed `test_ballistic_return_cannot_pass_through_solid_ice`; PR #131 contains the fix, but no post-merge full-suite result is recorded. | Re-run `test_ballistic_return_cannot_pass_through_solid_ice` and focused Surface tests against current main, then run the full pytest suite and record results. Manually verify ballistic return cannot pass through solid ice and surface traversal/return work on desktop and browser. | No additional Surface implementation gap is currently identified. Fix any remaining collision or traversal defects found by verification. |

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
