# Source review ledger

Working list for review of the current Pygame source (the JavaScript implementation is removed; reference is tag `javascript-final`). Each module is `pending`, `reviewed` (full scoped source and relevant assertions read, with its contracts recorded in the owning requirement document) or `partial` (only named sections reviewed). Update this table in the same change as any new feature requirements, so review can stop and resume at any module.

Normative requirements live beside the owning code: core runtime in `orca_game/REQUIREMENTS.md`, persistence in `orca_game/PERSISTENCE_REQUIREMENTS.md`, editor in `orca_game/editor/AGENTS.md`, bonus in `orca_game/bonus/AGENTS.md`; broader design and policy live in `docs/level-design/` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`. [MODULE_REQUIREMENTS.md](MODULE_REQUIREMENTS.md) is a synchronized architecture/index view, not the sole or overriding specification. Review date column is the commit date of the review.

Resume rule: take the first `pending` or `partial` row in table order, compare the complete module and its tests against the owning requirement document and archived source, add or correct feature-level requirements, then update the review row. Do not mark a module reviewed merely because a one-line file row exists.

<!-- review-findings-link -->
Open findings for fixing agents are in [review-findings/README.md](review-findings/README.md).


## Requirement completeness versus source review

A file-level requirement row allocates ownership; it does not prove that the file's individual features have complete acceptance contracts. The requirements-first goal is that every observable behavior, stable API, state field, configuration option, asset, UI action and side effect has an approved requirement ID in its owning document, with test/acceptance references. Source review is a separate activity: the reviewer must inspect the full relevant implementation and assertions before changing a module from pending/partial to reviewed.

At this ledger snapshot, the implementation review counts are 39 pending, 8 partial and 43 reviewed. These are review statuses, not requirement-completeness or test-pass counts. The current Python inventory has 93 files under orca_game/; editor and bonus nested packages maintain their local agent documents.

## 1 Foundation

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/models.py` | 85 | reviewed | 2026-12-21 |
| `orca_game/config.py` | 26 | reviewed | 2026-12-21 |
| `orca_game/camera.py` | 44 | reviewed | 2026-12-21 |
| `orca_game/controls.py` | 97 | reviewed | 2026-12-21 |
| `orca_game/display_scale.py` | 60 | reviewed | 2026-12-21 |
| `orca_game/physics.py` | 270 | reviewed | 2026-12-21 |
| `orca_game/world.py` | 1818 | reviewed | 2027-01-01: full source inspection of record schemas, validator, floor allowlist/support/remapping, all 21 explicit builders, world identity, boss/surface/trench-light metadata, realm flora and final validation. Assertion review: `test_campaign.py`, `test_puzzle_data_parity.py`, `test_campaign_current_echo_parity.py`, `test_import_all_levels_playable.py`, `test_rendering_parity.py`; all-level source fixture enforces exact retained solid geometry, hazards, spawn and collectible records plus decoration multisets with two Pygame flora entries. `create_campaign_level` invalid input contract corrected to `ValueError`. Source/assertions reviewed; tests and manual acceptance not run |
| `orca_game/surface.py` | 368 | reviewed | 2026-12-21 |
| `orca_game/moving_platforms.py` | 253 | reviewed | 2026-12-21: water-valve and current-zone gates compare state values and types with strict equality; covered by boolean/integer regression tests |
| `orca_game/movable_objects.py` | 455 | reviewed | 2027-01-01: full source/contract recheck; exact int polarity now required for attract/repel so bool True cannot alias integer 1. Push/swept collision, solids, stop/bounds, magnetic and ecosystem fields, rider/player resolution, reset and state report behavior reviewed. Level 5 integration regression exercises the bool polarity edge. Tests not executed |
| `orca_game/visuals.py` | 27 | reviewed | 2026-12-21 |
| `orca_game/narration.py` | 162 | reviewed | 2026-12-21 |
| `orca_game/journal.py` | 128 | reviewed | 2026-12-21 |

## 2 Game core

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/game.py` | 2524 | reviewed | 2027-01-01: completed remaining custom adapter, light obstacle, water/pressure/gravity/current, moving platform, movable object, shade, custom ecosystem checkpoint, geometry sync, calls/interact, sonar/journal and boss-start/encounter source review; exact contracts recorded under OG-GAME-008. Relevant assertions inspected in custom-level, custom-environment, gameplay, co-op, Level 18/19/21, boss and resume modules. Level 21 sonar dispatch passes the exact live boss_started flag so the weakness station cannot be precharged before encounter start. Explicit gap retained: no separate Game snapshot legacy schema-1 movable-position fallback assertion. The post-swim movable-object collision dispatcher is directly asserted by tests/test_level_five.py. Source review complete; tests and manual acceptance not run |
| `orca_game/app.py` | 730 | reviewed | 2027-01-01: full source inspection of CLI/custom factory, all AppController helpers and methods, save eligibility, import/export, custom run lifecycle, autosave, event routing, narration, and async Pygame/Pygbag bootstrap. Assertions inspected in app_controller, app_controls, app_resume, custom_level_catalog, save_data/save_transfer, narration and presentation tests. Found and fixed portable export snapshotting standalone boss-mode runs despite campaign autosave excluding them; added regression. Manual desktop/browser/Pygbag loop and AppController.draw narration de-duplication remain unverified. Tests not executed |
| `orca_game/hud.py` | 93 | reviewed | 2026-12-21 |
| `orca_game/world_map.py` | 388 | reviewed | 2027-01-01: all source lines inspected; derived seven-world catalogue, 21 positions, unlock filtering, locked-node hit feedback, nearest-hit resolution, separate drawn/hit radius formulas, cached static layers, selection/footer overlay, completion-status priority, guardian seals, high-contrast/large-text/font fallbacks and zero-size handling reviewed. All 15 assertions in test_world_map.py read; presentation call-site separately gates locked selection and applies the same all_unlocked rule to keyboard, renderer and narration. Corrected stale source docstring and requirement that incorrectly claimed hit_test_world_map filtered locked nodes. Tests and visual/manual acceptance not run |
| `orca_game/level_introductions.py` | 29 | reviewed | 2026-12-21 |
| `orca_game/sonar_radar.py` | 69 | reviewed | 2026-12-21 |
| `orca_game/puzzle.py` | 1632 | reviewed | 2027-01-01: full source inspection of shared puzzle protocol, Level 1–4 state/interaction/current/sonar/boss/geometry behavior, Level 2 school, calls, field steering, optional predator/prey construction/step/recovery and atomic versioned snapshot restore, Level 3 hidden sonar heart sequence and Level 4 movable relic/mirror/light tracer. Found and fixed bool/int version alias in predator-prey snapshots, enforced exact schema/assignment keys, and froze shared CurrentField templates; regression tests added. Relevant assertions inspected in puzzle, Level 2 gameplay, Level 3 and Level 4 tests. Tests not executed |
| `orca_game/light_beams.py` | 395 | reviewed | 2026-12-21: ray stepping, mirror/prism interaction, receiver activation, obstacle handling, work bounds and strict typed prerequisite matching reviewed with regression coverage |
| `orca_game/environment.py` | 773 | reviewed | 2026-12-21: Trench lighting validates typed per-level profiles; directional pressure fields and pressure domes enforce strict typed device gates; empty light profiles disable trench darkness |
| `orca_game/ecosystem_fields.py` | 273 | reviewed | 2026-12-21 |
| `orca_game/campaign_state_machines.py` | 133 | reviewed | 2026-12-21: ordered/cycle transitions, requirements, effects, invalid-state recovery and strict typed state matching reviewed with regression coverage |

## 3 Level runtimes

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/level_five.py` | 226 | reviewed | 2027-01-01: full source inspection of eight-state objective, gate/polarity dependencies, relic/weight specs and fields, exact state progress/completion, interaction gating, continuous movement, cradle occupancy and four current zones. Found bool/int alias in required state comparison and gate logic; added exact-type state matcher across completion/progress/interaction/field activation/current gates with regression tests; shared magnetic helper now rejects bool polarity values. Assertions inspected across all 18 Level 5 tests, including Game-level post-swim movable collision dispatcher. Tests not executed |
| `orca_game/level_six.py` | 314 | reviewed | 2027-01-01: full source inspection of 11-state objective, core ObjectSpec/stops, attract/repel FieldSpec source gates, latched cradle state, mirror/prism reflection, pressure-valve current zones, sonar and 5-second boss weakness window. Found bool/int alias in completion/progress/prerequisite/current/beam checks; added exact typed matcher and regression tests. All 15 Level 6 assertions inspected; tests not executed |
| `orca_game/level_seven.py` | 588 | reviewed | 2027-01-01: full source inspection of required beacon/crystal states, sonar range/player identity, five surface material profiles, ray occlusion/attenuation, recording/replay/cancel timing, optional memory-cache solution, live/audio buffer caps, exact-key JSON-safe resume validator and restore transaction. Found bool/int alias in crystal/beacon completion and interaction; added exact-type matcher and regression. All 18 Level 7 assertions inspected; tests not executed |
| `orca_game/level_eight.py` | 163 | reviewed | 2027-01-01: full source inspection of immutable EchoSurface/VentCurrent records, four-state objective, baffle cycling, interaction radius, exact typed current gates, sonar range/material echoes and no-op update. Found bool/int alias in completion/progress/current activation and unsafe int coercion for invalid baffle state; added exact-type matcher and fail-closed interaction with regression. All eight Level 8 assertions inspected; tests not executed |
| `orca_game/level_nine.py` | 182 | reviewed | 2027-01-01: full source inspection of four-state objective, hidden anchor reveal, continuous movable crystal stops/relay plate lock and latch, authored echo surfaces/materials, sonar range and 1.5-second boss window. Found bool/int alias in crystal completion/nearest/relay and anchor completion; added exact-type matcher and regression. All seven Level 9 assertions inspected; tests not executed |
| `orca_game/level_ten.py` | 295 | reviewed | 2027-01-01: full source inspection of four-state sequence, exact gate dependencies, companion ownership/follow/wait/assist/recovery, kelp growth/entanglement, root-anchor hold/release/current launch, current-zone gating and collision-platform synchronization. Found bool/int alias in required progress, interaction dependencies, currents and growth; added exact typed matcher and fail-closed fan orientation with regression. All eight Level 10 assertions inspected; tests not executed |
| `orca_game/level_eleven.py` | 436 | reviewed | 2027-01-01: full source inspection of six-state sequence, exact dependencies, companion ownership/follow/wait/assist, school lure/route/obstacle bypass, garden anchor, player and entity-group crosswind, per-member mass/drag, speed cap, exclusion/obstacle collision, bounds clamp/recovery and current gating. Found bool/int alias in progress, dependencies, companion task, route and current gates plus unsafe fan/frond coercion; added exact matcher/fail-closed interactions and regression. All 14 Level 11 assertions inspected; tests not executed |
| `orca_game/level_twelve.py` | 342 | reviewed | 2027-01-01: full source inspection of eight-state objective, ordered pillar sequence, tide valve/deflector/receiver beam derivation, seed-stone position/relay, companion assist/current switch, two conditional currents, anchor hold/launch and 2.2-second boss window. Found bool/int alias in completion, deflector, receiver, seed-stone, companion and current gates plus unsafe deflector coercion; added exact-type matcher and fail-closed interaction with regression. All seven Level 12 assertions inspected; tests not executed |
| `orca_game/level_thirteen.py` | 254 | reviewed | 2027-01-01: full adapter source/assertion review; OG-L13-001 optical registry/paths/dependencies and OG-L13-002 Arctic breathing-hole/Shared BreathSystem contract retained. Found bool/int aliasing in mirror objective/progress, receiver/prism dependencies and derived aurora output; added OG-L13-003 and exact type-and-value checks. Malformed mirror orientation now fails closed to zero before the next interaction advances it. Added regression for bool/int aliasing and malformed orientation recovery. Tests not executed; manual acceptance pending |
| `orca_game/level_fourteen.py` | 463 | reviewed | 2027-01-01: full source review (445-line pre-hardening implementation plus 18-line typed-state correction); three authored floes, ordered mooring/valve gates, basin water surfaces, buoyancy/drag, rotated local-frame push impulses, current lanes, rider detection/carry, optional non-required refraction branch, water render payload and dynamic collision-platform sync documented as OG-L14-001. Found bool/int alias in required state/progress, floe availability/physics lock, valve prerequisite/device availability and optional mirror outputs; fixed with exact typed comparisons under OG-L14-002 and added regressions. Reviewed original 274-line focused test module and added exact-type regressions; Game integration/geometry-sync paths reviewed. Source reviewed; tests not executed, manual acceptance pending |
| `orca_game/level_fifteen.py` | 292 | reviewed | 2027-01-01: full source review (273-line original adapter plus exact-type hardening); ordered beacons, seven-state objective, sonar receiver, fixed cyan/amber beam paths, frost exposure/recovery/damage, relay thresholds, per-diver safe timers, shared boss station window/cooldown and Game boss-vulnerability dispatch documented as OG-L15-001. Stage brief overstates traced/occluded light versus current fixed segments; relay thermal-control flag does not affect frost damage; Level15 transient timers have no reviewed resume round-trip. Found bool/int/float aliasing in objective, beacon/receiver/relay gates and wheel state; fixed exact typed comparisons under OG-L15-002, including wheel/archive prerequisites, and added co-op/exact-type regression coverage. Full original 161-line focused test module inspected; tests not executed, manual acceptance pending |
| `orca_game/level_sixteen.py` | 830 | reviewed | 2027-01-01: full source review (803-line original plus typed-state hardening); exact seven-state objective, one-shot pressure warning/burst/rearm, enemy walker burst dispatch, core/cradle motion, rotated polygon SAT/wall/player contact, water surface/wave strip, buoyancy/drag, three current lanes, shared sponge pressure field, per-diver Game update and version-1 core/wave resume documented as OG-L16-001. Found bool/int/float aliasing in objective/progress, dependencies, nearest availability, core physics lock, pressure-field presentation, valve toggles/waterline, sonar and direct current/burst gates; fixed exact typed-state matching and malformed-state reset under OG-L16-002. Corrected stale `resume_state_fields` metadata to match actual serialized keys including version; added tests for state aliases/transient timer reset. Full original 426-line focused module and shared environment/Game integration assertions inspected; tests not executed, manual acceptance pending |
| `orca_game/level_seventeen.py` | 435 | reviewed | 2027-01-01: full 327-line original source review plus typed-state and specialized-resume implementation. Sonar-gated receiver, ordered baffles, one-shot pressure emitter/core/cradle, periodic phase currents, thermal relay and per-diver hot/cooling exposure, Game warning and enemy walker burst dispatch documented as OG-L17-001. Found bool/int/float aliases in objective, dependencies, device availability, valve/thermal/current/core gates and orientations; fixed exact typed-state matching and malformed-toggle/orientation reset under OG-L17-002. Added versioned core-position/phase resume with strict puzzle-state/payload validation; pressure/core velocity/thermal exposure/reveal reset per shared contracts (OG-L17-003). World-space SURGE/QUIET cue remains not implemented (OG-L17-004). Original 168-line focused tests inspected; added type and resume integration regressions. Tests not executed, manual visual acceptance pending |
| `orca_game/level_eighteen.py` | 428 | reviewed | 2027-01-01: full 409-line original source and all 540 original focused assertions inspected; OG-L18-001 expanded to document the eight-state engine chain, traced light paths, four pressure domes, per-diver pressure depth, one-hop emitter/relay, basin waterline/buoyancy, three gated currents, transient recovery-gated Hadal Sovereign station and resume policy. Found bool/int aliasing in objective/progress, prerequisites, sonar, pressure fields, waterline and current gates plus bool/int coercion in toggles/orientations; added OG-L18-002, exact typed checks and fail-closed control recovery. Added regression. Tests not executed; manual acceptance pending |
| `orca_game/level_nineteen.py` | 619 | reviewed | 2027-01-01: reviewed full 562-line original adapter and focused Level 19 assertions, plus Game/resume integration. OG-L19-001 expanded for five-state rune/gate/prism route, current/gravity field, traced reflected beam/live solid occlusion, four sonar material surfaces, optional Norn's Shade sigil/plate/switch/cache gate, per-diver controls/traces and versioned resume. OG-L19-002 fixes truthy bool/int aliases in device availability, rune gate, current/gravity and renderer; invalid gate/gravity orientations fail closed. OG-L19-003 restricts shade allowlist and validates finite player/actor geometry before trace or plate mutation. Removed unused ECHO_MATERIAL_PROFILES constant. Tests added for state aliases, malformed actor geometry, allowlist and renderer. Tests not executed; manual acceptance pending |
| `orca_game/level_twenty.py` | 243 | reviewed | 2027-01-01: full 210-line original adapter and all 124 original focused assertions inspected. OG-L20-001 specifies the eleven-state route, deterministic 220 px/s weight translation and plate thresholds, two currents, western player gravity/eastern weight polarity, mirror/prism and derived beam resume. OG-L20-002 fixes bool/int aliases in objective/progress, valve/rune/plate/mirror/anchor gating, current/gravity and renderer; malformed orientations reset before advancing. OG-L20-003 explicitly records collision-aware movable weights and secondary beam collectible as not implemented. Added typed-state, renderer and resume tests. Tests not executed; manual acceptance pending |
| `orca_game/level_twenty_one.py` | 363 | reviewed | 2027-01-01: full 322-line original source and all 271 original focused assertions inspected; OG-L21-001 expanded for ten-state rune/root/wheel/aurora route, current/gravity, role occupancy, solo-only cache, active-boss weakness station and resume policy. OG-L21-002 fixes bool/int aliases in objectives, gates, anchors, wheel, roles/cache and renderer; Game now passes boss_started to sonar so station cannot be precharged. Timers/beam/duet readiness are excluded from resume and reset; OG-L21-003 records co-op duet cache opening as planned/not implemented. Added typed-state, renderer and boss resume/gating tests. Tests not executed; manual acceptance pending |

## 4 Encounters

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/enemies.py` | 1195 | reviewed | 2027-01-01: full original source and 532-line enemy encounter assertion module inspected; also reviewed walker gameplay, enemy animation-state and enemy sprite tests plus Game/pressure/minion/resume integrations. OG-ENEMY-007 added strict difficulty/update/call/pressure/projectile/minion inputs and bounded resume records with legacy field defaults; invalid AI enum/geometry now fails closed. Source/test assertions reviewed; tests and manual acceptance not run |
| `orca_game/bosses.py` | 723 | reviewed | 2027-01-01: full original BossSystem source and all 368 original focused assertions inspected; exact seven-guardian registry, hard/explorer health behavior, five attack families, seeded RNG, minion callback, nearest co-op target, shield exposure, projectile lifecycle and one-shot defeat reviewed. OG-BOSS-006 adds finite spawn/update inputs, exact vulnerability/damage types, all-edge projectile expiry and strict resume invariants including phase/health/defeat consistency and deterministic RNG fallback. Tests not executed; manual acceptance pending |
| `orca_game/predator_prey.py` | 1236 | partial | 2027-01-01: OG-ECOLOGY-005 scatter planning validates obstacle geometry and uses deterministic member-specific reachability matching; separating walls no longer cause valid points to be discarded because another member cannot reach them. Preserves prior threat-distance ordering when direct assignments suffice and reroutes only to complete a matching. OG-ECOLOGY-003 frame dispatch validates timestep, bounds, optional state mappings, relationship records and bounded obstacle/refuge rectangles even when no encounters are produced. Added focused boundary regressions. Broader module/test parity and execution remain pending |
| `orca_game/predator_prey_runtime.py` | 431 | partial | 2027-01-01: focused runtime boundary hardening added for exact schema/update inputs, bounded ecosystem fields and validated external occluders; four regressions added for invalid deltas, geometry, checkpoint schema/lifecycle and hunt-state timers. Full source/test review and execution remain pending |
| `orca_game/school_runtime.py` | 390 | partial | 2027-01-01: `scatter_school` now forwards obstacles; destination planner assigns only individually reachable safe points and rejects a school scatter atomically when no full matching exists. Reviewed bounded roster/movement/snapshot paths and authored route/resume adapter. Broader source/test parity and execution remain pending |
| `orca_game/bonus_runtime.py` | 656 | reviewed | 2027-01-02: full Echo/Convergence runtime review: stage 1–8 identity and world conversion; typed device-state prerequisites/progress; ordered interactions, plates, light-ray/occluder receiver charging, continuous movable objects, magnetic fields, current-vector cap, school route updates, sonar reveals and boss-window gates; Echo guardian rule-engine selection, nearest-diver targeting, owned projectile damage, capped update inputs and versioned resume validation/restore. Inspected all `tests/test_bonus_runtime.py` scenarios including seven Echo routes, Convergence unlock/integration, light/current/gravity, co-op targeting, exact state types and malformed input/resume records. Native/browser/visual acceptance and test execution remain pending |
| `orca_game/bonus/data.py` | 1375 | reviewed | 2027-01-01: full static-data source inspected: seven Echo guardian IDs/definitions and backdrops, all seven Echo puzzle records, finale puzzle, retained campaign source levels, world themes and campaign device maps. OG-BONUS-005..012 enumerate every stage/finale's stable identity, sequence, device types, required states, sonar/phase/weakness values and key dependency/light/field behavior. Parity module checks source freshness, all 21 device/required-state/sequence/sonar maps, source layouts, light bindings, boss tuning, phase records and Echo/Convergence puzzle data. Tests not executed. |
| `orca_game/bonus/bosses.py` | 987 | reviewed | 2027-01-01: full rule registry and guardian implementation inspected across all eight engines, lifecycle/damage/update loop, HUD and resume validator. OG-BONUS-116 adds exact per-rule top-level/nested state schemas, mandatory registered mode, bounded typed nested records/cursors, strict arena/difficulty/rule inputs, finite positive damage, capped update dt and BossApi/player-shot validation. Found/fixed pressure wake cursor schema across spent→cruise→dash, and now clear stale order/detonation cursors at new dash. Added malformed/missing/unknown state and API regressions. Tests not executed; native/browser/visual acceptance pending |
| `orca_game/bonus/levels.py` | 199 | reviewed | 2027-01-01: full builder review of exact stage/source IDs, floor candidate generation and tie-breaking, enemy/device clearance, hazard avoidance, collectible snapping, boss-floor selection, seven Echo transformations and Convergence identity; inspected all bonus level builder assertions including mutation isolation, one-way/solid geometry and invalid/narrow platform cases. Source and assertions reviewed; tests not executed |
| `orca_game/bonus/__init__.py` | 9 | reviewed | 2027-01-01: reviewed package import graph and exact `__all__` contract for level builders, guardian API and authored data; inspected regression asserting exactly the 16 documented exports and importability. Source and assertion reviewed; import/test execution not run |
| `orca_game/tide_trials.py` | 744 | reviewed | 2027-01-01: full generator, layout validator, deterministic seed/share-code logic, bounded BFS solver, independent replay and TideTrialPuzzle runtime inspected. OG-TIDE-007 adds exact DTO/proof schemas, strict date/seed agreement, solver state/depth bounds, known action records, finite positive runtime scales, capped frame delta, actor geometry and exact push/interaction types. Fixed empty-date fallback, oversized solver expansion, malformed replay, boolean push state and invalid runtime inputs. Tests not executed; native/browser/manual acceptance pending |

## 5 Persistence

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/save_data.py` | 587 | partial | 2026-12-21: PR #559 adds real calendar-date validation for Tide Trial record keys, including leap-day acceptance and impossible-date rejection; broader migration/import and persistence paths remain pending |
| `orca_game/resume_data.py` | 1094 | partial | 2027-01-01: continued review of campaign/custom snapshot validators, restore preflight, specialized ecosystem/pressure/surface/companion payloads and both desktop/browser stores. Found campaign `version` accepted `1.0` and `True` because equality alone was used; changed validation to require exact integer and added regressions. Remaining full-module/platform-path review and execution pending |
| `orca_game/save_transfer.py` | 76 | reviewed | 2027-01-01: full source review of 1 MB UTF-8 transfer bound, safe browser JSON basename, Pygbag picker/upload/download guards, desktop Tk picker cancellation/cleanup, bounded UTF-8 import and atomic temp-file/fsync/replace export cleanup. Inspected six transfer regressions covering replacement failure preservation, size/type rejection, browser filename/listener behavior and picker cancellation/cleanup. Source and assertions reviewed; tests not executed |
| `orca_game/import_transaction.py` | 125 | reviewed | 2027-01-01: full transaction and backup helper inspected. OG-PERSIST-007 adds exact argument preflight, profile-only resume-store isolation and atomic desktop backup temp+flush/fsync+replace; backup failure aborts before mutation. Resume writes/clears precede profile save; rollback attempts both changed stores and reports combined rollback errors. Added profile-only inaccessible-resume, backup replace failure/cleanup and ambiguous action tests. Tests not executed; real browser/filesystem failure paths remain pending |
| `orca_game/javascript_live_import.py` | 1534 | pending | |

## 6 Presentation and assets

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/renderer.py` | 2932 | partial | 2026-12-28: PR #564 reviews font creation/reuse in the renderer; font instances are cached by pixel size for HUD and boss-status paths. 2027-01-01: Level 19 gravity overlay and Level 20/21 device-state normalization now enforce exact typed state before drawing. Focused regressions added; broader draw-path and frame-time review remains pending | |
| `orca_game/presentation.py` | 1587 | pending | |
| `orca_game/audio.py` | 746 | partial | 2027-01-01: reviewed synthesized track tables/remixes, seasonal date window, campaign/Echo adaptive motif definitions, equal-power pan normalization, mixer-channel lazy initialization, generated tone cache, named effect/call/sonar/acoustic scheduling, boss/stage transitions, pause/mute behavior, event consumption and disposal. Existing audio tests cover track identity, motif cadence, pan and event routing; real device/browser playback and lifecycle acceptance remain pending |
| `orca_game/sprites.py` | 154 | reviewed | 2027-01-01: reviewed lazy character-sheet loading, cached load errors, frame/state resolution, palette tint cache keys, invulnerability blink and protection outline; inspected real SVG rasterization/draw coverage for all four playable characters and packaged atlas checks. Source/assertions reviewed; tests not executed |
| `orca_game/enemy_sprites.py` | 255 | reviewed | 2027-01-01: reviewed all 15 enemy types, state/phase mapping, CSS-equivalent world/difficulty colour transforms, lazy frame loading, preview/draw cache and dead-actor handling; inspected rasterization and visible-pixel coverage for all 15 types at two viewport sizes plus filter/alpha tests. Source/assertions reviewed; tests not executed |
| `orca_game/boss_sprites.py` | 180 | partial | 2027-01-01: PRs #654–#658 add per-atlas six-column metadata for Ascendant and Ruin Colossus Echo, aspect-preserving previews/draws, all-seven Echo draw coverage and explicit ambiguous-PNG rejection; remaining animation/browser visual acceptance pending |
| `orca_game/sprite_manifest.py` | 101 | reviewed | 2027-01-01: reviewed four character row/state/fallback manifests, semantic state selection and deterministic frame indexing; cross-checked packaged atlas row/frame counts and loader draw coverage. Source/assertions reviewed; tests not executed |
| `orca_game/svg_spritesheet.py` | 143 | reviewed | 2027-01-01: reviewed nested and flat SVG atlas parsing, frame-count enforcement, parent defs/style preservation, standalone viewport rasterization, no-display alpha handling and aspect-preserving centering; inspected character/enemy atlas tests. Source/assertions reviewed; tests not executed |

## 7 Custom levels

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/custom_level.py` | 4872 | pending | |
| `orca_game/custom_puzzle.py` | 3160 | partial | 2026-12-21: typed state equality, completion/progress, device transitions, sequence advancement and interaction prerequisites reviewed; PR #555 also reviews smoker runtime reset; remaining runtime behavior pending |
| `orca_game/custom_level_catalog.py` | 51 | reviewed | 2027-01-01: reviewed stable filename ordering, recovery/backup exclusion, readable invalid entries, validation warning/error presentation and missing-directory behavior; inspected catalog and custom-game isolation regressions. Source/assertions reviewed; tests not executed |

## 8 Editor

| Module | Lines | Status | Notes |
|---|---|---|---|
| `orca_game/editor/__init__.py` | 10 | reviewed | 2027-01-01: reviewed editor import wiring, inspector installer order and explicit public API; cross-checked architecture assertions for extracted methods. Source/assertions reviewed; import/tests not executed |
| `orca_game/editor/__main__.py` | 4 | reviewed | 2027-01-01: reviewed module entry point delegates to app.main only under direct module execution; source reviewed, CLI not launched |
| `orca_game/editor/accessibility.py` | 94 | reviewed | 2027-01-01: reviewed settings read/write failure handling, narration toggle, focus announcements across dialogs/menus/context/layers/inspector/palette/canvas and guarded narrator dispatch; inspected keyboard/narration acceptance tests. Source/assertions reviewed; tests not executed |
| `orca_game/editor/app.py` | 240 | pending | |
| `orca_game/editor/commands.py` | 39 | reviewed | 2027-01-01: reviewed deep-copy snapshot semantics, bounded 250-entry undo history, redo invalidation on push, redo capacity and clear behavior; inspected history regression. Source/assertions reviewed; tests not executed |
| `orca_game/editor/dialogs.py` | 335 | pending | |
| `orca_game/editor/editing.py` | 2908 | pending | |
| `orca_game/editor/events.py` | 741 | pending | |
| `orca_game/editor/geometry.py` | 412 | pending | |
| `orca_game/editor/icons.py` | 157 | pending | |
| `orca_game/editor/inspector.py` | 2068 | pending | |
| `orca_game/editor/lifecycle.py` | 95 | reviewed | 2027-01-01: reviewed frame exception capture/log/recovery, 60-second dirty autosave, error-screen controls, desktop blocking and cooperative async loops, idempotent shutdown and Pygame ownership; inspected browser-loop and editor error regressions. Source/assertions reviewed; tests not executed |
| `orca_game/editor/menus.py` | 100 | pending | |
| `orca_game/editor/model.py` | 96 | reviewed | 2027-01-01: reviewed fresh normalized document factory, stable ID allocation across top-level and nested mechanic collections, additive/toggle selection and clear semantics; inspected headless model/ID tests. Source/assertions reviewed; tests not executed |
| `orca_game/editor/palette.py` | 75 | reviewed | 2027-01-01: reviewed sprite preview fallback/cache scaling, global search with de-duplication, category-specific mechanic grouping and keyboard cycling/scroll visibility; inspected editor palette search and icon-failure acceptance tests. Source/assertions reviewed; tests not executed |
| `orca_game/editor/predator_prey_inspector.py` | 140 | pending | |
| `orca_game/editor/recovery.py` | 113 | reviewed | 2027-01-01: reviewed deterministic per-document recovery paths, hidden autosave naming, bounded-age cleanup, exact JSON recovery preserving absent optional keys and optional mechanics snapshots, source-path restoration and dirty-state behavior; related recovery handoff/tests inspected, but all corruption/age/path edge cases remain candidates for additional tests. Source reviewed; tests not executed |
| `orca_game/editor/rendering.py` | 1173 | pending | |
| `orca_game/editor/shared.py` | 104 | pending | |
| `orca_game/editor/typed_collections.py` | 1168 | pending | |
| `orca_game/editor/validation_panel.py` | 18 | reviewed | 2027-01-01: reviewed bounded visible issue selection, severity classification and compact labels; inspected pure helper assertions. Source/assertions reviewed; tests not executed |
| `orca_game/editor/widgets.py` | 14 | reviewed | 2027-01-01: reviewed UI scale clamping and stable selected-item window calculation; inspected pure helper bounds/window assertions. Source/assertions reviewed; tests not executed |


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


## Full merged-fix audit index (2026-12-18–2027-01-01)

This index supplements the module rows above. It records the merged changes reviewed for requirements reconciliation; it does not mark untouched modules as fully reviewed and does not imply tests passed.

| PR range | Main contracts / modules | Requirements reconciliation |
|---|---|---|
| #455–#456 | `javascript_live_import.py`, Echo puzzle clocks, enemy/boss projectiles, serializers | Validated Echo 3/6 phase cursor restoration; preserve hostile projectile source identity and conservative legacy fallback. |
| #457–#464 | `hud.py`, `environment.py`, rendering, presentation, editor/browser loop, CI | Next-life HUD meter; trench lighting; enemy/guardian and presentation regression guards; repeatable desktop/browser acceptance; Pygbag packaging job; browser editor route and cooperative yielding. |
| #465–#467, #471 | `game.py`, `environment.py`, save migration, editor acceptance | Test-report-driven environment/save corrections; all 21 campaign levels receive editor import/validate/round-trip/runtime smoke coverage. |
| #468–#480 | `editor/`, `level_six.py`, collision, campaign content | Browser editor launch, Level 6 boss weak-point feedback and arena route, movable-object swept collision, editor native-profile selection, profile restore cheat handling and authored Sunken Ruins ambience/content. |
| #481–#547 | Campaign content, Explorer, Tide-memory, world map, custom puzzle/device state, co-op and input | Review PR descriptions and parity records for authored flora/fish, peaceful Explorer mode, Tide-memory pools, difficulty-specific map clears/save v14, strict typed custom device gates, co-op input lifecycle, puzzle restart/checkpoint recovery and editor authoring. |
| #548–#560 | `game.py`, `custom_level.py`, `custom_puzzle.py`, `moving_platforms.py`, `save_data.py`, `world.py` | Typed state equality, co-op/input cleanup, checkpoint resets, Tide Trial real-date validation and pickup hazard-band placement; PR #557 was superseded by #558. |
| #561 | Project requirements, review ledger, parity runbook, README | Consolidates the #548–#560 runtime/validation contracts; PR #557 explicitly recorded as closed without merge. |
| #562–#565 | `audio.py`, `world.py`, `renderer.py`, documentation index | Seasonal local-date soundtrack; pickup hazard reference correction; font cache; docs index and requirement/ledger synchronization. |
| #566–#573 | `boss_sprites.py`, custom runtime, audio/editor, `editor/` | Seven campaign guardian PNG coverage; atlas grid corrections and compatibility fixes; music selection without initialized mixer; unique tide-pool IDs, precise dragging and complete Tab traversal. |
| #574–#579 | `world.py`, campaign catalogue, pickup geometry | Explicit level builder registry, campaign validation, floor IDs, Level 6 intentional geometry divergence, nested mutability contract and floor helper tuple compatibility. |
| #580–#611 | `game.py`, puzzle runtimes, boss arenas, calls, pressure emitters, review findings | Game constructor/score/message/beam/seedshot/sonar/co-op contracts; Tide Trial isolation; puzzle capability/registry dispatch replaces numeric level branches; GAM-001 closed in #611. |
| #612–#623 | `game.py`, environmental transitions | Extract pressure/breath setup, movement/boss/puzzle/custom-environment/pressure phases, validation/commit helpers and runtime initialization; preserve simulation order; GAM-014 method-size finding closed in #623. |
| #624–#629 | Boss Mode, save data, boss assets and workflows | Standalone Boss Mode, 15 standard/alternate/Convergence entries, independent defeated-state persistence, repeatable alternate-boss PNG rasterization and validation workflow. |
| #630–#644 | `app.py`, `AppController`, save transfer, controls, narration | App save/import/export/shortcut/timing/narration contracts; save backups/confirmation; staged AppController extraction completed in #643; APP-001/APP-003 resolved and review index synchronized. |
| #645–#648 | `game.py`, `puzzle.py`, `level_thirteen.py`, editor/tests | Report-driven regression corrections; shared breath ownership; restored five Level 13 breathing holes and authored tuning. |
| #649–#653 | `campaign.py`, `world_map.py`, CI benchmark | Canonical catalogue, shared draw/hit geometry, nearest-node selection, cache/accessibility/locked feedback and <3 ms/frame CI benchmark gate; WMP-002 remains pending until measured. |
| #654–#658 | `boss_sprites.py`, boss assets | Correct 6×6 atlases, aspect-preserving previews/drawing, all-seven Echo visible-draw tests and deterministic PNG discovery. |
| #659 | Requirements and agent guidance | First synchronization of recent requirements; this audit expands it to the full two-week window. |

### Review boundary

The source review ledger remains a module-by-module reading plan. This PR records the merged change inventory and the requirements implied by those changes; it does not change `pending` modules to `reviewed` without a source-and-test review. In particular, editor internals, level runtimes and remaining partial game/world modules still require their normal first-pending-row review.


## File-level requirements traceability

[`FILE_REQUIREMENTS_AUDIT.md`](FILE_REQUIREMENTS_AUDIT.md) now inventories all 100 tracked Python implementation/entry-point/tool/review files, all 101 Python test modules and all 97 non-Python tracked artifacts with per-file requirement rows. This is still not proof that every source line, assertion or binary asset has been independently validated. This is a requirements coverage inventory, not a source-review completion status: existing `pending`/`partial` states remain authoritative, and tests/manual acceptance are not implied.


### Resolved cross-file asset-generation finding — PR #669
- The alternate-boss generator now declares dimensions, frame columns and SVG-authority per variant. Coral Warden Ascendant and Ruin Colossus Echo custom six-column PNGs are preserved and validated; five SVG-authoritative four-column variants are rendered at their own declared dimensions. Regression tests cover custom-atlas preservation, ambiguous candidates, wrong SVG/output dimensions, alpha and runtime metadata parity. The PR was merged without local test execution or visual asset acceptance; those evidence gates remain pending.


## Requirements-first follow-up findings — candidate branch

- Echo/Convergence runtime requirements were expanded in `orca_game/bonus/AGENTS.md` to cover the Pygame stage/puzzle/encounter adapter (OG-BONUS-112), including world identity, device prerequisites, interaction radius, light/receiver charging, phase/current gates, nearest-diver targeting, both-diver projectile collision and stage/difficulty-bound RNG resume validation.
- Added approved OG-BONUS-113 before implementation after source inspection found Python bool/int equality in Echo puzzle progress, device prerequisites, linked plates, magnetic fields and current/phase gates. The adapter now enforces type-and-value equality at each of those boundaries; focused assertions were added. Source review remains pending and tests are not executed, so no review status was promoted.
- UI contracts OG-UI-005..015 were added after inspecting presentation state transitions and their tests. These cover title navigation, badge/Echo/Convergence unlocks, campaign records/Orcalord, journal, profile, options/controls/touch, custom catalogue, Tide records, Boss Mode, reduced motion and GTA6 unlock behavior.
