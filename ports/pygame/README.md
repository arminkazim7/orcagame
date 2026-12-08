# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The campaign contains **8 worlds**. The Python build currently supports **playable levels 1–21 across the seven named regular worlds**. Level 10 is Kelp Forest — Dive 1 (Tangled Forest), Level 11 is Kelp Forest — Dive 2 (Spore Gardens), and Level 12 is Kelp Forest — Dive 3 (Kelp Cathedral), Level 13 is Arctic Ice Shelf — Dive 1 (Frozen Labyrinth), and Level 14 is Arctic Ice Shelf — Dive 2 (Drifting Ice Fields), Level 15 is Arctic Ice Shelf — Dive 3 (Aurora Vault), Levels 16–18 are Hadal Depths — Dives 1–3, Level 19 begins Nordic Realms — Dive 1 (Rune Fjords), and Level 20 continues Nordic Realms — Dive 2 (Roots of Yggdrasil), and Level 21 completes Nordic Realms — Dive 3 (Ragnarok Sanctum). A world contains multiple levels; function-key shortcuts select levels, not worlds.

| Shortcut | World — Level | Main objective |
|---|---|---|
| F1 | Coral Coast — Dive 1 | Awaken the reef devices and open the reef gate |
| F2 | Coral Coast — Dive 2 | Activate the anemones, move the pearl shell and light the garden lantern |
| F3 | Coral Coast — Dive 3 | Restore the four reef hearts and defeat Coral Warden |
| F4 | Sunken Ruins — Dive 1 | Seat the iron relic and align three mirror/receiver paths |
| F5 | Sunken Ruins — Dive 2 | Open the sluices, route currents and power the archive lift |
| F6 | Sunken Ruins — Dive 3 | Move the magnetic core between cradles, focus the prism and defeat Ruin Colossus |
| F7 | Deep Sea Trench — Echo Caverns | Reveal and activate three echo beacons; the acoustic memory chamber is an optional secret |
| F8 | Deep Sea Trench — Dive 2 (Vent Labyrinth) | Rotate the basalt baffles and final deflector, activate the crystal regulator, and use sonar to inspect echo materials |
| F9 | Deep Sea Trench — Dive 3 (Rift Below) | Reveal the hidden anchor, move the resonant crystal to activate its relay, stabilize all anchors and defeat the Abyss Emperor |
| F10 | Kelp Forest — Dive 1 (Tangled Forest) | Wake the seedling bud, align the kelp fan, activate the side-root switch, then command the kelp sprite to open the heart root gate |
| F11 | Kelp Forest — Dive 2 (Spore Gardens) | Ring the three spore bells in order, align the crosswind fan, fold the mooncap frond and wake the central bloom with the spore sprite |
| F12 | Kelp Forest — Dive 3 (Kelp Cathedral) | Align the tide beam, restore three root pillars in order, seat the seed stone and defeat Kelp Guardian |
| F13 | Arctic Ice Shelf — Dive 1 (Frozen Labyrinth) | Route cyan and amber light to the frost receiver and surface at breathing holes |
| F14 | Arctic Ice Shelf — Dive 2 (Drifting Ice Fields) | Moor three floes and open their crossing currents |
| F15 | Arctic Ice Shelf — Dive 3 (Aurora Vault) | Restore the aurora beacons, prism route and Ice Leviathan encounter |
| F16 | Hadal Depths — Dive 1 | Equalize the north station, wake the sponge receiver and open transit |
| F17 | Hadal Depths — Dive 2 | Cross the midnight rift, sponge garden and vent chasm to the abyss gate |
| F18 | Hadal Depths — Dive 3 | Navigate crush-depth exposure and defeat the Hadal Sovereign at the Pressure Throne |
| F19 | Nordic Realms — Dive 1 | Restore the shore, tide and sky runes; align the fjord gate and route its light to the prism |\n| F20 | Nordic Realms — Dive 2 | Reconnect both World Tree roots, restore hidden runes and focus the mirror into the prism |\n| F21 | Nordic Realms — Dive 3 (Ragnarok Sanctum) | Restore the three fjord runes, draw the World Root into its cradle, align the sanctum wheel, awaken the aurora seal and defeat Frost Jötunn |

Level 18 has no authored `PUZZLE_LEVELS[18]` entry in the JavaScript catalogue; the Python port keeps its puzzle empty and ports the pressure-depth survival domes plus the authored Hadal Sovereign boss encounter. The three conditional domes remain unpowered until their referenced device states exist in source data. Level 19's optional Norn's Shade cache is playable in solo mode with **R** to record/stop and **T** to replay; its trace is transient and is not yet integrated with save/load or co-op ownership.

This remains an incremental port, not a feature-complete replacement.

### Original artwork

- Orca, Raccoon, Octopus and Fox are rendered from the project's original classic SVG sprite sheets, using the authored animation rows. Press **1–4** to switch characters.
- All 15 regular enemy SVG sheets are packaged and the renderer selects idle, move, telegraph, attack and hurt rows.
- All seven main-campaign guardian sheets, seven empowered Echo sheets and the Primordial Convergence sheet are packaged. The currently playable guardians use their original sheets.
- Player and enemy rendering does **not** substitute a procedural blob when artwork fails. The sprite loader reports the missing/failed asset instead.

### Ported game systems

- Pygame CE runtime with a Pygbag-compatible asynchronous frame loop.
- The source game's buoyant swimming movement, acceleration, water drag, flow alignment and fixed 60 Hz simulation substeps.
- Solid and one-way platform collision, camera follow and level-boundary clamping.
- Original authored geometry, hazards, decorations, enemy spawn positions, pickups, checkpoints and world themes for campaign levels 1–21.
- Fifteen enemy types have initial Python movement/attack implementations. Source-parity tuning still needs verification.
- Coral Warden, Ruin Colossus and Abyss Emperor have playable encounters, source health/attack definitions, phase handling, defeat animations and original guardian art. Their sonar weakness windows are 2.2, 1.8 and 1.5 seconds respectively.
- Level 4 includes three required reflected lantern beams, receivers, a magnetic relic/cradle and optional sentinel shield/deflector interactions. The exposed statue-eye beam damages the player.
- Level 5 includes reservoir and west-current sluices, three-state magnetic polarity, a gated iron relic/cradle, east waterwheel sluice, a two-step archive weight/pressure cradle and four current regions.
- Level 6 includes the sanctuary weight/pressure plate, attractor and repeller controls, a magnetic core with west/east cradle stops, the observatory mirror/prism path, two pressure valves and two current regions.
- Level 7 adds the authored Echo Caverns layout, three sonar-revealed beacons, a resonant crystal relay, and an optional acoustic-memory console. Q records up to four sonar origins inside the chamber; E at the console replays them, and sufficiently separated stone/hollow returns reveal a temporary optional cache.
- Level 8 adds the authored Deep Sea Trench layout, four-device Vent Labyrinth objective, three conditional currents, Q-triggered sonar material returns and revealed surface rendering. Press F8 to play.
- Level 9 adds the authored Rift Below layout, three-anchor objective, sonar-revealed hidden anchor, resonant-crystal relay, material-tagged echo surfaces and Abyss Emperor encounter. Press F9 to play.
- Level 10 adds the Tangled Forest objective: wake the seedling bud, rotate the kelp fan to orientation 1, activate the side-root switch, and command the kelp sprite through follow → wait → assist to open the heart root gate. Growing kelp can entangle the player; root anchors hold while E is pressed and launch on release. Press F10 to play.
- Level 11 adds Spore Gardens: ring the amber, teal and violet bells in order, align the crosswind fan, fold back the Mooncap Frond, then command the spore sprite to assist the central bloom. The optional garden lure attracts the glowfish school along its authored route; the crosswind moves the school and sprite as a weighted group. A hold/release anchor provides a launch through the current. Press F11 to play.
- Level 16 adds the Hadal north-station valve, warning-and-repeat pressure emitter, bounded pressure-reactive core and linked cradle, rising buoyant basin, orientation-gated deflector, sonar-revealed sponge receiver and three conditional current corridors. Press F16 to play.
- Level 17 adds the Black Smoker Fields sequence: sonar-revealed receiver, ordered west/east basalt baffles, one-shot pressure burst and moving core/cradle; its 4.2-second SURGE/QUIET phase, thermal relay/exposure fields and three conditional currents. Press F17 to play.
- Level 19 adds Rune Fjords: ordered shore/tide/sky runes, a reflected fjord-gate beam and prism receiver, the tide current, optional player gravity well, and four sonar material returns. The optional Norn's Shade cache uses an 8-second / 160-sample / 24-interaction-bounded solo trace; a replayed shade can activate only the allowlisted memory sigil and hold the shade-only plate while the live player opens the cache. Press F19 to play.
- Level 1–3 also include their current puzzle, combat, collectible, power-up, life, hazard and checkpoint mechanics.

### Known simplifications

The Level 2 pearl shell, Level 4/5 iron relics and archive weight, Level 6 magnetic core, and Level 9 resonant crystal currently advance between authored stop positions when the player presses **E**. The puzzle prerequisites and state changes are implemented, but continuous object physics under magnetic fields/current forces are not yet ported.

Level 6's badge is placed on its broad solid floor because the source Level 6 layout has no one-way platform from which the shared badge-placement rule can derive a position. This keeps the required campaign reward reachable.

## What is not ported yet

- Complete Level 10–19 end-to-end acceptance and source-parity review, then continue with levels 20–21.
- Exact source-parity/tuning review of the 15 regular enemy movement and attack implementations.
- The other five campaign guardian world integrations.
- Seven empowered Echo boss rule engines and their encounters.
- The Primordial Convergence finale.
- Optional routes in Level 2, full continuous magnetic/pushable-object physics, complete pressure/bioluminescence/breath-survival systems, advanced companion systems, Norn shade save/load and co-op ownership, and Tide Trials. Level 19's player gravity field and solo shade cache are partial ports; its reflected beam is currently a deterministic authored path rather than a general-purpose ray tracer.
- Local two-player co-op.
- Complete score/progression/unlock manager and campaign completion persistence.
- Validated save/load and migration of the existing save format.
- Full menus, character selection screen, world atlas, profile, recovery/victory screens, touch controls and accessibility.
- Non-classic character palette variants and complete synthesized music/adaptive audio.

The new Python runtime and its tests have **not** yet been run in a real local Pygame installation. The game remains a migration branch and has not replaced the JavaScript release.

## Porting guide

See [PORTING_GUIDE.md](PORTING_GUIDE.md) for the detailed source-to-Python workflow, campaign terminology, architecture map, implementation rules, asset guidance, test requirements and pull-request checklist.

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
| Pulse sonar / expose guardian weak point | Q |
| Fire seedshots | F or X |
| Record / stop Norn's Shade (Level 19) | R |
| Replay Norn's Shade (Level 19) | T |
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Coral Coast — Level 1 | F1 |
| Coral Coast — Level 2 | F2 |
| Coral Coast — Level 3 | F3 |
| Sunken Ruins — Level 4 | F4 |
| Sunken Ruins — Level 5 | F5 |
| Sunken Ruins — Level 6 | F6 |
| Deep Sea Trench — Level 7: Echo Caverns | F7 |
| Deep Sea Trench — Level 8: Vent Labyrinth | F8 |
| Deep Sea Trench — Level 9: Rift Below | F9 |
| Kelp Forest — Level 10: Tangled Forest | F10 |
| Kelp Forest — Level 11: Spore Gardens | F11 |
| Kelp Forest — Level 12: Kelp Cathedral | F12 |
| Arctic Ice Shelf — Level 13: Frozen Labyrinth | F13 |
| Arctic Ice Shelf — Level 14: Drifting Ice Fields | F14 |
| Arctic Ice Shelf — Level 15: Aurora Vault | F15 |
| Hadal Depths — Level 16: Pressure Stations | F16 (where supported) |
| Hadal Depths — Level 17: Black Smoker Fields | F17 (where supported) |
| Nordic Realms — Level 19: Rune Fjords | F19 (where supported) |
| Quit | Esc |

### Level 4 — Forgotten Entrance

Switch on the forecourt magnetic coil, then guide the iron relic to its cradle. Rotate the forecourt, gallery and court mirrors to route each lantern beam into its matching prism. The statue-eye beam is harmful while the sentinel shield blocks it; E moves the shield away. The optional sentinel deflector can also be aligned to its sensor.

### Level 5 — Flooded Archives

Open the reservoir sluice, then the west current valve. Set the archive magnetic polarity to repel (two E presses). Guide the iron relic to its magnetic cradle. This unlocks the east waterwheel sluice. Finally, press E twice near the stone weight to move it through the two stops into the archive pressure cradle.

### Level 6 — Colossus Sanctuary

Set the western coil to attract, then move the magnetic core into the western cradle. Set the eastern coil to repel (two E presses) and move the core into the eastern cradle. Rotate the observatory mirror twice to focus the lantern onto the Colossus prism. Open both pressure valves. When all eleven required states are complete, enter the guardian arena. Pulse **Q** to expose Ruin Colossus's rune core for 1.8 seconds, then fire seedshots while it is exposed.

### Level 10 — Tangled Forest

Wake the seedling bud, rotate the kelp fan to orientation 1, activate the side-root switch, then swim near the kelp sprite and press **E** twice to command it from follow to wait to assist. Keep pace with it as it travels to the heart root gate. Growing kelp can slow and entangle you. Hold **E** at either root anchor and release to launch along its current.

### Level 14 — Drifting Ice Fields

Push each floe into its mooring, then open its crossing-current valve. The sequence is west → middle → east; each crossing unlocks the next floe. The optional refraction mirror is not required for the exit. In this Python slice the floes move between authored stops; continuous buoyancy, angular drift and water-volume physics are not yet reproduced.

### Level 15 — Aurora Vault

Restore the low, vault and crown aurora beacons in order. Align the prism wheel to orientation 2, use sonar near the final chamber to reveal the hidden archive receiver, then activate it after both cyan and amber prisms light. Once the vault is restored, use sonar near the Ice Leviathan core station to expose its heart before firing. The frost pocket currently tracks exposure and recovery but does not yet reproduce the source thermal-control damage/relay model or boss-station safe-state timing.

### Level 16 — Hadal Depths

Open the north station valve and clear its warning cone. The directional burst propels the pressure-reactive core; swim into it from the left to help guide it into the north cradle. Turn the north deflector to orientation 2, use **Q** near the sponge gallery to reveal its hidden receiver, then activate it. Open the lower transit lock and set the relief wheel to orientation 1. The three resulting current corridors are shown as they become active. The Python port now schedules the authored warning, applies a directional pressure impulse to the player/core, advances the core within its bounds and models the rising basin's buoyancy/drag. Full collision-aware rigid-body pressure physics is still out of scope. 
### Level 17 — Black Smoker Fields

Use sonar near the start to reveal the hidden smoker receiver. Align the western basalt baffle to orientation 2, open the smoker burst valve, and let its warning resolve into a directional pressure pulse that propels the basalt core into its cradle. Align the eastern baffle to orientation 3 and stabilize the smoker regulator. The smoker plume cycles through SURGE/QUIET; its hot plume and the valve's cooling lane track thermal exposure and recovery. The three current corridors follow the baffles and pulse phase.

### Level 19 — Rune Fjords

Restore the shore rune first, then the tide rune. Use sonar to reveal the sky rune after the tide rune is active. Align the fjord gate to orientation 1 so its reflected lantern beam reaches the fjord prism. The tide rune opens the central current; the optional gravity anchor can attract (one E press) or repel (two E presses) the swimmer while the tide route is active. Sonar also reveals four optional material returns: sharp stone, faceted crystal, muffled soft material and damped basalt.

The optional Norn's Shade cache is separate from the required rune route. After restoring the shore rune, use **Q** near the hidden Norn memory sigil to reveal it. Press **R** to start recording, swim to the sigil and interact with it during the trace, then swim to the memory plate and press **R** again to stop. Press **T** to replay. The shade replays the recorded sigil interaction and remains on the plate; while it holds the plate, the live player can cross the cache gate, activate the switch and open the hidden cache. Shade recordings are transient in this Pygame port and are not saved or shared in co-op.

### Level 20 — Roots of Yggdrasil

Reconnect the western root weight with its cradle, then open the World Tree current. Use **Q** to reveal the two hidden root runes and activate them in order. Tune the western gravity anchor to attract (one **E** press) and the eastern repel anchor to repel (two **E** presses). Restore the eastern root weight to its cradle, then rotate the World Tree mirror twice to orientation 2 so the lantern beam reaches the root prism. The current corridors and western player gravity field are conditional on the current valve. The western attractor and eastern repeller move their linked root weights continuously into the authored cradles; the swimmer is also affected by the western polarity field.


### Level 21 — Ragnarok Sanctum

Activate the first and second fjord runes in order, then use **Q** near the third rune to reveal it before interacting. Restore all three runes, set the sanctum gravity anchor to **attract (+)** and open the World Root current. The root is pulled continuously into its cradle. Once it is seated, rotate the Ragnarok wheel twice to orientation 2; its beam lights the sanctum prism. Use **Q** near the hidden aurora receiver to reveal it, then interact to awaken the aurora seal. Enter the final arena and use **Q** near the Frost Jötunn rune station to expose its heart for a short attack window. The station has a recharge period between exposures.

The optional solo sanctum release opens the local cache. The Pygame port currently models this solo interaction; the source game's two-player dawn/dusk duet is not available until local co-op is ported.
\n## Run tests

From this directory:

~~~powershell
py -m pytest
~~~

The tests cover simulation, authored geometry, puzzle logic, encounter rules and sprite-sheet structure. The committed suite includes headless SDL tests that rasterize selected original SVG sprite sheets. Actual desktop display, complete level playtesting and browser acceptance are separate verification steps.

## Build and run in a browser

Pygbag packages pygame-ce games for modern browsers using WebAssembly. Its instructions require an asynchronous `main()` game loop and an `await asyncio.sleep(0)` yield inside each frame; both are implemented in `orca_game/app.py`.

From this directory:

~~~powershell
py -m pygbag .
~~~

Open the local address reported by Pygbag (normally `http://localhost:8000`). All source sprite sheets used by this Python port are stored under `ports/pygame/assets/`; no remote runtime asset requests are used. The first browser run may need to download the WebAssembly runtime.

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
