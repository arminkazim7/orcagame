# Zone 7 — Nordic Realms: Gravity Wells

## Chapter identity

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

## Player promise

Rune anchors let the player reshape local gravity in readable, deliberate bursts. The player can pull toward a rune well to reach suspended routes, repel away from it to cross gaps or redirect eligible root relics into their cradles. Gravity is a puzzle force, not a global change to the game's gravity constant.

## Gravity-well mechanic

### Controls and field states

Use the existing Interact action on a data-authored rune anchor to cycle its polarity:
1. **Dormant** — no field force.
2. **Attract** — pulls eligible targets toward the well centre.
3. **Repel** — pushes eligible targets away from the well centre.

The device's saved state is the polarity. The field itself is derived from that device state and its authored definition; transient velocity/force accumulators must not be persisted.

### Data contract (proposed)

Each level may define a bounded list of gravity fields. A field should identify:
- stable `id` and `controllerDeviceId`
- world-space centre (`x`, `y`) and influence `radius`
- maximum `strength` and a documented radial falloff curve
- optional activation prerequisites (`when`)
- explicit `objectIds` allowlist for eligible pushable puzzle devices
- player participation policy (enabled by default, with a way to opt out for a field)
- safe force/velocity limits and optional inner dead-zone to avoid singular forces at the centre

Only objects explicitly marked `gravityReactive: true` and listed by the field may be moved. A gravity field must never move arbitrary scenery, enemies or unrelated puzzle objects.

### Force and collision rules

- Apply forces in the shared puzzle/world simulation step, not through level-specific branches.
- Use deterministic radial vectors and bounded falloff; clamp acceleration and resulting velocity.
- Respect each pushable object's authored movement bounds and existing stop/plate semantics.
- Do not tunnel through platforms. Reuse a collision-aware movement path if the runtime exposes one; otherwise keep gravity-driven object displacement conservative and document any remaining limitation.
- Co-op players are evaluated independently. A field must not pull a player through solid geometry or outside the level's recovery bounds.
- Opposing/overlapping fields need a deterministic combination rule and a strict total-force cap.
- Inactive fields apply no force. Prerequisite changes take effect in the same simulation tick.

### Feedback and recovery

- Rune anchors visibly communicate dormant / attract / repel states without relying on colour alone (distinct glyphs, orbit direction and labels).
- Show a restrained field boundary or directional rune particles while active, with a clear centre marker.
- Add a short contextual interaction hint for polarity changes and blocked prerequisites.
- Respawn and level transitions clear transient field velocity. Device polarity and object positions follow the existing validated puzzle snapshot policy.
- Avoid persistent player acceleration after leaving a field; damp field-derived velocity in a bounded, predictable way.

## Level-by-level composition

### Level 19 — Rune Fjords

Keep the existing three-rune sequence and fjord-gate light puzzle as the required backbone. Introduce a small, safe attract/repel tutorial field before the hidden sky rune:
- a rune anchor activates a field around a suspended stone shelf;
- attract helps the player rise to the upper route;
- repel provides a deliberate way to leave the shelf and cross to the hidden rune;
- the field is not required to activate the earlier shore/tide runes.

The existing gate mirror and prism remain the final route gate. Any gravity device added to `required` must have a clear, solo-solvable route.

### Level 20 — Roots of Yggdrasil

Use gravity as a precision object-routing mechanic that complements, rather than duplicates, the two current-driven root weights:
- add two distinct rune anchors with separate influence zones;
- use one to draw an explicitly gravity-reactive root seed/weight toward its linked cradle;
- use the second with repel polarity to redirect a second marked relic along a bounded route;
- retain one-to-one linked plates so the two objects cannot satisfy the wrong cradle;
- keep the hidden rune sequence and World Tree mirror/prism as the capstone.

Do not make one field responsible for both objects unless the authored allowlist and puzzle teaching make that relationship unambiguous.

### Level 21 — Ragnarok Sanctum

Combine the mechanic vocabulary of the campaign in a final, readable test:
- the existing rune sequence opens access to the World Root current;
- a gravity-controlled root anchor is seated before the sanctum wheel can be aligned;
- a second field may create a safe traversal window or interrupt the Frost Jötunn's attack telegraph only if a dedicated boss hook is implemented and tested;
- preserve the hidden aurora seal and actual traced light path to the sanctum prism.

The guardian's current sonar weak-point window remains intact unless a separate boss-station/phase feature is designed and verified. Do not claim gravity interrupts boss attacks until that integration exists.

## Implementation sequence

1. **Design and data audit:** confirm current Level 19–21 device IDs, platform geometry, light networks, save semantics and existing interaction limits. Keep this brief authoritative.
2. **Runtime contract:** validate gravity field definitions and controller references; add deterministic field evaluation, allowlisted target handling, bounded force and transient-state reset.
3. **Visual feedback:** render anchor polarity and active field cues in the existing puzzle renderer.
4. **Level composition:** add the gravity tutorial and object routes to Levels 19–21 without breaking their existing required chains.
5. **Persistence and recovery:** test controller/object snapshot round trips, legacy snapshots, level reset and respawn.
6. **Verification:** add focused force/validation/co-op/collision tests and three-level integration coverage; run `npm test`, `npm run check`, and `npm run build` from `src/`. Browser playtesting remains a separate acceptance gate.

## Acceptance criteria

- Invalid, duplicate or dangling field definitions are rejected safely.
- Dormant fields have no effect; attract and repel directions are correct at multiple positions.
- Falloff is bounded and deterministic at the centre, edge and outside the radius.
- Only allowlisted `gravityReactive` pushables move, and they remain within authored bounds.
- Platforms remain solid; field forces cannot tunnel players or objects through collision geometry.
- Overlapping fields obey a deterministic force cap.
- Co-op players receive independent, consistent forces.
- Polarity and object positions restore correctly; transient velocities do not survive a restore.
- Levels 19, 20 and 21 preserve their existing rune, linked-cradle, light-network and boss-unlock requirements.
- Automated tests, syntax checks and build pass; browser traversal and visual feedback are reviewed separately.

## Explicit non-goals

- Changing global player gravity or the game's physics constant.
- General rigid-body simulation, stacking, mass simulation or arbitrary scenery physics.
- Moving enemies or companions with gravity by default.
- Dynamic water levels or a physical orbital simulation.
- Boss telegraph interruption without a dedicated, tested encounter contract.