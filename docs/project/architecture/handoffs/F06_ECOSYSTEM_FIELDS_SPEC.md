# F-06 Ecosystem Fields — Authored Behavior Contract

Status: shared design contract; pure JavaScript and Python evaluators and first creature-school integrations are implemented. Level 2 now includes an optional switch-controlled flee-light field for the glowfish school, integrated with its creature-only plate route. Generic movable-object field integration is implemented for explicitly tagged pushable puzzle objects in both runtimes. Predator/prey species and directed relationship validation plus pure deterministic target selection are now implemented in both runtimes; pursuit/evasion gameplay remains outstanding.

## Goal and boundary

Define a reusable, data-authored field system for campaign and Echo ecosystems before adding runtime behavior. The first deliverable is the field contract shared by JavaScript and Pygame. Existing level-specific magnetic movement and whistle/lure behavior remain valid legacy implementations until each is deliberately migrated; do not silently change their tuning or progression.

The field system is environmental influence, not a general-purpose physics engine. It contributes bounded acceleration/steering to eligible actors and movable puzzle objects. It must not directly teleport actors, bypass collision, complete objectives, or override player input.

## Authored field types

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
- `occlusion?: "none" | "solid_geometry"` — defaults to none; solid geometry blocks light-based influence only when explicitly requested.

Unknown types, non-finite coordinates, non-positive radii, negative strengths, duplicate IDs, invalid target tags and unsupported falloff/shape values must fail level-data validation with an actionable error. Do not silently coerce malformed records.

## Influence and update rules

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

## Flee-light semantics

`flee_light` is a distinct repulsion source with light-specific eligibility and occlusion:

- It is authored at the light emitter position with a finite radius and strength, and targets only creature tags that declare `flee_light` response.
- It pushes away from the emitter using the same falloff and force-clamping rules as `repel`.
- The source is active only while its emitter is on (or its explicit `source_id` gate is satisfied). Turning the lamp off removes the influence on the next simulation step.
- If `occlusion="solid_geometry"`, test the segment from emitter to creature center against solid blocking geometry; opaque platforms/walls block the flee response. Decorative geometry and transparent/light-pass surfaces do not.
- Flee-light never damages, stuns, or directly despawns a creature. A creature that cannot find a collision-free route remains bounded by ordinary collision and may settle/oscillate; add steering damping to avoid high-frequency jitter.
- A creature may be attracted by a lure and repelled by flee-light simultaneously. The vectors combine, and the final acceleration cap applies. Authored puzzle layouts must provide a viable route rather than relying on force to move creatures through solid obstacles.

## Creature response contract

Creature archetypes declare response tags independently of their combat AI:

- `attractible`: responds to `attract` fields.
- `repellible`: responds to `repel` fields.
- `lureable`: responds to `lure` only while the matching lure/call state is active.
- `flee_light`: responds to active `flee_light` fields.
- `field_immune`: ignores all fields; mutually exclusive with the other response tags unless a future explicit exception is documented.

The response tags are authored per species, not inferred from display names. A creature can carry multiple compatible tags. Field steering is layered on top of its existing movement state with a bounded blend: apply environmental acceleration, then existing species movement/attack steering, then speed clamp and collision resolution. Species-specific attacks and target selection retain priority over ambient field drift. Dead, captured, stunned, recovering or otherwise inactive creatures do not accumulate field velocity; their transition rules must be explicit per state.

## Puzzle use cases and authored invariants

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

## Persistence, determinism and performance

- Persist authored field controls and puzzle latches only when they are genuine progression state.
- Do not serialize derived per-frame acceleration, calculated vectors, or transient visual effects. If creature velocity/state is already part of a validated encounter snapshot, preserve it under the existing bounded snapshot contract and recompute fields after restore.
- Reject snapshots with unknown field IDs, invalid controller states, non-finite values or impossible creature/object references; use the existing profile-only fallback rather than silently resetting a progressed encounter.
- Use fixed simulation steps and stable field ordering in both runtimes. Clamp total field count per level and evaluate only candidates whose bounding circles overlap the actor's broad-phase region.
- The same authored record and state must yield equivalent influence direction, falloff, gating and collision outcome in JavaScript and Pygame. Numeric tolerances may account for runtime floating-point differences; behavior and puzzle completion must match.

## Implementation sequence and acceptance

1. Add shared authored-data schema/validation and representative fixtures; no gameplay migration yet.
2. **Evaluator slice implemented:** pure JavaScript and Python evaluators now cover radius boundaries, all falloffs, center singularity, vector summation, clamping, gating, occlusion and deterministic ordering. Verify matching fixtures and runtime suites before treating cross-runtime parity as accepted.
3. **Creature response integration implemented:** Level 2's glowfish school has explicit response tags and bounded field acceleration in both runtimes. The first optional campaign field instance is a shell-plate-gated attractor that guides the school toward its optional cache plate; it does not latch the plate or affect mandatory completion.
4. Migrate one existing attract/repel puzzle (Level 6) behind parity tests, preserving its current authored behavior.
5. **Playable Level 2 flee-light slice authored in both runtimes:** a real toggle device controls a finite `flee_light` field targeting the glowfish school's explicit `flee_light` response tag. The field uses the runtime's solid collision rectangles for line-of-sight occlusion, blends with the existing shell-plate attractor, and steers toward the already-authored creature-only optional plate. Lamp state is puzzle state; acceleration is recomputed each update, and the existing bounded school recovery and latched plate remain in place. The lamp/cache route is optional and is not added to required campaign completion. Headless evaluator fixtures cover source gating, occlusion and recovery, and runtime integration tests compare actual school steering with the lamp off, exposed and behind a solid wall in both runtimes. Both renderers now show the active field radius and identify solid geometry as an occluder. Next: verify switch usability, plate dwell and route stability in live play, and verify that the projected shadow silhouette from the authored Level 2 coral baffle remains clearly readable and does not obscure the school route in live play.
6. Extend tagged movable-object field coverage to authored multi-field and occlusion scenarios; migrate whistle lure behavior only after the generic field evaluator and creature response layer are stable.
7. Add validated save/resume coverage, then desktop/browser acceptance and source-vs-Pygame playthroughs.

Acceptance is not met by a field rendering or a single level-specific force. It requires the shared schema, equivalent evaluators, creature response tags, a playable flee-light use case, deterministic puzzle/recovery behavior and regression coverage in both runtimes.
