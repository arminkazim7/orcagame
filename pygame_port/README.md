# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The Python build has three interactive stages from the authored campaign plus the first Sunken Ruins stage. It includes:

- A Pygame CE application loop with a Pygbag-compatible asynchronous frame loop.
- The four original playable-character SVG sprite sheets: Orca, Raccoon, Octopus and Fox. The sheets' original idle, movement, attack and hurt rows are used.
- Character switching using keys **1–4**, with the selected character shown in the HUD.
- All 15 original enemy SVG sprite sheets on the source 4-column × 5-row template, with a shared state-aware loader for idle, move, telegraph, attack and hurt.
- The source game's buoyant swimming model, water drag, current alignment and fixed 1/60-second simulation steps.
- Static authored geometry for Coral Coast — Dives 1, 2 and 3, including platforms, hazards, decorations, spawn points, pickups, derived checkpoints/badges and Level 3's coral-warden arena ID.
- **Dive 1:** four original reef walkers, six required coral devices, the bubble-vent seal, currents, optional seedshot shelf, seedshots, pickups, power-ups, hazard damage, lives, checkpoint recovery and an exit gated by the puzzle.
- **Dive 2:** four original reef flyers, the ordered blue/crosscurrent/hollow anemone sequence, the movable pearl shell with its two stops, the pressure plate, lantern unlock and the authored current field.
- **Dive 3:** the three reef hearts, sonar reveal for the hidden echo shell, restored current field, original Coral Warden boss sprite and full guardian encounter.
- **Sunken Ruins — Dive 1:** authored temple layout, original enemy sheets, magnetic iron relic/cradle, three optical mirror paths, three required receivers, optional sentinel deflector/sensor, movable shield and harmful statue-eye light beam.

Character and enemy artwork is loaded from the original project SVG sprite sheets. The characters and the two active enemy types do not use procedural blob substitutes. If an SVG fails to rasterize, the renderer displays an explicit asset-load warning rather than drawing replacement artwork.

## What is not ported yet

This remains an early migration, not a feature-complete game. The remaining 18 campaign levels, the other 13 enemy types' movement and special attacks, six remaining regular levels in World 2, the other worlds and Echo stages, the Convergence finale, co-op, full character profile/palette customization, advanced puzzle/environment runtimes, campaign progression and unlock persistence, validated save/load, full menus/HUD, synthesized music and the other audio systems are still outstanding.

Level 2's optional whistle-resonance crystal, glowfish-school cooperation route and harmony duet/cache are not yet implemented. Its required six-part route is implemented as a simplified Pygame interaction, with the shell moved in two E-key steps instead of the full physical pushable-object simulation. The remaining enemy sheets are packaged and the renderer can select their animation rows, but those 13 enemy AI/attack behaviours are not yet ported.

The browser build and sprite rendering still need to be tested in a real desktop Pygame installation and through Pygbag/WebAssembly.

## Requirements

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install from this directory:

~~~powershell
py -m pip install -e ".[test,web]"
~~~

You do not need Node.js or npm for the Python test suite.

## Run on desktop

~~~powershell
py main.py
~~~

Controls:

| Action | Keys |
|---|---|
| Swim left / right | A / D or ← / → |
| Swim upward | W, Space or ↑ |
| Swim downward | S or ↓ |
| Interact with coral devices | E |
| Fire seedshots | F or X |
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Start Coral Coast — Dive 1 | F1 |
| Start Coral Coast — Dive 2 | F2 |
| Quit | Esc |

### Dive 1 — The Living Reef

Awaken the outer coral bud first. Use E near the nearby coral devices to activate the six required devices. Shoot the optional seedshot bud after awakening the outer bud. Seedshots damage the reef walkers; it takes two hits to defeat one. You can also stomp a walker by swimming downward onto it. Swim to the right-hand exit after the six required coral devices are active.

### Dive 2 — Anemone Gardens

Activate the three anemones in order: blue basin, crosscurrent, then hollow. Near the pearl shell, press E twice to move it through its two stops and seat it on the pressure plate. Then light the garden lantern with E. Seedshots and stomps defeat the four reef flyers.



### Dive 3 — Heart of the Reef

Restore the Tide Heart and Glow Heart, then use **Q** to reveal the hidden echo shell. Activate the shell and the Root Heart to open the route to the Coral Warden. The guardian has a dedicated original sprite sheet and its own attack pattern.

### Sunken Ruins — Dive 1: Forgotten Entrance

Activate the forecourt magnetic coil with **E**, then approach the iron relic and press **E** to seat it in the cradle. Rotate the forecourt mirror once, the gallery mirror three times, and the guardian mirror twice. The three lantern beams must reach their matching receivers before the vault exit opens.

The red vertical statue-eye beam is harmful. The optional iron shield can be moved with **E** to expose the beam; the optional sentry deflector can also be aligned to its sensor.

## Run tests

From this directory:

~~~powershell
py -m pytest
~~~

The tests cover pure simulation, level data, puzzle logic, encounters and asset-sheet structure without opening a Pygame window. Actual SVG rasterization, desktop display and gameplay still need a real Pygame run.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous main() game loop and an await asyncio.sleep(0) yield inside each frame; both are implemented in orca_game/app.py.

From this directory:

~~~powershell
py -m pygbag .
~~~

Open the local address reported by Pygbag (normally http://localhost:8000). Pygbag requires every asset to live inside the game project; all four character sheets and the original enemy sheets are under pygame_port/assets/. The first browser run may need to download the WebAssembly runtime.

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
