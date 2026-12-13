# Pygame custom levels and editor

The Python/Pygame port provides a versioned JSON level format, a desktop editor and a custom-level runtime. The feature is exclusive to the Pygame port.

## Launch

From `ports/pygame/` after installing the project:

```sh
py -m pip install -e ".[test]"
py -m orca_game.editor
py -m orca_game.editor examples/tutorial_reef.orcalevel.json
py main.py --editor
py main.py --level examples/tutorial_reef.orcalevel.json
```

The `--level` command starts the real game directly from a custom level. Custom runs do not update campaign progression, badges, journal, or campaign resume data. The editor's F5 play-test runs the same `Game` and `Renderer` in the editor window; Esc returns to the editor with the document, camera and selection retained. Shift+F5 starts at the cursor or the selected checkpoint.

## Editor controls

- Ctrl+S save; Ctrl+Shift+S save as; Ctrl+O open the in-app custom-level browser.
- Ctrl+N new document; Ctrl+I opens the authored campaign picker (21 levels, arrow-key selection, Enter to import).
- Ctrl+Z / Ctrl+Y undo and redo; Ctrl+C / Ctrl+X / Ctrl+V copy, cut and paste; Ctrl+D duplicate.
- Ctrl+L opens the native level text editor for name, author, description and realm; Tab cycles fields. Press P with an object selected to edit string properties in the native text editor. Numeric and structured properties retain the advanced `field=value` editor.
- Arrow keys nudge the selection; Shift+Arrow nudges by ten grid steps; Alt+Arrow nudges by one pixel. I/J/K/L move the placement cursor by one grid step (Shift for ten); Enter places the active palette tool at the cursor. Tab cycles through placed objects in horizontal order.
- Enter places the armed palette item at the last cursor position. G toggles the grid; Shift+G cycles 10/20/40/80 px; S toggles snapping.
- Home/End jump the camera to the start/exit; +/- zoom; 0 resets zoom.
- F1 or ? opens the shortcut overlay; F5 play-tests; Shift+F5 starts at the cursor/checkpoint; F6 toggles validation; F7 overlays; F8 mini-map.
- 1–8 switch palette groups; [ / ] cycle items within the active group and show a visible focus outline; Ctrl+K focuses the palette search field, which shows a high-contrast focus border and text caret; Enter selects the first filtered item and Esc leaves search; the search field filters the active group. F10 or Alt+letter opens keyboard-navigable menus; use arrows and Enter.
- Shift-click adds/removes objects; drag empty canvas space to box-select. Drag platforms, hazards and the exit to size them; use the eight handles to resize and the platform rotation knob to rotate (5° snap, Shift for free rotation).
- The palette includes Pan and Erase. Mouse wheel zooms around the cursor; Ctrl+wheel scrolls horizontally; Shift+wheel scrolls vertically. Clicking the mini-map navigates to that world position.
- The properties inspector has inline boolean toggles, numeric +/- and drag-scrub controls, enum dropdowns and colour swatches. Click a field or use Ctrl+Tab to focus it; Tab moves between fields, arrows adjust values, Space toggles booleans and Enter opens a selector/editor. Focused palette entries, inspector controls, menus, import rows and text inputs use a visible high-contrast outline. Text fields support caret movement, Home/End, Shift+Arrow selection and Ctrl+A/C/X/V (clipboard support depends on the platform). ID relationships such as enemy platforms, magnetic-field controllers/targets, and mechanic prerequisites use pickers populated from the current document. Deleting a referenced object lists its dependents and offers to detach those references before deletion.
- Multi-selection exposes align/distribute buttons; Shift+A aligns left and Shift+D distributes horizontally.
- PageUp/PageDown moves the selected object(s) one step forward/backward in draw order. Right-click also offers Bring to front, Send to back, Move forward and Move backward.
- Ctrl+Plus/Minus changes the persistent UI scale; Ctrl+0 resets it. UI scale is clamped to 0.75–1.25 (75–125%); this intentionally differs from the original 100–200% target to keep the current layout within the available panels.
- F9 opens the Draw order panel; Up/Down moves its keyboard focus, Enter selects the focused object, and Esc closes the panel. The focused row has a high-contrast outline; drag rows to reorder objects within a category. Ctrl+Up/Down moves the selected object within its draw-order category.
- Right-click an object for Duplicate, Delete, Bring to front, Send to back, Move forward, Move backward and Properties. F7 overlays show platform IDs, enemy patrol ranges, jump reach, camera viewport and the boss arena when present.
- In the file browser, F2 renames the selected level and Delete starts its delete confirmation; the selected level has a cached thumbnail preview. New/Open/Quit prompt to Save, Discard or Cancel when the document is dirty.
- Recovery copies are kept per document. If multiple autosaves exist at startup, use Up/Down to choose one and Enter to recover it; Esc skips recovery without deleting the copies. Delete opens a confirmation to remove the selected recovery copy; C confirms cleanup of recovery files older than 30 days.
- When validation reports a boss arena width error, click **Fix boss arena** beside the Validation heading to widen the last solid platform or create a missing arena platform.

The editor includes procedural palette glyphs with original enemy/guardian sprite previews and fallbacks, searchable palette groups, drag placement, box/multi-selection, resize/rotate handles, align/distribute and draw-order controls, editable properties, menus, validation feedback, per-document periodic recovery autosaves and a multi-document recovery chooser. Validation includes a one-click boss-arena platform fix. Files are stored under `custom_levels/`; only autosave artifacts are git-ignored.

## File format v1

Files use UTF-8 JSON with the `.orcalevel.json` extension. The root object has `format: "orca-level"` and `version: 1`. Its main fields are:

- `name`, `author`, `description`, `realm`
- `width`, `height`, `start: {x,y}`, `exit: {x,y,w,h}`
- `background: {top,bottom}` and `theme: {terrain,trim,accent,detail,style}`
- `objective: {type,count?,target?}` and optional `boss: {id}`
- `platforms`: `{id,x,y,w,h,one_way,angle}`; enemy platform references use platform IDs
- `hazards`: `{id,kind,x,y,w,h}`
- `decorations`: `{kind,x,y,scale}`
- `enemies`: `{id,type,x,y,platform}`
- `collectibles`: `{id,kind,power_up?,x,y}`

Supported objectives are `reach_exit`, `collect_all_badges`, `collect_n` (target `badge`, `powerup`, or `either`), `defeat_boss`, and `defeat_all_enemies`. A custom level with a boss starts that encounter when the player reaches the boss arena and the selected objective is complete. `defeat_boss` is the deliberate exception: the guardian starts when the player reaches the arena even though that objective is still incomplete, and the objective completes when the guardian is defeated. Thus a collect objective plus a boss requires the collection first and the guardian second. The loader/validator reports structural errors separately from warnings. Unknown top-level fields are retained when the document is loaded and saved, allowing forward-compatible extensions.

The pure-Python conversion and IO functions live in `orca_game.custom_level`: `loads_level`, `load_level`, `dumps_level`, `save_level`, `validate_level`, `to_campaign_level`, and `from_campaign_level`. Saving uses a temporary file and atomic replacement, retaining the previous version as `.bak`. Level files are limited to 16 MiB and must be valid UTF-8 JSON objects; invalid encoding, excessive nesting and malformed JSON are reported as readable file errors. A failed open leaves the current document and its recovery copy untouched.

## Examples

- `examples/tutorial_reef.orcalevel.json`: compact platforming tutorial.
- `examples/guardian_arena.orcalevel.json`: Coral Warden boss arena.
- `examples/ruin_colossus_arena.orcalevel.json`: second boss arena using the Ruin Colossus.
- `examples/enemy_showcase.orcalevel.json`: all 15 regular enemy types and representative collectibles/hazards.
- `examples/switchgate_reef.orcalevel.json`: WP-8 required-device completion objective with an interactive switch.

These are example documents, not evidence of runtime or platform acceptance. The switch example demonstrates the WP-8 `complete_devices` objective only; it does not imply that the other mechanic families in §15 are complete or have representative examples yet.

## Verification status

This document is an implementation and control reference, not a platform acceptance report. A feature being documented here does not mean it has been run or manually accepted.

- **Windows desktop — Verified on:** Not verified; no manual Windows desktop session recorded.
- **macOS desktop — Verified on:** Not verified; no manual macOS desktop session recorded.
- **Linux desktop/headless — Verified on:** Not verified for this handoff; automated tests and headless smoke were not run in this environment.
- **Pygbag/web — Verified on:** Not verified; no browser build or browser play-test recorded.
- **Screen reader — Verified on:** Not verified; no speech backend is bundled and no assistive-technology session was run.

For the authoritative implementation audit, remaining gaps and verification requirements, see [§16 of the agent brief](LEVEL_EDITOR_AGENT_BRIEF.md#16-audit-of-the-current-implementation-vs-this-brief-2026-12-13). Do not treat the historical test counts in §20 as a current passing baseline.

## Keyboard-only acceptance walkthrough

See [`LEVEL_EDITOR_KEYBOARD_ONLY.md`](LEVEL_EDITOR_KEYBOARD_ONLY.md) for the documented mouse-free authoring sequence and the corresponding regression-test name. That test was not run for this handoff. The documented controls include Space + left-drag panning and I/J/K/L cursor placement; neither desktop operation nor assistive-technology behaviour is claimed as manually verified. No screen-reader speech backend is bundled.

## Playing custom levels from the game

The title screen has a **Custom Levels** entry (shortcut `U`); the Expedition Atlas also opens the same catalog with `U` or its bottom-center **Customs** link. The catalog scans `ports/pygame/custom_levels/*.orcalevel.json`, displays each level's name, author and validation status, and keeps malformed or structurally invalid files visible as **Invalid** rather than crashing. Use Up/Down to select, Enter to play a valid level, and Esc to return to the title screen or atlas that opened the catalog. From a custom run, pause and choose Menu, or finish and press Enter/Esc, to return to the custom-level list.

The catalog excludes autosave/recovery artifacts and backup files. Custom runs do not update campaign badges, completion records, journal discoveries or the campaign resume snapshot. The direct launch option remains available: `py main.py --level custom_levels/my-level.orcalevel.json`.


## Example levels

- [Tutorial Reef](examples/tutorial_reef.orcalevel.json) — compact starter layout.
- [Guardian Arena](examples/guardian_arena.orcalevel.json) — Coral Warden boss encounter.
- [Ruin Colossus Arena](examples/ruin_colossus_arena.orcalevel.json) — second boss-arena example.
- [Enemy Showcase](examples/enemy_showcase.orcalevel.json) — all 15 regular enemy types and representative pickups/hazards.
- [Switchgate Reef](examples/switchgate_reef.orcalevel.json) — WP-8 required-device completion objective.

These files are format examples; their inclusion does not assert runtime, desktop, browser or screen-reader acceptance. Examples for additional mechanic families should be added alongside their typed schema/editor/runtime support rather than implying unsupported mechanics are ready.

## Device-based completion requirements (WP-8 foundation)

The level inspector's advanced property editor accepts `objective=complete_devices:device-id=true,other-id=2`. Each entry names a puzzle device and the exact boolean or integer state required before the exit is enabled. The referenced IDs must exist in the level's puzzle-device collection. Imported campaign levels use this rule when the authored puzzle snapshot exposes required device states; those device records are imported alongside the rule. The original `authored_puzzle` and `campaign_mechanics` snapshots remain preserved.

This supports required-state completion only. Ordered puzzle sequences, timed transitions, campaign-specific puzzle side effects, boss stations/weakness windows and full mechanic-family parity are still in progress; see `LEVEL_EDITOR_PARITY_COVERAGE.md` and §15 of `LEVEL_EDITOR_AGENT_BRIEF.md`.


### Light-network inspector

Imported optical networks expose their bounce and segment limits as native numeric
inspector controls. Sources, mirrors, receivers and light-blocking obstacle
references are separated into their own JSON-array fields, so a designer can
update one collection without replacing the entire network. Canvas authoring is
available for light sources, mirrors and receivers; ray-tracing preview and
mirror-normal manipulation are still outstanding.


### Canvas optical-component authoring

The Light mirror and Light receiver tools create canvas objects together with their required puzzle-device records. Mirrors use the schema's `deviceId` reference and a default horizontal normal; receivers use their puzzle-device ID. Both render distinct selection markers, can be selected, dragged or nudged, and delete their linked puzzle-device record with the optical component. Their geometry and device coordinates stay synchronized during editor movement. This is placement/editing support; mirror-normal manipulation handles and optical ray-tracing preview remain future work.


### Canvas light-source authoring

The palette now includes a Light source tool. Clicking the canvas places a light emitter with a default rightward direction, range and color. Emitters render a direction/range guide, can be selected and moved/nudged, and can be deleted. This overlay is an authoring guide rather than a full optical ray-tracing preview.
