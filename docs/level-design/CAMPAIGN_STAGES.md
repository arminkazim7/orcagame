# Campaign stage designs

> Consolidated on 2026-12-20 from 2 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [First Three Worlds — Level Design Plan](#first-three-worlds--level-design-plan) — `docs/level-design/FIRST_THREE_STAGES.md`
- [Remaining Worlds — Level Design Plan](#remaining-worlds--level-design-plan) — `docs/level-design/REMAINING_WORLDS.md`

---

## First Three Worlds — Level Design Plan

*Source: `docs/level-design/FIRST_THREE_STAGES.md`*

**Scope:** Worlds 1–3, campaign Levels 1–9. This is the design authority for the first nine campaign levels. The puzzle-runtime branch implements the shared interaction and progression layer described in the runtime-status section; the remaining simulation gaps are called out explicitly.

### Shared campaign rules

- Every world contains three distinct levels with different spatial compositions and puzzle identities.
- A level is an explorable 2D underwater space in the current game. Design around the actual side-scrolling camera and movement constraints; do not assume free 3D swimming until the player and camera systems support it.
- Use broad navigable water volumes as the mental model, but make the main route depend on visible environmental state changes rather than platform jumps.
- Each level has a primary objective, at least one optional secret, a safe first encounter with its key mechanic, and a clear visual state change when a puzzle step succeeds.
- Avoid fivefold mirrored layout expansion for these authored puzzle levels. Each section must contribute a new spatial or puzzle beat.
- Levels 1–9 use individual 4,800px authored layouts rather than fivefold mirrored expansion. Each has a data-authored puzzle definition and a puzzle-gated exit.

---

## World 1 — Coral Coast
**World identity:** A living reef that responds to the orca. The player learns to read and influence biological systems. Palette and art should feel warm, colourful, welcoming, and increasingly ancient toward the heart of the reef.

**Puzzle vocabulary:** responsive coral, shell organisms, glowing fish, anemone switches, living gates, simple water currents.
**Combined mechanic set — existing mechanics plus proposed addition**

- **Existing:** responsive coral buds and gates; shell organisms; anemone switches; glowing-fish schools; simple, conditionally activated current volumes; persistent puzzle-device states. The runtime already applies basic current forces to players and configured pushable puzzle objects.
- **New addition — Current Surfing (implementation in progress):** an orca inside a surf-enabled current can catch its direction and gain a controllable speed bonus while swimming with the flow. Swimming across or against the flow remains possible, so a current guides rather than takes control away from the player. Flow lanes should carry readable visual streams and lead to shortcuts, higher routes or optional secrets.
- **Removed from the early campaign:** temporary floating Seedshot shelves are not part of the current Levels 1–3 swim-through layout. Keep the route open-water focused; do not reintroduce jump ledges as shortcuts.
- **How they combine:** coral and anemone interactions open or redirect current lanes; the player rides resulting flow to reach the next living mechanism. Glowfish routes may visually echo the flow, but creature movement must not be assumed to receive current forces until that support is implemented.
- **Level rollout:** Level 1 teaches one gentle, wide current after the first coral bloom; Level 2 asks the player to choose and ride between anemone-controlled channels while guiding the school; Level 3 combines alternate current routes with the Tide Heart and a safe, telegraphed Coral Warden vulnerability opportunity.
- **Required implementation changes:** extend current definitions with opt-in surfing parameters; expose the active current vector to each player; let OrcaPhysics apply a direction-aligned swim-speed bonus while preserving counter-steering; clear flow state immediately on leaving a field or changing levels; add current-stream rendering feedback and deterministic tests for entry, exit, aligned/opposed input, overlapping fields and co-op. Keep basic non-surf currents backward-compatible.


#### Level 1 — The Living Reef
**Role:** Introduce the idea that the reef is alive and that the player's actions can change its shape.

**Objective:** Awaken the reef gate by activating three nearby coral growths.

**Spatial composition:**
- **Outer Lagoon:** A broad, safe entry space. Show a closed coral arch in the distance and three dormant coral buds. One bud visibly reacts when the orca approaches or interacts.
- **Shell Nursery:** A side chamber with a shell organism that opens and closes. Its behaviour demonstrates the basic interaction cue and reveals the first coral bud.
- **Reef Channels:** Two connected passages. One is blocked by folded coral; the player discovers a nearby living anemone that opens the coral when activated.
- **Reef Gate:** The three awakened growths visibly connect to the arch. When all three are active, the arch blooms open.

**Puzzle chain:** observe the dormant buds and their matching luminous filaments → activate the easy bud in the Outer Lagoon → follow the illuminated filament into the Shell Nursery and trigger the shell organism → use the opened passage to reach the second bud → activate the anemone in the Reef Channels to unfold the final coral barrier → activate the third bud → return to the now-open Reef Gate.

**Optional secret:** A tucked-away shell bed contains a badge/bonus collectible, revealed by noticing a small trail of bubbles. The secret is discoverable through exploration and sonar; it does not require a floating platform or alternate jump route.

**Hazards/enemies:** Minimal. One slow patrol creature in a side pocket after the player has learned the interaction. Avoid placing damage hazards next to the first puzzle clue.

**Recovery/readability:** Each bud stays activated. If the player leaves an area, its state remains changed. The reef filament remains illuminated to indicate progress.

**Runtime dependencies:** Persistent interactable coral buds, proximity/interaction handling, shell/anemone state, puzzle state persistence, exit gate condition — **core puzzle interaction implemented; see runtime status below for remaining simulation work**. Existing platforms, decorations, enemies and pickups — **implemented**.

#### Level 2 — Anemone Gardens
**Role:** Combine living mechanisms with guiding creatures and reading environmental feedback.

**Objective:** Guide a school of glowfish through three garden basins to illuminate the central reef lantern.

**Spatial composition:**
- **Garden Entrance:** A central dark lantern and three visible feeder channels establish the goal.
- **Blue Basin:** A glowfish school follows a visible food/light lure. The player learns to guide it into a feeder channel by activating a sequence of anemones.
- **Crosscurrent Basin:** Two water channels intersect. Activating the wrong anemone sends the school into a safe loop; changing the current redirects it toward the second feeder.
- **Lantern Hollow:** The final feeder is blocked by closed coral petals. The player opens them by activating two anemones from opposite sides, then guides the fish into the lantern.

**Puzzle chain:** activate the lure in Blue Basin → open the first anemone route → redirect the school at the Crosscurrent Basin → open the paired coral petals at Lantern Hollow → guide the school into the central lantern → the lantern lights and opens the exit.

**Optional secret:** A hidden glowfish breaks away from the school and leads to a secluded collectible nook if followed.

**Hazards/enemies:** Gentle current hazards and one enemy that patrols outside the fish route. Combat must not be able to kill or permanently scatter the puzzle fish.

**Recovery/readability:** Glowfish return to the last safe basin if the player loses track of them. Currents have clear visual flow direction. No timed chase; the player can observe and retry.

**Runtime dependencies:** Creature guidance/AI, current volumes, anemone controls, lantern multi-condition, recoverable creature reset — **new systems required**.

#### Level 3 — Heart of the Reef
**Role:** Master the living reef vocabulary and culminate in the Coral Warden encounter.

**Objective:** Restore the three reef hearts to expose and challenge the Coral Warden.

**Spatial composition:**
- **Outer Heart Ring:** Three radial routes branch from a central sealed heart chamber.
- **Tide Heart:** A current-routing puzzle; awaken two coral fans to direct water through the heart's intake.
- **Glow Heart:** A living-light puzzle; guide glowfish through a coral lattice to illuminate three nodes.
- **Root Heart:** A spatial/living puzzle; move a loose coral seed into a root cradle and activate the surrounding anemones.
- **Warden Arena:** A wide, readable arena with three environmental stations. The Warden's armour opens briefly when the player activates the matching station during its attack recovery.

**Puzzle chain:** complete the Tide, Glow and Root Heart routes in any order → each restored heart sends a visible pulse to the central chamber → central seal opens → boss arena activates. During the boss encounter, repeat the world's three mechanics as readable vulnerability opportunities rather than requiring a long puzzle while under attack.

**Optional secret:** A fourth, hidden reef-heart fragment opens a safe alcove with a high-value collectible; it is not required for the boss.

**Hazards/enemies:** Few enemies in the puzzle branches; boss arena has clearly telegraphed attacks and safe observation windows.

**Recovery/readability:** Each heart remains restored. Boss stations reset independently after each attack cycle; no long re-solve after damage.

**Runtime dependencies:** All Level 1/2 living and current systems, multi-branch objective state, boss vulnerability hooks, puzzle-aware exit/boss gating — **new systems required**. Existing Coral Warden encounter — **implemented**, but environmental station integration — **needs extension**.

---

## World 2 — Sunken Ruins
**World identity:** An ancient submerged archive built around mechanical cause and effect. The player learns to manipulate physical objects and route light/water through interconnected chambers. The palette shifts to sandstone, bronze, and deep blue.

**Puzzle vocabulary:** rotatable statues, movable stone blocks, mirrors/prisms, sluice gates, water channels, pressure plates, ancient glyphs.
**Combined mechanic set — existing mechanics plus proposed addition**

- **Existing:** rotatable guardian statues and mirrors; movable stone blocks and weights; reflected light-beam routes and receivers; sluice gates and water channels; pressure plates; ancient glyphs and mechanical traps.
- **New addition — Magnetic Field Control (implementation in progress):** interact with an authored magnetic coil using the existing interaction control to cycle its polarity through off → attract → repel. Only explicitly marked magnetic pushable objects respond; ordinary stone weights and unrelated devices are unaffected. Each field is data-authored with a controller, centre, radius, strength, optional activation condition and an explicit target-object list.
- **How they combine:** magnetic bronze/iron relics become movable puzzle pieces. Attraction draws a relic into the Level 4 forecourt cradle before the mirror route can be aligned. Repulsion pushes the Level 5 relic against the routed current into a second cradle, unlocking the waterwheel sluice. Level 6 chains attraction into a western cradle with repulsion from a second coil toward an eastern cradle before the observatory mirror unlocks. Existing stone weights remain governed by their current pushable rules.
- **Level rollout:** Level 4 introduces attraction; Level 5 introduces repulsion alongside sluice/current routing; Level 6 requires both polarities in a two-stage transfer.
- **Implemented runtime pieces:** three-state polarity devices, data-authored bounded magnetic fields, explicit magnetic-object whitelists, condition gating, magnetic coil/field/relic rendering, and save migration for newly added optional devices/objects/plates. Fields move only eligible pushable objects and reuse their authored bounds and pressure-plate identity.
- **Remaining verification:** execute the full test, syntax-check and build suites; verify all three routes in a browser and tune movement speed/field radius. Do not describe the mechanic as shipped until those checks and co-op play verification are complete.


#### Level 4 — Forgotten Entrance
**Role:** Teach spatial manipulation and observation through a compact temple approach.

**Objective:** Align three guardian statues to focus sunlight onto the sealed entrance.

**Spatial composition:**
- **Forecourt:** A sealed door, three statues, and a visible beam path etched into the floor/wall.
- **Fallen Gallery:** One statue is partially obstructed by a fallen column; moving the column reveals its rotation handle.
- **Mirror Court:** A movable mirror redirects the beam around a broken section of the original path.
- **Guardian Door:** Three beams converge on a central sun glyph, opening the door.

**Puzzle chain:** use the forecourt coil's attract polarity to draw the marked iron relic into its linked cradle → the cradle unlocks the first statue → inspect the sun glyph and etched beam path → move the fallen column → rotate the first statue toward the mirror court → slide/rotate the mirror to bridge the broken beam path → align the final two statues → activate all three beam receivers → entrance opens.

**Optional secret:** A glyph in the wrong-facing statue's shadow reveals a concealed wall niche with a collectible.

**Hazards/enemies:** Slow dart traps only activate after the player has seen their firing direction; no enemy ambushes during alignment.

**Recovery/readability:** All objects can be repositioned freely. Beam lines show the direction and receiver state. Statues snap to generous orientation increments.

**Runtime dependencies:** Existing rotatable mirrors and traced light receivers, plus the magnetic polarity control, marked relic, bounded attraction field and linked cradle — **magnetic runtime implemented in progress; full verification pending**.

#### Level 5 — Flooded Archives
**Role:** Teach water-level/current routing across interconnected rooms. This is the recommended first full puzzle-system prototype.

**Objective:** Restore power to the archive lift by routing water through three sluice-controlled channels and moving an ancient weight into its pressure cradle.

**Spatial composition:**
- **Central Archive:** Main hub with a sealed lift, a waterwheel, a pressure cradle, and three visible channels. The player can see the final mechanism from the start.
- **East Scriptorium:** A sluice gate controls flow into the waterwheel channel. A movable stone weight is stranded in a dry side alcove.
- **West Stacks:** A second gate changes the current direction through a connecting channel. A carved mural depicts the correct flow pattern.
- **Lower Reservoir:** A third gate controls the water level in the weight passage. A return current lets the player recover a misplaced weight.
- **Lift Chamber:** The wheel powers the lift only when the water route is correct and the weight sits in its cradle.

**Puzzle chain:** inspect the hub and mural → open the reservoir gate → open the west current valve → switch the magnetic coil to repel and carry the marked iron relic into its linked cradle against the west current → the cradle unlocks the east waterwheel sluice → redirect the stone weight through the routed water channels → guide the stone weight into its pressure cradle → the waterwheel and stone weight jointly activate the lift → exit opens.

**Optional secret:** A dry archive alcove contains a hidden scroll/collectible, reachable by temporarily diverting the waterwheel current.

**Hazards/enemies:** A slow current hazard and one guardian patrol in a side aisle. No lethal current or enemy placement near the movable weight.

**Recovery/readability:** The weight can always be returned by the reservoir's recovery current. Gate positions persist. The wheel visibly spins faster as correct flow is restored; the cradle glows when weighted.

**Runtime dependencies:** Existing sluices, currents, pushable stone weight and linked pressure cradle, extended with a conditional repelling field and marked iron relic; new magnetic devices are optional when restoring older saves. Full physics remains bounded to authored object ranges.

#### Level 6 — Colossus Sanctuary
**Role:** Combine spatial manipulation, pressure and light as the capstone of the Ruins world.

**Objective:** Awaken the Colossus by restoring the sanctuary weight, transferring the magnetic core between two cradles, focusing the observatory beam and balancing both pressure valves.

**Spatial composition:**
- **Sanctuary Hub:** A dormant Colossus behind a sealed inner gate. Three distinct side chambers branch from the hub.
- **Magnetic Gallery:** A marked iron core begins between two linked cradles. A western attractor draws it into the first cradle; once seated, an eastern repeller becomes available and pushes it into the far cradle.
- **Weight Gallery:** Move two stone blocks onto matching pressure plates; one plate is visible, the other is hinted by a floor mosaic.
- **Sunken Observatory:** Rotate mirrors and statues to focus a beam on the Colossus' eye.
- **Flooded Engine:** Set sluice gates to balance water pressure across two pistons; the pistons raise the inner gate.
- **Colossus Court:** The awakened Colossus is the boss. During its attack cycle, the player can activate one of the three restored systems to expose a weak point.

**Puzzle chain:** set the sanctuary weight on its plate → attract the magnetic core into the western cradle → activate the eastern repeller and transfer the core to the second cradle → align the observatory mirror to light the Colossus prism → open both pressure valves → the status lamps illuminate and inner gate rises → Colossus awakens → the boss arena retains the existing sonar weak-point window.

**Optional secret:** A hidden fourth pressure plate reveals a treasure vault, not required to awaken the Colossus.

**Hazards/enemies:** Mechanical sentries patrol the corridors; traps are telegraphed and can be disabled by the same pressure system.

**Recovery/readability:** Blocks remain movable and never lock behind doors. Mirrors can be re-aimed. Water pressure returns to neutral if the player resets the two main valves.

**Runtime dependencies:** Existing linked weights, reflected light and pressure currents, plus two conditional magnetic fields and polarity controls. The magnetic transfer is wired into the observatory gate condition; boss station-driven phases remain separate backlog work.

---

## World 3 — Deep Sea Trench
**World identity:** An abyssal environment where visibility and information are the puzzle. The player learns to use sound/sonar, bioluminescent signals, and safe navigation through darkness. Use strong silhouettes, sparse points of light, and a sense of scale.

**Puzzle vocabulary:** sonar pulses, echo receivers, resonant crystals, sound-blocking stone, light beacons, safe/unsafe current lanes.
**Combined mechanic set — existing mechanics plus proposed addition**

- **Existing:** radial sonar pulses; temporary reveals of hidden devices and geometry; echo receivers; movable resonant crystals; sound-blocking stone; light beacons; safe and unsafe current lanes.
- **Optional addition — Acoustic Memory Chambers (Level 7 first slice):** record a bounded set of sonar pulses inside a marked chamber, then replay their captured echoes from the original player positions. Comparing required stone/hollow returns from separated origins reveals an optional memory cache. It reuses the existing acoustic material profiles and never participates in mandatory campaign completion.
- **New addition — Advanced Echo Navigation (implementation in progress):** sonar communicates spatial material signatures, not just hidden-object proximity. Solid stone returns a sharp, short echo; hollow chambers return a longer resonant echo; sound-absorbing rock attenuates or blocks the pulse. Authored resonant crystals relay pulses around dead zones to linked receivers. Feedback uses pulse shape, timing, spatial trace and audio/text cues, never colour alone.
- **How they combine:** the player first uses the familiar sonar reveal to locate a safe test surface, then compares echo signatures to identify hollow routes and acoustic dead zones. Moving a resonant crystal changes the pulse path to remote receivers; current lanes and light beacons orient the player after the route is mapped.
- **Level rollout:** Level 7 teaches sharp versus resonant returns and one crystal relay in a safe, low-hazard cavern, then offers an optional acoustic memory chamber and hidden cache. Level 8 combines attenuating basalt, two relay placements and the existing repeating vent phase to map and route three vent channels. Level 9 chains multiple relays and receiver feedback to locate the Echo Anchor; the boss arena retains the existing sonar weak-point window until dedicated boss-station hooks exist.
- **Implementation requirements:** data-authored acoustic surfaces and material signatures; bounded deterministic pulse propagation with occlusion/attenuation and predictable response timing; movable relay crystals with explicit receiver links; short-lived world-space echo traces; distinct audio and non-colour visual cues; tests for occlusion, relay placement, range, reveal expiry, save/restore and performance. Preserve the existing sonar reveal behaviour and unlimited/generous pulse availability.


#### Level 7 — Echo Caverns
**Role:** Introduce sonar as a way to reveal hidden geometry and communicate with the environment.

**Objective:** Activate three echo beacons to reveal the passage through the cavern.

**Spatial composition:**
- **Cavern Mouth:** A safe dark chamber with a visible beacon and a wall that briefly outlines when the player sends a sonar pulse.
- **Resonance Gallery:** Two stone surfaces return different echoes. The player learns to distinguish a solid wall from a hollow passage.
- **Split Echo Chamber:** Sound-blocking stone creates a dead zone. Move a resonant crystal into a socket so the pulse reaches a remote receiver.
- **Beacon Vault:** Three receivers must be activated from different positions; their echoes illuminate the exit route.

**Puzzle chain:** pulse sonar at the safe Cavern Mouth surface → compare the sharp stone return with the longer hollow-chamber ring → follow the hollow return to the Resonance Gallery → move the resonant crystal into the marked relay socket to route a pulse around sound-blocking stone → use the three receiver responses to activate the beacons → the beacons illuminate the exit corridor.

**Optional secret:** The Echo Memory Chamber near the crystal arch stores the last four sonar pulses taken inside its bounds. Record from at least two positions, then use Interact at the console to replay their material returns in sequence. Matching the stone and hollow signatures from separated origins reveals the memory cache for a short window; the cache is optional and does not gate the three-beacon objective. The visual console and chamber boundary are the teaching cue; the nearby prompt explains Q recording and E playback.

**Hazards/enemies:** Enemies are silhouettes that become visible during sonar pulses. One slow ambush creature appears only after the player has learned the pulse rhythm.

**Recovery/readability:** Sonar is unlimited or has a very generous recharge. Revealed geometry remains outlined briefly; receiver activation is persistent.

**Runtime dependencies:** Existing sonar input/reveal layer plus acoustic surface profiles, bounded echo traces, resonant relay state and linked receivers. Optional Level 7 acoustic memory reuses surface traces, with transient bounded recording, visual playback and synthesized panned echo pings; focused tests are authored, execution and browser acceptance remain pending.

#### Level 8 — Vent Labyrinth
**Role:** Combine sound/perception with current manipulation and object routing.

**Objective:** Redirect three thermal vents to stabilize the rift gate.

**Spatial composition:**
- **Vent Threshold:** The rift gate is visible but unstable. Three vent plumes pulse in distinct rhythms.
- **Basalt Maze:** Movable basalt baffles redirect vent flow. Sonar reveals hidden channels behind dark rock.
- **Thermal Junction:** Two vent streams must be combined and directed through a crystal regulator; incorrect routes are harmless and reversible.
- **Rift Gate:** The three stabilized flows feed the gate in sequence.

**Puzzle chain:** use sonar to map hidden channels → move the first baffle to redirect a vent → observe the plume rhythm and align the second baffle during its safe interval → route both streams through the crystal regulator → redirect the third vent into the gate → the rift stabilizes.

**Optional secret:** A vent's unused branch reveals a warm cavern with a collectible and environmental story detail.

**Hazards/enemies:** Vent bursts are telegraphed by pressure bubbles and glow changes. Enemies patrol outside the narrow routing spaces.

**Recovery/readability:** Baffles can be repositioned. Vent timing repeats predictably; no one-shot timing window. The gate visibly stabilizes one segment at a time.

**Runtime dependencies:** Existing current/phase/baffle systems plus the new acoustic surface signatures and short-lived echo traces — **Zone 3 implementation in progress; full verification pending**.

#### Level 9 — Rift Below
**Role:** Master the Trench vocabulary and culminate in the Abyss boss.

**Objective:** Stabilize three rift anchors and confront the abyssal guardian.

**Spatial composition:**
- **Rift Rim:** A central vertical-looking but currently side-scrolling hub with three visible anchor routes.
- **Echo Anchor:** Use sonar and resonant crystals to locate and activate a hidden receiver.
- **Current Anchor:** Redirect vent currents through a crystal ring to hold the anchor steady.
- **Light Anchor:** Guide bioluminescent creatures through a dark channel to illuminate the anchor glyph.
- **Abyss Arena:** The guardian's shield is maintained by the three anchors. During boss phases, the player can destabilize one anchor to expose the boss.

**Puzzle chain:** activate the Echo Anchor → use the resonant crystal to relay sonar beneath the absorbing wall and reveal the hidden Current Anchor → stabilize the Current and Light Anchors → each sends a visible pulse to the rift rim → the guardian's shield drops → boss encounter begins. The existing sonar weak-point window remains the combat hook; puzzle-station boss phases are future work.

**Optional secret:** A concealed side pocket contains an ancient trench record and a collectible, revealed only by combining sonar with a distant light beacon.

**Hazards/enemies:** Strong silhouette language; threats are introduced against safe backgrounds before being placed in darkness. Boss attacks are clearly telegraphed with sound and light cues.

**Recovery/readability:** Anchor progress persists. Sonar reveals threats before contact. The boss can be retried without repeating the three anchor puzzles.

**Runtime dependencies:** Existing sonar/current and multi-anchor objective systems plus the resonant relay; boss station-driven vulnerability hooks remain future work — **Zone 3 implementation in progress; full verification pending**.

---

### Cross-world progression and mechanic reuse

- Coral Coast teaches the player that living things and currents can be influenced.
- Sunken Ruins adds physical object manipulation, light routing, sluices and pressure systems.
- Deep Sea Trench adds information gathering through sonar and combines it with earlier current/object concepts.
- Do not require the player to know a mechanic before it has been demonstrated safely.
- Reuse old mechanics in new combinations rather than adding a completely new interaction in every level.

### Recommended implementation order

1. Build a reusable puzzle-state/objective layer in the world runtime. Ordinary exits must be able to require explicit objective completion.
2. Implement the smallest complete set for **Flooded Archives (Level 5)**: movable stone, sluice state, current zones, pressure cradle, objective state, save/restore, renderer feedback.
3. Test that prototype end-to-end before expanding the same systems into other worlds.
4. Implement Coral Coast living interactions and the Sunken Ruins light/pressure systems.
5. Implement sonar and trench-specific systems last, reusing the shared objective and interaction infrastructure.
6. Replace fivefold mirrored expansion with individually authored region layouts for these puzzle-driven levels. Preserve total campaign length and existing progression/unlocks.


### Runtime status — first-three-world puzzle implementation

The shared implementation lives in `src/worlds/PuzzleSystem.js` and `src/worlds/puzzle-data.js`.

#### Implemented in this branch
- **E** interaction for Player 1; **Numpad 0** for Player 2. Interactions are edge-triggered and work with the existing keyboard controller.
- **Q** sonar for Player 1; **Numpad .** for Player 2. Sonar reveals nearby hidden echo devices for a short duration.
- Persistent activate/toggle devices, four-way rotatable devices, step-position movable devices, ordered sequences, and puzzle progress.
- Puzzle state is serialized and validated with world saves. Old saves without puzzle data load with a fresh puzzle state.
- Ordinary exits stay sealed until all required puzzle conditions are satisfied. Bosses in puzzle worlds do not spawn until the world puzzle is complete; boss defeat is still required to finish boss levels.
- Current volumes apply directional acceleration to players and render visible flow arrows.
- Levels 4 and 6 use deterministic reflected light networks: live mirror orientation redirects rays, solid platform rectangles occlude them, and external receivers feed their lit state into puzzle completion.
- The Anemone Gardens glowfish school moves along its authored route as the player completes the anemone sequence.
- Objective title and mechanism progress are displayed during play.

#### Deliberate limitations still requiring follow-up
- Movable weights support simple swim-pushing and current-driven movement between authored stops; full rigid-body/platform collision, inertia, stacking and general object physics remain future work.
- Current zones currently influence players, not puzzle objects or creatures. There is no full fluid/water-level simulation.
- Glowfish currently follow sequence progress on a scripted route; they are not yet freely steerable by a lure or independently simulated fish AI.
- Light networks use geometric ray-circle mirror/receiver intersections, vector reflection and platform-rectangle occlusion. Refraction, curved/transparent optical materials and general moving-object occlusion remain future work.
- Linked-object pressure plates detect the configured movable weight; generalized collision/weight sensing remains future work.
- Coral, anemone, shell, heart and anchor devices use the shared interactable state layer; richer growth/animation and creature ecology remain art/behaviour extensions.
- Boss arenas are puzzle-gated, but the boss vulnerability phases do not yet consume individual puzzle stations as separate combat mechanics.

These limitations are intentional and visible in the design. Do not describe the remaining systems as implemented until their physics, interaction, rendering, persistence and tests are added.

---

## Remaining Worlds — Level Design Plan

*Source: `docs/level-design/REMAINING_WORLDS.md`*

**Scope:** Worlds 4–7, campaign Levels 10–21. This plan completes the authored design brief for the existing 21-level campaign; it does not add campaign levels or claim new simulation features are implemented.

### Design contract

- Preserve seven worlds and three regular levels per world.
- Every level needs a distinct spatial composition, objective, puzzle chain, optional discovery and visible success feedback.
- Design for the current 2D side-scrolling swimming movement. Do not rely on free 3D navigation, precision platform jumps or invisible barriers.
- Prefer environmental dependencies over key hunts: change a world state to open the route.
- Existing runtime primitives include activate/toggle/rotate/step-position devices, ordered sequences, short-range sonar reveals, directional current zones, reflected light networks with occluded rays and receiver state, scripted glowfish routes, linked pushable-weight plates, objective progress, save/restore and puzzle-gated exits/bosses.
- A proposed mechanic is not implemented merely because it appears in this plan. See the [Mechanic Backlog](../BACKLOG.md#new-mechanics-backlog).
- All 21 regular campaign levels now use individual authored 4,800px layouts.

### World 4 — Kelp Forest

**World fantasy:** A living maze of towering kelp, root arches, drifting spores and hidden clearings. The player learns to read growth patterns and redirect gentle water movement. Move from sunlit green-gold shallows to deep emerald cathedral spaces.

**World vocabulary:** kelp gates, spore pods, root anchors, seed clusters, gentle currents and sonar-readable growth patterns.
**Combined mechanic set — shipped systems plus optional P3 expansion**

- **Existing:** root arches and static environmental gates; spore pods and ordered spore-bell sequences; movable seed stones; gentle, valve/fan-controlled currents; sonar-readable growth patterns; scripted glowfish routes and linked root cradles.
- **W-4 Anchor and Slingshot (in progress):** Levels 10–12 now author interactive kelp stalk anchor points. Hold Interact to resist a current, then release for a bounded flow-aligned launch. This is a player attachment/launch primitive, not a companion task or a static root prop; co-op ownership is per player.
- **Implemented — Creature Cooperation:** selected companions support follow, wait and assist commands, authored task allowlists, co-op ownership, bounded obstacle-aware navigation, safe recovery and save/restore. Companion assistance is optional and the required campaign route remains solo-solvable.
- **P3 addition — Kelp Growth and Entanglement (in progress):** bounded condition-driven growth/retraction, soft player slowdown rather than a hard snare, current-responsive frond sway/growth and a dynamic root gate that waits for clear player/spawn space before becoming solid. The Level 10 advanced remix authors a retractable gate and a second current-fed tangle; this is a local plant-field system, not full vegetation or rigid-body physics.
- **How they combine:** companions can assist with root switches and spore mechanisms while players redirect currents, retract grown kelp gates and swim through soft tangles. Neither companion assistance nor kelp contact may create an unavoidable solo/co-op lock.
- **Level rollout:** Level 10 introduces the companion controls and optional kelp remix; Level 11 combines companion commands with ordered spore bells and current routing; Level 12 uses optional creature assistance in a root route and the Kelp Guardian station encounter.
- **Remaining acceptance:** execute focused/full test, check and build suites for the new kelp fields, then verify growth readability, gate timing, movement slowdown and two-player safety in a browser playthrough.


#### Level 10 — Tangled Forest
**Role:** Introduce living route logic without relying on creature AI.

**Objective:** Open the three root gates that lead to the forest clearing.

**Spatial composition:** Canopy Entrance frames three closed root arches and luminous root veins; Snag Corridor contains a rotating kelp fan and a blocked side channel; Seedling Grotto houses a dormant root switch; Heart Clearing displays three gate indicators converging on a central arch.

**Puzzle chain:** activate the visible seedling switch → rotate the kelp fan to align a current with Snag Corridor → activate the side-root switch revealed by the changed flow → set the final root gate → return to the clearing as all three veins glow and the arch opens.

**Optional secret:** Follow a faint spore trail against the main current to a collectible behind a root curtain.

**Hazards and recovery:** One slow patrol enemy in the outer clearing. The current guides but never traps the player. Kelp tangles apply a capped slowdown rather than immobilizing the player; a grown root gate becomes solid only after the gate area is clear and retracts before it can trap an occupant. Switches persist and the fan can be re-aimed.

**Runtime fit:** Activate/rotate devices, conditional currents and persistent requirements are implemented. The optional kelp remix uses the generic `kelpFields` runtime with saved growth stages, current-responsive fronds, soft entanglement and collision-safe dynamic gates. Browser/co-op acceptance and tuning remain outstanding.

#### Level 11 — Spore Gardens
**Role:** Combine ordered interactions with route-reading and a deliberate exploration loop.

**Objective:** Activate the garden's three spore bells in the correct ecological sequence to wake the central bloom.

**Spatial composition:** Pollen Pool presents a dark central bloom and three coloured spore streams; Amber Beds teach the first bell; Crosswind Bowl has two channels controlled by a rotating fan; Mooncap Conservatory hides the last bell behind a folded frond; Bloom Chamber shows the central flower opening step by step.

**Puzzle chain:** read the three spore colours → activate amber, teal, then violet bell → rotate the fan to route the current through Crosswind Bowl → activate the paired frond control → complete the final bell → the bloom opens the exit.

**Optional secret:** A harmless wrong-order sequence reveals a brief spore constellation pointing to a collectible; it never resets main progress.

**Hazards and recovery:** Spore clouds are slow, visible hazard volumes with wide safe lanes. A wrong order gives clear audio/visual feedback and a recoverable sequence reset.

**Runtime fit:** Implementable with ordered sequences, rotate/toggle devices, currents and persistent objective state. Spore streams are authored visual guidance, not a simulated wind field.

#### Level 12 — Kelp Cathedral
**Role:** Master the living forest vocabulary and culminate in the Kelp Guardian encounter.

**Objective:** Restore the three ancient root pillars to open the cathedral heart and challenge the Kelp Guardian.

**Spatial composition:** Root Nave displays three dark pillars; Tide Pillar is a current-routing branch; Spore Pillar contains an ordered three-bell sequence; Anchor Pillar uses a swim-pushable seed stone and linked root cradle; Guardian Choir is a wide arena with three visible pillar emblems.

**Puzzle chain:** restore Tide, Spore and Anchor pillars in any order → each sends a pulse to the nave → the cathedral heart opens → the Kelp Guardian awakens. Sonar core exposure may be used after the arena objective is complete; station-driven attack phases remain backlog work.

**Optional secret:** A fourth, unlit root vein leads to a collectible alcove and environmental mural.

**Hazards and recovery:** Keep branches mostly enemy-free. The seed stone has a return route and authored stops. Boss attacks need clear telegraphs and safe swim lanes.

**Runtime fit:** The optional Level 10 remix now uses condition-driven kelp growth/retraction, a collision-safe root gate and a current-responsive soft-entanglement patch. Growth stages are saved and validated; plant contact never hard-locks player movement. Boss station interaction is implemented separately; broader boss attack-phase tuning remains an acceptance task.

### World 5 — Arctic Ice Shelf

**World fantasy:** A cold, open shelf of ice caverns, drifting floes, blue crevasses and aurora-lit ruins. The player learns to read reflection and the slow movement of large ice masses. Keep the visual language crisp and high-contrast.

**World vocabulary:** mirror ice, ice gates, floe weights, reflected light, thermal vents and aurora prisms.
**Combined mechanic set — existing mechanics plus proposed addition**

- **Existing:** rotatable ice mirrors and reflected light networks; occluded beam paths and external receivers; ice gates; movable floe weights and linked moorings; thermal vents; sonar-revealed receivers; aurora prisms.
- **New addition — Light Refraction (proposed, not implemented):** introduce rotatable or placeable ice prisms that split a beam into authored colour components or refract it toward a new direction. Receivers may require a particular colour and direction. Existing mirrors continue to reflect a beam; prisms add splitting/refraction rather than replacing mirrors.
- **How they combine:** the player routes light with mirrors, moves floes to expose or block routes, uses sonar to discover hidden receivers, and positions prisms to deliver the correct colour to multiple locks. Thermal vents may temporarily fog or clear an optional route, but the main puzzle must remain recoverable.
- **Level rollout:** Level 13 introduces one prism that redirects a single beam; Level 14 combines a prism route with moving floes and mirror alignment; Level 15 chains multiple prisms and receivers in the Aurora Vault before the Ice Leviathan encounter.
- **Required implementation changes:** extend the light-network schema with prism nodes, orientation, split/refraction rules, beam colour/intensity and receiver requirements; keep tracing deterministic and occlusion-aware; add prism rendering and clear non-colour cues; invalidate cached beam paths only when relevant devices change; test reflection/refraction chains, multiple receivers, occlusion, save compatibility and performance.


#### Level 13 — Frozen Labyrinth
**Role:** Introduce reflection and orientation in a compact frozen ruin.

**Objective:** Align the ice mirrors to guide the beacon through the frozen labyrinth.

**Spatial composition:** Blue Crevasse shows the exit beacon through translucent ice; Mirror Alcove teaches quarter-turn alignment; Shatter Gallery contains a sonar-revealed passage and second mirror; Beacon Hall shows three independent light paths ending at the shore, frost and aurora prisms.

**Puzzle chain:** align the shore and blue-cavern mirrors until their rays light the first two prisms → pulse sonar to reveal the frost receiver, which only activates after its prism is lit → align the aurora mirror to light the final prism → the seal opens.

**Optional secret:** Aim one reflector at a secondary receiver to illuminate a collectible alcove; the main route remains recoverable.

**Hazards and recovery:** Slow frost wisps patrol outside mirror alcoves. Mirrors snap to four readable orientations and may always be re-aimed.

**Runtime fit:** Implemented with three independent reflected light paths, external prism receivers, platform occlusion, sonar discovery and a receiver-gated frost activator. Refraction through ice and curved transparent materials remain future extensions.

#### Level 14 — Drifting Ice Fields
**Role:** Teach movable-object routing in a more open environment.

**Objective:** Bring three marked floes into their matching moorings to stabilise the crossing.

**Spatial composition:** Floe Nursery shows three marked floes and matching moorings; Crossing Current carries one floe toward a visible stop; Shelter Pocket contains a second floe and a return current; Mooring Basin displays three cradles and the sealed crossing gate.

**Puzzle chain:** open each crossing-current valve → its bounded current lane carries only the floe in that basin toward its authored mooring → each linked cradle registers its own floe → the gate opens when all three moorings are occupied.

**Optional secret:** A temporary current diversion exposes a quiet ice cave with a collectible.

**Hazards and recovery:** Use slow, predictable current changes and broad swim lanes. Floes need authored bounds and recovery stops; do not require free-form rigid-body stacking.

**Runtime fit:** Implemented as three independent, data-authored ice floes with bounded linear/angular motion, current and player impulses, basin buoyancy/drag, platform and floe collision, recovery bounds and persisted orientation. Three exact `linkedObject` moorings and separately gated current lanes preserve the original objective; rotational art uses conservative axis-aligned collision bounds.

#### Level 15 — Aurora Vault
**Role:** Combine reflection, sonar discovery and multi-step environmental state as the world capstone.

**Objective:** Focus the aurora through three prism locks to open the vault and face the Ice Leviathan.

**Spatial composition:** Aurora Threshold frames a sealed door under a ribbon of light; Prism Gallery contains rotatable reflectors; Hidden Ice Archive has a sonar-revealed receiver; Thermal Chamber has two toggles controlling safe vent channels; Vault Arena displays three prism emblems around the guardian.

**Puzzle chain:** activate the low, vault and crown beacons in their visible pulse order → align the prism wheel until its reflected ray lights the aurora prism → pulse sonar to reveal and activate the now-powered hidden archive receiver → the vault opens → challenge the Ice Leviathan.

**Optional secret:** A fourth beam route lights a hidden aurora mural and collectible without being required.

**Hazards and recovery:** Thermal bursts are telegraphed with safe gaps. Prism orientations persist and can be reconfigured; frost-clear toggles are reversible.

**Runtime fit:** Implemented with sonar reveal, an ordered beacon sequence, a rotatable prism wheel, a traced/occluded ray and an external aurora-prism receiver that gates the hidden archive activator. Temperature simulation, refraction and multi-stage boss prism stations remain backlog items.

### World 6 — Hadal Depths

**World fantasy:** A vast, pressurised trench of black-smoker chimneys, glowing sponge forests and ancient pressure machinery. The player learns to read pressure rhythms and use safe flow corridors. Keep the mood immense and dark but never visually unreadable.

**World vocabulary:** pressure valves, vent deflectors, glow markers, pressure locks, sonar silhouettes and black-smoker pulses.
**Combined mechanic set — existing mechanics plus proposed addition**

- **Existing:** pressure valves and locks; rotatable vent deflectors; conditional current lanes; periodic SURGE/QUIET phases; sonar-revealed silhouettes/receivers; movable pressure cores; black-smoker pulse timing.
- **New addition — Pressure Manipulation (proposed, not implemented):** let the player trigger a short-range pressure pulse from an authored pressure source or acquired ability charge. A pulse creates a directed burst that can propel the orca, move eligible puzzle objects, and interrupt a telegraphed enemy action. It is distinct from the existing continuous current force and timed vent phase.
- **How they combine:** valves determine where pressure is stored or routed; deflectors aim the pulse; smoker phases determine safe activation windows; sonar reveals pressure relays; a pulse can move a core into its cradle or briefly expose a guardian weak point. No pulse may pin the player against a hazard.
- **Level rollout:** Level 16 introduces a safe vent that pushes the player across a gap; Level 17 combines pulse timing with SURGE/QUIET phases and a movable basalt core; Level 18 chains valves and deflectors to expose a pressure station during the Hadal Sovereign encounter.
- **Required implementation changes:** add data-authored pressure emitters/relays, direction, radius, impulse, cooldown/charge and activation rules; reuse a common force/impulse helper for players and opted-in objects; add an enemy interrupt interface with explicit permitted states; provide strong telegraph, sound and particle feedback; test impulse bounds, hazard safety, phase timing, co-op, save policy and object recovery.


#### Level 16 — Pressure Stations
**Role:** Introduce pressure routing as a clear cause-and-effect network.

**Objective:** Bring three pressure stations online to open the trench transit gate.

**Spatial composition:** Transit Hub shows the sealed gate and three dark lamps; North Chimney has a valve/current channel and visible turbine marker; Sponge Gallery contains a sonar-revealed receiver; Lower Lock has the final valve; Transit Gate displays all three indicators.

**Puzzle chain:** open the North Chimney valve → rotate the deflector to align the current with the turbine marker → sonar-reveal and activate the Sponge Gallery receiver → open the Lower Lock valve → all station lamps light and the gate opens.

**Optional secret:** Redirect a side current to reveal a warm sponge grotto with a collectible.

**Hazards and recovery:** Current lanes push gently and never pin the player against hazards. The player can swim out; valve states persist.

**Runtime fit:** Implemented with toggles, a sonar-revealed receiver, a rotatable relief wheel and three conditional current lanes. Current forces affect players and configured pushable puzzle objects, not a simulated pressure fluid or turbine physics; turbine motion is visual feedback only.

#### Level 17 — Black Smoker Fields
**Role:** Add a readable rhythm challenge to current routing without demanding precision timing.

**Objective:** Stabilise three smoker chimneys by routing their vent pulses through the correct deflectors.

**Spatial composition:** Smoker Rim shows three chimneys pulsing at distinct rates; Basalt Baffles contains two rotatable deflectors; Quiet Pocket has a sonar-revealed receiver; Crystal Junction brings three route indicators together.

**Puzzle chain:** pulse sonar to reveal the hidden smoker receiver → rotate the western baffle to align the first current lane → watch the repeating SURGE/QUIET cue as the surge carries the basalt core toward its linked cradle → rotate the eastern baffle to settle the final vent → activate the regulator once the core is seated.

**Optional secret:** Enter a safe pocket during the longest lull to find a trench record and collectible; the lull repeats and is never a one-shot window.

**Hazards and recovery:** Vent attacks are telegraphed by bubbles and brightness. Timing windows repeat indefinitely and the player can wait in a safe observation alcove.

**Runtime fit:** Implemented with a data-authored periodic phase controller, phase-gated current movement, a linked pushable core, pressure burst and bounded thermal exposure. Level 17 resume preserves the core position and elapsed phase time; core velocity, burst windows and thermal exposure reset. The deterministic phase is a gameplay window, not a physical pressure simulation. **Acceptance gap:** the required world-space SURGE/QUIET cue is not yet rendered; the runtime currently exposes only its phase state.

#### Level 18 — Abyssal Engine
**Role:** Master pressure routing, sonar and current deflection; culminate in the Hadal Sovereign encounter.

**Objective:** Route the intake, wake the hidden echo receiver, power the pressure coil, align the engine light coil and restart the abyssal engine before confronting the Hadal Sovereign.

**Spatial composition:** The intake valve and four-position deflector feed the intake prism; the sonar-revealed echo receiver gates the pressure coil; the light coil routes the second lantern to the engine prism; the engine heart sits before the Sovereign Chamber. Four pressure domes provide authored safe pockets, while the basin and three directional current lanes communicate pressure routing.

**Puzzle chain:** open the intake valve → align the deflector to orientation 2 and light the intake prism → pulse sonar within 900 px to reveal and activate the echo receiver → open the pressure coil (telegraphed emitter warning and one-hop relay) → align the light coil to orientation 3 and light the engine prism → restart the engine heart → the Hadal Sovereign encounter begins. The two prism receivers are derived from traced light, not direct interactions.

**Optional secret:** A fourth, low-power ring opening an observation chamber with a lore collectible remains a design backlog item; it is not implemented by the current Level 18 runtime and must not be implied by the shipped puzzle.

**Hazards and recovery:** The pressure emitter and downstream relay are telegraphed and bounded. Safe domes are conditional on authored controls. The Hadal Sovereign Pressure Core Station opens only during a safe recovery window; if the boss resumes its dash, the vulnerability window closes immediately while the station cooldown remains. Puzzle state and waterline persist through resume; pressure warnings/bursts and boss vulnerability windows reset so loading cannot grant a free attack.

**Runtime fit:** Implemented with conditional current lanes, a sonar-revealed echo receiver, two traced mirror paths and external intake/engine prism receivers, a shared per-diver pressure-depth system, pressure emitter/relay, basin waterline and a recovery-gated boss station. The optional fourth ring remains unimplemented.

### World 7 — Nordic Realms

**World fantasy:** A mythic underwater interpretation of northern fjords: rune-carved stone, submerged bridges, world-tree roots, aurora ribbons and colossal halls. The player learns to interpret environmental symbols and combine established vocabulary with controlled local gravity.

**World vocabulary:** rune sequences, root anchors, rune mirrors, pressure locks, currents and sonar-revealed inscriptions.
**Combined mechanic set — existing mechanics plus Gravity Wells**

- **Existing:** ordered rune sequences; movable root anchors/weights and linked cradles; rune mirrors and reflected light receivers; pressure locks; current lanes; sonar-revealed inscriptions and receivers; guardian weak-point windows.
- **Implemented — Gravity Wells:** rune anchors cycle dormant, attract and repel. Gated player fields apply bounded radial acceleration; overlapping fields share a total force cap. Explicitly allowlisted magnetic pushables move in collision-aware substeps, respect solid and one-way platforms, and remain within authored bounds.
- **How they combine:** gravity changes player approach routes in Levels 19–21 and adds precision routing to the root weights. It complements currents, mirror alignment and rune order without moving arbitrary scenery. The Frost Jötunn retains its separate recovery-gated guardian station; gravity does not interrupt boss attacks.
- **Level rollout:** Level 19 introduces the player field after the tide rune; Level 20 requires an attract anchor for the western root weight and a separate repel anchor for the eastern root weight; Level 21 requires the attract anchor to seat the final root weight before the sanctum wheel is aligned.
- **Runtime and acceptance:** force accumulation, object/platform collision, save/restore policy, and focused regression coverage are implemented. Full test/check/build execution and solo/co-op browser acceptance remain outstanding.


#### Level 19 — Rune Fjords
**Role:** Introduce rune logic as a visual observation and ordered-interaction puzzle.

**Objective:** Restore the shore, tide and sky runes in order, then align the fjord gate to light the prism.

**Spatial composition:** Fjord Landing presents the shore rune; the Carved Shore relief gives the order; the Tide Channel carries a current after the tide rune is restored; Echo Grotto hides the sky rune and contains the Norn memory sigil; Fjord Gate contains a four-position mirror and the final prism receiver. A separate gravity rune can attract or repel the diver after the tide route is active.

**Puzzle chain:** activate the shore rune → activate the tide rune → sonar-reveal and activate the sky rune → rotate the fjord gate to orientation 1 → its traced reflected beam lights the fjord prism. Wrong-order interactions are blocked with a specific hint and do not reset already restored runes. The tide rune gates the +105 x-current; the optional gravity anchor cycles idle/attract/repel and applies a bounded radial field.

**Optional secret:** Record a Norn's Shade route through the hidden memory sigil, replay it so the shade holds the memory plate, activate the memory switch and open the revealed cache. Only the memory sigil interaction is recorded; the plate accepts a playback shade, not a live diver. This optional route never gates campaign completion. The side passage also exposes stone, crystal, soft-silt and absorbing basalt sonar surfaces with distinct non-colour material labels. 

**Hazards and recovery:** Mirrors/runes remain re-aimable. Hidden device reveals expire after eight seconds unless solved. Shade recording is capped at eight seconds, 160 samples and 24 allowlisted interactions; each co-op diver owns a separate trace. Malformed trace or actor geometry is rejected. The cache gate remains solid until shade occupancy holds the plate.

**Runtime fit:** Implemented with exact typed rune/gate state, sonar reveal, reflected light with live solid occlusion, conditional current/gravity, bounded independent Norn's Shade recording/playback and a shade-only optional cache. The design has no wrong-order sequence reset or low-chime mechanic; blocked actions preserve progress and return actionable feedback.

#### Level 20 — Roots of Yggdrasil
**Role:** Combine spatial object placement with rune observation and interdependent chambers.

**Objective:** Seat both root weights through the authored polarity sequence and align the World Tree mirror to reconnect the submerged tree.

**Spatial composition:** Root Basin contains the western weight/cradle; East Root Hall contains the eastern weight/cradle; the central valve opens two separated current lanes; Rune Hollow contains two sonar-revealed ordered runes; World-Tree Heart contains the mirror and root prism. The western anchor also applies a bounded radial field to active divers.

**Puzzle chain:** open the root-current valve → set the western anchor to attract so the west weight translates into its cradle → sonar-reveal and activate rune A then rune B → set the eastern repel anchor to orientation 2 so the east weight translates into its cradle → rotate the World Tree mirror to orientation 2 → the reflected beam lights the root prism and completes the route. Both current lanes are active while the valve is open. The western anchor controls the only player gravity field; the eastern anchor controls the east weight only.

**Optional secret:** A side root/secondary beam collectible remains a design backlog item and is not implemented by the current Level 20 adapter.

**Hazards and recovery:** Weight movement is deterministic horizontal translation at 220 px/s with fixed end positions and derived plate thresholds. The weights are not freely pushable and do not use collision-aware movable-object physics; a future physical-weight implementation is a separate requirement. The mirror can be re-aimed.

**Runtime fit:** Implemented with two auto-translated root weights, exact linked plate states, two conditional current lanes, a sonar-revealed ordered rune pair, a western player gravity field, an eastern weight polarity control, a traced World Tree mirror and an external root-prism receiver. General rigid-body weight movement and the optional secondary beam secret remain unimplemented.

#### Level 21 — Ragnarok Sanctum
**Role:** Final regular campaign level. Test the established puzzle vocabulary, then culminate in the Frost Jötunn encounter.

**Objective:** Restore the three fjord runes, seat the World Root, align the Ragnarok wheel and expose the Frost Jötunn's weakness during the encounter.

**Spatial composition:** Sanctum Approach presents rune A; rune B lies beyond the current route; sonar reveals rune C; the root valve gates the World Root's automatic movement and the single western player-gravity field; the cradle and sanctum wheel form the prism route; the aurora seal is a sonar-revealed receiver; the Frost Jötunn waits at the Sanctum weakness station.

**Puzzle chain:** activate rune A → activate rune B → sonar-reveal and activate rune C → open the root valve → set the Ragnarok gravity anchor to attract and let the World Root move to its cradle → align the sanctum wheel to orientation 2 → the prism lights and the aurora receiver can be activated. During the active boss encounter, sonar at the weakness station opens a 1.6-second vulnerability window with a 2.9-second cooldown; sonar before boss start cannot precharge it.

**Optional secret:** A fourth seal fragment behind a non-required beam alignment remains a design backlog item. Slot 0 at the dawn role and slot 1 at the dusk role produce a duet-ready feedback state in co-op, but the current runtime does not open the cache from that duet. The persistent solo-release switch opens/reveals the optional cache only when fewer than two player slots are active. Co-op duet cache activation is a separate unimplemented requirement.

**Hazards and recovery:** The root moves through a bounded authored horizontal route at 220 px/s; it is not a freely pushable or collision-aware movable object. The wheel can be re-aimed. The weakness station has a short vulnerability window and a longer recharge. Player-role occupancy, cache activation and boss vulnerability/cooldown timers are transient and reset after resume; the solo-release switch and root position persist.

**Runtime fit:** Implemented with an ordered rune sequence, one gated World Root current lane, one western player gravity field, automatic root movement and linked cradle, a traced sanctum wheel and one external prism receiver, a hidden aurora receiver, distinct dawn/dusk occupancy feedback, solo-only fallback cache and active-boss-gated Frost Jötunn weakness station. The optional fourth fragment, co-op cache activation, collision-aware root movement and a second player gravity field are not implemented.

### Campaign pacing and reuse

- World 4 turns living systems into a navigable maze rather than another switch corridor.
- World 5 changes the spatial rhythm with broad floe basins and reflective chambers.
- World 6 makes pressure and scale the fantasy. Use silhouettes, repeating pulses and safe observation zones.
- World 7 is the synthesis world. Its novelty comes from combinations and environmental symbolism, not a mandatory new control in every level.
- Each world's first level introduces its vocabulary, second level combines it, and third masters it before the guardian. Vary branch order and composition to avoid a formulaic three-key hunt.
- Secrets should use optional combinations of known mechanics. Do not gate the main campaign behind an unimplemented backlog feature.

### Implementation sequence

1. **Completed:** author data-driven puzzle definitions and individual 4,800px layouts for Levels 10–12.
2. **Completed:** implement Levels 13–15 with sonar discovery, mirror alignment, three independently linked floes, ordered aurora beacons and the Ice Leviathan weak-point window.
3. **Completed in this pass:** implement Level 16 Pressure Stations with sonar discovery, three conditional current routes and relief-wheel alignment; use its individual 4,800px layout.
4. **Completed in this pass:** add the reusable save-safe pulse-phase primitive and use it in Level 17 Black Smoker Fields.
5. **Completed in this pass:** implement Level 18 Abyssal Engine and Levels 19–21 Nordic Realms using validated sonar, sequence, current, linked-object and beam primitives; Gravity Wells add gated player fields and collision-aware root-weight routing in Levels 19–21; Level 21 gates the Frost Jötunn with its recovery-gated rune-heart station.
6. **Completed:** replace legacy repeated layout expansion with individual authored regions for all 21 regular campaign levels.
7. Promote backlog mechanics only after implementation, feedback, reset/save semantics and automated tests are complete.

### Definition of done for Levels 10–21

- Each level has its own data-authored objective and puzzle chain.
- No main-path dependency is marked new-system-required unless the implementation is merged.
- Each device has visible state change and clear interaction affordance.
- Optional secrets are genuinely optional and recoverable.
- Puzzle state survives save/load and reset behaviour is covered by tests.
- Boss access is gated by the level objective; retries do not reset solved branches.
- Every level has an individual layout with distinct landmarks and spatial composition; palette swaps and repeated mirrored sections do not count.
