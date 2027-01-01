# Orca Game module requirements

Normative package-level requirement contract for core runtime modules. Use this file with the core package agent instructions (AGENTS.md) and repository requirements-first policy (docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md). Detailed interfaces, numeric contracts and cross-cutting rules are included below; editor and bonus packages maintain their own local documents. A file-level row is a locator, not authorization for new behavior.

## Feature requirement status

Unless an individual section states otherwise, the older detailed module contracts in this document and the OG-L01-001 through OG-L04-001 authored puzzle contracts describe existing shipped behavior with status **implemented-unverified**. The OG-CORE-MOD-NNN rows are ownership locators, not feature authorization. The newer OG-* feature sections identify specific baseline behavior; do not extend them without an approved requirement for the new capability. Test references are acceptance targets, not proof of execution.

## Per-file requirements

Each source file receives a stable module-baseline requirement ID. These IDs establish ownership and minimum responsibility; the feature-level IDs later in this document define observable behavior and acceptance. A module-baseline row alone does not authorize an additional feature.

| Requirement ID | File | Requirement | Existing status note |
|---|---|---|---|
| OG-CORE-MOD-001 | `orca_game/__init__.py` | Expose package identity/version only; importing the package must not initialize SDL, open windows, or start runtime services. | Requirement added here; import smoke check. |
| OG-CORE-MOD-002 | `orca_game/app.py` | AppController owns event routing, update, draw, narration, autosave and transitions; SDL lifecycle stays in bootstrap; file pickers are injectable; imports are confirmed, backed up and rolled back transactionally. | Mapped in module requirements; controller/import tests. |
| OG-CORE-MOD-003 | `orca_game/audio.py` | Generate original music/effects without external audio assets; preserve track priority, seasonal local-date window, boss/campaign overrides, panning and mixer-absent behavior. | Mapped; audio/date/override tests. |
| OG-CORE-MOD-004 | `orca_game/camera.py` | Convert world/screen coordinates and follow the lead player without changing logical world geometry or introducing display-scale coupling. | Requirement added here; camera tests. |
| OG-CORE-MOD-005 | `orca_game/config.py` | Centralize source-compatible gameplay/display constants; values remain finite, internally consistent and independently importable. | Requirement added here; config parity checks. |
| OG-CORE-MOD-006 | `orca_game/controls.py` | Normalize key names and maintain independent action states; releases clear held inputs and must support both divers and non-keyboard inputs through the owning controller. | Mapped cross-cutting; controls/co-op tests. |
| OG-CORE-MOD-007 | `orca_game/display_scale.py` | Fit the fixed logical canvas into resizable windows, map pointer events through letterboxing and present without distortion or coordinate drift. | Requirement added here; display-scale tests. |
| OG-CORE-MOD-008 | `orca_game/hud.py` | Render score-to-next-life progress and contextual boss/HUD chips from shared gameplay state; preserve score thresholds and accessible semantic text. | Mapped; HUD/presentation tests. |
| OG-CORE-MOD-009 | `orca_game/journal.py` | Validate species identifiers, derive realm progress/rewards and select nearest undiscovered species without fabricating discoveries. | Requirement added here; journal tests. |
| OG-CORE-MOD-010 | `orca_game/level_introductions.py` | Provide exactly one authored briefing per campaign level, preserving one-based level identity and narrative text. | Requirement added here; introduction coverage. |
| OG-CORE-MOD-011 | `orca_game/narration.py` | Provide desktop and browser speech/accessibility output with safe fallback, deduplicated state-signature announcements and no repeated narration every frame. | Mapped; narration/accessibility tests. |
| OG-CORE-MOD-012 | `orca_game/presentation.py` | Own title/menu/profile/options/recovery/touch flows; preserve navigation, accessibility, input release, save-state boundaries and desktop/browser parity. | Mapped; presentation parity/acceptance. |
| OG-CORE-MOD-013 | `orca_game/sonar_radar.py` | Share bearing, distance, edge-indicator and caption calculations across both divers and keep labels stable at screen boundaries. | Requirement added here; sonar/co-op tests. |
| OG-CORE-MOD-014 | `orca_game/visuals.py` | Provide accessible palette presets consistently to menus and scene rendering; preserve contrast semantics when themes change. | Requirement added here; visual/accessibility tests. |
| OG-CORE-MOD-015 | `orca_game/campaign.py` | Be the canonical source for seven regular worlds, stable IDs, display labels and inclusive level ranges; derive counts/unlocks from it. | Mapped; campaign/world-map tests. |
| OG-CORE-MOD-016 | `orca_game/campaign_objectives.py` | Resolve initial and completion copy through the exact campaign puzzle class registry; use the documented shared fallback only for unregistered completion types, never for custom objective presentation. | Feature contracts OG-OBJECTIVE-001/002; campaign objective tests. |
| OG-CORE-MOD-017 | `orca_game/campaign_state_machines.py` | Evaluate ordered, typed device-state requirements and effects deterministically; boolean and integer values are not interchangeable; snapshots remain derivable from device state. | Mapped cross-cutting; puzzle state tests. |
| OG-CORE-MOD-018 | `orca_game/world.py` | Build and validate all 21 authored campaign levels; preserve stable geometry/IDs, floor identity, pickup hazard clearance and explicitly documented Pygame divergences. | Mapped; campaign/import/playability tests. |
| OG-CORE-MOD-019 | `orca_game/world_map.py` | Derive seven-world atlas layout and unlocks from campaign catalogue; share draw/hit geometry, select nearest node, cache static layers correctly and announce locked state accessibly. | Mapped; world-map tests and WMP-002 benchmark. |
| OG-CORE-MOD-020 | `orca_game/level_five.py` | Preserve Level 5 Flooded Archives authored devices, dependencies, completion and reset behavior. | Requirement added here; `test_level_five.py`. |
| OG-CORE-MOD-021 | `orca_game/level_six.py` | Preserve Level 6 Colossus Sanctuary puzzle, sonar weak-point flow and the documented 8,200 px expanded arena. | Mapped divergence; `test_level_six.py`. |
| OG-CORE-MOD-022 | `orca_game/level_seven.py` | Preserve Level 7 Echo Caverns puzzle and optional acoustic-memory secret; optional content must not block required completion. | Requirement added here; `test_level_seven.py`. |
| OG-CORE-MOD-023 | `orca_game/level_eight.py` | Preserve Level 8 Vent Labyrinth authored vent currents, echo surfaces and puzzle dependencies. | Requirement added here; `test_level_eight.py`. |
| OG-CORE-MOD-024 | `orca_game/level_nine.py` | Preserve Level 9 Rift Below echo surfaces, sonar weakness and authored puzzle progression. | Requirement added here; `test_level_nine.py`. |
| OG-CORE-MOD-025 | `orca_game/level_ten.py` | Preserve Level 10 Kelp Fields, root anchors/currents, companion behavior and synchronized gate geometry. | Requirement added here; `test_level_ten.py`. |
| OG-CORE-MOD-026 | `orca_game/level_eleven.py` | Preserve Level 11 Spore Gardens school, companion, crosswind and garden-anchor behavior. | Requirement added here; `test_level_eleven.py`. |
| OG-CORE-MOD-027 | `orca_game/level_twelve.py` | Preserve Level 12 Kelp Cathedral root sequence, light path and companion dependencies. | Requirement added here; `test_level_twelve.py`. |
| OG-CORE-MOD-028 | `orca_game/level_thirteen.py` | Preserve five authored breathing holes, optical-device state and shared BreathSystem ownership; reset must not duplicate actors or breath state. | Mapped; `test_level_thirteen.py` and breath tests. |
| OG-CORE-MOD-029 | `orca_game/level_fourteen.py` | Simulate three authored buoyant floes with push/current/basin behavior; geometry helpers and collision platforms must remain synchronized. | Requirement added here; `test_level_fourteen.py`. |
| OG-CORE-MOD-030 | `orca_game/level_fifteen.py` | Preserve Aurora Vault beacons, optical dependencies, frost exposure and Ice Leviathan encounter lifecycle. | Requirement added here; `test_level_fifteen.py`. |
| OG-CORE-MOD-031 | `orca_game/level_sixteen.py` | Preserve Hadal Dive 1 pressure-station puzzle and bounded pressure-survival physics. | Requirement added here; `test_level_sixteen.py`. |
| OG-CORE-MOD-032 | `orca_game/level_seventeen.py` | Preserve Hadal Dive 2 Black Smoker puzzle, thermal/pressure hazards and restart reset semantics. | Requirement added here; `test_level_seventeen.py`. |
| OG-CORE-MOD-033 | `orca_game/level_eighteen.py` | Preserve Hadal Dive 3 Abyssal Engine puzzle, pressure survival and authored hazard lifecycle. | Requirement added here; `test_level_eighteen.py`. |
| OG-CORE-MOD-034 | `orca_game/level_nineteen.py` | Preserve Rune Fjords rune route, optional Norn's Shade cache, gravity, light reflection and sonar interactions. | Requirement added here; `test_level_nineteen.py`. |
| OG-CORE-MOD-035 | `orca_game/level_twenty.py` | Preserve Roots of Yggdrasil twin weights, hidden-rune ordering, polarity anchors, current valve and World Tree mirror path. | Requirement added here; `test_level_twenty.py`. |
| OG-CORE-MOD-036 | `orca_game/level_twenty_one.py` | Preserve Ragnarok Sanctum ordered runes, gravity field, World Root cradle, aurora receiver and prism route. | Requirement added here; `test_level_twenty_one.py`. |
| OG-CORE-MOD-037 | `orca_game/game.py` | Coordinate gameplay state and simulation phases in stable order; isolate campaign/Tide Trial/bonus modes; validate transitions before commit; dispatch puzzle updates by explicit type/capability. | Mapped; gameplay, Tide Trial and parity tests. |
| OG-CORE-MOD-038 | `orca_game/models.py` | Keep shared platform/player/projectile data structures minimal, serializable where required and free of SDL side effects. | Requirement added here; model/save tests. |
| OG-CORE-MOD-039 | `orca_game/physics.py` | Preserve buoyant swimming movement, collision and source-compatible tuning with deterministic headless behavior. | Requirement added here; physics tests. |
| OG-CORE-MOD-040 | `orca_game/puzzle.py` | Preserve the shared puzzle-device model and Levels 1–4 puzzle behavior, including typed device state, geometry synchronization and deterministic reset/completion semantics. | Requirement added here; puzzle and level 1–4 tests. |
| OG-CORE-MOD-041 | `orca_game/environment.py` | Own reusable breath, pressure, depth and lighting systems; validate finite thresholds and typed device conditions; share breath ownership with level puzzles. | Mapped; environment/Level 13 tests. |
| OG-CORE-MOD-042 | `orca_game/surface.py` | Provide opt-in Arctic surface/ice/breach/spyhop behavior without changing levels that do not declare the capability. | Requirement added here; surface/Level 13 tests. |
| OG-CORE-MOD-043 | `orca_game/movable_objects.py` | Resolve push, stop, bounds, player collision and magnetic-field interactions deterministically; preserve authored initial positions on reset. | Requirement added here; movable-object/gameplay tests. |
| OG-CORE-MOD-044 | `orca_game/moving_platforms.py` | Simulate custom one-way moving platforms and associated water surfaces from validated authored data; checkpoint recovery restores authored positions and zero motion. | Mapped; moving-platform tests. |
| OG-CORE-MOD-045 | `orca_game/light_beams.py` | Trace bounded mirror/prism/receiver/occluder networks with typed state requirements and deterministic hit ordering. | Requirement added here; light-beam tests. |
| OG-CORE-MOD-046 | `orca_game/ecosystem_fields.py` | Evaluate deterministic authored field acceleration only; do not move actors, mutate puzzle state or perform collision in this pure calculation layer. | Requirement added here; ecosystem field tests. |
| OG-CORE-MOD-047 | `orca_game/predator_prey.py` | Validate species/relationship data and compute deterministic target, ownership, hunt and lifecycle proposals without directly mutating scene state. | Requirement added here; predator-prey tests. |
| OG-CORE-MOD-048 | `orca_game/predator_prey_runtime.py` | Apply bounded predator/prey frame transactions with authorized captures and rollback-safe proposals; preserve authored roster and reset semantics. | Requirement added here; custom runtime tests. |
| OG-CORE-MOD-049 | `orca_game/school_runtime.py` | Own bounded authored school rosters, deterministic scatter destinations and collision-aware member movement; prevent unbounded actor creation. | Requirement added here; school runtime tests. |
| OG-CORE-MOD-050 | `orca_game/tide_trials.py` | Generate deterministic daily trials/share codes; validate arena geometry and prove solvability with deterministic solver/replay; isolate from campaign systems. | Mapped cross-cutting; Tide Trial tests. |
| OG-CORE-MOD-051 | `orca_game/custom_puzzle.py` | Adapt validated custom-level data to runtime device/objective behavior; enforce typed state equality, explicit capability dispatch and clean reset semantics. | Mapped; custom puzzle tests. |
| OG-CORE-MOD-052 | `orca_game/custom_level.py` | Define versioned custom-level JSON schema, strict validation, campaign conversion and safe atomic IO; reject malformed/unsupported references before runtime mutation. | Mapped; custom-level/document IO tests. |
| OG-CORE-MOD-053 | `orca_game/custom_level_catalog.py` | Discover user-authored levels deterministically, ignore invalid/unrelated files and expose stable catalogue entries. | Requirement added here; catalogue tests. |
| OG-CORE-MOD-054 | `orca_game/enemies.py` | Implement all 15 enemy types, attack/movement/targeting and checkpoint recovery; preserve type-specific serializable AI state and co-op targeting. | Mapped; enemy/encounter/save tests. |
| OG-CORE-MOD-055 | `orca_game/enemy_sprites.py` | Load all 15 enemy SVG sheets and map animation states/facing consistently; cache frames and preserve atlas metadata. | Mapped; enemy sprite tests. |
| OG-CORE-MOD-056 | `orca_game/bosses.py` | Implement campaign guardian encounters with authored health/phases/weakness/timers/projectiles and independent co-op targeting; validate resume state. | Mapped; boss/encounter tests. |
| OG-CORE-MOD-057 | `orca_game/bonus_runtime.py` | Adapt Echo/Convergence data and rule engines to Pygame entities/projectiles while preserving state identity, collision and save/restore behavior. | Mapped; bonus runtime tests. |
| OG-CORE-MOD-058 | `orca_game/boss_sprites.py` | Load standard/alternate guardian atlases using per-asset grids, proportional slicing, aspect-preserving fit and deterministic PNG discovery; visibly draw all 14 guardians. | Mapped; boss sprite tests. |
| OG-CORE-MOD-059 | `orca_game/sprite_manifest.py` | Resolve character animation state/frame indices from stable metadata; handle facing and bounds without SDL dependency. | Requirement added here; sprite manifest tests. |
| OG-CORE-MOD-060 | `orca_game/sprites.py` | Load/cache player SVG atlases and animate four character sheets with correct state/facing mappings and no frame distortion. | Requirement added here; character sprite tests. |
| OG-CORE-MOD-061 | `orca_game/svg_spritesheet.py` | Rasterize nested SVG viewport atlases into individual frames without clipping or changing source cell boundaries. | Requirement added here; sprite loading tests. |
| OG-CORE-MOD-062 | `orca_game/renderer.py` | Draw world, players, enemies, bosses, HUD and effects at logical resolution; cache reusable fonts/frames; preserve visual state and avoid changing simulation state while drawing. | Mapped; rendering parity plus visual acceptance. |
| OG-CORE-MOD-063 | `orca_game/resume_data.py` | Snapshot and validate campaign/custom mid-level runtime as JSON primitives; reject malformed state before restore and preserve type-specific AI/puzzle ownership. | Mapped; resume data tests. |
| OG-CORE-MOD-064 | `orca_game/save_data.py` | Maintain versioned progression/profile saves, strict migrations and date/ID validation; never conflate progression with live resume. | Mapped; save data tests. |
| OG-CORE-MOD-065 | `orca_game/save_transfer.py` | Provide desktop/browser import/export adapters; use atomic desktop replacement and safe browser upload/download lifecycle. | Mapped; save transfer tests. |
| OG-CORE-MOD-066 | `orca_game/import_transaction.py` | Back up independent stores before import commit and roll back all stores if any commit step fails. | Mapped; import transaction tests. |
| OG-CORE-MOD-067 | `orca_game/javascript_live_import.py` | Convert compatible source-runtime live snapshots to validated Pygame DTOs; preserve phase, entity, projectile-owner and encounter identity, reject ambiguous/malformed state. | Mapped; live import tests. |


# Detailed module contracts

# Module requirements (derived from the current Pygame source)

Requirements recorded from reading `orca_game/` against its tests. Each section states what the module must keep doing, the interfaces other modules rely on, and open gaps. Review status per module is tracked in [SOURCE_REVIEW_LEDGER.md](SOURCE_REVIEW_LEDGER.md). Code wins over this document; when they disagree, fix both in one change. "Open gap" items are observations from reading the code, not verified defects, unless stated.

| OG-CORE-MOD-068 | `orca_game/AGENTS.md` | Set normative source-generation rules, requirement authority, subsystem ownership and the rule that no new feature is generated without an approved feature-level ID. | Requirements-first source generation gate. |

## 1. Foundation

### `models.py` — OG-MODEL-001
- `Platform` is a frozen world-space rectangle: `width` and `height` must be positive and `angle` finite, otherwise `ValueError`. `angle` is radians, positive clockwise in screen coordinates; it only affects one-way platforms (rotated top edge about the centre). `id` defaults to the empty string; stable IDs must be set for authored platforms.
- `Player` is mutable runtime state with defaults `x 80, y 300`, base size 66 × 43, `facing` ±1. Effective `width`/`height` are `base × size_scale`; `size_scale` and `jump_scale` carry power-up effects. Current-flow fields (`current_flow_x/y`, `current_surf_multiplier`, `is_surfing_current`) are written by the environment step and read by physics. Kelp-anchor fields (`kelp_anchor_id`, `kelp_anchor_launch_impulse`) belong to the Kelp Forest anchor mechanic.
- `Projectile` is the player seedshot: radius 5, damage 1, `alive` flag. Anything that survives save/load must be serialised by the owning system, not by `models.py`.

### `config.py` — OG-CONFIG-001
- Holds the logical canvas (960 × 540), target 60 FPS, fixed step 1/60 s, physics clamp 1/30 s, world height 840, ground line 480, level start (80, 432), camera lead 0.36 and the background gradient. All gameplay modules import these rather than redefining them.
- The module docstring now points to the retained `javascript-final` reference (commit `1306e2fe8e`) instead of deleted JavaScript source paths. `WORLD_WIDTH` is 4,800 while `Camera` defaults to 24,000; the actual level width must always be passed to the camera.

### `camera.py` — OG-CAMERA-001
- Follows the lead player using the horizontal lead 0.36 of the viewport and a vertical target 55 % of the viewport height, clamped to `[0, world − viewport]`. Solo focus is `player.center_x`; co-op focus is the midpoint of both player centres. `look_ahead_y` shifts the vertical target and `allow_above_world` lets the camera go up to `min(0, look_ahead_y)`; this is used by the Arctic surface.
- Requirement: `world_to_screen` is a pure offset. Rendering code must not apply its own camera maths.
- **Resolved in `fix/solo-camera-center-framing-20261221`.** Solo framing now uses the player's centre, matching the retained JavaScript camera target calculation (`target.x + target.width / 2` at reference commit `1306e2fe8e`). The 0.36-viewport lead and world-bound clamping are unchanged; regression coverage verifies the centre is selected before applying the lead.

### `controls.py` — OG-INPUT-001
- `InputState` maps held key names to the ten actions `left right up down shoot interact sonar call_whistle call_pulse call_contact`. Key names are lower-cased and normalised through `KEY_NAME_ALIASES` (`return`, `keypad enter`, `/` and `slash` all become `enter`; keypad operators become `keypad decimal/multiply/add/subtract`).
- `configure_bindings` requires every action to be present, every key non-empty and distinct; any change releases all held keys. Invalid bindings raise `ValueError` and leave the previous bindings unchanged.
- Cross-player aliases (`KEY_TO_ACTION`) apply only while the bindings equal one of the two built-in layouts; customised bindings are strict and never inherit aliases. **Parity test added in `test/player2-default-layout-parity`:** `PLAYER_TWO_DEFAULT_ACTION_BINDINGS` must equal `save_data.DEFAULT_CONTROL_BINDINGS[\"player2\"]` exactly, preventing default controls from drifting between runtime and save migration.
- Event handlers translate keys to `press_key`/`release_key`; gameplay reads only `is_down`/`pressed_actions`.


**OG-INPUT-002 — Input edge and focus lifecycle** *(implemented-unverified)*  
Held and edge-triggered actions are independent for each diver. A press produces one edge until the matching release; repeat key-down events do not synthesize duplicate interaction edges. Menu transitions, pause/resume, focus loss, window close, pointer cancellation and touch release clear the affected held keyboard, mouse and touch actions so input cannot leak into a newly entered mode. Co-op mode transitions clear both players' holds; a partner action edge must remain attributed to the partner and must not be consumed or replayed as player one's edge. Custom key bindings do not inherit aliases from the built-in layouts. Reconfiguring bindings validates the complete mapping before commit; invalid or duplicate bindings leave the prior map unchanged and held state is released only after a valid reconfiguration.

Acceptance targets: `tests/test_app_controls.py`, `tests/test_coop.py`, `tests/test_presentation.py`, `tests/test_editor_accessibility.py`.

### `display_scale.py` — OG-DISPLAY-001
- Letterboxed scaling of the fixed logical canvas into any window size: `fit` returns `(scale, left, top, width, height)` with sizes of at least 1 px; `to_logical` inverts it with rounding. `map_event` converts mouse position and `rel`, and maps touch `x`/`y` relative to the canvas without clamping. A touch in a letterbox bar therefore remains outside the canvas and cannot activate an edge control. Other events are returned unchanged. `present` fills the window black and uses `smoothscale` only when the sizes differ.
- Pygame is imported lazily so `fit` and `to_logical` stay unit-testable without Pygame.
- **Resolved in `fix/module-requirements-open-gaps-20261221`.** Touch coordinates in letterbox bars remain outside the logical canvas, matching mouse hit-testing and preventing black-bar touches from activating edge controls.

### `physics.py` — OG-PHYSICS-001
- `SwimPhysics.update` clamps `dt` to `[0, 1/30]`, accelerates toward `move_speed × size_scale` horizontally (acceleration 1,800) and `swim_speed × jump_scale (upward only)` vertically (1,400), and applies exponential drag `exp(-8·dt)` on any axis with no input. There is no gravity; vertical motion is swim input only.
- Current surfing: `current_surf_multiplier` is clamped to 1–1.4 and applies only while input and flow have cosine alignment ≥ 0.5; `is_surfing_current` is set from it each step. Non-finite flow or multiplier values are treated as no flow.
- Collision order is fixed: move X and resolve against solid platforms, move Y and resolve (solid, then one-way), then compute `grounded`, then the rotated one-way resolution. One-way platforms only catch a descending player whose previous bottom was at most 2 px below the top; rotated one-way platforms catch on the top face using the normal projection (support ≤ 0.75, previous support ≥ −2) and remove the normal velocity component. Swimming up through one-way platforms stays free.
- `grounded` is true only when `|vy| < 0.01`, the feet are within 0.5 px of an unrotated top, or the rotated resolver reports support. `animation_state` is `swim` when either speed exceeds 12, otherwise `idle`.
- **Resolved in `fix/module-requirements-open-gaps-20261221`.** `Game._step` clamps both divers horizontally to `[0, world.width − player.width]` after physics and movable-object integration. A regression test drives extreme horizontal velocities at both edges and verifies the player remains inside the level.

### `visuals.py` — OG-VISUAL-001
- Four accessible palette presets (`ocean`, `twilight`, `abyss`, `sunrise`), each with label, two background hex colours, terrain and trim colours and `primary`/`accent` RGB tuples. Menu labels and the saved palette setting use these keys; adding a key needs a save-validation update.

### `journal.py` — OG-JOURNAL-001
- `SPECIES_CATALOG` is the single catalogue of creatures, guardians and flora; entries are `(id, name, realm, category, runtime type, note, source URL)`. IDs are stable save keys and mirror the removed JavaScript `species.js`; do not rename them. The lookup tables are `SPECIES_BY_ID`, `SPECIES_BY_TYPE` (creature and flora) and `SPECIES_BY_GUARDIAN`.
- `sanitize_species_ids` drops non-strings, unknown IDs and duplicates, preserving order. `realm_progress` returns `(realm, found, total, reward, mark, complete)` for the seven realms. `nearest_species` returns the nearest living, unrecorded target within the sonar radius (default 680), looking at enemies, ambient decorations and guardians, and ignores `dead`/`defeated` targets.
- **Resolved in `test/journal-runtime-catalogue-current`.** A regression test compares all `ENEMY_PALETTES` runtime types, all campaign `BOSS_DEFINITIONS` IDs and every flora decoration authored across Levels 1–21 against the Journal lookup tables. A new enemy, guardian or campaign flora kind now fails the catalogue test until it has a corresponding entry.
- **Resolved in `fix/journal-guardian-facts-match-runtime-20261221`.** All seven guardian notes now describe their implemented `BOSS_DEFINITIONS` attack patterns, including phase-two cadence/count changes. The Hadal Sovereign note no longer claims pressure-countermeasure interruption, which the current `BossSystem` does not implement. A regression test requires every campaign guardian to have a specific note matching its runtime pattern and rejects the placeholder prefix.

### `narration.py` — OG-NARRATION-001
- `Narrator` speaks short announcements without blocking the frame loop. Desktop order: installed screen reader through `accessible_output3`, then `pyttsx3`; Pygbag (`emscripten`) uses the browser `speechSynthesis`. Messages are truncated to 500 characters; the desktop queue holds 8 and drops the oldest. Disabled, unavailable or empty input is a no-op. `set_enabled(False)` cancels browser speech; `close()` drains the queue and joins the worker thread with a 1 s timeout.
- Failure is reported through `available` and `error`, never raised into the game loop.

### `surface.py` — OG-SURFACE-001
- `SurfaceSystem` requires one `SurfaceProfile` and keeps one `SurfaceState` per player index (non-negative `int`; anything else raises). Opening IDs are unique within the profile. The obsolete isolated `surface_y`/`SurfaceOpening` constructor and its separate crossing/damping API have been removed; the campaign-integrated profile is the single source of breach rules.
- Integrated rules (`update_after_swim`, dt clamped to 0.05 s): the ice roof is solid everywhere except inside an authored opening, where "inside" means the player's centre x lies within the opening. Ice top is `waterline − 10`. Crossing the waterline upward outside an opening stops the player at the waterline; inside an opening a breach needs `vy ≤ −breach_min_speed` (default 155, configurable per profile) and starts the airborne state; slower crossings settle at `waterline − height + spyhop_offset` and accumulate `spyhop_seconds` while up is held, turning on `spyhop_active` after `spyhop_hold_seconds`. A spyhopping diver stays pinned while up is held and inside the opening and ends the state when either stops.
- Airborne motion (`update_airborne`): gravity `air_gravity`, horizontal drag `surface_drag` per step, ends on timeout (`max_airtime`), on touching the waterline inside an opening (returns to the water) or on touching the ice top outside an opening (lands on top of the ice and can swim to find a gap).
- Camera look-ahead: `camera_look_ahead(player)` scales up to −105 px with proximity (within 180 px of the waterline) and upward speed; the state-based `camera_lookahead()` returns −108 while any diver is airborne, −82 while spyhopping, otherwise 0.
- Persistence: `resume_state` emits `{"version": 1, "states": {"0": {airborne, airtime, spyhop_seconds, spyhop_active, breached}}}`. `validate_resume_state(data, coop=…)` accepts exactly that key set, index keys `"0"` (and `"1"` in co-op), booleans that are real `bool`s, and must be called before any field is mutated.
- `reset(player_index=None)` clears one or all diver states; `update_*` returns `{airborne, spyhop, opening, breached}`.
- **Resolved in `fix/module-requirements-open-gaps-20261221`.** The isolated `surface_y`/`openings` API and its alternate breach threshold were removed; runtime and tests now use the single authored `SurfaceProfile` contract.

### `moving_platforms.py` — OG-MOVING-PLATFORM-001
- `MovingPlatformSet` is the data-driven floe runtime for custom levels and Level 14. Each definition needs `id, x, y, w, h, target_x`; `x, y` are the centre. Motion state per ID: position, velocity, angle (clamped to ±0.18 rad) and angular velocity (clamped to ±1.25).
- Collision: `platforms()` returns one one-way `Platform` per floe, 16 px thick, positioned at the rotated top edge with `id = "moving-platform-<id>"`; riders are carried by `carry()` using the previous transform.
- Update (dt clamped to 1/30 s): vertical buoyancy spring `buoyancy_stiffness` (15) toward the authored `y`; optional `water` basin (surface eases at `transition_speed` 90 toward `active_surface_y` when its `valve_device` matches both the value and type of `device_value`; buoyancy and exponential drag scale with submerged fraction); optional `current` zone (flow ×2 acceleration plus torque 0.06) gated by `device_id` and the typed `device_value`; player pushes from either end when the relative speed exceeds 12 and the player is within `push_band` (15), with impulse capped by `max_push_acceleration` (520) and speed by `max_speed` (185); horizontal damping 3.6; position clamped to `min_x/max_x` (default `x`..`target_x`) and `min_y/max_y` (default `y ± 22`).
- Mooring: docked when within `mooring_radius` (12) of `target_x` and slower than `dock_speed` (22); docking snaps to `(target_x, y)`, zeroes velocity and angle, writes `states[id] = 1` (0 otherwise) and `states[mooring_device] = bool(docked)`.
- **Resolved in `test/level14-floe-bound-contract`.** The custom-level validator checks moving-platform geometry, bounds, mooring devices and linked water/current gates before runtime construction. A Level 14 regression now asserts each imported floe satisfies `min_x ≤ x ≤ target_x ≤ max_x` and `min_y ≤ y ≤ max_y`, and that the full document has no validation errors.

### `movable_objects.py` (partial) — OG-MOVABLE-OBJECT-001
- Pushable stones and magnetic objects share `ObjectSpec` (centre-based `w/h`, `bounds` as min_x/max_x/min_y/max_y, optional `stops`, `snap_radius` 34, `initial_position`) with `MagneticFieldSpec` for attract (polarity 1) / repel (polarity 2) fields. An object needs an initial position or at least one stop, otherwise `ValueError`.
- Positions are plain `{"x", "y"}` dicts so they survive the resume snapshot. `nearest_stop` returns the nearest stop within `snap_radius`, else −1 (the object's discrete puzzle state). `clamp_to_bounds` snaps to a hard bound within 0.25 px.
- A moving swimmer touching an object pushes it by `vx × 0.55` (cap 180) and `vy × 0.45` (cap 150) per second, with dt clamped to 0.05 s, skipping locked objects and respecting solids.
- Collisions (`resolve_player_object_collisions`, run after player motion, needs the previous player positions keyed by `id(player)`): horizontal contact first, then vertical, using the swept player rectangle so a fast frame cannot tunnel through. A player pushing into an object moves it by `penetration × 0.55` (x) or `× 0.45` (y) unless it is locked or blocked by a solid; the player is then placed against the object's new face and loses velocity only if the object did not move. A final pass ejects any legacy overlap (saved position, field-driven object) along the axis of least overlap.
- Magnetic fields (`apply_magnetic_fields`): only `(field, polarity)` pairs whose `when` condition is already met are passed; polarity must be an exact built-in integer. Exact integer 1 attracts (never closer than `stop_radius`), exact integer 2 repels, booleans and every other value are inert. Never rely on tuple membership or equality alone for bool/int-distinct states. Per object, travel is `strength × (1 − distance/radius) × dt` capped at 16 px, summed over all fields, and the combined step is capped at 16 px again. Objects at distance ≤ 1 or ≥ radius are unaffected; locked objects never move.
- Ecosystem fields (`apply_ecosystem_fields`): only objects with non-empty `field_response_tags` respond; acceleration from `ecosystem_fields.evaluate_fields` (solids act as occluders) integrates into a per-object velocity with drag `exp(−2.2·dt)` and a 180 px/s cap. Velocities are cleared by `reset()`.
- `step` order is fixed: push, legacy magnets, ecosystem fields, clamp, resting-stop report (`{object_id: stop index or −1}`). `resolve_player_collisions` returns the same report.
- **Resolved in `test/movable-ecosystem-velocity-reset`.** Custom checkpoints intentionally persist movable-object positions and puzzle/controller state, not transient `ecosystem_velocities`. `Game.restore_custom_ecosystem_state` clears any pre-existing field velocity after restoring positions; field acceleration is recomputed from restored controllers and geometry on the next step. A round-trip regression verifies the position survives and momentum restarts at rest.

### `world.py` — OG-WORLD-001 *(reviewed; automated execution not claimed)*

**Purpose and ownership.** This module is the immutable authored campaign-layout catalogue and its deterministic construction/validation pipeline. It owns the static stage record, source-derived geometry, floor filtering, enemy-spawn support, pickup placement, realm scenery and the campaign builder registry. It does not own live puzzle state, level-specific puzzle transitions, enemy AI, guardian combat, save/resume state or runtime simulation of optional mechanic systems; those belong to `level_*.py`, `puzzle.py`, `game.py` and their owning subsystem requirements. Do not add a gameplay feature to this module merely because a suitable optional field exists on `CampaignLevel`.

**Authored record contract.**
- `CampaignLevel` is a frozen, slotted catalogue record. Its required fields are stage identity (`number`, `id`, `name`, `world_id`, `world_name`), dimensions, start/exit geometry, two-colour background and theme tokens, platform/hazard/decoration tuples, enemy spawn tuples and collectible tuples. Optional authored fields are `boss_id`, Arctic `surface_profile`, and the documented mechanic-data slots (`puzzle_devices`, `movable_objects`, `movable_fields`, `ecosystem_fields`, `current_zones`, `echo_surfaces`, `sonar_range`, `light_network`, `breath_profile`, `pressure_profile`, `gravity_fields`, `moving_platforms`, `kelp_fields`, `predator_prey`, `trench_lights`). Defaults are empty/absent unless a builder explicitly supplies the field. A slot is not evidence that a mechanic is implemented or authorized; the owning mechanic contract is required before populating it.
- `Hazard`, `Decoration`, `EnemySpawnPoint`, `Collectible` and `TrenchLightSource` are frozen, slotted records. Enemy spawns point to a platform by its index in the final retained platform tuple. Trench lights are immutable PP-12 scenery records with non-empty ID/kind, finite numeric x/y/radius and positive radius.
- The top-level record and record collections are immutable tuples, but optional mapping payloads are not deeply frozen by the dataclass. Do not store live mutable run state in the catalogue. If a future builder populates a mapping payload, it must be freshly constructed for each level instance and its consumer must validate/copy before mutation.

**Supported-level identity and construction.**
- `_LEVEL_BUILDERS` is an explicit, exhaustive mapping for built-in integer level numbers 1 through 21. `_create_campaign_level_without_flora(n)` and `create_campaign_level(n)` reject booleans, floats (including integral floats), strings, `None`, zero and values above 21 with `ValueError`; they never fall back to another level. Keep the public error type/message synchronized with tests.
- Each builder returns a fresh authored record with the canonical ID `level-NN`, correct world identity and world name, authored stage name, geometry, hazards, scenery, enemy spawns, pickups, background/theme, and any explicitly authored boss/surface/trench-light fields. All ordinary worlds use `WORLD_WIDTH`; Level 6 deliberately uses 8,200 px and an exit ending at x=8,160/8,200 (the expanded Sunken Ruins sanctuary is intentional).
- The seven world ranges are Levels 1–3 Coral Coast, 4–6 Sunken Ruins, 7–9 Deep Sea Trench, 10–12 Kelp Forest, 13–15 Arctic Ice Shelf, 16–18 Hadal Depths and 19–21 Nordic Realms. The stage-specific design authority is `docs/level-design/CAMPAIGN_STAGES.md`; `DESIGN_PRINCIPLES.md` governs level briefs and `MECHANICS.md`/`PUZZLE_SYSTEMS.md` govern mechanics. Static geometry changes must reconcile all four sources as applicable.
- Guardian identity is authored only for Levels 3 (`coral-warden`), 6 (`ruin-colossus`), 9 (`abyss-emperor`), 12 (`kelp-guardian`), 15 (`ice-leviathan`), 18 (`hadal-sovereign`) and 21 (`frost-jotunn`). Do not infer a guardian from the level number or add one without a requirement.
- Levels 7–9 carry their explicit immutable `TrenchLightSource` tuples. Levels 13–15 each receive a fresh Arctic surface profile. Other optional catalogue fields remain at their declared defaults unless an explicit builder and owning mechanic requirement says otherwise.
- Every level receives exactly two additional Pygame flora decorations. The pair is selected by the level's position within its world (three unique pairs per world), placed at 28% and 73% of world width with the authored y/scale formulas. Across seven worlds this yields 42 stable primary/secondary flora kinds. Keep those additions separate from source-authored decoration parity and preserve Journal/save IDs owned by the presentation/journal requirements.

**Validation contract (`validate_campaign_level`).**
- Level number must be an exact built-in integer 1–21. Identity strings must be non-empty after trimming. Width/height must be exact positive integers. Start and exit tuple lengths are fixed (2 and 4); their numeric values must be finite built-in int/float values (booleans rejected). Start must be inside the level; exit dimensions must be positive and its rectangle wholly inside the level.
- The level ID, every platform ID, every hazard ID and every collectible ID must be non-empty strings and unique across those collections. Decorations and enemy spawn points have no authored IDs in this record schema.
- Platform x/y/width/height/angle values must be finite; width and height must be positive. Hazard geometry must be finite, dimensions positive, and kind exactly `spikes` or `vent`. Decoration x/y/scale must be finite, kind non-empty and scale positive. Enemy spawn x/y must be finite; `platform_index` must be an exact integer within the final platform tuple and may not reference a one-way platform. Collectible x/y must be finite; kind must be `powerup`, `life`, `checkpoint`, `badge` or `pearl`; a non-empty power-up string is required exactly for `powerup` and forbidden for other kinds.
- This validator does not claim to validate every optional profile/mapping schema, colour token, boss identifier or every geometry rectangle against world bounds. Those payloads must be validated by their owning runtime adapters. Expand this contract before broadening validation behavior; do not imply this function is a universal deep validator.

**Retained bottom terrain and swim-through conversion.**
- `campaign_floors` accepts either a `CampaignLevel` or a platform tuple and returns only non-one-way platforms whose IDs are in the explicit `_CAMPAIGN_FLOOR_IDS` allowlist. It must not infer floors from y/size heuristics.
- `_apply_swim_through_campaign_geometry` removes all legacy one-way traversal ledges but preserves every authored solid platform, including small solid puzzle baffles. It fails if no retained floor exists. Enemy spawns that referenced removed/non-floor platforms are projected onto retained floors; spawns already supported by a floor retain their authored x unless outside the 20 px leading/50 px trailing support margins. The final platform index must reference the retained tuple.
- Floor support uses 12 px pickup leading inset/42 px trailing inset or 20 px/50 px for enemy spawns, with 20 px search steps and nearest authored x preference. The candidate must fit the 30 px pickup width. Checkpoints use the nearest floor by horizontal proximity and a 15 px vertical offset; Double Shot targets authored x=2,400 and uses 36 px offset; ordinary power-ups/lives/badges use 38 px offset. The badge targets the centre of the middle retained floor.
- All non-pearl collectibles are relocated to retained bottom terrain. Hazard avoidance uses the pickup's actual vertical collision band, not the hazard's horizontal projection alone; candidates must maintain at least 12 px horizontal clearance from every hazard intersecting that band. If no safe support exists, construction raises `ValueError` rather than silently placing the pickup in a hazard. Pearl-clam positions are authored separately and remain unchanged. The Level 2 solid `garden-flee-light-baffle` remains intact.

**Acceptance and traceability.**
- `tests/test_campaign.py`: all 21 IDs/builders; exact selected stage layouts, Level 2 baffle, Level 6 expanded width, world/floor identities, supported spawn and pickup placement, hazard clearance, invalid input types/ranges, duplicate IDs, malformed spawn/power-up/exit records, flora identity failure and builder-registry exhaustiveness.
- `tests/test_puzzle_data_parity.py`: pinned archived-source fixture identity; all 21 campaign layouts compared exactly for retained solid platforms, hazard records, spawn records and collectible ID/type/power-up data; decoration multisets compared with only the two documented Pygame flora additions. The extended fixture is generated in CI from the retained JavaScript reference and CI sets `ORCA_REQUIRE_EXTENDED_PUZZLE_PARITY=1`; ordinary local runs without the extended fixture may skip these assertions.
- `tests/test_campaign_current_echo_parity.py`: all-level campaign-to-custom current import inventory, current-zone gate and boundary behavior, Level 7 sonar material/absorber parity. This tests adapter consumers and serialization parity, not a second implementation of static layout geometry.
- `tests/test_import_all_levels_playable.py`: all 21 catalogue entries convert to custom format, validate and advance 30 fixed updates. This is a bounded construction/import smoke check, not a full level playthrough or mechanic-parity proof.
- `tests/test_rendering_parity.py`: realm ambience and friendly-creature decorations remain visual-only and do not enter enemy spawn lists; world-specific decoration expectations are checked.
- `docs/level-design/CAMPAIGN_STAGES.md` defines the 21 stage briefs; the mechanics and puzzle documents define runtime dependencies and known limitations. A new stage, layout object, collectible, enemy spawn, ambient species or optional profile field requires an approved requirement and corresponding acceptance target before implementation.

**Review boundary.** Full source inspection covered all 1,818 lines, including record definitions, validation, floor selection/remapping, all 21 builders, explicit dispatch, realm flora selection and final validation. Relevant assertions were read in the tests above. This is source/assertion review only: no pytest, compile, Pygbag, desktop/browser playthrough, visual acceptance or asset review was executed.
## 2. Game core

### `game.py` — OG-GAME-001..008
**Frame loop.** `Game.update(dt)` does nothing while stopped or complete; it clamps `dt` to 1/15 s (time beyond that is dropped, not queued), advances timers (elapsed time, sonar markers, status message, shoot cooldown, freeze, fall-recovery cooldowns) and runs `_step` in fixed 1/60 s sub-steps, then updates the camera (Arctic surface look-ahead, camera allowed above the world only when a surface system exists).

**`_step` order (must stay stable):** invulnerability timers → level puzzle/runtime update → shade playback and occupancy → diver occupancy → breath system (per diver; air-low messages, damage) → companion update → custom entity currents and predator/prey → Level 14 floes with rider carry → custom moving platforms → puzzle geometry sync → currents, custom water, pressure and gravity fields → player physics for each diver (skipped and velocity zeroed while `freeze_seconds > 0`; airborne divers use the surface system instead) → movable-object step and collisions → custom light network → ceiling/bounds clamp → environment damage → pressure depth → enemies (stomp +250 points, contact and projectile damage) → shooting and projectiles → sonar, calls, interact → shade recording → guardian start and update → hazards, light hazards → void fall → collectibles → exit check. Norn's Shade resume traces reject interaction callbacks at timestamp 0 because playback starts at t=0 and dispatches only later timestamps. Level 19 completion, progress, rune prerequisites and numeric gate orientations preserve the exact authored state type.

**Rules the frame loop enforces.**
- Divers are clamped to `x ∈ [0, world.width − width]` and to a ceiling of y = 48 (0 when the level has a surface system); upward velocity is zeroed at the ceiling. Falling below `GROUND_Y + 120` triggers the void-fall penalty.
- Both divers must be inside the exit rectangle; the puzzle must be complete; a level guardian (or Echo guardian in bonus stages) must be defeated. Each failed condition shows its own message; `level_complete` is only set when all hold.
- Damage (`_take_damage`): explorer difficulty never takes damage; invulnerable divers ignore it; a protection hit (power-up or bubble shell) is consumed first with 0.65 s invulnerability; otherwise 1.1 s invulnerability, knockback `vy −230`, `vx −facing × 110`, `lives −= max(1, amount)`; at 0 lives `_recover_at_checkpoint` runs.
- Checkpoint recovery: `deaths += 1`, lives reset to 3, power-ups cleared, respawn at the checkpoint (else the level start) with 1.5 s invulnerability and 0.75 s freeze, partner placed 82 px to the right, custom puzzle runtime, movable objects and projectiles reset. Void fall costs one life, respawns at the level start (not the checkpoint) with 1.1 s invulnerability and 0.6 s freeze, with a 0.6 s per-diver cooldown; at 0 lives it runs checkpoint recovery instead. Respawn lands the diver on the first supporting platform at or below the saved position.
- Score (`add_score`): non-negative finite numbers only (booleans rejected), integer part added, one life per crossed 10,000 boundary, lives capped at 99, one `bonusLife` audio event per award. The next milestone is derived from the score, never stored.
- Collectibles use a 30 × 30 pickup box; each ID is collected once. Power-ups: Sea Berry size 1.4 (ignored while Golden Krill is active), Golden Krill size 1.8 and jump 1.35, Bubble Shell only when no size or double-shot power is active, Double Shot; each grants one protection hit. Size is clamped to 0.65–2.25 and the player's feet stay fixed when resized.

**Verified gaps and open items.**
- **Resolved in `fix/pearl-score-milestone`.** Pearl pickups now award their 500 points through `add_score`, so crossing a 10,000-point boundary grants the extra life and audio event immediately. Regression coverage verifies a pearl collected at 9,500 points advances the score to 10,000 and grants one life.
- **Resolved in `refactor/level-puzzle-update-adapters`.** Campaign puzzle construction now uses an explicit registry for levels 1–21 (including Level 10), and `Game._step` dispatches update signatures through puzzle-class adapters instead of level-number branches. Levels 16 and 17 expose their enemy pressure-burst parameters from their own emitter configuration; `Game` no longer duplicates those coordinates or tuning values. Regression coverage advances every campaign level through its registered update adapter and checks both level-specific enemy burst configurations.
- **Resolved in `fix/coop-supported-respawn`.** Player 1 and Player 2 now share `_place_at_supported_spawn` for checkpoint and void-fall recovery. Player 2's checkpoint offset is resolved against the actual supporting platform (including one-way shelves), and its void-fall path no longer duplicates the search. Regression tests cover both partner recovery paths on one-way platforms.
- **Resolved in `fix/coop-void-fall-rejoin`.** Void-fall now follows the JavaScript co-op rule: when the other diver is grounded and outside their own fall-recovery window, the fallen diver rejoins at that diver's position. In solo play, or when the other diver is not safely grounded, the fallen diver respawns at the level start. Losing all lives still recovers both divers at the saved checkpoint. Regression coverage checks rejoining from either player slot and the start-respawn fallback.
**Input-driven actions.**
- Shooting: cooldown 0.22 s per diver; projectile speed 560 px/s in the facing direction, spawned at the nose (`x + width + 2` facing right, `x − 10` facing left) at 48 % of the body height; Double Shot fires two at ±65 px/s vertical and ±3 px offset. Projectiles die on leaving `[0, world.width]` (audio `seedshotRetract`), on activating a bonus-stage plant or a shootable device within 32 px (`seedshotGrow`), or on hitting an enemy (a defeated enemy is worth 250 points through `add_score`). Guardian hits are resolved in the guardian update, not here.
- Sonar (edge-triggered, per diver): plays `sonar`, calls the puzzle's `sonar` (Levels 7 and 15 pass the player index), lists hidden and revealed devices within `sonar_range` (default 800) sorted by distance, shows up to three captions plus a "n more" tail when captions are enabled, otherwise the puzzle hint or "Sonar pulse emitted." (hint only when `sonar_hints` is on), emits a panned `sonarReturn` tick per device when `sound_radar_enabled`, and keeps 3.2 s edge markers. Devices already solved (`states[id] is True`) are not reported.
- Journal scan: each sonar pulse records the single nearest undiscovered target within 680 px (enemies, ambient decorations, the active guardian) and posts a "Journal entry recorded" message; Tide Trials never record.
- Calls (whistle, pulse, contact; edge-triggered): Level 2 and custom levels accept all three with a 560 ms per-diver cooldown and 720 ms visual waves. Whistle attracts configured schools, pulse nudges reactive walkers through `apply_call_pulse`, and contact switches a nearby custom companion to follow and produces a partner-heard response when the other diver is within 900 px. Contact does not count as the Level 2 whistle/pulse duet.
- Hazards: a diver who is not invulnerable takes one hit from the first overlapping hazard rectangle per step; light-beam hazards are applied separately.

**Open gaps from this pass.**
- **Vertical-lifetime concern resolved as a false positive by source comparison.** Both Pygame (`Game._fire`, `_update_projectiles`) and the JavaScript reference (`src/player/Projectiles.js` and `WorldSystem.#movePlayer`, commit `1306e2fe8e`) give single and Double Shot projectiles a non-zero horizontal speed (±560 px/s) and remove them when they leave horizontal world bounds. Double Shot's vertical component (±65 px/s) does not make them unbounded. Regression coverage checks single/double shots in both facing directions. Neither implementation collides player seedshots with platforms; this remains a shared source behaviour, not a Pygame-only parity gap.
- **Resolved in `refactor/shared-seedshot-firing`.** Player 1 and Player 2 now use one `_update_player_shooting` path and one `_fire(player)` projectile builder. Their input source and cooldown storage remain independent, while muzzle position, single/double-shot geometry, projectile speed and sound event are shared. Parameterized regression coverage compares both divers, both facing directions and both shot modes.
- **Resolved in `refactor/level-puzzle-update-adapters`.** The input-action contract above explicitly records that Tide Trials do not create Journal entries and that calls are supported only in Level 2 and custom levels. `_try_calls` now excludes Tide Trials before dispatch, even when the trial retains `world.number == 2`; regression coverage verifies that collision case.
**Construction (`Game.__init__`).** Mode flags are mutually exclusive in practice: campaign (`level_number` 1–21, otherwise `NotImplementedError`), bonus (`bonus_stage` 1–8, 8 = Convergence; world from `create_echo_world`), custom (`custom_level` given → `level_number = 0`) and Tide Trial (level number taken from `tide_trial["realm"]["level"]`, world replaced by a 1,800 × 840 flat arena with start (135, 420), exit (1,687.5, 412, 63.75 × 52) and a single floor platform `tide-trial-floor`, no hazards, decorations, enemies, collectibles or guardian). The new run starts with 3 lives, score 0, 0.9 s start invulnerability, the partner (co-op only, character `raccoon`) 82 px to the right with 1.1 s invulnerability, Player 2 using the built-in Player 2 key layout. Guardian arenas are the last non-one-way platform with a 210 px height.
- **Resolved in `refactor/level-puzzle-update-adapters`.** The campaign puzzle factory is keyed explicitly by all 21 supported level numbers; Level 10 has its own entry and an absent factory raises `NotImplementedError` instead of falling through to Level 10.
- `TrenchLightingSystem(profile)` consumes only the active campaign level's authored `trench_lights`; bonus, custom and Tide Trial runs pass an empty profile.
- **Resolved in `fix/validate-environment-transition-profiles-20261221`.** `transition_environment` validates candidate breath pockets and pressure domes against the complete candidate zones before committing any surface, breath or pressure geometry. It preserves the constructor limits (1–32 pockets; 1–12 domes), validates typed IDs and pressure-device gates, and rejects a zone shrink that would strand an existing pocket/dome. Regression tests verify invalid replacements leave all environmental systems unchanged.
- **Resolved in `fix/custom-environment-strict-state-gates-20261221`.** Custom current-zone requirements and gravity gate/polarity conditions now compare both the value and Python type, matching the retained JavaScript `===` condition semantics and the existing ecosystem-field evaluator. `True` no longer satisfies an authored integer state of `1` (or vice versa); regression coverage exercises current flow, gravity gates and gravity polarity.
- **Resolved in `fix/custom-movable-object-checkpoint-positions-20261221`.** Custom ecosystem snapshots now persist every live custom movable-object position independently of legacy campaign root objects. Restore validates the complete object-ID set, finite coordinates and authored bounds before committing puzzle state, then restores positions and clears transient velocities. Regression coverage checks position round-trip and rejects out-of-bounds positions atomically.
**OG-GAME-008 — Custom environment, puzzle orchestration and encounter integration.**
- Custom object construction maps authored object and field records to \`ObjectSpec\`/\`MagneticFieldSpec\`; absent records produce no runtime. Object motion uses current solid geometry, typed device prerequisites, typed field gates, ecosystem-field response and bounded authored stops. Discrete stop states are synchronized back to puzzle state after motion/collision.
- Custom light-network obstacles backed by movable objects are derived from their current live positions and authored dimensions; static obstacles are copied from source data. Recompute the light network after movable-object and player-movement steps so receivers and harmful beams reflect current geometry.
- Custom water volumes advance with \`dt\` clamped to 0–0.1 s. The exact typed device value selects open/closed surface targets; a matching hold device freezes the current surface. Surface movement is bounded by transition speed. Buoyancy is proportional to submerged body fraction and drag is exponential; both apply independently to every active diver.
- Custom pressure fields apply to each active diver. Pressure-network emitters have independent runtime cooldown/warning/pending state even when sharing a controller; a newly active device starts a 0.35 s warning, closing the device cancels warning/pending bursts, and a pending burst fires once cooldown reaches zero. Always-on networks use their own cooldown. The one-frame \`just_fired\` guard prevents immediate cooldown decrement after firing.
- Custom currents reset a diver's flow each evaluation, then apply only the first matching authored zone. Default mode tests diver centre; \`overlap\` tests the full body; exclusions are centre-point tests; every prerequisite uses exact value-and-type equality. Gravity fields require exact typed gate and polarity values, use radial linear falloff outside the stop radius, cap \`dt\` and velocity, and skip unknown polarity states.
- Custom moving platforms preserve each rider's pre-update transform, advance the authored motion model, replace active platform geometry and carry only actors who were riding before the update. Campaign and custom Level 14 floe adapters must preserve position, velocity, angle, angular velocity, docking state and release riders consistently. Kelp-gate geometry is added/removed from active solids as live growth crosses the authored blocking threshold.
- \`_resolve_movable_object_collisions\` gathers unique campaign/custom object sets, evaluates each object's typed prerequisites, resolves actor/object contact against current solids and synchronizes discrete stop state. Do not treat this dispatcher as covered by the generic object-step tests: there is no dedicated assertion that calls the Game-level post-swim collision dispatcher, so add one before changing its collision response.
- Custom ecosystem checkpoint snapshots are available only for custom puzzles with the snapshot interface. They include live movable-object positions and derived nearest stop indices, but exclude transient ecosystem velocities. Restore validates the complete movable-object ID set, exact x/y mapping shape, finite numeric coordinates and each object's authored bounds before puzzle-state restore; then it commits positions, clears transient velocities, recomputes stops and synchronizes the puzzle. Legacy schema-1 snapshots without the new \`movable_objects\` key restore matching campaign root-object positions only. Invalid movable positions must leave both puzzle state and live object positions unchanged.
- \`_step_custom_environment\` advances entity currents/predator-prey with solid-platform occluders, puzzle-owned floe motion, custom moving platforms, puzzle geometry, campaign/custom currents, water, pressure and gravity. The enclosing \`_step\` order remains authoritative: puzzle/occupancy/breath/companion update first, custom environment next, player physics, movable objects/collisions/light, pressure/enemies, actions, shade/guardian, hazards, fall, collectibles and exit.
- Puzzle runtime integration updates pressure bursts, both shade traces and shade occupancy, diver plates, per-diver breath state and companion ownership exactly once per simulation step. Environment pressure depth and walker events are applied per actor; stomp grants the shared 250-point award, contact/projectile applies authored damage to the affected diver.
- Norn's Shade input dispatch uses each diver's remapped bindings and independent trace slot. Recording/playback accepts only exact integer player indexes 0 or 1, rejects Player 2 in solo mode, reports too-short traces, and records only puzzle-reported interaction IDs. Replay callbacks are revalidated by the puzzle's interaction allowlist/range/completion rules. Shade occupancy is derived from currently playing shade actors, not a saved sticky plate flag.
- Puzzle geometry sync is a no-op in bonus and Tide Trial modes. Custom mode toggles only authored kelp-gate solids; campaign mode uses the explicit puzzle-class geometry-sync registry. A new puzzle class needing dynamic geometry must register its sync adapter and tests rather than add a level-number branch.
- Calls are edge-triggered and have independent held-state for both divers. Tide Trials reject calls; puzzle-specific \`emit_call\` may reject a call before audio/effects; accepted pulse calls nudge reactive walkers, contact calls notify a nearby partner within the configured contact range, and all accepted calls emit the authored audio/message response. Interaction updates anchor ownership continuously when the puzzle owns an anchor; otherwise it selects the nearest device and interacts only on a fresh press edge. The active diver's successful interaction ID is recorded into that diver's shade trace. Completion feedback is mode-specific.
- Boss start requires a configured arena and an incomplete encounter. It waits for puzzle completion except custom \`defeat_boss\` objectives, then starts when either active diver crosses the arena threshold. Bonus mode creates the stage-specific \`EchoEncounter\`; campaign/custom mode spawns the authored boss. Level 18 immediately refreshes its boss station after spawn. Encounter update dispatches damage, projectile hits, defeat animation and audio/messages; boss-mode completion is separate from campaign exit completion.
- Sonar is edge-triggered per diver. Level 7 and Level 15 receive the actor index; hidden revealed devices within the authored range are sorted by distance, solved devices are omitted, up to three captions are shown, sound-radar ticks are panned to the listener and markers live 3.2 s. Journal scan records only the nearest undiscovered catalogue target within its configured radius; Tide Trials never journal-scan.
- \`Game.update\` clamps frame delta to 1/15 s and splits it into steps no larger than 1/60 s; stopped/completed games do not advance. Camera follow occurs after simulation and uses surface look-ahead only when the surface system exists.

**Focused assertion review and remaining evidence.**
- \`tests/test_custom_level.py\`: selected assertions inspected for object push physics and solid blocking, magnetic fields and exact typed gates, live light obstacles, custom water target/hold/buoyancy, pressure network warning/cooldown and shared-controller independence, gravity gates/polarity, campaign/custom floe motion and rider release, Norn shade import/playback, custom ecosystem snapshot/restore atomicity and movable-position persistence. The 337 KB module was searched and inspected at these focused regions, not read assertion-by-assertion in full.
- \`tests/test_custom_environment.py\`: breath/pressure profile conversion and validation, per-diver air/exposure budgets, grace/damage timers, independent co-op recovery and checkpoint reset.
- \`tests/test_level_eighteen.py\`: Level 18 waterline and pressure-field stepping, per-diver environment application, warning/relay timing, one-hop relay semantics, device-gated coil, boss station recovery window and resume-derived state.
- \`tests/test_level_nineteen.py\`: shade recording bounds/allowlist, playback, optional memory plate/cache, per-player recording and playback, interaction capture through Game, remapped key dispatch, resume validation and independent traces.
- \`tests/test_gameplay.py\` and \`tests/test_coop.py\`: score/damage/projectile/edge behavior, registered puzzle adapters, strict movable state gates, partner interactions, companion/anchor ownership and per-diver void-fall recovery.
- \`tests/test_bosses.py\`: all seven guardian definitions, attack families, phase-two cadence, nearest-diver targeting, projectile damage and timed defeat lifecycle. This is BossSystem coverage; it does not by itself prove every Game encounter-start UI path.
- \`tests/test_resume_data.py\`: custom ecosystem, waterline, pressure-network and per-diver pressure-depth snapshot validation/round-trip and atomic failure assertions.
- Coverage gap: no focused test directly exercises Game's \`_resolve_movable_object_collisions\` dispatcher, and the Game-level \`snapshot_custom_ecosystem_state\` legacy schema-1 fallback is not separately asserted. Preserve these as explicit follow-ups; do not describe the entire Game feature surface as exhaustively tested.
- Review status: source review completed across all 2,524 lines, including previously reviewed construction/frame/action paths and the remaining custom environment, shade, snapshot, geometry-sync, boss-start and interaction methods. Selected relevant assertions inspected; no pytest, compile, Pygbag, desktop/browser, visual or manual acceptance was executed.

### `environment.py` — OG-ENV-001
- **Breath (`BreathSystem`, per-diver `BreathState`).** Constructor validates finite numeric inputs, positive zone and `max_air`, `drain ≥ 0`, `refill > 0`, `0 ≤ warning_at < max_air`, `grace ≥ 1.0 s`, `damage interval ≥ 1.0 s`, 1–32 pockets with unique IDs lying wholly inside the zone. Defaults: air 100, drain 4/s, refill 40/s, warning 30, grace 5 s, damage interval 2.5 s. The stored `warning_at` is silently capped at 75 % of `max_air`.
- Update contract (per diver, `dt ≥ 0` intentionally unclamped, matching the retained JavaScript component): outside the zone everything resets to full; in a pocket air refills and timers reset; elsewhere air drains, grace starts when the tank empties (not consumed in the same tick), then `damage` is returned once per damage interval. `warning_started` fires once per low-air episode and is cleared on refill or depletion. The production caller is `Game.update`, which caps a frame at 1/15 s and passes `_step` slices no larger than `SIMULATION_STEP` (1/60 s); standalone callers retain responsibility for choosing their time slice. Result keys: `in_zone, pocket_id, air, max_air, warning, warning_started, grace_remaining, damage_remaining, damage`. Resume: `resume_state`/`validate_resume_state(data, coop=…)`/`restore_resume_state`, `reset(index=None)`.
- **Directional pressure fields.** `apply_pressure_fields` adds `velocity × strength × dt` (dt ≤ 0.05 s) to every diver inside an active rectangle and clamps the resulting speed to ±300 horizontally and ±260 vertically; a field is active when it has no `device_id` or its device state matches `device_value` in both value and type, matching JavaScript strict equality.
- **Pressure network (`PressureNetwork`).** One emitter and any number of relays, each with an ID, a non-zero direction, `range ≥ 0`, `half_angle ∈ [0, π]` and non-negative strength; relay IDs unique; cooldown finite and ≥ 0; speed caps default 360/300. `fire` applies the emitter impulse to every actor inside its cone, then, for each relay inside the emitter cone, applies `emitter strength × relay multiplier` to actors inside the relay cone; relay output never chains. Each stage returns a render record (`emitter_id, relay_id, x, y, direction, strength, affected_players`). A target within 1 px of a source counts as inside.
- **Pressure depth (`PressureDepthSystem`).** Single-diver exposure meter (one instance per diver; Game owns a second one for the partner): validation as for breath (1–12 domes, unique IDs, inside the zone, device-gated domes need a non-empty string ID and a bool/int/str value; `max_exposure > 0`, `exposure_per_second > 0`, `recovery > 0`, `0 ≤ warning < max`, grace and interval ≥ 1 s); defaults 100 / 16 per s / 32 per s / 60 / 5 s / 2.5 s. Exposure rises outside any powered dome inside the zone and falls inside a dome or outside the zone; at maximum exposure the grace timer runs, then `damage` repeats every interval. Result keys include `in_zone, protected, dome_id, exposure, warning, warning_started, critical, grace_remaining, damage, recovering`. Device-gated dome activation compares both state value and type, so boolean `True` cannot activate a dome authored for integer `1`.
- **Decoration glows (`BioluminescenceSystem`, `GlowSource`).** Visual only: up to 64 validated sources (finite, radius > 0, intensity 0–1, three 0–255 integer channels); `from_decorations` maps decoration kinds across all seven realms to a colour and radius (a lookup table of about 40 kinds) at intensity 0.5, 24 px above the decoration. This system must not replace the Trench darkness layer.
- **Trench lighting (`TrenchLightingSystem`, Levels 7–9 only).** Level-specific light landmarks are immutable `TrenchLightSource` records carried by `CampaignLevel.trench_lights` (three entries per level); the runtime validates finite coordinates, unique IDs, non-empty kinds and radii within 1–280, with at most eight authored sources. An empty profile disables trench darkness; custom, bonus and Tide Trial runs pass an empty profile. Constants: ambient 0.72, player lantern 184, spore 96, ≤ 12 lights (2 player, up to 8 authored); `sources_for` orders player lanterns, authored sources, then live projectiles as spores; `visibility_polygon` casts 32 uniform rays plus three rays per blocking-rectangle corner and clips each at the nearest rectangle (ray count < 8 or radius ≤ 0 returns an empty polygon).
- **Light propagation.** `LightPropagationSystem` is a thin stateful wrapper over `light_beams.trace_light_network`; `configure` sets the network and static obstacles, `update(states, dynamic_obstacles)` re-traces.
- **Open gaps.** (1) **Resolved in `refactor/shared-survival-validation`.** Breath and pressure now share finite-number validation and the warning/grace/damage-timer bounds, while retaining their distinct capacity and rate rules. Regression coverage checks non-finite zones and timers in both systems. (2) **Resolved in `fix/trench-lights-in-campaign-data-20261221`.** The nine PP-12 scenery lights are frozen `TrenchLightSource` records on `CampaignLevel.trench_lights`; `Game` passes the active profile to the runtime. The runtime validates IDs, kinds, finite coordinates, radius bounds and the eight-source limit. Regression coverage checks exact authored data, campaign handoff, empty non-trench profiles and invalid/duplicate records. (3) **Resolved in `fix/trench-light-boundary-guards`:** `TrenchLightingSystem` clamps ambient alpha to 0–1 and player/spore radii to 1–`MAX_RADIUS`; `visibility_polygon` skips mappings or objects explicitly marked `blocksLight=False` and treats unspecified flags as blocking. (4) **Resolved by production-call verification in `fix/breath-fixed-step-caller-contract-20261221`.** The breath component keeps the retained JavaScript contract and does not impose its own upper `dt` clamp. Pygame's production caller is `Game.update`, which caps each frame at 1/15 s and divides it into `_step` slices no larger than 1/60 s. Regression coverage verifies a 1-second input frame produces four bounded breath updates, while component-level tests preserve the unclamped drain/refill/timer behavior. (5) `LightPropagationSystem` re-traces every update; cache by `(states, obstacles)` if profiling shows a cost.

### `app.py` — OG-APP-001..008 *(source reviewed; runtime acceptance unverified)*

**OG-APP-008 — Application controller lifecycle, event routing and portable save eligibility.** The controller must keep campaign, custom, Tide Trial and standalone boss-mode state isolated; route events without leaking menu input into gameplay; validate imports before transactional commit; export only restorable campaign/bonus checkpoints; and preserve the previous campaign checkpoint during non-resumable boss-mode play. The async bootstrap owns Pygame/Pygbag initialization, frame presentation, browser upload hookup and orderly shutdown.

**Bootstrap and custom-level entry.**
- `parse_level_argument` is shared by the Python entry points. No `--level` means campaign/menu startup; a missing value or another option in its place raises the documented usage error.
- `create_custom_level_game(path)` loads the original bytes and parsed document, rejects every validation error before constructing `Game`, converts the document and objective, then binds the isolated custom resume store to SHA-256 of the exact source bytes and the sibling `.resume.json` path. Replacing/editing the source invalidates the previous custom checkpoint.
- `main(level_path)` initializes Pygame/mixer/display, creates a fixed logical 960×540 surface, maps input to the current resizable window and letterboxes presentation. Mixer initialization failure is tolerated. Custom startup validates before a Game exists; invalid files quit Pygame and exit with `Could not start custom level`.
- Browser startup installs the upload listener; failure is a user-visible notice. The async frame loop processes mapped events, persists campaign progress, advances controller/audio/game, draws and presents, flips the display, and yields with `await asyncio.sleep(0)` every frame for Pygbag. Exit saves the appropriate incomplete run, closes narrator/audio and quits Pygame.

**Save ownership and eligibility.**
- Campaign progress writes are disabled in custom mode. Campaign resume writes are disabled for no game, completed runs, Tide Trials and standalone boss-mode challenges. Campaign resume autosaves at the configured one-second interval while playing and clears on normal completion; boss-mode completion retains the prior campaign checkpoint.
- Custom resume writes are allowed only for an incomplete custom game and use the per-document hash-bound `CustomResumeDataStore`. Custom completion clears that checkpoint and changes to victory with the explicit no-campaign-progress message. Leaving a custom run saves its incomplete checkpoint, stops the game, clears custom-mode state and refreshes the custom-level catalogue.
- Portable export serializes current campaign progress and the active incomplete resumable campaign run, otherwise it preserves the supplied prior campaign checkpoint. It must not snapshot Tide Trial or standalone boss-mode gameplay into the campaign resume field. This keeps export eligibility aligned with campaign autosave and with `_build_campaign_game`, which reconstructs a campaign/bonus run but does not restore the standalone boss-mode constructor identity.
- Custom mode cannot import/export campaign saves. Campaign import parses and validates first; JavaScript live-save conversion runs before commit. Candidate game reconstruction occurs before either store is committed. Only after a successful transactional commit are presentation progress/profile and active game changed. A malformed import leaves the existing game and stores untouched. Pygame transfer without a resume clears the old campaign checkpoint; import failures are shown to the user and unexpected errors are logged.
- Browser upload accepts text only and an empty or allowlisted JSON/text MIME type; the actual portable parser enforces the byte-size/schema ceiling. Import requires explicit confirmation; cancel clears the pending source without applying it.

**Controller state and event routing.**
- `AppController` owns the current game reference, custom-mode/store state, campaign resume snapshot, autosave elapsed time, pending import, browser upload pending flag, audio game identity and narration de-duplication state. SDL window creation/event polling and final display presentation remain in `main`.
- Entering a custom run constructs and restores the candidate before stopping the campaign game. It saves/preserves the campaign checkpoint only if the campaign resume write succeeds; a skipped save must not overwrite an existing checkpoint. Failed custom startup leaves the existing game active and marks the matching catalogue entry invalid. Leaving saves the custom checkpoint and releases its runtime.
- Controller update starts/stops stage music only when game identity changes, applies audio preferences/pause state, clamps clock delta to the shared maximum, updates the game only in playing mode, updates audio in playing/victory, then performs mode-specific persistence.
- Event routing handles import confirmation first; Ctrl+E export and Ctrl+I import; title-screen R resume; development shortcuts only under explicit desktop opt-in; solo character shortcuts only for unbound digit keys; presentation menu transitions; custom-level entry/exit; control binding changes; shade actions; normal gameplay keydown only when the event began and ended in playing mode; keyup and focus-loss release both players' held inputs. A menu keydown must not leak into a newly started game.
- F1–F21 and Ctrl+B/N/M/G/H/J/K are development-only direct stage shortcuts, enabled by `ORCAGAME_ENABLE_DEV_SHORTCUTS=1` (truthy spelling accepted) on desktop only. They are disabled by default, on Emscripten and during custom runs. Normal campaign atlas progression remains the release path.
- Menus render on a plain backdrop so the active game/HUD does not bleed through. Narration is enabled only by the screen-reader option; missing backend produces one notice, not repeated notices. Spoken text is rebuilt only when the presentation/game narration signature changes and spoken only when the announcement itself differs. Disabling narration resets the de-duplication state.
- Current presentation identity, cosmetics and accessibility are applied to a restored/imported game after successful restore/commit; stale profile presentation values are not restored from the run snapshot.

**Resume reconstruction and mode separation.**
- `_build_campaign_game(snapshot)` reconstructs gameplay from saved level, difficulty, bonus stage and co-op identity, then delegates gameplay state to `restore_game`; it does not apply profile state or mutate Presentation. `_restore_campaign_resume` applies the current profile/accessibility and then activates playing mode/death bookkeeping.
- Standalone boss-mode constructor identity is not part of this campaign snapshot contract. `_save_campaign_resume` and portable export must therefore retain the previous campaign checkpoint rather than serialize a boss-mode Game as if it were an ordinary campaign/bonus run.
- Tide Trials and custom runs remain separate from campaign resume storage. Custom resume identity is content-addressed; campaign profile/progression writes never happen in custom mode.

**Requirement and acceptance targets.**
- `tests/test_app_controller.py`: custom startup failure/success, campaign checkpoint preservation, successful and failed import transaction ordering, campaign/custom autosave intervals, shade/character event routing, browser upload MIME/text checks, injected desktop picker, controller clock/audio/update ordering, and portable export preserving campaign checkpoint during boss mode.
- `tests/test_app_controls.py`: F1–F21 and Echo shortcut maps, no menu-key leakage, unchanged control mapping preserves held keys, changed mapping clears held keys, solo character shortcut respects bindings, CLI parser, frame clamp, narration signature and remappable shade controls. Desktop opt-in/browser/custom rejection for development shortcuts is also asserted.
- `tests/test_app_resume.py`: campaign run snapshot reconstruction, application of the current profile/accessibility identity, and construction without presentation side effects.
- `tests/test_custom_level_catalog.py`: valid/invalid catalog entries, missing directory, custom game factory validation, and custom-run isolation from campaign progress/resume.
- `tests/test_save_data.py` and `tests/test_save_transfer.py`: portable schema/migrations/limits and atomic desktop export behavior. `tests/test_narration.py`: browser/native speech backend behavior and unavailable-backend fallback.
- `tests/test_presentation.py`: menu, atlas, profile/accessibility, progress/unlocks, boss mode, Tide Trial, journal, controls/touch and narration content contracts. These tests cover Presentation behavior; they do not prove the full desktop/browser app loop.
- The full `main` loop, real file dialogs/downloads, browser upload event delivery, native screen-reader integration, window resizing/letterboxing, and actual Pygbag lifecycle still require desktop/browser acceptance. No such manual acceptance is claimed by this source review.
- `AppController.draw` does not have a dedicated assertion for narration de-duplication across a live rendered frame; backend tests and Presentation narration-text tests do not substitute for that integration test.

**Review boundary.** All 730 lines of `app.py` were inspected, including module helpers, custom-level factory, AppController methods, event routing and async bootstrap. Relevant assertions were inspected in the app controller/control/resume, custom catalog, save transfer/data, narration and presentation tests. A boss-mode portable-export inconsistency was found and corrected: export now retains the prior campaign checkpoint instead of snapshotting the standalone boss challenge. Regression tests were added. Source/assertion review only; no pytest, compile, Pygbag build, desktop session, real browser session or visual/manual acceptance was executed.
### `hud.py` — OG-HUD-001
- `build_hud_chips(game)` returns `(icon, value, label)` tuples in this order: player name, level (`L01`… with world name, bonus/Tide variants), difficulty (`EASY`/`HARD`), lives, score (`1,234`), deaths, active power-up, objectives `solved/total` (when the level has any), badges `n/21` (campaign only), air (Level 13, plus `P2` in co-op), pressure (depth systems, plus `P2`), shade mode, guardian health percent.
- `score_life_meter(score)` returns `(remaining, fraction)` with `progress = score mod 10,000`, `remaining = 10,000 − progress` (a score of exactly 10,000 gives 10,000 remaining and fraction 0) and the fraction clamped to 0–1. It reads `SCORE_LIFE_THRESHOLD` from `game.py`, so the meter and the extra-life award share one constant.
- `level_six_boss_status` is only shown on Level 6 after the guardian has started and returns one of three states (sanctuary locked, core exposed with remaining seconds, core shielded).
- Requirement: HUD builders only read `Game`; they must not mutate it.

### `world_map.py` — OG-WORLD-MAP-001 *(reviewed; automated execution not claimed)*
- `WORLDS` is derived from the canonical seven-entry `CAMPAIGN_WORLDS` catalogue and a same-length visual tuple; each realm retains its authored first/last stage, name, accent/shadow palette and glyph. The 21 node positions derive from the shared map rectangle and `campaign_world_index`; all seven realm rows must remain distinct and every level must map to exactly one authored realm.
- `unlocked_campaign_levels(completed, all_unlocked=False)` accepts only exact built-in integer completed IDs in 1–21 and returns levels 1 through one past the highest valid completion (or only Level 1 when no valid completion exists). `all_unlocked=True` exposes all 21 levels without changing or fabricating completion records.
- `hit_test_world_map` returns the nearest node within the hit radius **including locked nodes**. The `completed` and `all_unlocked` arguments remain accepted for call compatibility but do not filter hit results: the presentation caller needs the locked node ID to show locked-stage feedback. The caller must separately check membership in `unlocked_campaign_levels` before selecting/opening a briefing. This preserves the intentional distinction between hit feedback and authorization. The nearest node wins when hit circles overlap.
- Drawn node radius is `max(13, min(ATLAS_MAX_NODE_RADIUS, round(min(size) * 0.024)))`. Hit radius is independently `max(18, min(27, round(min(size) * 0.031)) + 9` pixels. `node_metrics` is the single source for draw and hit geometry; do not reintroduce duplicated formulas in presentation.
- `draw_world_map` caches static atlas pixels using the full visual-state key: size/format/masks/flags, high contrast, normal/easy/hard/explorer completion sets, large-text setting, Orcalord unlock and all-level cheat. Selection marker and footer are drawn after the cached layer and are not part of the static cache. Repeated identical draws are pixel-stable; selection changes must update the overlay without rebuilding the static map.
- Node status priority is Hard clear, Easy clear, Explorer clear, other clear, ready/unlocked, locked. Status is expressed with labels and shape/contrast cues as well as colour. Guardian seals separately distinguish locked, awakened and fallen states. The Orcalord access banner is independent of ordinary level completion.
- The map supports zero-sized surfaces by returning without drawing; common 640×480, 960×540 and 1280×720 sizes; high-contrast palette and large-text scaling; accessible minimum font sizes; and a stable static chart with no animated motion. Footer text falls back to the smaller font when it would exceed the available width.
- Presentation is the authority for interaction policy: keyboard navigation cycles only unlocked levels; pointer hits on locked levels produce feedback but cannot select/open them; cheat unlock changes available levels and spoken narration without modifying clear totals. The renderer and narrator must use the same `all_unlocked` rule.
- Acceptance: `tests/test_world_map.py` covers progression, locked-node feedback, all 21 positions, common-size rendering, hit-target alignment, Orcalord indicator, difficulty/Explorer completion distinctions, high contrast, nearest-node selection, drawn/hit radii, cache pixel stability, font minimums and canonical catalogue identity. `tests/test_presentation.py` covers pointer/keyboard selection, locked-marker rejection, cheat narration, atlas navigation and realm/guardian narration.
- Source review boundary: all 388 lines of `world_map.py` and all assertions in `tests/test_world_map.py` inspected; presentation call-site gating and narration links checked. No pytest, compile, native/browser visual acceptance or manual accessibility session was executed.
### `level_introductions.py` — OG-INTRO-001
- One `(title, realm, story)` tuple per campaign level, in level order 1–21; bonus stages have none. `Presentation.request_campaign_level` indexes it by `level − 1`, so the tuple must keep exactly 21 entries. The module docstring now points to the retained `javascript-final` reference (commit `1306e2fe8e`), not a deleted source path.

### `sonar_radar.py` — OG-SONAR-001
- `direction_label` returns one of eight bearings (`right, down-right, below, down-left, left, up-left, above, up-right`) from the screen-space angle, or `nearby` for a zero vector; `distance_label` is `close` ≤ 240, `mid-range` ≤ 520, otherwise `far`; `sonar_caption` composes `Echo: <direction>, <distance> — <label>` with whitespace collapsed and `unknown return` for an empty label. `edge_indicator_position` returns `None` for on-screen targets, otherwise the point where the ray from the viewport centre meets the playable rectangle (margin 22, top reserve 116, bottom reserve 42). Captions must stay in sync with `Game._try_sonar`, which uses them.

### `campaign_state_machines.py` — OG-DEVICE-STATE-001
- `DeviceStateMachines` turns plain data into two device behaviours so levels do not need branches: **ordered** (`steps` of `{device_id|id, state, requires, hint, blocked_hint, effects}`; progress is derived from the current device states, so existing checkpoints stay sufficient; a wrong device returns the wrong-order hint and, with `reset_on_wrong`, resets all steps to `reset_state` and applies `recovery_effects`; `requires` is checked at step 0 and per step) and **cycle** (`device_id`, `states`, `target_state`, `requires`, `effects`; each interaction advances to the next value, wrapping, and an unknown current value restarts the cycle, see gap). `interact` returns `(handled, hint)`; unmatched devices return `(False, "")`.
- Requirement checks treat a requirement without a valid string ID as unmet and any missing device state as unequal. Comparisons also preserve the authored state type, so boolean `True` does not match integer `1`; ordered-step progress, cycle lookup and target-state reporting use the same strict rule.
- **Resolved in `fix/campaign-cycle-invalid-state-reset`.** A stored cycle value that is not in the authored `states` now recovers to `states[0]` on the next interaction; that interaction no longer skips to `states[1]`. An absent state key still defaults to the first authored value before applying the normal next-state transition. Regression tests cover invalid-state recovery, the following valid transition and missing-key behavior.
- **Resolved in `fix/validate-device-state-machine-refs`.** Custom-level validation now checks legacy `device_state_machines` step devices, prerequisites, normal effects and recovery effects against the actual runtime state IDs. Light-network receiver IDs are included because `CustomLevelPuzzle` adds them to `states`. Unknown references are reported as validation errors before the level can run; regression tests cover missing targets and valid puzzle-device/receiver targets.

### `custom_puzzle.py` (partial) — OG-CUSTOM-PUZZLE-001
- Authored puzzle-state comparisons must match both value and type, because Python treats `True` as equal to integer `1` while the browser runtime uses strict state equality. This applies to completion requirements, prerequisite/reveal gates, automatic device transitions, ordered-sequence progress, campaign mechanic gates, companion tasks, field activation and shade-driven interactions.
- Progress and completion are derived from the current `states` mapping; completing a device requirement must not happen through a bool/int alias. Transition timers only arm and fire when their authored `from_state` matches exactly. A sequence step only advances on an exact state match; a type mismatch follows the existing wrong-step recovery path.
- Resolved in `fix/custom-puzzle-strict-state-semantics-20261221`: a shared typed comparison is applied to the reviewed state gates and sequence/transition paths. Regression tests cover completion/progress, transition scheduling and firing, sequence recovery, and a dependency-locked interaction. Other custom-puzzle runtime behavior remains pending review.

### `puzzle.py` — OG-PUZZLE-001; OG-L01-001..OG-L04-001 *(source reviewed; automated execution not claimed)*
Shared contract for every level puzzle class (what `Game` relies on): `devices` (`PuzzleDevice` records with `id, x, y, label, requires, shootable, hidden`), `states` (device ID → bool/int; the single source of progress and of checkpoint data), `completed`, `progress` → `(solved, total)`, `nearest(player)`, `interact(player)` → hint string, `last_hint`, optional `update_currents`, `sonar`, `is_boss_vulnerable`, `activate_seedshot_bud`, `update(dt, …)` (signature varies by level; see the `Game._step` gap). All use an interaction radius of 112 px measured from the player's centre.

- **Level 1 (`LevelOnePuzzle`) — OG-L01-001.** Six required devices: `outer-bud`, `bubble-vent` (requires outer bud), `shell-organism` (requires bubble vent), `nursery-bud`, `reef-anemone`, `gate-bud`; `seedshot-bud` is optional and shootable (only after the outer bud): shooting it grows a shelf that reverts after 14 s. Four immutable, frozen `CurrentField` records switch on with their devices and apply the first matching field's flow and 1.28 surf multiplier; the school actor is the authored Level 1 school. Shared current templates must not be mutable across Game instances. Sonar after completion opens the Coral Warden weakness window for 2.2 seconds (`boss_window_seconds`, `boss_weakness_window_seconds`).
- **Level 2 (`LevelTwoPuzzle`) — OG-L02-001.** Required objectives: activate the three anemones in order (`blue`, `crosscurrent`, `hollow`), light the garden lantern, and push the pearl shell to stop 2 so it rests on the pressure plate (stops at x=2,870 / 2,970 / 3,070, y=430; shell movement is locked until the crosscurrent anemone is awake; plate is 76 × 62 at 3,070, 430). Optional systems: the five-member glowfish school follows its authored route at 145 px/s and follows a calling diver at 230 px/s for 8 s after a whistle within 900 px; it responds to ecosystem fields tagged `attractible/repellible/lureable/flee_light`, respects solid geometry, and scatters/reforms on a matching predator threat. The hidden garden plate is triggered by school-member occupancy for 0.5 s (radius 58 at the authored plate position); the duet cache needs a whistle and pulse from different divers within 0.7 s, with a solo fallback through `garden-harmony-fallback`. Per-diver call cooldowns are 0.56 s, ordinary call waves last 0.72 s and contact-response waves last 0.62 s. Level 2 timer fields are seconds-based. The optional predator/prey runtime is created only when authored level data supplies a definition; its ecosystem field IDs are unique (≤16) and source IDs must exist in `states`.
- **Level 3 (`LevelThreePuzzle`) — OG-L03-001.** Four hearts in sequence: `tide-heart`, `glow-heart`, hidden `deep-echo-shell` (needs both, revealed by sonar within 800 px), `root-heart` (needs the shell). All four are required; completing them and pinging sonar opens a 2.2-second Coral Warden weakness window (`boss_window_seconds`, `boss_weakness_window_seconds`). `required` exposes the same list for the custom-level importer.
- **Level 4 (`LevelFourPuzzle`) — OG-L04-001.** Nine required states (`SUNKEN_RUINS_REQUIRED`): magnet on (1), iron relic seated in the cradle (a movable object with its own magnetic field of radius 700, strength 220), `forecourt-mirror` at 1, `gallery-mirror` at 3, `court-mirror` at 2 and the three prisms lit. Mirrors cycle through four positions per interaction (`(n + 1) mod 4`); the forecourt mirror is locked until the relic is in the cradle; the five authored light sources, four mirrors and four receivers are passed to the shared bounded tracer each update, with a dynamic sentinel-shield occluder and a two-bounce limit. Receiver state is derived from the beam graph and never latched; the statue-eye beam is harmful.

**Gaps verified in this pass.**
- **Resolved in `refactor/level-four-shared-light-network-20261221`.** Level 4 now expresses its five sources, four mirrors, four receivers, bounce limit and moving shield occluder as inputs to `light_beams.trace_light_network`. Its private ray/circle/rectangle stepping code has been removed. The existing end-to-end guardian-path, mirror-redirection, receiver, sentinel-sensor and harmful-beam tests remain the behaviour guard; a new integration test verifies the shared graph and dynamic shield obstacle.
- **Resolved in `fix/level-four-magnet-polarity-cycle-20261221`.** The forecourt coil now follows the retained JavaScript source at commit `1306e2fe8e`: each interaction cycles `0 → 1 → 2 → 0` (off, attract, repel, off). This allows the relic to be attracted into the cradle, repelled away from a bad position, or left unaffected while the coil is off. Regression tests cover the three-state cycle and each field effect.
- **Resolved in `fix/normalize-puzzle-timers-seconds-20261221`.** Level 1 and Level 3 expose `boss_window_seconds` and `boss_weakness_window_seconds`; Level 2 stores elapsed time, call cooldowns, duet timestamps and call-wave lifetimes in explicitly named seconds fields. The Level 2 renderer converts seconds to its existing pixel-per-second animation rate. Tests cover the 2.2-second boss windows, 0.56-second per-diver cooldown, 0.72-second call wave and 0.7-second co-op harmony window.
- **Resolved in `fix/level-two-authored-school-geometry-20261221`.** Level 2's optional interaction points now share an authored device table with the main puzzle devices. The school and renderer resolve the optional creature-plate detour, occupancy centre and drawn plate position from that table, rather than duplicating their coordinates inside `update` or rendering. The school bounds are a named authored bounds tuple passed to the member runtime and used by its edge clamps; the member inset is separately named. Regression coverage moves the authored lantern and plate points and verifies the school still routes to and activates the moved plate.
- **Reviewed and intentionally optional (no campaign gap):** Level 2's predator/prey runtime is constructed only when an authored `predator_prey` definition is supplied. `_create_predator_prey_runtime` validates species, relationships, roster, bounds, recovery targets and puzzle tags; `_step_predator_prey` advances deterministic hunt ownership, field-influenced pursuit/evasion, capture outcomes, school scatter and prey recovery. Snapshot/restore validates the exact versioned schema (version must be exact integer 1; top-level and assignment keys are exact), complete roster, assignments, hunt states and bounded event ledger before mutation. Unknown fields require a schema-version change. The hunt ledger and school-scatter ledger each retain the newest 512 processed event IDs, matching their snapshot validators. Regression tests fill both ledgers to capacity, trigger a live scatter capture, and verify that the resulting snapshots restore successfully. The campaign Level 2 builder intentionally supplies no predator/prey roster, preserving the original glowfish route; the F-06 handoff explicitly says not to invent campaign predator/prey content. Custom/other authored profiles remain opt-in. Existing focused tests cover LevelTwoPuzzle field-gate integration, hunt outcome/lifecycle behavior and snapshot integrity. Do not add a campaign roster without an authored habitat, recovery design and acceptance fixture.

### `ecosystem_fields.py` — OG-FIELD-001
- Headless acceleration evaluator: it never moves actors, collides or mutates puzzle state and does not import Pygame. `FieldSpec` is validated on construction (non-empty ID, type ∈ `attract/repel/flee_light/lure`, finite centre and radius, falloff ∈ `linear/smoothstep/constant`, occlusion ∈ `none/solid_geometry`, known response tags, unique targets); `FieldSpec.from_mapping` turns authored data into it and maps `when: {deviceId, value}` (the one camel-case key in an otherwise snake_case schema; keep it for file compatibility).
- Eligibility: field enabled, target not `field_immune`, at least one shared tag, the field's own required tag present (`attract→attractible`, `repel→repellible`, `flee_light→flee_light`, `lure→lureable`), the `source_id`/`when` condition equal in **value and type** (a `1` does not match `True`), a `lure` only for targets with `lure_active`, and for `flee_light` with `solid_geometry` occlusion no occluder between the source and the target.
- Magnitude: `strength × falloff(1 − d/r)` with `linear`, `smoothstep` (`u²(3 − 2u)`) or `constant`, capped by the field's `max_acceleration`; targets at the centre or beyond the radius are unaffected; attract and lure point at the centre, repel and flee_light away. Fields are summed in sorted ID order per target (sorted by ID) and the total is capped at 900 (parameter). Results are independent of input order.
- Validation is strict and eager: unique field and target IDs, finite positions, known tags, boolean-or-finite source states, source states whose type matches the authored expectation, and well-formed occluders; otherwise `ValueError`.
- **Resolved in `fix/reject-unsupported-ecosystem-occlusion-latest`.** `FieldSpec` now rejects `occlusion="solid_geometry"` for `attract`, `repel` and `lure` at construction; only `flee_light` supports that mode. This prevents a valid-looking configuration from silently ignoring occlusion. Regression coverage checks each rejected field type, and the ecosystem authoring guide records the same restriction.

### `light_beams.py` — OG-LIGHT-001
- `trace_light_network(network, states, obstacles)` returns `{"segments": [...], "receivers": [...]}` and returns empty lists for a non-mapping network. Declarative `effects` (target `source`/`mirror`/`receiver`, actions `enable`/`disable`, `set_normal`/`clear_normal` for mirrors) are applied to a copy of the graph when their `when` requirements match the device states, so definitions are never mutated. Prisms need 2–4 outputs, a string ID, finite position and positive radius, and each output needs a finite angle and a non-empty colour.
- Mirrors are selected by the device state index into their authored `normals`; invalid entries are skipped, not raised.
- Source prerequisites, declarative effect `when` clauses and receiver prerequisites compare puzzle-state values **and types** (so `True` does not match integer `1`), matching the browser runtime's strict state conditions.
- Ray tracing uses a bounded FIFO of pending rays, chooses the nearest obstacle/mirror/prism/receiver, stops at opaque geometry, reflects from a mirror's selected normal and splits at prisms into bounded colour/intensity branches. A just-hit mirror or prism is skipped on its immediate next segment to avoid self-intersection. Receiver activation requires matching device prerequisites and wavelength. `maxSegments` is bounded to 1–128 and `maxBounces` to 0–32; malformed sources, mirrors, prisms and receivers are ignored. Tests cover prism splitting, malformed prisms, wavelength matching, opaque/non-blocking geometry, segment limits, mirror reflection and bounce limits.


## Merged runtime and validation follow-ups (2026-12-21)

The following requirements capture the merged follow-up fixes in PRs #548–#556 and #558–#560. PR #557 was closed without merging; its moving-platform change was carried by replacement PR #558.

### Typed custom puzzle state gates
- Device-state requirements compare both value and type. In particular, Python's `True` must not satisfy an authored integer requirement of `1`.
- Custom water-volume activation and hold conditions accept only authored boolean or integer expected values and use the same strict typed comparison at runtime.
- Pressure emitters accept an optional `device_value` (default `True`), validate it as boolean or integer, and fire only when the linked puzzle state matches in both value and type.
- Optical receiver IDs are valid state sources for pressure gates; receiver states are first-class light-network runtime states and need not be duplicated as interactive puzzle devices.
- Custom movable-object locks and ecosystem-field activation use strict typed state matching for every prerequisite.

### Input lifecycle and co-op interactions
- Opening gameplay options releases both Player 1 and Player 2 held inputs, clears active touch bindings and clears the mouse-held gameplay key. Returning to gameplay must not inherit a held action from before the options screen.
- A keydown event is routed to gameplay only when the event began and ended in the already-active playing mode. A menu key that starts a game must not also trigger the new game's action on the same event.
- A successful partner rune-anchor interaction updates `partner_interact_was_held`, independently of Player 1's interaction edge state. This preserves correct press/release semantics for co-op anchor ownership.

### Checkpoint and encounter recovery
- Custom puzzle runtime reset clears Level 17 smoker phase elapsed/active state, pressure warning/cooldown/pulse state, thermal exposure and warning ledgers, and warning text.
- Custom checkpoint recovery restores the authored custom walker encounter from its initial enemy snapshots and clears in-flight enemy projectiles. Puzzle enemy counts are reset with the puzzle runtime.
- Custom checkpoint recovery restores moving platforms to authored centre positions, clears linear/angular motion, and restores each associated water surface to its authored `surface_y` (falling back to the platform's authored y coordinate).

### Campaign geometry and persistence validation
- Campaign pickup hazard clearance uses the pickup's actual vertical collision band. A hazard outside that band does not force horizontal relocation; hazards intersecting the pickup band remain clearance constraints. Pickup-specific vertical offsets are supplied for checkpoints, double-shot pickups and ordinary pickups.
- Tide Trial record keys must contain a real ISO calendar date as well as the `YYYY-MM-DD:(easy|medium|hard)` shape. Impossible dates are rejected; valid leap days remain valid.
- `validate_save` remains the gate for this record validation; invalid persisted data must not be accepted as a valid save.

These entries describe implementation contracts and regression coverage. They do not claim that the tests were executed as part of the PR implementation work; test execution and desktop/browser acceptance remain separate evidence gates.


## Merged seasonal audio, pickup and renderer follow-ups (2026-12-28)

The following contracts capture merged PRs #562–#564. These notes describe code and regression coverage, not execution evidence.

### Seasonal audio — `orca_game/audio.py`
- Select the original seasonal Christmas soundtrack automatically when the local calendar date is December 24–31, inclusive.
- Keep the seasonal selection in effect when campaign or boss music selection changes; outside the date window, retain the normal soundtrack behavior.
- Cover both date boundaries and the seasonal override path with deterministic regression tests. Tests were not run as part of the implementation.

### Campaign pickup floor support — `orca_game/world.py`
- In `_nearest_floor_support()`, hazard-height checks inside the candidate-platform loop must use the current `platform` candidate. The selected `support` value is assigned only after candidate selection and must not be referenced during candidate evaluation.
- Preserve the pickup's vertical collision-band filtering so unrelated overhead hazards do not force horizontal relocation while intersecting hazards still constrain clearance.
- Existing campaign tests cover hazards outside and inside the pickup vertical band; tests were not run as part of the implementation.

### Renderer font reuse — `orca_game/renderer.py`
- Cache Pygame font instances by pixel size and reuse them for repeated HUD and boss-status drawing.
- Keep font sizes and rendered text behavior unchanged. The cache reduces repeated font-object construction; it does not by itself establish a measurable frame-time improvement.
- Tests and Windows runtime profiling were not run as part of the implementation. Broader renderer review and platform performance acceptance remain pending.


## Merged runtime, world-map and boss-art requirements (2026-12-30–2027-01-01)

The following requirements capture the merged fixes in PRs #642–#658. They describe the current implementation contract and regression coverage; they do not imply that tests or manual acceptance were executed during those changes.

### Application orchestration — `orca_game/app.py`
- `AppController` owns application event routing, custom-level transitions, import confirmation and application state transitions through `handle_event`; per-frame simulation/audio/autosave work through `update`; and scene rendering plus change-driven narration through `draw`.
- SDL initialization, window creation, event polling and final display presentation remain in the async `main()` bootstrap. `main()` must remain a thin bootstrap/event-pump/shutdown boundary and must not regain orchestration-wide `nonlocal` state.
- File-picker behavior is injectable through the controller's `file_picker` mapping so desktop/browser import and export paths can be tested without invoking native dialogs.
- Import must require explicit confirmation before replacing progress or an active run. The existing profile and resume stores must be backed up before commit; a failed multi-store commit must roll back and leave the existing stores intact.
- Preserve campaign/custom-run isolation, campaign resume timing, audio lifecycle, input-release semantics, shortcut routing and narration behavior when changing controller orchestration.
- Regression tests must exercise custom-run entry/exit, valid and failed imports, import confirmation, injected file picking, event/shortcut routing, frame delta clamping, audio dispatch and autosave progression.

### Campaign catalogue and atlas — `orca_game/campaign.py`, `world_map.py`, `presentation.py`
- `CAMPAIGN_WORLDS` is the canonical seven-world catalogue, with stable world IDs, display names and inclusive level ranges. Derive world labels, level count/ranges, atlas layout, unlock checks and final-campaign conditions from this catalogue; do not duplicate 21-level or three-level-per-world assumptions as independent literals.
- Atlas positions, node radii, hit radii and rendered dimensions must come from shared geometry metrics. Drawing and pointer hit-testing must use the same rendered surface dimensions and geometry helper.
- When hit regions overlap, select the nearest eligible node centre; break exact distance ties deterministically by level number. Locked levels must not become selectable.
- Cache static atlas layers using a key that includes every input affecting rendered output. Dynamic selection/footer notices remain outside cached layers.
- Locked-node feedback is atlas-scoped, keyboard and pointer behavior must agree, and narration must describe the selected level and access state without fabricating campaign clears when cheat access is enabled.
- Preserve high-contrast and large-text behavior; reduced-motion mode remains static. Add tests for nearest-node selection, multiple logical/render sizes, cache invalidation/steady-state behavior, accessibility modes, locked-level feedback and canonical-catalogue derivation.
- The CI workflow runs the cached-atlas benchmark with `python -m tools.benchmark_world_map`; headless invocation uses SDL dummy video/audio drivers. A benchmark result is performance evidence only and does not replace functional or visual acceptance.

### Level 13 breath and puzzle lifecycle
- The five authored Level 13 breathing-hole rectangles remain part of the level's stable geometry and must be preserved through refactors.
- Breath capacity, drain/refill rates, warning threshold, grace interval and damage cadence remain explicit requirements; the air lifecycle is owned by the shared `BreathSystem`, not duplicated as a second puzzle-local breath implementation.
- Level 13 puzzle state remains responsible for optical-device state and receiver dependencies. Its reset/reconstruction must not create duplicate predator/prey actors or duplicate breath state.
- Regression tests must cover breathing-hole geometry, drain/refill, grace-before-damage, recovery and the shared production breath update path.

### Boss sprite atlases — `orca_game/boss_sprites.py`
- The seven campaign and seven Echo guardians must be rasterized and visibly drawable through their runtime paths. Keep each boss's authored state-to-row mapping, facing behavior, animation columns and atlas dimensions aligned with the actual asset.
- Coral Warden Ascendant and Ruin Colossus Echo use six-column by six-row PNG atlases. Slice with proportional cell boundaries so non-divisible widths retain every source pixel (341/342-pixel columns); do not assume every PNG uses the default four-column grid.
- Preserve source-frame aspect ratio in both editor previews and in-game drawing. Fit within the existing maximum square size, centre the resulting rectangle on the boss centre, and include both scaled width and height in the cache key.
- Atlas discovery order is: canonical `sheet.png`; otherwise the only PNG candidate if exactly one exists; otherwise fail with an actionable ambiguity error when multiple noncanonical PNG candidates exist; otherwise fall back to `sheet.svg`. Never silently choose an arbitrary PNG from multiple candidates. Asset authors should name the intended atlas `sheet.png` when a directory contains multiple PNGs.
- Regression tests must cover six-column slicing, independent cell boundaries, non-square preview/draw proportions, ambiguous PNG discovery and visible drawing for all seven campaign plus all seven Echo guardians at desktop and browser logical sizes.
- Automated rasterization/draw tests do not establish animation-quality or real-browser acceptance; record those separately.

### Test-report and baseline maintenance
- Test fixtures must match the authored runtime defaults and ownership model. In particular, do not instantiate a second default predator/prey population when the campaign world already owns the Level 2 runtime.
- The default co-op partner remains the authored raccoon character; test expectations must follow the runtime contract rather than a transient local change.
- Custom editor layer enumeration must include each collection item once, keyed by its collection name and source index.
- Pressure warning timers must settle at exact zero before scheduling their pending burst, avoiding tiny positive/negative floating-point residue at the transition.


## Full two-week merged-fix requirements audit (2026-12-18–2027-01-01)

This section supplements the module-specific contracts above and records the broader merged work reviewed across PRs #455–#659. It is an implementation/requirements reconciliation, not a claim that every historical test or manual acceptance gate has passed.

### Live-save import and persistence
- Echo 3 `void-tide` and Echo 6 `deep-pressure-pulse` snapshots preserve validated phase identity, finite phase cursor, authored period, active/rest window and offset across import and resume. Reject out-of-range or mismatched phase data before mutating live state.
- Hostile projectile snapshots retain the firing enemy/guardian identity. Validate that identity against the active roster and route imported projectiles to the matching runtime. Legacy snapshots without owner IDs remain readable only through conservative fallback; reject unknown owners and do not guess when attribution is ambiguous.
- Level 2 predator/prey resume state is accepted only when its roster, actor references, hunt ownership, relationship IDs, hunt-state keys and event ledger validate against a fresh authored runtime. Do not synthesize a default ecosystem runtime for campaign snapshots when Level 2 has no authored profile; reject injected checkpoints before restore.
- Portable imports must be rejected during custom runs before parsing or replacement-game construction. Back up profile and resume stores before a confirmed import; commit transactionally and roll back both stores on failure. Desktop exports use a same-directory temporary file, flush and atomic replace.
- Save migrations preserve older supported schemas, validate newly introduced IDs/fields, and do not fabricate progression. Explorer clears, Boss Mode defeated IDs and remapped Shade controls must round-trip without conflating campaign completion or resume state.

### Campaign, difficulty and standalone encounters
- The canonical campaign is seven regular worlds and 21 levels, with stable IDs and three-level world groupings sourced from the campaign catalogue. World 8 remains the bonus/Echo/Convergence grouping, not an eighth regular world.
- Explorer is a peaceful campaign difficulty: regular enemy attacks and guardian attacks are suppressed, player damage/fall penalties are disabled, while puzzle and weak-point progression remain playable. Persist and validate the mode.
- World-map completion presentation distinguishes Easy, Hard and Explorer clears while retaining the combined completion set used for unlocks.
- Boss Mode launches any registered standard or alternate campaign guardian, plus Primordial Convergence, directly in its arena. Boss Mode clears are independent of campaign completion, badge progression and campaign resume. Persist defeated boss/variant IDs and validate them against the selector roster.
- Campaign boss arenas start when either co-op diver enters the boundary. The default Player 2 character is the raccoon; do not let a temporary test fixture redefine the runtime default.

### Simulation, custom levels and co-op
- Custom puzzle device conditions compare both type and value: boolean `True` is not integer `1`. Apply this consistently to movable-object locks, water-volume gates/hold conditions, pressure emitters and optical receiver references.
- Pressure emitter runtime state is keyed by emitter identity, not only shared controller identity. Queue rising-edge bursts while cooling down; cancel queued work when the controller becomes inactive. Bound warning timers at zero.
- Tide Trials are mode-isolated from campaign systems even when they reuse a campaign realm number. Do not construct campaign pressure, Shade, floe, platform or entity-current systems based on realm number alone; dispatch by exact puzzle type or explicit capability.
- Puzzle update contracts and campaign objective/completion messaging use explicit registries/capabilities. Unknown puzzle runtime types fail clearly rather than silently inheriting a generic update fallback.
- Keep simulation order stable when extracting helpers. Game initialization, player movement, boss, puzzle, custom environment, pressure/enemy and environment-transition validation/commit phases must preserve their prior order and validate candidates before mutating live state.
- Co-op input release clears both divers and touch/mouse-held actions when opening options. Menu-origin key events must not leak into newly started gameplay. Partner anchor interaction edges are tracked independently. Both divers receive shared sonar feedback, including positional returns, edge markers and accessible captions.
- Player calls emit their global audio feedback in all modes; puzzle listeners opt in through an explicit capability. Seedshot hits dispatch to the matching shootable puzzle device ID. Active gameplay messages must not be overwritten by recurring exit hints.
- Transient audio and journal event queues remain bounded (256 and 128 respectively) and evict oldest entries when consumers lag.

### World, pickups, hazards and editor
- Campaign levels are dispatched through an explicit 1–21 builder registry. Invalid IDs and malformed authored records raise clear errors. Campaign validation covers stable IDs, finite geometry, bounds, spawn indices, collectible kinds and power-up consistency.
- Campaign floor identity comes from explicit authored platform IDs, not size heuristics. `campaign_floors()` accepts both campaign records and platform tuples where geometry transformations require either form.
- Pickup placement checks hazards that overlap the pickup's vertical collision band and uses hazard-aware floor support; pearls retain their authored placement behavior. Preserve the deliberate Level 6 8,200 px arena divergence from the archived 4,800 px base layout.
- Native editor placement supports tide pools with a single click, unique pool IDs, exact unsnapped drag deltas, and Tab/Shift+Tab traversal including fixed start/exit anchors and native profile objects. Browser editor mode uses a cooperative async frame loop and a dedicated `?editor=1` route; desktop and browser entry points remain distinct.
- Tide-memory pools use bounded animated waterlines, paired sluice/bell controls, validated geometry/references, buoyancy and drag, and editor selection/resize/save-load support.
- Level 5 magnetic/pressure assistance and Level 6 sanctuary route/weak-point affordances retain their authored puzzle intent and have dedicated regression expectations.

### Presentation, audio and assets
- The score HUD exposes progress to the next life using the shared 10,000-point threshold without changing score awards; the semantic label includes remaining points and progress resets at a life milestone.
- Deep Sea Trench Levels 7–9 use authored darkness/lantern profiles, bounded light counts, player-light reservations and platform occlusion. The seasonal original soundtrack is selected for local-calendar dates December 24–31 inclusive and overrides campaign/boss music selection only within that window.
- Renderer font instances are cached by pixel size; do not claim a performance improvement until representative platform profiling measures it.
- Boss atlas loading is asset-specific: preserve actual grid metadata, proportional crop boundaries, source-frame aspect ratio and deterministic PNG selection. Canonical `sheet.png` wins; one descriptive PNG is acceptable; multiple noncanonical PNGs are an error; SVG is the fallback only when no PNG exists.
- Seven standard and seven alternate guardians are selectable/renderable in Boss Mode; Echo/alternate sprite identity remains distinct from the base combat-mechanics identity.

### Acceptance and evidence
- Keep automated pytest/compile checks, Pygbag package builds, real browser interaction, desktop play, visual parity, co-op and assistive-technology checks as separate evidence gates.
- Historical uploaded test reports are not current green baselines. Test expectations must follow authored defaults and ownership: no duplicate default Level 2 ecosystem, raccoon Player 2 default, Level 13 breath owned by shared `BreathSystem`, and editor layers enumerated once.
- Every future requirements update must record the exact merged PR range, modules/contracts touched, tests actually executed, and any pending manual/performance acceptance. Never infer test success from a merged PR.


## File-level traceability index

The per-file implementation contract inventory is maintained in [`FILE_REQUIREMENTS_AUDIT.md`](FILE_REQUIREMENTS_AUDIT.md). Use it to trace each Python runtime/entry-point/tool file to its minimum behavioral requirement and focused verification target. It inventories all 100 Python implementation/entry-point/tool/review files, all 101 Python test modules, and all 97 non-Python tracked artifacts. Inventory coverage does not imply line-by-line assertion review, binary asset validation or runtime acceptance.


### Boss atlas rasterization and generated PNG safety
- `tools/integrate_boss_sprite.py` is a legacy Coral Warden installer for a 4×6, 2048×3072 transparent PNG; it is not the installer for the newer six-column atlases.
- `tools/render_alternative_boss_pngs.py` and its GitHub Actions workflow honor explicit per-variant atlas authority and grid metadata. The Coral Warden Ascendant (2048×3072, 6×6) and Ruin Colossus Echo (2048×1536, 6×6) descriptive custom PNGs are preserved and verified; the five other alternate variants are generated from their 2048×3072, 4×6 SVGs. A custom variant uses canonical `sheet.png` when present, otherwise requires exactly one descriptive PNG. The generator rejects ambiguous/missing custom atlases, mismatched SVG/output dimensions and missing alpha before completing.


## Feature-level contracts for source generation

The file table above assigns ownership; it is not the complete specification. The contracts below describe current shipped behavior at feature level. Unless explicitly verified in the source review ledger, treat each as **implemented-unverified**: it records a required baseline to preserve, but its source/assertion audit or execution is not complete. New behavior requires explicit approval before implementation.

### Audio — orca_game/audio.py

**OG-AUDIO-001 — Procedural soundtrack and effects** *(implemented-unverified)*  
Generate soundtrack, effects, call tones, sonar returns, acoustic signatures and victory fanfare from authored note/motif definitions; do not require external audio files for the core experience. Preserve per-track tempo, note/bass composition and Echo remix identity.

**OG-AUDIO-002 — Music selection and priority** *(implemented-unverified)*  
Select music from active game/stage identity and event state. Boss music takes precedence while a guardian encounter is active; campaign/stage motif selection and the seasonal local-calendar window remain distinct selectors. The seasonal track window is December 24–31 inclusive in the user's local date. Stage changes, boss defeat, pause and return-to-menu must restore the correct music state rather than leaving a stale override.

**OG-AUDIO-003 — Spatialized audio** *(implemented-unverified)*  
Clamp normalized pan inputs before deriving left/right channel gains. Accept the caller-supplied normalized pan for each positional event and clamp it before deriving channel gains. The audio manager does not infer world positions or camera geometry; the event producer owns that mapping. A missing pan defaults to centre (0.0). Spatial audio must not alter gameplay state.

**OG-AUDIO-004 — Audio event vocabulary** *(implemented-unverified)*  
Keep sound IDs, three Orca Voice call types, sonar intensity, acoustic signature and victory feedback as separate semantic event types. Calls support pitch and pan; sonar ping and sonar return remain distinguishable; acoustic tones preserve signature identity.

**OG-AUDIO-005 — Music motif synchronization** *(implemented-unverified)*  
Synchronize the authored motif to active puzzle/objective completion and dispatched game events. A completion cadence may play once when the objective transitions to complete; it must not retrigger every frame while completion remains true.

**OG-AUDIO-006 — Device availability and lifecycle** *(implemented-unverified)*  
Missing/uninitialized mixer, unavailable channels, disabled music/sound and browser limitations must fail safely without crashing the game loop. Pause/resume, enable/disable, stage changes and disposal must stop or resume only channels owned by the manager.

Acceptance targets: tests/test_audio.py, tests/test_app_controller.py, tests/test_presentation.py.

### Enemy runtime — orca_game/enemies.py

**OG-ENEMY-001 — Enemy identity and spawning** *(implemented-unverified)*  
Spawn only registered enemy types and preserve authored type identity, dimensions, speed, health, attack cadence and level placement. Separate grounded walkers from aerial behavior; spawn choices remain deterministic from the owning seeded runtime and difficulty.

**OG-ENEMY-002 — Target selection and movement** *(implemented-unverified)*  
Update enemies against the active player set, choosing a valid nearest target deterministically. Grounded and aerial movement obey their respective bounds, obstacle/collision rules and authored behavior; co-op targeting must not assume player one is always the target.

**OG-ENEMY-003 — Attacks and projectiles** *(implemented-unverified)*  
Enemy attacks create typed projectile/event records with stable owner/target meaning, bounded movement and collision behavior. Remove expired/dead projectiles and enemies without duplicate damage or repeated event delivery.

**OG-ENEMY-004 — Player calls and pressure interactions** *(implemented-unverified)*  
Call-pulse and pressure-burst reactions affect only enemy classes and states that author those reactions. They must not silently damage or displace boss actors or unrelated enemies.

**OG-ENEMY-005 — Damage, minions and lifecycle** *(implemented-unverified)*  
Projectile damage, enemy defeat and minion spawning preserve health/death idempotence and authored spawn limits. Reset returns the system to authored initial state without retaining projectiles, attack timers or stale events.

**OG-ENEMY-006 — Resume contract** *(implemented-unverified)*  
Serialize mutable enemy/projectile/event state needed for supported continuation. Validate container and record shapes, exact types, finite bounded numeric fields, registered enemy IDs and ownership before mutating live state. Invalid snapshots fail closed.

Acceptance targets: tests/test_enemies.py, tests/test_enemy_encounters.py, tests/test_walker_gameplay.py, tests/test_resume_data.py.

### Campaign guardians — orca_game/bosses.py

**OG-BOSS-001 — Guardian registry and identity** *(implemented-unverified)*  
Use BOSS_DEFINITIONS as the sole standard campaign guardian catalogue. Preserve stable IDs, authored arena/size/health/speed/attack parameters and phase definitions. Alternate Echo and Convergence identity remains separate from the standard campaign registry.

**OG-BOSS-002 — Encounter state and difficulty** *(implemented-unverified)*  
Spawn a fresh encounter for an explicit guardian, difficulty and arena. Preserve health scaling, movement bounds, attack timer, phase transitions, dash/telegraph state, weakness windows and defeat timing. Difficulty changes only authored fields specified by the guardian definition.

**OG-BOSS-003 — Targeting, attacks and projectiles** *(implemented-unverified)*  
Target the nearest eligible living diver using deterministic tie-breaking. Execute the guardian's declared attack pattern and create projectiles with explicit ownership, velocity, damage and lifetime. Collision and damage apply to either diver as authored; defeat stops subsequent attack emission.

**OG-BOSS-004 — Damage and events** *(implemented-unverified)*  
BossSystem.damage accepts only positive integer damage (booleans are rejected); invalid values raise ValueError. Damage against no active boss or an already defeated boss returns false. The source string is currently metadata/compatibility input, not a damage-authorization policy. Phase-two begins at half health; the lethal transition occurs once, clears dash motion, records last_defeated_id and starts the defeat animation. This method does not award campaign progression. A single lethal hit produces one defeat transition and cannot award campaign progression by itself.

**OG-BOSS-005 — Boss resume** *(implemented-unverified)*  
Snapshots preserve guardian identity, phase, health, attack/dash timers, projectiles and pattern state required for deterministic continuation. Validate against the registered guardian definition and bounds before restore; reject cross-guardian or impossible phase state.

Acceptance targets: tests/test_bosses.py, tests/test_enemy_encounters.py, tests/test_resume_data.py, tests/test_campaign_current_echo_parity.py.

### Predator/prey and schools — orca_game/predator_prey.py, predator_prey_runtime.py, school_runtime.py

**OG-ECOLOGY-001 — Authored species and relationship validation** *(implemented-unverified)*  
Build a bounded registry of unique species and explicit hunt relationships. Reject blank/duplicate IDs, unknown species, invalid numeric values, malformed rectangles and unauthorized predator/prey pairings before runtime creation.

**OG-ECOLOGY-002 — Target selection and exclusive ownership** *(implemented-unverified)*  
Select prey only when alive, active, edible, unprotected, unclaimed and reachable under authored visibility/occlusion rules. Assign exclusive hunt ownership deterministically so two predators cannot claim the same prey in one committed frame.

**OG-ECOLOGY-003 — Pure proposals and atomic frame commit** *(implemented-unverified)*  
Steering, hunt, lifecycle and capture calculations return bounded proposals/events rather than mutating the scene roster mid-calculation. The runtime validates proposals and commits a frame atomically; duplicate/processed event IDs cannot apply the same capture or recovery twice.

**OG-ECOLOGY-004 — Recovery, refuge and lifecycle** *(implemented-unverified)*  
Prey recovery uses authored recovery targets, bounded speed, obstacle avoidance and a recovery grace period. Refuge/occluder protection prevents invalid capture while active. Dead, recovering, protected and captured states remain mutually consistent.

**OG-ECOLOGY-005 — School scatter and movement** *(implemented-unverified)*  
School scatter destinations are deterministic, stable regardless of member iteration order, inside safe bounds and clear of obstacles/threat regions. Reformation is bounded and does not create duplicate members; repeated threat can scatter a reformed school again.

**OG-ECOLOGY-006 — Snapshot and restore** *(implemented-unverified)*  
Predator/prey and school snapshots preserve stable roster/member identity, state, ownership and bounded processed-event history. Validate against the fresh authored profile and restore atomically; do not manufacture a roster or ecosystem for a campaign level with no authored profile.

Acceptance targets: tests/test_predator_prey.py, tests/test_school_runtime.py, tests/test_custom_environment.py, tests/test_resume_data.py.

### Tide Trials — orca_game/tide_trials.py

**OG-TIDE-001 — Deterministic daily identity** *(implemented-unverified)*  
Derive the daily seed from a validated UTC calendar date and the defined stable hash/PRNG sequence. Same date, tier and source version recreate the same realm, template variant, puzzle, layout, solution and share code; never use local time or nondeterministic randomness for challenge identity.

**OG-TIDE-002 — Supported tiers and templates** *(implemented-unverified)*  
Generate only supported difficulty tiers and authored primitive templates. Tier-specific action-length bounds, safe arena geometry and puzzle vocabulary are explicit; unsupported tier/template input is rejected with a clear error.

**OG-TIDE-003 — Layout validation** *(implemented-unverified)*  
Validate generated device IDs, record types, bounds, required spacing, overlaps, start/exit safety and supported references before exposing a trial. Never silently publish a malformed candidate.

**OG-TIDE-004 — Bounded solver** *(implemented-unverified)*  
Search only the declared action/state space under explicit maximum-state and maximum-depth bounds. Solver exhaustion or unsupported state returns a clear failure rather than a partial solution.

**OG-TIDE-005 — Independent runtime replay** *(implemented-unverified)*  
Replay the candidate solution in a fresh TideTrialPuzzle through public runtime actions. Return a generated trial only when independent replay reaches completion and the action count satisfies its tier interval.

**OG-TIDE-006 — Share codes and runtime isolation** *(implemented-unverified)*  
Decode only well-formed share codes and reject invalid date/seed/realm/tier data. Tide Trials use their own puzzle runtime and completion record; they do not construct campaign-only systems, award campaign clears/badges or create campaign resume state.

Acceptance targets: tests/test_tide_trials.py, tests/test_puzzle_data_parity.py, tests/test_wp7_engine_hardening.py.

### Game orchestration — orca_game/game.py

**OG-GAME-001 — Mode-specific initialization** *(implemented-unverified)*  
Initialize campaign, custom-level, Tide Trial, standard Boss Mode, Echo and Convergence from explicit mode identity/capabilities. Do not infer a mode from a coincident level number. Only instantiate systems required by the active mode and authored level.

**OG-GAME-002 — Deterministic simulation order** *(implemented-unverified)*  
Use the fixed 1/60-second simulation step and preserve declared phase order: custom/authored environment and puzzles, currents/fields, player movement and collision, enemy/boss/projectile combat, collectibles/checkpoints and exit/completion. Frame update may not duplicate or reorder a phase when dt is subdivided.

**OG-GAME-003 — Atomic environment transitions** *(implemented-unverified)*  
Validate candidate breath pockets, pressure domes/fields, waterlines, geometry and typed device gates completely before mutating live environment state. A rejected transition leaves the previous environment unchanged.

**OG-GAME-004 — Explicit puzzle adapters** *(implemented-unverified)*  
Dispatch puzzle updates through declared puzzle type/capability adapters. Preserve actor-specific key-down edges, strict typed state equality (True is not integer 1), deterministic reset and per-level geometry synchronization. Unknown puzzle types fail clearly rather than receiving a guessed adapter.

**OG-GAME-005 — Player actions and feedback** *(implemented-unverified)*  
Interact, sonar, seedshot, Orca Voice calls, journal scan and partner actions operate on the correct actor and edge. Co-op must retain separate controls, target selection and feedback for both divers; one actor's event cannot be replayed as the other's.

**OG-GAME-006 — Scoring, damage and recovery** *(implemented-unverified)*  
Award score, lives, pickups, power-ups and campaign progress only from their owning gameplay event. Damage, invulnerability, checkpoint/last-life recovery, respawn placement and void-fall handling are bounded and idempotent. Custom, Tide Trial and standalone boss modes do not leak campaign progress or resume writes.

**OG-GAME-007 — Custom environment ownership** *(implemented-unverified)*  
Custom water volumes, pressure fields, currents, gravity/kelp fields, movable objects/platforms, light networks, school and predator/prey runtimes update through their owning adapter and serialize only declared persistent state. Rendering consumes derived state but does not mutate simulation.

Acceptance targets: tests/test_gameplay.py, tests/test_coop.py, tests/test_wp7_engine_hardening.py, tests/test_custom_environment.py, tests/test_puzzle.py, tests/test_resume_data.py.

### Presentation and rendering — orca_game/presentation.py, renderer.py, hud.py

**OG-UI-001 — Presentation state machine** *(implemented-unverified)*  
Own title, character/difficulty selection, campaign/world selection, custom-level catalogue/briefing, journal, badges, options, pause, recovery and completion flows. Each action transitions to a defined mode and either preserves or clears active game state according to the save/resume contract.

**OG-UI-002 — Explicit game starts** *(implemented-unverified)*  
Starting a campaign level, custom level, Tide Trial, standard boss, Echo stage or Convergence passes the corresponding explicit identity and initialization data. Standalone modes never create campaign progression as a side effect.

**OG-UI-003 — Input and touch parity** *(implemented-unverified)*  
Route keyboard, mouse and touch actions through the same semantic controls. Touch hit regions are mapped through logical display scaling; per-player touch holds release on pointer-up, cancellation, focus loss and menu transitions. No stale key/hold may leak from one mode into another.

**OG-UI-004 — Accessibility and narration** *(implemented-unverified)*  
Provide semantic narration/labels for current menus, choices, progression, journal, locked states and completion. Narration is state-change driven, concise and non-blocking; disabling narration is respected by every presentation path.

**OG-UI-005 — Title and screen navigation** *(implemented-unverified)*  
The title screen exposes exactly the actions in TITLE_ITEMS; Resume appears only when resume_available is true. Play opens the expedition atlas; Boss Mode opens the standalone boss selector; Custom Levels preserves the originating title/atlas route; Journal, Badge Collection, Character, Options and Tide Trials enter their own screens; Resume delegates to the application resume action. A campaign atlas click selects an unlocked level but does not immediately launch it: Enter/Space opens its authored briefing, and Enter from briefing starts the stage. Locked levels cannot be selected and produce a locked-state message. Options, Journal and Custom Levels return to the screen that opened them, with invalid return-mode values normalized to title. Pointer, keyboard and narration selection must agree.

**OG-UI-006 — Campaign badges and bonus unlock state** *(implemented-unverified)*  
A campaign badge is a profile-wide stable campaign-level ID in 1–21 and is earned only from the gameplay badge event/collectible. The Badge Collection shows earned vs 21 total. Echo bonus realms are unlocked only when every regular campaign badge ID is present; campaign completion alone, a best time or a boss defeat does not substitute for missing badges. Echo stages 1–7 are selected by index. The Convergence entry is unavailable until all seven Echo stages have been cleared, except when the explicit GTA6 cheat flag is active. The status/announcement displays the actual number earned/cleared and never fabricates campaign clear records.

**OG-UI-007 — Campaign records and Orcalord achievement** *(implemented-unverified)*  
Observe a completed standard campaign run once when the presentation leaves playing mode: record the level in completed_levels and the matching difficulty set (easy, hard or explorer), increment per-level completion count, retain maximum score and minimum valid elapsed time. Hard clears are a separate set from ordinary completion. Orcalord unlocks when and only when all 21 campaign levels appear in hard_completed_levels; its one-time notice is persisted/cleared as presentation feedback, not a campaign badge. Boss Mode, Echo, Convergence, custom levels and Tide Trials do not add regular campaign clears or Orcalord hard-clear evidence. The Badge Collection is distinct from completion records. Profile restore accepts legacy difficulty fields through the save migration contract; Presentation consumes already validated/migrated data.

**OG-UI-008 — Expedition journal and discovery records** *(implemented-unverified)*  
Journal discoveries arrive as stable species IDs from gameplay journal events. Observe transfers events to the profile set and clears the transient event queue; restore sanitizes IDs through the canonical species catalogue. Journal progress is grouped by the authored realm catalogue and displays found/total, reward/mark and species/guardian field notes; unknown species never create entries or rewards. The journal remembers whether it returns to title or atlas, and starts at the selected realm/scroll state defined by its navigation flow. Spoken journal summary reports the selected realm, discovery count and unlock status.

**OG-UI-009 — Profile identity and cosmetic state** *(implemented-unverified)*  
Profile fields are independent of active-run state: profile name, title, character, profile palette, global scene palette, trail style, victory effect and accessibility options. Character is one of the four supported characters; difficulty is easy/hard/explorer. Profile name editing accepts text up to 24 characters, strips surrounding whitespace and exports "Ocean Explorer" when the name is blank/whitespace; saved restore uses the validated save schema. Profile title, profile palette, trail style and victory effect use their declared finite choice lists; no unknown cosmetic value is synthesized. The active campaign resume uses the current profile identity/cosmetic/options values rather than stale values from an old run snapshot.

**OG-UI-010 — Options, key remapping and touch calibration** *(implemented-unverified)*  
Options expose exactly: high_contrast, large_text, reduced_motion, touch_controls, sonar_hints, local_coop, music_enabled, sound_enabled, sound_radar_enabled, sonar_captions_enabled and screen_reader. Defaults are false except sonar_hints, music_enabled, sound_enabled, sound_radar_enabled and sonar_captions_enabled, which are true. Options changes persist in the profile and apply to menus/gameplay/HUD/audio/narration. Key remapping is independent for player one and player two, rejects reserved menu/development shortcuts and cross-player conflicts, and cannot commit a duplicate/incomplete map; an accepted mapping is used by new games and future play. Touch layouts are independent normalized coordinate maps for each player and the seven touch actions left/right/down/up/shoot/interact/sonar. Calibration updates only the selected player's point, persists across reload, maps through the logical display and does not permit taps in letterbox bars to trigger edge controls. With co-op disabled, only player one's touch map is active.

**OG-UI-011 — Custom-level catalogue and briefing flow** *(implemented-unverified)*  
The presentation consumes the discovered catalogue from the app layer; it does not scan disk itself. It preserves stable entry name/author/status/detail/path, clamps selection when the catalogue changes and exposes at most the visible seven-row window while supporting navigation through the full list. Only an entry explicitly marked valid can set pending_custom_level_path or start a run. Invalid/empty entries show their diagnostics and cannot replace the current game. Returning from the list goes to its remembered title/atlas origin. Custom level briefing/launch keeps custom identity and does not invoke campaign briefing/progression.

**OG-UI-012 — Tide Trials menu and records** *(implemented-unverified)*  
The Tide Trials menu exposes the supported tier list from the Tide Trial generator and starts only the selected tier via generate_tide_trial. Each victory records one clear and the best elapsed time in milliseconds under key date-or-seed plus tier; the best time is the minimum positive elapsed value, and clears is cumulative. Tide records are independent of campaign completion/badges and survive portable profile export/restore. An unavailable or invalid generated trial returns a visible failure rather than a partially initialized campaign stage.

**OG-UI-013 — Standalone Boss Mode selection and records** *(implemented-unverified)*  
The boss selector uses BOSS_MODE_ENTRIES as the canonical list of seven standard guardians, seven alternate variants and the Primordial Convergence finale, preserving each sprite ID, display name, arena level and mechanics ID. Selecting an entry starts the specified standalone encounter; the Convergence entry starts the finale identity. A completed Boss Mode run adds only its stable boss ID to defeated_bosses. It does not award campaign level completion, campaign badge, campaign best time, Orcalord evidence or campaign resume state. Selector keyboard/pointer layout must keep every entry reachable at documented view sizes.

**OG-UI-014 — Victory effects and reduced motion** *(implemented-unverified)*  
Victory effects use only the declared finite set (aurora, burst, bubbles) and are stored per profile. Reduced-motion mode suppresses or simplifies animated victory effects without changing victory records, game state or progression. The setting is respected in both menu/scene UI and completion display. Profile title/palette/trail/effect customization affects rendering only and cannot alter collision, simulation or puzzle state.

**OG-UI-015 — GTA6 profile-name unlock code** *(implemented-unverified)*  
When the profile name after trim/casefold equals exactly "gta6", set cheat_unlocked, grant all 21 campaign badge IDs and display the explicit unlock notice. Re-derive this grant when restoring a legacy profile even if its persisted cheat flag is absent. This unlocks all campaign levels, Echo stages and Convergence access but must not fabricate completed_levels, easy/hard/explorer clears, best-time records, Echo defeats or defeated-boss records. The cheat flag and profile-name condition are separate from Orcalord's 21 Hard clear achievement; do not mark Orcalord unlocked because of the cheat alone.

Acceptance targets for OG-UI-005..015: `tests/test_presentation.py`, `tests/test_presentation_parity.py`, `tests/test_campaign.py`, `tests/test_journal.py`, `tests/test_app_controls.py`, `tests/test_save_data.py`, `tests/test_custom_level_catalog.py`, `tests/test_tide_trials.py`, `tests/test_bonus.py`, `tests/test_bonus_runtime.py`, `tests/test_bosses.py`, `tests/test_coop.py`, and `tests/test_editor_accessibility.py`. These are acceptance targets; their existence does not imply they ran or that every individual assertion has been reviewed.

**OG-RENDER-001 — Pure world rendering** *(implemented-unverified)*  
Render world geometry, actors, puzzle devices, environment, projectiles, effects, HUD and completion from current game state at logical resolution. Drawing must not advance timers, mutate puzzle state, consume RNG or alter save data.

**OG-RENDER-002 — Render layer and visual-state contract** *(implemented-unverified)*  
Preserve layer order and camera-space conversion for backgrounds, terrain, water/surface, environment overlays, devices/light, objects, actors/projectiles, effects and HUD. Render authored palette/contrast, sonar markers, boss/status feedback and both divers without changing world coordinates.

**OG-RENDER-003 — Bounded reusable resources** *(implemented-unverified)*  
Cache reusable fonts and static/rasterized assets by their complete visual key. A cached object cannot leak a prior palette/size/state; cache growth and frame work remain bounded. Rendering remains safe at documented logical/window scales.

Acceptance targets: tests/test_presentation.py, tests/test_presentation_parity.py, tests/test_app_controls.py, tests/test_hud.py, tests/test_rendering_parity.py, tests/test_world_map.py.

### Sprite pipeline — sprite_manifest.py, sprites.py, enemy_sprites.py, boss_sprites.py, svg_spritesheet.py

**OG-SPRITE-001 — Manifest state mapping** *(implemented-unverified)*  
Resolve each character/enemy/guardian animation state through explicit manifest mappings. Frame selection is deterministic for a given animation time/FPS; unknown states use only the declared fallback and facing rules.

**OG-SPRITE-002 — Atlas geometry** *(implemented-unverified)*  
Every atlas declares its own dimensions, rows, columns, frame size and row meaning. Slice proportional cell boundaries where dimensions are not evenly divisible; preserve every source pixel and source-frame aspect ratio.

**OG-SPRITE-003 — Discovery and authority** *(implemented-unverified)*  
Prefer canonical sheet.png; accept a descriptive PNG only when it is the sole PNG candidate; reject ambiguous PNG candidates; use SVG only when no PNG candidate exists. Generator tools may rasterize only variants whose SVG is explicitly authoritative.

**OG-SPRITE-004 — Loading and failure behavior** *(implemented-unverified)*  
Load lazily, cache original and scaled frames, and report missing/ambiguous/malformed assets through an actionable error. Headless loading must not require an active display; do not replace required art with unrelated imagery silently.

**OG-SPRITE-005 — Drawing and previews** *(implemented-unverified)*  
Select the correct row/column for state/time, apply facing by horizontal flip, fit within requested bounds without stretching, centre the frame and cache by complete transform key. Preview and world drawing must use the same frame identity and aspect ratio.

Acceptance targets: tests/test_character_sprite_loading.py, tests/test_enemy_sprite_loading.py, tests/test_boss_sprite_loading.py, tests/test_sprites.py, tests/test_enemy_sprites.py, tests/test_render_alternative_boss_pngs.py.

### Custom levels — custom_level.py, custom_level_catalog.py

**OG-CUSTOM-001 — Versioned document contract** *(implemented-unverified)*  
Accept UTF-8 JSON only in the supported orca-level format/version. Enforce file-size/nesting limits and required core fields. Preserve unknown JSON-safe extension keys during normalization and round trip; reject unknown explicit sub-schema versions.

**OG-CUSTOM-002 — Strict validation before use** *(implemented-unverified)*  
Validate finite bounded dimensions/coordinates/numbers, non-empty stable IDs, unique identities, known enums, actor/device references, rectangle geometry and collection limits. Produce structured issues with object/field context; malformed levels never reach runtime conversion.

**OG-CUSTOM-003 — Mechanic-specific validation** *(implemented-unverified)*  
Validate puzzle devices/state machines/sequences, movable objects/fields, currents, ecosystem fields, echo surfaces, gravity, kelp, moving platforms, predator/prey, light networks, breath/surface/pressure profiles and authored campaign mechanics with each section's exact field types, allowed ranges and reference graph. Reject dangling/cyclic/ambiguous references where the subsystem forbids them.

**OG-CUSTOM-004 — Campaign provenance** *(implemented-unverified)*  
When a custom document derives from a campaign level, preserve its level identity and stable provenance/fingerprint. A custom document's puzzle/device inventory is declarative JSON; conversion must not execute arbitrary Python or trust an altered provenance fingerprint.

**OG-CUSTOM-005 — Campaign conversion** *(implemented-unverified)*  
Convert valid documents to campaign runtime records without mutating input data or shared authored templates. Preserve IDs, geometry, platform/hazard relationships, objectives, mechanic profiles, unknown extension data where round-trip applies and intentional custom-mode identity (world/level number zero).

**OG-CUSTOM-006 — Reverse conversion and round trip** *(implemented-unverified)*  
Convert campaign levels to editable custom documents deterministically. Preserve the supported authored mechanic inventory and provenance shape; validate the result before save or editor use.

**OG-CUSTOM-007 — File IO and error behavior** *(implemented-unverified)*  
Loading reports readable errors for malformed JSON, unsupported versions and I/O failure. Saving writes a complete validated document through the declared safe replacement path; failure must not leave a truncated target or silently discard user work.

**OG-CUSTOM-008 — Custom-level catalogue** *(implemented-unverified)*  
Scan only supported level files in the configured directory, validate each entry independently, sort deterministically and expose stable path/name/metadata. Invalid files are skipped with surfaced diagnostics; unrelated files and resume companions are not treated as levels.

Acceptance targets: tests/test_custom_level.py, tests/test_level_document_io.py, tests/test_custom_level_catalog.py, tests/test_import_all_levels_playable.py, tests/test_custom_puzzle_state_semantics.py.

### Campaign catalogue and objective copy

**OG-CAMPAIGN-001 — Canonical campaign identity** *(implemented-unverified)*  
CAMPAIGN_WORLDS is the sole catalogue for regular campaign world identity and inclusive level ranges: Coral Coast 1–3, Sunken Ruins 4–6, Deep Sea Trench 7–9, Kelp Forest 10–12, Arctic Ice Shelf 13–15, Hadal Depths 16–18 and Nordic Realms 19–21. The regular campaign is exactly seven worlds and 21 levels, with three levels per world. campaign_world_index accepts only an exact Python int (bool is rejected), returns the zero-based catalogue index for a level in the inclusive ranges, and raises ValueError for unsupported types or numbers. World/level labels and map positions derive from this catalogue; bonus world 8 is not a regular campaign world.

**OG-OBJECTIVE-001 — Initial campaign briefing** *(implemented-unverified)*  
initial_campaign_objective dispatches by the exact registered puzzle runtime class to the authored start briefing for Levels 1–21. It must not infer the briefing from an integer level number, subclass name or neighboring level. An unregistered puzzle type raises TypeError; custom levels use their own authored objective title/description rather than this campaign briefing registry. Updating a level's mechanic/device sequence requires synchronizing its objective copy in the same design change.

**OG-OBJECTIVE-002 — Campaign completion guidance** *(implemented-unverified)*  
campaign_completion_message selects an exact-class completion message where one is registered. Level 7 and Level 21 currently use the documented shared fallback text: “All three echo beacons are active. Swim to the exit; the memory cache is optional.” Unregistered puzzle types also receive that fallback for compatibility; callers for custom levels must use the custom objective flow and must not present campaign fallback copy as their authored custom objective. Every campaign puzzle factory must produce non-empty completion guidance. A new puzzle class should receive an explicit message if its exit/guardian objective differs from the fallback.

Acceptance targets: tests/test_campaign.py (canonical catalogue, invalid IDs, per-level objective coverage and fallback behavior), tests/test_level_introductions.py, tests/test_puzzle_data_parity.py.

### Application bootstrap and controller — orca_game/app.py

**OG-APP-001 — Platform bootstrap and lifecycle** *(implemented-unverified)*  
The asynchronous application entry point is shared by desktop and Pygbag. It initializes SDL/display, logical display scaling, input/event dispatch, presentation, game, renderer, audio, narration, profile/resume stores and the frame clock in a defined ownership order. Shutdown disposes owned audio/runtime resources and exits the browser loop cooperatively; imports and helper construction do not start a window or run the main loop.

**OG-APP-002 — Frame orchestration and timing** *(implemented-unverified)*  
AppController owns application event routing, per-frame presentation/game updates, profile/resume autosave scheduling, audio update, rendering and narration. It must not duplicate gameplay simulation phases; Game remains the simulation owner. Clamp large frame deltas at the application boundary and keep browser event processing cooperative. Event ordering must not leak a key-down from a menu transition into a newly started game or leave a player/touch hold stuck after focus/mode change.

**OG-APP-003 — Campaign/custom mode save isolation** *(implemented-unverified)*  
Campaign progress and campaign resume writes are forbidden while custom-level, Tide Trial or standalone Boss Mode is active. Custom runs use their separate source-content hash-bound resume identity and sidecar path. A completed game is not autosaved as an active resume. Progress reads may still populate presentation but must not mutate campaign stores in isolated modes. Custom resume is written only for an active incomplete custom game with a valid custom resume store.

**OG-APP-004 — Safe custom-level launch** *(implemented-unverified)*  
The --level entry path loads raw source bytes, parses and validates the custom document before constructing Game, converts the document through the declared custom-level adapter, and binds resume identity to the exact source SHA-256. A changed/replaced source file must invalidate the old resume rather than apply stale gameplay coordinates. Invalid paths/documents produce a readable launch error and do not mutate campaign state.

**OG-APP-005 — Import/export confirmation and store transaction** *(implemented-unverified)*  
AppController routes portable-save import/export to the platform file adapter. Import content is parsed/validated before commit; destructive replacement and resume clearing require the confirmation flow and are delegated to the multi-store transaction. The controller must not duplicate storage transaction logic. Browser uploads are delivered through the supported async event path; desktop file pickers remain injectable. Export does not mutate live stores.

**OG-APP-006 — Control/profile application** *(implemented-unverified)*  
Apply saved per-player control bindings only when their normalized mapping differs from the current input state. Current profile identity, title, palette, trail, victory effect and accessibility settings are applied when restoring a campaign resume; stale presentation identity in the snapshot must not override the active profile.

**OG-APP-007 — Development-only shortcuts** *(implemented-unverified)*  
Direct F1–F21 campaign level shortcuts and Ctrl+letter Echo shortcuts are available only on desktop when ORCAGAME_ENABLE_DEV_SHORTCUTS is explicitly set to a recognized true value, and never during custom runs or browser execution. Solo character-selection shortcuts 1–4 apply only to key-down events, only when no partner is active, and only when that digit is not already bound to a gameplay action. These shortcuts are development conveniences, not campaign progression rules.

Acceptance targets: tests/test_app_controller.py, tests/test_app_controls.py, tests/test_app_resume.py, tests/test_custom_level_presentation.py, tests/test_import_transaction.py, tests/test_save_transfer.py.

**OG-CUSTOM-PUZZLE-002 — Custom level objective and campaign-mechanic runtime adapter** *(implemented-unverified)*  
Construct one runtime adapter from the validated custom document's objective, device records, movable-object IDs, echo surfaces, sonar range, light network, ecosystem fields, current zones, kelp fields and optional predator/prey profile. The adapter owns the objective modes \`reach_exit\`, \`collect\`, \`defeat_all_enemies\` and \`complete_devices\`, authored required-state progress, ordered sequences with timeout/wrong-step recovery, device transitions with exact from-state and bounded timers, hidden/sonar-revealed devices, shootable targets, interaction hints, and reset to initial device state. Progress/completion are derived from authoritative device/enemy/collectible state; optional secrets, caches, companions and schools never silently become mandatory objectives.

Project the typed \`campaign_runtime\` editor schema to the stable runtime view without mutating the source objective or rewriting legacy flat fields. Preserve supported legacy v1 flat payloads; typed per-mechanic sections take precedence when present, including partially migrated records whose typed ordered-sequence data exists without the newest schema marker. Do not execute arbitrary code or trust unknown runtime kinds. Only initialize optional mechanic adapters when the validated document contains their matching profile/definition; absence of an authored predator/prey profile must not synthesize an ecosystem.

The adapter owns only explicitly adapted custom-level mechanics: campaign device state machines and sequences; root/weight/platform positions and stop indexes; derived light/receiver state and occlusion; current and kelp-field gates/growth/contact; Echo-surface reveals and bounded sonar range; school/companion/duet/diver-plate occupancy; acoustic-memory capture/playback/cache reveal; boss-station cooldown/vulnerability and typed boss defeat; per-diver frost exposure/recovery/damage cooldowns; smoker pressure/thermal phases; and optional predator/prey/school runtime snapshots. These mechanisms update in deterministic game-step order, derive occupancy/receiver gates from current live actor/object/beam state rather than sticky flags where authored, and must not mutate through rendering.

Co-op-sensitive systems use actor indexes 0 and 1 independently: call cooldown/waves and attribution, frost exposure/recovery/damage timers, plate occupancy, companion/school ownership, predator/prey pressure effects and snapshot pairing must not collapse to diver one. A feature authored as shared may derive shared progress, but actor-local effects remain local. If an interaction is blocked by a missing prerequisite, wrong actor, inactive phase, uncleared beam route, occupied gate, or invalid dependency, return its authored feedback without advancing state.

State restore is subsystem-specific and fail-closed. Typed device states must preserve bool vs int identity; timers and positions must be finite and bounded; stable IDs and owner indexes must resolve; ecosystem snapshots validate against a fresh authored runtime before mutating live state. Reset clears transient call/acoustic events, occupancy-derived states, timers, boss-station state, field/sequence progress and per-run mechanic state back to authored defaults, while preserving immutable source document data.

Acceptance targets: \`tests/test_custom_level.py\`, \`tests/test_custom_puzzle_state_semantics.py\`, \`tests/test_custom_environment.py\`, \`tests/test_resume_data.py\`, \`tests/test_level_five.py\` through \`tests/test_level_twenty_one.py\`, and \`tests/test_bonus_runtime.py\`. These tests are acceptance targets, not evidence that every branch has been reviewed or executed.

### Authored campaign level runtimes — level_five.py through level_twenty_one.py

The canonical authoring authority is docs/level-design/CAMPAIGN_STAGES.md, MECHANICS.md and PUZZLE_SYSTEMS.md; this table binds each Python adapter to that authored requirement. Each module must expose its authored devices, prerequisites, interaction range/feedback, progress/completion, update/current/environment hooks and reset/restore behavior where the owning mechanic has state. Stable IDs and authored values are not to be reconstructed from a neighboring level.

| Requirement ID | Module | Required authored feature contract | Acceptance target |
|---|---|---|---|
| OG-L05-001 | level_five.py | Flooded Archives eight-state relic/weight route; exact bool/int state identity; reservoir/west/east current gates; neutral/attract/repel polarity; continuous relic/weight physics, stops, cradle occupancy, swimmer push and magnetic assist; current-zone effects, progress/completion and solo/co-op updates. | tests/test_level_five.py, tests/test_resume_data.py |
| OG-L06-001 | level_six.py | Colossus Sanctuary eleven-state objective with exact bool/int identity; core stops and one-way cradle latches; attractor/repeller typed gates; observatory mirror/prism reflection; pressure-valve current zones; sonar only after completion with 5-second guardian window; explicit 8,200 px Pygame arena divergence. | tests/test_level_six.py, tests/test_bosses.py, tests/test_resume_data.py |
| OG-L07-001 | level_seven.py | Echo Caverns three-beacon/crystal required objective with exact bool/int state identity; optional Acoustic Memory secret never gates completion; bounded sonar recording/replay/traces/audio; per-diver pulse identity; material signatures/occlusion/attenuation; console replay/cancel timing; strict JSON-safe resume schema and atomic validation/restore. | tests/test_level_seven.py, tests/test_resume_data.py |
| OG-L08-001 | level_eight.py | Four-state baffle and vent objective with exact bool/int identity; invalid saved orientations fail closed; three authored current gates require exact typed values; preserve sonar range, authored echo-surface IDs/material signatures and first-match current behavior. | tests/test_level_eight.py |
| OG-L09-001 | level_nine.py | Three exact boolean anchors plus exact integer crystal stop; hidden current-anchor sonar reveal; continuous movable crystal and relay plate lock/latch; three authored echo-surface materials; 860 px sonar range; 1.5-second Abyss Emperor weakness window after full completion. | tests/test_level_nine.py, tests/test_resume_data.py |
| OG-L10-001 | level_ten.py | Four-state sequence with exact bool/int identity; invalid fan orientation fails closed; companion follow/wait/assist/recovery/ownership; two root anchors hold and launch along active currents; kelp growth/entanglement and fan collision gate; exact typed current zones and geometry synchronization. | tests/test_level_ten.py |
| OG-L11-001 | level_eleven.py | Spore Gardens school, companion, garden anchor and crosswind; route movement, entity-current interaction and plate occupancy remain deterministic. | tests/test_level_eleven.py |
| OG-L12-001 | level_twelve.py | Kelp Cathedral root-pillar sequence, light network and companion dependency; refresh derived optics after relevant device/object movement. | tests/test_level_twelve.py |
| OG-L13-001 | level_thirteen.py | Frozen Labyrinth optical mirror/prism/receiver puzzle; preserve authored beam network and device prerequisites. Air holes and survival state remain owned by shared BreathSystem, not duplicated in this puzzle. | tests/test_level_thirteen.py, tests/test_custom_environment.py |
| OG-L14-001 | level_fourteen.py | Drifting Ice Fields three buoyant floes; preserve transform, angle, water surface, current/push response, rider carry and collision-platform synchronization. | tests/test_level_fourteen.py, tests/test_moving_platforms.py |
| OG-L15-001 | level_fifteen.py | Aurora Vault beacons and optical route with frost exposure; boss station timing controls the Ice Leviathan weakness window. | tests/test_level_fifteen.py |
| OG-L16-001 | level_sixteen.py | Hadal Dive 1 pressure station and bounded pressure survival; preserve dynamic water surface, pressure burst/cradle geometry, player/core water response and validated resume state. | tests/test_level_sixteen.py, tests/test_environment.py |
| OG-L17-001 | level_seventeen.py | Black Smoker Fields station, pressure burst and thermal exposure; preserve blocked-action feedback, hazard cadence, per-diver effects and reset behavior. | tests/test_level_seventeen.py |
| OG-L18-001 | level_eighteen.py | Abyssal Engine light/pressure network; preserve pressure-depth system ownership, two-player pressure effects, station timing and boss vulnerability. | tests/test_level_eighteen.py, tests/test_environment.py |
| OG-L19-001 | level_nineteen.py | Rune Fjords three-rune route and optional Norn's Shade cache; enforce interaction allowlist, bounded trace/timestamps and typed state; preserve gravity/light/sonar effects. | tests/test_level_nineteen.py |
| OG-L20-001 | level_twenty.py | Roots of Yggdrasil twin weights, ordered hidden runes, polarity anchors/current valve and World Tree mirror/prism route; derive progress from authoritative device/object state. | tests/test_level_twenty.py |
| OG-L21-001 | level_twenty_one.py | Ragnarok Sanctum ordered runes, gravity field, World Root cradle, aurora receiver and prism route; preserve distinct-player harmony/solo fallback and Frost Jötunn weakness station. | tests/test_level_twenty_one.py |

For every level, a level-design change must also update the canonical authored design document and puzzle-data parity/import fixtures. A Python adapter is not permission to add an unauthored mechanic.

### Requirement completion rule for core source

The per-file source table is the baseline ownership contract. The feature IDs above are the explicit behavior contracts for previously under-specified high-change areas. If source review discovers an additional public capability, state field, fallback, user-visible effect or side effect not covered above or by an existing detailed section, add a new requirement ID before changing that behavior. If a capability is obsolete or unapproved, record it for removal rather than preserving it by accident.


## Local requirement ownership

Requirements for this package are maintained in this file. Keep numeric, authored-data and behavioral contracts adjacent to the implementation area; update this document in the same change as behavior. The repository-wide file audit is an index and must not be treated as the only source of requirements. Verification status is separate from requirement existence: do not mark a test, build, visual check or manual acceptance complete unless it was actually run.


**Shared Level 1–4 adapter contract and acceptance.**
- The module exposes the small protocol consumed by `Game`: stable device definitions, typed state map, progress/completion, nearest/interact feedback, optional currents/sonar/boss vulnerability/seedshot hooks and per-level update signature. Interaction distance is 112 px from player centre. Level-specific `update` signatures are dispatched by the explicit adapter registry in `game.py`; do not add positional/level-number branches to Game.
- `PuzzleDevice` is frozen and slotted; `CurrentField` is also frozen and slotted because Level 1 and Level 2 share module-level current templates across Game instances. Run-specific timers, reveal sets, object positions, call history and school/predator state belong to puzzle instances, not shared templates.
- Level 1: the six required devices are independent from optional seedshot bud; seedshot shelf lasts 14 seconds; currents are first-match and require their linked state; guardian window opens only after completion and lasts 2.2 seconds. Geometry sync owns only the bubble gate and optional seedshot shelf.
- Level 2: required route is blue → crosscurrent → hollow, plus lantern, shell stop 2 and shell plate. Optional glowfish school, flee lamp, resonator, creature plate/cache, duet/fallback cache and optional predator/prey profile do not contribute to required progress. Calls use exact actor indexes and seconds-based cooldown/wave/duet timers. The direct class constructor keeps its legacy optional synthetic predator/prey fixture for compatibility; campaign construction explicitly disables it, and authored custom definitions alone activate the optional runtime.
- Level 2 predator/prey snapshots are detached schema-v1 records with exact top-level keys, exact integer version 1, exact assignment keys, complete authored roster identity, bounded typed dynamic fields, valid hunt states and a deduplicated capped event ledger. Restore validates all candidate data before replacing roster/assignment/hunt/event/tick state. Boolean `True` is not version integer 1; schema extensions require a version bump.
- Level 3: all four hearts are required; the hidden shell is revealed only by sonar within 800 px after both prerequisite hearts; root heart requires the shell; sonar after completion opens the 2.2-second guardian window; glow heart gates the authored current; no seedshot activation is supported.
- Level 4: nine required typed states; three-position off/attract/repel magnet, relic and shield stop states, cradle occupancy, three four-orientation mirrors, five authored light sources, four mirrors, four receivers, two-bounce/64-segment shared tracer, dynamic shield occlusion and non-latched receiver states. Only required receiver paths count toward completion; optional sentinel sensor/deflector remain optional.
- Acceptance targets: `tests/test_puzzle.py`, `tests/test_level_two_gameplay.py`, `tests/test_level_three_puzzle.py`, `tests/test_level_four.py`, `tests/test_campaign_state_cycles.py`, `tests/test_campaign_state_machines.py`, `tests/test_puzzle_data_parity.py`, plus Level 1–4 resume cases in `tests/test_resume_data.py`. These cover route ordering, hint/interaction ranges, shell movement and plate latch, school route/field steering/plate occupancy, per-diver calls and duet, predator-prey capture/recovery/snapshot atomicity, exact snapshot schema, hidden sonar reveal, boss window, mirror/magnet/receiver/harmful-beam behavior and campaign/custom parity.
- Review boundary: all 1,632 source lines and the focused assertion blocks in the listed test modules were inspected. The large Level 2 gameplay test file was reviewed by focused sections/function assertions, not every line of every test. No pytest, compile, Pygbag, desktop/browser, visual or manual acceptance was executed.


**Level 7 Acoustic Memory contract details.**
- Required state is three exact booleans (`mouth-beacon`, `gallery-beacon`, `vault-beacon`) plus exact integer `resonant-crystal == 1`. The optional `memory-cache` is never part of completion. Boolean `True` must not satisfy the integer crystal state, and integer `1` must not satisfy a boolean beacon.
- Sonar accepts only exact player indexes 0/1; reveals ordinary hidden beacons within 760 px; inside the memory chamber records a pulse only while replay is inactive. The five authored surfaces retain their material/signature/reflectivity/attenuation profiles. A ray crossing the absorbing-wall rectangle is blocked for other targets; intersected surfaces attenuate transmission. Echo intensity below 0.08 is omitted.
- At most four recordings are retained, with at most 12 echoes each. Replay begins at the console within 120 px, emits one stored pulse per update with a 0.65 s interval, and can be cancelled without losing recordings. Playback waves last 1.25 s; live traces last at most 1.8 s. The optional cache appears for 9 s only after two distinct recording origins separated by at least 220 px collectively capture both memory-west-stone and memory-east-hollow.
- Live echo traces and playback echoes each cap at 256, playback waves at four, audio events at 64. One-shot audio events are intentionally not restored; restore clears them.
- Resume schema is exact-key JSON-safe data: recordings/playback ≤4, echoes per pulse ≤12, player indexes exact integers 0/1, chamber origins within authored bounds, exact known surface IDs/material/signature/centres, finite bounded intensity/range/timers, playback index/elapsed consistency, last-replayed time not after elapsed, unique known revealed IDs and bounded hint text. Unknown fields require a deliberate schema contract update. Validate the entire payload before mutation.
