# F-06 ecosystem puzzles: handoff and specifications

> Consolidated on 2026-12-20 from 4 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

## Contents

- [F-06 Ecosystem Puzzles Handoff](#f-06-ecosystem-puzzles-handoff) — `docs/project/architecture/handoffs/AGENT_HANDOFF_F06.md`
- [F-06 Ecosystem Fields — Authored Behavior Contract](#f-06-ecosystem-fields--authored-behavior-contract) — `docs/project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md`
- [F-06 Predator/Prey — Authored Behavior Contract](#f-06-predatorprey--authored-behavior-contract) — `docs/project/architecture/handoffs/F06_PREDATOR_PREY_SPEC.md`
- [F-06 Ecosystem Fields — Python/Pygame Design Contract](#f-06-ecosystem-fields--pythonpygame-design-contract) — `docs/project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md`

---

## F-06 Ecosystem Puzzles Handoff

*Source: `docs/project/architecture/handoffs/AGENT_HANDOFF_F06.md`*

- Agent number and module: F-06 first-slice implementation; environmental puzzle runtime and Anemone Gardens level data
- Source files created/modified: `src/worlds/puzzle-data.js`, `tests/worlds/PuzzleSystem.test.mjs`, `docs/BACKLOG.md`, `docs/level-design/PUZZLE_SYSTEMS.md`, `docs/project/ARCHITECTURE.md`
- Public API (exports, args, return values, events): No public API changes. Reuses `PuzzleSystem` school whistle attraction, creature-aware pressure plates, existing gate conditions and existing `puzzle.schoolCalled` / `puzzle.plateActivated` events.
- Dependencies and expected interfaces: Existing Orca Voice whistle input; data-authored glowfish school route; plate `acceptCreatures` and `latch`; level gate condition evaluation.
- State fields read: Existing school runtime position/call-follow state; puzzle device states; plate occupancy and hold timers.
- State fields this module may mutate: No new runtime fields. Existing school position and temporary call-follow fields; existing plate state/hold-time fields.
- Setup and usage instructions: In Anemone Gardens (Level 2), complete the authored garden route, whistle near the glowfish school, then allow its temporary caller-follow window to expire. It resumes its route and latches the optional creature-only plate, opening the upper grotto gate. Sonar can reveal the optional cache beyond the gate.
- Test command: `node --experimental-default-type=module --test tests/worlds/PuzzleSystem.test.mjs`
- Tests actually executed: None, per instruction to finish implementation except verification.
- Passed / failed / not run: Focused test, full `npm test`, `npm run check`, `npm run build` and browser acceptance are not run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): First F-06 slice implemented, regression test added but untested. Full F-06 remains partial; additional attractor/repeller and predator/prey behaviours are not implemented.
- Known issues and limitations: School navigation follows its existing authored waypoint route; obstacle-aware navigation and richer species behaviours remain outside this slice. Browser playtesting must confirm route readability, recovery and solo/co-op behaviour.
- Integration notes and initialization order: No initialization-order or save-schema changes. The creature plate uses existing puzzle snapshot handling. Gate and cache are optional and do not enter the required-device list.


### 2026-12-15 — Pygame authored custom ecosystem runtime integration

- Wired custom predator-prey profiles through the normal Game simulation caller into a capture-to-school bridge in CustomLevelPuzzle. Only a captured prey actor with an explicit matching group ID can dispatch a scatter event; protected actors and unrelated groups do not trigger it.
- Created a bounded SchoolMemberRuntime for the authored group using the profile's refuge centres as deterministic scatter destinations. Member positions are committed back to the same live predator/prey roster, and a compatible active predator renews the scatter hold while it remains within the prey's perception range. The school reforms toward its saved anchor after the threat clears.
- Added the school runtime to the existing custom ecosystem checkpoint. It stores individual member positions/velocities, destination assignments, scatter/reform timers, processed event IDs and the reform anchor. Restore constructs candidate predator/school runtimes, validates them, then commits the combined state.
- Added test_custom_scatter_capture_moves_school_and_round_trips_live_member_state; extended SchoolMemberRuntime snapshots to preserve the reform anchor.
- No campaign predator/prey roster was invented. The behavior remains optional, and no mandatory objective is gated by predators, school scatter or co-op.
- Verification: the new tests and compile check have not been run in this editing session. The uploaded 1,358-test report predates this branch and is not evidence for these changes. CI, desktop play and Pygbag/browser acceptance remain required.
- Limitation: refuge selection uses directly reachable authored refuge approaches; it is not general multi-waypoint pathfinding around arbitrary level geometry.

---

## F-06 Ecosystem Fields — Authored Behavior Contract

*Source: `docs/project/architecture/handoffs/F06_ECOSYSTEM_FIELDS_SPEC.md`*

Status: shared design contract; pure JavaScript and Python evaluators and first creature-school integrations are implemented. Level 2 includes an optional switch-controlled flee-light field for the glowfish school, integrated with its creature-only plate route. Generic movable-object field integration is implemented for explicitly tagged pushable puzzle objects in both runtimes. Predator/prey species and directed relationship validation, deterministic target selection, pursuit/evasion, refuge steering, capture/lifecycle recovery and live optional-profile integration are implemented in both runtimes. The Pygame Level 2 campaign intentionally has no default predator/prey roster; the runtime remains opt-in until a contained campaign habitat is authored with explicit recovery and save/resume acceptance.

### Goal and boundary

Define a reusable, data-authored field system for campaign and Echo ecosystems before adding runtime behavior. The first deliverable is the field contract shared by JavaScript and Pygame. Existing level-specific magnetic movement and whistle/lure behavior remain valid legacy implementations until each is deliberately migrated; do not silently change their tuning or progression.

The field system is environmental influence, not a general-purpose physics engine. It contributes bounded acceleration/steering to eligible actors and movable puzzle objects. It must not directly teleport actors, bypass collision, complete objectives, or override player input.

### Authored field types

Use a plain-data record with stable identifiers and explicit units:

- `id: string` — unique within the authored level.
- `type: "attract" | "repel" | "flee_light" | "lure"` — behavior, not presentation.
- `shape: "circle"` — initial supported influence shape. Future shapes require a separate contract.
- `center: [x, y]` — world-space center in logical pixels.
- `radius: number` — positive world-space influence radius.
- `strength: number` — non-negative acceleration/steering magnitude in logical pixels per second squared.
- `falloff: "linear" | "smoothstep" | "constant"` — radial attenuation.
- `targets: string[]` — allowlisted actor/object tags; empty means no targets, never “all”.
- `source_id?: string` — optional authored emitter/device that gates the field.
- `source_value?: boolean | number` — expected source state; defaults to `true`. Numeric values support multi-state controls such as polarity (1 = attract, 2 = repel).
- `when?: { deviceId: string, value: boolean | number }` — optional second authored state condition, evaluated against the same puzzle-state snapshot.
- `enabled?: boolean` — defaults to true when omitted.
- `max_acceleration?: number` — optional per-field clamp; otherwise use the shared runtime cap.
- `occlusion?: "none" | "solid_geometry"` — defaults to none; `solid_geometry` is valid only for `flee_light` and blocks the emitter-to-creature influence segment.

Unknown types, non-finite coordinates, non-positive radii, negative strengths, duplicate IDs, invalid target tags and unsupported falloff/shape values must fail level-data validation with an actionable error. Do not silently coerce malformed records.

### Influence and update rules

1. Evaluate from actor/object center to field center in world coordinates. Fields do not use screen/camera coordinates.
2. Outside the radius, influence is exactly zero. At the boundary, influence is zero for linear/smoothstep falloff and constant falloff ends abruptly by definition.
3. Let (d) be distance, (r) radius, and (u = clamp(1 - d/r, 0, 1)). Linear uses (f=u); smoothstep uses (f=u^2(3-2u)); constant uses (f=1) for (d<r).
4. Base acceleration magnitude is (strength \, f). At the exact center, direction is zero (avoid NaN and arbitrary drift).
5. `attract` points toward the center; `repel` points away. `lure` is attraction restricted to actors with an explicit compatible lure-response tag. A creature's whistle/call response may temporarily make it lure-eligible; it does not globally enable all creatures.
6. Sum eligible field vectors in stable authored-ID order, then clamp the combined acceleration to the shared cap. Apply acceleration through the normal bounded simulation step; preserve velocity limits, drag, collision and platform/world bounds.
7. Multiple fields combine additively before the shared clamp. No last-field-wins behavior. A disabled or source-gated field contributes zero.
8. Field evaluation is deterministic: no per-frame random rolls, iteration-order dependence, frame-rate-dependent impulses, or mutation of authored definitions.
9. Player influence is opt-in by target tag. The default field target set excludes players, enemies, puzzle objects and companions unless explicitly listed.
10. Field state that changes puzzle progression (switches, source activation, latched objectives) is persistent puzzle state. Per-frame force, temporary flee response, and visual pulse are derived/transient and must be recomputed after resume.

### Flee-light semantics

`flee_light` is a distinct repulsion source with light-specific eligibility and occlusion:

- It is authored at the light emitter position with a finite radius and strength, and targets only creature tags that declare `flee_light` response.
- It pushes away from the emitter using the same falloff and force-clamping rules as `repel`.
- The source is active only while its emitter is on (or its explicit `source_id` gate is satisfied). Turning the lamp off removes the influence on the next simulation step.
- If `occlusion="solid_geometry"`, test the segment from emitter to creature center against solid blocking geometry; opaque platforms/walls block the flee response. Decorative geometry and transparent/light-pass surfaces do not.
- Flee-light never damages, stuns, or directly despawns a creature. A creature that cannot find a collision-free route remains bounded by ordinary collision and may settle/oscillate; add steering damping to avoid high-frequency jitter.
- A creature may be attracted by a lure and repelled by flee-light simultaneously. The vectors combine, and the final acceleration cap applies. Authored puzzle layouts must provide a viable route rather than relying on force to move creatures through solid obstacles.

### Creature response contract

Creature archetypes declare response tags independently of their combat AI:

- `attractible`: responds to `attract` fields.
- `repellible`: responds to `repel` fields.
- `lureable`: responds to `lure` only while the matching lure/call state is active.
- `flee_light`: responds to active `flee_light` fields.
- `field_immune`: ignores all fields; mutually exclusive with the other response tags unless a future explicit exception is documented.

The response tags are authored per species, not inferred from display names. A creature can carry multiple compatible tags. Field steering is layered on top of its existing movement state with a bounded blend: apply environmental acceleration, then existing species movement/attack steering, then speed clamp and collision resolution. Species-specific attacks and target selection retain priority over ambient field drift. Dead, captured, stunned, recovering or otherwise inactive creatures do not accumulate field velocity; their transition rules must be explicit per state.

### Puzzle use cases and authored invariants

1. **Magnetic core transfer (Level 6 precedent):** attract the core into the first cradle, then repel it toward the second. Preserve the existing one-way cradle latches and authored stops. This is the reference use case for generic attract/repel, but current Level 6 behavior is still a purpose-built implementation until migrated and parity-tested.
2. **Glowfish school / whistle cache (Level 2 precedent):** a whistle activates a bounded lure for the school; fish follow the lure, occupy a creature-only plate, and latch the optional cache. Keep the existing solo fallback and do not require a second player.
3. **Flee-light route:** an illuminated hazard zone causes tagged light-shy creatures to move into a dark corridor and hold a creature plate or clear a passage. The lamp must have an explicit switch/gate, radius and optional occlusion. The route must remain understandable through lighting/sonar cues.
4. **Combined lure and light:** a lure pulls creatures toward an objective while a lamp pushes them away; the authored geometry and strengths must leave a reachable stable route/holding region.
5. **Exclusion zone:** repelling fields can keep a creature or movable object out of a forbidden area, but cannot act as an invisible hard wall or replace collision geometry.

For every mandatory ecosystem objective:
- Provide a deterministic solo solution; co-op may shorten or enrich it but is not required.
- Do not require a creature to cross solid geometry or leave the authored world bounds.
- Provide a recovery path if a creature is displaced, killed, trapped, or the player resets the puzzle. Recovery must not duplicate creatures or latch an objective incorrectly.
- Creature-only plates validate the intended actor tag and use stable occupancy/latch rules; players and movable props cannot substitute unless the puzzle explicitly says so.
- Optional caches and rewards remain optional and cannot block the main exit.

### Persistence, determinism and performance

- Persist authored field controls and puzzle latches only when they are genuine progression state.
- Do not serialize derived per-frame acceleration, calculated vectors, or transient visual effects. If creature velocity/state is already part of a validated encounter snapshot, preserve it under the existing bounded snapshot contract and recompute fields after restore.
- Reject snapshots with unknown field IDs, invalid controller states, non-finite values or impossible creature/object references; use the existing profile-only fallback rather than silently resetting a progressed encounter.
- Use fixed simulation steps and stable field ordering in both runtimes. Clamp total field count per level and evaluate only candidates whose bounding circles overlap the actor's broad-phase region.
- The same authored record and state must yield equivalent influence direction, falloff, gating and collision outcome in JavaScript and Pygame. Numeric tolerances may account for runtime floating-point differences; behavior and puzzle completion must match.

### Implementation sequence and acceptance

1. Add shared authored-data schema/validation and representative fixtures; no gameplay migration yet.
2. **Evaluator slice implemented:** pure JavaScript and Python evaluators now cover radius boundaries, all falloffs, center singularity, vector summation, clamping, gating, occlusion and deterministic ordering. Verify matching fixtures and runtime suites before treating cross-runtime parity as accepted.
3. **Creature response integration implemented:** Level 2's glowfish school has explicit response tags and bounded field acceleration in both runtimes. The first optional campaign field instance is a shell-plate-gated attractor that guides the school toward its optional cache plate; it does not latch the plate or affect mandatory completion.
4. Migrate one existing attract/repel puzzle (Level 6) behind parity tests, preserving its current authored behavior.
5. **Playable Level 2 flee-light slice authored in both runtimes:** a real toggle device controls a finite `flee_light` field targeting the glowfish school's explicit `flee_light` response tag. The field uses the runtime's solid collision rectangles for line-of-sight occlusion, blends with the existing shell-plate attractor, and steers toward the already-authored creature-only optional plate. Lamp state is puzzle state; acceleration is recomputed each update, and the existing bounded school recovery and latched plate remain in place. The lamp/cache route is optional and is not added to required campaign completion. Headless evaluator fixtures cover source gating, occlusion and recovery, and runtime integration tests compare actual school steering with the lamp off, exposed and behind a solid wall in both runtimes. Both renderers now show the active field radius and identify solid geometry as an occluder. Next: verify switch usability, plate dwell and route stability in live play, and verify that the projected shadow silhouette from the authored Level 2 coral baffle remains clearly readable and does not obscure the school route in live play.
6. Extend tagged movable-object field coverage to authored multi-field and occlusion scenarios; migrate whistle lure behavior only after the generic field evaluator and creature response layer are stable.
7. Add validated save/resume coverage, then desktop/browser acceptance and source-vs-Pygame playthroughs.

Acceptance is not met by a field rendering or a single level-specific force. It requires the shared schema, equivalent evaluators, creature response tags, a playable flee-light use case, deterministic puzzle/recovery behavior and regression coverage in both runtimes.

---

## F-06 Predator/Prey — Authored Behavior Contract

*Source: `docs/project/architecture/handoffs/F06_PREDATOR_PREY_SPEC.md`*

Status: JavaScript and Python implement strict authored species/relationship validation, pure deterministic target selection, bounded target-retention hysteresis, exclusive deterministic hunt ownership, and a matching bounded pursuit/evasion steering primitive with world bounds, solid-rectangle blocking and refuge stopping, plus a pure timed hunt-state transition helper and idempotent caller-applied lifecycle outcome resolver for alert telegraphing, pursuit, capture readiness, cooldown, bounded recovery and explicit consume/scatter/drive-off outcomes. Reachable refuge navigation and live predator-to-school threat wiring remain outstanding; this contract remains authoritative. JavaScript and Python expose matching pure helpers for deterministic school-member destination assignment and bounded collision-aware movement. The JavaScript puzzle runtime now supports optional authored school-member rosters, explicit scatter triggering, member movement, visual rendering, creature-plate occupancy, and validated save/restore of member positions and scatter/reform timers. Pygame now exposes an opt-in Level 2 school-member runtime, individual member rendering, member-based creature-plate occupancy, and an explicit threat-scatter hook. Automatic predator-hunt threat dispatch and capture-outcome-to-roster lifecycle wiring remain outstanding.

### Goal and scope

Add a small, bounded, data-authored ecosystem layer in which compatible predator species can pursue and consume eligible prey, while prey species use avoidance, escape routes and refuges. The system must be deterministic, readable to the player, recoverable, and subordinate to authored puzzle progression.

This is not a general food-chain simulator, population model, gore system or player-combat replacement. It models only explicit encounter relationships authored for a level. No creature may hunt another species merely because it is smaller, shares a level, or happens to overlap its movement radius.

The behavior depends on the F-06 ecosystem field contract for environmental steering. Predator/prey perception and decision-making are a separate layer: fields can influence movement, but do not grant hunting permission or count as a successful capture.

### Authored species and relationship data

Each creature archetype should expose stable data, independent of display names and sprite assets:

- `species_id: string` — stable identifier, unique in the species registry.
- `ecosystem_role: "predator" | "prey" | "neutral" | "scavenger"` — descriptive default role, not sufficient by itself to authorize an interaction.
- `behavior_tags: string[]` — allowlisted capabilities such as `hunts`, `evades`, `schooling`, `refuge_seeking`, `field_immune`.
- `perception_radius: number` — maximum world-space detection range, finite and non-negative.
- `preferred_distance: number` — optional spacing for neutral/scavenger interactions; does not imply predation.
- `cruise_speed: number`, `pursuit_speed: number`, `escape_speed: number` — bounded species movement parameters.
- `turn_rate: number` — bounded steering response; avoid instant heading snaps.
- `capture_radius: number` — finite close-range threshold used only after a valid pursuit.
- `cooldown_seconds: number` — minimum delay between completed/aborted hunts.
- `group_id?: string` — optional authored school/group membership.

Predation must be authorized by an explicit directed relationship record, not by role inference:

- `id: string` — stable unique relationship ID.
- `predator_species: string` — registered predator species.
- `prey_species: string` — registered prey species.
- `enabled?: boolean` — defaults true.
- `min_predator_count?: number` — optional group threshold; default one.
- `max_active_hunts?: number` — optional per-relationship cap.
- `outcome: "consume" | "scatter" | "drive_off"` — authored result.
- `prey_recovery: "respawn_at_origin" | "return_to_school" | "remain_absent"` — explicit post-outcome policy; mandatory relationships must not use permanent removal unless the level's recovery design guarantees the puzzle remains solvable.
- `cooldown_seconds?: number` — relationship-level re-engagement delay.
- `puzzle_tags?: string[]` — optional context tags for level-specific gates.

Validation rejects unknown species, self-predation, duplicate relationship IDs, missing outcomes, invalid thresholds/cooldowns, non-finite movement values, negative ranges/speeds, capture radius greater than a configured maximum, and any relationship that targets protected or non-huntable actors. Empty relationship lists mean no predation. Do not infer missing relationships from species role.

### Perception, target selection and pursuit rules

1. Use world-space creature centers and fixed simulation steps. A predator considers only living, active prey species listed in its authored relationship records and currently eligible under that relationship's gates.
2. Candidate prey must be within the predator's perception radius and have a collision-valid, reachable path under the current navigation/collision model. A direct line of sight may be required by the level's authored perception rule; opaque solid geometry blocks it. Do not allow perception through walls because two bounding circles overlap.
3. Choose the target deterministically: shortest squared distance first, then stable creature ID as a tie-breaker. Do not use list/dictionary iteration order or random target switching.
4. A predator enters `idle`, `alert`, `pursuit`, `capture`, `cooldown` or `recover` states. State transitions use authored thresholds and hysteresis so the predator does not flicker between targets at the perception boundary.
5. On detection, provide a readable telegraph (heading/pose/sonar cue or authored alert effect) before high-speed pursuit. Telegraph timing is bounded and deterministic. It must not pause the game or damage the prey.
6. Pursuit steers toward the target using bounded turn rate and pursuit speed. Apply field acceleration through the F-06 field evaluator, then species steering, speed clamp and ordinary collision resolution. A predator cannot tunnel through platforms, leave world bounds, teleport, or ignore hazards.
7. If the target exits perception, becomes ineligible, enters a protected refuge, or is no longer reachable for the authored grace interval, abandon pursuit and return to the authored patrol/roam/recovery state. Do not chase forever across the level.
8. Predators cannot target players, companions, bosses, puzzle props or protected quest creatures unless a separate explicit interaction contract is authored. The initial F-06 scope excludes predator attacks on players.
9. One prey actor may be assigned to at most one active hunt by default. The runtime ownership resolver preserves still-valid existing predator/relationship/prey assignments first, then uses deterministic augmenting-path matching to maximize the number of assigned predators (with distance and stable IDs as tie-breakers); it permits at most one target per predator and one predator per prey. Group hunts are not enabled by this resolver and require a separately authored extension. Avoid many predators stacking on one target or all switching targets simultaneously.

### Prey avoidance and escape

Prey species declare `evades` and an optional `refuge_seeking` behavior. They do not automatically flee every enemy; they react only to a compatible active predator relationship.

- A prey detects compatible predators within its authored threat radius, with a shorter release threshold (hysteresis) to avoid state flicker.
- Select an escape direction that increases distance from the predator while remaining inside world bounds and avoiding solid collision. If a valid refuge is available, prefer it according to authored refuge priority and path reachability.
- Prey movement uses bounded escape speed, turn rate and steering damping. No frame-rate-dependent impulses, random jitter or unbounded velocity.
- Schooling prey may use a bounded cohesion/separation term to avoid overlap, but school behavior must not override escape priority. A school may scatter briefly, then reform at its authored home region once no threat remains.
- A prey actor inside a valid refuge is protected from capture. Refuge volumes are explicit authored geometry/regions, not inferred from darkness or visual decoration. They must be reachable by the prey and must not trap it permanently.
- If no safe route exists, prey attempts bounded evasive movement and eventually returns to a safe fallback point/state; it must not oscillate indefinitely against a wall.

### Live school runtime integration

The JavaScript `PuzzleSystem` accepts optional `members` and `scatterSafePoints` on an authored school definition. Both are bounded, uniquely identified, and constrained to the school's authored world bounds. Schools without these fields retain the legacy single-centroid behavior.

An eligible encounter caller may invoke `scatterSchool(schoolId, threatPosition)`. The runtime deterministically assigns each member to a safe point, moves members with bounded fixed-step movement and solid-rectangle collision, holds the scattered state for the authored duration, and then reforms the group around the school centroid. A renewed trigger restarts the scatter hold. Member positions, lifecycle state, timers, and assigned destinations are included in puzzle snapshots and validated before restore. Member bodies are rendered individually and count toward creature-only pressure-plate occupancy.

The JavaScript `PuzzleSystem.applyHuntOutcomeToSchool(...)` bridge now accepts a capture-ready, exclusively owned hunt plus its stable event ID. It validates the relationship and actor species through `resolveHuntOutcome`, then dispatches scatter only when the relationship outcome is `scatter` and the prey's explicit `group_id` matches the requested authored school. Protected prey and unrelated groups are rejected; duplicate event IDs remain no-ops when the caller supplies its processed-ID ledger. The method returns the lifecycle event for caller-owned roster/persistence application and emits a school-outcome event; it does not select targets, assign hunts, or persist the processed-ID ledger itself. Thus the bridge is wired, but automatic live predator perception/ownership dispatch and atomic roster lifecycle application remain outstanding. The Pygame `LevelTwoPuzzle.apply_hunt_outcome_to_school(...)` now mirrors the JavaScript bridge: it validates a capture through `resolve_hunt_outcome`, requires the explicit `scatter` outcome and exact `group_id` match to `level-two-glowfish`, rejects protected prey/unrelated groups, and uses the caller-supplied processed-event ledger for duplicate suppression. Both bridges still return lifecycle transitions to the caller rather than mutating/persisting a shared predator/prey roster. Automatic live predator perception/ownership dispatch, atomic roster application at the scene boundary, processed-event persistence, and full scene-level parity remain outstanding. Existing protected Level 2 glowfish are not registered as prey and cannot be targeted by this bridge without an explicit relationship and matching group identity.

### Capture and feeding outcome

A capture is a gameplay state transition, not a raw overlap test:

1. The relationship is valid and enabled; the prey remains eligible and unprotected.
2. The predator is in pursuit and has reached the configured capture radius using collision-resolved movement.
3. The prey has not entered a refuge, been recovered, or been claimed by another hunt.
4. The capture transition is applied once, with a stable event/relationship ID so multiple update steps cannot consume the same prey repeatedly.

Outcomes:

- `consume`: mark prey inactive/consumed, end the hunt and start cooldown. Do not render graphic injury. Use a brief non-graphic vanish/bubble/school-scatter effect. If the prey is puzzle-critical, the relationship must be explicitly optional or have a guaranteed recovery route.
- `scatter`: prey group disperses to bounded authored safe points and later reforms; individual members remain accounted for.
- `drive_off`: prey moves to a safe authored region and remains alive; the predator does not repeatedly re-trigger the same encounter while it remains there.

Predator reward/feeding effects (such as a short satiation timer or return to patrol) must be bounded and deterministic. Eating prey must not grant unbounded health, damage, speed, score or progression. The default has no player reward.

### Population and puzzle safety invariants

- Each level authors a finite initial creature roster with stable IDs and species IDs. Runtime behavior cannot create additional creatures without an explicit bounded spawn rule.
- Every creature has exactly one authoritative lifecycle state: active, fleeing, in-refuge, captured/consumed, scattered, recovering or returned. Invalid transitions are rejected.
- A creature consumed or displaced by an optional predator encounter cannot permanently remove the only actor needed for a mandatory creature-only plate, school relay, companion task or exit condition.
- Mandatory puzzle actors are protected by default. If a puzzle deliberately uses predation, it must include a deterministic replacement/recovery mechanism and prove that the main objective remains completable.
- Predator/prey interactions cannot toggle, satisfy or reset puzzle devices directly. Puzzle conditions observe valid actor presence/occupancy and explicit latches only.
- Creature-only plates validate the intended species/group tag and stable occupancy duration. A predator, player or unrelated movable object cannot substitute.
- Optional predation content never blocks the main exit, badge, checkpoint or save recovery.
- Environmental attract/repel/lure/flee-light fields can influence pursuit and evasion, but cannot bypass relationship permissions, refuges, collision or lifecycle rules.
- Sonar, sound radar and visual telegraphs should help players understand which creatures are hunting, fleeing, safe or regrouping without requiring color-only cues.

### Solo and co-op expectations

- Every mandatory campaign objective has a deterministic solo solution. No required prey capture, simultaneous baiting, two-player flanking, or split-screen timing is permitted.
- Co-op may allow one diver to distract/lead a predator while the other guides a school or activates a device, but this is an optional shortcut or alternate route only.
- Both divers observe the same authoritative creature state; creatures are simulated once per fixed update, never once per player.
- Player proximity does not automatically make a creature prey or predator. Any optional player-driven lure/bait action must be explicit, bounded, and must not make the diver a hunt target.
- Co-op recovery is shared consistently: a diver's death/respawn cannot duplicate, permanently delete or reset a creature differently depending on which player triggered it.
- A solo fallback must exist for every co-op-friendly creature plate or bait sequence, consistent with the existing Level 2 whistle-resonance fallback.

### Recovery, reset and persistence

- If prey is captured, trapped, displaced, or the predator becomes stuck, the level's authored recovery policy returns the ecosystem to a valid state without duplication.
- Recovery is idempotent: repeating it produces the same creature roster and puzzle state. It cannot replay feeding rewards or re-latch already completed objectives.
- Resetting a puzzle restores only the authored encounter's controlled creatures/fields and related transient states; it must not reset unrelated level progress.
- Checkpoint/death recovery follows the level's authored policy. Mandatory puzzle creatures return to a safe authored spawn or school anchor; optional consumed prey may remain absent only when the main route is unaffected.
- Persist stable roster IDs, species IDs, validated lifecycle state where necessary, and genuine puzzle latches. Do not persist derived steering vectors, target candidate lists, per-frame forces, transient telegraphs or stale line-of-sight results.
- If an encounter snapshot includes active hunt state, validate predator/prey IDs and relationship IDs against current authored data, enforce one-to-one hunt ownership and finite timers/velocities, and rebuild perception/navigation after restore. Reject malformed or impossible snapshots through the existing safe fallback path rather than silently dropping a creature.
- Fixed-step deterministic simulation, stable ID ordering and bounded timers must yield the same state transitions in JavaScript and Pygame for the same authored data and inputs.

### Initial authored scenarios

1. **Small-fish feeding demonstration (optional):** a single named predator species hunts one explicitly listed small-fish species in a contained, non-critical habitat. The fish can escape to a refuge; the outcome is non-graphic and bounded. No puzzle-critical school member is eligible.
2. **School escape corridor:** a small school detects a predator, scatters around an obstacle using reachable paths, then reforms at a safe anchor. The player can observe and optionally guide the school without being required to do so.
3. **Predator diversion puzzle (optional co-op assist):** one diver can use an authored lure/field to draw a predator away while the second opens a route. A solo route uses a timed gate or safe bypass; neither player is a valid prey target.
4. **Protected glowfish/cache route:** the existing Level 2 whistle-led glowfish school and creature-only plate remain protected from predation. A predator may appear in an adjacent optional habitat, but cannot consume the school members needed for the cache or interfere with the solo fallback.

### Current implementation slice

`src/worlds/PredatorPrey.js` and `orca_game/predator_prey.py` provide matching headless foundations. Both validate species roles/capabilities and directed relationships, reject unknown/self/duplicate relationships and malformed thresholds/outcomes/recovery policies, and select the nearest eligible prey by distance then stable actor/relationship ID. Selection requires an active predator and prey, explicit relationship permission, perception range, clear straight-line reachability through solid geometry, satisfied puzzle tags and predator-count gates, available relationship hunt capacity, and an unclaimed, unprotected, huntable prey actor. Callers may supply the current target ID; a still-eligible current target is retained through a bounded release margin (default 1.25× perception radius, configurable only from 1× to 2×) before normal nearest-target selection resumes. This reduces target switching at the perception boundary without persisting or assigning hunt ownership. The selection layer returns a candidate only; `assignHuntOwnership` / `assign_hunt_ownership` resolve candidates into exclusive ownership records, retaining valid prior assignments before deterministic distance/ID arbitration. The matching `stepPredatorPreySteering` / `step_predator_prey_steering` primitives provide bounded movement for an explicitly supplied focus. These pure helpers do not mutate actor state or apply lifecycle effects. `stepHuntState` / `step_hunt_state` advances only bounded intent/timer state and emits a one-step capture-ready signal. `resolveHuntOutcome` / `resolve_hunt_outcome` then validates matching exclusive ownership, an enabled relationship whose predator/prey species exactly match the actor records, and capture state; it emits one stable-ID idempotent lifecycle event for consume/scatter/drive-off, and returns explicit prey/predator transition records; it never mutates live actors, rosters, puzzles or persistence. Callers remain responsible for atomically applying the returned transitions and persisting processed event IDs. `applyHuntOutcomeToRoster` / `apply_hunt_outcome_to_roster` atomically apply a resolved event to a copied stable-ID roster, reject unknown/inactive actors and impossible lifecycle/cooldown transitions before returning any changes, and keep processed event IDs idempotent. `planSchoolScatterDestinations` / `plan_school_scatter_destinations` assign stable member IDs to authored safe points in deterministic order (farthest from the current threat first, then point ID); `stepSchoolMemberMovement` / `step_school_member_movement` advances one member toward its assigned point with a fixed dt/speed bound, world-bound clamping, axis-resolved solid-rectangle blocking and an arrival signal. These helpers are pure and do not yet mutate live school rosters or actor positions. The Level 2 glowfish school is not registered as prey and has no hunt relationship.

### Implementation and acceptance sequence

1. [x] Add validated species and directed relationship data records; test unknown IDs, invalid ranges, forbidden relationships, duplicate IDs and malformed outcomes/recovery policies in both runtimes.
2. [x] Implement pure deterministic target eligibility and selection in JavaScript and Pygame. Tests cover perception boundaries, solid occlusion, stable tie-breaking, puzzle gates, predator-count thresholds, hunt caps and protected/inactive/claimed prey. Full navigation/pathfinding and integrated pursuit-state transitions remain part of the next movement/state-machine slice.
3. [partial] Add bounded deterministic pursuit/evasion steering, target-retention hysteresis, exclusive ownership and pure timed hunt-state transitions; tests cover steering bounds, target retention, ownership, alert telegraphing, capture readiness and bounded loss recovery. Still required: wire state/ownership/outcome application into live actors, reachable refuge navigation and explicit no-player-target integration.
4. [partial] Add pure idempotent consume/scatter/drive-off lifecycle outcome records with stable event IDs and caller-owned application; still required: wire the atomic roster adapter into live actor systems and test full encounter roster accounting.
5. [partial] Add the pure school scatter/reform intent timer with threat interruption and bounded recovery to schooling, deterministic safe-point assignment and bounded collision-aware member movement helpers; still required: wire helpers into live school actors, validate authored member/safe-point rosters, implement atomic school roster recovery and add protected-creature integration tests.
6. Add save/resume validation for roster/lifecycle/hunt state and cross-runtime parity fixtures.
7. Only then author optional predator/prey puzzle content and consider migrating any existing creature AI. Do not alter the Level 2 glowfish route or existing enemy combat state machines as an incidental side effect.

Acceptance requires matching JS/Pygame species/relationship schemas, deterministic pursuit and evasion, explicit refuge and lifecycle handling, safe save/resume, solo completion of all mandatory objectives, co-op equivalence, and regression coverage. A chase animation or proximity-based despawn alone does not satisfy F-06 predator/prey behavior.


#### Persisted hunt-outcome idempotency
Both school outcome bridges now maintain a bounded, runtime-owned ledger of processed capture event IDs. JavaScript puzzle snapshots serialize and validate the ledger; Pygame school-runtime snapshots do the same, preserving compatibility with older snapshots that omit it. A duplicate capture is therefore rejected after save/restore without requiring the caller to reconstruct and pass an external ledger. The ledger is capped at 512 unique IDs; when full, a new outcome is rejected before school state changes. The atomic roster adapter validates any persisted `lifecycle_state` against the shared lifecycle-state set; JavaScript and Pygame regression tests reject unknown states before applying an event. This persists event deduplication alongside school scatter state, but it does not yet persist or apply the predator/prey actor roster transitions (consume, return-to-school recovery, or drive-off). Live predator perception and exclusive hunt ownership dispatch are still not connected to the school runtime.


#### School bridge atomic roster handoff
The JavaScript `PuzzleSystem.applyHuntOutcomeToSchool(...)` and Pygame `LevelTwoPuzzle.apply_hunt_outcome_to_school(...)` optionally accept the caller's full `creatureRoster` / `creature_roster`. When supplied, each bridge first runs the matching pure atomic roster adapter against the resolved capture event and current processed-event ledger. Only a valid roster transition is allowed to trigger school scatter; the returned result includes the copied roster with prey lifecycle and predator cooldown transitions. The caller-owned input roster is never mutated. Omitting the optional roster preserves the prior event-only bridge contract. This closes the adapter-to-school bridge gap, but callers still own committing the returned roster as one scene-level transaction; live perception, target selection and hunt ownership dispatch are not automatically wired.


#### Composed owned-hunt frame step
`stepOwnedHunt(...)` / `step_owned_hunt(...)` now compose the already-assigned predator/prey pair into one deterministic encounter tick. They validate exact actor/relationship/ownership identity and species roles, evaluate bounded perception and solid-occluder visibility, advance the existing alert/pursuit/capture/cooldown state machine, and return bounded pursuit/evasion movement proposals for the actors that can perceive one another. The helpers do not mutate actor positions, assign ownership, apply capture outcomes, or commit scene state; callers still apply the returned proposals and lifecycle events in their authoritative fixed-step transaction. Protected, inactive, hunt-disabled, mismatched, or occluded targets do not advance a visible hunt. Mirrored JS/Pygame tests cover alert-to-pursuit progression, movement proposal generation, ownership mismatch rejection, occlusion and input immutability.


### Frame-level acquisition and dispatch increment

`stepPredatorPreyFrame(...)` / `step_predator_prey_frame(...)` now compose the existing pure primitives for a complete fixed-step predator pass. The coordinator counts active predators by species, enumerates deterministic prey candidates for each predator (including alternate targets needed by augmenting-path ownership), respects relationship puzzle tags and `max_active_hunts`, preserves still-valid prior assignments within the existing target-retention margin, arbitrates one-to-one predator/prey ownership, and returns one `stepOwnedHunt(...)` / `step_owned_hunt(...)` proposal per assignment. Invalid/stale ownership is discarded before capacity accounting. The coordinator does not mutate actors, commit movement, resolve capture outcomes, update a school roster, or persist ownership/hunt timers; those remain the authoritative scene caller's responsibilities. The Pygame owned-hunt cooldown now falls back to the predator species cooldown when no relationship override is authored, matching JavaScript.

Mirrored regression coverage exercises multi-predator/multi-prey acquisition, exclusive targets, relationship hunt caps, non-mutation of actor inputs, and the Pygame species-cooldown fallback. This closes the pure frame-coordination layer; it does not yet wire automatic encounters into the JavaScript `PuzzleSystem` update loop or Pygame level/game update loop, nor does it atomically apply capture events to the shared live roster.


#### Atomic frame commit adapter
`commitPredatorPreyFrame(...)` / `commit_predator_prey_frame(...)` now provide the paired commit boundary for a `stepPredatorPreyFrame(...)` proposal. They apply bounded movement proposals to a copied roster, resolve capture-ready encounters into stable event IDs, atomically apply prey lifecycle and predator cooldown transitions through the roster adapter, update the caller-owned hunt-state map, and release completed predator assignments. The caller must persist the returned roster, assignments, hunt states, and processed-event ledger together; no input roster or runtime object is mutated. The adapter validates roster identity, relationship identity, and a bounded idempotency ledger. Outcomes are returned for the scene to route to an explicitly matching school bridge (scatter) or its authored recovery handler. This closes the pure proposal-to-roster transaction layer, but automatic wiring into `PuzzleSystem.update` and the Pygame `Game`/`LevelTwoPuzzle` loop, persistence, refuge navigation, and live school scatter dispatch remain outstanding. The existing Level 2 glowfish roster remains protected and is not automatically enrolled as prey.


#### Reachable refuge steering increment

`stepOwnedHunt(...)` / `step_owned_hunt(...)` inspect authored refuge rectangles for prey species carrying the `refuge_seeking` behavior tag. When a predator is visible, prey selects the nearest refuge whose direct approach segment is not blocked by a solid occluder, with stable coordinate tie-breaks, and receives a bounded `refuge` steering proposal toward its center. If no refuge has a clear approach, prey retains the existing bounded `evade` behavior. Existing in-refuge protection remains authoritative, and all movement remains a proposal for the caller to collision-resolve and commit. Mirrored tests cover reachable refuge selection and blocked-route fallback. This is deterministic direct-reachability selection, not general multi-waypoint pathfinding; navigation around intervening geometry remains a future extension.


#### Live puzzle-loop integration increment

The JavaScript `PuzzleSystem` and Pygame `LevelTwoPuzzle` now accept an optional `predatorPrey` / `predator_prey` definition containing validated species, directed relationships, a bounded stable-ID roster, world bounds, optional refuge/occluder rectangles, and puzzle-device tags. On each positive update, the runtime acquires and arbitrates targets, steps each owned encounter once, and commits movement, capture lifecycle, predator cooldown, ownership, hunt timers, and processed event IDs through the atomic frame adapter. The live roster is kept separate from player actors and puzzle-critical schools; player actors are never added to the prey roster. A `scatter` outcome dispatches to a school only when the captured prey carries that exact school `group_id`; protected or unrelated school members remain ineligible unless explicitly authored in the encounter roster and relationship.

JavaScript puzzle snapshots now include the optional live roster, assignments, hunt timers and frame tick, validate those values against the active authored species/relationship definitions, and restore them with the existing processed-event ledger. Older snapshots without an optional predator/prey section fall back to the authored initial roster. Pygame mirrors the live frame driver and bounded roster transaction in Level Two. The default campaign levels remain unchanged and no predator/prey content is enrolled in the protected Level 2 glowfish route by default. The integration is opt-in until a contained optional habitat is authored with explicit recovery and save/resume coverage.


#### Pygame live hunt snapshot parity

`LevelTwoPuzzle.snapshot_predator_prey()` and `restore_predator_prey(snapshot)` now mirror the JavaScript puzzle snapshot boundary for the opt-in live hunt runtime. The versioned payload contains the actor roster, exclusive assignments, hunt timers, processed capture-event IDs, and fixed-frame tick. Restore validates authored actor identities/species, world bounds, lifecycle/active consistency, relationship-compatible one-to-one assignments, predator-only hunt states, bounded unique event IDs, and a nonnegative tick before replacing any live runtime data. Invalid snapshots leave the running runtime unchanged. This API is intentionally scoped to the predator/prey subsystem; it does not claim to serialize all Level Two puzzle state or wire a complete Pygame save-file format.


#### Lifecycle eligibility and snapshot integrity hardening

The frame selector, retained-assignment validator and direct owned-hunt step now reject prey whose lifecycle is scattered, displaced, recovering or consumed; only active, fleeing and returned prey can be acquired. Predators carrying a cooldown hunt state are not offered new targets. Both JavaScript and Pygame snapshot restore paths now bind actor static metadata (including species, school group, protection and huntability) to the authored roster, validate one-to-one relationship-compatible assignments against active puzzle gates and hunt capacity, and bound saved movement/timer state. Regression tests cover stale assignment rejection, cooldown acquisition gating, and tampered snapshot metadata/assignments/timers.


#### Authored prey lifecycle recovery primitive

`stepPreyLifecycleRecovery(...)` / `step_prey_lifecycle_recovery(...)` now advance consumed, scattered, displaced, or already-recovering prey toward an explicit puzzle-authored recovery target using the shared bounded school-member movement primitive, world bounds, and axis-resolved solid collision. Recovering prey remains inactive until it reaches the target, at which point it becomes active with lifecycle `returned`. The `remain_absent` policy is an explicit no-op and never requires a target. The helper is pure and does not infer a spawn point from mutable actor coordinates. Both live puzzle runtimes now capture each actor's authored initial position for `respawn_at_origin` and accept a bounded per-actor `recoveryTargets` / `recovery_targets` map for `return_to_school`; missing school anchors are rejected at configuration time. Recovery movement is committed with the same roster transaction and therefore persists through the existing roster snapshot fields. The `remain_absent` policy stays inactive by design.

---

## F-06 Ecosystem Fields — Python/Pygame Design Contract

*Source: `docs/project/architecture/handoffs/F06_PYTHON_FIELD_DESIGN.md`*

Status: Python headless field evaluator, Level 2 school integration, authored campaign fields, generic movable-object field integration, flee-light gameplay, and custom-profile predator/prey runtime integration are implemented. Custom profiles advance deterministic hunt ownership, field-influenced pursuit/evasion, direct-reachable refuge selection, capture/lifecycle recovery, grouped school scatter/reform and validated checkpoint persistence. General multi-waypoint refuge pathfinding and full JavaScript/Pygame runtime fixture parity remain outside this slice.

### Purpose and relationship to the shared contract

This document translates the shared [F-06 Ecosystem Fields contract](#f-06-ecosystem-fields--authored-behavior-contract) into a Python/Pygame implementation boundary. The shared contract remains authoritative for authored semantics and JavaScript/Python behavioral parity. This document records the Python data-model, update-order, integration and test decisions needed before implementation.

The separate [F-06 Predator/Prey contract](#f-06-predatorprey--authored-behavior-contract) remains authoritative for hunting relationships, perception, pursuit, capture and prey recovery. Pure validation and target selection live in `orca_game/predator_prey.py`; pursuit/evasion decisions must not be folded into the field evaluator.

The Python port already has purpose-built magnetic movement in `orca_game.movable_objects`, Echo `magneticFields` adapters in `orca_game.bonus_runtime`, current/flow behavior, and authored creature/puzzle slices. These are precedents, not proof of a reusable ecosystem field system. Do not silently replace their tuning or progression behavior.

### Authored record and Python representation

Keep level-authored records plain-data and runtime-independent. Parse and validate them at the level/puzzle boundary; do not make Pygame surfaces, sprites, Rects, callbacks, or live creature objects part of the authored schema.

Shared authored record:

| Field | Contract |
|---|---|
| `id` | Stable unique string within the level |
| `type` | `attract`, `repel`, `flee_light`, or `lure` |
| `shape` | Initially `circle` only |
| `center` | Two finite world-space coordinates, logical pixels |
| `radius` | Finite positive world-space radius |
| `strength` | Finite non-negative acceleration magnitude, logical pixels/second² |
| `falloff` | `linear`, `smoothstep`, or `constant` |
| `targets` | Explicit allowlist of actor/object response tags; empty means no targets |
| `source_id` | Optional stable ID of a switch, lamp, call, or other source controller |
| `source_value` | Expected boolean or numeric controller value; defaults to `true` for on/off sources |
| `when` | Optional second `{deviceId, value}` condition for staged puzzles and latches |
| `enabled` | Optional boolean, default true |
| `max_acceleration` | Optional finite non-negative per-field cap |
| `occlusion` | `none` or `solid_geometry`; default none; `solid_geometry` only with `flee_light` |

Python runtime value objects now implemented in `orca_game/ecosystem_fields.py`:

- `FieldSpec`: frozen, slotted dataclass mirroring the validated authored record. Store center as a pair of floats and targets as a frozenset of strings.
- Source activation is supplied as a read-only mapping keyed by stable `source_id`; the field evaluator does not own switch or puzzle progression state.
- `FieldInfluence` is available as a transient result record; never serialize derived influences.
- The Level 2 glowfish school now declares explicit response tags at its `LevelTwoPuzzle` boundary; tags are validated against the shared allowlist and `field_immune` is exclusive. Other species/archetypes still need explicit response-tag integration; tags must never be inferred from sprite or display name.

Use explicit conversion from JSON/dict authored data into `FieldSpec`. Reject unknown keys/types where the shared schema requires strictness, duplicate IDs, NaN/infinity, negative strength, zero/negative radius, unknown tags, invalid falloff/shape/occlusion, and unresolved source IDs. Do not silently default a missing target list to “all”; an omitted/empty target list affects nothing.

### First movement integration: Level 2 glowfish school

`LevelTwoPuzzle` accepts optional `ecosystem_fields` and explicit `school_response_tags`. The Level 2 game loop supplies the world's solid platform rectangles to the puzzle update so `flee_light` fields configured with `occlusion="solid_geometry"` can use the same collision snapshot as school steering.

The evaluator's acceleration is layered onto the existing waypoint/whistle desired velocity, then capped at 1.35 times the active route speed. A field-steered segment that intersects padded solid geometry is rejected; the original route movement remains the fallback. Whistle-follow state is passed as the school's transient lure eligibility, and source IDs must resolve to known Level 2 puzzle state keys.

No fields are authored by default, so the existing Level 2 route and timing remain unchanged unless optional field definitions are supplied. The school plate latch, cache state, required objectives, and save data are not changed by field evaluation. Focused tests cover route layering, source activation, immunity, invalid tags/source IDs and flee-light occlusion; they are added but still require execution.
### Field type semantics

- **attract**: acceleration points from the target's center toward the field center.
- **repel**: acceleration points away from the field center.
- **flee_light**: repulsion with light-specific eligibility; it is active only while the referenced light/source is active and only affects creatures tagged `flee_light`. Optional solid-geometry occlusion blocks the emitter-to-creature segment.
- **lure**: attraction available only to a compatible creature while its explicit lure/call response state is active. It is not a permanent species-wide attraction switch.

A target must pass both sides of the allowlist: its authored target tag is named by the field, and its archetype/state declares that it can respond to the field type. Players, enemies, puzzle objects and companions are excluded unless specifically authored. `field_immune` excludes all field responses and is mutually exclusive with response tags in the initial contract.

### Influence, range and combination rules

For target center (p), field center (c), radius (r), distance (d=|c-p|), and normalized distance (u=clamp(1-d/r,0,1)):

- (d \ge r): zero influence.
- linear falloff: (f=u).
- smoothstep falloff: (f=u^2(3-2u)).
- constant falloff: (f=1) only for (d<r), with an intentional abrupt edge.
- acceleration magnitude: `strength * f`, limited by the field's optional cap and then by the shared total cap.
- at (d=0), direction and acceleration are zero; never invent a direction or divide by zero.

Evaluate in world coordinates using target centers, not camera/screen coordinates. Filter by source activation, target tags, creature response state, radius and occlusion before accumulating vectors. Sum vectors in stable field-ID order, then clamp the combined vector once to the shared acceleration cap. Multiple fields add; they do not overwrite each other. A disabled or inactive-source field contributes zero.

Use fixed simulation steps. The evaluator is a pure function of immutable field specs, source-state snapshot, target position/tags and collision geometry snapshot. It must not mutate authored data, consume random numbers, depend on dict iteration order, or apply frame-rate-dependent impulses.

The evaluator returns acceleration; it does not move entities, bypass collision, teleport, change puzzle state, or override player input. The caller integrates acceleration through the existing bounded movement step, speed limits, drag and collision solver. Establish one shared acceleration cap and units before implementation; do not reuse `MAX_MAGNETIC_STEP` as though it were an acceleration limit.

### Python integration boundaries

1. **Authored data boundary:** level builders/adapters convert raw records into validated immutable `FieldSpec` values. Keep raw source-style field records available for parity fixtures.
2. **Pure evaluator:** place the shared field math in a headless simulation module (proposed `orca_game/ecosystem_fields.py`). It must not import pygame or depend on `World`, renderers, or UI.
3. **Target adapters:** provide small adapters for creature and movable-object centers/tags. Do not make the evaluator depend on concrete Pygame sprites.
4. **Source state:** puzzle/device logic supplies a stable source-state snapshot. For a lamp, the source is on/off; for lure, the call state and eligible school are explicit. The evaluator does not toggle sources.
5. **Movement integration:** add the resulting acceleration to the actor's existing steering before speed clamp and collision resolution. Preserve species combat/pursuit priority and existing collision/bounds behavior.
6. **Puzzle integration:** puzzle systems consume stable creature/object occupancy and latched device state after movement. Field force itself never counts as plate occupancy or objective completion.
7. **Persistence:** serialize only authored controller/progression state and already-supported validated actor snapshots. Recompute transient field vectors after resume; never persist per-frame acceleration or derived influence lists.

For movable puzzle objects, retain `ObjectSpec`, `MovableObjectSet` and current `MagneticFieldSpec` behavior as a legacy adapter until parity fixtures prove a safe migration. The existing magnetic solver applies displacement per step, has polarity/controller semantics, a stop radius and a 16-pixel step cap; the generic contract is acceleration-based and supports multiple field types, tags and falloff. They are not interchangeable. Do not change Level 6 or Echo tuning as part of introducing the generic evaluator.

For creatures, keep field steering separate from predator/prey state transitions. Field acceleration may influence pursuit/evasion movement, but cannot authorize a hunt, select a prey target, perform capture, or override refuge protection.

### Creature response tags

Initial response tags:

- `attractible`: may respond to `attract`.
- `repellible`: may respond to `repel`.
- `lureable`: may respond to `lure` only while the matching lure/call state is active.
- `flee_light`: may respond to active `flee_light` sources.
- `field_immune`: ignores all fields.

Tags belong to stable species/archetype data. A creature may combine compatible tags. Runtime states such as dead, captured, stunned, recovering or inactive suppress field integration; define those exclusions explicitly at the actor adapter. Existing species movement and combat steering remains authoritative, with field influence bounded and blended rather than replacing the AI.

### Puzzle use cases and regression fixtures

1. **Level 6 magnetic core transfer — compatibility fixture.** A core is attracted toward one cradle and repelled toward another. The generic field fixture should model the same intended route, stops, bounds and collision outcome, but production migration waits for measured parity with the current purpose-built solver.
2. **Level 2 whistle/glowfish route — lure fixture.** A whistle activates a bounded lure for the eligible school. Fish follow it to a creature-only plate and optional cache. Keep the existing solo fallback and optional-route independence; players and unrelated creatures cannot satisfy the plate.
3. **Flee-light corridor — new fixture.** A switch powers a lamp; tagged light-shy creatures move away from its finite influence region into a reachable dark corridor and hold a creature-only plate. Cover lamp on/off, wall occlusion, blocked route, safe recovery and solo completion.
4. **Competing lure and light — vector fixture.** A lure attracts a creature while flee-light repels it. The combined vector is deterministic and capped; authored geometry leaves a reachable stable route/holding region.
5. **Repel exclusion zone — boundary fixture.** A repelling field discourages entry but remains a soft influence, not an invisible wall or substitute for solid collision.

Every mandatory objective remains deterministically solo-solvable. Optional co-op diversions may enrich or shorten a route but cannot be required. Recovery from displacement/reset must not duplicate creatures or incorrectly latch a device. Creature-only plates validate the intended actor tags and stable occupancy rules.

### Validation and acceptance plan before runtime rollout

#### Data validation
- Valid records for every field type and falloff.
- Duplicate/unknown IDs, malformed coordinates, non-finite numbers, invalid radius/strength/caps, unsupported shape/falloff/occlusion and unknown target tags fail with actionable errors.
- Missing source references and invalid source-state values fail closed.

#### Pure evaluator tests
- Exact center, just-inside, exact boundary and just-outside radius.
- Linear, smoothstep and constant falloff values.
- Attract/repel direction, zero-vector center behavior and no NaN/infinity.
- Two or more fields summing in stable ID order, cancellation and combined cap.
- Empty targets, incompatible response tags, field immunity, inactive source and disabled field.
- Lure inactive/active state; flee-light active/inactive state and solid-wall occlusion.
- Same input snapshots produce identical results independent of input container order.

#### Integration and parity
- Headless tests for acceleration integration, speed clamp, collision and world bounds.
- Regression fixtures preserve Level 2 solo fallback and Level 6/Echo movable-object behavior.
- Save/resume tests prove source/latch state restores while derived field vectors are recomputed.
- Mirror the same authored fixtures and expected vectors in JavaScript and Python with documented floating-point tolerance.
- Only after these pass should one existing puzzle migrate, followed by a dedicated playable flee-light route and full desktop/browser acceptance.

### Explicit non-goals

This design does not implement a general physics engine, fluid simulation, arbitrary field shapes, player control override, automatic target inference, predator/prey behavior, creature spawning, or new gameplay. It does not claim that generic field evaluation or creature response integration currently exists in Python.
