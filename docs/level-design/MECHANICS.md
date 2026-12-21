# Mechanic designs

> Consolidated on 2026-12-20 from 9 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Tide-memory pools — first playable slice

Tide-memory pools make water height an authored puzzle object in custom levels. They reuse the existing bounded custom water-volume simulation and renderer rather than introducing a second buoyancy model.

### Authoring and runtime

- Choose **Tide-memory pool** in the native level editor and drag a rectangle to define each basin.
- The first placement creates a shared **Tide-memory sluice** and **Tide-memory bell** puzzle device. Further pools reuse those controls.
- Pools alternate their authored response: with the sluice closed, even-numbered placements are low and odd-numbered placements are high; activating the sluice reverses those levels. This creates a coupled fill/drain exchange.
- Activating the tide bell holds every linked pool at its current waterline. Deactivating it resumes movement toward the sluice-selected level.
- Water surfaces move at a bounded rate and apply modest buoyancy and drag to divers inside the basin.
- The pool records live under `pressure_profile.water_volumes`; a profile containing only water volumes is valid and does not enable crush-depth exposure.
- Pool rectangles, waterline bounds, transition speed, buoyancy, drag and device references are validated. Pool records can be selected, moved, resized and saved in the editor.

### Current acceptance boundary

The first slice is implemented in PR #546. The existing resume format preserves the sluice and bell puzzle-device states, but does not yet serialize a waterline partway through its transition. Mid-transition resume, explicit reset controls, timed holds, visual pool-link overlays and campaign-level authored puzzle placement remain follow-up work. Do not mark the mechanic fully accepted until these cases and desktop/browser playtests are covered.

## Contents

- [W-3: Bioluminescence](#w-3-bioluminescence) — `docs/level-design/BIOLUMINESCENCE.md`
- [W-5: Breath / survival zones](#w-5-breath--survival-zones) — `docs/level-design/BREATH_SURVIVAL.md`
- [W-6: Crush depth and pressure domes](#w-6-crush-depth-and-pressure-domes) — `docs/level-design/PRESSURE_DOMES.md`
- [W-7: Norn's Shade](#w-7-norns-shade) — `docs/level-design/NORNS_SHADE.md`
- [Acoustic Memory Chambers](#acoustic-memory-chambers) — `docs/level-design/ACOUSTIC_MEMORY_CHAMBERS.md`
- [Zone 4 — Kelp Forest: Creature Cooperation](#zone-4--kelp-forest-creature-cooperation) — `docs/level-design/ZONE_4_CREATURE_COOPERATION.md`
- [Zone 5 — Arctic Ice Shelf: Light Refraction](#zone-5--arctic-ice-shelf-light-refraction) — `docs/level-design/ZONE_5_LIGHT_REFRACTION.md`
- [Zone 6 — Hadal Depths: Pressure Manipulation](#zone-6--hadal-depths-pressure-manipulation) — `docs/level-design/ZONE_6_PRESSURE_MANIPULATION.md`
- [Zone 7 — Nordic Realms: Gravity Wells](#zone-7--nordic-realms-gravity-wells) — `docs/level-design/ZONE_7_GRAVITY_WELLS.md`

---

## W-3: Bioluminescence

*Source: `docs/level-design/BIOLUMINESCENCE.md`*

W-3 introduces local illumination in the Deep Sea Trench (campaign levels 7–9). It is deliberately separate from sonar: sonar communicates echo information, while bioluminescence reveals nearby geometry continuously.

### First implementation slice

- A soft ambient darkness mask is applied only in Deep Sea Trench levels 7–9.
- Every living player receives a bounded lantern radius, independently in solo and local co-op.
- Authored glowfish, crystals and glow sponges provide stable world-space light sources.
- Live seedshot projectiles act as short-lived moving glow-spores; consumed and non-seedshot projectiles do not emit light.
- Solid platform rectangles occlude local light. Geometry explicitly authored with `blocksLight: false` does not.
- Unlit hazards retain a faint outline so their shape remains legible without depending on hue.
- Light count, radius and ambient darkness are clamped to keep the effect bounded; two source slots are reserved for living co-op players before authored scenery lights, with up to eight authored lights and the remaining slots available to glow-spores.
- The reusable darkness mask is rendered at the game's logical canvas dimensions (not the high-DPI backing-store dimensions) and resets its compositing mode every frame.

### Runtime contract

`BioluminescenceSystem.update(config, players, projectiles, obstacles)` rebuilds a bounded source list from authored lights, living players and active seedshots. `traceLightVisibility` returns a deterministic visibility polygon by casting toward a fixed angular sample and obstacle corners. Rendering cuts local visibility windows from a reusable offscreen darkness layer, then redraws faint hazard silhouettes.

The effect is visual only: it does not change collision, hazard activation, sonar, puzzle state or save data. Levels outside the Deep Sea Trench have no darkness overlay.

### Acceptance still required

- Verify overlapping player and authored lights do not create visible seams or flicker.
- Profile the maximum source/obstacle budget on target browsers.
- Check that faint hazard silhouettes remain readable for colour-blind players and at low brightness.
- Test solo and local co-op, including two players illuminating separate areas and removal of a defeated player's lantern.
- Automated coverage: `tests/worlds/BioluminescenceSystem.test.mjs` verifies deterministic bounded visibility, solid/non-blocking occlusion, source caps, co-op light priority, overlapping lantern rendering, logical-resolution mask sizing and hazard silhouette outlines. `tests/integration/bioluminescence.test.mjs` verifies live Level 7 integration, Trench-only activation/cleanup and independent co-op lantern ownership.
- Run focused tests, full `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest`, `python -m compileall -q main.py orca_game tests`, `python -m pygbag --build .`, same-SHA Actions and the browser acceptance steps in `docs/PARITY_AND_ACCEPTANCE.md` before changing the backlog status to Done.

---

## W-5: Breath / survival zones

*Source: `docs/level-design/BREATH_SURVIVAL.md`*

### First playable slice

W-5 introduces an optional under-ice survival zone in the Arctic Ice Shelf realm (campaign Levels 13–15). Air is a per-player resource: it drains while swimming beneath the ice, warns at low air, and stops draining inside authored breathing holes. Reaching a hole refills air and cancels any depletion grace/damage timers.

#### Runtime contract

- Air is independent for each co-op player.
- Initial air is 100; default drain is 4 units/second and breathing-hole refill is 40 units/second.
- A low-air warning begins at 30.
- At zero air, the player receives a 5-second grace period before periodic damage (one damage tick every 2.5 seconds).
- Breathing holes are authored safe pockets, not collectible items or checkpoints.
- Survival configuration is level data; the reusable `BreathSystem` owns air/timers only.
- Versioned snapshot data is validated before restore. Levels without survival configuration are unaffected.
- Respawn and level changes reset transient air state; a portable save preserves the current air budget and grace timers.

The rectangle intersection and safe-pocket lookup now use the shared `SurvivalZoneGeometry` primitive, also used by W-6. Breath drain/refill and pressure exposure remain separate resource rules.

#### Implemented runtime

- Levels 13–15 each author five surface breathing shafts, including a safe early route.
- The renderer draws the shafts and a separate AIR meter for each active player. Low-air and depleted/grace states include text cues as well as meter changes.
- The shared `SurvivalZoneGeometry` validates the survival bounds; every breathing shaft must fit fully inside those bounds.
- Snapshot validation enforces air bounds, warning consistency and mutually exclusive grace/damage timer states before restore.
- Focused unit and live-runtime integration tests cover level scoping, independent co-op air, refill, depletion/grace/damage, recovery, save restore and invalid state rejection.

#### Verification still required

1. Run the focused BreathSystem and breath-survival integration tests, then the full test/check/build gate and same-SHA GitHub Actions.
2. Browser-test Levels 13–15 in solo and co-op: shaft visibility/reachability, drain/refill timing, low-air warning, five-second grace, 2.5-second damage cadence and recovery when entering a shaft.
3. Verify checkpoint/respawn reset, portable-save round trip and legacy snapshots without breath data.
4. Check all four playable characters, HUD contrast/readability and overlap at supported viewport sizes.
5. Confirm levels outside the Arctic campaign and Echo Trial bonus stages do not activate W-5.

W-5 is **Implemented (verification pending)**. Do not mark Done until the automated gate and browser acceptance pass.

---

## W-6: Crush depth and pressure domes

*Source: `docs/level-design/PRESSURE_DOMES.md`*

### First playable slice

W-6 adds a sustained environmental pressure hazard to the Hadal Depths campaign (Levels 16–18). Players can cross deep-water bands by moving between powered protective domes. One entry dome is powered from level start; later domes are tied to the level's authored puzzle devices. An offline dome is not safe.

#### Runtime contract

- Pressure exposure is tracked independently for each co-op player.
- Exposure rises at 16 units/second in the deep band outside a powered dome.
- The warning begins at 60 exposure. At 100 exposure, a five-second grace period starts; damage then ticks every 2.5 seconds.
- Powered domes reduce exposure at 32 units/second. Grace and damage timers clear when exposure drops below maximum.
- Leaving the deep band is safe and also reduces exposure.
- Dome power is data-authored and can depend on a puzzle device's current state.
- Versioned pressure state is validated before restore. Legacy snapshots without pressure state start at zero exposure.
- Respawn and level changes reset transient pressure state.
- The shared `SurvivalZoneGeometry` helper provides rectangle intersection and safe-pocket lookup for W-5 and W-6. Air and crush-depth rules remain separate systems.
- Existing pressure bursts, pressure fields, buoyancy and boss interrupt logic are unchanged.

#### Authored domes

Each of Levels 16–18 has four domes: a powered entry refuge and three puzzle-linked domes. Their activation conditions are tied to nearby progression devices so that a newly powered dome is close to the route it unlocks.

#### Implementation status

The runtime slice now includes strict safe-pocket containment checks, snapshot consistency validation, and an integration regression that checks every puzzle-linked dome in Levels 16–18 against its real authored device. Each linked dome is tested both offline and powered, including exposure recovery. These checks are authored but have not yet been executed in this environment.

**Status: Implemented (verification pending).** The remaining work is automated execution and browser acceptance, not additional feature wiring.

#### Acceptance still required

1. Verify every dome is reachable and visible from the preceding safe area in all three Hadal levels.
2. Confirm offline domes do not protect; powered domes reduce exposure and clear damage timers after exposure falls below maximum.
3. Exercise warning, grace, periodic damage, co-op independence, respawn and save migration in browser.
4. Verify pressure-burst puzzle forces still work independently and do not modify exposure.
5. Check HUD legibility and ensure other worlds and bonus stages remain unaffected.

W-6 remains **Implemented (verification pending)** until the automated gates and browser acceptance are recorded.

---

## W-7: Norn's Shade

*Source: `docs/level-design/NORNS_SHADE.md`*

**Status: Implemented (verification pending).**

### Player-facing mechanic

Norn's Shade records one player's recent movement and replays it as a translucent, non-combat echo. In Level 19 — Rune Fjords, the optional Norn memory cache teaches the mechanic: record a route that ends on the memory plate, replay it, then leave the shade holding the plate while the live player reaches the cache switch.

The secret is optional and is not part of the level's required completion conditions.

### Controls

| Mode | Record / stop | Play |
|---|---|---|
| Solo | **R** | **T** |
| Co-op, Player 1 | **R** | **T** |
| Co-op, Player 2 | **Num /** | **Num 5** |

The in-game puzzle hint shows Player 1 and Player 2's respective shade controls when co-op is active.

- Press Record once to begin a new trace; press it again to stop.
- Press Play to replay the latest completed trace.
- A completed shade remains at the final recorded position after playback, so it can continue holding an opted-in plate.
- Starting a new recording replaces that player's previous shade.
- Changing level or returning to the menu clears all shades.

### Runtime contract

- One independent recorder and shade per active player slot.
- Maximum trace duration: 8 seconds.
- Sample interval: 50 ms; at most 160 samples.
- At most 24 recorded interactions, restricted to the level's explicit `shade.deviceIds` allowlist.
- Playback uses linear interpolation and simulation delta time.
- Recorded interactions are replayed only for devices authored with `shadeInteractable: true` and an `activate` action. Replay rechecks the device allowlist, interaction range, sequence position and current prerequisites. It cannot fire pressure emitters or bypass normal puzzle conditions.
- Pressure plates count a shade only when authored with `acceptShade: true`. Shade occupancy is separate from player occupancy.
- Shades are not live players: they cannot take damage, collect items, fight enemies, trigger checkpoints, or satisfy cooperative player-role gates.
- Traces use a versioned snapshot and are validated before world restore. Playback restarts from the beginning after restore; legacy saves without shade data remain valid.
- Invalid, empty or over-limit traces are rejected. Level transitions, reset and menu exit clear transient actors.

### Level 19 optional cache

The Rune Fjords puzzle adds a hidden, allowlisted memory sigil, a shade-only memory plate, a plate-gated cache switch and a hidden cache device. The gate and cache are optional; none of their device IDs appear in the level's required objective list. The main three-rune route remains completable without recording a shade.

### Verification status

The runtime integration, controls, rendering, co-op ownership, snapshot handling and Level 19 authoring are implemented. Regression coverage includes the recorder duration/sample/interaction bounds, replacement recording, allowlist/prerequisite/range rejection, shade-only plate occupancy, real Level 19 sigil recording and replay through the runtime, per-slot co-op controls and trace ownership, playback save/restore, legacy saves, invalid snapshot rejection, and cleanup on level/menu transitions. W-7 remains **Implemented (verification pending)** until the following are completed:

1. Run `node --experimental-default-type=module --test tests/input/controls.test.mjs tests/worlds/NornsShadeSystem.test.mjs tests/integration/norns-shade.test.mjs`. The focused suites also cover automatic eight-second stop, the 160-sample and 24-interaction caps, replacement recording, and the integration suite exercises real-runtime co-op controls, per-slot traces, save/restore during playback, legacy saves replay of the authored Level 19 memory sigil, cleanup on level/menu transitions, and rejection of an unapproved saved interaction.
2. Run the full test suite, `python -m compileall -q main.py orca_game tests` and `python -m pygbag --build .`; obtain green GitHub Actions for the exact verified commit.
3. In solo Level 19, record a trace ending on the memory plate, stop, play it, and confirm the shade remains on the plate while the player activates the cache switch.
4. Repeat with both co-op players. Confirm each slot owns only its own shade and a shade never satisfies a live-player cooperative role.
5. Verify an unapproved device, unmet prerequisite, out-of-range interaction and invalid trace cannot activate anything.
6. Save and restore while a trace exists and while playback is active. Confirm the trace validates, playback restarts from its beginning, and legacy saves load.
7. Confirm a new recording replaces the previous shade, level changes clear it, the 8-second / 160-sample / 24-interaction bounds hold, and the optional cache does not gate campaign completion.
8. Check the shade silhouette, control hints and HUD at supported viewport sizes; confirm the actor remains visually distinct from the live orca.

Do not mark W-7 **Done** until the automated gate and all applicable browser checks pass on the same commit.

---

## Acoustic Memory Chambers

*Source: `docs/level-design/ACOUSTIC_MEMORY_CHAMBERS.md`*

**Status:** First optional runtime slice implemented in [draft PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86); automated execution, CI and browser acceptance pending.
**Scope:** Optional Deep Sea Trench secret, first authored in Level 7 — Echo Caverns. This is not a required campaign mechanic.

### Player experience

An acoustic memory chamber stores a small number of sonar pulses made from inside its marked bounds. The player moves to another position, pulses again, then returns to the chamber console and replays the sequence. Wavefronts expand from the original pulse positions, while recorded surface echoes reappear with their material signatures. Comparing the stone and hollow returns from sufficiently separated positions reveals a hidden memory cache.

Controls reuse the existing bindings:
- **Q:** Record a sonar pulse while the player is inside the chamber bounds.
- **E near the memory console:** Replay the last recorded sequence. Press E again at the console to cancel playback.
- The console prompt shows the current recording count and whether enough pulses have been recorded to replay.

### Runtime design

The feature extends `PuzzleSystem`; it does not create a second acoustic propagation engine.

An authored `acousticMemory` definition contains:
- Stable chamber ID, world-space rectangular bounds and console position/radius.
- A bounded recording count (2–5 pulses), per-pulse echo cap and replay interval.
- Required acoustic surface IDs, minimum pulse count, minimum number of distinct origins and minimum origin separation.
- One authored hidden reveal device and its reveal duration.

Each recording keeps the original player slot, origin, sonar range, record time and an immutable copy of the in-bounds surface echo traces. The shared co-op buffer preserves the slot and origin of every contributing player. Oldest recordings are removed when the buffer is full.

Playback copies the recording list before running. It creates expanding origin wavefronts and reuses the existing echo-trace renderer with a replay treatment. The playback path does not call live sonar propagation and cannot activate receivers, damage actors or emit a new live sonar pulse. Replayed pulses emit their own acoustic-memory events. The composition root uses the existing synthesized call-response cue and panned sonar pings; pings respect the Sound Radar setting and normal sound-effects mute state.

When playback finishes, the solution checks that all required surface IDs were captured, the minimum number of pulses exists, and the number of sufficiently separated origins meets the authored threshold. Success briefly reveals the authored cache. The player must still interact with the cache; replay itself never activates it. The revealed optional memory-locked cache remains interactable even after the required three-beacon puzzle is complete.

### Level 7 authoring

Level 7 adds the optional `echo-cavern-memory` chamber near the crystal arch:
- Bounds: x=2050–2710, y=200–430.
- Console: x=2380, y=370.
- Four most recent pulses; at most 12 recorded surface echoes per pulse; 650ms between replay pulses.
- Required returns: `memory-west-stone` and `memory-east-hollow`.
- Solution: at least two pulses from at least two origins separated by 220 world units.
- Reward: `memory-cache`, a hidden, memory-locked optional activate device revealed for 9 seconds.

The cache is excluded from Level 7's required-device list and does not change the three-beacon completion objective.

### State and save policy

Recording buffers, active playback and replay waves are transient. They reset when a puzzle starts or a saved puzzle snapshot is restored. They are intentionally absent from `PuzzleSystem.serialize()`, so no portable save schema migration is required. The optional cache is an ordinary puzzle device; its activated state uses the existing puzzle snapshot and `optionalOnRestore` supports saves created before the device existed.

### Validation and bounds

The authored definition is rejected unless:
- Chamber bounds and console coordinates are finite and bounded.
- The console is inside the chamber.
- Pulse count, replay interval and per-pulse echo limits fall within supported ranges.
- The reveal target exists, is hidden, memory-locked, non-external and interactable.
- Every required surface ID exists and its centre lies inside the chamber.
- Solution pulse/origin thresholds and reveal duration are valid.

Live echo traces retain the existing global 256-trace cap. Playback copies at most the authored number of pulses and echoes per pulse.

### Events

- `puzzle.acousticMemoryRecorded`
- `puzzle.acousticMemoryPlaybackStarted`
- `puzzle.acousticMemoryPulseReplayed`
- `puzzle.acousticMemoryPlaybackCompleted`
- `puzzle.acousticMemoryPlaybackCancelled`
- `puzzle.acousticMemorySolved`

The replay events are not live sonar events and do not imply puzzle-device state changes.

### Verification

Focused regression coverage is authored in:
- `tests/worlds/AcousticMemoryChambers.test.mjs`
- `tests/integration/acoustic-memory-audio.test.mjs`

Run from the repository root:

```sh
node --experimental-default-type=module --test tests/worlds/AcousticMemoryChambers.test.mjs tests/integration/acoustic-memory-audio.test.mjs tests/worlds/PuzzleSystem.test.mjs tests/worlds/PuzzleLevels.test.mjs
```

Then run the full project test, check and build gates locally, and complete the browser cases in `docs/PARITY_AND_ACCEPTANCE.md`. GitHub Actions are intentionally not part of this workflow. These checks have not yet been executed for this branch. In particular, reachability, visual readability, audio timing/mix, co-op replay, cancellation and save/restore still require browser acceptance.

---

## Zone 4 — Kelp Forest: Creature Cooperation

*Source: `docs/level-design/ZONE_4_CREATURE_COOPERATION.md`*

**Campaign scope:** Levels 10–12 (Tangled Forest, Spore Gardens, Kelp Cathedral).

**Player promise:** The player befriends a small local creature and learns to give it simple, reliable instructions. The companion follows at a safe distance, can be told to wait, and can assist with one clearly marked nearby mechanism. The creature is a helper, not a second player or a source of timed pressure.

### Core mechanic

- **Follow:** the companion trails the commanding player, smoothing its movement and keeping a readable following distance.
- **Wait:** the companion holds its current safe position. Waiting is persistent until commanded again.
- **Assist:** the companion travels to the next authored, currently eligible task and activates its designated mechanism when within interaction range. It never activates arbitrary devices.
- **Recover:** if separated too far, trapped behind geometry, or left outside the authored safe area, the companion returns to a safe recovery point. Recovery must not reset puzzle progress.
- **Solo-first:** all required objectives remain solvable by the player alone. Companion assistance is an alternate route or convenience, not a mandatory gate.
- **Co-op:** companion commands are owned by the nearest/commanding player; a second player must not accidentally steal or overwrite the first player's companion order. If ownership is not available in the current actor contract, use the first player as the deterministic default and document the limitation.

### Shared runtime contract

Each authored companion has a unique ID, spawn position, bounded movement area, speed, follow distance, command radius, recovery position, and an explicit list of assist tasks. A task names one activate device and may include prerequisites. Runtime validates all references at level start. Companion positions and modes (follow, wait, assist) are included in puzzle snapshots and validated on restore. Legacy saves without companion data initialize companions at authored spawn points in follow mode.

Commands use the existing Interact action when the player is within the companion's command radius. A compact world-space prompt explains the next command. No new key binding is required. Commands are edge-triggered and the same interaction cannot both command a companion and operate a nearby puzzle device.

Movement is deterministic and bounded. Companions move at a capped speed, do not exert physics forces, do not push puzzle objects, and cannot complete a task through walls. A task can only change its explicitly named activate device from false to true after its prerequisites are satisfied. Invalid or blocked tasks remain pending; the companion returns to follow mode only when the authored task list is exhausted.

### Level rollout

#### Level 10 — Tangled Forest
Introduce one gentle kelp sprite in a safe clearing. Teach follow and wait beside a visible side-root switch. The player can activate the switch themselves; commanding the sprite to assist is an alternate way to open the side route. Keep the existing seedling → kelp fan → side-root sequence and the main root gate.

#### Level 11 — Spore Gardens
Use the companion to demonstrate assist across a longer but unobstructed route. The player may send it to the crosswind bell/switch after the teal spore bell is active, then recall it to follow. Preserve the existing three-bell order and glowfish progression. Add a safe basin as the recovery point.

#### Level 12 — Kelp Cathedral
Capstone: use wait to hold the companion outside a current lane, then assist with one optional support mechanism while the player handles the tide valve, light deflector, three root pillars and seed-stone cradle. The Kelp Guardian remains gated by the existing required objective; companion assistance is never required to summon or defeat it.

### Acceptance tests

- Follow mode trails the player at the authored offset; wait mode holds position; assist mode reaches only an authored task and activates it once.
- Companion movement respects bounds, speed caps and recovery distance; it never teleports through obstacles during ordinary movement.
- A task with unmet prerequisites remains pending; a task cannot target a missing device, non-activate device or arbitrary object.
- Interaction near a companion issues a command and does not also activate a nearby device.
- Multiple actors do not issue duplicate commands in one tick; ownership is deterministic.
- Snapshot/restore preserves mode and position; legacy snapshots initialize companions safely.
- All existing Levels 10–12 puzzle objectives remain solvable without using the companion.
- Test deterministic co-op behavior, scene/level reset and companion recovery.

### Implementation status

Implementation in progress: bounded follow/wait/assist commands, authored task allowlists, recovery, command ownership and snapshot persistence are wired into the shared puzzle runtime, with focused tests added. Obstacle-aware navigation and species-specific behaviour remain future work. Do not mark complete until focused tests, the full test/check/build suite, browser playthroughs and co-op verification have been run.

---

## Zone 5 — Arctic Ice Shelf: Light Refraction

*Source: `docs/level-design/ZONE_5_LIGHT_REFRACTION.md`*

**Campaign scope:** Levels 13–15 (Frozen Labyrinth, Drifting Ice Fields, Aurora Vault).

**Player promise:** Ice mirrors redirect a beam; cut ice prisms split it into distinct wavelengths. The player learns to read the colour of each branch and route the correct wavelength to matching receivers. Refraction is a spatial puzzle, not a timed reaction test.

### Core mechanic

- **Reflection remains:** existing rotatable mirrors use their authored surface normals and reflect the incoming direction.
- **Refraction:** a prism intercepts one beam and emits two to four authored branches. Each branch has a relative angle, colour and optional intensity multiplier.
- **Colour receivers:** a receiver with a required colour activates only when a matching branch reaches it. Receivers without a colour requirement retain the legacy any-colour behaviour.
- **Occlusion:** solid platform rectangles stop every branch independently. A branch cannot pass through an ice wall simply because another branch clears it.
- **Determinism and bounds:** prism outputs are data-authored, branches are processed in stable order, and each network has a hard segment budget (default 64, maximum 128). Refraction geometry is derived from source and device state; no extra mutable save state is needed.
- **Accessibility:** colour is reinforced by beam direction and receiver placement; future art/audio pass should add distinct receiver symbols and tones rather than relying on hue alone.

### Level rollout

#### Level 13 — Frozen Labyrinth
Teach the distinction between a mirror and a prism in a safe first chamber. First align the shore mirror; route its beam through the shore prism so cyan and amber branches reach separate matching receivers. Both receivers unlock the blue cavern mirror. Preserve the sonar-revealed frost receiver and final aurora mirror as the next steps.

#### Level 14 — Drifting Ice Fields
Use refraction as an optional route-reading challenge alongside the three linked floe-and-mooring chains. A prism should reveal which of two ice channels is open; it must not replace the authored floe progression or become a mandatory timed gate.

#### Level 15 — Aurora Vault
Combine the beacon sequence and prism wheel with a multi-branch refraction capstone. The wheel redirects the beam into a second prism; require cyan and amber at separate aurora receivers before the hidden archive receiver can be activated. The Ice Leviathan remains gated by the full puzzle and retains its existing sonar weak-point window.

### Runtime contract and status

The shared light tracer now supports data-authored prism nodes. A prism has a unique ID, world position, radius and two-to-four outputs; each output supplies a relative angle and colour, with an optional intensity multiplier. Each emitted branch continues through the normal mirror/obstacle/receiver intersection pipeline. Colour-specific receivers reject mismatched branches. Rendering uses each branch colour and intensity and draws a distinct prism marker.

The prism tracer is implemented and focused geometry tests have been added. Level 13 now teaches two-way refraction with separate cyan/amber receivers; Level 15 uses a second prism as its capstone and requires both wavelengths before the hidden archive receiver. Level 14 retains its three-floe progression without a prism side challenge in this pass. Platform-clearance integration assertions have been added for Levels 13 and 15; browser playthrough and full-suite verification remain pending.

### Acceptance tests

- A prism emits each authored branch exactly once and produces deterministic segment order.
- Branch angle and colour match the authored output; intensity is bounded and defaults to an equal split.
- A colour-specific receiver activates only for an accepted colour; an uncoloured receiver accepts any branch.
- Solid geometry occludes each branch independently.
- Invalid prism definitions emit no branches; the global segment cap prevents runaway branch growth.
- Existing mirror-only campaign, bonus and final networks preserve their receiver results.
- Levels 13–15 remain solvable without relying on an unimplemented prism definition until their data rollout is complete.

---

## Zone 6 — Hadal Depths: Pressure Manipulation

*Source: `docs/level-design/ZONE_6_PRESSURE_MANIPULATION.md`*

**Campaign scope:** Levels 16–18 (Pressure Stations, Black Smoker Fields, Abyssal Engine).

**Player promise:** Valves and pressure coils release short, directional bursts. Players read the emitter's cone, move into a safe firing lane, and use the impulse to cross gaps or propel marked heavy mechanisms. The pressure system is deliberate and bounded: it is not a continuous fluid or buoyancy simulation.

### Core mechanic

- **Directed impulse:** an emitter has an authored world position, normalized direction, range, half-angle and impulse strength. It affects targets inside its forward cone, not targets behind or outside the range.
- **Warning telegraph:** activating a connected valve first displays a visible cone and PRESSURE WARNING for an authored short interval. The burst follows after the warning window, giving the player time to react.
- **Player response:** eligible players receive a bounded velocity impulse. Existing movement and platform collision remain responsible for resolving the resulting motion.
- **Object response:** only explicitly listed pushable devices marked `pressureReactive: true` receive the impulse. Their velocity is damped, positions remain inside authored bounds, and their linked plate state is recalculated by the normal puzzle update.
- **Cooldown and recovery:** each emitter has a bounded cooldown. Pressure object velocity is transient and is cleared on puzzle restore; saved object positions remain authoritative.
- **Combat interruption:** every completed burst emits `puzzle.pressureBurst`; the WorldSystem forwards it to the encounter system, which briefly stuns and knocks back ordinary enemies inside the cone. Boss attack telegraph interruption remains future work.
- **Limits:** at most 12 emitters per puzzle; emitter range, impulse strength, cone angle, warning time and cooldown are validated. Emitter object allowlists reject unmarked pushables.

### Level rollout

#### Level 16 — Pressure Stations
Open the north station valve to trigger a forward pressure burst that propels the marked north-pressure core into its linked cradle. The player learns the warning cone while the core demonstrates pressure-reactive machinery. Then align the north deflector; the sponge-gallery receiver and lower transit lock continue the route through the three station chambers.

#### Level 17 — Black Smoker Fields
After sonar reveals the smoker receiver and the western basalt baffle is aligned, fire the smoker burst. Its cone pushes the basalt core toward its linked cradle. The smoker's repeating SURGE/QUIET phase continues to govern the later current lane; it is not replaced by the one-shot burst.

#### Level 18 — Abyssal Engine
Open the engine intake valve and align its deflector to route the first lantern into the intake prism. Use sonar to reveal and wake the hidden echo coil; this powers the pressure coil. Its upward impulse reaches an overhead relay, which redirects a weaker burst east across the upper shaft. Relay output is one hop only and shares its root emitter cooldown. Focus the engine light coil to route the second lantern into the engine prism, then restart the engine heart. In the Hadal Sovereign arena, activate the Pressure Core Station during the guardian's recovery to expose its core for a short damage window; the station then recharges.

### Runtime status and boundaries

The shared puzzle runtime validates pressure emitters and relays, schedules a visible warning interval, applies directional impulses to players and whitelisted pressure-reactive pushables, damps object velocity, clamps objects to authored bounds, and emits `puzzle.pressureBurst`. The encounter runtime applies a short stun/knockback to ordinary enemies inside each burst cone. Cooldown, warning, pulse feedback and transient object velocity are reset safely on restore. Focused runtime tests cover cone targeting, player/object impulses, warning timing, cooldown, invalid emitter/relay definitions, co-op player targeting, enemy interruption and transient restore behaviour; campaign graph tests validate the three Hadal emitter definitions, the Level 16 pressure-core cradle and the Level 18 relay. Additional tests cover local co-op targeting and ordinary-enemy interruption.

Still pending: boss attack telegraph interruption/recovery hooks, platform-aware collision for pressure-driven objects, browser playthrough and full test/check/build verification. There is no general fluid pressure simulation, buoyancy, or arbitrary rigid-body response.

### Acceptance tests

- Targets in front of an emitter and within range are affected; targets behind or outside its cone are not.
- The warning event and visible cone precede the impulse by the configured warning interval.
- Player velocity is clamped; only allowlisted pressure-reactive objects receive force.
- Object motion damps over time and remains inside authored bounds.
- Re-triggering inside cooldown does not produce a second burst.
- Invalid directions, ranges, strengths, warning intervals, cooldowns and object references reject puzzle initialization.
- Restore clears transient warning, cooldown, pulse and object-velocity state without losing saved puzzle object positions.
- Levels 16–18 define valid emitters; Level 16 and Level 17 route their marked cores through the pressure-reactive object path, and Level 18 has a valid overhead-to-east relay.

---

## Zone 7 — Nordic Realms: Gravity Wells

*Source: `docs/level-design/ZONE_7_GRAVITY_WELLS.md`*

### Chapter identity

**Levels:** 19–21  
**World:** Nordic Realms  
**Guardian:** Frost Jötunn  
**Core mechanic:** Gravity wells controlled by rune anchors

Nordic Realms is the campaign's final three-level chapter. It should feel like a transition from the open Hadal depths into an ancient, frozen world-tree landscape: suspended fjord bridges, rune-carved stone, immense roots, aurora light and a final sanctum built around the Frost Jötunn.

The existing campaign already authors three distinct puzzle routes:
- **19 — Rune Fjords:** restore the shore, tide and hidden sky runes, then align the fjord gate to illuminate its prism.
- **20 — Roots of Yggdrasil:** reconnect two separately linked root weights, discover the hidden root runes, then align the World Tree mirror and light its prism.
- **21 — Ragnarok Sanctum:** restore the ordered rune sequence, open the World Root current, seat the final root anchor, reveal the aurora seal and align the sanctum wheel.

This feature should extend those authored puzzles rather than replace their progression chains.

### Player promise

Rune anchors let the player reshape local gravity in readable, deliberate bursts. The player can pull toward a rune well to reach suspended routes, repel away from it to cross gaps or redirect eligible root relics into their cradles. Gravity is a puzzle force, not a global change to the game's gravity constant.

### Gravity-well mechanic

#### Controls and field states

Use the existing Interact action on a data-authored rune anchor to cycle its polarity:
1. **Dormant** — no field force.
2. **Attract** — pulls eligible targets toward the well centre.
3. **Repel** — pushes eligible targets away from the well centre.

The device's saved state is the polarity. The field itself is derived from that device state and its authored definition; transient velocity/force accumulators must not be persisted.

#### Data contract

Each level may define a bounded list of gravity fields. A field identifies:
- stable `id` and `controllerDeviceId`
- world-space centre (`x`, `y`) and influence `radius`
- maximum `strength` and a documented radial falloff curve
- optional activation prerequisites (`when`)
- explicit `objectIds` allowlist for eligible pushable puzzle devices (`pushable: true`, `magnetic: true`)
- optional `affectsPlayers: true` participation; player fields use the same radial falloff and polarity but do not persist velocity
- a bounded inner stop radius; player acceleration is combined across active fields and capped before being applied

Only objects explicitly marked `pushable: true` and `magnetic: true`, and listed by the field, may be moved. A gravity field must never move arbitrary scenery, enemies or unrelated puzzle objects.

#### Force and collision rules

- Apply forces in the shared puzzle/world simulation step, not through level-specific branches.
- Use deterministic radial vectors and bounded falloff; clamp acceleration and resulting velocity.
- Respect each pushable object's authored movement bounds and existing stop/plate semantics.
- Gravity-driven objects move in bounded substeps with axis-separated collision against solid platforms; one-way platforms stop downward crossings. Objects retain their authored movement bounds and linked-stop state.
- Player acceleration is applied to each actor independently before the normal player physics/collision step. The player movement system resolves solid and one-way platform contact and retains level bounds.
- Overlapping player fields are summed per actor and share a strict total-acceleration cap; overlapping object fields are summed per target and share a 16-unit per-tick displacement cap.
- Inactive fields apply no force. Prerequisite changes take effect in the same simulation tick.

#### Feedback and recovery

- Rune anchors visibly communicate dormant / attract / repel states without relying on colour alone (distinct glyphs, orbit direction and labels).
- Show a restrained field boundary or directional rune particles while active, with a clear centre marker.
- Add a short contextual interaction hint for polarity changes and blocked prerequisites.
- Respawn and level transitions clear transient field velocity. Device polarity and object positions follow the existing validated puzzle snapshot policy.
- Avoid persistent player acceleration after leaving a field; the existing swim controls counter-steer and the normal water-drag step damps velocity when no direction is held.

### Level-by-level composition

#### Level 19 — Rune Fjords

Keep the existing three-rune sequence and fjord-gate light puzzle as the required backbone. Introduce a small, safe attract/repel tutorial field before the hidden sky rune:
- a rune anchor activates a field around a suspended stone shelf;
- attract helps the player rise to the upper route;
- repel provides a deliberate way to leave the shelf and cross to the hidden rune;
- the field is not required to activate the earlier shore/tide runes.

The existing gate mirror and prism remain the final route gate. Any gravity device added to `required` must have a clear, solo-solvable route.

#### Level 20 — Roots of Yggdrasil

Use gravity as a precision object-routing mechanic that complements the two current-assisted root weights:
- the existing World Tree anchor also pulls the western, explicitly magnetic root weight toward its linked cradle;
- a second rune anchor uses repel polarity to redirect the eastern magnetic root weight along its bounded route;
- both weights retain their exact one-to-one linked cradles and the currents remain a complementary assist;
- retain one-to-one linked plates so the two objects cannot satisfy the wrong cradle;
- keep the hidden rune sequence and World Tree mirror/prism as the capstone.

Do not make one field responsible for both objects unless the authored allowlist and puzzle teaching make that relationship unambiguous.

#### Level 21 — Ragnarok Sanctum

Combine the mechanic vocabulary of the campaign in a final, readable test:
- the existing rune sequence opens access to the World Root current;
- the existing sanctum gravity anchor pulls the final magnetic root weight into its linked cradle before the wheel can be aligned;
- the guardian's separate rune-heart station remains the encounter vulnerability control; gravity does not interrupt boss attacks;
- preserve the hidden aurora seal and actual traced light path to the sanctum prism.

The recovery-gated guardian station remains the encounter vulnerability control. Gravity does not interrupt boss attacks.

### Bonus campaign extension — The Seven Echoes

The gravity-well vocabulary continues into the secret bonus campaign so the Zone 7 mechanic is learned, remixed and mastered rather than ending after Level 21. Each Echo Trial has one dedicated polarity anchor, one explicitly magnetic pushable target, a linked cradle, and a field condition tied to that stage's existing progression. The existing bespoke Echo puzzle chains, light routes, guardian identities and music remain intact.

| Stage | Gravity challenge | Polarity | Existing puzzle relationship |
|---|---|---|---|
| 1 — Crown of Tides | Draw the tidal pearl into its cradle | Attract | Added after the chorus pearls and tidal vane |
| 2 — Echo Titan | Push the eastern foundry weight across the foundry lane | Repel | Enabled by the resonance bridge |
| 3 — Void Crown | Pull the orbit shard into the void cradle | Attract | Unlocked after the three void signatures bind the heart |
| 4 — Thorn Sovereign | Repel the thornheart seed into its cradle | Repel | Shares the thornheart fan's activation gate |
| 5 — Whiteout | Push the ice relic through the whiteout route | Repel | Hidden shard opens the field |
| 6 — Pressure King | Repel the pressure core into its cradle | Repel | Requires both pressure valves; the pressure phase remains a separate timing challenge |
| 7 — Ragnarök | Draw the last world-root anchor into its cradle | Attract | Enabled by the final world-root valve |
| Finale — The Convergence | Draw the final realm shard into balance | Attract | Opens after the third realm fragment |

The runtime uses a shared polarity-controller / magnetic-field contract in the Nordic campaign and bonus stages. Controllers cycle dormant, attract and repel. Player fields apply bounded radial acceleration to each player independently; overlapping fields are combined under a total acceleration cap and normal player physics resolves platform contact. Object fields affect only explicitly allowlisted magnetic pushables, move in conservative collision-aware substeps, stop on solid geometry and downward one-way-platform crossings, and respect authored bounds and linked cradle state. Field prerequisites are evaluated every simulation tick. Polarity and object positions use the existing validated puzzle snapshot; player and object force accumulators are transient.

The Seven Echoes and The Convergence continue to use object-routing fields. Gravity does not affect enemies, companions or projectiles, and does not interrupt guardian attacks. Level 21's existing recovery-gated guardian station remains the encounter vulnerability control.

### Implementation sequence

1. **Design and data audit:** confirm current Level 19–21 device IDs, platform geometry, light networks, save semantics and existing interaction limits. Keep this brief authoritative.
2. **Runtime contract — implemented:** validate field definitions and controller references; combine bounded player forces; move allowlisted objects with deterministic platform-aware substeps; reset transient force state on restore.
3. **Visual feedback — implemented:** render polarity glyph labels, active field boundaries and directional flow cues.
4. **Level composition — implemented:** Levels 19–21 use gated player wells; Level 20 routes both root weights with distinct attract/repel anchors; Level 21 draws the final root anchor into its cradle. All seven Echo Trials and The Convergence retain their object-routing fields.
5. **Persistence and recovery — implemented:** polarity and object positions use puzzle snapshots; velocities/force accumulators are transient.
6. **Verification — pending:** run focused and full tests, `python -m compileall -q main.py orca_game tests`, and `python -m pygbag --build .` from `src/`; then complete solo/co-op browser playthroughs of the Nordic levels and bonus stages.

### Acceptance criteria

- Invalid, duplicate or dangling field definitions are rejected safely.
- Dormant fields have no effect; attract and repel directions are correct at multiple positions.
- Falloff is bounded and deterministic at the centre, edge and outside the radius.
- Only allowlisted `pushable: true`, `magnetic: true` objects move, and they remain within authored bounds.
- Solid platforms and downward one-way-platform crossings block gravity-driven objects; player collision remains owned by normal player physics.
- Overlapping player fields combine deterministically under a total acceleration cap.
- Co-op players receive independent, consistent forces.
- Polarity and object positions restore correctly; transient velocities do not survive a restore.
- Levels 19, 20 and 21 preserve their rune, linked-cradle, light-network and boss-unlock requirements; Level 20 requires both distinct root-field polarities and Level 21 requires the final attract anchor.
- All seven Echo Trials and the Convergence finale contain a validated polarity anchor, bounded field, explicitly magnetic target and linked cradle; each stage requires its intended attract/repel state.
- Automated tests, syntax checks and build pass; browser traversal and visual feedback are reviewed separately.

### Explicit non-goals

- Changing global player gravity or the game's physics constant.
- General rigid-body simulation, stacking, mass simulation or arbitrary scenery physics.
- Moving enemies or companions with gravity by default.
- Dynamic water levels or a physical orbital simulation.
- Boss telegraph interruption; the existing guardian station remains the separate, recovery-gated vulnerability mechanism.


## Future product concepts

These are product-scope ideas, not outstanding JavaScript-to-Pygame porting tasks or release-acceptance defects. They should become implementation plans only when the project chooses to schedule them.

### The Surface

Explore a surface-level orca experience built around breaching, spyhopping and breathing. A future design should define waterline movement, buoyancy/physics, camera behavior and how surface actions integrate with the existing campaign. This remains a concept, not a current parity requirement.

### Ecosystem puzzles

Expand creature cooperation into broader ecosystem-driven puzzles, where schools and other wildlife participate in authored mechanisms. The existing handoff and design constraints are documented in [F-06 ecosystem puzzles](../project/F06_ECOSYSTEM.md). This remains a product direction rather than an acceptance gate.
