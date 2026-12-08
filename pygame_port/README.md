# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The Python build now has three playable stages from the authored **Coral Coast** campaign, including the first guardian battle. It includes:

- A Pygame CE application loop with a Pygbag-compatible asynchronous frame loop.
- The four original playable-character SVG sprite sheets: Orca, Raccoon, Octopus and Fox. The sheets' original idle, movement, attack and hurt rows are used.
- Character switching using keys **1–4**, with the selected character shown in the HUD.
- All 15 original enemy SVG sprite sheets on the source 4-column × 5-row template, with a shared state-aware loader for idle, move, telegraph, attack and hurt.
- The source game's buoyant swimming model, water drag, current alignment and fixed 1/60-second simulation steps.
- Static authored geometry for Coral Coast — Dives 1, 2 and 3, including platforms, hazards, decorations, spawn points, pickups, derived checkpoints/badges and Level 3's coral-warden arena ID.
- **Dive 1:** four original reef walkers, six required coral devices, the bubble-vent seal, currents, optional seedshot shelf, seedshots, pickups, power-ups, hazard damage, lives, checkpoint recovery and an exit gated by the puzzle.
- **Dive 2:** four original reef flyers, the ordered blue/crosscurrent/hollow anemone sequence, the movable pearl shell with its two stops, the pressure plate, lantern unlock and the authored current field.
- **Dive 3:** the authored approach and Coral Warden arena, a triggered guardian encounter, the original Coral Warden 4 × 6 SVG sprite sheet, patrol movement, two-phase health, lobbed fireball attacks, seedshot damage and a defeat animation before the exit unlocks.

Character and enemy artwork is loaded from the original project SVG sprite sheets. The characters and the two active enemy types do not use procedural blob substitutes. If an SVG fails to rasterize, the renderer displays an explicit asset-load warning rather than drawing replacement artwork.

## What is not ported yet

This remains an early migration, not a feature-complete game. The remaining 18 campaign levels, the other 13 enemy types' movement and special attacks, the other six campaign guardians, all seven empowered Echo guardians, the Convergence finale, co-op, full character profile/palette customization, the complete puzzle/environment runtimes, campaign progression and unlock persistence, validated save/load, full menus/HUD, synthesized music and the other audio systems are still outstanding.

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
| Start Coral Coast — Dive 3 / Coral Warden | F3 |
| Quit | Esc |

### Dive 1 — The Living Reef

Awaken the outer coral bud first. Use E near the nearby coral devices to activate the six required devices. Shoot the optional seedshot bud after awakening the outer bud. Seedshots damage the reef walkers; it takes two hits to defeat one. You can also stomp a walker by swimming downward onto it. Swim to the right-hand exit after the six required coral devices are active.

### Dive 2 — Anemone Gardens

Activate the three anemones in order: blue basin, crosscurrent, then hollow. Near the pearl shell, press E twice to move it through its two stops and seat it on the pressure plate. Then light the garden lantern with E. Seedshots and stomps defeat the four reef flyers.

### Dive 3 — Coral Warden

Swim through the authored approach until the guardian arena is reached. The Coral Warden then enters the fight. Seedshots damage it; it has 32 health on Easy and 64 on Hard. At half health it enters its second phase and increases its fireball volley from two shots to three. Avoid the lobbed fireballs and body contact. The exit remains sealed until the original boss defeat animation has finished.

## Run tests

From this directory:

~~~powershell
py -m pytest
~~~

The tests cover pure simulation, level data, puzzle logic, the Coral Warden's health phases/attacks/defeat, and SVG sheet structure without opening a Pygame window. Actual SVG rasterization, desktop display and gameplay still need a real Pygame run.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous main() game loop and an await asyncio.sleep(0) yield inside each frame; both are implemented in orca_game/app.py.

From this directory:

~~~powershell
py -m pygbag .
~~~

Open the local address reported by Pygbag (normally http://localhost:8000). Pygbag requires every asset to live inside the game project; the four playable-character sheets, original enemy sheets and Coral Warden boss sheet are under pygame_port/assets/. The first browser run may need to download the WebAssembly runtime.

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
