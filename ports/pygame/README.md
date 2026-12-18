# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to setup and run instructions. Implementation status, parity gaps, open acceptance work and the contribution rules are in [AGENTS.md](AGENTS.md).

## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The Surface (F-05) is an intentional Pygame-only Arctic traversal extension, not a pending JavaScript parity item; its contract is documented in [AGENTS.md](AGENTS.md). PP-1 score-based extra lives are implemented: enemy-defeat score awards grant one capped extra life per crossed 10,000-point threshold. PP-2 Orcalord progression is implemented: all 21 campaign levels must be cleared on Hard; the permanent unlock, one-time notice, title banner, atlas/Journal indicators and JavaScript/portable-save migration are included. Both packages remain gated on a green full-suite run under PP-0. The latest uploaded full-suite report was generated on 2026-12-16 at 15:00 UTC against commit `cc265425` and records **1,503 passed / 1,518 tests** with **15 failures** (package PP-0 in [AGENTS.md](AGENTS.md)). This report includes the EP-3 to EP-7 editor changes. EP-6 active-run import adapters are merged (#233); 13 of their tests currently fail (PP-0). The EP-6 adapter maps supported puzzle state by ID, Level 2 predator/prey checkpoints, Level 17 smoker-pulse phase checkpoints, Levels 10–12 companion checkpoints, Level 11 school position/lure state, campaign enemies/guardians and Echo/Convergence guardians; it recreates and realigns Player 2 for an explicit saved co-op run, matching the JavaScript restore contract, and falls back safely for unsupported or ambiguous runtime state. JavaScript does not persist its RNG state, so imported Pygame encounters continue from a deterministic snapshot-derived seed. Automated tests do not establish desktop, Pygbag/browser or full source-parity acceptance. See [AGENTS.md](AGENTS.md) for the module-by-module parity map, verified gaps and open playtest/acceptance list. The F-06 authored custom ecosystem runtime connects predator capture outcomes to grouped school scatter/reform and includes deterministic school-member checkpoint state; direct-refuge routing is not general multi-waypoint pathfinding. PP-4 campaign ecosystem work now routes Level 2 whistle-follow steering through the shared field evaluator and adds validated school/controller/pearl-shell campaign resume state with deterministic regression tests; full-suite verification is pending. Campaign mechanic parity also preserves finite orientation cycles for imported light mirrors and the Level 19 three-state gravity controller, and adapts the Level 11 ordered spore-bell/fan gates and Level 12 tide-light/root-pillar sequence. Campaign-to-custom parity remains partial for other bespoke levels. PP-5 adds a checked-in JavaScript puzzle-data reference and drift tests for all 21 campaign levels (device IDs and required states), named sequences and authored sonar ranges; test execution is pending.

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

- [Port agent file](AGENTS.md) — module parity map, gaps, open acceptance work, porting workflow, rules and checklists.
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)
