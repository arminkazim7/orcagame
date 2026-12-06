# Environmental Puzzle Runtime

This document describes the puzzle systems used by campaign levels 1–21 and the boundary between working runtime behaviour and planned simulation work.

## Player controls

| Action | Player 1 | Player 2 |
|---|---|---|
| Interact with a nearby device | E | Numpad 0 |
| Sonar pulse | Q | Numpad . |

Interactions trigger once per key press. Hold/release is tracked separately per player.

## Runtime architecture

- `src/worlds/puzzle-data.js` defines per-level devices, required states, sequences, currents, light paths and scripted creature routes.
- `src/worlds/PuzzleSystem.js` owns interaction range, device state, sequence logic, sonar reveal, current forces, bounded water-volume transitions and buoyancy, sustained pressure fields, magnetic polarity/field forces, glowfish route movement, creature companion commands, external receiver state, data-authored guardian station interactions, visual feedback, and state validation. Zone 3 adds bounded acoustic surface responses, absorbing-wall occlusion, resonant relay routing and timed visual echo traces while retaining the existing hidden-device reveal. Zone 4 adds bounded follow/wait/assist companions with explicit activate-task allowlists, command ownership, safe-distance recovery and snapshot persistence. Obstacle-aware navigation and species-specific behaviour remain pending.
- `src/worlds/LightBeamSystem.js` traces data-authored sources through state-oriented mirrors, refracting prisms, solid platform rectangles and receivers. Prism outputs branch into authored relative angles with per-branch colour/intensity; colour-specific receivers reject mismatches. Branches are deterministic and bounded by a per-network segment cap. Existing mirror-only networks retain their original behaviour.
- `src/worlds/WorldSystem.js` starts/resets the puzzle and light network with the level, updates both each simulation step, gates boss spawning and level completion, and serializes puzzle state.
- `src/worlds/LevelRenderer.js` renders devices, beam segments, current arrows, water surfaces and status labels, pressure-field direction/status cues, magnetic coil/field/relic feedback, glowfish, a sealed exit, and the objective/progress HUD.
- `src/worlds/levels.js` uses each authored 4,800px layout directly for all 21 regular campaign levels; there is no remaining legacy expansion path for the main campaign.

Levels 10–21 now have data-authored puzzle definitions and use their individual 4,800px layouts directly.

Puzzle state is included in world save snapshots. Snapshot validation checks the puzzle ID, device IDs/types, state values, sequence progress and completion consistency. A legacy save without a puzzle field starts the new puzzle in its initial state; it cannot complete the level until the new objective is solved. New optional magnetic devices, objects and plates use explicit restore defaults so saves made before the Zone 2 addition remain loadable; unfinished saves remain unfinished, and already-completed saves stay completed.


## Boss stations and phase hooks — P1

Levels 12, 15, 18 and 21 author a `bossStation` with a stable ID, matching boss ID, world-space position, interaction radius, vulnerability-window duration, shared cooldown, allowed combat states and minimum safe-window duration. The station becomes available only after the level puzzle is complete and the matching boss has spawned. `EncounterSystem.getBossCombatState()` exposes a derived `recovery`, `windup`, `telegraph`, `dashing` or `defeated` state; `boss.combatStateChanged` announces transitions. A station may be activated only during its authored safe state (`recovery` in the four campaign encounters), and the weak-point exposure is capped to the boss's remaining recovery time. The window closes immediately when the boss leaves recovery, preventing hits during an attack telegraph or dash. Any co-op player may activate it; the first activation owns the event's `actorIndex`, while exposure and cooldown are shared. Station activation emits `boss.stationActivated` and `boss.weakpointExposed`; closure emits `boss.weakpointClosed`. Station visuals distinguish waiting for recovery, ready, exposed and recharging. Boss damage crossing half health emits `boss.phaseChanged` with previous/current phase and health; the existing encounter snapshot stores boss health and phase. Combat state and station exposure/cooldown are derived or encounter-local and reset safely on restore.

## Dynamic water levels and sustained pressure fields — P1

Puzzle definitions may author up to eight bounded `waterVolumes` and eight bounded `pressureFields`. A water volume declares its rectangle, initial `surfaceY`, optional valve/phase-gated `activeSurfaceY`, transition speed, buoyancy, drag and an explicit pushable-object allowlist. The surface eases toward its active or inactive target at a bounded rate; submerged players and allowlisted pushables receive upward buoyancy and water drag. The current surface is included in puzzle snapshots and validated against the volume bounds. Buoyancy velocity is transient and resets on restore, while object positions and the waterline persist. The renderer shows the water surface, fill and text cues for LOW WATER, HIGH WATER, WATER RISING and WATER FALLING.

A pressure field declares a bounded rectangle, a force vector, optional strength, an optional device/phase prerequisite, and an explicit allowlist of pressure-reactive pushables. Players inside receive a continuous bounded acceleration; listed objects receive damped, bounded movement through the existing pressure-object motion path. Closing the controlling valve stops new acceleration immediately. Field geometry and directional arrows remain visible with PRESSURE FLOW / PRESSURE SEALED labels. Sustained fields are separate from one-shot pressure emitters and relays.

Levels 14, 16 and 18 author water volumes; Levels 16 and 18 also author sustained pressure fields. Level 16's water basin buoyantly affects only its pressure core. These are bounded environmental forces, not full fluid simulation: no water surface collision, fluid displacement, object stacking or platform collision is implied. Safe transitions rely on authored surface bounds, force caps, damping and existing object movement bounds.

## Pressure manipulation — Zone 6

Levels 16–18 may author up to 12 pressure emitters and 16 linked pressure relays. Each emitter references a toggle/activate controller and defines its origin, normalized direction, range, cone angle, strength, warning interval and cooldown. Activating the controller schedules a visible PRESSURE WARNING cone before the burst fires. Players in the cone receive a bounded velocity impulse; only explicitly listed pushable devices marked `pressureReactive: true` can also be propelled. A relay inside its parent emitter cone redirects a scaled impulse along its own authored direction. Object impulse velocity is transient, damped each update and clamped to the object's authored bounds. A `puzzle.pressureWarning` event precedes the `puzzle.pressureBurst` event; the latter reports the source, direction, cone and affected-target counts. `WorldSystem` forwards burst events to `EncounterSystem.applyPressureBurst`, which briefly stuns and knocks back enemies inside the cone. The Hadal Sovereign is explicitly pressure-interruptible: a burst must overlap its active dash telegraph and come from inside the emitter cone to cancel the charge; cancellation clears dash velocity and enforces a 0.9–1.8 second attack recovery before another pattern can begin. A burst cannot cancel a dash already launched or a telegraph outside its cone. Warning, burst, cooldown and object velocity are transient and cleared on restore; object positions and controller state use the existing puzzle snapshot. This is separate from sustained currents and periodic SURGE/QUIET phases. Platform collision for pressure-driven objects remains unimplemented.

## Thermal / temperature fields — P2

A puzzle may author up to eight bounded `thermalFields`. Each field adds a signed temperature offset (−100 to +100) at a point while its optional phase/device condition is active. Overlapping fields combine and the resulting temperature is clamped. Fields render as outlined hot or cold volumes with a label and signed temperature; they are data-driven and do not require level-number branches.

Up to sixteen `thermalControls` may bind an external activate/toggle device to a field temperature at that device's authored position. A heat control activates at or above `activateAt` and releases below `releaseAt`; a cold control activates at or below `activateAt` and releases above `releaseAt`. The two thresholds must be ordered to provide hysteresis and prevent state flicker. Threshold outputs update normal device state and therefore use the existing puzzle save/restore contract.

A field may set `maxExposureMs` and `recoveryMs` to issue a co-op-slot-specific warning after continuous player exposure exceeds its safe window. Leaving the field reduces accumulated exposure over the authored recovery interval and emits a recovery event. Exposure timers are transient and reset on load; they do not inflict damage or persist across saves. This mechanic supplies bounded environmental feedback and device control, not a general heat-transfer, temperature-propagation or player-health simulation.

## Current entity groups — P2

A current may opt into authored `entityGroups` by listing their stable IDs in `entityGroupIds`. Groups can contain glowfish schools, companion creatures and explicitly bounded pushable puzzle entities. Each member has an optional mass (0.25–4) and drag (0–3); current displacement is damped by both and capped by the field's optional `entityMaxSpeed`. Members must have authored movement bounds, and an optional member recovery point must lie inside those bounds. If a grouped entity is already outside its bounds, it is returned to its recovery/spawn point before the current is applied.

Current `exclusionZones` are rectangles in which grouped entities receive no drift, allowing designers to preserve refuges and interaction pockets. When a current specifies `entityGroupIds`, only pushables in those selected groups are affected by that current; legacy currents without group selectors retain their previous pushable-object behaviour. Player acceleration and surf coaching are unchanged. Group motion is transient and uses existing entity positions/save state; no force accumulator or general rigid-body simulation is implied.

## Creature cooperation — Zone 4

Levels 10–12 can author one companion each. Interact near the creature to cycle follow → wait → assist. Assist moves only toward the next authored activate-device task, checks that device's prerequisites and sequence gate, and emits the same device-changed event as player interaction. The companion follows its owning player, stays inside authored bounds, routes around authored obstacle rectangles, and returns to its recovery point if separation exceeds its configured limit. Companion mode, position, task index and owner are saved; older snapshots without companion data initialize at the authored spawn in follow mode. Companion assistance is optional: the existing required puzzle chain remains player-solvable. Glowfish schools can also author a one-shot activated lure, obstacle-aware route navigation, bounded current steering and a safe recovery basin. Lure progress and school positions are saved; older snapshots initialize schools at their authored spawn. School movement is capped and bounded so a lure or current cannot scatter a school permanently.

## Implemented level mechanics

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
| 10 — Tangled Forest | A root-bud sequence, rotatable kelp fan and conditional current route open the forest gate. |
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
| 21 — Ragnarok Sanctum | A three-rune sequence, a current-driven root anchor and a sonar-revealed aurora seal lead to a traced sanctum-wheel reflection that lights the final prism and opens the Frost Jötunn arena. |

## Current implementation boundaries

The following are real runtime behaviours:
- Current zones apply directional acceleration to players, retain legacy pushable-object movement, and can opt into bounded authored entity groups containing glowfish schools, companion creatures and selected pushable objects. Grouped motion uses per-member mass/drag, speed caps, obstacle checks, exclusion zones and recovery points.
- P1 dynamic water volumes move between bounded authored surface heights, apply buoyancy and drag to submerged players and explicitly allowlisted pushables, render text/shape water-state cues, and persist the current waterline with validation. Sustained pressure fields apply bounded vector acceleration inside authored rectangles to players and explicitly allowlisted pressure-reactive objects; closing the controller immediately stops further acceleration. These are not full fluid or rigid-body simulations.
- Data-authored periodic phases advance deterministically, gate current conditions, show a world-space SURGE/QUIET indicator and persist elapsed phase time in puzzle snapshots.
- Data-authored pressure emitters fire a bounded directional impulse when their toggle/activate controller changes from off to on. Players and explicitly allowlisted `pressureReactive: true` pushables inside the emitter cone receive the impulse; pushable velocity is damped and clamped to authored bounds. A short warning window emits `puzzle.pressureWarning` before the impulse; `puzzle.pressureBurst` reports affected-target counts after firing. Per-emitter cooldown prevents rapid retriggers. Burst velocity, warning and cooldown are transient and clear on restore; object positions remain in the normal puzzle snapshot.
- Step-position objects change their world position when interacted with and their state is saved.
- Magnetic coils use the existing Interact action to cycle off/attract/repel. A magnetic field moves only its explicitly listed, `magnetic: true` pushable objects, applies a bounded radial force with distance falloff, respects object bounds and device prerequisites, and updates linked pressure plates in the same simulation tick. The field controller state and object positions use the existing puzzle snapshot format. Fields may additionally declare `affectsPlayers: true` with an empty `objectIds` list; rune polarity then applies bounded radial acceleration to every player actor in range, with inward attraction or outward repulsion, distance falloff and velocity caps. The field remains gated by its authored prerequisites and is transient physics rather than saved velocity.
- Devices can declare exact state prerequisites on other devices; blocked interactions emit a contextual puzzle hint instead of changing state. Frozen Labyrinth uses this to require both mirrors before its hidden receiver, then the receiver before the final aurora mirror.
- Levels 4, 6, 13, 15, 18, 19, 20 and 21 trace actual source rays through state-driven mirrors using vector reflection; platform rectangles occlude rays, and receiver activation is fed back into puzzle state so mirror orientation alone cannot satisfy the objective.
- The glowfish school moves along a scripted route as the anemone sequence progresses.
- Hidden sonar devices appear temporarily when a pulse reaches them. Acoustic surface data is capped at 64 surfaces per level, relay graphs at 16 relays with 8 receivers each, and live echo traces at 256 so repeated pulses cannot grow the render workload without bound.
- After solving the main puzzle on boss levels 3, 6 and 9, sonar exposes the boss core for a short authored window. Levels 12, 15, 18 and 21 instead require players to activate their authored guardian station after solving the room.
- Puzzle completion prevents further interaction with puzzle devices, so a solved mechanism cannot accidentally be undone. On Levels 12, 15, 18 and 21, the separate guardian station remains interactable.

The following are intentionally not claimed as complete:
- Step-position weights now support simple swim-pushing and current-driven movement between authored bounds/stops. They are not yet full rigid-body objects with platform collision, inertia, stacking or general object-to-object physics.
- Currents do not affect creatures implicitly: a school or companion participates only when included in a current's explicitly selected entity group. Dynamic water levels are implemented only for explicitly authored bounded water volumes; a general fluid simulation is not present.
- Periodic phases are deterministic repeating windows. They can gate authored thermal fields and dynamic water/pressure fields, but do not simulate continuous heat transfer or a general fluid model. Zone 6 pressure bursts add short impulses; bounded sustained pressure and water volumes are separately authored.
- Pressure-reactive object movement is bounded and damped but is not full rigid-body physics; platform collision, stacking, buoyancy and mass are not simulated. The Hadal Sovereign has a tested pressure-burst telegraph interrupt; generalized phase-aware boss attack hooks and safe recovery windows remain future work.
- Glowfish are scripted route followers, not independently steerable creature AI.
- Real reflected, occluded light tracing is implemented for every campaign level that previously used authored beam segments. Future mirror rooms should use `lightNetwork` definitions and external receiver devices rather than decorative line segments.
- Pressure plates count distinct occupants in their sensor area. They can accept players, pushable objects, or both; optionally restrict objects to one linked ID or a list of IDs; filter by object tags; and require a configured number of simultaneous occupants. Player IDs are tracked per co-op slot, so a two-player plate releases when either player leaves. Optional continuous dwell timers require the threshold to remain satisfied before activation, reset immediately when occupancy drops, and persist through save/restore. The plate renders its live occupancy count. This is still an authored sensor over players and configured puzzle objects, not a general rigid-body mass/weight simulation; edge hysteresis and enemy/creature sensing remain future extensions.
- Bosses at the end of Levels 3, 6 and 9 retain their timed sonar weak-point window. Levels 12, 15, 18 and 21 use data-authored guardian stations: after the room puzzle is complete, a player must move within the station's authored radius and press Interact. Activation opens the boss weak-point window and emits `boss.stationActivated` plus `boss.weakpointExposed`; the station has a shared co-op cooldown and renders ready, active and recharging feedback. The station window and cooldown are encounter-local and reset closed on save restore, so loading never grants a free damage window. `EncounterSystem` emits `boss.phaseChanged` when damage crosses the half-health threshold; boss health and phase remain part of the encounter snapshot. The station is an interaction/vulnerability controller, not a complete boss attack scheduler: general per-world attack phases, safe combat recovery windows and broader co-op encounter tuning remain outstanding.

When extending these systems, implement the complete loop: input/interaction, world simulation, visual feedback, recovery/reset, save validation, and automated tests. Keep each new mechanic data-driven so designers can compose it without adding level-specific branches to `WorldSystem`.

## Light refraction — Zone 5 runtime

The shared tracer supports authored prism nodes with two-to-four outputs. Each output specifies an angle relative to the incoming ray, a colour, and an optional intensity multiplier. Each branch independently checks mirrors, solid platform occlusion and receivers. A receiver may require one colour or accept any colour. Cyan receivers also render three parallel bars and amber receivers a diamond-and-dot mark, so the two wavelengths remain distinguishable without relying on hue alone. Prism branches are bounded by a default 64-segment budget (maximum 128), so malformed networks cannot create unbounded work. This runtime primitive is used by the Level 13 shore tutorial, an optional Level 14 side challenge, and the Level 15 Aurora Vault capstone. Level 14's optional branch requires the authored mirror's target orientation, then splits the beam into cyan and amber rays for matching receivers. Its mirror and external receiver states are save-compatible, and none are included in the mandatory floe objective.

## Gravity-well bonus-stage integration

The Seven Echoes and The Convergence reuse the existing polarity / magnetic-field runtime as their object-routing implementation of gravity wells. A puzzle may define:

- a `polarity` device that cycles through dormant (`0`), attract (`1`) and repel (`2`);
- a `magneticFields` entry with a stable ID, controller device ID, world-space centre, radius, strength, optional `when` prerequisite and explicit `objectIds` allowlist;
- each allowlisted target as a `pushable: true`, `magnetic: true` move device with authored bounds and stops.

The field applies deterministic radial movement with distance falloff. Attraction stops at the authored inner stop radius; repulsion moves away from the field centre. Targets remain within their authored movement bounds and continue to update their linked stop/plate state. Field prerequisites are evaluated from the puzzle state each update. Polarity and object positions are covered by the existing puzzle snapshot; the field itself has no separately persisted force accumulator.

This integration is intentionally object-only. It does not change player gravity, apply gravity to enemies or companions, provide platform-aware collision for field-driven objects, or interrupt guardian attacks. Those remain separate features requiring their own runtime contracts and tests.
