# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Current migration slice

The main campaign contains **21 levels across seven regular worlds**. The source also defines seven Echo bonus stages and a final Convergence encounter. Echo 1–7 have playable Pygame runtime slices; the Primordial Convergence finale is now integrated as the eighth bonus-campaign stage. Bonus stages are separate from the 21-level regular campaign. The Pygame build currently supports the regular campaign levels 1–21. Levels 10–12 are Kelp Forest, 13–15 are Arctic Ice Shelf, 16–18 are Hadal Depths, and 19–21 are Nordic Realms. A world contains multiple levels; function-key shortcuts select levels, not worlds. Press **B**, **N**, **M**, **G**, **H**, **J** or **K** from the Pygame app to launch Echo 1–7 respectively. The Convergence finale (stage 8) is reached from the Echo stage selector once all seven Echoes are cleared.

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
| F19 | Nordic Realms — Dive 1 | Restore the shore, tide and sky runes; align the fjord gate and route its light to the prism |
| F20 | Nordic Realms — Dive 2 | Reconnect both World Tree roots, restore hidden runes and focus the mirror into the prism |
| F21 | Nordic Realms — Dive 3 (Ragnarok Sanctum) | Restore the fjord runes, draw the World Root into its cradle, align the sanctum wheel, awaken the aurora seal and defeat Frost Jötunn |

Level 18 has no authored `PUZZLE_LEVELS[18]` entry in the JavaScript catalogue; the Python port keeps its puzzle empty and implements pressure-depth exposure plus the authored Hadal Sovereign boss encounter. The three conditional safe-dome definitions remain unpowered because their referenced device states do not exist in source data. Level 19's optional Norn's Shade cache is playable in solo mode with **R** to record/stop and **T** to replay; its trace is transient and is not yet integrated with save/load or co-op ownership.

This remains an incremental port, not a feature-complete replacement.

### Feature status at a glance

Audited against the Python source in `orca_game/` (last review 2026-12-09). “Partial” means a playable level-specific slice exists but not the generalized JavaScript system.

| Area | Status |
|---|---|
| Campaign levels 1–21 (layouts, puzzles, enemies, pickups, exits) | Ported; end-to-end playthrough acceptance pending |
| Seven campaign guardians | Ported with five shared attack families; per-boss parity not accepted |
| 15 regular enemy types + sprite sheets | Ported; AI timing parity tuning pending |
| Echo 1–7 and Convergence finale | Ported as playable slices on the `orca_bonus` rule engines |
| Level 2 whistle/glowfish/creature/duet optional route | Ported |
| Level 7 acoustic-memory chamber and synthesized echo audio | Ported (transient) |
| Level 15 frost pocket and boss-station timing | Ported |
| Levels 14 / 16 object physics (floes, pressure core) | Partial: authored stops / bounded impulses |
| Magnetic cores, relics, resonant crystal | Partial: stop-based interaction |
| Level 18 powered domes | Blocked by missing source puzzle data |
| Norn's Shade (Level 19) | Solo only, transient |
| Title/realm/stage menus, profile, options, difficulty, touch controls | Ported |
| Local two-player co-op | Partial (shared lives/puzzles; some enemy/boss targeting is Player 1 only) |
| Progress save and mid-level resume (desktop JSON) | Ported; JS-save migration and browser storage missing |
| General sound effects, music, adaptive motifs | Not ported (only the Level 7 echo tones) |
| Tide Trials, online multiplayer, screen reader, input remapping | Not ported |
| Test suite / desktop / Pygbag runs | Not recorded as passing |

### Echo bonus runtime integration

- **Echo 1 — Tidal Chorus**, **Echo 2 — Echo Foundry** and **Echo 3 — Void Crown** are selectable with **B**, **N** and **M** respectively; Echo 4–7 use **G**, **H**, **J** and **K** (see *Echo bonus stages* below). They run on converted Pygame world layouts without changing the numbered campaign.
- Echo 1 supports its ordered chorus pearls, tidal vane, crown mirror, gravity anchor/pearl/cradle and seedshot-activated Coral Echo Prism. The authored pearl sequence and device prerequisites are enforced.
- Echo 2 supports both foundry weights and cradles, resonance bridge, gravity anchor, colossus drum, seal mirror and seedshot-activated prism. Its ordered prerequisites and powered currents are active.
- Echo 3 supports sonar-revealed hidden void signatures, their activation sequence, void-heart binding, gravity anchor, orbit shard/cradle and alternating VOID TIDE currents. Its empowered guardian vulnerability follows the authored timed exposure window.
- **Echo 4 — Thornheart**, **Echo 5 — Whiteout Prisms**, **Echo 6 — Pressure Cycle** and **Echo 7 — Ragnarok Seal** (**G**, **H**, **J**, **K**) run through the same adapter with their authored puzzles and guardian rule engines, covered by `tests/test_bonus_runtime.py`. They share the stop-based simplifications described below.
- The **Coral Warden — Crown of Tides**, **Echo Colossus** and **Void Emperor** encounters run through their original `orca_bonus` rule engines, including boss-specific attack cycles, vulnerability windows, player-shot resolution, enemy projectiles, phase scaling and HUD captions. Their original Echo guardian sprite sheets are used by the shared boss renderer; Echo Titan recall markers and Void Emperor decoys/veil are displayed.
- Each Echo stage can be completed by restoring its puzzle, defeating its empowered guardian and reaching the exit. The regular campaign remains available through its existing F1–F21 shortcuts.
- These are playable vertical slices, **not full source parity**: Echo 1's light route and gravity pearl, Echo 2's magnetic field/weight movement, and Echo 3's orbit well use focused stop-based interactions rather than generalized optical/magnetic rigid-body simulation. Echo 3 hidden signatures require sonar within the authored search radius.

**Bonus progression:** Echo 1–7 are directly selectable for development and replay. Completing all seven Echo encounters unlocks the Convergence finale. Echo guardian clears and Convergence completion are stored in the desktop progression save and survive relaunches. The Convergence puzzle uses the authored seven-fragment route, two staged light prisms, gravity shard/cradle and Primordial Convergence multi-phase guardian rules. The magnetic shard remains an authored stop-based interaction rather than continuous rigid-body simulation. Desktop/browser playthrough and full test-suite results still need to be recorded.

### Original artwork

- Orca, Raccoon, Octopus and Fox are rendered from the project's original classic SVG sprite sheets, using the authored animation rows. Press **1–4** to switch characters.
- All 15 regular enemy SVG sheets are packaged and the renderer selects idle, move, telegraph, attack and hurt rows.
- All seven main-campaign guardian sheets, seven empowered Echo sheets and the Primordial Convergence sheet are packaged. The currently playable guardians use their original sheets.
- Player and enemy rendering does **not** substitute a procedural blob when artwork fails. The sprite loader reports the missing/failed asset instead.

### Ported game systems

- Pygame CE runtime with a Pygbag-compatible asynchronous frame loop.
- Buoyant swimming, acceleration, water drag, current alignment and fixed 60 Hz simulation substeps.
- Solid/one-way platform collision, camera follow, world-edge clamping, hazards, collectibles, checkpoints, lives, power-ups and checkpoint recovery.
- Authored campaign geometry, decorations, enemy spawns, pickups and world themes for regular campaign levels 1–21 across seven worlds.
- All 15 regular enemy IDs have initial Python movement/attack implementations. Their timing, targeting and edge cases still need source-parity tuning.
- All seven regular campaign guardians are registered in the Pygame boss system: Coral Warden (level 3), Ruin Colossus (6), Abyss Emperor (9), Kelp Guardian (12), Ice Leviathan (15), Hadal Sovereign (18) and Frost Jötunn (21). The shared runtime currently uses five broad attack families; exact per-boss source behavior and full encounter parity have not been accepted.
- Echo 1–7 bonus stages are selectable separately from campaign levels. Each uses its authored puzzle data and empowered guardian rule engine, with Echo-specific boss telegraphs, vulnerability states and HUD cues. All seven can be replayed via development shortcuts; completing all seven during the current presentation session unlocks the Convergence finale in the stage selector.
- Original classic character art for Orca, Raccoon, Octopus and Fox; original SVG sheets for all 15 regular enemies and all seven campaign guardians are packaged. The seven empowered Echo guardian sheets are used by Echo 1–7, and the Primordial Convergence sheet is used by the integrated finale.
- Levels 1–3 include their authored core puzzle routes, combat, collectibles, power-ups, lives, hazards, checkpoints and exits. Level 2 also includes the optional whistle-resonance crystal, whistle-led glowfish school, creature-only plate/cache and whistle/pulse harmony duet with solo fallback.
- Level 4 includes three reflected lantern-beam routes, receivers, a magnetic relic/cradle and optional sentinel shield/deflector interactions; the exposed statue-eye beam damages the player.
- Level 5 includes reservoir and west-current sluices, magnetic polarity, a gated iron relic/cradle, east waterwheel sluice, archive weight/pressure cradle and current regions.
- Level 6 includes the sanctuary weight/pressure plate, attractor/repeller controls, magnetic core/cradles, observatory mirror/prism, pressure valves and current regions.
- Level 7 includes three sonar-revealed beacons, a resonant crystal relay and an optional acoustic-memory console. The optional chamber records material-specific echo returns per diver, replays timed expanding pulses and echo traces, and synthesizes sonar/return tones.
- Level 8 includes the Vent Labyrinth device route, conditional currents, sonar material returns and revealed echo-surface rendering.
- Level 9 includes the Rift Below anchor route, sonar-revealed hidden anchor, resonant-crystal relay, material-tagged echo surfaces and Abyss Emperor encounter.
- Level 10 includes the Tangled Forest seedling/fan/root sequence, kelp sprite follow–wait–assist task, growing/entangling kelp, root anchors and conditional currents.
- Level 11 includes ordered spore bells, crosswind fan, Mooncap Frond, spore sprite task, optional glowfish lure response, group current behavior and a hold/release anchor.
- Level 12 includes the Kelp Cathedral tide/light route, ordered spore pillars, seed-stone cradle, kelp sprite task, conditional currents, anchors and Kelp Guardian encounter.
- Level 13 includes the Frozen Labyrinth cyan/amber mirror route, hidden frost receiver and under-ice breathing-hole air/refill mechanic.
- Level 14 includes the ordered three-floe mooring route, crossing-current valves and optional refraction puzzle.
- Level 15 includes ordered aurora beacons, hidden archive receiver, two-colour prism route, the frost pocket (9 s exposure limit, 5 s recovery, periodic exposure damage, vault frost-relay thermal control with −30/−20 hysteresis) and the Ice Leviathan encounter, whose core station requires 500 ms of safe recovery and follows the source 3.2 s cooldown / 1.9 s vulnerability window.
- Level 16 includes the north-station valve, warning/pressure emitter, bounded pressure-reactive core and cradle, buoyant basin, deflector, hidden sponge receiver and conditional current corridors.
- Level 17 includes the hidden smoker receiver, ordered basalt baffles, pressure burst/core/cradle, SURGE/QUIET cycle, thermal exposure fields and conditional currents.
- Level 18 includes the Pressure Throne layout, pressure-depth exposure/damage cadence and Hadal Sovereign encounter. Its source data has no level-18 puzzle-device catalogue; the three conditional safe domes therefore have no powered activation path in this port.
- Level 19 includes ordered Rune Fjords runes, a deterministic authored gate-to-prism beam route, tide current, optional player gravity field, sonar material returns and a bounded solo Norn's Shade recording/replay/cache route.
- Level 20 includes both World Tree root/cradle routes, hidden ordered runes, polarity anchors, conditional currents, player gravity and the mirror/prism route.
- Level 21 includes the Ragnarok Sanctum rune route, World Root attraction/cradle, wheel/prism beam, hidden aurora receiver, Frost Jötunn encounter and optional player-indexed dawn/dusk duet cache with solo release fallback.

### Known simplifications and partial ports

- Several movable objects still advance between authored stop positions on interaction rather than using continuous rigid-body/magnetic simulation: Level 2 pearl shell, Level 4/5 relics and weight, Level 6 magnetic core, and Level 9 resonant crystal. Level 2's optional glowfish school is independently simulated along its authored route and whistle-follow behavior. Level 14 floes also use authored mooring stops rather than full buoyancy/drift physics.
- Level 16's pressure-reactive core uses bounded impulse/movement logic; full collision-aware fluid/rigid-body pressure simulation is not implemented.
- Level 18's three conditional domes remain unpowered because the source level has no corresponding puzzle-device states. This is a source-data limitation as well as a gameplay gap.
- Level 19's Norn shade trace is transient (not saved/loaded or shared with co-op). Its reflected beam is a deterministic authored route, not a general ray tracer.
- Level 21's optional sanctum cache supports the source dawn/dusk co-op duet: Player 1 must hold the dawn plate while Player 2 holds dusk; a solo release remains available as fallback.
- Level 7 acoustic-memory recording, material-return replay, synthesized audio and two-player pulse attribution are implemented; recording/playback remain transient.
- Targeted enemy/guardian parity fixes now match the JavaScript shooter muzzle offset, bubble-mine spawn RNG consumption and source-authored spawn heights for Undertow Eel, Bubble Mine and Frost Wisp, plus Kelp Guardian radial-volley angular jitter/minion-side randomness. Regression tests also exercise bubble-mine RNG consumption, the three affected spawn heights and phase-two attack counts/cadence for all seven campaign guardians. This is a first correction slice, not completion of the full 15-enemy and seven-guardian source-parity review.

## What is not ported or not yet accepted

The following are genuine feature gaps or acceptance tasks; implemented systems are intentionally not repeated here.

- **Level and campaign acceptance:** complete end-to-end playthroughs of Levels 1–21 and source-parity review across the full campaign.
- **Enemy and guardian parity:** tune and verify all 15 regular enemy AI implementations and all seven campaign guardian attack, phase and vulnerability behaviours against the JavaScript reference.
- **Advanced physics:** continuous rigid-body and magnetic-field behaviour for movable objects and drifting floes, plus collision-aware pressure-core physics. Several current object interactions use authored stop positions or bounded movement.
- **Level 18 gap:** the powered-dome route is blocked by missing source puzzle-device states; the port currently reflects that source-data limitation.
- **Optional memory and duet mechanics:** persistent/co-op Norn's Shade recordings for Level 19.
- **Broader environmental systems:** reusable, cross-level bioluminescence and light propagation, pressure/breath survival, and environmental simulation systems are not yet ported as generalized systems. Current support is limited to authored level-specific slices (for example, Level 13 breathing-hole air refill, Level 15 frost exposure/recovery, and the pressure/thermal mechanics in Levels 16–18); these do not provide a shared system that can be configured across source-game contexts. The Tide Trials mode/content is not integrated.
- **Co-op parity:** online multiplayer, touch input for Player 2, and complete Player 2 enemy/boss targeting and special-mechanic parity are not implemented.
- **Presentation and accessibility:** full character palette variants, deeper profile customization, character-specific victory effects, screen-reader narration, complete input remapping and device-specific touch-layout calibration.
- **Audio:** synthesized music, adaptive level motifs and the complete sound-effect system.
- **Save portability:** migration of the JavaScript save format, browser local-storage persistence and in-game manual import/export. Desktop JSON progression saves and partial mid-level resume snapshots are implemented; enemy/boss AI and transient runtime objects restart on resume.
- **Verification:** run and record the full pytest suite, end-to-end desktop playthroughs, actual desktop rendering/SVG rasterization, and Pygbag packaging/browser execution. These acceptance gates remain pending until verified.

The Python port remains a separate implementation; the JavaScript browser game is still the reference and has not been replaced. A pytest suite is present under `tests/`, but the current full suite, desktop playthroughs and Pygbag/browser runtime have not been recorded as passing. Treat those acceptance gates as pending until results are documented.

## Porting guide

See [PORTING_GUIDE.md](PORTING_GUIDE.md) for the detailed source-to-Python workflow, campaign terminology, architecture map, implementation rules, asset guidance, test requirements and pull-request checklist.

### Menus, profiles and accessibility

The Pygame app now opens on a title screen rather than dropping directly into a debug-selected level. Use **Enter** to browse the seven campaign realms, then choose one of the three stages in that realm. Press **Tab** on the realm/stage screens to switch between the numbered campaign and the Echo bonus campaign. The Echo stage selector includes a Convergence finale slot that unlocks after all seven Echo guardians are defeated in the current session. The existing F1–F21 and B/N/M/G/H/J/K shortcuts remain available as development shortcuts during play.

The character/profile screen lets you select Orca, Raccoon, Octopus or Fox and enter a profile display name. The options screen includes high-contrast UI, larger text, reduced background motion, on-screen touch controls, extra sonar guidance and optional local co-op, plus Easy/Hard difficulty selection for the next stage. Press **P** or **Esc** during play to pause; **O** opens options and returns to the previous game/pause state. Recovery and victory screens provide continue/restart/menu and next-stage flows.

Touch controls can be enabled in Options. They provide left/right/up/down movement, sonar, shoot and interact buttons; touch and mouse pointer input share the same virtual-button mapping. The keyboard remains available at all times. High contrast and large text affect the in-game HUD as well as menus, while reduced motion suppresses the animated bubble layer.

Profile name, selected character, difficulty and supported accessibility/co-op options are persisted in the desktop progression save. Migration from the JavaScript save format is not implemented. A screen-reader narration layer, full input remapping and device-specific touch-layout customization are not included yet.

### Local co-op

Enable **Local co-op (two players)** in Options before starting a stage. Both divers share one screen, the objective/puzzle state, projectiles, score, collectibles and life pool. Both players must reach the exit to complete the stage together. The camera follows the midpoint between them; this is same-device keyboard co-op, not online multiplayer.

| Player | Movement | Shoot | Interact | Sonar |
|---|---|---|---|---|
| Player 1 | W/A/S/D | F or X | E | Q |
| Player 2 | Arrow keys | Right Ctrl | Right Shift | Right Alt |

Player 2 uses a separate character sprite and independent movement, shooting cooldown and interaction/sonar inputs. In Level 2, Player 2 can also whistle with **1** and emit a harmony pulse with **2** for the optional duet cache. Hazards affect either diver and draw from the shared lives. Collectibles can be gathered by either player. Some legacy enemy and environmental systems still primarily target Player 1; full co-op parity for all enemy targeting, boss targeting, special level mechanics, touch-player-two input and Norn's Shade is not complete.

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
| Swim left / right (Player 1) | A / D |
| Swim up / down (Player 1) | W / S or Space |
| Player 2 movement (when co-op enabled) | Arrow keys |
| Player 2 shoot / interact / sonar | Right Ctrl / Right Shift / Right Alt |
| Player 2 whistle / harmony pulse (Level 2) | 1 / 2 |
| Interact with puzzle devices | E |
| Pulse sonar / expose guardian weak point | Q |
| Fire seedshots | F or X |
| Record / stop Norn's Shade (Level 19) | R |
| Replay Norn's Shade (Level 19) | T |
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Pause / resume | P or Esc |
| Open options during play | O |
| Select Echo 1–7 | B / N / M / G / H / J / K |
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
| Hadal Depths — Level 18: Pressure Throne | F18 (where supported) |
| Nordic Realms — Level 19: Rune Fjords | F19 (where supported) |
| Nordic Realms — Level 20: Roots of Yggdrasil | F20 (where supported) |
| Nordic Realms — Level 21: Ragnarok Sanctum | F21 (where supported) |
| Quit (window close) | Close the window |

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

Restore the low, vault and crown aurora beacons in order. Align the prism wheel to orientation 2, use sonar near the final chamber to reveal the hidden archive receiver, then activate it after both cyan and amber prisms light. Once the vault is restored, use sonar near the Ice Leviathan core station to expose its heart before firing. Stay out of the frost pocket once its exposure meter fills; activate the vault frost relay for thermal control, and recover in safe water for 500 ms before the core station will expose the Ice Leviathan's heart.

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

To open the optional sanctum duet cache, Player 1 must remain on the dawn rune at **(3750, 330)** while Player 2 simultaneously holds the dusk rune at **(4000, 330)**. The two roles are player-indexed, not interchangeable; leaving either plate breaks the harmony. A nearby solo release switch remains as an accessibility/fallback route.

### Echo bonus stages

The seven Echo stages are separate bonus encounters. Use **B**, **N**, **M**, **G**, **H**, **J** or **K** to enter Echo 1–7 directly.

- **Echo 1 — Tidal Chorus:** restore the three pearls in order, aim the tidal vane and crown mirror, charge the coral prism, then set the gravity anchor and seat its pearl.
- **Echo 2 — Echo Foundry:** seat both foundry weights, open the resonance bridge, strike the drum, align the seal mirror and charge the prism.
- **Echo 3 — Void Crown:** use sonar to reveal and activate the three void signatures, then restore the heart anchor. The Void Emperor's veil opens only during its timed tide window.
- **Echo 4 — Thornheart Circuit:** awaken the three thorn blooms in order, aim the fan, carry the seed to its cradle, set the gravity anchor and wake the seal. During the guardian fight, destroy its regrowing seedpods before they bloom and heal it.
- **Echo 5 — Whiteout Prisms:** align each ice mirror and charge the three prisms in sequence, reveal the hidden shard with sonar, seat the ice relic and align the aurora crown. The Whiteout Leviathan rotates a mirror ward; attack from its flank.
- **Echo 6 — Pressure Cycle:** open both pressure valves, ride the timed surge to seat the core, tune the gravity anchor, set the relief wheel and release the seal. The Pressure Sovereign's armour opens after its dash-and-mine sequence.
- **Echo 7 — Ragnarok Seal:** restore the three runes in order (sonar reveals the final rune), open the root current, seat the root anchor, align the mirror, charge the prism and reveal the aurora seal. The empowered Jötunn shows a rune sequence; strike the runes in order to expose its heart.

The Pygame implementation uses authored stop positions for movable objects and simplified current/light routing; it does not yet reproduce every continuous magnetic, optical or environmental simulation from the JavaScript reference.

### Progress saves

Campaign completion, best score/completion counts, profile name, selected character, difficulty, accessibility/co-op options, completed Echo guardians and the Convergence completion flag are automatically saved to a versioned JSON file. The desktop save path is `%APPDATA%\\orca-adventure\\progress.json` on Windows, `~/Library/Application Support/orca-adventure/progress.json` on macOS, or `$XDG_DATA_HOME/orca-adventure/progress.json` (default `~/.local/share/orca-adventure/progress.json`) on Linux. Set `ORCA_ADVENTURE_SAVE` to override the path.

The loader validates the complete document before applying it, migrates the initial unversioned Pygame document shape, rejects unknown versions and malformed values, and writes through a temporary file followed by atomic replacement. An invalid existing file is left untouched rather than silently overwritten. A separate atomic `resume.json` snapshot is also written during an active run. Press **R** on the title screen after relaunch to resume the last campaign or Echo stage. It restores player/co-op partner motion and power-ups, lives, score, collectibles, checkpoint, projectiles, and puzzle fields that can be represented safely as JSON primitives. Writes are throttled to about once per second and use atomic replacement. Enemy and boss AI state, transient Norn's Shade recordings, and puzzle fields containing live runtime objects are restarted rather than reconstructed; this is a practical mid-level resume, not a byte-for-byte simulation snapshot. Browser local-storage persistence and manual in-game import/export are not implemented yet.
## Run tests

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
