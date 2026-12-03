# Mechanic Backlog — Future Underwater Systems

This backlog records ideas discovered while designing Levels 10–21. They are proposals, not implemented gameplay. Do not author mandatory puzzle dependencies on these systems until the complete runtime loop, visual/audio feedback, persistence, recovery and tests exist.

## Priority 1 — High-value systemic extensions

### 1. Dynamic water level and chamber flooding
**Gameplay:** open/close sluices to raise or lower water in connected chambers, expose submerged routes, float objects and change creature paths.

**Needed:** water-volume graph per chamber; deterministic level transitions; player/object buoyancy response; underwater camera/visual treatment; save-state validation; safe transition handling.

**Potential use:** Flooded Archives revisit, Arctic meltwater caverns, Hadal pressure stations.

### 2. General rigid-body puzzle objects
**Gameplay:** weights, crates, buoyant pods and stone blocks collide with terrain and one another, settle naturally, roll or float, and activate generic pressure plates.

**Needed:** collision shapes, integration with world collision and current forces, damping/inertia, object-object collision, stable save/restore, recovery bounds and reset affordances.

**Potential use:** multi-weight rooms, counterweights, moving barriers and co-op puzzles.

### 3. Current fields that affect all actors and objects
**Gameplay:** currents carry players, pushable objects and creatures; intersecting fields combine or oppose each other.

**Needed:** shared force application API, per-actor resistance, predictable force composition, visual flow vectors, safe exit from strong currents and deterministic tests.

**Potential use:** kelp drift, black-smoker conveyors, creature escort routes.

### 4. Generalized sensor and logic network
**Gameplay:** plates can detect players, any object, multiple weights, proximity or sustained occupancy; sensors feed doors, lights, lifts and valves.

**Needed:** typed sensor conditions, AND/OR/sequence/timer nodes, debouncing, clear output feedback, cycle protection, snapshot validation and editor-friendly data schema.

**Potential use:** roots of Yggdrasil, temple machinery, co-op weight puzzles.

## Priority 2 — Distinctive world mechanics

### 5. Light propagation and true mirror reflection
**Gameplay:** beams travel through the room, reflect from mirrors, split through prisms, get blocked by objects and activate light-sensitive receivers.

**Needed:** geometric ray/segment tracing, reflection rules, occlusion, receiver overlap, beam visualization and performant recomputation.

**Potential use:** Frozen Labyrinth, Aurora Vault, Nordic sanctums.

### 6. Temperature and thermal-state simulation
**Gameplay:** vents warm or cool regions; ice melts/refreezes; thermal currents open paths or change object state.

**Needed:** localized temperature fields, object/player exposure rules, melt/freeze state machine, visual/audio cues, safe failure states and save compatibility.

**Potential use:** Arctic melt channels, Hadal black smokers.

### 7. Lureable creature behaviour
**Gameplay:** glowfish, eels or small schools follow light, sound or food cues; creatures can carry light, press organic sensors or reveal safe routes.

**Needed:** steering/goal AI, perception radius, attraction/repulsion, path avoidance, stable schooling, interaction feedback and serialization rules.

**Potential use:** Kelp Forest ecology, Deep Sea Trench secrets, escort challenges.

### 8. Sonar propagation and acoustic materials
**Gameplay:** pulses reveal outlines, return echoes from distant rooms, behave differently through soft/hard materials and expose hidden passage topology.

**Needed:** spatial propagation/occlusion model, material response, pulse cooldown/readability, reveal persistence policy and accessibility options.

**Potential use:** Black Smoker Fields, Ragnarok Sanctum, optional secret routes.

## Priority 3 — Combat, co-op and long-term expansion

### 9. Station-driven multi-phase boss encounters
**Gameplay:** each boss has distinct shield nodes or arena stations; solving a station changes its attack pattern and exposes a specific weak point. Bosses remix the world's puzzle vocabulary.

**Needed:** explicit boss phase state machine, phase-specific attack patterns, station-to-boss event contracts, readable telegraphs, damage gating, checkpoint/retry behaviour and save policy.

**Potential use:** all seven world bosses and the seven Echo rematches.

### 10. Co-op-only environmental interactions
**Gameplay:** two players hold separate switches, carry a large object together, create opposing currents or activate linked sensors simultaneously. Solo alternatives should exist where campaign access requires them.

**Needed:** multi-actor sensor contracts, ownership/timeout rules, solo fallback design, split-screen readability and network-independent deterministic tests.

**Potential use:** optional secrets and bonus stages first.

### 11. Moving environmental machinery
**Gameplay:** lifts, rotating chambers, gates, conveyors and moving platforms alter the room topology while the player swims.

**Needed:** kinematic world objects, collision integration, actor carrying, camera support, interruption/recovery and save snapshots.

**Potential use:** Colossus Sanctuary revisits, Hadal Engine, bonus Echoes.

### 12. Reusable environmental puzzle authoring tools
**Gameplay/design:** a validation/editor layer lets designers place devices, currents, beams, objectives and checkpoints without hand-writing fragile object graphs.

**Needed:** schema validation, coordinate preview, device-link diagnostics, unreachable-state checks, puzzle simulation fixtures and a visual authoring workflow.

**Potential use:** campaign expansion beyond 21 levels and faster bonus-stage iteration.

## Definition of done for any new mechanic

1. A player-facing interaction rule that can be learned without a popup riddle.
2. A world-space visual and/or audio response for activation, failure and completion.
3. Recoverable failure; no softlocks or permanently lost puzzle objects.
4. Save/restore and validation for any persistent state.
5. Data-driven configuration reusable across multiple levels.
6. Unit/integration tests covering normal use, edge cases and restoration.
7. At least one prototype level reviewed in-game before the mechanic becomes a required campaign dependency.

## Backlog sequencing recommendation

1. General rigid-body objects and generalized sensors.
2. Shared current-force application for players, objects and creatures.
3. Dynamic water levels.
4. Light propagation and reflection.
5. Lureable creature AI and sonar material propagation.
6. Thermal simulation and moving machinery.
7. Boss phase state machines and advanced co-op interactions.
8. Authoring/validation tools alongside every new data schema.

Prefer mechanics that unlock several new puzzle families over one-off level scripts. Keep the 21-level campaign completable with the currently implemented primitives while these systems are developed.
