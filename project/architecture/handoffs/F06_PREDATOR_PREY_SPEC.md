# F-06 Predator/Prey — Authored Behavior Contract

Status: JavaScript and Python implement strict authored species/relationship validation, pure deterministic target selection, bounded target-retention hysteresis, exclusive deterministic hunt ownership, and a matching bounded pursuit/evasion steering primitive with world bounds, solid-rectangle blocking and refuge stopping, plus a pure timed hunt-state transition helper and idempotent caller-applied lifecycle outcome resolver for alert telegraphing, pursuit, capture readiness, cooldown, bounded recovery and explicit consume/scatter/drive-off outcomes. Reachable refuge navigation and live predator-to-school threat wiring remain outstanding; this contract remains authoritative. JavaScript and Python expose matching pure helpers for deterministic school-member destination assignment and bounded collision-aware movement. The JavaScript puzzle runtime now supports optional authored school-member rosters, explicit scatter triggering, member movement, visual rendering, creature-plate occupancy, and validated save/restore of member positions and scatter/reform timers. Pygame now exposes an opt-in Level 2 school-member runtime, individual member rendering, member-based creature-plate occupancy, and an explicit threat-scatter hook. Automatic predator-hunt threat dispatch and capture-outcome-to-roster lifecycle wiring remain outstanding.

## Goal and scope

Add a small, bounded, data-authored ecosystem layer in which compatible predator species can pursue and consume eligible prey, while prey species use avoidance, escape routes and refuges. The system must be deterministic, readable to the player, recoverable, and subordinate to authored puzzle progression.

This is not a general food-chain simulator, population model, gore system or player-combat replacement. It models only explicit encounter relationships authored for a level. No creature may hunt another species merely because it is smaller, shares a level, or happens to overlap its movement radius.

The behavior depends on the F-06 ecosystem field contract for environmental steering. Predator/prey perception and decision-making are a separate layer: fields can influence movement, but do not grant hunting permission or count as a successful capture.

## Authored species and relationship data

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

## Perception, target selection and pursuit rules

1. Use world-space creature centers and fixed simulation steps. A predator considers only living, active prey species listed in its authored relationship records and currently eligible under that relationship's gates.
2. Candidate prey must be within the predator's perception radius and have a collision-valid, reachable path under the current navigation/collision model. A direct line of sight may be required by the level's authored perception rule; opaque solid geometry blocks it. Do not allow perception through walls because two bounding circles overlap.
3. Choose the target deterministically: shortest squared distance first, then stable creature ID as a tie-breaker. Do not use list/dictionary iteration order or random target switching.
4. A predator enters `idle`, `alert`, `pursuit`, `capture`, `cooldown` or `recover` states. State transitions use authored thresholds and hysteresis so the predator does not flicker between targets at the perception boundary.
5. On detection, provide a readable telegraph (heading/pose/sonar cue or authored alert effect) before high-speed pursuit. Telegraph timing is bounded and deterministic. It must not pause the game or damage the prey.
6. Pursuit steers toward the target using bounded turn rate and pursuit speed. Apply field acceleration through the F-06 field evaluator, then species steering, speed clamp and ordinary collision resolution. A predator cannot tunnel through platforms, leave world bounds, teleport, or ignore hazards.
7. If the target exits perception, becomes ineligible, enters a protected refuge, or is no longer reachable for the authored grace interval, abandon pursuit and return to the authored patrol/roam/recovery state. Do not chase forever across the level.
8. Predators cannot target players, companions, bosses, puzzle props or protected quest creatures unless a separate explicit interaction contract is authored. The initial F-06 scope excludes predator attacks on players.
9. One prey actor may be assigned to at most one active hunt by default. The runtime ownership resolver preserves still-valid existing predator/relationship/prey assignments first, then uses deterministic augmenting-path matching to maximize the number of assigned predators (with distance and stable IDs as tie-breakers); it permits at most one target per predator and one predator per prey. Group hunts are not enabled by this resolver and require a separately authored extension. Avoid many predators stacking on one target or all switching targets simultaneously.

## Prey avoidance and escape

Prey species declare `evades` and an optional `refuge_seeking` behavior. They do not automatically flee every enemy; they react only to a compatible active predator relationship.

- A prey detects compatible predators within its authored threat radius, with a shorter release threshold (hysteresis) to avoid state flicker.
- Select an escape direction that increases distance from the predator while remaining inside world bounds and avoiding solid collision. If a valid refuge is available, prefer it according to authored refuge priority and path reachability.
- Prey movement uses bounded escape speed, turn rate and steering damping. No frame-rate-dependent impulses, random jitter or unbounded velocity.
- Schooling prey may use a bounded cohesion/separation term to avoid overlap, but school behavior must not override escape priority. A school may scatter briefly, then reform at its authored home region once no threat remains.
- A prey actor inside a valid refuge is protected from capture. Refuge volumes are explicit authored geometry/regions, not inferred from darkness or visual decoration. They must be reachable by the prey and must not trap it permanently.
- If no safe route exists, prey attempts bounded evasive movement and eventually returns to a safe fallback point/state; it must not oscillate indefinitely against a wall.

## Live school runtime integration

The JavaScript `PuzzleSystem` accepts optional `members` and `scatterSafePoints` on an authored school definition. Both are bounded, uniquely identified, and constrained to the school's authored world bounds. Schools without these fields retain the legacy single-centroid behavior.

An eligible encounter caller may invoke `scatterSchool(schoolId, threatPosition)`. The runtime deterministically assigns each member to a safe point, moves members with bounded fixed-step movement and solid-rectangle collision, holds the scattered state for the authored duration, and then reforms the group around the school centroid. A renewed trigger restarts the scatter hold. Member positions, lifecycle state, timers, and assigned destinations are included in puzzle snapshots and validated before restore. Member bodies are rendered individually and count toward creature-only pressure-plate occupancy.

The JavaScript `PuzzleSystem.applyHuntOutcomeToSchool(...)` bridge now accepts a capture-ready, exclusively owned hunt plus its stable event ID. It validates the relationship and actor species through `resolveHuntOutcome`, then dispatches scatter only when the relationship outcome is `scatter` and the prey's explicit `group_id` matches the requested authored school. Protected prey and unrelated groups are rejected; duplicate event IDs remain no-ops when the caller supplies its processed-ID ledger. The method returns the lifecycle event for caller-owned roster/persistence application and emits a school-outcome event; it does not select targets, assign hunts, or persist the processed-ID ledger itself. Thus the bridge is wired, but automatic live predator perception/ownership dispatch and atomic roster lifecycle application remain outstanding. The Pygame `LevelTwoPuzzle.apply_hunt_outcome_to_school(...)` now mirrors the JavaScript bridge: it validates a capture through `resolve_hunt_outcome`, requires the explicit `scatter` outcome and exact `group_id` match to `level-two-glowfish`, rejects protected prey/unrelated groups, and uses the caller-supplied processed-event ledger for duplicate suppression. Both bridges still return lifecycle transitions to the caller rather than mutating/persisting a shared predator/prey roster. Automatic live predator perception/ownership dispatch, atomic roster application at the scene boundary, processed-event persistence, and full scene-level parity remain outstanding. Existing protected Level 2 glowfish are not registered as prey and cannot be targeted by this bridge without an explicit relationship and matching group identity.

## Capture and feeding outcome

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

## Population and puzzle safety invariants

- Each level authors a finite initial creature roster with stable IDs and species IDs. Runtime behavior cannot create additional creatures without an explicit bounded spawn rule.
- Every creature has exactly one authoritative lifecycle state: active, fleeing, in-refuge, captured/consumed, scattered, recovering or returned. Invalid transitions are rejected.
- A creature consumed or displaced by an optional predator encounter cannot permanently remove the only actor needed for a mandatory creature-only plate, school relay, companion task or exit condition.
- Mandatory puzzle actors are protected by default. If a puzzle deliberately uses predation, it must include a deterministic replacement/recovery mechanism and prove that the main objective remains completable.
- Predator/prey interactions cannot toggle, satisfy or reset puzzle devices directly. Puzzle conditions observe valid actor presence/occupancy and explicit latches only.
- Creature-only plates validate the intended species/group tag and stable occupancy duration. A predator, player or unrelated movable object cannot substitute.
- Optional predation content never blocks the main exit, badge, checkpoint or save recovery.
- Environmental attract/repel/lure/flee-light fields can influence pursuit and evasion, but cannot bypass relationship permissions, refuges, collision or lifecycle rules.
- Sonar, sound radar and visual telegraphs should help players understand which creatures are hunting, fleeing, safe or regrouping without requiring color-only cues.

## Solo and co-op expectations

- Every mandatory campaign objective has a deterministic solo solution. No required prey capture, simultaneous baiting, two-player flanking, or split-screen timing is permitted.
- Co-op may allow one diver to distract/lead a predator while the other guides a school or activates a device, but this is an optional shortcut or alternate route only.
- Both divers observe the same authoritative creature state; creatures are simulated once per fixed update, never once per player.
- Player proximity does not automatically make a creature prey or predator. Any optional player-driven lure/bait action must be explicit, bounded, and must not make the diver a hunt target.
- Co-op recovery is shared consistently: a diver's death/respawn cannot duplicate, permanently delete or reset a creature differently depending on which player triggered it.
- A solo fallback must exist for every co-op-friendly creature plate or bait sequence, consistent with the existing Level 2 whistle-resonance fallback.

## Recovery, reset and persistence

- If prey is captured, trapped, displaced, or the predator becomes stuck, the level's authored recovery policy returns the ecosystem to a valid state without duplication.
- Recovery is idempotent: repeating it produces the same creature roster and puzzle state. It cannot replay feeding rewards or re-latch already completed objectives.
- Resetting a puzzle restores only the authored encounter's controlled creatures/fields and related transient states; it must not reset unrelated level progress.
- Checkpoint/death recovery follows the level's authored policy. Mandatory puzzle creatures return to a safe authored spawn or school anchor; optional consumed prey may remain absent only when the main route is unaffected.
- Persist stable roster IDs, species IDs, validated lifecycle state where necessary, and genuine puzzle latches. Do not persist derived steering vectors, target candidate lists, per-frame forces, transient telegraphs or stale line-of-sight results.
- If an encounter snapshot includes active hunt state, validate predator/prey IDs and relationship IDs against current authored data, enforce one-to-one hunt ownership and finite timers/velocities, and rebuild perception/navigation after restore. Reject malformed or impossible snapshots through the existing safe fallback path rather than silently dropping a creature.
- Fixed-step deterministic simulation, stable ID ordering and bounded timers must yield the same state transitions in JavaScript and Pygame for the same authored data and inputs.

## Initial authored scenarios

1. **Small-fish feeding demonstration (optional):** a single named predator species hunts one explicitly listed small-fish species in a contained, non-critical habitat. The fish can escape to a refuge; the outcome is non-graphic and bounded. No puzzle-critical school member is eligible.
2. **School escape corridor:** a small school detects a predator, scatters around an obstacle using reachable paths, then reforms at a safe anchor. The player can observe and optionally guide the school without being required to do so.
3. **Predator diversion puzzle (optional co-op assist):** one diver can use an authored lure/field to draw a predator away while the second opens a route. A solo route uses a timed gate or safe bypass; neither player is a valid prey target.
4. **Protected glowfish/cache route:** the existing Level 2 whistle-led glowfish school and creature-only plate remain protected from predation. A predator may appear in an adjacent optional habitat, but cannot consume the school members needed for the cache or interfere with the solo fallback.

## Current implementation slice

`src/worlds/PredatorPrey.js` and `ports/pygame/orca_game/predator_prey.py` provide matching headless foundations. Both validate species roles/capabilities and directed relationships, reject unknown/self/duplicate relationships and malformed thresholds/outcomes/recovery policies, and select the nearest eligible prey by distance then stable actor/relationship ID. Selection requires an active predator and prey, explicit relationship permission, perception range, clear straight-line reachability through solid geometry, satisfied puzzle tags and predator-count gates, available relationship hunt capacity, and an unclaimed, unprotected, huntable prey actor. Callers may supply the current target ID; a still-eligible current target is retained through a bounded release margin (default 1.25× perception radius, configurable only from 1× to 2×) before normal nearest-target selection resumes. This reduces target switching at the perception boundary without persisting or assigning hunt ownership. The selection layer returns a candidate only; `assignHuntOwnership` / `assign_hunt_ownership` resolve candidates into exclusive ownership records, retaining valid prior assignments before deterministic distance/ID arbitration. The matching `stepPredatorPreySteering` / `step_predator_prey_steering` primitives provide bounded movement for an explicitly supplied focus. These pure helpers do not mutate actor state or apply lifecycle effects. `stepHuntState` / `step_hunt_state` advances only bounded intent/timer state and emits a one-step capture-ready signal. `resolveHuntOutcome` / `resolve_hunt_outcome` then validates matching exclusive ownership, an enabled relationship whose predator/prey species exactly match the actor records, and capture state; it emits one stable-ID idempotent lifecycle event for consume/scatter/drive-off, and returns explicit prey/predator transition records; it never mutates live actors, rosters, puzzles or persistence. Callers remain responsible for atomically applying the returned transitions and persisting processed event IDs. `applyHuntOutcomeToRoster` / `apply_hunt_outcome_to_roster` atomically apply a resolved event to a copied stable-ID roster, reject unknown/inactive actors and impossible lifecycle/cooldown transitions before returning any changes, and keep processed event IDs idempotent. `planSchoolScatterDestinations` / `plan_school_scatter_destinations` assign stable member IDs to authored safe points in deterministic order (farthest from the current threat first, then point ID); `stepSchoolMemberMovement` / `step_school_member_movement` advances one member toward its assigned point with a fixed dt/speed bound, world-bound clamping, axis-resolved solid-rectangle blocking and an arrival signal. These helpers are pure and do not yet mutate live school rosters or actor positions. The Level 2 glowfish school is not registered as prey and has no hunt relationship.

## Implementation and acceptance sequence

1. [x] Add validated species and directed relationship data records; test unknown IDs, invalid ranges, forbidden relationships, duplicate IDs and malformed outcomes/recovery policies in both runtimes.
2. [x] Implement pure deterministic target eligibility and selection in JavaScript and Pygame. Tests cover perception boundaries, solid occlusion, stable tie-breaking, puzzle gates, predator-count thresholds, hunt caps and protected/inactive/claimed prey. Full navigation/pathfinding and integrated pursuit-state transitions remain part of the next movement/state-machine slice.
3. [partial] Add bounded deterministic pursuit/evasion steering, target-retention hysteresis, exclusive ownership and pure timed hunt-state transitions; tests cover steering bounds, target retention, ownership, alert telegraphing, capture readiness and bounded loss recovery. Still required: wire state/ownership/outcome application into live actors, reachable refuge navigation and explicit no-player-target integration.
4. [partial] Add pure idempotent consume/scatter/drive-off lifecycle outcome records with stable event IDs and caller-owned application; still required: wire the atomic roster adapter into live actor systems and test full encounter roster accounting.
5. [partial] Add the pure school scatter/reform intent timer with threat interruption and bounded recovery to schooling, deterministic safe-point assignment and bounded collision-aware member movement helpers; still required: wire helpers into live school actors, validate authored member/safe-point rosters, implement atomic school roster recovery and add protected-creature integration tests.
6. Add save/resume validation for roster/lifecycle/hunt state and cross-runtime parity fixtures.
7. Only then author optional predator/prey puzzle content and consider migrating any existing creature AI. Do not alter the Level 2 glowfish route or existing enemy combat state machines as an incidental side effect.

Acceptance requires matching JS/Pygame species/relationship schemas, deterministic pursuit and evasion, explicit refuge and lifecycle handling, safe save/resume, solo completion of all mandatory objectives, co-op equivalence, and regression coverage. A chase animation or proximity-based despawn alone does not satisfy F-06 predator/prey behavior.


### Persisted hunt-outcome idempotency
Both school outcome bridges now maintain a bounded, runtime-owned ledger of processed capture event IDs. JavaScript puzzle snapshots serialize and validate the ledger; Pygame school-runtime snapshots do the same, preserving compatibility with older snapshots that omit it. A duplicate capture is therefore rejected after save/restore without requiring the caller to reconstruct and pass an external ledger. The ledger is capped at 512 unique IDs; when full, a new outcome is rejected before school state changes. The atomic roster adapter validates any persisted `lifecycle_state` against the shared lifecycle-state set; JavaScript and Pygame regression tests reject unknown states before applying an event. This persists event deduplication alongside school scatter state, but it does not yet persist or apply the predator/prey actor roster transitions (consume, return-to-school recovery, or drive-off). Live predator perception and exclusive hunt ownership dispatch are still not connected to the school runtime.


### School bridge atomic roster handoff
The JavaScript `PuzzleSystem.applyHuntOutcomeToSchool(...)` and Pygame `LevelTwoPuzzle.apply_hunt_outcome_to_school(...)` optionally accept the caller's full `creatureRoster` / `creature_roster`. When supplied, each bridge first runs the matching pure atomic roster adapter against the resolved capture event and current processed-event ledger. Only a valid roster transition is allowed to trigger school scatter; the returned result includes the copied roster with prey lifecycle and predator cooldown transitions. The caller-owned input roster is never mutated. Omitting the optional roster preserves the prior event-only bridge contract. This closes the adapter-to-school bridge gap, but callers still own committing the returned roster as one scene-level transaction; live perception, target selection and hunt ownership dispatch are not automatically wired.


### Composed owned-hunt frame step
`stepOwnedHunt(...)` / `step_owned_hunt(...)` now compose the already-assigned predator/prey pair into one deterministic encounter tick. They validate exact actor/relationship/ownership identity and species roles, evaluate bounded perception and solid-occluder visibility, advance the existing alert/pursuit/capture/cooldown state machine, and return bounded pursuit/evasion movement proposals for the actors that can perceive one another. The helpers do not mutate actor positions, assign ownership, apply capture outcomes, or commit scene state; callers still apply the returned proposals and lifecycle events in their authoritative fixed-step transaction. Protected, inactive, hunt-disabled, mismatched, or occluded targets do not advance a visible hunt. Mirrored JS/Pygame tests cover alert-to-pursuit progression, movement proposal generation, ownership mismatch rejection, occlusion and input immutability.


## Frame-level acquisition and dispatch increment

`stepPredatorPreyFrame(...)` / `step_predator_prey_frame(...)` now compose the existing pure primitives for a complete fixed-step predator pass. The coordinator counts active predators by species, enumerates deterministic prey candidates for each predator (including alternate targets needed by augmenting-path ownership), respects relationship puzzle tags and `max_active_hunts`, preserves still-valid prior assignments within the existing target-retention margin, arbitrates one-to-one predator/prey ownership, and returns one `stepOwnedHunt(...)` / `step_owned_hunt(...)` proposal per assignment. Invalid/stale ownership is discarded before capacity accounting. The coordinator does not mutate actors, commit movement, resolve capture outcomes, update a school roster, or persist ownership/hunt timers; those remain the authoritative scene caller's responsibilities. The Pygame owned-hunt cooldown now falls back to the predator species cooldown when no relationship override is authored, matching JavaScript.

Mirrored regression coverage exercises multi-predator/multi-prey acquisition, exclusive targets, relationship hunt caps, non-mutation of actor inputs, and the Pygame species-cooldown fallback. This closes the pure frame-coordination layer; it does not yet wire automatic encounters into the JavaScript `PuzzleSystem` update loop or Pygame level/game update loop, nor does it atomically apply capture events to the shared live roster.


### Atomic frame commit adapter
`commitPredatorPreyFrame(...)` / `commit_predator_prey_frame(...)` now provide the paired commit boundary for a `stepPredatorPreyFrame(...)` proposal. They apply bounded movement proposals to a copied roster, resolve capture-ready encounters into stable event IDs, atomically apply prey lifecycle and predator cooldown transitions through the roster adapter, update the caller-owned hunt-state map, and release completed predator assignments. The caller must persist the returned roster, assignments, hunt states, and processed-event ledger together; no input roster or runtime object is mutated. The adapter validates roster identity, relationship identity, and a bounded idempotency ledger. Outcomes are returned for the scene to route to an explicitly matching school bridge (scatter) or its authored recovery handler. This closes the pure proposal-to-roster transaction layer, but automatic wiring into `PuzzleSystem.update` and the Pygame `Game`/`LevelTwoPuzzle` loop, persistence, refuge navigation, and live school scatter dispatch remain outstanding. The existing Level 2 glowfish roster remains protected and is not automatically enrolled as prey.


### Reachable refuge steering increment

`stepOwnedHunt(...)` / `step_owned_hunt(...)` inspect authored refuge rectangles for prey species carrying the `refuge_seeking` behavior tag. When a predator is visible, prey selects the nearest refuge whose direct approach segment is not blocked by a solid occluder, with stable coordinate tie-breaks, and receives a bounded `refuge` steering proposal toward its center. If no refuge has a clear approach, prey retains the existing bounded `evade` behavior. Existing in-refuge protection remains authoritative, and all movement remains a proposal for the caller to collision-resolve and commit. Mirrored tests cover reachable refuge selection and blocked-route fallback. This is deterministic direct-reachability selection, not general multi-waypoint pathfinding; navigation around intervening geometry remains a future extension.


### Live puzzle-loop integration increment

The JavaScript `PuzzleSystem` and Pygame `LevelTwoPuzzle` now accept an optional `predatorPrey` / `predator_prey` definition containing validated species, directed relationships, a bounded stable-ID roster, world bounds, optional refuge/occluder rectangles, and puzzle-device tags. On each positive update, the runtime acquires and arbitrates targets, steps each owned encounter once, and commits movement, capture lifecycle, predator cooldown, ownership, hunt timers, and processed event IDs through the atomic frame adapter. The live roster is kept separate from player actors and puzzle-critical schools; player actors are never added to the prey roster. A `scatter` outcome dispatches to a school only when the captured prey carries that exact school `group_id`; protected or unrelated school members remain ineligible unless explicitly authored in the encounter roster and relationship.

JavaScript puzzle snapshots now include the optional live roster, assignments, hunt timers and frame tick, validate those values against the active authored species/relationship definitions, and restore them with the existing processed-event ledger. Older snapshots without an optional predator/prey section fall back to the authored initial roster. Pygame mirrors the live frame driver and bounded roster transaction in Level Two. The default campaign levels remain unchanged and no predator/prey content is enrolled in the protected Level 2 glowfish route by default. The integration is opt-in until a contained optional habitat is authored with explicit recovery and save/resume coverage.


### Pygame live hunt snapshot parity

`LevelTwoPuzzle.snapshot_predator_prey()` and `restore_predator_prey(snapshot)` now mirror the JavaScript puzzle snapshot boundary for the opt-in live hunt runtime. The versioned payload contains the actor roster, exclusive assignments, hunt timers, processed capture-event IDs, and fixed-frame tick. Restore validates authored actor identities/species, world bounds, lifecycle/active consistency, relationship-compatible one-to-one assignments, predator-only hunt states, bounded unique event IDs, and a nonnegative tick before replacing any live runtime data. Invalid snapshots leave the running runtime unchanged. This API is intentionally scoped to the predator/prey subsystem; it does not claim to serialize all Level Two puzzle state or wire a complete Pygame save-file format.


### Lifecycle eligibility and snapshot integrity hardening

The frame selector, retained-assignment validator and direct owned-hunt step now reject prey whose lifecycle is scattered, displaced, recovering or consumed; only active, fleeing and returned prey can be acquired. Predators carrying a cooldown hunt state are not offered new targets. Both JavaScript and Pygame snapshot restore paths now bind actor static metadata (including species, school group, protection and huntability) to the authored roster, validate one-to-one relationship-compatible assignments against active puzzle gates and hunt capacity, and bound saved movement/timer state. Regression tests cover stale assignment rejection, cooldown acquisition gating, and tampered snapshot metadata/assignments/timers.


### Authored prey lifecycle recovery primitive

`stepPreyLifecycleRecovery(...)` / `step_prey_lifecycle_recovery(...)` now advance consumed, scattered, displaced, or already-recovering prey toward an explicit puzzle-authored recovery target using the shared bounded school-member movement primitive, world bounds, and axis-resolved solid collision. Recovering prey remains inactive until it reaches the target, at which point it becomes active with lifecycle `returned`. The `remain_absent` policy is an explicit no-op and never requires a target. The helper is pure and does not infer a spawn point from mutable actor coordinates. Both live puzzle runtimes now capture each actor's authored initial position for `respawn_at_origin` and accept a bounded per-actor `recoveryTargets` / `recovery_targets` map for `return_to_school`; missing school anchors are rejected at configuration time. Recovery movement is committed with the same roster transaction and therefore persists through the existing roster snapshot fields. The `remain_absent` policy stays inactive by design.
