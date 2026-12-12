# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10. This table lists only features with known implementation gaps. Features whose implementation is present and only need automated-test execution or manual playtest/acceptance are listed under **User trying out** below.

The latest recorded full-suite report is from 2026-12-11, against main commit
`7bf6e7aa7dd9fc9dbf09e8d6e2e25e4d0db45c21` (merge of [PR #159](https://github.com/testuserforme123777-byte/orcagame/pull/159)):
**814 tests executed, 814 passed, 0 failed, 0 errors and 0 skipped**. See
[`test-reports/REPORT.md`](test-reports/REPORT.md) and the accompanying JUnit
and JSON reports. “No related failure reported” means only that the relevant
tests did not report a failure in the cited run; it does not establish complete
gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Playtests / acceptance still needed | Implementation gaps |
|---|---|---|---|---|
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage in the reported suite. | Test supported imports, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Verify that unsupported states fail safely and that documented fallback behaviour is clear. | The active-run importer is incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each newly supported snapshot type. Document JavaScript runtime states that remain unsupported. |


## User trying out

The remaining hands-on checks are grouped by area to avoid repeating the same campaign levels across separate entries.

### Campaign and level content
- Campaign flow, level introductions and world map.
- Levels 1–21, including the Level 18 Pressure Throne sequence.
- Echo 1–7 and The Convergence bonus content.
- Expedition Journal, sonar discovery and level-specific collectibles/routes; verify Journal layout/navigation and spoken output with supported assistive technology.

### Gameplay systems
- Core movement, combat, checkpoints, lives and progression.
- HUD, enemies and guardians.
- Local co-op, including player-specific interactions and shared forces.
- Environmental systems: light range/intensity, breath and pressure behaviour, valve-gated water, waterline visibility and route safety.
- F-05 The Surface, entity-group currents and movable-object physics.
- Daily Tide Trials.
- Save portability and JavaScript live-save import, including supported cases and safe fallback behaviour.

### Runtime, presentation and accessibility
- Desktop runtime and input behaviour; play representative campaign, guardian, co-op and bonus encounters.
- Presentation, accessibility and audio.
- Pygbag/browser runtime: package and run the build in a browser, then verify compatibility, visual layout and behaviour.
- Source-parity review against the JavaScript reference across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.


“Missing?” flags outstanding work, not necessarily absent implementation. Automated
coverage is not complete acceptance: passing unit or integration tests do not
establish full level playthroughs, visual parity, desktop input/audio behaviour
or Pygbag/browser compatibility.

## F-06 ecosystem behaviour status

The predator/prey runtime is implemented in both the JavaScript reference game and the Pygame port. The work from the older F-06 feature branches has been integrated or superseded by newer implementations; those branches should be treated as historical references rather than work to merge.

Implemented behaviour includes:
- Authored species registries and predator/prey relationships.
- Predator targeting, steering, hunt ownership and deterministic frame updates/commits.
- Hunt outcomes and prey lifecycle transitions.
- Authored prey recovery destinations with collision-aware movement, including policies that return prey to its school, respawn it at its origin or leave it absent.
- Runtime snapshot persistence and validation for predator/prey state.
- A 1.5-second hunt-immunity grace period after returned prey reaches its recovery destination. The timer advances deterministically in both runtimes and is persisted and validated in snapshots.

The final F-06 implementation gap identified during the branch audit was the short post-recovery immunity window. It was added in [PR #260](https://github.com/arminkazim7/orcagame/pull/260), which is merged into `main`. The older branches `feature/f06-live-predator-prey-runtime`, `feature/f06-live-predator-prey-runtime-v2`, `feature/f06-owned-hunt-step-runtime` and `feature/f06-prey-recovery-runtime` do not contain outstanding features that should be merged separately. In particular, the old timer/teleport recovery approach was superseded by the newer movement-based recovery implementation.

### Remaining F-06 verification

The implementation is considered complete, but final verification should still be recorded:
- Run the full JavaScript/Node test suite.
- Run the full Pygame test suite with `py -m pytest`.
- Verify the complete recovery sequence in both runtimes: prey reaches its authored recovery destination, remains unhuntable for 1.5 seconds, then becomes huntable again.
- Verify snapshot round-trips while the immunity timer is active, including preservation of the remaining duration and correct expiry after restore.
- Manually playtest representative predator/prey encounters and recovery behaviour.

No full-suite result or successful CI run is claimed here for the merge of PR #260. Automated helper coverage exists for grace-timer countdown, expiry and invalid values, but the full cross-runtime and end-to-end checks above remain to be confirmed.

### Broader ecosystem design backlog

General attractor/repeller fields, including flee-light, remain future design and implementation work and are not part of the completed predator/prey runtime. They are not implemented in the JavaScript reference game either, so they are not currently a Pygame-only porting gap. Define authored field types, influence/range rules, creature responses and puzzle use cases before implementing them in either runtime.

See [the F-06 handoff](../../project/architecture/handoffs/AGENT_HANDOFF_F06.md) for the source-side scope and [the Zone 4 creature-cooperation design](../../docs/level-design/ZONE_4_CREATURE_COOPERATION.md) for the existing creature interaction design.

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
