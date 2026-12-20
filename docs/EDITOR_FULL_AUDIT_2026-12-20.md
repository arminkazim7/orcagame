# Native Level Editor — Full Gap Audit

**Status update:** 2026-12-20 (follow-up gap-closure branch)  
**Repository:** `arminkazim7/orcagame`  
**Baseline:** `main` after merged PRs #521 and #524  
**Scope:** Native Pygame custom-level editor compared with the custom-level runtime schema and the editor's documented requirements. This is a source-and-test review, not a desktop/browser playthrough or a fresh test run.

## Executive summary

The earlier audit's principal functional finding is now closed: **standalone light-network obstacles are native canvas objects**. The Mechanics palette includes a Light obstacle tool; standalone rectangles are visible, selectable and editable, and the native editor test covers placement, bounds, hit-testing, layer listing, selection, and the object workflow. Object-linked blockers remain represented by `object_id` and are not duplicated as standalone rectangles.

The latest uploaded suite report contained **1,778 tests: 1,753 passed, 16 failed, 0 errors and 9 skipped**. PR #524 has since merged fixes for the reported editor lifecycle, selection, light-object deletion and stale fixture/assertion regressions. A post-merge full-suite report or GitHub Actions result has not been confirmed, so this guide does **not** claim the suite is green.

The remaining items are primarily verification and one focused interaction-coverage gap:
- Re-run and publish a fresh full-suite report against the merged `main` commit.
- Re-run and publish a fresh full-suite report against the merged `main` commit.
- Complete and record real desktop, browser, HiDPI and assistive-technology acceptance.
- Confirm whether the repository's required-check merge gates are configured.

## Finding status

| ID | Finding | Previous status | Current status |
|---|---|---|---|
| F-01 | Light obstacles lacked native canvas authoring | High implementation gap | **Closed** — native tool and canvas workflow are present |
| F-02 | Light-prism pointer dragging lacked a direct regression test | Medium test-coverage gap | **Closed in this branch** — regression now dispatches pointer down, motion and release, then checks final world coordinates and document validity |
| F-03 | No fresh green full-suite evidence after suite fixes | High verification gap | **Open** — PR #524 merged; post-merge suite result not confirmed |
| F-04 | Desktop/browser/assistive-technology acceptance not recorded | High acceptance gap | **Open** — keep manual gates pending until evidence is recorded |
| F-05 | Editor documentation described stale feature/test state | Medium documentation gap | **Updated in source guidance** — this audit now reflects native obstacles and links verification to the latest report |
| F-06 | Required-check/merge-gate configuration not evidenced | Medium governance gap | **Open** — branch protection/ruleset settings remain unverified |

## Closed finding — F-01: Native light-obstacle authoring

**Affected files:** `orca_game/editor/palette.py`, `orca_game/editor/geometry.py`, `orca_game/editor/rendering.py`, `orca_game/editor/editing.py`, `orca_game/editor/inspector.py`, `tests/test_editor_native_profile_authoring.py`

Current source includes `light_obstacle` in the Mechanics palette. Standalone obstacle records are stored in `light_network.obstacles` and have native canvas bounds, hit testing, visible rendering, selection, layer listing, Tab traversal, drag/nudge, resize, copy/paste, deletion and per-object inspector support. The default placed rectangle is 64×48 world units.

The global `light_network.obstacles` JSON inspector remains available for advanced editing and blockers linked to movable objects. An obstacle with `object_id` follows its referenced movable object; it is not also authored as a standalone rectangle.

The test `test_light_obstacles_are_native_canvas_objects` provides direct coverage of native placement and canvas participation. Continue to retain validation tests for malformed rectangles and missing object references.

## F-02 — Light-prism pointer dragging needs a direct regression test

**Priority:** Medium  
**Type:** Test-coverage gap  
**Affected file:** `tests/test_editor_native_profile_authoring.py`

The existing `test_light_prism_inspector_drag_and_delete_paths` now dispatches a left-button down inside the prism, a held-button `MOUSEMOTION` to a known screen-space offset, and a matching release. It asserts the expected world-space translation and that the resulting document has no validation errors. The test retains separate nudge, inspector lookup and deletion assertions.

**Recommended follow-up:** Add a synthetic mouse interaction test that:
1. Places or selects a prism and records its initial coordinates.
2. Sends a left-button down inside its hit area.
3. Moves the pointer by a known screen-space offset and sends the matching motion event.
4. Releases the button.
5. Asserts the prism's world-space coordinates changed by the expected amount and linked-device references remain valid.

Keep the existing nudge/inspector/delete test; the pointer test should cover a distinct input path.

## F-03 — Fresh full-suite evidence is still required

**Priority:** High  
**Type:** Acceptance/verification gap  
**Affected files:** `AGENTS.md`, `.github/workflows/pygame-port.yml`

The latest uploaded report records:

| Result | Count |
|---|---:|
| Total | 1,778 |
| Passed | 1,753 |
| Failed | 16 |
| Errors | 0 |
| Skipped | 9 |

PR #524 merged fixes addressing the reported failures, including:
- Headless editor teardown no longer shuts down shared Pygame state; shutdown ownership is limited to editors that created the window.
- Start/exit anchors participate in Select All while remaining excluded from Tab traversal.
- Editor keyboard cycling deduplicates object targets.
- Light-profile deletion avoids processing prisms/obstacles twice.
- Level 6 current-zone test fixtures use authored coordinates.
- Campaign decoration/collectible and journal assertions reflect current authored content.
- The spawn-baseline worktree test uses the repository root.

The report above predates the merged fixes. No post-merge full-suite report or workflow result is recorded here. Do not copy the 1,753-pass count forward as proof that the new main branch passes.

**Required follow-up:** Run the full suite on current `main`, inspect the generated JUnit/JSON/Markdown reports, fix any remaining failures, and update the authoritative verification record with the exact commit SHA, command, counts and artifact timestamp.

## F-04 — Manual platform and accessibility acceptance remains pending

**Priority:** High  
**Type:** Acceptance/verification gap  
**Affected files:** `orca_game/editor/AGENTS.md`, `AGENTS.md`, `docs/PARITY_AND_ACCEPTANCE.md`

Headless tests and a Pygbag package build do not establish interactive acceptance. Record actual results for:
- Native interactive desktop use on Windows, macOS and Linux.
- Browser/Pygbag interaction, not only successful packaging.
- HiDPI/display scaling and real window resizing.
- Human-operated keyboard-only authoring.
- Screen-reader and Braille output with actual assistive technology.
- Visual parity of the editor/runtime and campaign mechanics during real play.

For each completed gate, record platform, browser/viewport where applicable, assistive technology, date, tester and observed result. Leave untested gates explicitly pending.

## F-06 — Required-check merge-gate configuration is not evidenced

**Priority:** Medium  
**Type:** Repository governance / verification gap  
**Affected files:** `AGENTS.md`, `.github/workflows/pygame-port.yml`, `.github/workflows/editor-acceptance.yml`

Pull-request workflow triggers do not prove that the corresponding checks are required by `main` branch protection or a ruleset. Verify the repository's actual branch-protection/ruleset configuration and require the appropriate full-suite and editor-acceptance checks. If required checks are intentionally not enforced, document that governance decision.

## Recently closed parity areas to preserve

The following capabilities were checked in current source and should remain regression-covered:
- Companion occupancy plates and predator/prey hunt occluders have native authoring paths.
- Hunt occluders participate in keyboard selection cycling.
- Keyboard selection order follows horizontal world-space order; fixed start/exit anchors remain directly selectable and are included in Select All.
- Shift+F10 opens the context menu for a selected object.
- Native canvas objects participate in layer listing, layer scrolling and Select All.
- Light prisms support selection, inspector lookup, layer listing, copy/paste, nudge, deletion, resizing and global inspector editing.
- Standalone light obstacles have native canvas authoring; linked-object blockers retain their object references.
- Light-network state effects are exposed through the global inspector; deleting referenced puzzle devices detaches effect requirements without discarding unrelated requirements.
- Headless editor close does not call global Pygame shutdown; window-owning editor instances retain responsibility for quitting Pygame.

## Audit method and boundaries

Reviewed the current editor requirements, palette, geometry, event, rendering, editing and inspector paths; checked focused native editor tests; and reviewed the latest uploaded report and merged PR #524. The repository's JavaScript implementation was removed from `main`; use the `javascript-final` tag as the historical behavioral reference.

This follow-up adds a focused pointer-drag regression test and updates its finding status. No local test runner is available through the repository connector workflow; CI execution, fresh full-suite evidence, three-pass source comparison, live campaign playthrough, real desktop/browser acceptance or visual-parity certification are not claimed.

## Recommended order of work

1. Run the focused prism pointer-drag regression and full suite on this branch; publish exact CI evidence.
2. Complete desktop, browser/Pygbag, HiDPI and assistive-technology acceptance; record evidence.
3. Verify required branch-protection/ruleset checks and update the governance status.
