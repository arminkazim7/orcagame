# Remaining Campaign Worlds — Levels 10–21

This brief completes the regular 21-level campaign using the four remaining worlds. Each level uses a 4,800px authored layout and a data-driven puzzle definition. The concepts intentionally use the currently implemented interaction vocabulary: activate, toggle, rotate, move/push, linked pressure plate, current field, sonar reveal, authored beam feedback, sequence, and timed boss-core exposure.

No level below depends on dynamic water levels, ice physics, temperature simulation, free creature steering, true optical ray tracing, pressure simulation, or multi-stage boss AI. Those ideas are captured in `MECHANIC_BACKLOG.md` instead.

## World 4 — Kelp Forest (Levels 10–12)

World fantasy: a living cathedral where root networks, spores and currents behave like a connected ecosystem. The player learns that activating one living node can change the flow through another part of the forest.

### Level 10 — Tangled Forest
**Role:** Discover living root networks and conditional currents.

**Objective:** Wake the spring bulb and open the rootbound passage.

**Spatial composition:** Root Bridge → Spring Clearing → Split-Current Basin → Rootbound Gate. The route branches around a central root mass; the two branches rejoin at the exit heart.

**Puzzle chain:** activate the spring bulb → its current becomes visible and carries the player through the upper channel → open the upper root valve to reverse flow in the middle basin → open the lower valve to power the final channel → activate the passage heart.

**Observation and feedback:** dormant bulbs pulse faintly; activated devices glow; current arrows and player motion make flow direction legible. The final heart remains dark until all three upstream changes are active.

**Optional secret:** follow the weaker branch behind the spring bulb to a hidden life pickup and a root-carved mural.

**Hazards and recovery:** thorn beds are placed outside the first current demonstration. A checkpoint sits at the split before the two-valve chain; valves are reversible.

**Mechanics:** implemented — activate/toggle devices and conditional player current fields. No dynamic plant growth is required.

### Level 11 — Spore Gardens
**Role:** Combine an ordered living sequence with vertical and lateral current changes.

**Objective:** Balance the three spore blooms and turn the garden conduit.

**Spatial composition:** West Spore Bowl → Canopy Shaft → Hollow Garden → Conduit Gallery. The spaces are connected by broad swim passages; the canopy is a vertical shortcut, not a mandatory jump.

**Puzzle chain:** activate west, high, then hollow spore in the visible order suggested by their colour/pulse pattern → the first two blooms enable distinct current fields → rotate the conduit to its target orientation → the garden gate opens.

**Observation and feedback:** the activated blooms glow in sequence; current arrows show the enabled flow lanes; the three blooms have distinct silhouettes and a repeated colour rhythm. Wrong sequence input resets the sequence without losing the player's position.

**Optional secret:** an unlit side pocket contains a collectible behind a dormant bloom.

**Hazards and recovery:** enemies patrol the outer perimeter rather than the narrow sequence chambers. Checkpoint before the hollow garden; sequence is repeatable.

**Mechanics:** implemented — ordered activation, rotation, conditional current fields. The spore drift is represented by existing current visuals, not particle-fluid simulation.

### Level 12 — Kelp Cathedral
**Role:** Master the world vocabulary and connect living systems to the boss.

**Objective:** Restore three cathedral roots and focus the living conduit.

**Spatial composition:** Fallen Nave → West Root Vault → Central Canopy → East Heart Chamber → Cathedral Arena. The three root chambers are visible from a central landmark, with open swim routes between them.

**Puzzle chain:** activate west, central and east roots in any order → rotate the heart conduit to focus the authored light path → the arena gate opens → during the boss encounter, sonar exposes the Kelp Guardian heart for a short firing window.

**Observation and feedback:** each activated root glows at its own location; the conduit beam brightens only at its target orientation; the arena's sealed root membrane visibly opens after all four requirements.

**Optional secret:** align the conduit before activating the final root to reveal a side alcove with a bonus collectible (the collectible is optional; the gate still uses the required states).

**Hazards and recovery:** avoid placing thorn hazards directly on the root interaction points. Checkpoint before the arena. All roots persist once activated.

**Boss connection:** Kelp Guardian core exposure is the existing timed sonar vulnerability window (2.2 seconds); no additional boss phase is claimed.

**Mechanics:** implemented — activation, rotation, authored beam feedback, boss weak-point window.

## World 5 — Arctic Ice Shelf (Levels 13–15)

World fantasy: a silent frozen maze where ice formations redirect light and currents. Ice is currently scenery and puzzle vocabulary, not a new physics material.

### Level 13 — Frozen Labyrinth
**Role:** Introduce the ice world's optical navigation theme using existing rotatable devices.

**Objective:** Align the three ice mirrors to illuminate the glacier exit.

**Spatial composition:** Ice Shore → Blue-Ice Gallery → Glacier Cavern → Aurora Threshold. Each region is a distinct chamber linked by wide passages; the beams provide a visual line of sight across the spaces.

**Puzzle chain:** rotate the shore mirror → align the blue cavern mirror → align the aurora mirror → the authored beam segments brighten in sequence and the exit unlocks.

**Observation and feedback:** beam segments are visible even when dim; aligned mirrors produce a strong glow and a clear orientation change.

**Optional secret:** a side route behind the first mirror leads to a collectible and an ice-carved expedition marker.

**Hazards and recovery:** hazards sit below the main beam sightlines. Checkpoint at the Blue-Ice Gallery; mirrors can always be rotated again.

**Mechanics:** implemented — four-way rotation and authored beam-state feedback. The beams are not physically traced or reflected.

### Level 14 — Drifting Ice Fields
**Role:** Reuse the pushable-weight and current system in a new spatial arrangement.

**Objective:** Guide the ice core into its pressure nest, then align the far deflector.

**Spatial composition:** Floe Approach → Pressure Nest → Split Drift Channel → Deflector Shelf. The movable core is in a broad basin with room to swim around and push it from either side.

**Puzzle chain:** open the north valve to move the core toward the middle stop → open the south valve to carry it toward the nest → the linked plate detects the core → rotate the ice deflector to its target orientation → the far gate opens.

**Observation and feedback:** the core visibly moves with active currents; the nest glows when occupied; the deflector's beam segment brightens at the correct orientation.

**Optional secret:** a quiet eddy behind the middle floe hides a collectible.

**Hazards and recovery:** no hazard overlaps the core's travel corridor. Bounds keep the core recoverable; a checkpoint is placed before the two valves.

**Mechanics:** implemented — swim-pushable object, authored bounds/stops, conditional currents, linked-object pressure plate, rotation. No ice sliding, friction or buoyancy changes are simulated.

### Level 15 — Aurora Vault
**Role:** Master light routing and environmental activation before the Ice Leviathan.

**Objective:** Light the three aurora beacons and align the prism wheel.

**Spatial composition:** Vault Entry → Low Beacon Hall → Prism Gallery → Crown Beacon → Leviathan Arena. The beacon chambers form a rising spiral around a visible central prism.

**Puzzle chain:** activate low, vault and crown beacons in any order → rotate the prism wheel → the authored beam brightens and the arena unlocks → sonar exposes the Ice Leviathan heart during its timed vulnerability window.

**Observation and feedback:** each beacon glows when activated; the authored beam segment confirms the final prism alignment.

**Optional secret:** activate the crown beacon before the low beacon to reveal a side cache; the main puzzle has no order requirement.

**Hazards and recovery:** keep enemies outside the prism interaction radius. Checkpoint before the arena.

**Boss connection:** Ice Leviathan heart exposure lasts 1.9 seconds after sonar; this reuses the existing boss window system.

**Mechanics:** implemented — activators, rotatable device, authored beam and timed boss exposure.

## World 6 — Hadal Depths (Levels 16–18)

World fantasy: an industrial abyssal engine built around black smokers, pressure stations and ancient machinery. Pressure is communicated through valves, currents and visual feedback; there is no numerical pressure simulation.

### Level 16 — Pressure Stations
**Role:** Teach that multiple valves can create separate, directional flow lanes.

**Objective:** Open three pressure stations and set the relief wheel.

**Spatial composition:** West Station → Counterflow Gallery → Deep Station → Relief Chamber. Each station is visible from a landmark in the central gallery, but reached by a different swim route.

**Puzzle chain:** open west, middle and deep stations → each enables its own current field, with alternating directions → rotate the relief wheel to the target orientation → the relief door opens.

**Observation and feedback:** each valve changes a distinct current-arrow lane; the relief wheel glows when aligned. The player can inspect all three lanes before activating them.

**Optional secret:** a weak countercurrent behind the middle station leads to a collectible.

**Hazards and recovery:** hazards are positioned beside, not inside, the flow lanes. Checkpoint at the central gallery. All valves are reversible.

**Mechanics:** implemented — toggle devices, conditional currents, rotation.

### Level 17 — Black Smoker Fields
**Role:** Combine sonar discovery, current routing and a movable object.

**Objective:** Find the hidden smoker receiver and route the basalt core into its cradle.

**Spatial composition:** Blackwater Entry → Hidden Chimney Field → Basalt Conveyor → East Smoker Shelf. The main route loops back through the conveyor, allowing the player to approach the core from either side.

**Puzzle chain:** sonar reveals the west smoker receiver → activate it to enable the conveyor current → swim-push the basalt core through the authored stops into its linked cradle → sonar reveals and activate the east receiver → the exit opens.

**Observation and feedback:** hidden receivers briefly appear after sonar; the conveyor's arrows activate after the first receiver; the cradle glows when the core is seated.

**Optional secret:** a second sonar pulse in a quiet pocket reveals a collectible cache.

**Hazards and recovery:** telegraph vent hazards with visible plume effects before placing them near the conveyor. The core is bounded and can be pushed back out; checkpoint before the core route.

**Mechanics:** implemented — sonar reveal, activation, current-driven pushable, linked plate. Sonar does not reveal arbitrary world geometry.

### Level 18 — Abyssal Engine
**Role:** Master the Hadal vocabulary and tie the engine to the boss.

**Objective:** Restart the engine by activating its echo coil, pressure coil and light coil.

**Spatial composition:** Engine Intake → Echo Chamber → Pressure Gallery → Light Shaft → Sovereign Arena. The engine is visible in the background from every chamber; each coil changes one part of its silhouette.

**Puzzle chain:** activate the echo coil → open the pressure coil to enable the vertical current → rotate the light coil to align its authored beam → activate the engine heart → sonar exposes the Hadal Sovereign core during combat.

**Observation and feedback:** each completed coil glows at its station; the vertical current provides a readable route to the light shaft; the engine heart glows only after all three systems are aligned.

**Optional secret:** an inactive side coil has a hidden sonar receiver and collectible; it does not block the main objective.

**Hazards and recovery:** place enemies in the intake and outer galleries, not on the coil interaction points. Checkpoint before the engine heart.

**Boss connection:** Hadal Sovereign core exposure lasts 1.7 seconds. This is a timed window, not a station-driven multi-phase fight.

**Mechanics:** implemented — activation, toggle, rotation, current, beam feedback, sonar boss window.

## World 7 — Nordic Realms (Levels 19–21)

World fantasy: an ancient fjord network where runes, world roots and aurora structures connect the seven worlds. This world should feel like a culmination rather than simply a harder ice world.

### Level 19 — Rune Fjords
**Role:** Teach environmental pattern-reading through an ordered rune sequence.

**Objective:** Restore the shore, tide and sky runes, then turn the fjord gate.

**Spatial composition:** Shore Marker → Tide Cavern → Sky Arch → Fjord Gate. The three rune sites are separated by distinct landmarks, with a clear view of the next rune from each chamber.

**Puzzle chain:** activate shore, tide, then sky rune in order → rotate the fjord gate to its target orientation → the authored beam segment brightens and the passage opens.

**Observation and feedback:** the runes pulse in a repeating visual motif that implies their order; correctly activated runes remain visibly lit. An incorrect interaction resets only the sequence.

**Optional secret:** a side chamber contains a fourth decorative rune and a collectible; it is not part of the required sequence.

**Hazards and recovery:** keep combat encounters out of the rune sequence rooms. Checkpoint after the tide rune; sequence can be retried.

**Mechanics:** implemented — ordered activation, rotation, authored beam feedback. No translation or decoding UI is required.

### Level 20 — Roots of Yggdrasil
**Role:** Combine two linked-object pressure puzzles with a shared current control.

**Objective:** Seat both root weights and reconnect the world-root current.

**Spatial composition:** Western Root Chamber → Central Trunk → Eastern Root Chamber → Root Junction. The central trunk is an open hub; both side chambers can be explored in either order.

**Puzzle chain:** open the root valve → use its current fields to help move the west and east root weights to their respective stops → each linked plate activates when its own weight is seated → both plates and the valve together reconnect the root junction.

**Observation and feedback:** each pressure plate glows when its linked weight is seated; the current arrows are visible in both side chambers. The two weights have distinct silhouettes to make their destinations readable.

**Optional secret:** a narrow branch behind the central trunk contains a collectible and a view of the root network.

**Hazards and recovery:** no hazards in the weight travel lanes. Each object has authored bounds; checkpoint at the central trunk. If a weight is moved away, the plate releases and can be reactivated.

**Mechanics:** implemented — two pushable objects, linked pressure plates and conditional current fields. No stacking or general object physics.

### Level 21 — Ragnarok Sanctum
**Role:** Master discovery, sequence-free multi-objective play, beam alignment and the final world boss.

**Objective:** Find the hidden fjord mark, restore the root and aurora marks, and align the sanctum wheel.

**Spatial composition:** Sanctum Threshold → Hidden Mark Alcove → World-Root Nave → Aurora Gallery → Jotunn Arena. A central vista reveals the three marks and the final wheel before the player commits to a route.

**Puzzle chain:** sonar reveals the hidden fjord mark → activate it → activate the world-root and aurora marks in either order → rotate the sanctum wheel to focus the beam → the Jotunn arena opens → sonar exposes the rune heart during combat.

**Observation and feedback:** the hidden mark is hinted at by a faint pulse in the stonework; each activated mark glows at its location; the beam confirms the final alignment.

**Optional secret:** a second hidden receiver in the aurora gallery reveals a lore cache and collectible, not a required switch.

**Hazards and recovery:** keep the hidden mark alcove free of enemy pressure so the sonar clue can be studied. Checkpoint before the arena; all marks persist.

**Boss connection:** Frost Jotunn rune-heart exposure lasts 1.6 seconds using the shared timed sonar window.

**Mechanics:** implemented — sonar reveal, activation, rotation, beam feedback and timed boss window.

## Cross-world pacing and expansion rules

- Kelp Forest: living nodes and conditional currents.
- Arctic Ice Shelf: optical routing and movable cores in current fields; do not imply ice-specific physics.
- Hadal Depths: multi-lane flow, sonar discovery and industrial combinations.
- Nordic Realms: ordered rune reading, multi-object coordination and a final synthesis of existing mechanics.
- Each world adds a new *combination and spatial expression* before requiring any new runtime system.
- Optional secrets may use existing sonar, alternate routes and collectibles; never turn a future mechanic into a mandatory hidden dependency.
- Keep the regular campaign at 21 levels. Bonus Echoes and the final convergence remain separate progression content.
