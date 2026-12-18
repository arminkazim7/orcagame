# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to setup and run instructions. Implementation status, parity gaps, open acceptance work and the contribution rules are in [AGENTS.md](AGENTS.md).

## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The Surface (F-05) is an intentional Pygame-only Arctic traversal extension, not a pending JavaScript parity item. PP-1 score-based extra lives and PP-2 Orcalord progression are implemented.

The latest uploaded full-suite report was generated on **2026-12-18 08:37 UTC** against commit `39c9ec075c95dbc0adf9e05ea25e3b4ee0793b62` and records **1,594 passed / 1,594 tests**, with zero failures, errors or skips. This is the green baseline before the current implementation branch; CI must verify the branch's newer Echo enemy/checkpoint and authored-school changes before those changes can be called verified.

The current branch adds regular-enemy and enemy-owned-projectile restore for Echo 1–7 and Convergence, persisted in validated `echo_walkers` checkpoints. It also adds a shared route/follow runtime for the source-authored schools on campaign Levels 1 and 3 and Echo 1 and 4, including rendering, live-save import and checkpoint persistence. Existing Level 2 and Level 11 school adapters remain in place. The source currently authors no per-school member/scatter rosters, no campaign predator/prey roster and only one timed Seedshot device; those are not missing authored features.

Implementation work remains in PP-5 (puzzle-data drift coverage for world geometry, school/companion rosters, light networks and guardian/phase tuning) and PP-7 (the subsystem source-vs-Python audit). Desktop campaign/guardian playthroughs, input/audio acceptance, Pygbag build/browser testing and visual source-parity acceptance are also not recorded as complete. See [AGENTS.md](AGENTS.md) for the itemized checklist.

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
