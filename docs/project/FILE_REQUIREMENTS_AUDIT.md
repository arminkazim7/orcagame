# File-level implementation requirements audit

Date: 2027-01-01  
Base reviewed: `main`  
Scope: tracked Python runtime/entry-point/tool/review files (100 files), 101 Python test files, and non-Python tracked artifacts. This register is being expanded from a path inventory into a content-verified audit. This is a traceability inventory, not a declaration that every behavior has been independently proven correct. Each row states the minimum behavioral requirement that must govern the file. Detailed numeric/authored contracts remain in `MODULE_REQUIREMENTS.md`, `PARITY_AND_ACCEPTANCE.md`, and level design docs.

## Status legend

- **Requirement mapped**: the file's behavior is described by an existing module or cross-cutting requirement.
- **Requirement added here**: the previous requirements set did not name the file or state its responsibility precisely; this row establishes the minimum contract.
- **Verification gap**: the requirement exists, but this audit has not independently executed its associated tests or manual acceptance.

## Entry points, package and tools

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `main.py` | Select the game or editor entry point from explicit desktop arguments/browser query; keep browser detection deterministic and do not launch the editor accidentally. | Requirement added here; tests `test_editor_browser.py` / editor acceptance. |
| `conftest.py` | Configure deterministic, headless Pygame test fixtures without mutating production defaults or creating duplicate runtime actors. | Requirement added here; fixture behavior needs suite validation. |
| `orca_game/__init__.py` | Expose package identity/version only; importing the package must not initialize SDL, open windows, or start runtime services. | Requirement added here; import smoke check. |
| `orca_game/bonus/__init__.py` | Export the stable public API for Echo level builders, guardian rules and authored bonus data without runtime side effects. | Requirement added here; bonus API tests. |
| `orca_game/editor/__init__.py` | Keep editor package import lightweight and side-effect free. | Requirement added here; import smoke check. |
| `orca_game/editor/__main__.py` | Delegate module execution to the editor entry point without duplicating bootstrap behavior. | Requirement added here; desktop editor launch acceptance. |
| `tools/benchmark_world_map.py` | Measure cached world-map steady-state rendering under documented SDL dummy settings and report reproducible timing; benchmark is evidence, not a functional test. | Requirement added here; WMP-002 pending measured run. |
| `review_004_orca_game_world_map.py` | Reproducibly generate/update the world-map review findings and ledger link; dry-run must not write, and generated checklists must preserve completed items. | Requirement added here; script-specific dry-run/write behavior still needs execution verification. |
| `tools/integrate_boss_sprite.py` | Legacy Coral Warden-only installer: accept the documented 4×6, 1024×1536 atlas and install it as `assets/bosses/coral-warden/sheet.png`; reject other dimensions. It is not a generic installer for the newer 6×6 Echo atlases, which use their own asset registration/rasterization path. | Source inspected; fixed 4×6 scope confirmed. Keep the tool-specific contract separate from runtime per-boss atlas metadata. |
| `tools/render_alternative_boss_pngs.py` | Rasterize registered alternate-boss SVG atlases deterministically to expected PNG assets while preserving source grid dimensions and repeatability. | Requirement added here; workflow/tool acceptance. |
| `tools/test_report.py` | Parse test reports defensively, distinguish failures/skips/missing data and never treat stale archived reports as the current test baseline. | Requirement added here; report parser tests. |

## Application, configuration, input and presentation

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/app.py` | AppController owns event routing, update, draw, narration, autosave and transitions; SDL lifecycle stays in bootstrap; file pickers are injectable; imports are confirmed, backed up and rolled back transactionally. | Mapped in module requirements; controller/import tests. |
| `orca_game/audio.py` | Generate original music/effects without external audio assets; preserve track priority, seasonal local-date window, boss/campaign overrides, panning and mixer-absent behavior. | Mapped; audio/date/override tests. |
| `orca_game/camera.py` | Convert world/screen coordinates and follow the lead player without changing logical world geometry or introducing display-scale coupling. | Requirement added here; camera tests. |
| `orca_game/config.py` | Centralize source-compatible gameplay/display constants; values remain finite, internally consistent and independently importable. | Requirement added here; config parity checks. |
| `orca_game/controls.py` | Normalize key names and maintain independent action states; releases clear held inputs and must support both divers and non-keyboard inputs through the owning controller. | Mapped cross-cutting; controls/co-op tests. |
| `orca_game/display_scale.py` | Fit the fixed logical canvas into resizable windows, map pointer events through letterboxing and present without distortion or coordinate drift. | Requirement added here; display-scale tests. |
| `orca_game/hud.py` | Render score-to-next-life progress and contextual boss/HUD chips from shared gameplay state; preserve score thresholds and accessible semantic text. | Mapped; HUD/presentation tests. |
| `orca_game/journal.py` | Validate species identifiers, derive realm progress/rewards and select nearest undiscovered species without fabricating discoveries. | Requirement added here; journal tests. |
| `orca_game/level_introductions.py` | Provide exactly one authored briefing per campaign level, preserving one-based level identity and narrative text. | Requirement added here; introduction coverage. |
| `orca_game/narration.py` | Provide desktop and browser speech/accessibility output with safe fallback, deduplicated state-signature announcements and no repeated narration every frame. | Mapped; narration/accessibility tests. |
| `orca_game/presentation.py` | Own title/menu/profile/options/recovery/touch flows; preserve navigation, accessibility, input release, save-state boundaries and desktop/browser parity. | Mapped; presentation parity/acceptance. |
| `orca_game/sonar_radar.py` | Share bearing, distance, edge-indicator and caption calculations across both divers and keep labels stable at screen boundaries. | Requirement added here; sonar/co-op tests. |
| `orca_game/visuals.py` | Provide accessible palette presets consistently to menus and scene rendering; preserve contrast semantics when themes change. | Requirement added here; visual/accessibility tests. |

## Campaign, level and world data

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/campaign.py` | Be the canonical source for seven regular worlds, stable IDs, display labels and inclusive level ranges; derive counts/unlocks from it. | Mapped; campaign/world-map tests. |
| `orca_game/campaign_objectives.py` | Resolve initial objective and completion copy from the active authored puzzle type; unknown types must not receive misleading generic objective text. | Requirement added here; campaign objective tests. |
| `orca_game/campaign_state_machines.py` | Evaluate ordered, typed device-state requirements and effects deterministically; boolean and integer values are not interchangeable; snapshots remain derivable from device state. | Mapped cross-cutting; puzzle state tests. |
| `orca_game/world.py` | Build and validate all 21 authored campaign levels; preserve stable geometry/IDs, floor identity, pickup hazard clearance and explicitly documented Pygame divergences. | Mapped; campaign/import/playability tests. |
| `orca_game/world_map.py` | Derive seven-world atlas layout and unlocks from campaign catalogue; share draw/hit geometry, select nearest node, cache static layers correctly and announce locked state accessibly. | Mapped; world-map tests and WMP-002 benchmark. |
| `orca_game/level_five.py` | Preserve Level 5 Flooded Archives authored devices, dependencies, completion and reset behavior. | Requirement added here; `test_level_five.py`. |
| `orca_game/level_six.py` | Preserve Level 6 Colossus Sanctuary puzzle, sonar weak-point flow and the documented 8,200 px expanded arena. | Mapped divergence; `test_level_six.py`. |
| `orca_game/level_seven.py` | Preserve Level 7 Echo Caverns puzzle and optional acoustic-memory secret; optional content must not block required completion. | Requirement added here; `test_level_seven.py`. |
| `orca_game/level_eight.py` | Preserve Level 8 Vent Labyrinth authored vent currents, echo surfaces and puzzle dependencies. | Requirement added here; `test_level_eight.py`. |
| `orca_game/level_nine.py` | Preserve Level 9 Rift Below echo surfaces, sonar weakness and authored puzzle progression. | Requirement added here; `test_level_nine.py`. |
| `orca_game/level_ten.py` | Preserve Level 10 Kelp Fields, root anchors/currents, companion behavior and synchronized gate geometry. | Requirement added here; `test_level_ten.py`. |
| `orca_game/level_eleven.py` | Preserve Level 11 Spore Gardens school, companion, crosswind and garden-anchor behavior. | Requirement added here; `test_level_eleven.py`. |
| `orca_game/level_twelve.py` | Preserve Level 12 Kelp Cathedral root sequence, light path and companion dependencies. | Requirement added here; `test_level_twelve.py`. |
| `orca_game/level_thirteen.py` | Preserve five authored breathing holes, optical-device state and shared BreathSystem ownership; reset must not duplicate actors or breath state. | Mapped; `test_level_thirteen.py` and breath tests. |
| `orca_game/level_fourteen.py` | Simulate three authored buoyant floes with push/current/basin behavior; geometry helpers and collision platforms must remain synchronized. | Requirement added here; `test_level_fourteen.py`. |
| `orca_game/level_fifteen.py` | Preserve Aurora Vault beacons, optical dependencies, frost exposure and Ice Leviathan encounter lifecycle. | Requirement added here; `test_level_fifteen.py`. |
| `orca_game/level_sixteen.py` | Preserve Hadal Dive 1 pressure-station puzzle and bounded pressure-survival physics. | Requirement added here; `test_level_sixteen.py`. |
| `orca_game/level_seventeen.py` | Preserve Hadal Dive 2 Black Smoker puzzle, thermal/pressure hazards and restart reset semantics. | Requirement added here; `test_level_seventeen.py`. |
| `orca_game/level_eighteen.py` | Preserve Hadal Dive 3 Abyssal Engine puzzle, pressure survival and authored hazard lifecycle. | Requirement added here; `test_level_eighteen.py`. |
| `orca_game/level_nineteen.py` | Preserve Rune Fjords rune route, optional Norn's Shade cache, gravity, light reflection and sonar interactions. | Requirement added here; `test_level_nineteen.py`. |
| `orca_game/level_twenty.py` | Preserve Roots of Yggdrasil twin weights, hidden-rune ordering, polarity anchors, current valve and World Tree mirror path. | Requirement added here; `test_level_twenty.py`. |
| `orca_game/level_twenty_one.py` | Preserve Ragnarok Sanctum ordered runes, gravity field, World Root cradle, aurora receiver and prism route. | Requirement added here; `test_level_twenty_one.py`. |

## Runtime systems and gameplay mechanics

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/game.py` | Coordinate gameplay state and simulation phases in stable order; isolate campaign/Tide Trial/bonus modes; validate transitions before commit; dispatch puzzle updates by explicit type/capability. | Mapped; gameplay, Tide Trial and parity tests. |
| `orca_game/models.py` | Keep shared platform/player/projectile data structures minimal, serializable where required and free of SDL side effects. | Requirement added here; model/save tests. |
| `orca_game/physics.py` | Preserve buoyant swimming movement, collision and source-compatible tuning with deterministic headless behavior. | Requirement added here; physics tests. |
| `orca_game/puzzle.py` | Preserve the shared puzzle-device model and Levels 1–4 puzzle behavior, including typed device state, geometry synchronization and deterministic reset/completion semantics. | Requirement added here; puzzle and level 1–4 tests. |
| `orca_game/environment.py` | Own reusable breath, pressure, depth and lighting systems; validate finite thresholds and typed device conditions; share breath ownership with level puzzles. | Mapped; environment/Level 13 tests. |
| `orca_game/surface.py` | Provide opt-in Arctic surface/ice/breach/spyhop behavior without changing levels that do not declare the capability. | Requirement added here; surface/Level 13 tests. |
| `orca_game/movable_objects.py` | Resolve push, stop, bounds, player collision and magnetic-field interactions deterministically; preserve authored initial positions on reset. | Requirement added here; movable-object/gameplay tests. |
| `orca_game/moving_platforms.py` | Simulate custom one-way moving platforms and associated water surfaces from validated authored data; checkpoint recovery restores authored positions and zero motion. | Mapped; moving-platform tests. |
| `orca_game/light_beams.py` | Trace bounded mirror/prism/receiver/occluder networks with typed state requirements and deterministic hit ordering. | Requirement added here; light-beam tests. |
| `orca_game/ecosystem_fields.py` | Evaluate deterministic authored field acceleration only; do not move actors, mutate puzzle state or perform collision in this pure calculation layer. | Requirement added here; ecosystem field tests. |
| `orca_game/predator_prey.py` | Validate species/relationship data and compute deterministic target, ownership, hunt and lifecycle proposals without directly mutating scene state. | Requirement added here; predator-prey tests. |
| `orca_game/predator_prey_runtime.py` | Apply bounded predator/prey frame transactions with authorized captures and rollback-safe proposals; preserve authored roster and reset semantics. | Requirement added here; custom runtime tests. |
| `orca_game/school_runtime.py` | Own bounded authored school rosters, deterministic scatter destinations and collision-aware member movement; prevent unbounded actor creation. | Requirement added here; school runtime tests. |
| `orca_game/tide_trials.py` | Generate deterministic daily trials/share codes; validate arena geometry and prove solvability with deterministic solver/replay; isolate from campaign systems. | Mapped cross-cutting; Tide Trial tests. |
| `orca_game/custom_puzzle.py` | Adapt validated custom-level data to runtime device/objective behavior; enforce typed state equality, explicit capability dispatch and clean reset semantics. | Mapped; custom puzzle tests. |
| `orca_game/custom_level.py` | Define versioned custom-level JSON schema, strict validation, campaign conversion and safe atomic IO; reject malformed/unsupported references before runtime mutation. | Mapped; custom-level/document IO tests. |
| `orca_game/custom_level_catalog.py` | Discover user-authored levels deterministically, ignore invalid/unrelated files and expose stable catalogue entries. | Requirement added here; catalogue tests. |

## Enemies, bosses, assets and rendering

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/enemies.py` | Implement all 15 enemy types, attack/movement/targeting and checkpoint recovery; preserve type-specific serializable AI state and co-op targeting. | Mapped; enemy/encounter/save tests. |
| `orca_game/enemy_sprites.py` | Load all 15 enemy SVG sheets and map animation states/facing consistently; cache frames and preserve atlas metadata. | Mapped; enemy sprite tests. |
| `orca_game/bosses.py` | Implement campaign guardian encounters with authored health/phases/weakness/timers/projectiles and independent co-op targeting; validate resume state. | Mapped; boss/encounter tests. |
| `orca_game/bonus/bosses.py` | Implement seven Echo guardian rule engines and Convergence behavior with isolated JSON-able rule state, damage rules and HUD captions. | Requirement added here; bonus runtime tests. |
| `orca_game/bonus/data.py` | Preserve authored Echo/Convergence level, backdrop, puzzle and guardian constants as source-compatible static data; do not mutate shared templates. | Requirement added here; bonus data parity tests. |
| `orca_game/bonus/levels.py` | Build seven Echo levels and final Convergence arena from authored source data without leaking mutations between builds. | Requirement added here; bonus level tests. |
| `orca_game/bonus_runtime.py` | Adapt Echo/Convergence data and rule engines to Pygame entities/projectiles while preserving state identity, collision and save/restore behavior. | Mapped; bonus runtime tests. |
| `orca_game/boss_sprites.py` | Load standard/alternate guardian atlases using per-asset grids, proportional slicing, aspect-preserving fit and deterministic PNG discovery; visibly draw all 14 guardians. | Mapped; boss sprite tests. |
| `orca_game/sprite_manifest.py` | Resolve character animation state/frame indices from stable metadata; handle facing and bounds without SDL dependency. | Requirement added here; sprite manifest tests. |
| `orca_game/sprites.py` | Load/cache player SVG atlases and animate four character sheets with correct state/facing mappings and no frame distortion. | Requirement added here; character sprite tests. |
| `orca_game/svg_spritesheet.py` | Rasterize nested SVG viewport atlases into individual frames without clipping or changing source cell boundaries. | Requirement added here; sprite loading tests. |
| `orca_game/renderer.py` | Draw world, players, enemies, bosses, HUD and effects at logical resolution; cache reusable fonts/frames; preserve visual state and avoid changing simulation state while drawing. | Mapped; rendering parity plus visual acceptance. |

## Editor implementation files

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/editor/accessibility.py` | Provide editor focus narration and accessible selection feedback without duplicate announcements. | Requirement added here; editor accessibility tests. |
| `orca_game/editor/app.py` | Provide standalone editor bootstrap and compose editor mixins; keep desktop event loop and browser async loop entry paths correct. | Requirement added here; editor smoke/browser tests. |
| `orca_game/editor/commands.py` | Maintain bounded snapshot undo/redo history with deterministic restoration and no Pygame dependency. | Requirement added here; editor command tests. |
| `orca_game/editor/dialogs.py` | Own text-entry/import/modal workflows; validate input and preserve cancellation/no-mutation semantics. | Requirement added here; editor dialog tests. |
| `orca_game/editor/editing.py` | Implement placement, drag, selection, duplication, deletion and file workflows; preserve unique IDs, exact drag deltas and one-item layer enumeration. | Mapped cross-cutting; editor acceptance/smoke tests. |
| `orca_game/editor/events.py` | Route keyboard/pointer events deterministically; support Tab/Shift+Tab traversal and avoid event leakage across editor/game modes. | Mapped cross-cutting; editor event tests. |
| `orca_game/editor/geometry.py` | Provide pure snapping, coordinate, bounds, resize and hit-test helpers shared by draw and pointer interactions. | Requirement added here; geometry/editor tests. |
| `orca_game/editor/icons.py` | Generate deterministic procedural icons at requested sizes without external raster assets or mutation of shared surfaces. | Requirement added here; editor rendering tests. |
| `orca_game/editor/inspector.py` | Edit validated object properties and layers through typed controls; preserve references, defaults and authored document schema. | Mapped; typed inspector tests. |
| `orca_game/editor/lifecycle.py` | Own editor frame loop, shutdown and recoverable error presentation; keep browser execution cooperative and non-blocking. | Mapped cross-cutting; browser/editor acceptance. |
| `orca_game/editor/menus.py` | Route menu/context actions and display-scale settings without bypassing document validation or undo history. | Requirement added here; editor smoke tests. |
| `orca_game/editor/model.py` | Own window-independent document/selection state and unique object ID allocation; avoid Pygame imports. | Requirement added here; editor architecture tests. |
| `orca_game/editor/palette.py` | Filter/cycle palette tools and cache icon artwork without changing authored object definitions. | Requirement added here; editor palette tests. |
| `orca_game/editor/predator_prey_inspector.py` | Author structured predator/prey profiles with validated species, roster, relationship and refuge references. | Mapped; predator/prey inspector tests. |
| `orca_game/editor/recovery.py` | Save recoverable autosaves and restore document lifecycle safely without overwriting newer valid work. | Requirement added here; editor recovery tests. |
| `orca_game/editor/rendering.py` | Render editor canvas, overlays, selection and error screens from model state; rendering must not mutate document data. | Requirement added here; editor rendering/acceptance tests. |
| `orca_game/editor/shared.py` | Provide shared editor constants/document helpers without introducing duplicate ownership or divergent defaults. | Requirement added here; editor architecture tests. |
| `orca_game/editor/typed_collections.py` | Edit structured collections through typed controls while preserving v1 schema, references, validation and stable collection indices. | Mapped cross-cutting; typed collection tests. |
| `orca_game/editor/validation_panel.py` | Present validation issues with stable severity/labels and no window dependency. | Requirement added here; editor validation tests. |
| `orca_game/editor/widgets.py` | Keep pure UI scale/window layout helpers bounded and consistent with the editor's logical coordinate model. | Requirement added here; editor widget tests. |

## Persistence, imports and platform integration

| File | Requirement / implementation contract | Status / verification |
|---|---|---|
| `orca_game/resume_data.py` | Snapshot and validate campaign/custom mid-level runtime as JSON primitives; reject malformed state before restore and preserve type-specific AI/puzzle ownership. | Mapped; resume data tests. |
| `orca_game/save_data.py` | Maintain versioned progression/profile saves, strict migrations and date/ID validation; never conflate progression with live resume. | Mapped; save data tests. |
| `orca_game/save_transfer.py` | Provide desktop/browser import/export adapters; use atomic desktop replacement and safe browser upload/download lifecycle. | Mapped; save transfer tests. |
| `orca_game/import_transaction.py` | Back up independent stores before import commit and roll back all stores if any commit step fails. | Mapped; import transaction tests. |
| `orca_game/javascript_live_import.py` | Convert compatible source-runtime live snapshots to validated Pygame DTOs; preserve phase, entity, projectile-owner and encounter identity, reject ambiguous/malformed state. | Mapped; live import tests. |

## Shared file-level acceptance rules

1. A requirement row is not evidence that the implementation is correct. Link it to focused tests and identify the test file(s) that assert the contract.
2. Every new public class/function or new serialized field must be assigned to an existing requirement or have a new requirement before merge.
3. Runtime modules must remain importable headlessly where their responsibilities are pure; SDL/window initialization belongs only in bootstrap/runtime boundaries.
4. Save/import requirements must describe validation-before-mutation, migration compatibility and rollback behavior.
5. Rendering and geometry requirements must cover both visible output and pointer hit-testing where applicable.
6. Keep campaign, Tide Trial, custom-level, Echo and Boss Mode state boundaries explicit; do not infer mode from reused numeric IDs.
7. For all 21 campaign level modules, the level-specific test must assert authored mechanics and reset/completion behavior, not merely successful construction.
8. Test files, fixtures, workflows, deployment manifests, docs, example levels and static assets are not silently treated as runtime modules. They require their own artifact-specific validation: schema/fixture validity, workflow syntax/trigger correctness, deployment config review, documentation links/consistency, example import/playability, and sprite manifest/grid/dimension checks.
9. This pass did not run pytest, compileall, Pygbag builds, desktop play or browser visual acceptance. Those remain explicit outstanding evidence gates.

## Remaining follow-up

The source inventory above covers the 99 tracked Python implementation/entry-point/tool files returned by the repository tree. The 101 Python test files and non-Python artifacts still need a separate test-to-requirement and artifact-to-contract pass. This audit intentionally does not claim that every test file or every binary asset has been inspected individually.


## Non-Python tracked-file requirements (97 files)

This inventory extends the audit to every currently tracked non-Python path. The status column is deliberately conservative: text inspection does not validate runtime behavior; binary artwork has not been decoded or visually accepted here; generated reports are historical/generated evidence rather than requirements for current green status.

| File | Requirement / contract | Inspection status |
|---|---|---|
| `.github/workflows/bonus-port.yml` | Run bonus package compile and focused bonus tests when bonus files change. | Text content inspected in this pass. |
| `.github/workflows/editor-acceptance.yml` | Run cross-platform headless editor regression tests and produce a Pygbag build artifact on PR/manual dispatch. | Text content inspected in this pass. |
| `.github/workflows/pygame-port.yml` | Run parity fixture refresh, package compile/import, full pytest suite, and browser build for Pygame changes. | Text content inspected in this pass. |
| `.github/workflows/python-port.yml` | Run package/test compile, full pytest and world-map benchmark on main/feature pushes and PRs. | Text content inspected in this pass. |
| `.github/workflows/render-alternative-boss-pngs.yml` | Render and verify alternate boss SVG sheets to PNG, then commit only changed canonical sheet.png outputs. | Text content inspected in this pass. |
| `.gitignore` | Exclude local caches, build outputs and generated test artifacts without hiding authored source, fixtures or required reports. | File/path identified; payload-level or runtime verification remains pending. |
| `AGENTS.md` | Define local source-of-truth, architecture, safety, testing, asset, workflow and handoff requirements for contributors to this scope. | Text content inspected in this pass. |
| `README.md` | Provide current player-facing installation, controls, campaign, mechanics and usage guidance consistent with runtime behavior. | Text content inspected in this pass. |
| `assets/bosses/abyss-emperor-void/sheet.svg` | Provide the authored abyss-emperor-void guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/abyss-emperor/Kraken King Sprite Sheet.png` | Provide the authored abyss-emperor guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/abyss-emperor/sheet.svg` | Provide the authored abyss-emperor guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/coral-warden-ascendant/Coral Warden Boss Sprite Sheet.png` | Provide the authored coral-warden-ascendant guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/coral-warden-ascendant/sheet.svg` | Provide the authored coral-warden-ascendant guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/coral-warden/coral_warden_lifelike_prototype.png` | Provide the authored coral-warden guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/coral-warden/sheet.png` | Provide the authored coral-warden guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/coral-warden/sheet.svg` | Provide the authored coral-warden guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/frost-jotunn-ragnarok/Frost Jotunn Boss Sprite Sheet.png` | Provide the authored frost-jotunn-ragnarok guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/frost-jotunn-ragnarok/sheet.svg` | Provide the authored frost-jotunn-ragnarok guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/frost-jotunn/Frost Giant Boss Animation Sprite Sheet.png` | Provide the authored frost-jotunn guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/frost-jotunn/sheet.svg` | Provide the authored frost-jotunn guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/hadal-sovereign-pressure/sheet.svg` | Provide the authored hadal-sovereign-pressure guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/hadal-sovereign/hadal_sovereign_sprite_sheet.png` | Provide the authored hadal-sovereign guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/hadal-sovereign/sheet.svg` | Provide the authored hadal-sovereign guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ice-leviathan-whiteout/sheet.svg` | Provide the authored ice-leviathan-whiteout guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ice-leviathan/ice_leviathan_sprite_sheet.png` | Provide the authored ice-leviathan guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ice-leviathan/sheet.svg` | Provide the authored ice-leviathan guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/kelp-guardian-thorn/sheet.svg` | Provide the authored kelp-guardian-thorn guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/kelp-guardian/kelp_guardian_sprite_sheet.png` | Provide the authored kelp-guardian guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/kelp-guardian/sheet.svg` | Provide the authored kelp-guardian guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/primordial-convergence/Primordial Convergence Boss Sprite Sheet.png` | Provide the authored primordial-convergence guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/primordial-convergence/sheet.svg` | Provide the authored primordial-convergence guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ruin-colossus-echo/Pixel-Art Stone Golem Animation Sheet.png` | Provide the authored ruin-colossus-echo guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ruin-colossus-echo/sheet.svg` | Provide the authored ruin-colossus-echo guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ruin-colossus/Stone Golem Animation Sprite Sheet.png` | Provide the authored ruin-colossus guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/bosses/ruin-colossus/sheet.svg` | Provide the authored ruin-colossus guardian artwork (SVG source or PNG atlas/prototype) consumed only through the matching boss manifest; preserve intended frame grid, aspect ratio, animation rows and asset identity. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/characters/fox/sheet-classic.svg` | Provide the fox playable-character sprite sheet matching character manifest frame geometry, facing and animation state mappings. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/characters/octopus/sheet-classic.svg` | Provide the octopus playable-character sprite sheet matching character manifest frame geometry, facing and animation state mappings. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/characters/orca/sheet-classic.svg` | Provide the orca playable-character sprite sheet matching character manifest frame geometry, facing and animation state mappings. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/characters/raccoon/sheet-classic.svg` | Provide the raccoon playable-character sprite sheet matching character manifest frame geometry, facing and animation state mappings. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/angelfish/sheet.svg` | Provide the angelfish enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/barracuda/sheet.svg` | Provide the barracuda enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/bubbleMine/sheet.svg` | Provide the bubbleMine enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/clownfish/sheet.svg` | Provide the clownfish enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/electricRay/sheet.svg` | Provide the electricRay enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/flyer/sheet.svg` | Provide the flyer enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/frostWisp/sheet.svg` | Provide the frostWisp enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/lanternfish/sheet.svg` | Provide the lanternfish enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/lionfish/sheet.svg` | Provide the lionfish enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/piranha/sheet.svg` | Provide the piranha enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/razorfin/sheet.svg` | Provide the razorfin enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/shooter/sheet.svg` | Provide the shooter enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/swordfish/sheet.svg` | Provide the swordfish enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/undertowEel/sheet.svg` | Provide the undertowEel enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `assets/enemies/walker/sheet.svg` | Provide the walker enemy sprite sheet matching enemy manifest frame geometry, animation states and rendering fallbacks. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/PARITY_AND_ACCEPTANCE.md` | Maintain the source-parity findings and separate automated, desktop, accessibility and Pygbag/browser acceptance gates. | Text content inspected in this pass. |
| `docs/README.md` | Index maintained project documentation and distinguish current requirements from historical reports. | Text content inspected in this pass. |
| `docs/archive/root-test-reports/REPORT.md` | Retain explicitly historical test evidence; never present it as current test status. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/archive/root-test-reports/junit.xml` | Retain explicitly historical test evidence; never present it as current test status. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/archive/root-test-reports/report.json` | Retain explicitly historical test evidence; never present it as current test status. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/level-design/CAMPAIGN_STAGES.md` | Specify authored campaign/bonus design, mechanics, puzzle prerequisites, optional content and completion rules; implementation changes must reconcile this design contract. | Text content inspected in this pass. |
| `docs/level-design/DESIGN_PRINCIPLES.md` | Specify authored campaign/bonus design, mechanics, puzzle prerequisites, optional content and completion rules; implementation changes must reconcile this design contract. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/level-design/MECHANICS.md` | Specify authored campaign/bonus design, mechanics, puzzle prerequisites, optional content and completion rules; implementation changes must reconcile this design contract. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/level-design/PUZZLE_SYSTEMS.md` | Specify authored campaign/bonus design, mechanics, puzzle prerequisites, optional content and completion rules; implementation changes must reconcile this design contract. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/ARCHITECTURE.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/F06_ECOSYSTEM.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/FILE_REQUIREMENTS_AUDIT.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/HANDOFF_ARCHIVE.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/MODULE_REQUIREMENTS.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/PROJECT_STRUCTURE.txt` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/SOURCE_REVIEW_LEDGER.md` | Document project architecture, module boundaries, ecosystem contracts, source inventory, requirements, review status or handoff history; keep claims synchronized with implementation and evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md` | Record a specific implementation handoff: context, files, behavior, validation evidence and outstanding acceptance; template files define required structure. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/architecture/handoffs/boss-png-discovery.md` | Record a specific implementation handoff: context, files, behavior, validation evidence and outstanding acceptance; template files define required structure. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/architecture/handoffs/boss-sprite-aspect-and-echo-draw-tests.md` | Record a specific implementation handoff: context, files, behavior, validation evidence and outstanding acceptance; template files define required structure. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/architecture/handoffs/ruin-colossus-echo-sprite-grid.md` | Record a specific implementation handoff: context, files, behavior, validation evidence and outstanding acceptance; template files define required structure. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/deployment/Dockerfile` | Build a reproducible deployable application image with required runtime dependencies and entry point. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/deployment/fly.toml` | Declare Fly deployment app, region, build and service configuration consistent with container/runtime ports. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/deployment/nginx.conf` | Serve the built browser application with correct static asset routing, MIME types and SPA fallback/cache behavior. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/review-findings/01-foundation.md` | Preserve structured source-review findings, severity, evidence, status and follow-up ownership without presenting stale findings as current verification. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/review-findings/02-game-core.md` | Preserve structured source-review findings, severity, evidence, status and follow-up ownership without presenting stale findings as current verification. | File/path identified; payload-level or runtime verification remains pending. |
| `docs/project/review-findings/README.md` | Preserve structured source-review findings, severity, evidence, status and follow-up ownership without presenting stale findings as current verification. | File/path identified; payload-level or runtime verification remains pending. |
| `examples/enemy_showcase.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | File/path identified; payload-level or runtime verification remains pending. |
| `examples/guardian_arena.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | Text content inspected in this pass. |
| `examples/mechanics_showcase.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | Text content inspected in this pass. |
| `examples/ruin_colossus_arena.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | Text content inspected in this pass. |
| `examples/switchgate_reef.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | Text content inspected in this pass. |
| `examples/tutorial_reef.orcalevel.json` | Provide a valid, versioned .orcalevel authoring example that exercises its named objective, entities and supported custom-level schema. | Text content inspected in this pass. |
| `examples/tutorial_reef.orcalevel.json.resume.json` | Provide a versioned custom-level resume fixture whose identity and state validate against the paired authored level and current resume schema. | Text content inspected in this pass. |
| `orca_game/bonus/AGENTS.md` | Define local source-of-truth, architecture, safety, testing, asset, workflow and handoff requirements for contributors to this scope. | File/path identified; payload-level or runtime verification remains pending. |
| `orca_game/editor/AGENTS.md` | Define local source-of-truth, architecture, safety, testing, asset, workflow and handoff requirements for contributors to this scope. | File/path identified; payload-level or runtime verification remains pending. |
| `orca_game/editor/handoffs/2026-12-14-pygame-editor-rw7-configurable-gap.md` | Define the file's authored data or supporting role; verify references, schema, packaging and consumers before modifying. | File/path identified; payload-level or runtime verification remains pending. |
| `orca_game/editor/handoffs/AGENT_HANDOFF_PYGAME_LEVEL_EDITOR.md` | Define the file's authored data or supporting role; verify references, schema, packaging and consumers before modifying. | File/path identified; payload-level or runtime verification remains pending. |
| `pyproject.toml` | Declare supported Python version, runtime and optional dependencies, package discovery and pytest defaults. | Text content inspected in this pass. |
| `test-reports/REPORT.md` | Store generated test-run output only; generated counts must be reproducible and never manually treated as fresh evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `test-reports/junit.xml` | Store generated test-run output only; generated counts must be reproducible and never manually treated as fresh evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `test-reports/report.json` | Store generated test-run output only; generated counts must be reproducible and never manually treated as fresh evidence. | File/path identified; payload-level or runtime verification remains pending. |
| `tests/failedtests` | Retain the repository's test failure triage artifact only if its format and maintenance role are documented; otherwise classify as obsolete/generated. | File/path identified; payload-level or runtime verification remains pending. |
| `tests/fixtures/puzzle-data-parity.json` | Provide the checked-in deterministic source-derived parity fixture consumed by tests; refresh only from the pinned JavaScript reference and verify freshness. | File/path identified; payload-level or runtime verification remains pending. |
