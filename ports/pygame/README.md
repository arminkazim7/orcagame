# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to setup and run instructions. Implementation status, parity gaps, open acceptance work and the contribution rules are in [AGENTS.md](AGENTS.md).

## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The latest uploaded full-suite report was generated on 2026-12-16 at 12:33 UTC against commit `2b28f20` and records **1,496 passed / 1,496 tests**, with no failures, errors or skips. This report includes the EP-3 typed-inspector and EP-5 state-machine/optical-effect changes. EP-6 active-run import adapters are now implemented on branch `feature/pygame-editor-ep6-live-state-import`; its new focused tests still require PR CI verification. The EP-6 adapter maps supported puzzle state by ID, campaign enemies/guardians and Echo/Convergence guardians; it recreates and realigns Player 2 for an explicit saved co-op run, matching the JavaScript restore contract, and falls back safely for unsupported or ambiguous runtime state. JavaScript does not persist its RNG state, so imported Pygame encounters continue from a deterministic snapshot-derived seed. Automated tests do not establish desktop, Pygbag/browser or full source-parity acceptance. See [AGENTS.md](AGENTS.md) for the module-by-module parity map, verified gaps and open playtest/acceptance list. The F-06 authored custom ecosystem runtime connects predator capture outcomes to grouped school scatter/reform and includes deterministic school-member checkpoint state; direct-refuge routing is not general multi-waypoint pathfinding. Campaign mechanic parity also preserves finite orientation cycles for imported light mirrors and the Level 19 three-state gravity controller, and adapts the Level 11 ordered spore-bell/fan gates and Level 12 tide-light/root-pillar sequence. Campaign-to-custom parity remains partial for other bespoke levels.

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
