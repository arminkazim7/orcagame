# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The Python build starts in the authored **Coral Coast — Dive 1** level. It includes:

- A Pygame CE application loop with a Pygbag-compatible asynchronous frame loop.
- The four original playable-character SVG sprite sheets: Orca, Raccoon, Octopus and Fox, including their idle, movement, attack and hurt animation rows.
- Character switching using keys **1–4**, with the selected character shown in the HUD.
- All 15 original enemy SVG sprite sheets on the source 4-column × 5-row template, plus a shared state-aware sprite loader for idle, move, telegraph, attack and hurt.
- The source game's buoyant swimming model, water drag, current alignment and fixed 1/60-second simulation steps.
- Static authored geometry for Coral Coast — Dives 1, 2 and 3, including platforms, hazards, decorations, spawn points, pickups, computed checkpoints/badges and Level 3's Coral Warden arena identifier. The Python runtime currently starts in and only plays Dive 1; Dives 2 and 3 are data-only at this stage.
- Four Level 1 reef walkers, with gravity, platform landing, patrol limits, contact damage, stomp defeat and seedshot damage. The other enemy sprite sheets are packaged for later AI integration, but their movement/attack logic is not yet ported.
- Level 1's six required coral devices, activation prerequisites, bubble-vent seal, currents and optional timed seedshot shelf.
- Seedshot firing, power-up effects, one-hit protection, hazard damage, lives, checkpoint recovery and exit gating.

Character and walker artwork is loaded from the original project SVG sprite sheets. There is no procedural blob fallback for the characters: a failed sprite load produces an explicit on-screen asset warning.

## What is not ported yet

This remains an early migration, not a feature-complete game. The remaining 18 campaign levels, the other 14 enemy types' movement and special attacks, bosses and Echo stages, the Convergence finale, co-op, full character selection/profile customization, the complete puzzle/environment runtimes, score/progression/unlock persistence, save/load, full menus/HUD, synthesized music and the other audio systems are still outstanding. Dives 2 and 3 currently provide static layout data only; their puzzles, enemies and guardian encounter are not yet playable. Only Level 1's basic walker encounter is active.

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
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Quit | Esc |

Awaken the outer coral bud first. Use E near the nearby coral devices to activate the six required devices. Shoot the optional seedshot bud after awakening the outer bud. Seedshots damage the reef walkers; it takes two hits to defeat one. You can also stomp a walker by swimming downward onto it. Swim to the right-hand exit after the six required coral devices are active.

## Run tests

From this directory:

```powershell
py -m pytest
```

The test suite imports pure simulation modules without opening a display window. SVG structure tests check that all original character sheets are packaged with the expected number of frames; actual rasterization and drawing still need a real Pygame run.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous `main()` game loop and an `await asyncio.sleep(0)` yield inside each frame; both are implemented in `orca_game/app.py`.

From this directory:

```powershell
py -m pygbag .
```

Open the local address reported by Pygbag (normally `http://localhost:8000`). Pygbag requires every asset to live inside the game project; all four character sheets and the walker sheet are under `pygame_port/assets/`. The first browser run may need to download the WebAssembly runtime.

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
