# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The Python build now has **five playable campaign stages** across the first two worlds. It remains an incremental port, not a feature-complete replacement.

- **Actual character art:** Orca, Raccoon, Octopus and Fox use their original classic SVG sprite sheets and animation rows. Press **1–4** to switch characters. The player renderer does not draw a procedural blob as a substitute.
- **Regular enemies:** all 15 original enemy SVG sheets are packaged. The shared renderer selects their idle, move, telegraph, attack and hurt rows. Initial movement/attack implementations are present for all 15 types, but still need full source-parity verification.
- **Boss art:** all seven original main-campaign guardian sheets, all seven empowered Echo guardian sheets and the Primordial Convergence sheet are packaged. The common loader uses their original six animation rows. The other six campaign guardians have combat definitions/patterns, but only Coral Warden is currently attached to a playable campaign stage; Echo rules and the Convergence combat remain outstanding.
- **Core engine:** Pygame CE runtime, Pygbag-compatible async game loop, source buoyant swimming physics, water drag, current alignment, solid/one-way collision, 60 Hz simulation substeps and camera follow.
- **Dive 1 — The Living Reef:** four reef walkers, six required coral devices, bubble-vent seal, currents, optional seedshot shelf, seedshots, power-ups, hazards, lives, checkpoint recovery and puzzle-gated exit.
- **Dive 2 — Anemone Gardens:** four reef flyers, the required anemone sequence, two-stop pearl-shell route, pressure plate, lantern unlock and current field. The shell movement is currently a simplified two-step E interaction rather than full physical pushable-object simulation.
- **Dive 3 — Heart of the Reef:** four required hearts, sonar reveal of the hidden echo shell, current field and the Coral Warden arena. After restoring all four hearts, pulse **Q** to expose the guardian's core for 2.2 seconds. Seedshots cannot damage the guardian while it is shielded. Defeating Coral Warden unlocks the exit after its defeat animation.
- **Dive 4 — Forgotten Entrance:** restore the forecourt iron relic to its magnetic cradle, align three statue mirrors so their lantern beams reach the receivers, and optionally move the sentinel shield and aim its deflector. The exposed statue-eye beam damages the player.
- **Dive 5 — Flooded Archives:** open the reservoir and west-current sluices, set the magnetic polarity to repel, guide the iron relic to its cradle, open the east waterwheel sluice, then move the archive weight through its two stops into the pressure cradle.

The Level 4 and Level 5 relic/weight interactions currently advance objects between authored positions on E presses. The source magnetic fields/current forces are represented as gates and player current zones, not yet as continuous physical forces on the objects.

All character, enemy and main-guardian art is loaded from the original project SVG sprite sheets. If a sheet fails to rasterize, the renderer displays an explicit asset-load warning rather than drawing a generic replacement.

## What is not ported yet

The remaining 16 campaign levels (6–21), the other six campaign guardian stage integrations, all seven Echo guardian rule sets, the Convergence finale, the full optional routes in Level 2, advanced environmental/puzzle systems, local co-op, full progression/unlocks, validated save/load, full menus, palette customization and audio are still outstanding.

The enemy AI and boss attack implementations have not yet been run through the committed pytest suite or compared in real gameplay against the JavaScript game. Treat them as implemented migration work that is awaiting verification, not as release-accepted behaviour.

## Requirements

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install from this directory:

~~~powershell
py -m pip install -e ".[test,web]"
~~~

Node.js and npm are not required for the Python test suite.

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
| Interact with puzzle devices | E |
| Pulse sonar / expose Coral Warden core | Q |
| Fire seedshots | F or X |
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Start Coral Coast — Dive 1 | F1 |
| Start Coral Coast — Dive 2 | F2 |
| Start Coral Coast — Dive 3 | F3 |
| Start Sunken Ruins — Dive 1 | F4 |
| Start Sunken Ruins — Dive 2 | F5 |
| Quit | Esc |

### Dive 1 — The Living Reef

Awaken the outer coral bud first. Use E near the nearby coral devices to activate the six required devices. Shoot the optional seedshot bud after awakening the outer bud. Seedshots damage the reef walkers; it takes two hits to defeat one. You can also stomp a walker by swimming downward onto it. Swim to the right-hand exit after the six required coral devices are active.

### Dive 2 — Anemone Gardens

Activate the three anemones in order: blue basin, crosscurrent, then hollow. Near the pearl shell, press E twice to move it through its two stops and seat it on the pressure plate. Then light the garden lantern with E. Seedshots and stomps defeat the four reef flyers.

### Dive 3 — Heart of the Reef

Restore the Tide Heart and Glow Heart. Pulse Q to find the hidden echo shell, restore it, then restore the Root Heart. When all four hearts are active, enter the guardian arena. Coral Warden is shielded until a sonar pulse exposes its core; fire seedshots during the 2.2-second exposure window. The exit remains locked until the guardian's defeat animation has finished.

### Dive 4 — Forgotten Entrance

Use E to switch on the forecourt magnetic coil, then guide the iron relic to its cradle. Rotate the forecourt, gallery and court mirrors to route each lantern beam into its matching prism. The statue-eye beam is harmful while the sentinel shield blocks it; E moves the shield away. The optional sentinel deflector can also be aligned to its sensor.

### Dive 5 — Flooded Archives

Open the reservoir sluice, then the west current valve. Set the archive magnetic polarity to **repel** (two E presses). Guide the iron relic to its magnetic cradle. This unlocks the east waterwheel sluice. Finally, press E twice near the stone weight to move it through the two stops into the archive pressure cradle. Complete all eight required states and swim to the exit.

## Run tests

From this directory:

~~~powershell
py -m pytest
~~~

The tests cover pure simulation, authored geometry, puzzle logic, encounters and asset-sheet structure. The committed suite includes headless SDL tests that rasterize selected original SVG sprite sheets. Actual desktop display, full stage playtesting and browser acceptance remain separate verification steps.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous `main()` game loop and an `await asyncio.sleep(0)` yield inside each frame; both are implemented in `orca_game/app.py`.

From this directory:

~~~powershell
py -m pygbag .
~~~

Open the local address reported by Pygbag (normally `http://localhost:8000`). All source sprite sheets used by this Python port are stored under `pygame_port/assets/`; no remote runtime asset requests are used. The first browser run may need to download the WebAssembly runtime.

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
