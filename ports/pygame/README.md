# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to Pygame-specific implementation status and developer workflows.

## Port status

Audited against `orca_game/` on 2026-12-09.

| Area | Pygame implementation |
|---|---|
| Runtime | pygame-ce, fixed 60 Hz simulation and Pygbag-compatible asynchronous loop. |
| Campaign | 21 campaign levels across seven worlds, plus seven Echo bonus encounters and The Convergence finale. |
| World map | Interactive seven-realm expedition atlas with connected level routes, clear/ready/locked states, guardian seals, mouse selection and keyboard navigation. |
| Expedition Journal | 22 creature and guardian records grouped by realm; sonar discoveries, field notes, source references, saved discovery IDs and seven realm-completion pod markings. Open with `J` from the title/map. |
| Core systems | Swimming, currents, collisions, hazards, pickups, power-ups, checkpoints, lives, puzzle devices and camera. |
| Enemies and guardians | All 15 regular enemy types and all seven campaign guardians, with source-authored behaviours and co-op targeting. Regression coverage is present; full encounter playthrough/visual acceptance remains pending. |
| Level content | Authored campaign layouts and puzzle runtimes; see the source modules and [migration status](MIGRATION_STATUS.md) for the detailed implementation inventory. |
| Bonus content | Seven Echo routes and guardian rule engines, plus Convergence. Echo objects use continuous swimmer/gravity movement and bounded light tracing; visual/gameplay and source-parity acceptance remain pending. |
| Local co-op | Same-device two-player play with independent controls and player ownership, shared progression/objectives, per-diver effects and recovery. Online multiplayer is out of scope. |
| Presentation and accessibility | Customization, palettes, reduced-motion-aware effects, touch controls, remappable inputs and supported speech/Braille output. Native reader support depends on the platform. Desktop/browser visual acceptance remains pending. |
| Audio | Runtime-synthesized music and sound effects, with separate music/effects settings. |
| Save portability | Pygame progression migration, compatible JavaScript profile/progression import, portable JSON transfer and campaign resume snapshots. JavaScript live gameplay snapshots are not converted; Echo guardian AI is not included in resume snapshots. |
| Environmental systems | Reusable bounded light, breath and pressure systems. Their authored level coverage remains scoped; broader cross-world authoring and visual tuning need acceptance. |
| Daily Tide Trials | Deterministic daily challenges, source-compatible layouts/seeds, bounded solver/replay validation and saved best times. Desktop/browser visual acceptance remains pending. |
| Movable-object physics | Bounded continuous swimmer-push and magnetic-field movement for the Level 2 pearl shell, Level 4 relic/shield, Level 5 relic/weight, Level 6 core and Level 9 crystal. Purpose-built models provide continuous movement and contact-driven puzzle activation; this is not a general-purpose rigid-body solver. |

## Known gaps and acceptance

| Area | Remaining work |
|---|---|
| F-03 Sound radar | Partial: stereo panning and sonar/material-return audio exist. The full source feature still needs independent radar/caption settings, direction/distance captions and off-screen edge indicators. |
| F-05 The Surface | Partial: per-diver under-ice breath and selected buoyancy systems exist. Surface crossing, momentum-based breach, spyhop/camera look-ahead and authored air-hole/surface integration are not ported. |
| F-06 Ecosystem puzzles | Partial: whistle-led glowfish attraction, creature-only plates, school routing and companion commands exist. General attractor/repeller (including flee-light) and predator/prey behaviors are not ported. |
| JavaScript live-save import | Profile/progression import is supported; JavaScript active `gameplayState` snapshots are not converted. |
| Echo encounter resume | Echo guardian AI and transient encounter state restart on resume rather than continuing mid-fight. |
| Level 18 powered domes | The JavaScript reference has no `PUZZLE_LEVELS[18]` device definitions, so the conditional domes remain unpowered; this mirrors the source data. |
| Campaign and bonus acceptance | Complete end-to-end playthroughs and visual acceptance for Levels 1–21, Echo 1–7 and Convergence; finish source-parity review. |
| Verification | Run the full pytest suite, launch the desktop build, package/run Pygbag in a browser, and record visual/gameplay acceptance. |

The [migration status checklist](MIGRATION_STATUS.md) tracks implemented slices and outstanding work in more detail. Tests exist under `tests/`, but the committed full suite, desktop playthroughs and Pygbag/browser runtime have not yet been recorded as passing. Do not treat regression coverage as a substitute for execution or gameplay acceptance.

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
