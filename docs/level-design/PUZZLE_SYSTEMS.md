# Puzzle runtime, solver and Tide Trials

## Consolidated Pygame contract

The Pygame port uses one shared puzzle runtime with per-level adapters. `puzzle.py` owns generic device state, interactions, prerequisites, sequences, sonar, currents, fields and save/restore primitives; level modules own authored level-specific composition. New mechanics should extend these shared systems rather than add competing implementations or level-number branches.

Stable puzzle and device IDs are save-breaking data. Any new mutable runtime state must serialize, validate, restore safely, and have round-trip and invalid-snapshot coverage. Puzzle actions must remain deterministic under fixed-step simulation and solvable by solo play unless the source explicitly makes co-op convenient rather than required.

The current Pygame world implementation also owns environment, encounter and camera integration. Cross-module communication should use explicit runtime events and public APIs rather than reaching into another module's private state.

> Consolidated on 2026-12-20 from 3 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [Environmental Puzzle Runtime](#environmental-puzzle-runtime) — `docs/level-design/PUZZLE_RUNTIME.md`
- [Authored Puzzle State Solver](#authored-puzzle-state-solver) — `docs/level-design/PUZZLE_SOLVER.md`
- [Tide Trials API](#tide-trials-api) — `docs/level-design/TIDE_TRIALS_API.md`

---

## Environmental Puzzle Runtime

*Source: `docs/level-design/PUZZLE_RUNTIME.md`*

This document describes the puzzle systems used by campaign levels 1–21 and the boundary between working runtime behaviour and planned simulation work.

### Player controls

| Action | Player 1 | Player 2 |
|---|---|---|
| Interact with a nearby device | E | Numpad 0 |
| Sonar pulse | Q | Numpad . |
| Seedshot (fire a living seed pod) | X / F | Enter |
| Whistle call | C | Numpad * |
| Low-pulse call | V | Numpad + |
| Contact call | B | Numpad − |

Interactions, sonar pulses and all three Orca Voice calls trigger on a per-player key-down edge. Seedshot uses the existing projectile control; it does not add a separate button. Whistle uses C / Numpad *, low pulse uses V / Numpad +, and contact call uses B / Numpad −. All three calls are also available on the touch-control bar. In Anemone Gardens, whistle temporarily attracts the nearest in-range glowfish school to the caller; after the short call window, the school resumes its authored route. Low pulse briefly displaces nearby flyer, clownfish, angelfish and lanternfish enemies away from the caller without damage; larger enemies and bosses are unaffected. Contact call rallies nearby companions to follow the caller and produces a partner response in co-op. Data-authored Orca Voice harmony gates require two distinct players to emit the configured two different calls within the gate's bounded window; an authored solo fallback device opens the same optional output when only one player is active.

### Ecosystem puzzle slice: Anemone Gardens

Anemone Gardens includes an optional glowfish grotto route. Once the school is within whistle range, stand beside the creature-only pressure plate and whistle. The school follows the caller for its authored eight-second call window; if it reaches the plate and occupies it for 500 ms, the plate latches and opens the upper grotto gate. After the call window expires, the school resumes its data-authored route. The hidden cache beyond the gate is optional and can be found with sonar.

This first F-06 slice reuses the existing school, whistle, route, pressure-plate and gate primitives. It adds no persistent creature state: school position and call-follow time reset with the level, while the latched plate uses the existing puzzle snapshot rules. Broader predator/prey interactions and additional attractor/repeller behaviours remain future F-06 work.

### Runtime architecture

`PuzzleSystem` also supports optional `ecosystemFields` alongside school definitions. Each school may declare explicit `responseTags`; the evaluator applies deterministic, capped acceleration to matching schools, with device-backed `source_id` activation and solid-geometry occlusion. Field acceleration is integrated into the existing route/follow velocity, then subjected to the existing school speed cap and obstacle checks. Schools without response tags are unaffected. `field_immune` is exclusive and disables all field responses. This remains an acceleration layer only: route selection, whistle call ownership/expiry, lure completion, collision avoidance, bounds recovery, plate occupancy and save data remain owned by the existing school runtime. No campaign field instances are authored by this integration slice.


- `src/worlds/puzzle-data.js` defines per-level devices, required states, sequences, currents, light paths and scripted creature routes.
- `src/worlds/PuzzleSystem.js` owns interaction range, device state, sequence logic, sonar reveal and positional `puzzle.sonarTarget` events for hidden-device and relayed-receiver returns, per-player whistle, low-pulse and contact-call input edges/cooldowns and short-lived call rings, non-damaging low-pulse displacement for nearby small fish, transient data-authored whistle attraction for glowfish schools with range-limited caller following and route resumption, companion rallying and co-op partner response cues, validated `listensTo` devices with range/prerequisite/device-cooldown checks, current forces, bounded water-volume transitions and buoyancy, sustained pressure fields, magnetic polarity/field forces, condition-driven kelp growth/retraction, swept projectile hits on data-authored shootable devices, timer-bound coral growth platforms, soft player entanglement, current-responsive kelp sway, glowfish route movement, creature companion commands, external receiver state, data-authored guardian station interactions, visual feedback, and state validation.
- src/worlds/PuzzleSolver.js is a test/development-only bounded state planner for F-07. It advances candidate actions through PuzzleSystem and LightBeamSystem, including light receiver synchronization. Its simulated actor is positioned at each selected mechanism; this is a mechanism-state proof, not a proof of player traversal, hazard avoidance, browser presentation or co-op acceptance. See docs/level-design/PUZZLE_SYSTEMS.md. Kelp growth stages are saved and validated; transient player contacts and flow vectors reset on restore. Zone 3 adds bounded acoustic surface responses, absorbing-wall occlusion, resonant relay routing and timed visual echo traces while retaining the existing hidden-device reveal. Sonar surfaces use stone, hollow, absorbing, crystal and soft material profiles with bounded reflectivity, attenuation and trace duration; transmission attenuates hidden-device and relay reveals, while material traces use line patterns and endpoint glyphs in addition to colour. Zone 4 adds bounded follow/wait/assist companions with explicit activate-task allowlists, command ownership, safe-distance recovery and snapshot persistence. Obstacle-aware navigation and species-specific behaviour remain pending.
- `src/worlds/LightBeamSystem.js` traces data-authored sources through state-oriented mirrors, refracting prisms, solid platform rectangles, authored movable shadow blockers and receivers. Sources marked `harmful: true` create visible, damaging beam segments; beam contact uses player bounds and the ordinary invulnerability/damage event path. Pushable devices opt into shadow casting with `blocksLight: true`; their current world-space bounds are included in each trace. Receivers also serve as sentry sensors, so a correctly aligned mirror can route a statue-eye beam onto a sensor. Prism outputs branch into authored relative angles with per-branch colour/intensity; colour-specific receivers reject mismatches. Branches are deterministic and bounded by a per-network segment cap. Existing mirror-only networks retain their original behaviour.
- `src/worlds/WorldSystem.js` starts/resets the puzzle and light network with the level, updates both each simulation step, synchronizes authored and growth-driven kelp collision gates without activating a gate inside an occupied player or spawn area, gates boss spawning and level completion, and serializes puzzle state.
- `src/worlds/LevelRenderer.js` renders devices, shape-coded expanding call waves (a single solid ring for LOW PULSE and a double dashed ring for WHISTLE), Seedshot target rings and temporary coral shelves, beam segments, current arrows, water surfaces and status labels, pressure-field direction/status cues, magnetic coil/field/relic feedback, animated kelp growth and flow-bent fronds, glowfish, a sealed exit, and the objective/progress HUD.
- `src/worlds/levels.js` uses each authored 4,800px layout directly for all 21 regular campaign levels; there is no remaining legacy expansion path for the main campaign.

Levels 10–21 now have data-authored puzzle definitions and use their individual 4,800px layouts directly.

Puzzle state is included in world save snapshots. Snapshot validation checks the puzzle ID, device IDs/types, state values, sequence progress and completion consistency. Voice cooldowns, expanding call rings and temporary school attraction are transient and reset on level start/restore; listener activation uses the existing saved device state. Level 2's optional garden resonator is gated by the blue anemone and does not appear in the required objective list. Seedshot retraction timers are saved and range-validated with the activated device; legacy snapshots without timer data restore temporary shootable buds as dormant so an old save cannot leave a permanent growth platform. A legacy save without a puzzle field starts the new puzzle in its initial state; it cannot complete the level until the new objective is solved. New optional magnetic devices, objects and plates use explicit restore defaults so saves made before the Zone 2 addition remain loadable; unfinished saves remain unfinished, and already-completed saves stay completed.


### Boss stations and phase hooks — P1

Levels 12, 15, 18 and 21 author a `bossStation` with a stable ID, matching boss ID, world-space position, interaction radius, vulnerability-window duration, shared cooldown, allowed combat states and minimum safe-window duration. The station becomes available only after the level puzzle is complete and the matching boss has spawned. `EncounterSystem.getBossCombatState()` exposes a derived `recovery`, `windup`, `telegraph`, `dashing` or `defeated` state; `boss.combatStateChanged` announces transitions. A station may be activated only during its authored safe state (`recovery` in the four campaign encounters), and the weak-point exposure is capped to the boss's remaining recovery time. The window closes immediately when the boss leaves recovery, preventing hits during an attack telegraph or dash. Any co-op player may activate it; the first activation owns the event's `actorIndex`, while exposure and cooldown are shared. Station activation emits `boss.stationActivated` and `boss.weakpointExposed`; closure emits `boss.weakpointClosed`. Station visuals distinguish waiting for recovery, ready, exposed and recharging. Boss damage crossing half health emits `boss.phaseChanged` with previous/current phase and health; the existing encounter snapshot stores boss health and phase. Combat state and station exposure/cooldown are derived or encounter-local and reset safely on restore.

### Dynamic water levels and sustained pressure fields — P1

Puzzle definitions may author up to eight bounded `waterVolumes` and eight bounded `pressureFields`. A water volume declares its rectangle, initial `surfaceY`, optional valve/phase-gated `activeSurfaceY`, transition speed, buoyancy, drag and an explicit pushable-object allowlist. The surface eases toward its active or inactive target at a bounded rate; submerged players and allowlisted pushables receive upward buoyancy and water drag. The current surface is included in puzzle snapshots and validated against the volume bounds. Buoyancy velocity is transient and resets on restore, while object positions and the waterline persist. The renderer shows the water surface, fill and text cues for LOW WATER, HIGH WATER, WATER RISING and WATER FALLING.

A pressure field declares a bounded rectangle, a force vector, optional strength, an optional device/phase prerequisite, and an explicit allowlist of pressure-reactive pushables. Players inside receive a continuous bounded acceleration; listed objects receive damped, bounded movement through the existing pressure-object motion path. Closing the controlling valve stops new acceleration immediately. Field geometry and directional arrows remain visible with PRESSURE FLOW / PRESSURE SEALED labels. Sustained fields are separate from one-shot pressure emitters and relays.

Levels 14, 16 and 18 author water volumes; Levels 16 and 18 also author sustained pressure fields. Level 16's water basin buoyantly affects only its pressure core. Level 14's three explicitly authored ice floes opt into a separate bounded rigid-body-lite model: current and player impulses add linear/angular velocity, water volumes apply buoyancy and drag, floes collide with solid platform rectangles and one another, and authored bounds/recovery stops prevent loss. Floe positions and orientation persist; linear/angular velocity resets on restore. Rotated artwork uses axis-aligned collision bounds, and this is not a general-purpose rigid-body or fluid solver.

### Pressure manipulation — Zone 6

Levels 16–18 may author up to 12 pressure emitters and 16 linked pressure relays. Each emitter references a toggle/activate controller and defines its origin, normalized direction, range, cone angle, strength, warning interval and cooldown. Activating the controller schedules a visible PRESSURE WARNING cone before the burst fires. Players in the cone receive a bounded velocity impulse; only explicitly listed pushable devices marked `pressureReactive: true` can also be propelled. A relay inside its parent emitter cone redirects a scaled impulse along its own authored direction. Object impulse velocity is transient, damped each update and clamped to the object's authored bounds. A `puzzle.pressureWarning` event precedes the `puzzle.pressureBurst` event; the latter reports the source, direction, cone and affected-target counts. `WorldSystem` forwards burst events to `EncounterSystem.applyPressureBurst`, which briefly stuns and knocks back enemies inside the cone. The Hadal Sovereign is explicitly pressure-interruptible: a burst must overlap its active dash telegraph and come from inside the emitter cone to cancel the charge; cancellation clears dash velocity and enforces a 0.9–1.8 second attack recovery before another pattern can begin. A burst cannot cancel a dash already launched or a telegraph outside its cone. Warning, burst, cooldown and object velocity are transient and cleared on restore; object positions and controller state use the existing puzzle snapshot. This is separate from sustained currents and periodic SURGE/QUIET phases. Platform collision for pressure-driven objects remains unimplemented.

### Thermal / temperature fields — P2

A puzzle may author up to eight bounded `thermalFields`. Each field adds a signed temperature offset (−100 to +100) at a point while its optional phase/device condition is active. Overlapping fields combine and the resulting temperature is clamped. Fields render as outlined hot or cold volumes with a label and signed temperature; they are data-driven and do not require level-number branches.

Up to sixteen `thermalControls` may bind an external activate/toggle device to a field temperature at that device's authored position. A heat control activates at or above `activateAt` and releases below `releaseAt`; a cold control activates at or below `activateAt` and releases above `releaseAt`. The two thresholds must be ordered to provide hysteresis and prevent state flicker. Threshold outputs update normal device state and therefore use the existing puzzle save/restore contract.

A field may set `maxExposureMs` and `recoveryMs` to issue a co-op-slot-specific warning after continuous player exposure exceeds its safe window. Leaving the field reduces accumulated exposure over the authored recovery interval and emits a recovery event. Turning a field off also clears its exposure tracking. Exposure timers are transient and reset on load; they do not inflict damage or persist across saves. Level 15's aurora frost relay responds to its cold pocket; Level 17's smoker relay responds to the phase-gated hot plume while the cooling flow provides an alternate safe route. This mechanic supplies bounded environmental feedback and device control, not a general heat-transfer, temperature-propagation or player-health simulation.

### Current entity groups — P2

A current may opt into authored `entityGroups` by listing their stable IDs in `entityGroupIds`. Groups can contain glowfish schools, companion creatures and explicitly bounded pushable puzzle entities. Each member has an optional mass (0.25–4) and drag (0–3); current displacement is damped by both and capped by the field's optional `entityMaxSpeed`. Members must have authored movement bounds, and an optional member recovery point must lie inside those bounds. If a grouped entity is already outside its bounds, it is returned to its recovery/spawn point before the current is applied.

Current `exclusionZones` are rectangles in which grouped entities receive no drift, allowing designers to preserve refuges and interaction pockets. When a current specifies `entityGroupIds`, only pushables in those selected groups are affected by that current; legacy currents without group selectors retain their previous pushable-object behaviour. Player acceleration and surf coaching are unchanged. Group motion is transient and uses existing entity positions/save state; no force accumulator or general rigid-body simulation is implied.

### Creature cooperation — Zone 4

Levels 10–12 can author one companion each. Interact near the creature to cycle follow → wait → assist. Assist moves only toward the next authored activate-device task, checks that device's prerequisites and sequence gate, and emits the same device-changed event as player interaction. The companion follows its owning player, stays inside authored bounds, routes around authored obstacle rectangles, and returns to its recovery point if separation exceeds its configured limit. Companion mode, position, task index and owner are saved; older snapshots without companion data initialize at the authored spawn in follow mode. Companion assistance is optional: the existing required puzzle chain remains player-solvable. Glowfish schools can also author a one-shot activated lure, obstacle-aware route navigation, bounded current steering and a safe recovery basin. Lure progress and school positions are saved; older snapshots initialize schools at their authored spawn. School movement is capped and bounded so a lure or current cannot scatter a school permanently.

### Cooperative puzzle roles

A level may author up to eight `cooperativeGroups`, each with two distinct role plates assigned to player slots 0 and 1. The group output activates only while every assigned player is physically occupying their own role plate; two players on one plate cannot satisfy two roles. If fewer active player slots than roles are available (including when a partner disconnects or is unavailable), the group instead requires its authored `soloFallbackDeviceId` switch. The output is an external activate device and emits `puzzle.cooperativeGroupActivated` or `puzzle.cooperativeGroupReleased` with the selected mode. Role occupancy is live/transient and cleared on restore or slot removal; the fallback switch is ordinary puzzle state and is saved, so solo progress remains shared and persistent. Groups are optional unless their output is explicitly included in `required`; Level 21's duet cache is not part of the campaign completion chain.

### Implemented level mechanics

| Level | Runtime behaviour |
|---|---|
| 1 — The Living Reef | Five persistent coral/shell/anemone activators gate the reef exit. |
| 2 — Anemone Gardens | Three anemones must be activated in order; a scripted glowfish school advances along the route; the lantern unlocks after the sequence. |
| 3 — Heart of the Reef | Three independently activated reef hearts gate the boss arena and exit. |
| 4 — Forgotten Entrance | A polarity coil attracts a marked iron relic into its linked forecourt cradle; that cradle unlocks the first mirror. Three rotatable mirrors then redirect independent light sources into three receivers; solid platforms occlude rays. |
| 5 — Flooded Archives | Opening the west current valve enables a repelling field that moves a marked iron relic into its linked cradle; this unlocks the east waterwheel sluice. Existing currents then help carry the separate stone weight into its pressure cradle. |
| 6 — Colossus Sanctuary | A magnetic core is attracted into a western cradle; this unlocks a separate repeller that carries it to an eastern cradle. The eastern cradle unlocks the observatory mirror, which must light the Colossus prism alongside the sanctuary weight plate and two engine valves. |
| 7 — Echo Caverns | Existing Q reveal is extended with sharp stone and resonant hollow signatures; a movable crystal relays sonar around an absorbing-rock dead zone to linked receivers. |
| 8 — Vent Labyrinth | Acoustic surface signatures help map hidden vent channels; the existing baffles, regulator and periodic phases route the three vent lanes. |
| 9 — Rift Below | A resonant crystal relays sonar beneath the absorbing wall to reveal the hidden Current Anchor; all three persistent anchors still gate the boss arena and exit. |
| 10 — Tangled Forest | A root-bud sequence and rotatable kelp fan retract a grown root gate; a conditional current bends and speeds a second kelp tangle, which gently slows players until they swim clear. |
| 11 — Spore Gardens | Three ordered spore bells, a crosswind fan, frond toggle and scripted glowfish route wake the central bloom. |
| 12 — Kelp Cathedral | Tide routing, a three-bell spore sequence and a linked seed-stone pressure cradle restore the root pillars and gate the Kelp Guardian. |
| 13 — Frozen Labyrinth | The shore mirror feeds a two-way prism; cyan and amber branches must reach separate receivers before the blue cavern mirror can be aligned. Sonar reveals the later frost receiver. |
| 14 — Drifting Ice Fields | Three separate pushable floes ride individually enabled current lanes into their own linked moorings; each crossing valve also raises its bounded basin waterline with buoyancy/drag feedback; an optional upper-route mirror and prism split cyan/amber beams into matching receivers. |
| 15 — Aurora Vault | Sonar reveals an archive receiver; three aurora beacons are activated in order, then a traced prism-wheel reflection must light the vault prism to open the Ice Leviathan arena. |
| 16 — Pressure Stations | The north station valve releases a burst and raises a bounded basin that gently floats the allowlisted pressure core; the sponge-gallery controller opens a sustained directional pressure field, while the deflector, sonar receiver and transit controls complete the route. |
| 17 — Black Smoker Fields | After aligning the western baffle, the smoker burst valve propels the marked basalt core into its linked cradle; the repeating SURGE/QUIET current provides a second sustained force. |
| 18 — Abyssal Engine | The pressure coil fires an upward burst into an overhead relay, raises the bounded intake waterline and opens a sustained lift field; a second gated crossflow field assists the engine route, while sonar, currents and traced mirror paths still gate restart. |
| 19 — Rune Fjords | A sonar-revealed sky rune completes an ordered three-rune sequence; the fjord gate must reflect its source into the fjord prism. |
| 20 — Roots of Yggdrasil | Two independently linked root weights are carried by separate current lanes to their own cradles; hidden runes and a traced World Tree mirror light the root prism. |
| 21 — Ragnarok Sanctum | A three-rune sequence, a current-driven root anchor and a sonar-revealed aurora seal lead to a traced sanctum-wheel reflection that lights the final prism and opens the Frost Jötunn arena; an optional two-role duet cache has a persistent solo-switch fallback. |

### Current implementation boundaries

The following are real runtime behaviours:
- Current zones apply directional acceleration to players, retain legacy pushable-object movement, and can opt into bounded authored entity groups containing glowfish schools, companion creatures and selected pushable objects. Grouped motion uses per-member mass/drag, speed caps, obstacle checks, exclusion zones and recovery points.
- P1 dynamic water volumes move between bounded authored surface heights, apply buoyancy and drag to submerged players and explicitly allowlisted pushables, render text/shape water-state cues, and persist the current waterline with validation. Sustained pressure fields apply bounded vector acceleration inside authored rectangles to players and explicitly allowlisted pressure-reactive objects; closing the controller immediately stops further acceleration. These are not full fluid or rigid-body simulations.
- Kelp fields grow or retract toward a condition-driven target at a bounded rate. A grown field may create a solid gate only when no active player or planned level spawn overlaps its gate rectangle; retracting fields remove the collision gate before it can trap an occupant. Overlapping players receive bounded exponential velocity damping rather than a hard snare, and one enter/leave event is emitted per contact. Active currents and sustained pressure fields bend the rendered fronds and modestly accelerate growth. Growth stages are included in puzzle snapshots and validated; legacy snapshots default to the authored initial stage, while contact and flow state are transient. This is a local plant-field mechanic, not a general vegetation or rigid-body simulation.
- Data-authored periodic phases advance deterministically, gate current conditions, show a world-space SURGE/QUIET indicator and persist elapsed phase time in puzzle snapshots. Level 17 currently advances and persists its phase but has no reviewed world-space cue; keep this as an explicit presentation acceptance gap until rendering and visual tests land.
- Data-authored pressure emitters fire a bounded directional impulse when their toggle/activate controller changes from off to on. Players and explicitly allowlisted `pressureReactive: true` pushables inside the emitter cone receive the impulse; pushable velocity is damped and clamped to authored bounds. A short warning window emits `puzzle.pressureWarning` before the impulse; `puzzle.pressureBurst` reports affected-target counts after firing. Per-emitter cooldown prevents rapid retriggers. Burst velocity, warning and cooldown are transient and clear on restore; object positions remain in the normal puzzle snapshot.
- Step-position objects change their world position when interacted with and their state is saved.
- Magnetic coils use the existing Interact action to cycle off/attract/repel. A magnetic field moves only its explicitly listed, `magnetic: true` pushable objects, applies a bounded radial force with distance falloff, respects object bounds and device prerequisites, and updates linked pressure plates in the same simulation tick. The field controller state and object positions use the existing puzzle snapshot format. Fields may additionally declare `affectsPlayers: true` with an empty `objectIds` list; rune polarity then applies bounded radial acceleration to every player actor in range, with inward attraction or outward repulsion, distance falloff and velocity caps. The field remains gated by its authored prerequisites and is transient physics rather than saved velocity.
- Devices can declare exact state prerequisites on other devices; blocked interactions emit a contextual puzzle hint instead of changing state. Frozen Labyrinth uses this to require both mirrors before its hidden receiver, then the receiver before the final aurora mirror.
- Levels 4, 6, 13, 15, 18, 19, 20 and 21 trace actual source rays through state-driven mirrors using vector reflection; platform rectangles occlude rays, and receiver activation is fed back into puzzle state so mirror orientation alone cannot satisfy the objective.
- The glowfish school moves along a scripted route as the anemone sequence progresses.
- Sonar uses five bounded material profiles: stone returns a sharp trace, hollow surfaces ring, absorbing material damps and normally blocks the pulse, crystal returns a faceted signature, and soft sediment produces a muffled signature. Authored `reflectivity`, `attenuation`, `echoDurationMs` and `blocksEcho` overrides are range/type validated. Transmission compounds across intersected surfaces; hidden-device and relay reveal windows scale with received strength and ignore signals below a minimum threshold. Trace line patterns and endpoint shapes distinguish signatures without relying on colour. Surfaces are capped at 64, relays at 16 with up to 8 receivers each, and live traces at 256.
- Optional acoustic memory chambers are data-authored per puzzle as `acousticMemory` definitions. A sonar pulse is recorded only when its origin is inside the chamber bounds; each bounded record stores the world-space origin, player slot, timestamp, range and up to the configured number of in-bounds surface echoes. The shared buffer keeps only the most recent 2–5 pulses. At the authored console, Interact replays the captured pulses in order as expanding wavefronts and dashed echo traces, with panned synthesized sonar pings; Interact again cancels playback. Replay uses copied trace data only: it does not call live sonar propagation, reveal ordinary devices, activate receivers, damage actors or emit a second `player.sonarPulse`. A solution may require specific material surface IDs, a minimum pulse count and distinct origins separated by a configured distance; success briefly reveals one authored hidden `memoryLocked` activate device, which the player must still interact with. The Level 7 Echo Caverns cache is optional and is excluded from `required`. Recording and playback are transient and clear on level start/restore; only the cache's normal puzzle-device state is saved. Co-op pulses share the same bounded chamber buffer while retaining each player's origin and slot. The runtime validates chamber bounds, console, pulse/trace limits, required surfaces, reveal target and solution thresholds before use.
- After solving the main puzzle on boss levels 3, 6 and 9, sonar exposes the boss core for a short authored window. Levels 12, 15, 18 and 21 instead require players to activate their authored guardian station after solving the room.
- Puzzle completion prevents further interaction with puzzle devices, so a solved mechanism cannot accidentally be undone. On Levels 12, 15, 18 and 21, the separate guardian station remains interactable.

The following are intentionally not claimed as complete:
- Ordinary step-position weights still use simple swim-pushing and authored stops. Only explicitly configured ice floes opt into bounded linear/angular motion, buoyancy, platform/floe collision and recovery; rotated floe art uses axis-aligned collision bounds, not general rigid-body stacking.
- Currents do not affect creatures implicitly: a school or companion participates only when included in a current's explicitly selected entity group. Dynamic water levels are implemented only for explicitly authored bounded water volumes; a general fluid simulation is not present.
- Periodic phases are deterministic repeating windows. They can gate authored thermal fields and dynamic water/pressure fields, but do not simulate continuous heat transfer or a general fluid model. Zone 6 pressure bursts add short impulses; bounded sustained pressure and water volumes are separately authored.
- Pressure-reactive object movement is bounded and damped but is not full rigid-body physics; platform collision, stacking, buoyancy and mass are not simulated. The Hadal Sovereign has a tested pressure-burst telegraph interrupt; generalized phase-aware boss attack hooks and safe recovery windows remain future work.
- Glowfish are scripted route followers, not independently steerable creature AI.
- Real reflected, occluded light tracing is implemented for every campaign level that previously used authored beam segments. Future mirror rooms should use `lightNetwork` definitions and external receiver devices rather than decorative line segments. Sentinel sources may set `harmful: true` and a bounded `hazardWidth`; their beam remains visible with a distinct eye marker, damages each player independently, and stops at solid platforms or `blocksLight` pushables. The optional W-2 example is authored in Level 4's Sunken Ruins route; its sensor is optional and does not gate campaign completion.
- Pressure plates count distinct occupants in their sensor area. They can accept players, pushable objects, live enemies, authored glowfish schools and companion creatures; each actor category is opt-in (`acceptPlayer`, `acceptPushable`, `acceptEnemies`, `acceptCreatures`). Object occupants can be restricted to one linked ID or a list of IDs and filtered by object tags. `requiredCount` controls activation, while optional `releaseCount` (1 through `requiredCount`) provides edge hysteresis: an active plate remains active while occupancy stays above the release threshold. Optional continuous `holdMs` dwell time must elapse before activation, resets if the activation threshold is lost, and persists with plate state through save/restore. Optional `latch: true` records the first successful activation permanently for the active puzzle, even after its linked object leaves; use it for sequential objectives such as transferring one core between multiple cradles. A latched plate remains recorded through save/restore. Plates emit `puzzle.plateActivated` and `puzzle.plateReleased` only on state transitions and render their live occupancy count. Enemy sensors ignore defeated enemies. These remain authored overlap sensors, not general rigid-body mass/weight simulation; bosses, projectiles and un-authored ambient creatures are not sensor occupants.
- Bosses at the end of Levels 3, 6 and 9 retain their timed sonar weak-point window. Levels 12, 15, 18 and 21 use data-authored guardian stations: after the room puzzle is complete, a player must move within the station's authored radius and press Interact. Activation opens the boss weak-point window and emits `boss.stationActivated` plus `boss.weakpointExposed`; the station has a shared co-op cooldown and renders ready, active and recharging feedback. The station window and cooldown are encounter-local and reset closed on save restore, so loading never grants a free damage window. `EncounterSystem` emits `boss.phaseChanged` when damage crosses the half-health threshold; boss health and phase remain part of the encounter snapshot. The station is an interaction/vulnerability controller, not a complete boss attack scheduler: general per-world attack phases, safe combat recovery windows and broader co-op encounter tuning remain outstanding.

When extending these systems, implement the complete loop: input/interaction, world simulation, visual feedback, recovery/reset, save validation, and automated tests. Keep each new mechanic data-driven so designers can compose it without adding level-specific branches to `WorldSystem`.

### Light refraction — Zone 5 runtime

The shared tracer supports authored prism nodes with two-to-four outputs. Each output specifies an angle relative to the incoming ray, a colour, and an optional intensity multiplier. Each branch independently checks mirrors, solid platform occlusion and receivers. A receiver may require one colour or accept any colour. Cyan receivers also render three parallel bars and amber receivers a diamond-and-dot mark, so the two wavelengths remain distinguishable without relying on hue alone. Prism branches are bounded by a default 64-segment budget (maximum 128), so malformed networks cannot create unbounded work. This runtime primitive is used by the Level 13 shore tutorial, an optional Level 14 side challenge, and the Level 15 Aurora Vault capstone. Level 14's optional branch requires the authored mirror's target orientation, then splits the beam into cyan and amber rays for matching receivers. Its mirror and external receiver states are save-compatible, and none are included in the mandatory floe objective.

### Gravity wells — Nordic campaign and bonus stages

A puzzle may define a bounded magneticFields list controlled by polarity devices (0 dormant, 1 attract, 2 repel). Every field has a stable ID, controller, world-space centre, radius, strength, optional when prerequisite and explicit objectIds allowlist. Allowlisted object targets must be pushable, magnetic move devices with authored bounds. A field may additionally set affectsPlayers: true and use an empty object allowlist.

Player fields apply radial acceleration with linear distance falloff and an optional inner stopRadius. Forces from all active fields are summed per player and capped at 260 world units/s² before updating velocity; player velocity remains clamped to the standard horizontal/vertical limits. Player actors are processed independently, and the normal player physics step resolves platform contact. No player force accumulator is saved.

Object fields apply conservative radial displacement with the same falloff and polarity rules. Overlapping fields are summed per object and share a 16-world-unit per-tick displacement cap. Movement is split into deterministic substeps of at most eight world units, resolved per axis against the supplied platform rectangles. Solid platforms block movement in all directions; one-way platforms block only downward crossings and snap the object to the platform top. Authored object bounds and the linked stop/plate state are retained. Field prerequisites are checked every simulation tick, so a closed prerequisite disables force immediately.

Polarity and object positions use the existing validated puzzle snapshot. Force accumulators and player/object velocities are transient and are not restored. The Nordic campaign uses player fields in Levels 19–21, two object-routing wells for the separate Level 20 root weights, and a final root-anchor well in Level 21. The Seven Echoes and The Convergence continue to use object-routing wells. Gravity does not affect enemies, companions or projectiles and does not interrupt guardian attacks; Level 21's recovery-gated guardian station remains the boss vulnerability mechanism.


### F-07 authored puzzle solver

The initial Tide Trials slice is an offline/test-only solver. It searches device actions against the existing runtime rather than keeping a separate implementation of device rules. It advances sequence and prerequisite logic, hidden-device sonar reveals, Seedshot hits, Orca Voice listeners, pushable objects, momentary and latching pressure plates, phase windows and external light receivers. The solver searches live mirror orientations against the receiver tracer. Search is bounded by state, depth, push-frame and wait limits; a limit result must not be reported as proof of unsolvability.

The solver permits abstract travel between devices, so it only proves that the authored mechanism state can be completed under its action model. It does not establish that the player can physically reach every device, avoid all hazards, satisfy enemy-only plate occupancy, or complete the puzzle in a browser. Use docs/level-design/PUZZLE_SYSTEMS.md for the supported action model, result semantics and next F-07 slices.


### F-07 daily Tide Trials

The Tide Trials main-menu screen generates three offline challenges from the UTC date. The daily seed is stable across timezones; Easy, Medium and Hard use deterministic template variants themed across the seven realms. Each generated configuration is a normal PuzzleSystem definition and is solved by the same bounded PuzzleSolver used for authored-catalogue regression coverage.

The generator rejects candidates that fail layout validation or fall outside the tier's solver-action interval. The fixed arena validator checks dimensions, device IDs and bounds, device/platform and device/hazard intersections, unintended device overlaps, required/sequence references, safe spawn/exit positions and supporting platforms. The current templates author no hazards. Share codes encode a version, unsigned seed and tier and recreate the same challenge without a server.

Tide Trials launch through the normal WorldSystem simulation in a separate arena. Completion does not award campaign progression or overwrite campaign saves. The pause menu omits Save Game while a daily arena is active. The UI offers daily tier cards, share-code entry and a completion screen that displays the code. See docs/level-design/PUZZLE_SYSTEMS.md for the generator API.

Automated tests, build, CI and browser/co-op acceptance remain pending; implementation status must remain verification pending until those gates are recorded.


### W-3 bioluminescence

Deep Sea Trench levels 7–9 may author a visual-only `bioluminescence` profile. The runtime rebuilds a bounded source list from living player lanterns, up to eight authored glowfish/crystal/sponge lights, and active Seedshot projectiles acting as moving glow-spores. Two source slots are reserved for living co-op players before scenery lights; the total source budget is twelve and radii/ambient opacity are clamped.

A reusable logical-resolution darkness mask cuts soft visibility windows using deterministic visibility polygons. Solid platform rectangles occlude the light; platforms marked `blocksLight: false` do not. The mask resets its blend mode each frame and uses the game's logical canvas dimensions so high-DPI backing-store scaling does not stretch it. Unlit hazard rectangles are redrawn as faint outlines, retaining a shape cue independent of colour.

The system is presentation-only: it does not alter collision, hazard activation, sonar, puzzle state or save data. Levels outside the authored Deep Sea Trench profile do not receive a darkness overlay. Focused tests cover occlusion, source caps, co-op light priority and repeated/high-DPI mask rendering; browser performance, accessibility and solo/co-op visual acceptance remain outstanding.


### W-4 kelp anchors and slingshot release

Puzzle profiles may author up to twelve `anchors`, each with a unique id, world-space point, grab radius, launch speed and optional normalized fallback direction. Holding the Interact control while within an anchor radius attaches that player to the kelp stalk; the player is held at the anchor point and current forces are suppressed. Releasing Interact launches the player along the sum of active current vectors covering the anchor, falling back to the authored direction (or the player's facing) when no current is active. Launch speed is bounded by the anchor schema and the runtime velocity limits.

Anchor ownership is per actor index, so co-op players can hold separate anchors independently. The mechanic emits `player.kelpAnchorGrabbed` and `player.kelpAnchorReleased`; visible stalk cues show HOLD INTERACT / RELEASE INTERACT. Anchor holds and launch impulses are transient: they are not serialized, and physics reset/recovery clears stale holds. Levels 10–12 author the first Kelp Forest route anchors; other levels remain unaffected.

Focused tests cover current resistance, flow-aligned bounded release, per-player co-op ownership, invalid authored values, physics pinning, and campaign-level scope. Collision feel, fall/death recovery in browser, save/restore, touch/accessibility prompts and solo/co-op acceptance remain outstanding.

---

## Authored Puzzle State Solver

*Source: `docs/level-design/PUZZLE_SOLVER.md`*

**Feature:** F-07 — Tide Trials  
**Slice:** 1 — bounded solver for existing authored puzzles  
**Runtime:** Test/development tool only; it is not called by the game loop.

### Purpose

src/worlds/PuzzleSolver.js searches for a sequence of device actions that completes a data-authored puzzle. Each candidate plan is advanced through the real PuzzleSystem update loop. The shared LightBeamSystem is also updated so mirror orientation and receiver state are part of the proof rather than being treated as decorative output.

The first slice is deliberately a state-level mechanism solver. It allows the simulated player to move directly to a selected mechanism. Push actions still advance the runtime's pushable-object, current, magnetic, water, pressure-plate and light-receiver updates, but the solver does not prove that a human player can swim safely from one mechanism to the next.

### Usage

\`\`\`js
import { solvePuzzle, replayPuzzleSolution } from '../../src/worlds/PuzzleSolver.js';
import { createLevel } from '../../src/worlds/levels.js';

const level = createLevel(1);
const result = solvePuzzle(level.puzzle, {
  collisionRects: level.platforms,
  maxStates: 50000,
  maxDepth: 64
});

if (!result.solved) {
  console.error(result.reason, result.missingRequired);
} else {
  const replay = replayPuzzleSolution(level.puzzle, result.actions, {
    collisionRects: level.platforms
  });
  if (!replay.solved) throw new Error('Solver plan did not replay');
  console.log(result.length, result.actions);
}
\`\`\`

solvePuzzle(config, options) returns:

- solved and verified: the final PuzzleSystem state reached its authored required state.
- actions and length: a replayable abstract action plan and its action count.
- expanded, visited and deepest: bounded-search diagnostics.
- reason: no-solution, depth-limit or search-limit when no plan is returned.

replayPuzzleSolution(config, actions, options) replays a returned plan in a fresh runtime instance and reports whether the puzzle completed.

### Simulated action model

| Action | Runtime operation |
|---|---|
| interact | Releases prior controls, positions the test actor at the device and presses Interact. Hidden devices are sonar-scanned first. |
| push | Applies bounded player contact against a pushable device until its authored stop state is reached or the push-frame limit is exhausted. |
| seedshot | Simulates a projectile hit against an authored shootable device. |
| call | Emits the authored whistle, low-pulse or contact call at the listener/school. |
| stand | Positions the test actor on an accepting pressure plate for its authored hold duration. |
| wait | Advances the deterministic runtime in bounded sub-steps for phase, creature or temporary-device progression. |

Device prerequisites, sequence order, momentary/latching plate occupancy, magnetic/pressure/current updates and external light receivers are evaluated by the existing runtime. When one linked object must visit several required cradles in sequence, a plate authored with `latch: true` records each visit and the solver plans the intermediate stop states. The solver does not maintain a second copy of the puzzle rules.

### Search bounds and determinism

Defaults are:

| Limit | Default |
|---|---:|
| Expanded states | 50,000 |
| Abstract action depth | 64 |
| Frames per push action | 120 |
| One wait action | 8,000 ms |

The search is bounded. A search-limit or depth-limit result is not proof that a puzzle is unsolvable. Run the same authored configuration with the same limits to get deterministic state transitions and action ordering.

The action count is not elapsed gameplay time: a push or stand action can advance multiple simulation frames, and travel between controls is abstracted.

### What this proof does not cover

This slice is not a full playability or daily-puzzle fairness proof:

- Player travel between mechanisms is abstracted; swimming routes, collision with level geometry, hazards and softlocks are not path-searched.
- Pressure-plate enemy occupancy is not simulated; the test actor is a single player. Solo fallback devices are included when authored.
- Browser presentation, player feedback, audio, accessibility and co-op acceptance are not tested by this solver.
- The solver does not generate Tide Trials, select templates, seed a daily challenge, rank difficulty or publish share codes.
- A runtime-simulated solution does not replace manual browser acceptance.

The 29 authored puzzle definitions (21 campaign, seven Echo Trials and The Convergence) are included in the F-07 solver test file. The Node test suite is the gate for those catalogue checks; consult the GitHub Actions run for the exact commit before treating the test as passed.

### Daily Tide Trials generation

The generated daily feature is implemented in src/worlds/TideTrials.js; see docs/level-design/PUZZLE_SYSTEMS.md for its public API. The main menu and pause menu expose three tiers, a compact playable arena and share-code entry. UTC date hashing is timezone-independent; each tier derives a deterministic stream from the shared date seed. The current templates use prerequisite switches, ordered resonators, pushable objects and persistent pressure plates across seven realm themes. Each candidate passes generated-layout validation and the real bounded solver before the UI offers it. Tier solution lengths are constrained to 2–5, 3–7 and 3–9 actions respectively. Share codes encode the format version, seed and tier and reconstruct the challenge offline.

The current layout validator uses a fixed safe arena and rejects out-of-bounds devices, unintended device overlaps, device/platform or device/hazard intersections, unsafe spawn/exit positions and unsupported endpoints. The generator currently authors no hazards; the hazard rule is retained so future templates cannot silently introduce unsafe geometry.

**Implementation status:** Runtime and regression coverage are present. Automated tests, syntax checks, build, GitHub Actions and browser/co-op acceptance remain pending. A solver proof is still a mechanism-state proof; the player must be able to reach and complete each challenge in the browser before F-07 can be marked Done.

No server is required by the F-07 design.

---

## Tide Trials API

*Source: `docs/level-design/TIDE_TRIALS_API.md`*

**Feature:** F-07 — Tide Trials  
**Module:** src/worlds/TideTrials.js  
**Runtime:** Offline, deterministic generation. No server or network request is used.

### Generate today's challenges

~~~js
import { generateDailyTideTrials } from '../../src/worlds/TideTrials.js';

const trials = generateDailyTideTrials();
// trials.easy, trials.medium, trials.hard
~~~

The date is interpreted in UTC. Pass an explicit YYYY-MM-DD string for deterministic tests, replay tools or a date preview:

~~~js
const trials = generateDailyTideTrials('2026-12-07');
~~~

### Generate one tier or reproduce a share code

~~~js
import {
  generateTideTrial,
  generateTideTrialFromShareCode
} from '../../src/worlds/TideTrials.js';

const hard = generateTideTrial({ date: '2026-12-07', tier: 'hard' });
const sameChallenge = generateTideTrialFromShareCode(hard.shareCode);
~~~

A share code contains the format version, unsigned seed and tier (for example TT1-SEED-H). It is self-contained and works offline. A future format can use a new version prefix without changing the meaning of existing codes. The composed game runtime exposes startTideTrial(trial) to launch a generated result in the standalone arena without changing campaign progression or portable campaign saves.

### Returned challenge

Each result contains:
- seed, date, tier, realm, templateId and variant.
- puzzle: a normal data-authored PuzzleSystem configuration.
- layout: bounded platform, hazard, start and exit geometry.
- solution.actions and solution.length: a plan found by solvePuzzle through the real runtime; verified and replayed are true only after a fresh PuzzleSystem instance independently completes it.
- shareCode: the seed+tier reproduction code.

### Validation and fairness bounds

validateTideTrialLayout(config, layout) checks the generated playfield before solving: fixed dimensions, unique device IDs, device bounds, device/platform and device/hazard intersections, unintended device overlaps, safe start/exit positions, meaningful separation and nearby supporting platforms.

Every generated candidate must also be solved by solvePuzzle within bounded search limits and satisfy its tier's solution-length interval:
- Easy: 2–5 actions.
- Medium: 3–7 actions.
- Hard: 3–9 actions.

A generator error is explicit; it never silently publishes an unvalidated or unproven candidate. The templates are small authored compositions of existing toggle, activate, sequence, pushable-object and latching-plate primitives.

### Determinism

The UTC date is hashed into a stable unsigned 32-bit seed. Each tier derives its own deterministic stream from that shared daily seed. The generator does not read local time for challenge identity, use Math.random, persist state, or fetch remote data. Supplying the same seed and tier recreates the same realm, template variant, puzzle, layout and solver plan.


### Pygame parity

The Pygame port mirrors the same tier templates, realm selection and variant stream, 960×840 safe arena, floor/start/exit geometry, device prerequisites, ordered resonator sequence, pushable Echo Core and latching cradle objectives. The Python generator validates the authored template and arena before solving.

The Pygame solver performs a bounded breadth-first search over the supported Tide Trial action model. Its returned actions are replayed in a fresh TideTrialPuzzle instance; a challenge is not returned unless both the search and independent runtime replay complete. The same 2–5 / 3–7 / 3–9 action bounds are enforced for easy, medium and hard.

Pygame keeps devices and share_code aliases for its renderer/save/UI call sites while also returning puzzle, layout, template_id, solution, and the JavaScript-style shareCode field. Seed, realm, variant and share-code generation use the same unsigned 32-bit hash/xorshift stream as the browser implementation.
