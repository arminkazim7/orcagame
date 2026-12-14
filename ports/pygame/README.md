# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-10. This table lists only features with known implementation gaps. Features whose implementation is present and only need automated-test execution or manual playtest/acceptance are listed under **User trying out** below.

The latest recorded full-suite report is a **historical** run from 2026-12-11, against main commit
`7bf6e7aa7dd9fc9dbf09e8d6e2e25e4d0db45c21` (merge of [PR #159](https://github.com/testuserforme123777-byte/orcagame/pull/159)):
**814 tests executed, 814 passed, 0 failed, 0 errors and 0 skipped**. This report predates the subsequent custom-level editor and its expanded test coverage; it is **not a current baseline** and must not be used to claim that the current Pygame suite passes. A fresh full-suite result is pending. See
[`test-reports/REPORT.md`](test-reports/REPORT.md) for the historical report and
[`LEVEL_EDITOR_AGENT_BRIEF.md`](LEVEL_EDITOR_AGENT_BRIEF.md) (Part A and Part D3) for the current editor status and verification commands. “No related failure reported” means only that the relevant tests did not report a failure in the cited run; it does not establish complete gameplay or platform acceptance.

| Area / feature | Pygame implementation / port status | Automated verification recorded | Playtests / acceptance still needed | Implementation gaps |
|---|---|---|---|---|
| Save portability and JavaScript live-save import | Pygame progression migration, JavaScript profile/progression import, strict partial active-run importer, portable JSON transfer and campaign resume snapshots. Only explicitly solo, pristine puzzle/encounter snapshots are eligible; unsupported or ambiguous states fall back to profile/progression import while preserving the existing Pygame resume. | Profile/progression migration, browser-storage adapters, portable JSON transfer and Pygame campaign/guardian resume have test coverage in the historical reported suite. | Test supported imports, invalid/ambiguous snapshots, fallback to profile/progression import, and preservation of an existing Pygame resume. Verify that unsupported states fail safely and that documented fallback behaviour is clear. | The active-run importer is incomplete. Implement and validate adapters for puzzle state, campaign encounter/boss state, Echo/Convergence guardian state and co-op partner state. Add migration tests for each newly supported snapshot type. Document JavaScript runtime states that remain unsupported. |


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

#### F-06 predator/prey ecosystem

Remaining implementation and acceptance work:
- Complete live Level 2 acceptance: playtest the lamp switch, creature-plate dwell/latching and route stability; confirm the coral-baffle shadow remains legible and does not obscure the glowfish route.
- Expand tagged movable-object coverage for simultaneous/competing fields and solid-geometry occlusion. Verify deterministic steering, collision and recovery outcomes.
- Validate combined lure and flee-light behavior, source activation, response-tag filtering and recovery. Migrate any remaining legacy whistle-lure path only after the shared implementation is stable.
- Verify authored ecosystem fields are wired through the complete predator/prey encounter and population update in both runtimes. Playtest pursuit, prey evasion, refuge behavior, speed limits, world bounds and solid-geometry collision.
- Validate save/resume for authored field controls, puzzle latches and relevant encounter state. Recompute transient acceleration after restore; reject invalid field IDs, controller states and creature/object references safely.
- Run matching JavaScript and Pygame fixtures and gameplay scenarios for field direction, falloff, source gating, occlusion, collision and puzzle completion. Keep update ordering deterministic and compare outcomes within documented numeric tolerances.
- Run the full JavaScript/Node and Pygame test suites (including `py -m pytest` for Pygame), then complete browser and desktop playthroughs of the affected levels and predator/prey encounters.

F-06 is not complete until these remaining implementation checks and gameplay acceptance tasks pass in both runtimes. See the [authored behavior contract](../../project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md) and [Python/Pygame design contract](../../project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md) for detailed requirements.

### Runtime, presentation and accessibility
- Desktop runtime and input behaviour; play representative campaign, guardian, co-op and bonus encounters.
- Presentation, accessibility and audio.
- Pygbag/browser runtime: package and run the build in a browser, then verify compatibility, visual layout and behaviour.
- Source-parity review against the JavaScript reference across movement, combat, puzzles, audio, accessibility, UI, save/restore and progression.


“Missing?” flags outstanding work, not necessarily absent implementation. Automated
coverage is not complete acceptance: passing unit or integration tests do not
establish full level playthroughs, visual parity, desktop input/audio behaviour
or Pygbag/browser compatibility.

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

## Custom level editor

The Pygame port includes a versioned `.orcalevel.json` format, a desktop editor and a custom-level runtime. Launch the editor with `py -m orca_game.editor` or `py main.py --editor`; launch a saved custom level directly with `py main.py --level examples/tutorial_reef.orcalevel.json`. In the editor, F5 starts a play-test in the same window and Esc returns to the editor. Custom runs are isolated from campaign progression and resume saves.

The editor includes a searchable palette, original enemy/boss palette previews with fallbacks, an interactive properties inspector, resize handles, multi-object align/distribute and a clickable mini-map. See [LEVEL_EDITOR.md](LEVEL_EDITOR.md) for the schema, shortcuts, validation and current limitations. Example files: [tutorial reef](examples/tutorial_reef.orcalevel.json), [guardian arena](examples/guardian_arena.orcalevel.json), and [enemy showcase](examples/enemy_showcase.orcalevel.json).

The title screen and Expedition Atlas also include a **Custom Levels** catalog (shortcut `U`). It lists `custom_levels/*.orcalevel.json` with author and validation status; Enter launches a valid file and Esc returns to the previous menu. Invalid files remain visible with an error instead of crashing the menu. Custom runs do not write campaign progression or resume saves. See [LEVEL_EDITOR.md](LEVEL_EDITOR.md) for the full workflow.
