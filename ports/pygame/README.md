# Orca Adventure — Python/Pygame migration

This is a separate Python implementation of Orca Adventure. The original JavaScript browser game remains intact and is still the reference implementation.

## Status

An incremental port, not a feature-complete replacement: the JavaScript game remains the reference. **Worlds 1–7** contain the 21 regular campaign levels (function keys select levels, not worlds). **World 8 — Bonus stages** contains the seven Echo encounters and The Convergence finale; these are separate from the 21 regular levels.

### Ported

Audited against the Python source in `orca_game/` (last review 2026-12-09). Anything only partly ported is listed in the second table instead.

| Area | What works |
|---|---|
| Runtime | Pygame CE, Pygbag-compatible async loop, fixed 60 Hz steps |
| Core gameplay | Swimming, drag, currents, solid/one-way platforms, camera, hazards, pickups, power-ups, checkpoints, lives |
| Environmental systems | Shared bounded light-propagation tracer (reflection, prism branching, receiver activation and platform occlusion); authored bioluminescent local emitters; reusable per-diver breath budgets and pressure-depth exposure/safe-dome simulation. Bioluminescent emitters appear in Trench decoration; ray tracing is used by Echo/Fjord routes, breath by Arctic survival and pressure by Hadal survival. Authored coverage remains level-scoped. |
| Art | 4 characters (keys 1–4), 15 enemy sheets, 7 guardian + 7 Echo + Convergence sheets; no procedural fallback |
| Regular-enemy encounters | All 15 source-authored types; section-scaled spawns, species movement/attacks and projectile patterns, Easy/Hard tuning, nearest-diver co-op targeting, call nudges and pressure knockback/stuns; regression-covered |
| Campaign guardians | All seven source-authored definitions and per-guardian attack configurations; phase-two cadence/volley scaling, bounded patrol/dash/teleport, summon RNG, puzzle-gated vulnerability and timed defeat; nearest-diver targeting and authored projectile damage against either co-op diver; regression-covered |
| Levels 1–3 (Coral Coast) | Layouts, puzzles, Coral Warden, Level 2 whistle/glowfish/creature/duet route |
| Level 4 (Sunken Ruins) | Mirror beams, receivers, statue-eye beam damage |
| Levels 7–9 (Deep Sea Trench) | Echo Caverns beacons and optional acoustic-memory chamber, Vent Labyrinth, Rift Below anchor/crystal route and Abyss Emperor |
| Level 7 acoustic memory | Four-pulse co-op recording buffer, ordered replay, live/replayed sonar traces, optional cache reveal/open flow, and validated mid-level snapshots for recordings, playback timing/waves, traces and reveal countdown; malformed surface IDs and future replay timestamps are rejected, and pending sonar audio events are bounded to 64 |
| Levels 10–12 (Kelp Forest) | Kelp sprite companion, growing kelp, root anchors, tide/light route, Kelp Guardian |
| Levels 13 and 15 (Arctic) | Frozen Labyrinth per-diver breath survival and breathing holes, aurora prisms, frost pocket thermal control, Ice Leviathan station timing |
| Level 14 (Arctic Ice Shelf) | Three continuous buoyant floes, current-powered drift, diver impulses, moorings and rotation-aware one-way platform collision with rider carry |
| Level 16 (Hadal Depths) | Rotating pressure core coupled to a bounded shallow-water surface, pressure bursts, basin-wall contact and co-op diver interaction |
| Level 17 (Hadal Depths) | Smoker receiver, basalt baffles, SURGE/QUIET cycle, thermal exposure |
| Level 18 (Hadal Depths) | Pressure Throne layout, reusable pressure-depth exposure and conditional safe domes for either diver, Hadal Sovereign |
| Level 19 (Nordic Realms) | Ordered Rune Fjords route, occlusion-aware ray-traced gate/prism, independent Norn's Shade co-op traces and validated resume saves |
| Level 20 (Nordic Realms) | World Tree roots, hidden runes, polarity anchors, mirror/prism route |
| Level 21 (Nordic Realms) | Ragnarok Sanctum rune route, moving World Root, gravity anchor, wheel/prism beam, aurora seal and Frost Jötunn station; player-indexed Dawn/Dusk cache with co-op activation and a slot-count-validated solo fallback |
| Echo 1–7 bonus stages | Seven authored routes and distinct empowered guardian rule engines; continuous swimmer-pushed and gravity-field object movement with solid/bounds collision and cradle-state detection; bounded geometric light tracing with mirror reflections and platform occlusion; overlapping conditional currents combine with capped vector flow. Visual/gameplay and source-parity acceptance remain pending. |
| Convergence finale | Seven fragments, two light prisms, gravity shard, multi-phase guardian; unlocks after all seven Echoes are cleared (saved) |
| Daily Tide Trials | Deterministic UTC challenges with source-compatible realm/variant selection and seed stream, source-compatible 960×840 arena/start/exit/platform/device geometry, layout-safety validation, bounded solver search, tier solution-length bounds, independent replay proofs, share codes and saved best times. The hard-tier Echo Core uses continuous swimmer push with authored stops/bounds and linked-cradle latching. Desktop/browser visual acceptance remains pending. |
| Menus and options | Title/realm/stage menus, customizable diver profile with five sprite tints and cosmetic swim trails, difficulty, accessibility options, touch controls and selectable reduced-motion-aware victory celebrations |
| Presentation | Four selectable realm palettes; five character sprite tints; saved profile name, title and character; cosmetic swim trails; selectable reduced-motion-aware victory celebrations; and daily Tide Trials with easy/medium/hard objectives, deterministic UTC seeds, source-compatible realm/variant selection, share codes and saved personal best times. Tide Trials use a dedicated safe arena with source-compatible 960×840 layout/device geometry, layout-safety validation, bounded solver search, tier solution-length bounds and independent replay proof. The hard-tier Echo Core supports continuous swimmer pushing, authored stops/bounds and linked-cradle latching. Desktop/browser visual acceptance remains pending. |
| Audio | Runtime-synthesized realm/Echo/boss music, original gameplay sound effects, sonar/acoustic cues and adaptive puzzle-state motifs; separate music and effects toggles |
| Save portability and resume | JavaScript SaveManager v1–v3 profile/progression import; Pygame unversioned/v1–v6 progress migration and browser localStorage key upgrade; Ctrl+I/Ctrl+E portable JSON transfer (desktop dialogs and Pygbag upload/download); validated campaign resume for enemy/guardian AI, projectiles and RNG. JavaScript live gameplay snapshots and Echo guardian AI are not converted. |

### Regular-enemy encounters

The Pygame encounter runtime implements source-parity behaviour for all 15 regular enemy types: Walker, Flyer, Shooter, Razorfin, Electric Ray, Undertow Eel, Bubble Mine, Frost Wisp, Angelfish, Clownfish, Piranha, Swordfish, Lionfish, Lanternfish and Barracuda.

The implementation covers the authored enemy-selection bands and extended-course spawn density, grounded patrol and aerial movement states, species-specific bites, charges, dashes, lunges, chases, blinks and ranged attacks, plus projectile patterns and attack cadence. Spawn heights, fixed facing, random-number consumption and the shooter muzzle position follow the JavaScript reference. Easy/Hard settings tune enemy counts, movement/projectile speeds, firing cadence and contact damage.

Regular enemies select the nearest active co-op diver. Stomp, contact and projectile events identify the diver they affect. Call pulses nudge reactive fish, and the Level 16/17 pressure bursts apply directional knockback and temporary stuns.

### Campaign guardians

All seven campaign guardians have their own source-authored dimensions, health, movement speed, attack interval, projectile properties and pattern assignment: Coral Warden, Ruin Colossus, Abyss Emperor, Kelp Guardian, Ice Leviathan, Hadal Sovereign and Frost Jötunn. The five source attack families retain their per-guardian parameters, phase-two cadence and volley changes, including seeded radial spread, minion summons, dash telegraphs and arena-bounded teleports.

Puzzle runtimes gate damage through their authored sonar/weak-point windows. Boss attacks target the nearest active diver; projectile collision can hit either diver, respects that diver's invulnerability, and applies the projectile's authored damage amount. Defeat timing and the falling exit-unlock lifecycle are retained. Regression tests cover each guardian's source definition, attack family, phase-two volley/cadence, Kelp Guardian RNG behaviour, co-op target selection and partner damage. End-to-end playthrough and visual acceptance remain pending.

### Environmental systems

The shared `orca_game.environment` module provides reusable environmental primitives instead of keeping survival and illumination logic inside individual level classes. `BreathSystem` maintains independent air, warning, grace and damage timers per diver and accepts authored zone/breathing-pocket geometry. `PressureDepthSystem` accepts an authored pressure zone, conditional safe domes and configurable exposure/recovery/grace/damage rates; Level 18 configures it and maintains independent Player 1/Player 2 instances. `BioluminescenceSystem` derives bounded local emitters from authored glow decorations and the renderer draws cached soft light falloffs. `LightPropagationSystem` wraps the shared bounded tracer used by Level 19 and Echo routes for mirror reflection, prism branches, receiver activation and platform occlusion.

This is reusable system coverage, not a claim that every world has a darkness, breath or crush-depth mechanic: authored hazard zones and light networks remain level-specific, Level 13 retains its fixed authored optical route, and broader cross-world environmental authoring and visual tuning still need acceptance. Focused environmental regressions were added; they have not been executed in this environment.

### Not ported or partial

| # | Area | Gap |
|---|---|---|
| 1 | Movable-object physics | Partial: the shared `movable_objects` module drives Echo 1–7 objects and the Level 5 iron relic with swimmer push, attract/repel fields, solid blocking, bounds and cradle-stop detection. Level 2 pearl shell, Level 4 relic, Level 5 weight, Level 6 core and Level 9 crystal still use authored-stop movement. |
| 2 | Level 18 powered domes | Blocked: the source level has no `PUZZLE_LEVELS[18]` puzzle devices |
| 3 | Local co-op | Implemented for local two-player: shared lives, puzzle state and exits; independent keyboard/touch controls, interactions, sonar, calls, shooting, pickups and power-ups; regular-enemy, campaign-guardian and Echo-guardian targeting/hits against either diver; Player 2 ownership of Kelp/Spore companion commands and root anchors; both-player current, gravity, pressure, thermal, breath and floe interactions; independent Norn's Shade traces; and player-indexed Dawn/Dusk roles with a solo fallback. Shared puzzle objects advance once per frame. No online multiplayer. |
| 4 | Audio | Implemented: synthesized seven-realm and seven-Echo themes, seven campaign-boss and seven Echo-guardian themes plus Convergence, gameplay SFX, sonar/Level 7 acoustic cues, adaptive puzzle-state motifs and independent persisted music/effects toggles. No external audio files; synthesized effects support optional equal-power stereo panning from normalized pan values or source/listener world positions (mono output falls back to centered playback). |
| 5 | Accessibility and input | Implemented: screen-reader speech/Braille announcements through supported native backends, system speech fallback, browser Web Speech output, independent remappable keyboard actions for both players, and separately calibrated/persisted touch layouts for both co-op players. Availability of a native screen-reader backend depends on the installed platform reader. |
| 6 | Acceptance | Pending: end-to-end playthroughs of Levels 1–21 and Echo 1–7, remaining source-parity review, full pytest run, desktop and Pygbag runs, and desktop/browser visual acceptance for Presentation |

The Python port remains a separate implementation; the JavaScript browser game is still the reference and has not been replaced. A pytest suite is present under `tests/`, including presentation persistence/effect regressions and Tide Trial source-parity, solver/replay and live-arena physics coverage. The current full suite, desktop playthroughs and Pygbag/browser runtime have not been recorded as passing. Treat automated test execution and desktop/browser visual acceptance as pending until results are documented.

### Campaign levels and shortcuts

Press **T** on the title screen to open Daily Tide Trials. Choose Easy, Medium or Hard, then complete the realm-themed objective and reach the exit. Challenges are seeded from the UTC date and expose a `TT1-…` share code; daily best times are saved. Tide Trial runs use their own safe arena and do not overwrite the campaign resume snapshot. The Echo selector unlocks after all 21 campaign stages are completed. Echo 1–7 can also be started with the **Ctrl+B**, **Ctrl+N**, **Ctrl+M**, **Ctrl+G**, **Ctrl+H**, **Ctrl+J**, **Ctrl+K** development shortcuts while playing; the Convergence finale unlocks in the selector once all seven Echoes are cleared.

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

## Porting guide

See [PORTING_GUIDE.md](PORTING_GUIDE.md) for the detailed source-to-Python workflow, campaign terminology, architecture map, implementation rules, asset guidance, test requirements and pull-request checklist.

### Menus, profiles and accessibility

The Pygame app now opens on a title screen rather than dropping directly into a debug-selected level. Use **Enter** to browse the seven campaign realms, then choose one of the three stages in that realm. Press **Tab** on the realm/stage screens to switch between the numbered campaign and the Echo bonus campaign. The Echo selector remains locked until all 21 campaign stages are completed. Its Convergence finale slot unlocks after all seven Echo guardians are defeated and that progress is saved. The existing F1–F21 and Ctrl+B/Ctrl+N/Ctrl+M/Ctrl+G/Ctrl+H/Ctrl+J/Ctrl+K shortcuts remain available as development shortcuts during play.

The character/profile screen lets you select Orca, Raccoon, Octopus or Fox, enter a profile display name, choose a diver title, and cycle five character sprite tints (Classic, Arctic, Coral, Kelp and Twilight), three cosmetic swim trails, and three victory celebrations. Use **P** for tint, **T** for title, **V** for trail and **E** for celebration. Profile choices and daily Tide Trial best times are stored in save schema v7, with v1–v6 saves migrated automatically. The four realm palettes remain a separate world-environment preference. The options screen includes high-contrast UI, larger text, reduced background motion, on-screen touch controls, extra sonar guidance, optional local co-op, independent background music and sound-effect toggles, plus spoken interface narration, Easy/Hard difficulty selection for the next stage. Press **P** or **Esc** during play to pause; **O** opens options and returns to the previous game/pause state. Press **K** from Options to configure each player’s keyboard bindings; choose an action, press Enter, then press the desired key. Tab switches between Player 1 and Player 2, and R restores that player’s defaults. Press **T** in the control screen to calibrate the seven on-screen touch buttons; Tab switches between Player 1 and Player 2, arrows select a control, and tapping places it. Both layouts are saved independently. Recovery and victory screens provide continue/restart/menu and next-stage flows. Victory celebrations and swim trails are suppressed by Reduced motion.

Touch controls can be enabled in Options. In local co-op, Player 1 and Player 2 have distinct seven-button touch zones; touch and mouse pointer input share the same player-aware mapping. The keyboard remains available at all times. The Spoken interface narration option sends announcements through supported installed screen-reader speech/Braille backends on desktop, falls back to system speech synthesis when no reader backend is available, and uses the browser Web Speech API in Pygbag. Install the desktop support with `py -m pip install -e ".[accessibility]"`. Browser speech availability follows the browser’s Web Speech support and permissions. High contrast and large text affect the in-game HUD as well as menus, while reduced motion suppresses the animated bubble layer.

Profile name, selected character, character tint, title, swim trail, victory celebration, realm palette, daily Tide Trial records, difficulty, audio toggles and supported accessibility/co-op options are persisted in the desktop/browser progression save. Pygame save schema version 7 migrates earlier unversioned/v1–v6 progression records and browser storage keys. Keyboard bindings and both normalized touch-button layouts are included in the progression save. Migration from the JavaScript save format is supported for profile/progression only. Native screen-reader output is provided where an accessible-output3 backend supports the installed reader; other desktop systems use the optional speech-synthesis fallback.

### Local co-op

Enable **Local co-op (two players)** in Options before starting a stage. Both divers share one screen, the objective/puzzle state, projectiles, score, collectibles and life pool. Both players must reach the exit to complete the stage together. The camera follows the midpoint between them; this is same-device keyboard co-op, not online multiplayer.

| Player | Movement | Shoot | Interact | Sonar |
|---|---|---|---|---|
| Player 1 | W/A/S/D | F or X | E | Q |
| Player 2 | Arrow keys | Right Ctrl | Right Shift | Right Alt |

Player 2 uses a separate character sprite, independent movement and shooting cooldown, and a distinct remappable action map. Both players can interact with shared devices, use sonar, fire seedshots, collect items and receive power-ups. In Level 2, either diver can whistle or emit a harmony pulse; in Level 7, sonar recordings retain the diver slot that created each pulse; in Level 19, each diver records and replays an independent Norn's Shade. In Levels 10–12, either diver can command the Kelp/Spore sprite and independently hold/release the root launch anchors. Both divers receive their own authored current, gravity, breath, pressure and thermal effects; either can push the Level 14 floes and Level 16/17 pressure cores. Campaign and Echo guardians target the nearest active diver, and their attacks can hit either diver. The Level 21 Dawn/Dusk cache deliberately assigns Dawn to Player 1 and Dusk to Player 2; its solo fallback is available when fewer than two player slots are active. Touch layouts are calibrated and saved separately for each diver. Local co-op is same-device only; online multiplayer is not implemented.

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
| Record / stop Norn's Shade (Level 19, Player 1) | R |
| Replay Norn's Shade (Level 19, Player 1) | T |
| Record / stop Norn's Shade (Level 19, Player 2) | Keypad 1 |
| Replay Norn's Shade (Level 19, Player 2) | Keypad 2 |
| Select Orca / Raccoon / Octopus / Fox | 1 / 2 / 3 / 4 |
| Open Daily Tide Trials (title screen) | T |
| Change profile title (profile screen) | T |
| Change character tint (profile screen) | P |
| Change cosmetic swim trail (profile screen) | V |
| Change victory celebration (profile screen) | E |
| Pause / resume | P or Esc |
| Open options during play | O |
| Import portable JSON / JavaScript SaveManager save | Ctrl + I |
| Export portable JSON save | Ctrl + E |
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
| Hadal Depths — Level 16: Pressure Stations | F16 |
| Hadal Depths — Level 17: Black Smoker Fields | F17 |
| Hadal Depths — Level 18: Pressure Throne | F18 |
| Nordic Realms — Level 19: Rune Fjords | F19 |
| Nordic Realms — Level 20: Roots of Yggdrasil | F20 |
| Nordic Realms — Level 21: Ragnarok Sanctum | F21 |
| Quit (window close) | Close the window |

### Level 4 — Forgotten Entrance

Switch on the forecourt magnetic coil, then guide the iron relic to its cradle. Rotate the forecourt, gallery and court mirrors to route each lantern beam into its matching prism. The statue-eye beam is harmful while the sentinel shield blocks it; E moves the shield away. The optional sentinel deflector can also be aligned to its sensor.

### Level 5 — Flooded Archives

Open the reservoir sluice, then the west current valve. Set the archive magnetic polarity to repel (two E presses). Guide the iron relic to its magnetic cradle. This unlocks the east waterwheel sluice. Finally, press E twice near the stone weight to move it through the two stops into the archive pressure cradle.

### Level 6 — Colossus Sanctuary

Set the western coil to attract, then move the magnetic core into the western cradle. Set the eastern coil to repel (two E presses) and move the core into the eastern cradle. Rotate the observatory mirror twice to focus the lantern onto the Colossus prism. Open both pressure valves. When all eleven required states are complete, enter the guardian arena. Pulse **Q** to expose Ruin Colossus's rune core for 1.8 seconds, then fire seedshots while it is exposed.

### Level 7 — Echo Caverns and optional Acoustic Memory

Activate the three sonar-revealed Echo Caverns beacons and seat the resonant crystal in its relay notch to complete the required route. The Acoustic Memory Chamber is an optional secret in the eastern cavern; it is not part of the three-beacon objective.

Inside the marked chamber (around x=2050–2710), press **Q** from up to four positions to record sonar pulses. The shared co-op recording buffer retains each pulse's world position and the diver who emitted it. Capture both the **STONE / SHARP** and **HOLLOW / RING** returns from positions separated by at least 220 world units. Then swim to the memory console near **(2380, 370)** and press **E** to replay the stored pulses in order. The expanding rings show each original pulse position; dashed echo lines distinguish replayed returns from live sonar traces. Press **E** again at the console to cancel playback without deleting the recordings.

A successful replay reveals the hidden memory cache for nine seconds. Swim to the cache near **(2600, 360)** and press **E** to open it; replay never opens it automatically. The cache remains optional, including after the main Level 7 objective is complete.

Mid-level resume snapshots preserve the bounded recording buffer, the pending replay sequence and timing, active wavefronts, live and replay echo traces, and the cache-reveal countdown. Resume validation checks the nested pulse/trace data before restoring it. One-shot sound cues are not replayed after loading.

### Level 10 — Tangled Forest

Wake the seedling bud, rotate the kelp fan to orientation 1, activate the side-root switch, then swim near the kelp sprite and press **E** twice to command it from follow to wait to assist. Keep pace with it as it travels to the heart root gate. Growing kelp can slow and entangle you. Hold **E** at either root anchor and release to launch along its current.

### Level 14 — Drifting Ice Fields

Push each floe into its mooring, then open its crossing-current valve. The sequence is west → middle → east; each crossing unlocks the next floe. The optional refraction mirror is not required for the exit. The Python port simulates each floe continuously: buoyancy returns it toward its waterline, water drag damps linear and angular motion, diver contact and interaction impulses push it along the floe's local axis, and enabled crossing currents add drift. Floe top surfaces use rotation-aware one-way collision: divers can land on the actual tilted upper edge and swim upward through the underside. A diver standing on a floe is carried through both its translation and angular drift. Floes become moored only after reaching and settling at their authored target; their position, velocity and orientation are included in mid-level resume snapshots. Full solid polygon collision along the floe sides and underside is not implemented.

### Level 15 — Aurora Vault

Restore the low, vault and crown aurora beacons in order. Align the prism wheel to orientation 2, use sonar near the final chamber to reveal the hidden archive receiver, then activate it after both cyan and amber prisms light. Once the vault is restored, use sonar near the Ice Leviathan core station to expose its heart before firing. Stay out of the frost pocket once its exposure meter fills; activate the vault frost relay for thermal control, and recover in safe water for 500 ms before the core station will expose the Ice Leviathan's heart.

### Level 16 — Hadal Depths

The north pressure core uses a bounded rotated rigid-body model coupled to a 17-sample shallow-water surface. The station valve eases the mean waterline; the core displaces local water and sends damped waves along the basin. Polygon/surface clipping supplies buoyancy and centroid torque, while relative fluid velocity drives drag. Pressure bursts apply impulses to the core and either diver; SAT contacts exchange momentum with both co-op divers, and rotated basin-wall contact impulses include angular response and friction. Core pose, linear/angular velocity and the water surface are preserved in validated resume snapshots. This is a level-authored one-core shallow-water model, not a general-purpose fluid solver.

Open the north station valve and clear its warning cone. The directional burst propels the pressure-reactive core; swim into it from the left to help guide it into the north cradle. Turn the north deflector to orientation 2, use **Q** near the sponge gallery to reveal its hidden receiver, then activate it. Open the lower transit lock and set the relief wheel to orientation 1. The three resulting current corridors are shown as they become active. The Python port schedules the authored warning, applies directional pressure impulses to both active divers and the core, and simulates the rising basin with a wave-coupled fluid surface, polygon buoyancy, angular response and collision-aware rigid-body contacts. Core and fluid state are restored through validated resume snapshots. General multi-body fluid simulation remains out of scope.

### Level 17 — Black Smoker Fields

Use sonar near the start to reveal the hidden smoker receiver. Align the western basalt baffle to orientation 2, open the smoker burst valve, and let its warning resolve into a directional pressure pulse that propels the basalt core into its cradle. Align the eastern baffle to orientation 3 and stabilize the smoker regulator. The smoker plume cycles through SURGE/QUIET; its hot plume and the valve's cooling lane track thermal exposure and recovery. The three current corridors follow the baffles and pulse phase.

### Level 19 — Rune Fjords

Restore the shore rune first, then the tide rune. Use sonar to reveal the sky rune after the tide rune is active. Align the fjord gate to orientation 1 so its reflected lantern beam reaches the fjord prism. The lantern is now traced through the live mirror and solid platform geometry: the receiver activates only when the reflected ray reaches it, and an intervening solid platform blocks the path. The tide rune opens the central current; the optional gravity anchor can attract (one E press) or repel (two E presses) the swimmer while the tide route is active. Sonar also reveals four optional material returns: sharp stone, faceted crystal, muffled soft material and damped basalt.

The optional Norn's Shade cache is separate from the required rune route. Each diver owns an independent recording and replay actor. Player 1 uses **R** to start/stop recording and **T** to replay; Player 2 uses **Keypad 1** to start/stop and **Keypad 2** to replay. After restoring the shore rune, use **Q** near the hidden Norn memory sigil to reveal it, interact with the sigil while recording, then swim to the memory plate before stopping the trace. Each playback replays its own recorded sigil interaction and remains at its final position. Either shade can hold the shade-only plate while a live diver crosses the cache gate, activates the switch and opens the optional cache. Traces are bounded to eight seconds, 160 samples and 24 recorded interactions; both player slots' traces are included in validated resume snapshots and automatically replay after restoration.

### Level 20 — Roots of Yggdrasil

Reconnect the western root weight with its cradle, then open the World Tree current. Use **Q** to reveal the two hidden root runes and activate them in order. Tune the western gravity anchor to attract (one **E** press) and the eastern repel anchor to repel (two **E** presses). Restore the eastern root weight to its cradle, then rotate the World Tree mirror twice to orientation 2 so the lantern beam reaches the root prism. The current corridors and western player gravity field are conditional on the current valve. The western attractor and eastern repeller move their linked root weights continuously into the authored cradles; the swimmer is also affected by the western polarity field.


### Level 21 — Ragnarok Sanctum

Activate the first and second fjord runes in order, then use **Q** near the third rune to reveal it before interacting. Restore all three runes, set the sanctum gravity anchor to **attract (+)** and open the World Root current. The root is pulled continuously into its cradle. Once it is seated, rotate the Ragnarok wheel twice to orientation 2; its beam lights the sanctum prism. Use **Q** near the hidden aurora receiver to reveal it, then interact to awaken the aurora seal. Enter the final arena and use **Q** near the Frost Jötunn rune station to expose its heart for a short attack window. The station has a recharge period between exposures.

To open the optional sanctum duet cache in co-op, Player 1 must remain on the dawn rune at **(3750, 330)** while Player 2 simultaneously holds the dusk rune at **(4000, 330)**. The two roles are player-indexed, not interchangeable; leaving either plate releases the cache output. When fewer than two player slots are active, the nearby solo release switch is the fallback. The fallback switch state is saved, but live dawn/dusk occupancy is recalculated after resume or a player-slot change. Until the first simulation update has counted the active player slots, the slot count is treated as unknown and the fallback cannot open the cache; this prevents a co-op session from being briefly mistaken for solo immediately after startup or restore. If a co-op partner leaves, the stored fallback can activate once the next update confirms that fewer than two slots remain active. The cache is optional and never gates campaign completion.

### Echo bonus stages

The seven Echo stages are separate bonus encounters. They unlock in the stage selector after all 21 campaign stages are completed. During play, the **Ctrl+B**, **Ctrl+N**, **Ctrl+M**, **Ctrl+G**, **Ctrl+H**, **Ctrl+J** and **Ctrl+K** development shortcuts can start Echo 1–7 directly.

- **Echo 1 — Tidal Chorus:** restore the three pearls in order, aim the tidal vane and crown mirror, charge the coral prism, then set the gravity anchor and seat its pearl.
- **Echo 2 — Echo Foundry:** seat both foundry weights, open the resonance bridge, strike the drum, align the seal mirror and charge the prism.
- **Echo 3 — Void Crown:** use sonar to reveal and activate the three void signatures, then restore the heart anchor. The Void Emperor's veil opens only during its timed tide window.
- **Echo 4 — Thornheart Circuit:** awaken the three thorn blooms in order, aim the fan, carry the seed to its cradle, set the gravity anchor and wake the seal. During the guardian fight, destroy its regrowing seedpods before they bloom and heal it.
- **Echo 5 — Whiteout Prisms:** align each ice mirror and charge the three prisms in sequence, reveal the hidden shard with sonar, seat the ice relic and align the aurora crown. The Whiteout Leviathan rotates a mirror ward; attack from its flank.
- **Echo 6 — Pressure Cycle:** open both pressure valves, ride the timed surge to seat the core, tune the gravity anchor, set the relief wheel and release the seal. The Pressure Sovereign's armour opens after its dash-and-mine sequence.
- **Echo 7 — Ragnarok Seal:** restore the three runes in order (sonar reveals the final rune), open the root current, seat the root anchor, align the mirror, charge the prism and reveal the aurora seal. The empowered Jötunn shows a rune sequence; strike the runes in order to expose its heart.

The Echo routes now use continuous swimmer-pushed and gravity-field object movement, bounded geometric light tracing with mirror reflections and platform occlusion, and combined conditional currents. Other campaign object systems remain partly stop-based, and full source parity and visual/gameplay acceptance are still pending.

### Progress saves

Campaign completion, best score/completion counts, profile name, selected character, difficulty, accessibility/co-op options, completed Echo guardians and the Convergence completion flag are automatically saved to a versioned JSON document. On desktop, the progress file is stored at `%APPDATA%\\orca-adventure\\progress.json` on Windows, `~/Library/Application Support/orca-adventure/progress.json` on macOS, or `$XDG_DATA_HOME/orca-adventure/progress.json` (default `~/.local/share/orca-adventure/progress.json`) on Linux. Set `ORCA_ADVENTURE_SAVE` to override the path. In Pygbag, progress and the active-run resume snapshot are stored separately in browser `localStorage`.

The loader validates the full Pygame progress document, migrates the original unversioned/v1 Pygame formats and imports the JavaScript `SaveManager` v1–v3 profile/progression fields. It maps completed campaign levels, compatible score records, character, profile name, difficulty, Echo clears and the Convergence flag. The JavaScript `gameplayState` is intentionally not translated: it uses the JavaScript runtime's world, puzzle and encounter structures, which cannot safely be restored as Pygame objects.

A separate `resume.json` (or browser localStorage entry) is updated about once per second. Press **R** on the title screen after relaunch to resume the last Pygame campaign or Echo stage. Campaign snapshots preserve player/co-op partner state, collectibles, puzzle state, regular-enemy AI and projectiles, the active campaign guardian and its projectiles, plus both encounter RNG states. Level 7 has a dedicated validated payload for acoustic recordings and replay; Level 14 floe motion, Level 19's two bounded Norn's Shade traces and Level 21 role/fallback state are also preserved. Level 19 trace playback resumes from the start after loading, while its ray segments and platform occluders are rebuilt from the restored puzzle state and current world geometry. Other puzzle fields containing runtime objects are restarted. Echo bonus guardian AI is not yet included in the encounter snapshot.

Use **Ctrl+E** to export a portable JSON file and **Ctrl+I** to import one. A Pygame export carries progress plus the current mid-level resume snapshot, if a run is active. Importing that kind of file restores its active run; importing a JavaScript SaveManager file restores its compatible profile/progression only. Desktop builds use native file dialogs; Pygbag uses the browser upload and download flow. Pygbag documents the `localStorage`, upload-event and virtual-filesystem download interfaces used here ([Pygbag code FAQ](https://pygame-web.github.io/wiki/pygbag-code/)).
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
