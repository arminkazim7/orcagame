# Native Level Editor — Full Gap Audit

**Audit date:** 2026-12-20  
**Repository:** `arminkazim7/orcagame`  
**Baseline:** `main`, including merged PR #514  
**Scope:** Native Pygame custom-level editor compared with the custom-level runtime schema and the editor's documented requirements. This is a static source and test audit; it is not a desktop/browser playthrough or a fresh test run.

## Executive summary

The editor has broad coverage for the custom-level mechanics, and the recent parity fixes have closed several concrete omissions in keyboard selection, layers, copy/paste, inspector handling and reference cleanup. One confirmed functional authoring gap remains in the light-network editor: **light obstacles are runtime-supported and JSON-editable, but are not native canvas objects**. The report also identifies a focused regression-test gap and outstanding release-verification/documentation work.

This audit distinguishes:
- **Confirmed implementation gap:** behaviour or authoring capability is absent from the current source.
- **Test-coverage gap:** source code contains a path, but the relevant interaction is not directly exercised by a regression test.
- **Acceptance/verification gap:** automated code exists, but the required real platform or full-suite evidence is absent.
- **Documentation gap:** repository status documents are stale or inconsistent.

## Findings

### F-01 — Light obstacles are not native canvas objects

**Priority:** High  
**Type:** Confirmed implementation gap  
**Affected files:** `orca_game/editor/palette.py`, `orca_game/editor/geometry.py`, `orca_game/editor/rendering.py`, `orca_game/editor/editing.py`, `orca_game/editor/inspector.py`

The runtime tracer accepts both standalone rectangular blockers (`x`, `y`, `w`, `h`) and blockers attached to movable objects through `object_id`. The editor's global light-network inspector exposes the `obstacles` collection as JSON, and the renderer converts these records into ray-tracing blockers. However:

- The mechanics palette has tools for sources, mirrors, receivers and prisms, but no light-obstacle tool.
- `geometry.object_bounds()` and `hit_test()` have no light-obstacle collection mapping.
- Obstacle rectangles are not independently rendered as selected/editable canvas objects; they affect the ray preview only.
- The layer panel, Select All, box selection, keyboard cycling, drag, resize, copy/paste and delete-selection paths therefore cannot target standalone obstacle records.
- The global JSON collection is the only native-editor authoring route for a standalone blocker.

Object-backed obstacles can follow a movable object's geometry, but that does not provide a canvas workflow for authoring or managing standalone rectangles.

**Recommended fix:** Add a dedicated light-obstacle canvas object/tool for rectangular blockers, with visible bounds, hit testing, layer/Select All/box-selection participation, keyboard cycling, drag, resize, copy/paste, delete and typed per-record inspector controls. Preserve the existing `object_id` mode for blockers attached to movable objects. Add end-to-end editor tests for both forms and save/reload.

**Evidence:** The current mechanics set in `EditorPaletteMixin.filtered_palette()` includes `light_source`, `light_mirror`, `light_receiver` and `light_prism`, but no obstacle tool. The geometry light-object branches map only sources, mirrors, receivers and prisms. The renderer builds `preview_obstacles` for `trace_light_network()` but does not draw obstacle records as canvas entities.

### F-02 — Light-prism mouse dragging lacks a direct regression test

**Priority:** Medium  
**Type:** Test-coverage gap  
**Affected file:** `tests/test_editor_native_profile_authoring.py`

The test named `test_light_prism_inspector_drag_and_delete_paths` verifies inspector lookup, keyboard nudge and deletion. It calls `editor.nudge_selection(16, 8)`; it does not dispatch pointer-down/move/up events or exercise the mouse-drag branch in `orca_game/editor/events.py`.

The pointer-drag implementation was changed to include `light_prisms`, but the current test would not catch a regression in that exact path.

**Recommended fix:** Add a synthetic mouse interaction test that selects a prism, starts a drag at its rendered hit area, moves the pointer, releases, and asserts the authored prism coordinates (and any linked-device invariants) changed correctly. Keep the existing nudge/delete test.

### F-03 — Fresh green full-suite evidence is not recorded after the latest suite-fix merge

**Priority:** High  
**Type:** Acceptance/verification gap  
**Affected files:** `AGENTS.md`, `.github/workflows/pygame-port.yml`

The repository's root `AGENTS.md` records a 2026-12-19 full-suite run with **1,705 tests: 1,683 passed, 14 failed, 0 errors, 8 skipped**. It identifies PR #465 as the fix branch and says a fresh green run/report is required before closing PP-0. PR #465 is now merged, but the documentation has not recorded a replacement full-suite report.

For the latest obstacle-reference merge commit from PR #514, the GitHub combined-status and workflow-run lookups returned no status entries. This audit therefore does not claim that the suite is green or that CI passed.

**Recommended fix:** Run the full CI test workflow on current `main`, inspect the uploaded report, fix any remaining failures, and update the single authoritative verification record with the exact commit, command, counts and artifact timestamp.

### F-04 — Desktop, browser and assistive-technology acceptance remains unverified

**Priority:** High  
**Type:** Acceptance/verification gap  
**Affected files:** `orca_game/editor/AGENTS.md`, `AGENTS.md`, `docs/PARITY_AND_ACCEPTANCE.md`

The editor and repository guides explicitly distinguish headless tests from real acceptance. The editor workflow runs synthetic/headless regressions on Ubuntu, Windows and macOS and builds a Pygbag package. A packaging build does not prove that the browser runtime works interactively.

The documentation does not record completed manual acceptance for:
- Native interactive desktop use on Windows, macOS and Linux.
- Browser/Pygbag runtime interaction (not just package generation).
- Physical HiDPI/display scaling and real window resizing.
- Human-operated keyboard-only authoring.
- Screen-reader and Braille output using actual assistive technology.
- Visual parity of the editor/runtime and the campaign mechanics during real play.

**Recommended fix:** Complete the checklists in `docs/PARITY_AND_ACCEPTANCE.md` and `orca_game/editor/AGENTS.md`, recording platform, browser, viewport, assistive technology, date, tester and observed result for each gate. Keep untested entries explicitly pending.

### F-05 — Editor documentation is stale and internally inconsistent

**Priority:** Medium  
**Type:** Documentation gap  
**Affected files:** `orca_game/editor/AGENTS.md`, `AGENTS.md`

The editor-specific guide says it was reviewed on 2026-12-18 and cites an older uploaded report (1,548 tests, five failures); its Part C coverage text cites a different 2026-12-16 report (1,496/1,496). The root guide has a newer 2026-12-19 verification record (1,705 tests, 14 failures). The editor guide also describes the typed inspector and current authoring coverage as complete, while this audit confirms that standalone light obstacles are not native canvas objects.

**Recommended fix:** Update the editor guide alongside the obstacle implementation. Make it link to the root guide's single verification record rather than repeating historical test totals. Update the implementation-state summary and coverage table whenever a mechanic gains native authoring support.

### F-06 — Required-check / merge-gate configuration is not evidenced

**Priority:** Medium  
**Type:** Repository governance / verification gap  
**Affected files:** `AGENTS.md`, `.github/workflows/pygame-port.yml`, `.github/workflows/editor-acceptance.yml`

The root guide's defect log still marks CI merge gating (D-08) as open. The workflows do run on pull requests, but workflow triggers alone do not prove that their checks are configured as required branch-protection rules. Repository settings were not available to this source audit.

**Recommended fix:** Verify the `main` branch protection/ruleset in GitHub settings and require the appropriate full-suite and editor acceptance checks. If branch protection is intentionally not enforced, document that explicitly as a governance decision.

## Recently closed parity gaps reviewed

The following areas were checked against the current editor source and recent PR history. They are not listed as open findings in this audit:

- Companion occupancy plates and predator/prey hunt occluders have native authoring paths.
- Hunt occluders participate in keyboard selection cycling.
- Keyboard selection order follows horizontal world-space order.
- Shift+F10 opens the context menu for a selected object.
- Native canvas objects are included in the layer panel, layer scrolling and Select All.
- Light prisms participate in selection, inspector lookup, layer listing, copy/paste, nudge, deletion, resizing and global inspector editing.
- Light-network state effects are exposed and accepted by the global JSON inspector; deleting referenced puzzle devices detaches effect requirements.
- Light-obstacle JSON records validate rectangle geometry or movable-object references. PR #513 added geometry validation; PR #514 tightened object references to existing movable objects. Both are merged.

These fixes should remain covered by their regression tests; this list is not a claim that every real pointer/platform interaction has been manually accepted.

## Audit method and boundaries

Reviewed the editor's requirements and coverage documentation plus the relevant palette, geometry, event, rendering, editing and inspector modules; checked the light tracer's obstacle contract; inspected the focused prism test; and reviewed the configured editor and Pygame CI workflows and recent related PRs.

The repository's JavaScript implementation was removed from `main`; the archived `javascript-final` tag and the static parity audit are the documented behavioural reference. This audit does not claim to have rerun the three-pass source comparison, perform live campaign playthroughs, or certify visual parity. It focuses on native custom-level editor feature parity and the evidence needed to sign it off.

No tests were run as part of this documentation-only audit.

## Recommended order of work

1. Implement native light-obstacle canvas authoring and add placement/selection/drag/resize/copy/delete/save-reload tests.
2. Add a direct light-prism pointer-drag regression test.
3. Run the full suite on current `main` and publish a fresh report.
4. Complete desktop, browser/Pygbag, HiDPI and assistive-technology acceptance and record evidence.
5. Synchronize editor documentation and verify required branch-protection checks.

