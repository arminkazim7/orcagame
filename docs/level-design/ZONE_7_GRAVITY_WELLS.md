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

### Data contract

Each level may define a bounded list of gravity fields. A field identifies:
- stable `id` and `controllerDeviceId`
- world-space centre (`x`, `y`) and influence `radius`
- maximum `strength` and a documented radial falloff curve
- optional activation prerequisites (`when`)
- explicit `objectIds` allowlist for eligible pushable puzzle devices (`pushable: true`, `magnetic: true`)
- optional `affectsPlayers: true` participation; player fields use the same radial falloff and polarity but do not persist velocity
- a bounded inner stop radius; player acceleration is combined across active fields and capped before being applied

Only objects explicitly marked `pushable: true` and `magnetic: true`, and listed by the field, may be moved. A gravity field must never move arbitrary scenery, enemies or unrelated puzzle objects.

### Force and collision rules

- Apply forces in the shared puzzle/world simulation step, not through level-specific branches.
- Use deterministic radial vectors and bounded falloff; clamp acceleration and resulting velocity.
- Respect each pushable object's authored movement bounds and existing stop/plate semantics.
- Gravity-driven objects move in bounded substeps with axis-separated collision against solid platforms; one-way platforms stop downward crossings. Objects retain their authored movement bounds and linked-stop state.
- Player acceleration is applied to each actor independently before the normal player physics/collision step. The player movement system resolves solid and one-way platform contact and retains level bounds.
- Overlapping player fields are summed in stable authored order and share a strict total-acceleration cap; object fields use conservative bounded displacement.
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

Use gravity as a precision object-routing mechanic that complements the two current-assisted root weights:
- the existing World Tree anchor also pulls the western, explicitly magnetic root weight toward its linked cradle;
- a second rune anchor uses repel polarity to redirect the eastern magnetic root weight along its bounded route;
- both weights retain their exact one-to-one linked cradles and the currents remain a complementary assist;
- retain one-to-one linked plates so the two objects cannot satisfy the wrong cradle;
- keep the hidden rune sequence and World Tree mirror/prism as the capstone.

Do not make one field responsible for both objects unless the authored allowlist and puzzle teaching make that relationship unambiguous.

### Level 21 — Ragnarok Sanctum

Combine the mechanic vocabulary of the campaign in a final, readable test:
- the existing rune sequence opens access to the World Root current;
- a gravity-controlled root anchor is seated before the sanctum wheel can be aligned;
- the existing sanctum gravity anchor pulls the final magnetic root weight into its linked cradle before the wheel can be aligned;
- the guardian's separate rune-heart station remains the encounter vulnerability control; gravity does not interrupt boss attacks;
- preserve the hidden aurora seal and actual traced light path to the sanctum prism.

The guardian's current sonar weak-point window remains intact unless a separate boss-station/phase feature is designed and verified. Do not claim gravity interrupts boss attacks until that integration exists.

## Bonus campaign extension — The Seven Echoes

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

## Implementation sequence

1. **Design and data audit:** confirm current Level 19–21 device IDs, platform geometry, light networks, save semantics and existing interaction limits. Keep this brief authoritative.
2. **Runtime contract — implemented:** validate field definitions and controller references; combine bounded player forces; move allowlisted objects with deterministic platform-aware substeps; reset transient force state on restore.
3. **Visual feedback — implemented:** render polarity glyph labels, active field boundaries and directional flow cues.
4. **Level composition — implemented:** Levels 19–21 use gated player wells; Level 20 routes both root weights with distinct attract/repel anchors; Level 21 draws the final root anchor into its cradle. All seven Echo Trials and The Convergence retain their object-routing fields.
5. **Persistence and recovery — implemented:** polarity and object positions use puzzle snapshots; velocities/force accumulators are transient.
6. **Verification — pending:** run focused and full tests, `npm run check`, and `npm run build` from `src/`; then complete solo/co-op browser playthroughs of the Nordic levels and bonus stages.

## Acceptance criteria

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

## Explicit non-goals

- Changing global player gravity or the game's physics constant.
- General rigid-body simulation, stacking, mass simulation or arbitrary scenery physics.
- Moving enemies or companions with gravity by default.
- Dynamic water levels or a physical orbital simulation.
- Boss telegraph interruption; the existing guardian station remains the separate, recovery-gated vulnerability mechanism.