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
- `src/worlds/PuzzleSystem.js` owns interaction range, device state, sequence logic, sonar reveal, current forces, glowfish route movement, visual feedback, and state validation.
- `src/worlds/WorldSystem.js` starts/resets the puzzle with the level, updates it each simulation step, gates boss spawning and level completion, and serializes puzzle state.
- `src/worlds/LevelRenderer.js` renders devices, beam segments, current arrows, glowfish, a sealed exit, and the objective/progress HUD.
- `src/worlds/levels.js` uses each authored 4,800px layout directly for all 21 regular campaign levels; the legacy five-section expansion is no longer used for those levels.

Puzzle state is included in world save snapshots. Snapshot validation checks the puzzle ID, device IDs/types, state values, sequence progress and completion consistency. A legacy save without a puzzle field starts the new puzzle in its initial state; it cannot complete the level until the new objective is solved.

## Implemented level mechanics

| Level | Runtime behaviour |
|---|---|
| 1 — The Living Reef | Five persistent coral/shell/anemone activators gate the reef exit. |
| 2 — Anemone Gardens | Three anemones must be activated in order; a scripted glowfish school advances along the route; the lantern unlocks after the sequence. |
| 3 — Heart of the Reef | Three independently activated reef hearts gate the boss arena and exit. |
| 4 — Forgotten Entrance | Three rotatable devices align authored beam segments; the exit opens only at the target orientations. |
| 5 — Flooded Archives | Three sluice toggles enable directional current zones; currents carry a pushable stone weight into a linked pressure cradle. The lift/exit requires both the final weight stop and the cradle sensor. |
| 6 — Colossus Sanctuary | A swim-pushable weight must rest on its linked pressure plate; a rotatable mirror/beam and two engine valves complete the boss gate. |
| 7 — Echo Caverns | Q sonar reveals nearby hidden receivers; each receiver can then be activated and its state persists. |
| 8 — Vent Labyrinth | Rotatable baffles and a crystal regulator enable directional current zones; the target orientations gate the exit. |
| 9 — Rift Below | Three persistent anchors gate the boss arena and exit. |
| 10 — Tangled Forest | Living root activator and two valves enable conditional currents; the passage heart completes the route. |
| 11 — Spore Gardens | Ordered bloom sequence enables current lanes; a rotatable conduit completes the objective. |
| 12 — Kelp Cathedral | Three root activators and a rotatable, beam-feedback conduit gate the Kelp Guardian. |
| 13 — Frozen Labyrinth | Three rotatable ice mirrors align authored beam-feedback segments. |
| 14 — Drifting Ice Fields | Conditional currents move a pushable ice core into its linked plate; a deflector completes the gate. |
| 15 — Aurora Vault | Three beacons and a rotatable prism wheel gate the Ice Leviathan. |
| 16 — Pressure Stations | Three toggles enable separate directional current fields; a relief wheel completes the puzzle. |
| 17 — Black Smoker Fields | Sonar reveals two receivers; the first enables a current that carries a pushable basalt core into a linked cradle. |
| 18 — Abyssal Engine | Echo activation, pressure toggle, light-coil rotation/beam feedback and engine-heart activation gate the Hadal Sovereign. |
| 19 — Rune Fjords | Ordered rune activations and a rotatable gate align an authored beam. |
| 20 — Roots of Yggdrasil | One valve enables currents for two independently pushable weights and their linked plates. |
| 21 — Ragnarok Sanctum | Sonar reveals a hidden mark; two further marks and a rotatable beam wheel gate the Frost Jotunn. |

## Current implementation boundaries

The following are real runtime behaviours:
- Current zones apply directional acceleration to players while they overlap an active volume.
- Step-position objects change their world position when interacted with and their state is saved.
- Beam segments change brightness when their associated rotatable device reaches the target orientation.
- The glowfish school moves along a scripted route as the anemone sequence progresses.
- Hidden sonar devices appear temporarily when a pulse reaches them.
- After solving the main puzzle on boss levels 3, 6 and 9, sonar exposes the boss core for a short authored window. The HUD shows whether the core is exposed or shielded.
- Puzzle completion prevents further interaction, so a solved mechanism cannot accidentally be undone.

The following are intentionally not claimed as complete:
- Step-position weights now support simple swim-pushing and current-driven movement between authored bounds/stops. They are not yet full rigid-body objects with platform collision, inertia, stacking or general object-to-object physics.
- Currents do not transport puzzle objects or creatures and do not simulate dynamic water levels.
- Glowfish are scripted route followers, not independently steerable creature AI.
- Light segments are authored visual links, not ray-traced reflections with occlusion.
- Linked-object pressure plates detect configured pushable weights in their sensor area. General collision-based pressure/weight sensors for arbitrary objects and players are not yet available.
- Bosses at the end of Levels 3, 6, 9, 12, 15, 18 and 21 have a timed sonar weak-point window after the main puzzle is solved. Sonar exposes the core briefly; projectiles are absorbed while the boss shield is closed. This is a timed vulnerability window, not a full station-driven multi-phase boss fight.

When extending these systems, implement the complete loop: input/interaction, world simulation, visual feedback, recovery/reset, save validation, and automated tests. Keep each new mechanic data-driven so designers can compose it without adding level-specific branches to `WorldSystem`.


## Remaining-world coverage and boundaries

The data-driven puzzle catalogue now covers all 21 regular campaign levels. Levels 10–21 reuse the current device vocabulary and the individually authored 4,800px layouts. Their level-by-level design rationale, spatial plans, optional secrets and puzzle chains are in [REMAINING_LEVELS_10_21.md](./REMAINING_LEVELS_10_21.md).

Future systems discovered during this design pass are tracked separately in [MECHANIC_BACKLOG.md](./MECHANIC_BACKLOG.md). In particular, do not treat dynamic water levels, ice-specific physics, temperature simulation, general rigid-body collision, creature lure AI, geometric light reflection, generalized sensors or multi-stage boss phases as implemented.
