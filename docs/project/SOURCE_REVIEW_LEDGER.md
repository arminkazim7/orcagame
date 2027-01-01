# Source review ledger

Working list for the review of the current Pygame source (the JavaScript implementation is removed; reference is tag `javascript-final`). Each module is `pending`, `reviewed` (read and its requirements written to the document in *Requirements go to*) or `partial` (named sections reviewed). Update this table in the same commit as the requirements, so a review can stop and resume at any module.

Requirements go to [MODULE_REQUIREMENTS.md](MODULE_REQUIREMENTS.md). Review date column is the commit date of the review.

Resume rule: take the first `pending` or `partial` row in table order, review it against its tests in `tests/`, add requirements, then update the row.

<!-- review-findings-link -->
Open findings for fixing agents are in [review-findings/README.md](review-findings/README.md).


## 1 Foundation

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/models.py` | 85 | reviewed | 2026-12-21 |
| `orca_game/config.py` | 26 | reviewed | 2026-12-21 |
| `orca_game/camera.py` | 44 | reviewed | 2026-12-21 |
| `orca_game/controls.py` | 97 | reviewed | 2026-12-21 |
| `orca_game/display_scale.py` | 60 | reviewed | 2026-12-21 |
| `orca_game/physics.py` | 270 | reviewed | 2026-12-21 |
| `orca_game/world.py` | 1621 | partial | 2026-12-21: campaign factory rejects invalid level IDs; pickup placement rejects unsafe hazard fallback; Levels 7–9 carry immutable PP-12 trench-light records; static campaign layout parity compares exact platform, hazard and spawn records plus source decorations and the two intentional Pygame flora additions; PR #563 fixes candidate-platform hazard-height references in pickup floor-support selection; per-level puzzle/mechanic authoring review remains pending |
| `orca_game/surface.py` | 368 | reviewed | 2026-12-21 |
| `orca_game/moving_platforms.py` | 253 | reviewed | 2026-12-21: water-valve and current-zone gates compare state values and types with strict equality; covered by boolean/integer regression tests |
| `orca_game/movable_objects.py` | 451 | reviewed | 2026-12-21 |
| `orca_game/visuals.py` | 27 | reviewed | 2026-12-21 |
| `orca_game/narration.py` | 162 | reviewed | 2026-12-21 |
| `orca_game/journal.py` | 128 | reviewed | 2026-12-21 |

## 2 Game core

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/game.py` | 2234 | partial | 2026-12-21: frame loop, init, damage, score, respawn, exit, shooting, sonar, calls, campaign puzzle factory and class-keyed update adapters reviewed; `transition_environment` atomic geometry validation and strict custom current/gravity state gates reviewed; custom movable-object checkpoint positions and atomic bounds validation reviewed; merged follow-ups #548–#556 and #558 cover strict movable gates, typed water/pressure controls, co-op anchor input edges, smoker/walker reset and moving-platform/water reset; other custom environment helpers, boss start, interact and geometry sync pending |
| `orca_game/app.py` | 543 | partial | 2026-12-30: PR #643 extracts event/update/draw orchestration into `AppController`, injects file pickers and leaves SDL lifecycle in bootstrap; APP-001 resolved. Remaining controller/runtime and browser acceptance review pending |
| `orca_game/hud.py` | 93 | reviewed | 2026-12-21 |
| `orca_game/world_map.py` | 287 | partial | 2026-12-31: PRs #649–#653 centralize campaign identity, share draw/hit-test geometry, choose nearest overlapping hit target, cache atlas layers, add accessibility/locked-click feedback and CI steady-state benchmark; review findings recorded/resolved, further runtime/visual review pending |
| `orca_game/level_introductions.py` | 29 | reviewed | 2026-12-21 |
| `orca_game/sonar_radar.py` | 69 | reviewed | 2026-12-21 |
| `orca_game/puzzle.py` | 1555 | partial | 2026-12-21: Levels 1-4 contracts reviewed; Level 4 delegates optics to the shared bounded tracer; Level 2 geometry and bounded predator/prey event-ledger handoff reviewed; remaining puzzle/runtime wiring pending |
| `orca_game/light_beams.py` | 395 | reviewed | 2026-12-21: ray stepping, mirror/prism interaction, receiver activation, obstacle handling, work bounds and strict typed prerequisite matching reviewed with regression coverage |
| `orca_game/environment.py` | 773 | reviewed | 2026-12-21: Trench lighting validates typed per-level profiles; directional pressure fields and pressure domes enforce strict typed device gates; empty light profiles disable trench darkness |
| `orca_game/ecosystem_fields.py` | 273 | reviewed | 2026-12-21 |
| `orca_game/campaign_state_machines.py` | 133 | reviewed | 2026-12-21: ordered/cycle transitions, requirements, effects, invalid-state recovery and strict typed state matching reviewed with regression coverage |

## 3 Level runtimes

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/level_five.py` | 222 | pending | |
| `orca_game/level_six.py` | 310 | pending | |
| `orca_game/level_seven.py` | 584 | pending | |
| `orca_game/level_eight.py` | 159 | pending | |
| `orca_game/level_nine.py` | 178 | pending | |
| `orca_game/level_ten.py` | 269 | pending | |
| `orca_game/level_eleven.py` | 431 | pending | |
| `orca_game/level_twelve.py` | 336 | pending | |
| `orca_game/level_thirteen.py` | 249 | partial | 2026-12-31: PRs #645–#648 restore authored breathing-hole geometry and keep Level 13 breath lifecycle in shared `BreathSystem`; optical puzzle remains separate; full level runtime review pending |
| `orca_game/level_fourteen.py` | 392 | pending | |
| `orca_game/level_fifteen.py` | 269 | pending | |
| `orca_game/level_sixteen.py` | 799 | partial | 2026-12-21: pressure emitter and Game enemy-knockback adapter reviewed; remaining runtime pending |
| `orca_game/level_seventeen.py` | 324 | partial | 2026-12-21: pressure emitter and Game enemy-knockback adapter reviewed; remaining runtime pending |
| `orca_game/level_eighteen.py` | 405 | pending | |
| `orca_game/level_nineteen.py` | 532 | partial | 2026-12-21: Norn's Shade recording caps, interaction allowlist, resume callback timestamps and strict typed rune/gate state checks reviewed; remaining level runtime behavior pending |
| `orca_game/level_twenty.py` | 206 | pending | |
| `orca_game/level_twenty_one.py` | 318 | pending | |

## 4 Encounters

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/enemies.py` | 1117 | pending | |
| `orca_game/bosses.py` | 665 | pending | |
| `orca_game/predator_prey.py` | 1133 | partial | 2026-12-21: capture commit and bounded processed-event window reviewed; target selection, steering and full lifecycle parity remain pending |
| `orca_game/predator_prey_runtime.py` | 399 | pending | |
| `orca_game/school_runtime.py` | 386 | partial | 2026-12-21: processed scatter-event retention and snapshot restore boundary reviewed; movement and destination planning remain pending |
| `orca_game/bonus_runtime.py` | 586 | pending | |
| `orca_game/bonus/data.py` | 1373 | pending | |
| `orca_game/bonus/bosses.py` | 780 | pending | |
| `orca_game/bonus/levels.py` | 199 | pending | |
| `orca_game/bonus/__init__.py` | 9 | pending | |
| `orca_game/tide_trials.py` | 641 | pending | |

## 5 Persistence

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/save_data.py` | 587 | partial | 2026-12-21: PR #559 adds real calendar-date validation for Tide Trial record keys, including leap-day acceptance and impossible-date rejection; broader migration/import and persistence paths remain pending |
| `orca_game/resume_data.py` | 1082 | pending | |
| `orca_game/save_transfer.py` | 76 | pending | |
| `orca_game/import_transaction.py` | 68 | pending | |
| `orca_game/javascript_live_import.py` | 1534 | pending | |

## 6 Presentation and assets

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/renderer.py` | 2853 | partial | 2026-12-28: PR #564 reviews font creation/reuse in the renderer; font instances are cached by pixel size for HUD and boss-status paths; broader draw-path and frame-time review remains pending | |
| `orca_game/presentation.py` | 1587 | pending | |
| `orca_game/audio.py` | 746 | partial | 2026-12-28: PR #562 reviews seasonal music selection and campaign/boss music override behavior; local-calendar window is December 24–31 inclusive; remaining audio lifecycle and platform acceptance review pending | |
| `orca_game/sprites.py` | 154 | pending | |
| `orca_game/enemy_sprites.py` | 255 | pending | |
| `orca_game/boss_sprites.py` | 180 | partial | 2027-01-01: PRs #654–#658 add per-atlas six-column metadata for Ascendant and Ruin Colossus Echo, aspect-preserving previews/draws, all-seven Echo draw coverage and explicit ambiguous-PNG rejection; remaining animation/browser visual acceptance pending |
| `orca_game/sprite_manifest.py` | 101 | pending | |
| `orca_game/svg_spritesheet.py` | 143 | pending | |

## 7 Custom levels

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/custom_level.py` | 4872 | pending | |
| `orca_game/custom_puzzle.py` | 3160 | partial | 2026-12-21: typed state equality, completion/progress, device transitions, sequence advancement and interaction prerequisites reviewed; PR #555 also reviews smoker runtime reset; remaining runtime behavior pending |
| `orca_game/custom_level_catalog.py` | 51 | pending | |

## 8 Editor

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/editor/__init__.py` | 10 | pending | |
| `orca_game/editor/__main__.py` | 4 | pending | |
| `orca_game/editor/accessibility.py` | 94 | pending | |
| `orca_game/editor/app.py` | 240 | pending | |
| `orca_game/editor/commands.py` | 39 | pending | |
| `orca_game/editor/dialogs.py` | 335 | pending | |
| `orca_game/editor/editing.py` | 2908 | pending | |
| `orca_game/editor/events.py` | 741 | pending | |
| `orca_game/editor/geometry.py` | 412 | pending | |
| `orca_game/editor/icons.py` | 157 | pending | |
| `orca_game/editor/inspector.py` | 2068 | pending | |
| `orca_game/editor/lifecycle.py` | 95 | pending | |
| `orca_game/editor/menus.py` | 100 | pending | |
| `orca_game/editor/model.py` | 96 | pending | |
| `orca_game/editor/palette.py` | 75 | pending | |
| `orca_game/editor/predator_prey_inspector.py` | 140 | pending | |
| `orca_game/editor/recovery.py` | 113 | pending | |
| `orca_game/editor/rendering.py` | 1173 | pending | |
| `orca_game/editor/shared.py` | 104 | pending | |
| `orca_game/editor/typed_collections.py` | 1168 | pending | |
| `orca_game/editor/validation_panel.py` | 18 | pending | |
| `orca_game/editor/widgets.py` | 14 | pending | |


## Merged follow-up review notes (2026-12-21)

| PR | Modules / contract | Review note |
|---:|---|---|
| #548 | `game.py`, custom movable-object gates | Movable-object lock and field prerequisites use strict value-and-type state matching. |
| #549 | `game.py`, `custom_level.py` | Water-volume device and hold-device expected values are validated as boolean/integer and evaluated with strict typed equality. |
| #550 | `presentation.py` | Entering gameplay options releases both divers' input states and clears touch/mouse-held gameplay bindings. |
| #551 | `app.py` | Gameplay keydown routing requires the event to originate and remain in playing mode; menu-start key events are not replayed into gameplay. |
| #552 | `game.py` | Partner anchor interaction updates the partner-specific held-edge state. |
| #553 | `game.py`, `custom_level.py` | Pressure emitters validate and honor typed `device_value` expectations. |
| #554 | `custom_level.py` | Light-network receiver IDs are accepted as pressure-emitter state sources. |
| #555 | `custom_puzzle.py` | Smoker phase, pressure pulse and thermal exposure/warning runtime are reset on puzzle restart. |
| #556 | `enemies.py`, `game.py` | Custom walker encounters are restored from authored initial snapshots and projectiles cleared on checkpoint recovery. |
| #558 | `moving_platforms.py`, `game.py` | Custom moving platforms and associated water surfaces reset to authored state on checkpoint recovery. |
| #559 | `save_data.py` | Tide Trial record keys reject impossible calendar dates while accepting valid leap days. |
| #560 | `world.py` | Campaign pickup placement considers only hazards overlapping the pickup's vertical collision band. |

PR #557 was closed without merge after branch divergence; its moving-platform implementation was reapplied on the clean replacement branch and merged as #558.


## Merged follow-up review notes (2026-12-28)

| PR | Modules / contract | Review note |
|---:|---|---|
| #562 | `audio.py`, `app.py`, audio tests | Adds an original seasonal soundtrack selected for the inclusive local-calendar window December 24–31 and preserved across campaign/boss track selection. Date-boundary and override regression tests were added; not run during implementation. |
| #563 | `world.py` | Corrects the candidate platform reference used in pickup hazard-height checks; the prior `support` name was assigned only after candidate selection. Existing campaign tests cover hazards inside/outside the pickup band; not run during implementation. |
| #564 | `renderer.py` | Caches Pygame fonts by pixel size for HUD and boss-status drawing. Tests and Windows performance profiling were not run; measured impact remains unknown. |


## Merged follow-up review notes (2026-12-30–2027-01-01)

| PR | Modules / contract | Review note |
|---:|---|---|
| #642 | `app.py`, portable-save review | Updates APP-003 to resolved based on the merged confirmation and backup/rollback work in PRs #634–#635. |
| #643 | `app.py`, `AppController` | Extracts event routing, frame update/audio/autosave and drawing/narration from the SDL bootstrap; injects file-picker operations and adds controller-focused tests. APP-001 is resolved. |
| #645–#646 | `custom_level.py`, `game.py`, `puzzle.py`, `level_thirteen.py`, editor layer ordering and tests | Corrects stale test-report regressions: deduplicates editor layer enumeration, prevents duplicate default Level 2 predator/prey setup, preserves the raccoon co-op default, and separates Level 13 optical puzzle logic from shared breath ownership. |
| #648 | `level_thirteen.py`, `breath.py` integration | Restores all five authored Level 13 breathing holes and the breath tuning contract after the preceding test-regression correction. |
| #649–#653 | `campaign.py`, `world_map.py`, `presentation.py`, CI benchmark | Introduces canonical world/level catalogue; derives atlas and unlock geometry; uses shared rendered geometry, nearest-node hit testing, atlas notices and cached layers; adds accessibility/hit/cache tests and a CI steady-state benchmark. Review index and benchmark invocation docs are corrected. |
| #654–#655 | `boss_sprites.py` | Adds six-column atlas metadata and proportional slicing for Coral Warden Ascendant and Ruin Colossus Echo. |
| #657 | `boss_sprites.py`, Echo encounters | Preserves non-square source-frame proportions in previews and drawing, centres fitted frames and adds runtime draw coverage for all seven Echo guardians plus aspect-ratio regressions. |
| #658 | `boss_sprites.py` | Makes PNG discovery deterministic: canonical `sheet.png`, one unambiguous PNG, actionable failure for multiple candidates, then SVG fallback. |
 
These notes record merged implementation and review state, not independent test execution or desktop/browser acceptance.
