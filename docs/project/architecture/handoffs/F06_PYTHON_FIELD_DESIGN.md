# F-06 Ecosystem Fields — Python/Pygame Design Contract

Status: Python headless field evaluator, Level 2 school integration, authored campaign fields, generic movable-object field integration, flee-light gameplay, and custom-profile predator/prey runtime integration are implemented. Custom profiles advance deterministic hunt ownership, field-influenced pursuit/evasion, direct-reachable refuge selection, capture/lifecycle recovery, grouped school scatter/reform and validated checkpoint persistence. General multi-waypoint refuge pathfinding and full JavaScript/Pygame runtime fixture parity remain outside this slice.

## Purpose and relationship to the shared contract

This document translates the shared [F-06 Ecosystem Fields contract](F06_ECOSYSTEM_FIELDS_SPEC.md) into a Python/Pygame implementation boundary. The shared contract remains authoritative for authored semantics and JavaScript/Python behavioral parity. This document records the Python data-model, update-order, integration and test decisions needed before implementation.

The separate [F-06 Predator/Prey contract](F06_PREDATOR_PREY_SPEC.md) remains authoritative for hunting relationships, perception, pursuit, capture and prey recovery. Pure validation and target selection live in `orca_game/predator_prey.py`; pursuit/evasion decisions must not be folded into the field evaluator.

The Python port already has purpose-built magnetic movement in `orca_game.movable_objects`, Echo `magneticFields` adapters in `orca_game.bonus_runtime`, current/flow behavior, and authored creature/puzzle slices. These are precedents, not proof of a reusable ecosystem field system. Do not silently replace their tuning or progression behavior.

## Authored record and Python representation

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
| `occlusion` | `none` or `solid_geometry`; default none |

Python runtime value objects now implemented in `orca_game/ecosystem_fields.py`:

- `FieldSpec`: frozen, slotted dataclass mirroring the validated authored record. Store center as a pair of floats and targets as a frozenset of strings.
- Source activation is supplied as a read-only mapping keyed by stable `source_id`; the field evaluator does not own switch or puzzle progression state.
- `FieldInfluence` is available as a transient result record; never serialize derived influences.
- The Level 2 glowfish school now declares explicit response tags at its `LevelTwoPuzzle` boundary; tags are validated against the shared allowlist and `field_immune` is exclusive. Other species/archetypes still need explicit response-tag integration; tags must never be inferred from sprite or display name.

Use explicit conversion from JSON/dict authored data into `FieldSpec`. Reject unknown keys/types where the shared schema requires strictness, duplicate IDs, NaN/infinity, negative strength, zero/negative radius, unknown tags, invalid falloff/shape/occlusion, and unresolved source IDs. Do not silently default a missing target list to “all”; an omitted/empty target list affects nothing.

## First movement integration: Level 2 glowfish school

`LevelTwoPuzzle` accepts optional `ecosystem_fields` and explicit `school_response_tags`. The Level 2 game loop supplies the world's solid platform rectangles to the puzzle update so `flee_light` fields configured with `occlusion="solid_geometry"` can use the same collision snapshot as school steering.

The evaluator's acceleration is layered onto the existing waypoint/whistle desired velocity, then capped at 1.35 times the active route speed. A field-steered segment that intersects padded solid geometry is rejected; the original route movement remains the fallback. Whistle-follow state is passed as the school's transient lure eligibility, and source IDs must resolve to known Level 2 puzzle state keys.

No fields are authored by default, so the existing Level 2 route and timing remain unchanged unless optional field definitions are supplied. The school plate latch, cache state, required objectives, and save data are not changed by field evaluation. Focused tests cover route layering, source activation, immunity, invalid tags/source IDs and flee-light occlusion; they are added but still require execution.
## Field type semantics

- **attract**: acceleration points from the target's center toward the field center.
- **repel**: acceleration points away from the field center.
- **flee_light**: repulsion with light-specific eligibility; it is active only while the referenced light/source is active and only affects creatures tagged `flee_light`. Optional solid-geometry occlusion blocks the emitter-to-creature segment.
- **lure**: attraction available only to a compatible creature while its explicit lure/call response state is active. It is not a permanent species-wide attraction switch.

A target must pass both sides of the allowlist: its authored target tag is named by the field, and its archetype/state declares that it can respond to the field type. Players, enemies, puzzle objects and companions are excluded unless specifically authored. `field_immune` excludes all field responses and is mutually exclusive with response tags in the initial contract.

## Influence, range and combination rules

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

## Python integration boundaries

1. **Authored data boundary:** level builders/adapters convert raw records into validated immutable `FieldSpec` values. Keep raw source-style field records available for parity fixtures.
2. **Pure evaluator:** place the shared field math in a headless simulation module (proposed `orca_game/ecosystem_fields.py`). It must not import pygame or depend on `World`, renderers, or UI.
3. **Target adapters:** provide small adapters for creature and movable-object centers/tags. Do not make the evaluator depend on concrete Pygame sprites.
4. **Source state:** puzzle/device logic supplies a stable source-state snapshot. For a lamp, the source is on/off; for lure, the call state and eligible school are explicit. The evaluator does not toggle sources.
5. **Movement integration:** add the resulting acceleration to the actor's existing steering before speed clamp and collision resolution. Preserve species combat/pursuit priority and existing collision/bounds behavior.
6. **Puzzle integration:** puzzle systems consume stable creature/object occupancy and latched device state after movement. Field force itself never counts as plate occupancy or objective completion.
7. **Persistence:** serialize only authored controller/progression state and already-supported validated actor snapshots. Recompute transient field vectors after resume; never persist per-frame acceleration or derived influence lists.

For movable puzzle objects, retain `ObjectSpec`, `MovableObjectSet` and current `MagneticFieldSpec` behavior as a legacy adapter until parity fixtures prove a safe migration. The existing magnetic solver applies displacement per step, has polarity/controller semantics, a stop radius and a 16-pixel step cap; the generic contract is acceleration-based and supports multiple field types, tags and falloff. They are not interchangeable. Do not change Level 6 or Echo tuning as part of introducing the generic evaluator.

For creatures, keep field steering separate from predator/prey state transitions. Field acceleration may influence pursuit/evasion movement, but cannot authorize a hunt, select a prey target, perform capture, or override refuge protection.

## Creature response tags

Initial response tags:

- `attractible`: may respond to `attract`.
- `repellible`: may respond to `repel`.
- `lureable`: may respond to `lure` only while the matching lure/call state is active.
- `flee_light`: may respond to active `flee_light` sources.
- `field_immune`: ignores all fields.

Tags belong to stable species/archetype data. A creature may combine compatible tags. Runtime states such as dead, captured, stunned, recovering or inactive suppress field integration; define those exclusions explicitly at the actor adapter. Existing species movement and combat steering remains authoritative, with field influence bounded and blended rather than replacing the AI.

## Puzzle use cases and regression fixtures

1. **Level 6 magnetic core transfer — compatibility fixture.** A core is attracted toward one cradle and repelled toward another. The generic field fixture should model the same intended route, stops, bounds and collision outcome, but production migration waits for measured parity with the current purpose-built solver.
2. **Level 2 whistle/glowfish route — lure fixture.** A whistle activates a bounded lure for the eligible school. Fish follow it to a creature-only plate and optional cache. Keep the existing solo fallback and optional-route independence; players and unrelated creatures cannot satisfy the plate.
3. **Flee-light corridor — new fixture.** A switch powers a lamp; tagged light-shy creatures move away from its finite influence region into a reachable dark corridor and hold a creature-only plate. Cover lamp on/off, wall occlusion, blocked route, safe recovery and solo completion.
4. **Competing lure and light — vector fixture.** A lure attracts a creature while flee-light repels it. The combined vector is deterministic and capped; authored geometry leaves a reachable stable route/holding region.
5. **Repel exclusion zone — boundary fixture.** A repelling field discourages entry but remains a soft influence, not an invisible wall or substitute for solid collision.

Every mandatory objective remains deterministically solo-solvable. Optional co-op diversions may enrich or shorten a route but cannot be required. Recovery from displacement/reset must not duplicate creatures or incorrectly latch a device. Creature-only plates validate the intended actor tags and stable occupancy rules.

## Validation and acceptance plan before runtime rollout

### Data validation
- Valid records for every field type and falloff.
- Duplicate/unknown IDs, malformed coordinates, non-finite numbers, invalid radius/strength/caps, unsupported shape/falloff/occlusion and unknown target tags fail with actionable errors.
- Missing source references and invalid source-state values fail closed.

### Pure evaluator tests
- Exact center, just-inside, exact boundary and just-outside radius.
- Linear, smoothstep and constant falloff values.
- Attract/repel direction, zero-vector center behavior and no NaN/infinity.
- Two or more fields summing in stable ID order, cancellation and combined cap.
- Empty targets, incompatible response tags, field immunity, inactive source and disabled field.
- Lure inactive/active state; flee-light active/inactive state and solid-wall occlusion.
- Same input snapshots produce identical results independent of input container order.

### Integration and parity
- Headless tests for acceleration integration, speed clamp, collision and world bounds.
- Regression fixtures preserve Level 2 solo fallback and Level 6/Echo movable-object behavior.
- Save/resume tests prove source/latch state restores while derived field vectors are recomputed.
- Mirror the same authored fixtures and expected vectors in JavaScript and Python with documented floating-point tolerance.
- Only after these pass should one existing puzzle migrate, followed by a dedicated playable flee-light route and full desktop/browser acceptance.

## Explicit non-goals

This design does not implement a general physics engine, fluid simulation, arbitrary field shapes, player control override, automatic target inference, predator/prey behavior, creature spawning, or new gameplay. It does not claim that generic field evaluation or creature response integration currently exists in Python.
