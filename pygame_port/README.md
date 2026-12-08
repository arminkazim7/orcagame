# Orca Adventure — Python/Pygame migration

This directory contains a separate Python implementation of Orca Adventure. The original JavaScript browser game remains the reference implementation and is not modified by the migration.

## Current migration slice

The first slice provides a runnable Python scene using the authored geometry for Coral Coast — Dive 1 with:

- A Pygame / pygame-ce application loop.
- The existing game's buoyant swimming model: horizontal and vertical acceleration, water drag, current-alignment speed bonus, and bounded physics steps.
- One-way and solid platform collision.
- A lead camera using the existing 960 × 540 logical view and the authored 4,800-unit campaign level width.
- Basic procedural orca artwork, level-one terrain, hazard/decor placement and collectible markers.
- Headless unit tests for input mapping, movement, collision and camera behaviour.

**This is not yet a full game port.** Only Level 1's static authored layout has been migrated; the remaining 20 campaign levels, enemies, bosses, puzzle systems, co-op, progression, saves, full character animation, menus and synthesized audio remain outstanding. Level 1 hazard, collectible, checkpoint and exit markers are currently visual only; their gameplay interactions are not yet wired.

## Requirements

- Python 3.10 or newer
- pygame-ce
- pytest for tests
- pygbag for browser packaging

Install the Python dependencies from this directory:

```powershell
py -m pip install -e ".[test,web]"
```

You do not need Node.js or npm for the Python test suite.

## Run on desktop

```powershell
py main.py
```

Controls:

| Action | Keys |
|---|---|
| Swim left / right | A / D or ← / → |
| Swim upward | W, Space or ↑ |
| Swim downward | S or ↓ |
| Quit | Esc |

## Run tests

From this directory:

```powershell
py -m pytest
```

The current tests exercise the simulation modules without opening a Pygame window.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its game loop must be asynchronous and yield with `await asyncio.sleep(0)` each frame; the app entry point follows that requirement.

From this directory:

```powershell
py -m pygbag .
```

Then open the local address reported by Pygbag (normally `http://localhost:8000`). The first browser build may download the WebAssembly runtime. No Node.js or npm is required for this packaging step.

References:
- [Pygbag project and usage](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)

## Migration principles

1. Preserve original game behaviour and stable identifiers where practical.
2. Keep the JavaScript game playable until the Python version has passed feature-parity checks.
3. Port game systems in small, testable slices.
4. Reuse original artwork and authored level data; convert asset formats only when required by the Python/browser runtime.
5. Keep desktop and browser builds on the same Python simulation code.
