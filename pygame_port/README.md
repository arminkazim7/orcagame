# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The Python build now starts directly in the authored **Coral Coast — Dive 1** level. It includes:

- A Pygame CE application loop with a Pygbag-compatible asynchronous frame loop.
- The original Orca classic SVG sprite sheet from the JavaScript game: 4 columns × 7 animation rows, including idle, swimming, up/down swimming, attack and hurt.
- The source game's buoyant swimming model, water drag, current alignment and fixed 1/60-second simulation steps.
- The authored Level 1 platforms, hazards, decorations, collectibles, checkpoint, badge and exit coordinates.
- Level 1's six required coral devices, activation prerequisites, bubble-vent seal, currents and optional timed seedshot shelf.
- Seedshot firing, power-up effects, one-hit protection, hazard damage, lives, checkpoint recovery and exit gating.
- Headless pytest coverage for the pure Python simulation and gameplay rules.

The Orca character itself is **not drawn with a procedural placeholder**. The Pygame renderer loads and animates the original repository sprite sheet. If SVG loading fails on a particular Pygame build, the renderer displays an explicit asset-load warning rather than drawing a substitute blob.

## What is not ported yet

This remains an early migration, not a feature-complete game. The other 20 campaign levels, remaining seven-world environment systems, regular enemies and AI, bosses and Echo stages, the Convergence finale, co-op, character selection, Raccoon/Octopus/Fox sprites, full puzzle runtime, score/progression/unlock persistence, save/load, full menus/HUD, synthesized music and the other audio systems are still outstanding. Level 1's regular enemy encounters are not yet active. Its optional seedshot bud and basic six-device puzzle are implemented, but not every advanced source mechanic.

The browser build and sprite rendering still need to be tested in a real desktop Pygame installation and through Pygbag/WebAssembly.

## Requirements

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install from this directory:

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
| Interact with coral devices | E |
| Fire seedshots | F or X |
| Quit | Esc |

Awaken the outer coral bud first. Use E near the nearby coral devices to activate the six required devices. Shoot the optional seedshot bud after awakening the outer bud. Swim to the right-hand exit after the six required devices are active.

## Run tests

From this directory:

```powershell
py -m pytest
```

The test suite imports the pure simulation modules without opening a display window. Tests for the Pygame SVG rasterizer itself still require a real Pygame run.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous `main()` game loop and an `await asyncio.sleep(0)` yield inside each frame; both are implemented in `orca_game/app.py`.

From this directory:

```powershell
py -m pygbag .
```

Open the local address reported by Pygbag (normally `http://localhost:8000`). Pygbag requires every asset to be inside the project folder; the Orca SVG sheet is under `pygame_port/assets/`. The first browser run may need to download the WebAssembly runtime.

References:
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)

## Migration principles

1. Preserve original game behaviour, data and stable identifiers where practical.
2. Keep the JavaScript game playable until the Python version has passed feature-parity checks.
3. Port game systems in small, testable slices.
4. Reuse original artwork and authored level data; convert asset formats only when required by the Python/browser runtime.
5. Keep desktop and browser builds on the same Python simulation code.
