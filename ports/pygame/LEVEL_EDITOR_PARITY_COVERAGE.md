# Pygame Level Editor — Campaign Parity Coverage Audit

Status: initial source inventory, 2026-12-12  
Scope: `ports/pygame/` only  
Target: complete gameplay-data recreation for campaign levels 1–21, as required by §15 of `LEVEL_EDITOR_AGENT_BRIEF.md`.

This document is the first implementation artifact for the full-parity requirement. It records the source/runtime systems found in the Pygame port, maps each campaign stage to its principal authored mechanic module, and identifies the immediate schema/editor gaps. It is not a claim that the editor can currently recreate these stages.

## 1. Audit method and boundaries

The inventory is based on the Pygame campaign layout factory in `orca_game/world.py`, the level-specific puzzle modules imported by `orca_game/game.py`, and the shared runtime modules those puzzle definitions use. Level 1's layout is the final/default branch of `create_campaign_level(1)`; levels 2–21 have named layout factories in `world.py`.

The level-specific puzzle source map is explicit in `game.py`:

- Levels 1–4: `puzzle.py`
- Levels 5–21: `level_five.py` through `level_twenty_one.py`
- Shared mechanics also live in `environment.py`, `light_beams.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py`, `predator_prey.py`, and `surface.py`.

The table below is a source-level feature inventory, not yet a field-by-field extraction of every literal. The next audit pass must enumerate every constructor argument, tuple/dictionary field, transition, dependency and runtime hook in these modules before the schema is considered complete.

## 2. Campaign coverage matrix

| Level | Authored layout source | Puzzle / mechanic source | Mechanic families identified in source |
|---:|---|---|---|
| 1 | `world.py` — default branch of `create_campaign_level(1)` | `puzzle.py` — `LevelOnePuzzle` | Ordered coral devices and prerequisites; shootable timed seedshot bud; required-device completion; state-gated directional currents and swim-surface multipliers; Coral Warden weakness window. |
| 2 | `world.py` — `_create_coral_level_two` | `puzzle.py` — `LevelTwoPuzzle` | Ordered anemone sequence; pressure plate; movable pearl-shell weight with discrete stops; directional current; attract/flee ecosystem fields with source links, target tags and solid-geometry occlusion; school route and optional ecosystem/predator-prey behaviours. |
| 3 | `world.py` — `_create_coral_level_three` | `puzzle.py` — `LevelThreePuzzle` | Four-heart dependency chain; hidden device revealed by sonar; required-state completion; restored current field; timed boss vulnerability window. |
| 4 | `world.py` — `_create_sunken_ruins_level_four` | `puzzle.py` — `LevelFourPuzzle` | Multi-stage light reflection; mirror normals/orientations; prisms and receivers; bounce limits; magnetic relic, magnetic field and cradle; optional shield and harmful beam; required receiver/device states. |
| 5 | `world.py` — `_create_sunken_ruins_level_five` | `level_five.py` — `LevelFivePuzzle` | Required relic/weight puzzle; movable objects; magnetic field; object cradles and stop positions; light/device progression (full constants and transitions require detailed extraction). |
| 6 | `world.py` — `_create_sunken_ruins_level_six` | `level_six.py` — `LevelSixPuzzle` | Multi-field movable core; discrete core fields/stops; west/east cradles; required state sequence; magnetic/field-driven object movement. |
| 7 | `world.py` — `_create_deep_trench_level_seven` | `level_seven.py` — `LevelSevenPuzzle` | Required trench puzzle states; authored echo surfaces/material interactions; sonar/light or sound study interactions (exact data fields to extract). |
| 8 | `world.py` — `_create_deep_trench_level_eight` | `level_eight.py` — `LevelEightPuzzle` | Echo surfaces; vent currents; required echo/device progression; timed or state-dependent current effects. |
| 9 | `world.py` — `_create_deep_trench_level_nine` | `level_nine.py` — `LevelNinePuzzle` | Rift echo surfaces; crystal object and relay plate; movable/relay interactions; required puzzle states. |
| 10 | `world.py` — `_create_kelp_forest_level_ten` | `level_ten.py` — `LevelTenPuzzle` | Ordered seedling/root-switch sequence; kelp ecosystem fields; root anchors; root currents; field source/target configuration. |
| 11 | `world.py` — `_create_kelp_forest_level_eleven` | `level_eleven.py` — `LevelElevenPuzzle` | Ordered spore-bell sequence; garden anchors and current; living-school entity group/members; glowfish route and route devices. |
| 12 | `world.py` — `_create_kelp_forest_level_twelve` | `level_twelve.py` — `LevelTwelvePuzzle` | Ordered spore-pillar sequence; cathedral anchors/currents; companion task and its target/state requirements. |
| 13 | `world.py` — `_create_arctic_ice_shelf_level_thirteen` | `level_thirteen.py` — `LevelThirteenPuzzle` | Breath holes/safe pockets; ice mirrors and light-reflection puzzle; required mirror/device states; Arctic surface/breath interactions. |
| 14 | `world.py` — `_create_arctic_ice_shelf_level_fourteen` | `level_fourteen.py` — `LevelFourteenPuzzle` | Moving ice floes; floe routes/stops; ice currents; water basins; buoyancy stiffness, water drag, angular drag, maximum speed and mooring radius. |
| 15 | `world.py` — `_create_arctic_ice_shelf_level_fifteen` | `level_fifteen.py` — `LevelFifteenPuzzle` | Ordered low/vault/crown beacon sequence; required beacon states; Arctic progression and boss/puzzle gating. |
| 16 | `world.py` — `_create_hadal_depths_level_sixteen` | `level_sixteen.py` — `LevelSixteenPuzzle` | Explicit device definitions; pressure fields; ordered device prerequisites; deep-pressure environment interactions. |
| 17 | `world.py` — `_create_hadal_depths_level_seventeen` | `level_seventeen.py` — `LevelSeventeenPuzzle` | Explicit Hadal device definitions; required state sequence; level-specific interaction and reveal rules (full transitions require detailed extraction). |
| 18 | `world.py` — `_create_hadal_depths_level_eighteen` | `level_eighteen.py` — `LevelEighteenPuzzle`; `PressureDepthSystem` | Pressure-zone bounds; pressure domes; emitter and relay; directional pressure fields; max exposure, exposure/recovery rates, warning threshold, grace period, damage interval and pulse timings. |
| 19 | `world.py` — `_create_nordic_realms_level_nineteen` | `level_nineteen.py` — `LevelNineteenPuzzle`; `NornsShadeSystem` | Ordered runes and fjord gate; hidden/revealed devices; echo surfaces with material profiles; current and player gravity field; light source/mirror/receiver network; bounded recorded shade actor with allowed interactions and timing/sample limits. |
| 20 | `world.py` — `_create_nordic_realms_level_twenty` | `level_twenty.py` — `LevelTwentyPuzzle` | West/east movable weights and stop positions; root current fields; player gravity field; level-specific state/dependency rules. |
| 21 | `world.py` — `_create_nordic_realms_level_twenty_one` | `level_twenty_one.py` — `LevelTwentyOnePuzzle` | Ordered fjord runes; root valve/anchor/cradle; player and root gravity fields; root current and anchor speed; hidden aurora receiver; sanctum wheel/prism; boss station; boss weakness window and cooldown; solo/duet state rules. |

## 3. Shared runtime mechanic catalogue

The following modules are part of the authored-level data contract and must be represented by the editor's schema/inspectors. They are not merely renderer effects.

| Runtime module | Data / behaviour that the editor must expose |
|---|---|
| `puzzle.py` | Device IDs, positions, labels, required flags/values, prerequisite references, hidden/shootable flags, ordered sequences, interaction radius, sonar range, timers, boss weakness windows, current rectangles/vectors/surface multipliers, light mirror normals and receiver requirements. |
| `level_five.py`–`level_twenty_one.py` | Each stage's complete device graph, object specs, fields, anchors, routes, echo surfaces, state counters, hidden conditions, cooldowns and puzzle-specific transition rules. Do not flatten these to a generic list of decorative devices. |
| `environment.py` | Breath zone bounds and pockets; air capacity/drain/refill/warning/grace/damage values; directional pressure field geometry/vector/strength; pressure dome bounds; glow-source and light-propagation configuration. |
| `light_beams.py` | Light source origin/direction/range; mirror positions/radii/orientation normals; prism/receiver/blocker definitions; maximum bounces/segments; occlusion and resulting beam path. |
| `movable_objects.py` | Object IDs, dimensions, allowed movement bounds, authored stops, snap radius, magnetic field IDs/radii/targets and initial/current discrete state. |
| `ecosystem_fields.py` | Field IDs/types/shapes/centres/radii/strength/falloff/target tags/source IDs/occlusion/max acceleration. |
| `school_runtime.py`, `predator_prey.py` | Entity group/member definitions, species/relationships, routes, response tags, attraction/flee/hunt settings and deterministic runtime state that is part of authored gameplay. |
| `surface.py` | Surface profile, waterline/openings, ice cover/breach configuration and surface-action settings; distinguish authored profile data from runtime-derived state. |
| `game.py`, `bosses.py` | Level-number-selected puzzle system, boss identity/station/arena, prerequisites, vulnerability windows/cooldowns/weakness labels and trigger conditions. |

## 4. Current editor and file-format coverage

Current implementation inspected on `main`:

- `custom_level.py` uses JSON format version 1. Its explicit collections are platforms, hazards, decorations, enemies and collectibles, plus start/exit, background/theme, objective and one boss ID.
- `CampaignLevel` carries only the base geometry/entity collections and optional `surface_profile`. The level-specific puzzle/environment/network definitions are not fields on that model.
- `from_campaign_level()` exports only those base collections and sets the objective to `reach_exit`. It does not serialize the level-specific puzzle modules or their referenced mechanic data.
- `to_campaign_level()` constructs only the base `CampaignLevel` fields. Unknown top-level JSON keys survive generic `loads_level()`/`dumps_level()` document IO, but that does not make imported campaign mechanics round-trip: the authored-level importer currently creates a new base document rather than retaining the original mechanic source payload.
- The current editor palette in `editor/app.py` includes select/pan/erase, platform/one-way/slope, spikes/vent, enemy types, collectibles, start/exit, bosses and decorations. There are no dedicated palette tools for puzzle devices, switches, mirrors, receivers, fields, pressure zones, breath pockets, movable objects, floes, routes or boss stations.
- The current inspector and validation paths therefore cannot edit or validate the full mechanic graph. The visible level geometry is not evidence of gameplay parity.

**Immediate conclusion:** authored-level import is currently a base-layout conversion, not a gameplay-complete import. Special mechanics must be added to a versioned document model and preserved as structured data before the editor can safely claim import/edit/export support.

## 5. Confirmed parity gaps to close

1. **Authored level data is split across modules.** The import path must gather the layout plus the correct level-specific puzzle and environment definitions without mutating the campaign source modules.
2. **The data model is too narrow.** Add a versioned mechanic document (or equivalent typed sections) for puzzle graphs, fields, light networks, movable objects, water/breath/pressure systems, floes, routes, echo surfaces and boss encounter configuration.
3. **References need stable IDs.** Device prerequisites, field source IDs, movable-object targets, receivers, routes and boss triggers must validate as references rather than remain untyped strings hidden in Python.
4. **Runtime reconstruction needs an explicit contract.** Define how a custom document selects/constructs each mechanic system. Avoid hard-coded campaign-number branches for custom documents; use data-driven runtime factories/adapters and keep campaign behaviour unchanged.
5. **Unknown data must survive import.** Retain raw source payloads for fields not yet editable; surface a visible “preserved but not editable” warning. A save/reopen cycle must not discard them.
6. **Editor interaction needs mechanic-specific inspectors.** Generic text blobs are not sufficient for sequence ordering, vector/rectangle geometry, mirror normals, linked sources, object stops, timers, state transitions or graph dependencies.
7. **Parity tests need source comparisons.** Add snapshots of all 21 source mechanic definitions and assert import → serialize → deserialize → reconstruct retains the authored values and references. Add representative runtime play-tests for every mechanic family.

## 6. Next implementation sequence

1. Complete a literal-level extraction pass for every level module and shared mechanic constructor: list each field, default, ID, reference, transition and runtime consumer.
2. Define typed, versioned schema sections and a lossless raw-extension mechanism; document migration from v1.
3. Implement import adapters for all campaign levels that preserve the full mechanic source data, even before every inspector is available.
4. Add schema validation for IDs, references, ranges, ordered sequences and incomplete mechanic configurations.
5. Add mechanic inspectors and visual overlays in small families (devices/graphs, light, movable objects/fields, breath/pressure/water, floes/routes, boss rules).
6. Implement data-driven custom runtime reconstruction and add parity/play-test tests before declaring any family complete.

## 7. Verification status

This document was prepared from source inspection of the Pygame files listed above. No Python test suite, type check, compile check, interactive desktop run or gameplay parity test was executed as part of this inventory change. The table is an initial high-level inventory; detailed field-by-field extraction remains an explicit next step.


## 8. Runtime bridge and existing test coverage

A follow-up inspection of `custom_puzzle.py`, `game.py` and `tests/test_custom_level.py` confirms the gap is present at runtime, not only in the file format:

- `Game` selects the authored puzzle implementation by campaign level number (1–21). A custom level is assigned internal level number `0` and receives `CustomLevelPuzzle` instead.
- `CustomLevelPuzzle` currently implements only the five v1 objectives. Its device list is empty, and its interaction, sonar, environment, current, companion, anchor, shade and floe hooks are no-ops or inert defaults.
- `Game` creates the level-18 pressure-depth system only when `level_number == 18`. Surface simulation is only created when `CampaignLevel.surface_profile` is present; the v1 custom conversion does not populate that field.
- Consequently, importing the geometry of a pressure, breath/surface, floe, light or device-puzzle stage into a custom level cannot reproduce the authored mechanic simply by launching the custom runtime.

Existing tests in `tests/test_custom_level.py` include `test_authored_campaign_level_simple_fields_can_be_imported`, which exercises base-field conversion for the authored levels, plus tests for custom enemy placement, v1 objectives and campaign-save isolation. Those tests do not compare or reconstruct the per-level puzzle/environment definitions. The current test coverage therefore validates the v1 subset, not the new full-parity acceptance criterion.

### Runtime design implication

The next implementation must replace the custom puzzle's inert defaults with a data-driven mechanic runtime contract. It must not route custom levels through campaign level-number branches. A custom document should explicitly carry its puzzle graph and mechanic configuration, and the runtime should construct the corresponding generic systems from that data. Campaign stages should continue using their existing authored puzzle classes unchanged.


## 9. Implemented preservation bridge (PR: lossless campaign mechanic source)

The next implementation slice adds a preservation envelope to campaign imports in `custom_level.py`:

- `from_campaign_level()` now attaches a `campaign_mechanics` object for authored levels 1–21.
- The envelope identifies the campaign level and schema version, and stores the level's puzzle-definition module plus shared mechanic modules as inert UTF-8 source strings with SHA-256 checksums.
- Levels 1–4 preserve `puzzle.py`; levels 5–21 preserve their matching `level_five.py` … `level_twenty_one.py` module.
- All snapshots also preserve the shared environment, light-beam, movable-object, ecosystem-field, school-runtime, predator-prey and surface modules.
- Validation checks the envelope structure, unique safe module filenames and each source checksum. The source is never imported or executed by the custom-level loader.
- Ordinary document JSON serialization retains the full envelope. The editor's import status now accurately says the mechanic source is preserved but is not yet editable or active in custom play.

This is deliberately an intermediate safety measure, not a complete mechanic data model. The envelope contains source text, not typed device/field/route objects; it is not suitable for direct editing, visual previews, validation of internal puzzle references, or runtime reconstruction. The custom-level runtime still does not activate the campaign puzzle/environment systems. A subsequent phase must translate the source definitions into typed JSON mechanic records and add data-driven runtime adapters. Do not mark any campaign level gameplay-equivalent based on this preservation bridge alone.

### Preservation bridge tests added

The campaign import parameterized test now checks all 21 levels for a mechanic envelope, all eight expected source modules, checksum-valid structure, and equality after JSON dump/load. A separate test corrupts a preserved source string and asserts that validation detects the checksum mismatch.

Test execution status for this PR must be taken from its actual GitHub Actions run; source edits alone are not evidence that the tests pass.


The same implementation slice also adds a typed JSON `surface_profile` for the Arctic surface extension: waterline, uniquely identified openings, breach speed, air gravity, airtime, spyhop timing/offset and surface drag are now exported and reconstructed as `SurfaceProfile`. Validation checks opening IDs, dimensions, bounds on tuning values and the runtime's 16-opening limit. This profile is editable structured data rather than part of the inert source envelope.

## 10. Typed puzzle-device graph foundation

The custom-level document now accepts a `puzzle_devices` array of editable JSON
records. Each record defines a stable ID, label, world position, initial boolean
or integer state, required/optional status, interaction radius, and explicit
state dependencies (`requires`). Validation checks duplicate IDs, malformed
states, invalid radii, duplicate/self/missing dependency references, and bounded
device/dependency counts. The data survives the existing JSON load/save path.

This is the first typed representation for puzzle-device graphs, not yet a
campaign importer or playable mechanic adapter: campaign import still preserves
its source snapshot, and the custom runtime/editor does not yet instantiate,
draw, edit, or execute these records. Dependency-cycle detection and
mechanic-specific device behaviors remain follow-up work.
## 11. Custom puzzle-device editor and runtime slice

The Pygame editor now offers a Puzzle device palette item in the Boss/Devices
palette group. Placed devices are selectable and movable, render as visible
cyan markers, and expose their label, position, initial state, required flag,
and interaction radius through the inspector. Dependency records are editable
as a JSON array in the inspector.

Custom-level conversion carries `puzzle_devices` into the runtime level model.
The custom puzzle adapter creates runtime device objects, tracks per-device
state, finds devices within their interaction radius, and blocks interactions
until declared state dependencies are satisfied. This is a generic switch-like
interaction model; it does not yet reproduce each campaign mechanic's bespoke
device type, timing, light/pressure/current behavior, or puzzle completion
logic. Authored campaign device inventories are now extracted into a separate read-only authored_puzzle snapshot; they are not yet exposed as editable or active custom-runtime devices.

Tests were added for device placement/inspection, runtime interaction, dependency
gating, and document conversion. They have not been executed in this environment.

## 12. Authored campaign puzzle inventory extraction

Campaign imports now instantiate the matching Pygame puzzle class for each of
the 21 authored levels and capture a data-only authored_puzzle inventory.
The snapshot records the concrete puzzle class, device IDs and labels, world
positions, initial states, hidden/shootable/external flags, declared device
dependencies, the puzzle's initial state map, discoverable completion-state
requirements, and public scalar/tuple/dictionary settings defined on the class.
This includes dynamic device positions at the class's initial state, such as
movable-object puzzle devices.

The inventory is kept separate from puzzle_devices: the latter is the
editable generic switch adapter, while authored_puzzle is a read-only
campaign-derived reference. This avoids silently turning a pressure core,
light receiver, movable object, timed valve, or other bespoke device into a
simple toggle merely because it has an interactable marker.

The extraction runs only during campaign-to-document export. It does not run
campaign puzzle code in the custom-level runtime, and its output is JSON data,
not executable source. Existing inert source snapshots remain in place as a
lossless fallback. Validation checks inventory structure, unique device IDs,
positions, state types, and required-state references.

A parameterized test has been added for all 21 levels to verify that each
campaign class produces a non-empty inventory, device IDs are unique, expected
fields are present, JSON round-tripping preserves the inventory, and document
validation reports no errors. These tests have been added but were not executed
in this environment.

**Parity status remains incomplete.** The inventory is not yet a full editable
mechanic graph. Device-specific interaction rules, moving-object physics,
pressure and current fields, light networks, school/ecosystem behavior, hidden
reveal conditions, timed phases, companion/shade/floe behavior, and campaign
completion logic still need typed configuration and matching custom-runtime
adapters. The snapshot also cannot infer every required state when a campaign
class expresses completion through custom logic rather than a declarative
required-state tuple. Do not treat inventory extraction as gameplay parity.


## 13. Pygame editor support for imported authored-device inventory

The editor now draws imported campaign puzzle devices with a distinct amber marker, supports canvas hit-testing and selection for those records, and exposes their inventory fields in the existing property inspector. Device IDs/labels, coordinates, initial state, hidden/shootable/external flags, and dependency JSON can be edited and saved as part of the level document. This path edits the authored inventory only; it does not convert an authored device into a generic switch or claim that its campaign-specific behavior executes in custom levels. The snapshot explicitly distinguishes editor editability from runtime executability.

The feature is covered by a focused test for hit-testing, inspector field exposure, and edits to label/hidden/dependency values. Full mechanic-family inspectors (pressure/current/light/physics/timers/shade/companion/co-op) and their custom runtime adapters remain outstanding. Tests are added but have not been executed in this environment.

## 14. Imported mechanic configuration inspector

The level-properties inspector now includes top-level entries from an imported
`authored_puzzle.settings` and `authored_puzzle.module_constants` map when
campaign mechanics have been extracted. Boolean and numeric values use the
existing typed controls; strings and structured JSON values can be edited
through the property editor. Structured values must remain the same broad JSON
container type (object or array), and the edit is stored back into the imported
mechanic snapshot so ordinary save/reopen preserves it.

This is an editor-side configuration editing step, not a runtime adapter:
changing a setting does not cause a custom level to execute the campaign
puzzle's bespoke behavior. The current inspector exposes top-level settings
entries; nested object members are edited together as JSON. Mechanic-specific
visual controls, semantic validation of each settings schema, and custom
runtime reconstruction remain outstanding. A focused test covers scalar,
boolean, object, and module-constant edits; execution status must be taken from
CI rather than inferred from the presence of the test.


## 15. Typed movable-object geometry foundation

Custom-level JSON now supports a `movable_objects` array with stable IDs,
initial centre positions, dimensions, movement bounds, authored stop positions,
snap radius, and ecosystem-field response tags. The same records are retained
on the `CampaignLevel` model and survive JSON serialization and
`to_campaign_level()` conversion. Validation rejects duplicate IDs, invalid
dimensions, inverted bounds, start positions or stops outside bounds, malformed
stop coordinates, and invalid response tags.

This is a typed data-model milestone only. It does not yet instantiate
`MovableObjectSet`, draw or manipulate these objects in the editor, apply
magnetic/ecosystem fields, or reproduce campaign-specific movable-object
puzzles. Those runtime and editor adapters remain the next work items. Tests
were added for conversion/round-trip and invalid geometry; execution is not
claimed.



## 16. Custom movable-object gameplay runtime slice

Custom levels with `movable_objects` now construct the shared `MovableObjectSet`
simulation in `Game`. Each record supplies its initial centre position,
dimensions, movement bounds, authored stops, snap radius and field-response
tags. The fixed-step game loop advances the objects after player movement;
either local diver can push an object by swimming into it. Movement is clamped
to the authored bounds, and the runtime publishes the nearest authored stop
index (or `-1` between stops) in `Game.movable_object_stops`.

The shared `ObjectSpec` now supports an explicit initial position separate from
the authored stop list, so custom data does not silently treat the first stop
as the object's spawn position. Campaign movable-object definitions retain
their existing stop-based initialization.

This slice does not yet draw custom runtime objects in the gameplay renderer,
expose their stop state to puzzle-device dependencies, configure custom
magnetic fields or ecosystem-field source networks, or implement campaign-
specific object interactions and completion rules. Those are separate runtime
and presentation adapters; this PR does not claim full movable-mechanic parity.
Tests were added for push movement, initial-position handling, stop tracking,
and empty custom levels; execution is not claimed.


## 14. Custom movable-object magnetic-field runtime adapter

The custom-level JSON format now supports a typed `movable_fields` array. Each field names a puzzle-device controller, world position, radius, strength, stop radius, and explicit movable-object IDs. Validation rejects duplicate field IDs, missing controllers, missing object references, empty target lists, invalid numeric ranges, and duplicate targets. The Pygame custom runtime builds the existing `MagneticFieldSpec` / `MovableObjectSet` simulation from this data and uses the controller device state as polarity (1 attracts, 2 repels; other states are inert). Field movement therefore uses the same bounded step, collision, and object bounds behavior as the existing shared simulation. This is a generic adapter milestone, not complete campaign parity: authored campaign extraction, ecosystem-field coupling, campaign-specific sequences, and other mechanic families remain outstanding.

A focused test covers controller/object validation and an active attraction moving a custom movable object. Tests have not been executed in this environment.


## 15. Magnetic-field authoring in the Pygame editor

The palette's Boss group now includes a Magnetic field tool. Placement requires at least one puzzle device and one movable object; the initial field binds to the first of each, and its controller, centre, radius, strength, stop radius and target object IDs are editable in the inspector. The canvas draws the field's influence radius, supports selection/hit-testing, and the normal document undo/save/JSON paths preserve the data. Object ID arrays are edited as JSON and checked for array-of-string shape before applying. Full campaign mechanic extraction, automatic controller/target assignment UI, and other mechanic families remain future work.


## 17. Custom movable-object presentation and puzzle dependencies

The gameplay renderer now draws custom movable bodies, their authored route
segments, stop markers and IDs. A body changes its visual state when its
current position is within the authored snap radius of a stop.

Puzzle-device `requires` entries may now reference a movable object's discrete
stop state with an ID of `object:<movable-object-id>` and an integer `state`
matching the authored stop index. For example, a gate can require
`{"id":"object:iron-relic","state":1}`; the dependency is satisfied only while
the relic is resting within the snap radius of stop 1. Validation checks that
the referenced movable object exists. Existing puzzle-device dependencies
continue to reference device IDs as before.

This links the generic movable-object runtime to one reusable puzzle-progression
path. It does not yet reproduce campaign-specific physics
and bespoke puzzle behaviors. Tests cover stop-dependent interactions,
invalid references and the renderer draw path; execution is not claimed.


## 18. Extract authored campaign radial magnetic fields

Campaign imports now extract the legacy `MagneticFieldSpec` definitions from
the instantiated Level 4 and Level 5 puzzle objects into the editable
`movable_fields` and `movable_objects` document sections. Target object
geometry (spawn position, dimensions, bounds, stops and snap radius), field
centre/radius/strength/stop radius, controller IDs and target IDs are copied
from the authored specs rather than recreated by hand. Only target objects are
promoted into the generic custom runtime, avoiding unrelated campaign objects
whose lock/push rules are not represented by this adapter.

The Level 5 archive field also retains its campaign activation gate
(`west-current-gate == true`) in a field-level `requires` array. The runtime
checks those dependencies before applying the field, while its controller
continues to provide polarity (1 attract, 2 repel). The editor exposes this
dependency array as JSON for further editing.

This extraction is intentionally limited to the simple radial
`MagneticFieldSpec` family for Levels 4 and 5. Level 6's distinct `FieldSpec`
ecosystem-field network is handled by the next section; directional pressure
fields, currents, light networks and bespoke puzzle sequencing remain in the
authored source and puzzle snapshots. Tests were added for source-value
fidelity, JSON round-trip, activation gating and invalid references; execution
is not claimed.


## 19. Level Six ecosystem-field extraction and custom runtime

The Pygame custom-level importer now exports Level Six's authored CORE_FIELDS as distinct typed ecosystem_fields, retaining field type, centre, radius, strength, falloff, response tags, source IDs and acceleration caps. The Colossus magnetic core is exported with its authored bounds, stops and response tags. The two coil source devices are included in the custom puzzle graph. Custom runtime passes these records through the shared deterministic FieldSpec evaluator and the movable-object physics step; integer coil states map to the authored attract (1) and repel (2) modes. This is separate from the legacy radial movable_fields schema.

This slice covers only Level Six's two circular attract/repel fields and its magnetic core. It does not adapt flee-light/lure actor behaviours, field occlusion editing, or the rest of the Level Six mirror/pressure/valve progression. Generic custom device interactions are not a complete recreation of LevelSixPuzzle's bespoke transitions.


## 20. Level Six pressure-current zones

The Pygame importer now extracts Level Six's upper and lower pressure-current rectangles as editable `current_zones`. Each zone retains its authored flow vector and the valve state that gates it. The custom runtime applies those currents to each player before swimming physics, clearing stale flow outside an active zone. The editor draws the zone bounds, supports canvas selection, and exposes the flow and requirement properties in the inspector.

This slice adapts the two rectangular player-current zones only. It does not implement the complete Colossus pressure simulation, moving water volumes, light beam solution, or campaign-specific objective transitions.

## 20. Custom sonar surfaces and Level Eight current corridors

Campaign imports extract Level Seven's five authored echo-surface rectangles and Level Eight's three sonar surfaces into typed custom-level data. The custom puzzle adapter reveals nearby material-labelled surfaces and hidden devices when sonar is used; the Pygame renderer draws the revealed surfaces and the editor exposes their geometry and material properties. Level Eight's three rectangular current corridors are also imported using the existing `current_zones` schema, with the original controller IDs and active states preserved.

This is a reusable surface-sonar and current-corridor adapter, not a recreation of Level Seven's timed acoustic recording/replay memory chamber or Level Eight's complete four-device progression. Echo attenuation, occlusion, live acoustic traces, and campaign-specific puzzle completion remain outside this slice.

## 21. Mechanic reference validation hardening

The custom-level validator now treats current-zone activation requirements as
puzzle-device state references: required values must be boolean or integer,
duplicate dependencies are rejected, and the dependency list is bounded. The
ecosystem-field validator likewise rejects source/condition values that cannot
match the custom puzzle runtime's boolean/integer device-state model. This
prevents otherwise well-formed JSON from silently creating fields or currents
that can never activate. These checks are validation hardening only; they do
not add new campaign mechanic behavior.

## 22. Level Four authored optical network extraction

Campaign import now exports Level Four's authored optical layout as a typed
light_network document section. It preserves the five light sources and
their direction, range, colour and hazard settings; four mirrors and their
state-indexed normals; four receivers; and the movable sentinel shield as a
light-blocking obstacle reference. The shield's geometry is promoted into the
existing editable movable_objects model. Mirror/receiver device references
and obstacle object references are validated, and the complete network
survives JSON and CampaignLevel conversion round-trips.

The editor exposes the network as a JSON configuration property so source
positions, optical directions, mirror normals, receiver locations and
obstacle links can be changed without editing Python source.

**Runtime boundary:** this change makes Level Four's optical configuration
typed, editable and validated; it does not yet execute the network in custom
levels. The next runtime slice must connect the existing bounded
trace_light_network evaluator to custom puzzle state, movable obstacles,
receiver state, rendering and harmful-beam collision. Level Four's
campaign-specific progression and magnetic relic sequencing also remain
distinct from generic custom puzzle behavior. Tests were added but have not
been executed locally in this environment.


## 6. WP-8 implementation progress — completion-rule foundation

The first WP-8 slice adds a data-driven `complete_devices` objective. Campaign import promotes the authored puzzle snapshot's extracted `required_states` into that objective instead of unconditionally assigning `reach_exit`. The custom runtime tracks the required ID/state pairs, exposes solved/total progress, and completes only when every required state matches. Validation rejects empty requirements, missing device references, duplicate IDs and unsupported state value types. This keeps campaign puzzle classes out of the custom runtime.

This is deliberately a foundation, not a claim of full completion-rule parity. Ordered puzzle sequences, timed transitions, movable-object prerequisites, boss-station/weakness rules and the editor's complete create/edit/undo/save/reload workflow remain outstanding. Campaign levels whose snapshots do not expose a usable required-state list still import with the legacy `reach_exit` objective. The source snapshot remains preserved as a fallback.


## 23. WP-8 ordered puzzle sequences and timed reset

The custom objective runtime now supports ordered `sequence_devices` objectives.
Each step names a puzzle device and its required post-interaction state. Steps
must be completed in authored order; an incorrect interaction restarts the
sequence, and an optional whole-sequence deadline resets progress when it
expires. Reset restores the participating devices to their authored initial
states so the sequence can be replayed deterministically. Progress is exposed
as completed steps / total steps.

The level validator checks non-empty sequences bounded to 64 steps, known
device references, bool or integer target states, and a timeout between zero
and 600 seconds. The editor inspector accepts
`sequence_devices:device-a=true,device-b=2:12` to author the same structure
with a twelve-second deadline. Regression tests cover ordered completion,
wrong-step reset, timeout/retry, invalid references and states, size limits,
and editor authoring.

This is a reusable progression primitive, not complete campaign parity.
Bespoke light-network execution and the remaining campaign-specific
environment/actor adapters are still separate work. Tests have been added but
their execution must be verified by CI.


## 24. WP-8 per-device timed state transitions

Puzzle-device records may declare up to 16 timed transitions. Each edge
specifies `from_state`, `to_state`, and `after_seconds` (0.1–600 seconds).
Entering the source state arms its timer; expiry changes the device state and
can arm a subsequent edge, supporting temporary switches and chained timed
cycles. Transitions use the same simulation delta as the puzzle runtime, and
completion/dependency state is refreshed after automatic changes.

The editor's `puzzle_devices=<JSON array>` level property provides a validated
authoring path for device definitions and timed edges. Validation rejects
invalid state types, no-op edges, ambiguous duplicate source states, excessive
edge counts and out-of-range delays. Tests cover delayed completion, chained
transitions, invalid definitions and editor authoring. Execution remains
subject to CI verification.

## 26. WP-8 custom breath and pressure environments

Custom level documents may now define a `breath_profile` with a world-space
zone, refill pockets, air capacity/drain/refill rates, warning threshold,
grace period and damage interval. The custom runtime reuses the shared
per-diver `BreathSystem`, including independent co-op air state.

A `pressure_profile` defines a crush-depth zone, optional device-gated safe
domes, per-diver exposure/recovery settings, and rectangular directional
pressure fields with optional puzzle-device gates. The runtime reuses the
shared `PressureDepthSystem` and pressure-field acceleration helper. Both
profiles round-trip through `CampaignLevel`, are editable as JSON in the
level inspector, and validate geometry, numeric bounds and device references.

This adds reusable environmental primitives, not every authored campaign
water-volume transition, pressure emitter/relay side effect, or companion/
actor interaction. Regression tests cover breath drain/refill, pressure
exposure and dome recovery, state-gated forces, validation and editor
authoring. Tests have not been executed locally; CI remains the verification
gate.

## 25. WP-8 custom boss recovery station and editor completion

A custom `defeat_boss` objective may define a `boss_station` object containing
the controlling puzzle-device ID, active state, vulnerability-window duration
and cooldown. Interacting with the station in its active state opens the
vulnerability window. The custom game loop advances the window and cooldown,
and the existing boss simulation consumes `is_boss_vulnerable()`; without a
configured station, legacy custom-boss behavior remains unchanged.

Validation checks that the station references an existing puzzle device, its
active state is boolean/integer, the vulnerability window is 0.1–60 seconds,
and the cooldown is 0–600 seconds. The editor objective inspector exposes the
station configuration as JSON. The device inspector also exposes timed
transition edges as JSON, while sequence objectives expose ordered steps and
their optional deadline. Both `sequence_devices` and the compatibility alias
`complete_sequence` use the same runtime completion path.

WP-8's generic completion-rule runtime now covers required device states,
ordered sequences with deadlines, timed device transitions, movable-object
stop prerequisites and timed boss vulnerability stations. This closes the
generic progression/runtime/editor slice; it does not claim that every
campaign-specific light, environment, companion, shade, co-op or actor mechanic
has been reconstructed. Full 21-level parity remains governed by the coverage
matrix and its source-comparison/play-test requirements. Regression tests
were added for the new behaviors; actual test status must be read from CI.
