# Pygame Level Editor — Implementation Handoff

- Current branch: `feature/pygame-editor-search-focus-indicator`; previous file-browser/draw-order, context-menu and palette-navigation phases are on `main`.
- Predecessor: [PR #274](https://github.com/arminkazim7/orcagame/pull/274), merged to `main`.
- Scope: continuation of the Pygame-only editor feature in `ports/pygame/LEVEL_EDITOR_AGENT_BRIEF.md`. Runtime/editor changes remain inside `ports/pygame/`; this handoff is the only required repository-level document.
- New work in this follow-up:
  - `ports/pygame/orca_game/app.py` and `main.py`: `py main.py --level path.orcalevel.json` starts the custom level through the normal Game/Renderer loop. Custom mode skips campaign `Presentation.observe`, campaign progression writes, resume writes/clears, and save import/export; F1–F21 campaign jumps are disabled during the custom run.
  - `ports/pygame/orca_game/editor/app.py`: F5/Shift+F5 play-test using the real `Game` and `Renderer` in the same window, returning to the editor without replacing the document/camera/selection/undo state; import authored levels 1–21; open-file list; basic keyboard property editing, copy/cut/paste/duplicate, nudge/cycle, validation panel toggle, help overlay and periodic recovery autosave.
  - `ports/pygame/orca_game/editor/icons.py`: procedural palette icon generation with no new binary assets or SVG dependency.
  - `ports/pygame/orca_game/custom_level.py`: boss arena validation now uses the selected `BOSS_DEFINITIONS[id].width`, rather than one fixed width threshold; unsupported boss + `defeat_boss` is an error.
  - `ports/pygame/orca_game/custom_puzzle.py`: a `defeat_all_enemies` objective with no authored enemies starts complete.
  - Tests cover custom objective completion, boss arena start/defeat gating, campaign-save default immutability and boss-specific arena width.
  - Added `examples/guardian_arena.orcalevel.json` and `examples/enemy_showcase.orcalevel.json`; updated `LEVEL_EDITOR.md`, `README.md`, and autosave ignore patterns.
- Compatibility and engine audit:
  - Reserved custom level number remains `0`; authored levels 1–21 keep `EnemySpawnPoint.enemy_type=None` and the existing random/difficulty spawn path.
  - A source scan of `game.py` checked explicit `level_number ==`, `world.number ==`, and `world.number in (...)` branches in construction and the simulation methods. The custom sentinel does not match the authored branches for levels 1–21, level 18 pressure depth, level 19 shade systems, level 14 floes, or authored puzzle updates; it falls through to the generic puzzle update. This was a targeted source audit, not a proof of every indirect level-number dependency in the full codebase.
  - Custom play bypasses campaign progress observation and persistence in the desktop app. The custom runtime can still collect in-memory items and populate transient game state; it is not connected to the atlas or campaign stores.
  - No JavaScript port, root/shared implementation, authored campaign level function, Echo/Convergence definition, enemy AI or boss definition was changed.
- Verification:
  - Added unit tests for custom objective and boss lifecycle plus save-default immutability. Added example files.
  - The tests, compile check and desktop interaction have **not yet been run in this execution environment**. The follow-up PR must be checked by GitHub Actions; no passing result is claimed here.
  - Manual Windows/macOS/Linux play-test, SVG sprite failure paths, resizing, screen-reader output, and a complete keyboard-only acceptance pass remain unverified.
- Current UX phase work (merged in PR #280 after PR #275):
  - `editor/app.py`: category palette groups with text filtering, delayed palette tooltips, Pan/Erase tools, cursor-anchored zoom and vertical camera scrolling, drag-box selection including start/exit/boss markers, drag-to-size platform/hazard/exit placement, eight resize handles and a 5-degree platform rotation handle (Shift disables snapping), multi-selection alignment/distribution buttons, editable object and level inspector fields, validation-click navigation, mini-map click-to-navigate, platform/enemy/jump/camera/boss overlays, right-click context menus, keyboard/mouse File/Edit/View/Level/Play/Help menus, dirty Save/Discard/Cancel prompts, file browser rename/delete, per-document autosave files with a multi-document recovery chooser, and a one-click boss arena platform repair.
  - `enemy_sprites.py` and `boss_sprites.py`: expose idle-frame preview surfaces; the editor uses source enemy/guardian artwork when the SVG renderer is available and falls back to procedural glyphs otherwise.
  - `tests/test_custom_level.py`: adds headless coverage for palette group filtering, alignment/distribution, drag rectangle placement, theme/objective property editing, box selection and resize handles. The follow-up adds per-document autosave identity/recovery selection and boss arena quick-fix tests.
  - `LEVEL_EDITOR.md`: documents the new controls and states the remaining gaps.
- Verification status for the previous UX phase: no local test or compile run was performed in this execution environment. PR #280 was merged; desktop keyboard/mouse acceptance and dirty-prompt/file-browser round trips still need hands-on testing.
- Current inspector-controls phase:
  - `editor/app.py`: inline inspector widgets for booleans, numeric +/- and drag scrubbing, enum dropdowns, colour swatches, keyboard focus and Tab/arrow/Space/Enter navigation; UI scale is adjustable and persisted in `custom_levels/.editor-settings.json`. The file browser displays cached level thumbnails and supports deleting selected recovery copies after confirmation.
  - `tests/test_custom_level.py`: tests native inspector typing, numeric scrubbing, enum popup keyboard selection and UI-scale persistence.
  - `LEVEL_EDITOR.md`: documents inspector controls and UI-scale shortcuts.
- Verification status for inspector-controls phase: no local test or compile run was performed here. PR #284 was merged; manual cross-platform acceptance and keyboard-only checks remain outstanding.
- Current file-browser/draw-order phase:
  - `editor/app.py`: cached level thumbnails in the Open browser, per-recovery deletion with confirmation, age-based cleanup of recovery copies older than 30 days, a draggable Draw order panel, and Ctrl+Up/Down reordering within a category.
  - `tests/test_custom_level.py`: covers thumbnail rendering/cache, recovery deletion/cleanup, and object draw-order movement.
  - `LEVEL_EDITOR.md`: documents F9 draw-order panel and recovery management shortcuts.
- Verification status for this phase: no local test or compile run has been performed here. GitHub Actions must pass before the branch is considered green. Manual cross-platform acceptance remains outstanding.
- Draw-order keyboard/context follow-up on this branch:
  - `editor/app.py`: PageUp/PageDown moves the selection one step through its category draw order; the context menu offers Duplicate, Delete, Bring to front, Send to back, Move forward, Move backward and Properties. Multi-selection keeps relative order and selection indices are recalculated after movement.
  - `tests/test_custom_level.py`: adds headless coverage for stable multi-selection reordering in all four directions, the complete context-menu action list, and boundary moves remaining clean no-ops.
  - `LEVEL_EDITOR.md`: documents the new shortcuts and context actions.
  - Verification for this branch: not run in this execution environment; no passing test or compile result is claimed.
- Current keyboard-accessibility follow-up on this branch:
  - `editor/app.py`: number keys 1–8 select a palette group and its first tool; [ / ] cycle the active group's filtered palette items, keep the focused item visible, and draw a high-contrast focus outline around it. Enter places the armed tool at the keyboard cursor position.
  - `tests/test_custom_level.py`: adds a headless palette navigation/wraparound regression test.
  - `LEVEL_EDITOR.md` and the F1 help overlay document the revised keyboard navigation.
  - Verification for this follow-up: not run in this execution environment; no passing test or compile result is claimed.
- Still outstanding against the full brief:
  - Mouse drag-reordering across draw-order categories and complete keyboard-only focus coverage across all widgets.
  - Palette category tabs are now keyboard-grouped and searchable; full per-element icon semantics remain incomplete.
  - Complete keyboard-only coverage and focus rings across every widget; richer native colour/dropdown controls.
  - Recovery-history indexing and additional overlay refinements.
  - Full campaign save isolation test with instrumented stores, comprehensive golden spawn snapshots for all 21 levels, complete level-number branch audit, and manual play-test round-trip.
- Future work (out of v1 per the agent brief): currents, water volumes, pressure domes, surface/breath zones, light beams, movable objects, ice floes, puzzle devices/sequences, bespoke per-level boss rules, Echo/Convergence stages, co-op-specific placement, multi-level packs and web-build sharing.
- Run locally from `ports/pygame/`:
  - `py -m pip install -e ".[test]"`
  - `py -m compileall -q orca_game`
  - `py -m pytest`
  - `py -m orca_game.editor`
  - `py main.py --level examples/guardian_arena.orcalevel.json`

- Current palette-search focus refinement on this branch:
  - `ports/pygame/orca_game/editor/app.py`: focused palette search now has a high-contrast outline, visible caret and a focused empty-state prompt; inactive search retains a subdued outline.
  - `ports/pygame/LEVEL_EDITOR.md`: documents the visible focus treatment.
  - Verification: tests, compile check and desktop rendering have not been run for this change; no passing result is claimed.

- Current draw-order panel keyboard-accessibility phase:
  - `ports/pygame/orca_game/editor/app.py`: F9 opens the draw-order panel with the first row focused; Up/Down navigates with wraparound and scrolls focused rows into view; Enter selects the focused object; Esc closes the panel, including when there are no drawable rows. A high-contrast outline identifies the focused row, and clicking a row transfers keyboard focus to it.
  - `ports/pygame/tests/test_custom_level.py`: covers focus wraparound, activation/selection and empty-list handling.
  - `ports/pygame/LEVEL_EDITOR.md`: documents the keyboard workflow.
  - Verification: tests, compile check and desktop interaction have not been run for this phase; no passing result is claimed.


## WP-5 — In-game custom-level discovery and launch

- Added `orca_game/custom_level_catalog.py` to scan `custom_levels/*.orcalevel.json` in stable filename order, validate each file, and retain malformed/invalid entries as visible catalog rows. Autosave, recovery and backup artifacts are excluded.
- Added a title-screen **Custom Levels** entry and U shortcut, plus U and a footer target on the Expedition Atlas. The catalog shows level name, author, validation status and a validation detail. Up/Down selects, Enter requests a valid level, and Esc returns to the opening title/atlas.
- The game app now loads selected catalog entries into the custom runtime. Custom runs return to the catalog from the pause Menu action or custom victory screen. The existing `--level` command-line launch remains supported.
- Campaign progress and resume persistence now pass through custom-mode guards. Added recording-store tests to verify that those persistence helpers make no writes during custom play.
- Added `tests/test_custom_level_catalog.py` and `tests/test_custom_level_presentation.py` for catalog scanning, invalid-file handling, launch validation, title/atlas navigation, selection, return, screen drawing and save isolation.
- Updated `LEVEL_EDITOR.md` and the Pygame README with the in-game workflow.
- Verification: automated tests, compile check and desktop run have **not** been executed in this environment; no passing result is claimed. CI and manual desktop acceptance remain required.


## WP-9 — Documentation, examples and handoff (2026-12-13)

- WP-8 was merged to `main` via [PR #334](https://github.com/arminkazim7/orcagame/pull/334) before this work began.
- `ports/pygame/LEVEL_EDITOR.md` now labels itself as an implementation/control reference rather than a platform acceptance report; records explicit verification status for Windows, macOS, Linux/headless, Pygbag/web and screen readers; replaces the former "Current limitations" list with a pointer to §16 of `LEVEL_EDITOR_AGENT_BRIEF.md`; and links the example files.
- Added `ports/pygame/examples/ruin_colossus_arena.orcalevel.json`, a second boss example using the Ruin Colossus.
- Added `ports/pygame/examples/switchgate_reef.orcalevel.json`, an example of the WP-8 `complete_devices` objective and interactive puzzle switch.
- Updated `LEVEL_EDITOR_KEYBOARD_ONLY.md` to say the corresponding automated regression test exists but was not run for this handoff. This preserves the walkthrough while avoiding an unsupported pass claim.
- Updated §13 and the WP-9 note in `LEVEL_EDITOR_AGENT_BRIEF.md` with the current example inventory and the rule that additional mechanic-family examples accompany actual schema/editor/runtime support.

### Exact verification counts for this WP-9 handoff

| Check | Executed | Passed | Failed | Status |
|---|---:|---:|---:|---|
| Python compileall | 0 files | 0 | 0 | Not run |
| `tests/test_custom_level.py` | 0 tests | 0 | 0 | Not run |
| Remaining Pygame pytest suite | 0 tests | 0 | 0 | Not run |
| Keyboard-only walkthrough test | 0 tests | 0 | 0 | Not run |
| Headless editor/game smoke | 0 runs | 0 | 0 | Not run |
| 21-level campaign import/runtime smoke | 0 levels | 0 | 0 | Not run |
| Windows/macOS/Linux desktop manual checks | 0 sessions | 0 | 0 | Not run |
| Pygbag/web browser checks | 0 sessions | 0 | 0 | Not run |
| Screen-reader checks | 0 sessions | 0 | 0 | Not run |

These are exact counts for this handoff's execution environment, not claims about the repository's overall test inventory. The brief's §20 figures (122 editor/custom tests and 888 other tests, with 5 and 12 failures respectively) are historical results from an earlier commit and are not a current baseline. No passing result is claimed here.

### Remaining unverified

- Install/build and run the complete Pygame test suite; publish actual counts from the resulting JUnit report.
- Run compile/import and the §20 headless smoke scripts, including all 21 campaign imports.
- Manually test desktop interactions on Windows, macOS and Linux.
- Build and play-test Pygbag/web.
- Verify keyboard navigation and any available screen-reader/assistive-technology integration.
- Add example levels for each additional mechanic family as its typed schema, editor workflow, validation and runtime support are delivered. The new Switchgate example covers only WP-8's required-device objective.

## WP-7 — Engine hardening and regression guarantees

- Added `tests/test_wp7_engine_hardening.py` to compare WalkerSystem spawn records against the pre-editor commit `c7e7712` for all 21 campaign levels on easy and hard. The comparison includes type, x/y and patrol bounds; CI fetches full Git history so the baseline worktree can be created.
- Pinned the complete level-number equality inventory across `orca_game/` and the exact `game.py` branch counts. The only zero-number comparison is the intentional custom-enemy placement branch in `enemies.py`; campaign equality branches compare against authored level numbers 1–21 and therefore do not match custom level number 0. A new matching comparison fails the inventory test until explicitly audited.
- Custom-mode persistence guards are covered at three layers: direct progress/resume/import helper tests, an App-loop integration test using recording progress and resume stores (including attempted Ctrl+I/Ctrl+E), and the editor F5 play-test smoke test. The campaign progress store may be read to initialize preferences, but no progress, badge, journal, import or resume writes are permitted during custom play.
- Boss trigger contract: for `reach_exit`, the boss appears when the player reaches the left edge of the boss arena; for `defeat_boss`, the same arena-entry condition applies without a prior objective prerequisite; for `collect_all_badges`, `collect_n`, and `defeat_all_enemies`, all objective prerequisites must be met before arena entry can spawn the boss. A boss level cannot complete until the boss is defeated and its objective is complete.
- Added a trigger-boundary regression for `reach_exit` and `defeat_boss`, alongside parametrized boss-completion coverage for all five objectives.
- Verification in this handoff: source changes and tests were committed to the WP-7 branch, but this editing environment cannot execute the Pygame checkout or pytest. Local executed/passed/failed counts are therefore 0/0/0. The GitHub Actions run on the WP-7 pull request is the required runtime verification; no passing result is claimed here.


## Light-network inspector controls (2026-12-13)

- Replaced the single whole-network JSON inspector row with native numeric controls for `maxBounces` and `maxSegments`, enforcing the same documented bounds as the level validator (0–32 and 1–128).
- Split the optical component arrays into independent source, mirror, receiver and obstacle JSON-array fields. Each field validates that it contains an array of objects before mutating the document, so editing one component family no longer requires replacing the entire network.
- Updated `ports/pygame/tests/test_custom_level.py` to cover native control types, numeric bounds, successful collection updates and malformed collection rejection.
- Updated `ports/pygame/LEVEL_EDITOR.md` to describe the controls and explicitly state that canvas placement/visual optical editing remain future work.
- Files changed: `ports/pygame/orca_game/editor/app.py`, `ports/pygame/tests/test_custom_level.py`, `ports/pygame/LEVEL_EDITOR.md`, and this handoff. No public runtime API or save-format version change.
- Tests actually executed: none. This environment has GitHub source editing but no local Pygame checkout/test runner; compileall, focused pytest, full pytest, headless smoke and desktop acceptance are not run. CI status must be checked on the PR head before merge.
- Status: implemented, untested. The array members remain JSON-text edited and optical elements are not yet placeable/movable on the canvas.


## Canvas light-source authoring (2026-12-13)

- Added a Light source palette tool. Canvas click creates a source record in the typed `light_network.sources` collection with a unique ID, origin, default direction, range, color and hazard defaults.
- Added a visible direction/range guide and selected-state marker. Source markers participate in hit testing, selection bounds, drag movement, keyboard nudging and the ordinary Delete workflow.
- Added regression coverage for placement, selection, bounds, nudging and deletion.
- Updated `ports/pygame/LEVEL_EDITOR.md`. This remains a source-only authoring slice: mirror/receiver placement, source direction handles, beam tracing preview, multi-select transforms, layer panel integration and clipboard duplication remain future work.
- Tests actually executed: none; this environment does not provide a local Pygame checkout/test runner. CI and desktop acceptance are required before merge.


## Canvas light-mirror and receiver authoring (2026-12-13)

- Added Light mirror and Light receiver palette tools to the mechanics group. Placement creates the matching optical-network record and a linked editable puzzle-device record, satisfying the validator's required device reference.
- Mirrors use `deviceId`, a default radius and a non-zero horizontal normal; receivers use their linked device ID and a default radius.
- Added distinct canvas glyphs, hit testing, selection bounds, drag movement and keyboard nudging. Moving an optical component keeps its linked puzzle-device coordinates synchronized.
- Deleting a mirror or receiver removes its linked puzzle-device record; deleting a referenced puzzle device recognizes mirror and receiver references and offers the existing detach workflow.
- Added a regression test covering both placements, schema validation, selection, movement, linked coordinates and deletion. Updated the editor guide.
- Remaining optical authoring gaps: mirror-normal manipulation handles, ray-tracing preview, and broader layer/clipboard integration.
- Tests actually executed: none. This environment has GitHub source editing but no local Pygame checkout/test runner. CI and desktop acceptance must be checked on the PR head; no passing result is claimed.


## 2026-12-13 — RW-4 breath and pressure profile import

- Branch: `phase-2/rw4-breath-pressure-import`
- Extracted Level 13 underwater breath zone, five authored air pockets and air-budget tuning into `breath_profile`.
- Extracted Level 16's state-gated sponge-gallery pressure field into a fields-only `pressure_profile` (no fabricated crush-depth zone).
- Extracted Level 18's authored pressure zone, four conditional domes, two directional fields, and pressure-coil emitter / crossflow relay network.
- Extended profile validation for fields-only profiles and bounded emitter/relay records; custom runtime now instantiates and executes these systems.
- Added campaign-import, validation, JSON round-trip and runtime regression coverage.
- Tests have not been run in this environment; do not treat this handoff as a passing test report.


## 2026-12-14 — Checkpoint support validation

- Added an advisory validation warning for checkpoint collectibles that have no supporting platform top within 80 px below the marker. Solid and one-way platforms both count as support; this is a warning, not a structural error, so play-testing remains possible.
- Confirmed the existing same-height platform-gap warning is already present; added positive/negative threshold coverage alongside the new checkpoint checks.
- Added tests for unsupported checkpoints, valid support above solid and one-way platforms, and validation-panel navigation to the checkpoint collectible. The gap warning test also verifies the issue points to the second platform for click-to-select navigation.
- Updated `LEVEL_EDITOR.md` and `LEVEL_EDITOR_AGENT_BRIEF.md`.
- Verification: tests and compile checks have not been run in this environment. No passing result is claimed.


## 2026-12-14 — RW-3 / RW-4 parity regression follow-up

- Branch: `feature/pygame-editor-rw3-rw4-completion`, based on `main` at `c6b5021fa9e8ed084e77e4193a249f32e9b570ae`.
- RW-3's light-network runtime, source/mirror/receiver canvas tools, bounded ray preview and state-indexed mirror-normal handles were already present in the current implementation. Corrected the user guide, which still incorrectly described the preview and mirror handles as future work.
- RW-4's campaign importer and custom runtime were already present for Level 13 breath, Level 16 gated pressure fields and Level 18 crush-depth/dome/field/emitter-relay profiles. Documented the current editor boundary accurately: profile editing is inspector-based and does not yet have dedicated canvas palette tools.
- Added a campaign-versus-imported-custom runtime parity regression for Level 13 breath-system geometry and responses, and Level 18 pressure-zone/dome geometry and responses, including save-format round-trip.
- Verification in this source-editing environment: tests and compile checks have not been executed. The new parity tests are not claimed as passing; GitHub Actions on this branch must establish the result. Desktop/browser acceptance remains separate and unverified.


## WP-6 — Custom surface-profile runtime coverage (2026-12-14)

- Follow-up branch: `feature/pygame-editor-rw6-surface-profiles`.
- Audited the current implementation before changing code. The Surface profile and Surface opening palette tools, profile inspector fields, JSON validation, `SurfaceProfile` conversion, custom-game `SurfaceSystem` integration and derived `BreathSystem` were already present on `main`; the brief and user guide had stale statements saying otherwise.
- Added a custom-runtime regression in `ports/pygame/tests/test_custom_level.py`. It round-trips a custom surface profile, verifies the waterline-derived breath zone and opening-derived refill pocket, checks that air drains outside the pocket, and exercises both a successful breach through an authored opening and collision with solid ice.
- Added editor regression coverage for placing a surface profile/opening and editing the waterline and opening JSON through the inspector, including rejection of malformed JSON without replacing the existing openings.
- Updated `ports/pygame/LEVEL_EDITOR.md` and this agent brief to describe the actual palette, inspector and runtime behaviour. Updated RW-1's status: the Level 5 subset assertion is already fixed and the obsolete scripts are absent; making the Pygame check required still needs repository-administrator branch-protection access.
- Verification: the new tests have **not** been run in this editing environment. No passing result is claimed. GitHub Actions must run against the PR head before RW-6 is marked green. Desktop and Pygbag/browser acceptance remain separate outstanding checks.


## RW-8 — editor application modularization

- Branch: `refactor/pygame-editor-rw8-modular-app`.
- `ports/pygame/orca_game/editor/app.py` is reduced from 3,848 lines on the inspected branch baseline to fewer than 1,000 lines. It remains the public `Editor` composition root and event-loop shell.
- Extracted controller modules:
  - `rendering.py`: canvas/world, help, thumbnail and error rendering.
  - `inspector.py`: property editing, inspector navigation, layer ordering and panel rendering.
  - `dialogs.py`: text entry, campaign import and modal dialogs.
  - `menus.py`: menu/context actions and UI-scale settings.
  - `editing.py`: file workflows, play-test, selection operations, placement, resize and reference-safe deletion.
  - `shared.py`: common imports/constants/palette definitions used by the shell and mixins; mixins do not import the partially initialized `app.py`.
- Existing `Editor` method names remain available through mixin inheritance; `Editor` continues to be imported from `orca_game.editor.app`.
- Added architecture assertions for the size budget and ownership of representative methods. Updated the architecture note and agent brief.
- Verification: tests, compile check and desktop interaction have **not** been run in this execution environment. CI must verify the PR head; no passing result is claimed. Manual platform, resize/high-DPI, keyboard-only and Pygbag acceptance remain outstanding.


## 2026-12-14 — RW-9 permanent editor interaction fuzz test

- Branch: `test/pygame-editor-rw9-seeded-fuzz`, based on current `main`.
- Added `ports/pygame/tests/test_editor_fuzz.py`: eight fixed random seeds, 30 events per seed (240 events total).
- The test constructs the real window-backed `Editor` using the existing `make_editor` fixture under SDL's dummy video driver. It generates mouse movement, mouse button down/up, wheel, keyboard down/up and text-input events.
- It calls `Editor.handle(event)` and `Editor.draw()` after each generated event. It intentionally does not use `Editor.run()`, whose production exception guard turns crashes into a recoverable error screen; direct calls ensure unexpected exceptions fail pytest.
- The generator avoids quit, play-test and save/open shortcuts so the fuzz test does not start a nested game or write user level files. It resets any recovery modal on each fresh editor to keep the initial state deterministic.
- Updated the agent brief and editor architecture/user documentation with the test scope and invocation.
- Verification: the GitHub source-editing environment does not provide the checkout's Pygame runtime or pytest runner. The test has **not** been executed here; no pass count is claimed. CI on the PR head must establish the result. Manual desktop/browser/assistive-technology acceptance remains part of RW-10.


## 2026-12-14 — RW-10 editor acceptance automation

- Branch: `test/pygame-editor-rw10-acceptance`, based on current `main`.
- Added `ports/pygame/tests/test_editor_acceptance.py`:
  - Draws the real editor at 960×540, 1280×720, 1920×1080 and 2560×1440 after applying resizable display sizes and a synthetic resize event. The largest sizes stress a 2× logical framebuffer, but do not validate physical monitor DPI.
  - Exercises both UI-scale clamps (0.75 and 1.25) and persisted settings.
  - Forces enemy and guardian sprite preview loaders to fail and asserts every palette entry still returns a non-empty procedural icon.
- Added `.github/workflows/editor-acceptance.yml`:
  - Headless editor acceptance, keyboard-only walkthrough, architecture, interaction fuzz and narration-adapter tests on Ubuntu, Windows and macOS runners using SDL dummy drivers.
  - Pygbag package build on Ubuntu and artifact upload of `build/web/`.
- Existing coverage audited:
  - Keyboard-only authoring, validation, save/reload and custom-runtime construction: `tests/test_editor_accessibility.py`.
  - UI-scale persistence/upper clamp: existing `tests/test_custom_level.py`; new acceptance test adds the lower clamp.
  - Narrator adapter routes: `tests/test_narration.py` mocks desktop screen-reader output, desktop system-speech fallback and browser Web Speech. These tests do not represent a physical screen-reader/browser session.
- Documentation correction: the game front end does have optional narration adapters (`accessible-output3`, `pyttsx3`, browser Web Speech), but the standalone level editor currently does not announce palette focus, selection, inspector or menu navigation. Editor-specific assistive-technology acceptance remains open.
- Verification limits: this source-editing environment does not contain the Pygame checkout or Pygame/Pygbag packages; the test suite, OS matrix and Pygbag build have not run here. No pass count is claimed. The CI jobs will provide automated OS-specific headless evidence after the PR is opened.
- Still requires real human sessions: Windows/macOS/Linux desktop resize and physical HiDPI; keyboard-only use without synthetic events; actual supported screen-reader output; and launching/playing the built web package in a browser. A headless CI run or successful Pygbag build must not be reported as completion of those manual checks.

## 2026-12-14 — RW-5 campaign mechanic parity follow-up

- Branch: `feature/pygame-editor-rw5-completion`, based on current `main` after PR #168.
- Corrected the Level 10 importer: the companion export was behind a duplicate `elif level_number == 10` in the current-zone chain and could never execute. The imported Kelp sprite companion now has a reachable configuration and authored task.
- Added the legacy Level 1 sonar-triggered Coral Warden weakness window to the imported boss-station profile. Objective inspector controls show station settings even when the objective type is `complete_devices`. The current RW-5 follow-up extends import/runtime coverage to all seven guardians and adds a dedicated canvas authoring marker; see the 2026-12-14 boss-station follow-up below.
- Exported Level 21's Player 1 dawn and Player 2 dusk role stations as actor-slot-specific diver plates, including centre-point occupancy, and exported the solo-release/cache device contract. The generic custom puzzle now evaluates two-diver duet occupancy and solo fallback using the same activation rule as `LevelTwentyOnePuzzle`.
- Added Level 7's optional acoustic-memory chamber and console profile to campaign import. The custom puzzle now records bounded sonar pulses, respects chamber bounds, echo materials, the absorbing wall and attenuation, replays at the authored interval, checks the required stone/hollow surfaces and distinct-origin spacing, then reveals the optional cache. The cache is imported as a non-required puzzle device so it can be interacted with after reveal. A custom-level overlay displays the chamber, required surfaces, console, pulse positions and replay wave. The objective inspector exposes chamber/console geometry, pulse/replay/reveal parameters, the reveal device and required surface IDs; updates use the editor undo path.
- Added a Kelp Field palette tool. It links new fields to a puzzle device, supports canvas selection, resizing and inspector reference changes, draws a live growth/controller overlay, and treats the linked `device_id` as a reference when deleting devices. The existing generic custom kelp growth/entanglement simulation was already wired into `Game` and was retained.
- Added regressions for campaign/custom current parity (L1), echo return parity (L9), gravity response parity (L19), acoustic-memory capture/replay/reveal parity (L7), companion task import (L10), role/duet and solo-release occupancy (L21), Kelp runtime/editor authoring, acoustic inspector edit/undo, and authored/custom sonar boss vulnerability (L1, L3, L9, L21).
- Updated `LEVEL_EDITOR_AGENT_BRIEF.md` coverage and `LEVEL_EDITOR.md` authoring guidance. The five-point RW-5 definition of done is deliberately **not** marked complete.
- Remaining gaps after this follow-up:
  - The Pygame authored campaign puzzle data has no explicit predator/prey roster/relationship definition to import. The existing `predator_prey.py` module supplies validated targeting/steering primitives but is not a complete in-game authored predator/prey runtime.
  - Full scripted campaign/custom parity is still needed for Level 14 floe physics, Level 19 Norn's Shade trace/plate playback, and all school/companion levels. Current tests cover selected family representatives, not the complete authored inventory.
  - No dedicated mechanic-family example levels have been added for the newly supported systems.
  - The standalone native editor/browser/assistive-technology manual acceptance requirements are separate work and remain unverified.
- Verification: this source-editing environment does not contain a local Pygame checkout/runtime. The new tests, compile/import checks and full suite have **not** been executed here. Local executed/passed/failed counts for this follow-up are 0/0/0. GitHub Actions on the new PR must establish the actual CI result; no pass claim is made.

### RW-5 parity coverage extension (same branch)

- Added a scripted Level 14 campaign/custom comparison: all three imported floes are advanced through twelve valve-active simulation steps, then position, velocity, rotation, angular velocity and basin surface levels are compared.
- Added a Level 19 campaign/custom Norn's Shade comparison: both systems record the same bounded route and allowed memory-sigil interaction, then replay it and compare recorded frames, emitted interactions and final playback actor state.
- Acoustic-memory validation now bounds echoes per pulse to 1–32, and the objective inspector exposes that setting as an integer control.
- The Level 14 floe push/riding/mooring/recovery cases and Level 19 shade plate/co-op trace-playback variants are now covered by scripted campaign/custom regressions in the subsequent RW-5 follow-ups. The remaining parity gaps are full school/companion progression and authored predator/prey support. The tests have not been executed in this environment.


## RW-6 — Surface profile canvas and schema follow-up (2026-12-14)

- Added `surface_profile.schema_version: 1`; missing versions remain compatible as legacy v1, while unsupported explicit versions are validation errors.
- Surface openings are independently selectable canvas objects while retaining the existing nested `surface_profile.holes` save format. They support hit testing, numeric inspection, movement/nudge, resizing, validation-issue selection, multi-selection and deletion.
- The profile inspector retains waterline and tuning fields; the JSON-only openings field is hidden. Campaign import emits schema v1.
- Regression coverage covers schema compatibility, placement/hit testing, numeric fields, resize/move, delete, undo/redo, save/reload and campaign-vs-custom runtime parity for Level 13.
- Verification has not yet been run against this updated head. CI and desktop/Pygbag acceptance are still required.


## 2026-12-14 — RW-5 Norn's Shade co-op plate/playback coverage

- Added campaign and JSON-round-tripped custom-runtime regressions for Level 19 with two independent diver-owned shade traces.
- Parameterized the sigil interaction over Player 1 and Player 2, verifying the interaction is present only in the owning player's recording and is revalidated during playback.
- Both traces finish on the authored shade-only memory plate. The tests verify either playback actor can independently maintain plate occupancy and that the plate releases when no shade actor remains.
- Updated the RW-5 brief to remove the now-covered Level 19 co-op Shade gap. Remaining RW-5 work is full school/companion progression parity and authored predator/prey support.
- Verification: tests have not been executed in this editing session. CI must verify the PR head; no passing result is claimed. Desktop/browser play acceptance remains separate.


## 2026-12-14 — RW-5 guardian boss stations and canvas authoring

- Extended campaign import to all seven guardian encounters: Coral Warden (L3), Ruin Colossus (L6), Abyss Emperor (L9), Kelp Guardian (L12), Ice Leviathan (L15), Hadal Sovereign (L18) and Frost Jötunn (L21). The legacy Level 1 station profile remains supported.
- Imported each guardian's authored trigger, weakness window, cooldown and applicable station coordinates/radius. Level 15 also imports its frost-field safe-recovery bounds and minimum recovery time; Level 18 imports the Pressure Core Station device and requires the guardian's non-dashing recovery state before activation.
- Extended the generic custom puzzle runtime to enforce station completion prerequisites, Level 15 safe-recovery timing and Level 18 boss-recovery gating. Cooldown values are normalized as total lockout minus the active weakness window, so the total authored lockout is not counted twice.
- Added a dedicated Boss station palette tool in group 8. The canvas draws the activation-radius ring and supports hit-testing, selection, dragging, movement bounds, inspector editing and deletion. Inspector fields include trigger, device, active state, completion prerequisite, window, cooldown and station geometry.
- Added seven parametrized campaign/custom guardian activation-and-expiry parity cases plus a canvas placement/selection/move/configure/delete regression.
- Updated the agent brief and editor guide to describe the imported guardian inventory and canvas workflow.
- Verification: the new tests have not been executed in this source-editing session. CI must verify the PR head; no passing result is claimed. Desktop/browser visual acceptance remains outstanding.


## 2026-12-14 — RW-5 predator/prey profile authoring

- Added level-property inspector access to the optional custom `predator_prey` profile. Authors can configure bounds, species, directed hunt relationships, roster entries, refuges, occluders, puzzle tags, prey recovery targets and recovery speed without editing the level file externally.
- Entering an empty profile object seeds the editor's existing `reef-hunter` / `reef-minnow` species and explicit hunt relationship, so the existing Predator actor and Prey actor tools can be used immediately.
- Reused the existing canvas workflow for actor placement/movement and refuge placement/resizing; no campaign roster was invented because the Pygame campaign has no authored predator/prey roster.
- Added parser and editor integration tests in `tests/test_editor_predator_prey_inspector.py`, and documented the workflow in `LEVEL_EDITOR.md`.
- Verification: tests could not be executed in this session because the repository could not be cloned into a runnable workspace. The PR is draft and requires CI confirmation before merge; no passing result is claimed.


## 2026-12-14 — RW-5 predator/prey CI follow-up

- Updated `.github/workflows/editor-acceptance.yml` to run `tests/test_editor_predator_prey_inspector.py` on Ubuntu, Windows and macOS alongside the editor acceptance suite. The initial authoring PR had added this test file but had not wired it into the acceptance workflow.
- Updated `LEVEL_EDITOR_AGENT_BRIEF.md`: custom-authored predator/prey profile authoring is implemented; no campaign roster is claimed because the Pygame campaign does not define one. Full school/companion progression parity remains a separate RW-5 item.
- Verification: the repository cannot currently be cloned in this execution environment (GitHub DNS resolution fails). The new workflow run on this PR head is the required automated verification; no passing result is claimed until it completes. Manual desktop/browser acceptance remains separate.


## 2026-12-14 — Predator/prey encounter checkpoint support

- Added bounded `PredatorPreyRuntime.snapshot_state()` and atomic `restore_state()` APIs for optional custom-authored encounters. Checkpoints retain the live roster, exclusive hunt ownership, hunt state, idempotency event ledger and tick counter while keeping the authored profile external.
- Restore validates schema, authored actor identity/species, finite in-bounds actor state, relationship-compatible exclusive ownership, hunt-state keys, event-ledger uniqueness and tick bounds before mutating the runtime.
- Added regression tests for round-trip fidelity, rejection of malformed actor state without partial mutation, and rejection of duplicate hunt ownership.
- This is a runtime checkpoint primitive, not a campaign save-slot integration. No Pygame campaign predator/prey roster is authored in the current campaign source, so no campaign roster was invented or imported. Campaign-level parity and a caller that persists custom encounter checkpoints remain distinct acceptance items.
- Verification: tests added; local execution unavailable in this environment. PR CI result is pending.


## 2026-12-14 — Custom ecosystem save/resume API integration

- Extended the optional custom encounter checkpoint into a combined school/companion/predator-prey checkpoint on `CustomLevelPuzzle`, including device states, school route/lure/plate timers, companion mode/wait position and stable player-owner indices.
- Added atomic validation for schema, device-state identity and values, actor bounds, lifecycle timers, companion mode, owner indices and predator/prey checkpoint compatibility before committing restored state.
- Exposed `Game.snapshot_custom_ecosystem_state()` and `Game.restore_custom_ecosystem_state()` for custom levels, so a save-slot layer can persist and restore the ecosystem payload without reaching into puzzle internals.
- Added round-trip and failed-restore atomicity tests for the custom puzzle API. This is now a Game-level save/resume API, but the repository still has no general save-slot writer/reader wired to it; this does not claim complete save-game persistence.
- Campaign Level 2 remains without source-authored predator/prey roster data. No campaign roster has been fabricated. Full campaign school/companion parity, complete refuge navigation acceptance and the wider RW-5 matrix remain open.
- Verification: tests added; local execution unavailable in this source-editing environment. CI must run before merge.


## 2026-12-14 — Predator/prey refuge runtime acceptance

- Added an integration regression through `PredatorPreyRuntime.update()` rather than testing only the pure steering helper.
- The regression verifies that a refuge-seeking prey actor steers toward an unobstructed authored refuge, and switches back to evasion when a solid occluder blocks the refuge route.
- Updated the Pygame brief to record this additional runtime coverage. This closes the custom-runtime refuge-routing regression gap; it does not claim campaign predator/prey parity or complete RW-5/P0 acceptance.
- Verification: the new test has not yet been executed locally. The Pygame pull-request workflow is required to provide the test result.


## 2026-12-14 — RW-5 school/companion authoring and custom resume integration

- Added native objective-inspector JSON controls for `school`, `companion`, `duet` and `diver_plates`. Inputs are shape-checked and remain part of the ordinary document undo/save workflow.
- Added editor regressions for round-trip editing and malformed profile shapes.
- The authored school/companion parity cases were already present in the suite: Level 2 school plate/cache progression; Level 11 living-school route, spore-bell, lure, crosswind and obstacle progression; Level 10–12 companion follow/wait/assist, task gating, completion and recovery policies; and Level 21 co-op role occupancy/solo release. The brief now records those cases rather than listing full school/companion parity as unimplemented.
- Added a distinct custom-run checkpoint format and atomic sidecar store. It captures player/co-op state, puzzle/device state and the combined school/companion/predator-prey ecosystem checkpoint. Desktop runs use a per-level `.resume.json` sidecar; browser runs use a level-identity-keyed local-storage entry.
- Custom resume identity is SHA-256 of the source level file bytes. A changed level cannot restore an old checkpoint. Autosaves run during play and on return to the custom-level catalog/quit; completion clears the custom checkpoint. Campaign progression and campaign resume stores remain untouched by custom runs.
- Restore validates the nested ecosystem snapshot against a fresh custom runtime before applying state to the live game.
- The campaign source still contains no authored predator/prey roster or relationship contract. Optional custom predator/prey authoring/runtime is supported; no campaign actors or relationships have been invented.
- Verification: the new custom resume and inspector regressions have not been executed in this editing environment. The Pygame CI workflow must run on the PR head. Desktop/browser manual acceptance remains outstanding.



## 2026-12-14 — Level 10 Kelp gate authoring controls

- Added native inspector fields for Kelp gate enabled state, X/Y/width/height and growth threshold; designers no longer need to edit the gate rectangle as raw JSON.
- Gate dimensions must be positive; threshold must be finite and within 0..1. Existing schema validation already enforces the same bounds on loaded documents.
- Added inspector validation coverage and a campaign/custom regression for Level 10 kelp import, growth/current response, gate release and entanglement after JSON round-trip.
- Updated `ports/pygame/LEVEL_EDITOR.md` and the agent brief.
- PR #384 is draft pending CI. Tests were added but not executed in this editing environment.



## 2026-12-14 — Editor interaction fixes and verification-status refresh

- Merged editor interaction regressions #397–#416: objective inspector ordering and kelp-gate JSON null handling; recovery optional-key preservation; nested copy/paste and align/distribute; centre-aware keyboard nudge, hit-testing, Select All, paste offsets and canvas dragging; complete box selection and Tab/Shift+Tab cycling; boss-station clipboard support; light-network selection bounds and click-radius parity.
- Latest merge: PR #416, commit `945310636c3c338418e630a2b47d81c16ba4098a`. The editor now routes light-network point hit-testing through the shared geometry helper, avoiding inconsistent radii between direct selection and rendered bounds.
- Updated `LEVEL_EDITOR_AGENT_BRIEF.md` to distinguish the historical 1,317-test/44-failure result on `5f8bd3a8` from the current `main` head. No fresh full-suite, compile or headless-smoke result is recorded for `9453106`; do not quote the historical count as current.
- GitHub reports the `main` branch is unprotected, with required status checks disabled and no required contexts. A repository administrator must enable branch protection and require `Pygame port tests / test`.
- Verification limitation: no workflow run was returned for PR #416's head commit, and local test execution was unavailable in this source-editing environment. All regression tests added by the interaction-fix PRs still need execution on a current head.



## 2026-12-14 — Mechanic-family showcase example

- Added `ports/pygame/examples/mechanics_showcase.orcalevel.json`, a combined authoring example for ordered device sequences, movable/magnetic objects, ecosystem and current fields, echo surfaces, gravity, moving platforms, gated kelp, predator/prey, light routing, breath and pressure profiles, and a sonar-triggered boss station.
- Added `test_mechanics_showcase_example_validates_and_round_trips` to validate the example, serialize/reload it, convert it to a campaign level and assert the mechanic families are present.
- Updated `LEVEL_EDITOR.md` and `LEVEL_EDITOR_AGENT_BRIEF.md` to document the sample and distinguish format coverage from runtime/manual acceptance.
- Verification: the test has been added but has not been executed in this environment. CI must run the PR head before the sample is treated as verified; manual gameplay and desktop/browser acceptance remain open.



## 2026-12-14 — PR #418 merged; verification status refreshed

- PR #418 merged as `3f3e6c845cd65975f3187cb6729322674064f8c1`; it adds the mechanic-family showcase level, its validation/round-trip regression, and guide/brief references.
- The example JSON was fetched from the merged branch and parsed successfully. This checks JSON syntax only; it is not a substitute for `validate_level`, `to_campaign_level`, pytest or gameplay execution.
- GitHub Actions returned no workflow runs and no commit statuses for the PR merge SHA at the time of this check. The full Pygame suite, compile step, headless smoke and campaign import/playability suite therefore remain unverified.
- The latest known `main` head for this handoff is `3f3e6c845cd65975f3187cb6729322674064f8c1`. The branch endpoint still reports `main` as unprotected with required status checks disabled; repository-admin configuration is still needed.


## 2026-12-15 — PR #419 merged; CI workflow status rechecked

- PR #419 merged as `7008d02b12c1a62f4f5672badd94bea1378922eb`; this is the current `main` head.
- Confirmed `.github/workflows/pygame-port.yml` exists and defines the full compile/import/pytest job on relevant pushes and pull requests. Confirmed `.github/workflows/editor-acceptance.yml` exists and defines cross-platform editor regressions plus a Pygbag build.
- The Actions runs API still reports only four historical runs, latest 2026-12-08; no Pygame workflow run or commit status exists for the current merge. The workflow definitions are present, but execution remains unverified and likely requires checking Actions enablement/settings in the repository.
- The `main` branch API still reports protection disabled and no required status checks. Repository-admin action remains necessary to enable branch protection and require `Pygame port tests / test`.
- No tests were run in this source-editing environment. The full Pygame suite, editor acceptance matrix, compile/import checks and Pygbag build remain unverified.


## 2026-12-15 — PR #192 merged; uploaded full-suite report green

- PR #192 merged as `f4f13ddaf65ca483105ccd5de8d3b249f9010db4`.
- The latest uploaded `ports/pygame/test-reports/REPORT.md` was generated at 2026-12-15 10:08 UTC on that commit and records **1,358 passed, 0 failed, 0 errors, 0 skipped**.
- PR #192 closes the two regressions from the preceding report: imported Level 13 runtime breath-zone geometry now follows the authored surface-profile waterline without changing the exported breath-profile snapshot; the generic imported Level 21 puzzle reveals the sanctum cache during a ready co-op duet while keeping its activation state solo-only. The native Level 21 puzzle remains unchanged.
- The full report includes all 21 campaign-import/playability cases, the editor's six acceptance-matrix cases, eight editor fuzz seeds and the synthetic keyboard-only authoring walkthrough. The mechanics-showcase validation/round-trip regression also passed.
- GitHub Actions returned no workflow run or commit status for `f4f13dd`. The uploaded report is evidence for the automated suite only; native desktop, true HiDPI, Pygbag/browser play, physical assistive-technology and end-to-end visual/gameplay acceptance remain unverified.
- Refreshed the port-wide and editor-specific agent guidance, user control reference and Pygame README so their verification state no longer describes the suite as red or unrun. The editor shell is still 1,062 lines, above its under-1,000-line target.


## 2026-12-15 — Standalone editor accessibility focus integration

- Connected the standalone editor to the shared `orca_game.narration.Narrator` adapter used by the game front end. The adapter dispatches to the active desktop screen-reader output (including accessible-output/Braille-capable backends), desktop speech fallback, or browser Web Speech API.
- Added focus-change announcements for palette search and tool selection, canvas object selection, inspector rows and popup choices, menu/context-menu items, draw-order navigation and dialogs. Focus announcements are emitted only when the described focus target changes; the palette search field does not echo every typed character.
- Added opt-in spoken feedback, persisted alongside the editor UI settings, with Ctrl+Alt+N as the standalone editor toggle. UI-scale changes preserve the narration preference.
- Added a focused regression test covering menu navigation, palette search/tool selection, inspector focus and canvas selection. The test and the full suite have not been run in this environment; native desktop screen-reader/Braille and browser speech acceptance remain pending.


## 2026-12-15 — RW-8 editor shell decomposition completed

- Branch: `feature/editor-shell-decomposition-rw8`, based on current `main` after the standalone editor accessibility merge.
- Reduced `ports/pygame/orca_game/editor/app.py` from 1,186 lines to 231 lines (955 lines removed from the composition root; 80.5% smaller). The public `Editor` class, `main()` entry point, constructor signature, headless construction path and existing method names remain available.
- Extracted focused mixins:
  - `accessibility.py`: narrator settings and focus announcements.
  - `events.py`: keyboard/pointer event wrapper and the editor event dispatcher.
  - `recovery.py`: recovery paths, autosave copies, cleanup and restore.
  - `palette.py`: palette icon cache, filtering and keyboard cycling.
  - `lifecycle.py`: error capture and the editor run loop.
- Existing rendering, inspector, dialog, menu and editing mixins remain unchanged. The extracted mixins consume the shared dependency boundary and do not import the partially initialized `app.py`.
- Tightened `test_editor_architecture.py`: the source-size assertion now enforces fewer than 1,000 lines and checks representative method ownership for the new mixins as well as the pre-existing controllers.
- Updated the editor code-layout guide and agent brief; removed RW-8 from remaining implementation gaps.
- Verification: the new architecture assertions, full pytest suite, compile check and desktop interaction have not been run in this editing environment. No passing result is claimed; run CI on the PR head before merge.


## 2026-12-15 — Level 20–21 physical root-object and gravity parity

- Added campaign-import adapters for the Level 20 West/East root weights and the Level 21 Ragnarok root anchor. Each record retains its authored dimensions, bounds, start/stop coordinates and movement prerequisites.
- Exported three source-specific magnetic-field records: Level 20's valve-gated western attract well, hidden-rune-gated eastern repel well, and Level 21's root-valve-gated Ragnarok root well. Each field allowlists only its corresponding root object. The existing player gravity wells remain separate.
- Added movement prerequisites to `ObjectSpec`; a locked root cannot be pushed or moved by an active field before its source prerequisite is satisfied. Root weights and cradle devices are not directly interactable.
- Replaced the custom puzzle's timer-based root movement with state derived from actual movable-object stops and the overlap of each object's own rectangle with its linked cradle. This prevents one root from satisfying the other root's plate.
- Extended custom ecosystem checkpoints with exact root-object positions, bounds-checked restore validation and Game integration that restores positions into `MovableObjectSet`. Field/force velocity remains transient.
- Added regressions for independent Level 20 fields and their gates, one-to-one cradle links, Level 21 valve gating, real root-object movement and exact-position resume.
- Updated the editor agent brief and user guide to remove Level 20–21 roots from the remaining implementation-gap list and document the new custom runtime path.
- Verification: the tests were added but **not run in this environment**. The latest uploaded full-suite report remains 1,374/1,375 on `f84a05f`; PR #204 subsequently fixed its sole `shade_plate` failure and merged as `41769d0`, but no fresh report or Actions/check result exists for that merge. This branch's root-object tests, full Pygame suite, compile check and desktop/browser playthrough are unverified.

## 2026-12-20 — Native profile keyboard-cycle acceptance coverage

- Extended editor acceptance coverage to assert that Tab/Shift+Tab cycling reaches Acoustic Memory bounds and console, Norn's Shade plates, companion start/task anchors, breath zones and refill pockets, pressure zones, domes, fields, emitters and relays, and light-network prisms.
- Corrected the duplicate breath/pressure guide section: these objects already have canvas palette tools and participate in canvas selection and keyboard cycling; the typed inspector edits their detailed tuning and references.
- The regression is included in `.github/workflows/editor-acceptance.yml` through `tests/test_editor_native_profile_authoring.py`.
- Verification: this GitHub source-editing session cannot run the repository's Pygame tests locally. No local pass is claimed; verify the PR's three-platform editor workflow. Real desktop, Pygbag/browser and physical assistive-technology acceptance remain separate manual gates.

