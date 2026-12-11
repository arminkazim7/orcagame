# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10. This table lists only features with known implementation gaps. Features whose implementation is present and only need automated-test execution or manual playtest/acceptance are listed under **User trying out** below.

The latest recorded full-suite report is from 2026-12-11, against main commit
`286318eee6a054fe55c5f253ba9ff78d1dd21417` (merge of [PR #138](https://github.com/testuserforme123777-byte/orcagame/pull/138)):
**767 tests executed, 767 passed, 0 failed, 0 errors and 0 skipped**. The JUnit
report includes both Journal integration tests added in PR #138. “No related
failure reported” means only that the relevant tests did not report a failure
in the cited run; it does not establish complete gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Playtests / acceptance still needed | Implementation gaps |
|---|---|---|---|---|
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage in the reported suite. | Test supported imports, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Verify that unsupported states fail safely and that documented fallback behaviour is clear. | The active-run importer is incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each newly supported snapshot type. Document JavaScript runtime states that remain unsupported. |
| Environmental systems and valve-gated water | Reusable bounded light, breath and pressure systems. Bioluminescent landmarks are authored across all seven campaign realms. Levels 16 and 18 include sustained, device-gated directional pressure fields. Level 14 has three independent valve-gated basins. | Focused coverage exists for Level 14 basin independence, buoyancy/drag and resume state; Level 16 pressure/core/wave/co-op interactions; Level 18 pressure fields, dome gating and resume state; and cross-world light landmark authoring. New cross-world light coverage and the Level 14/18 resume-waterline tests still require execution. | Run focused environmental tests, including Level 14 and Level 18 resume-waterline cases, then the full pytest suite; record results and fix failures. Manually verify the three Level 14 valves and basin isolation, waterline restoration, Level 16/18 pressure direction/range/device gating, buoyancy/drag, co-op forces, route safety, light visibility and browser/desktop readability. | No known missing shared-system implementation remains in this slice. Final light-range/intensity tuning and hands-on desktop/browser acceptance remain open. |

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
