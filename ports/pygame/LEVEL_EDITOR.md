# Pygame custom levels and editor

The Python/Pygame port provides a versioned JSON level format, a desktop editor and a custom-level runtime. The feature is exclusive to the Pygame port.

This is the **user and control reference**. Requirements, current implementation status and remaining work are in [`LEVEL_EDITOR_AGENT_BRIEF.md`](LEVEL_EDITOR_AGENT_BRIEF.md); the editor requirements and code layout are in [`orca_game/editor/AGENTS.md`](orca_game/editor/AGENTS.md).

## Contents

[Launch](#launch) · [Playing custom levels from the game](#playing-custom-levels-from-the-game) · [Editor controls](#editor-controls) · [Keyboard-only walkthrough](#keyboard-only-walkthrough) · [File format](#file-format) · [Mechanics authoring](#mechanics-authoring) · [Examples](#examples) · [Verification status](#verification-status)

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

## Playing custom levels from the game

The title screen has a **Custom Levels** entry (shortcut `U`); the Expedition Atlas also opens the same catalog with `U` or its bottom-center **Customs** link. The catalog scans `ports/pygame/custom_levels/*.orcalevel.json`, displays each level's name, author and validation status, and keeps malformed or structurally invalid files visible as **Invalid** rather than crashing. Use Up/Down to select, Enter to play a valid level, and Esc to return to the title screen or atlas that opened the catalog. From a custom run, pause and choose Menu, or finish and press Enter/Esc, to return to the custom-level list.

The catalog excludes autosave/recovery artifacts and backup files. Custom runs do not update campaign badges, completion records, journal discoveries or the campaign resume snapshot. The direct launch option remains available: `py main.py --level custom_levels/my-level.orcalevel.json`.

## Editor controls

- Ctrl+S save; Ctrl+Shift+S save as; Ctrl+O open the in-app custom-level browser.
- Ctrl+N new document; Ctrl+I opens the authored campaign picker (21 levels, arrow-key selection, Enter to import).
- Ctrl+Z / Ctrl+Y undo and redo; Ctrl+C / Ctrl+X / Ctrl+V copy, cut and paste; Ctrl+D duplicate.
- Ctrl+L opens the native level text editor for name, author, description and realm; Tab cycles fields. Press P with an object selected to edit string properties in the native text editor. Numeric and structured properties retain the advanced `field=value` editor.
- Arrow keys nudge the selection; Shift+Arrow nudges by ten grid steps; Alt+Arrow nudges by one pixel. I/J/K/L move the placement cursor by one grid step (Shift for ten); Enter places the active palette tool at the cursor. Tab/Shift+Tab cycle through all selectable canvas objects in horizontal order, including nested mechanics and start/exit/boss markers.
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
- The Validation panel warns about long same-height platform gaps and checkpoints without a support platform. Click a warning to select and navigate to the affected platform or checkpoint; a checkpoint is considered supported when its marker is above a platform top within 80 px, including one-way platforms.
- The platform-gap warning is a configurable authoring heuristic: callers of `validate_level(document, platform_gap_seconds=...)` can set the expected uninterrupted traversal time (0.1–60 seconds). The default is 1.68 seconds at the baseline 250 px/s movement speed; this does not change game physics or invalidate a level.

The editor includes procedural palette glyphs with original enemy/guardian sprite previews and fallbacks, searchable palette groups, drag placement, box/multi-selection, resize/rotate handles, align/distribute and draw-order controls, editable properties, menus, validation feedback, per-document periodic recovery autosaves and a multi-document recovery chooser. Validation includes a one-click boss-arena platform fix. Files are stored under `custom_levels/`; only autosave artifacts are git-ignored.

## Accessibility

The standalone editor uses the same narration adapter as the game front end. When spoken feedback is enabled, changes to palette focus, canvas selection, inspector fields and choices, menus, context menus, draw-order navigation and editor dialogs are announced through the available desktop screen-reader/Braille output or browser speech backend.

- Press **Ctrl+Alt+N** to enable or disable spoken editor feedback.
- The setting is saved in the editor settings file and restored on the next launch.
- Core editing remains keyboard-operable when speech output is unavailable; the shortcut only controls announcements.

## Keyboard-only walkthrough

This walkthrough describes a keyboard-only authoring sequence. Its regression, `tests/test_editor_accessibility.py::test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics`, passed in the uploaded 2026-12-15 full-suite report on `f4f13dd`. This is synthetic-event/headless verification, not a human-operated desktop acceptance session.

### Start and place

1. Launch the editor with `py -m orca_game.editor`.
2. Press `8` to open the Boss/Mechanics palette group.
3. Press `Ctrl+K`, type `movable object`, then press `Enter` to arm that tool.
4. Press `Enter` again to place the object at the placement cursor.
5. Press `Ctrl+K`, `Ctrl+A`, type `movable stop`, then `Enter`. Press `L` twice and `I` once; press `Enter` to add the first stop. Press `L` twice and `K` once; press `Enter` to add the second stop.
6. Use the same palette-search sequence for `magnetic field`, then press `Enter` to place it. If needed, the editor creates its controller and target object prerequisites.
7. Search for `current zone`, move the cursor with `L` three times, and press `Enter`.
8. Search for `surface profile`, move the cursor with `I` twice, and press `Enter`.

### Save and play

- Press `F6` to inspect validation; fix any structural errors before play-testing.
- Press `Ctrl+Shift+S`, type a filename, and press `Enter` to save.
- Press `F5` to play-test; press `Esc` to return to the editor.
- `I/J/K/L` move the placement cursor by one grid step; hold `Shift` for ten grid steps. `Enter` places the active tool. Arrow keys continue to nudge the selected object.
- Hold `Space` and left-drag to pan the canvas.

### Text editing and import

- `Ctrl+L` edits level name, author, description and realm. `Tab` moves between fields.
- `P` on an object opens native editing for string properties. Use caret arrows, `Home`/`End`, `Shift+Arrow`, `Ctrl+A`, `Ctrl+C`, `Ctrl+X`, and `Ctrl+V`. Clipboard access depends on the desktop platform.
- `Ctrl+I` opens all 21 authored campaign levels. Use arrow keys to inspect realm/name and the summary of preserved mechanic source versus currently editable geometry; press `Enter` to import.
- `Esc` closes the active dialog or exits a focused control.

### Accessibility and verification notes

- Focused palette entries, inspector fields, menu items, import rows and text inputs use a high-contrast outline.
- UI scale is intentionally clamped to 0.75–1.25 (75–125%) so the current fixed side panels remain usable; it does not claim 100–200% support.
- The game front end has optional narration adapters: desktop screen-reader output through `accessible-output3`, desktop speech synthesis fallback through `pyttsx3`, and browser speech through the Web Speech API. These are optional/not bundled in the base install; install `.[accessibility]` for the desktop adapters. `tests/test_narration.py` tests the adapter routes with fakes, not a physical assistive-technology session.
- The standalone level editor is not currently connected to those narration announcements for palette focus, selection, menu navigation or inspector controls. Editor-specific screen-reader acceptance is therefore not claimed.
- The scripted keyboard-only regression exercises tool search, placement, validation, save/reload and construction of the playable runtime using synthetic keyboard events. It is not a human-operated desktop acceptance session.

## File format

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

### Mechanic sections and objectives

Beyond the core fields, a document may carry these optional mechanic sections. Absent collections are filled with empty lists on load, and unknown top-level keys are preserved on save. Field-level detail and the implementation status of each family are in [Part C of the agent brief](LEVEL_EDITOR_AGENT_BRIEF.md#part-c--campaign-parity).

| Section | Purpose | Editor support |
|---|---|---|
| `puzzle_devices` | Switch-like devices with states, dependencies (`requires`) and timed transitions | palette tool, inspector, `puzzle_devices=<JSON>` |
| `movable_objects`, `movable_fields` | Pushable bodies with stops; magnetic fields driven by a device | tools for object, stop and field |
| `ecosystem_fields`, `current_zones` | Attract/repel fields and flow rectangles gated by device state | tools / inspector |
| `echo_surfaces` | Sonar-revealed surfaces with material labels | inspector |
| `light_network` | Light sources, mirrors, receivers, blockers | inspector, canvas source/mirror/receiver tools; traced rays execute in the custom runtime |
| `surface_profile` | Waterline, ice cover and authored air openings | Surface profile/opening canvas tools, numeric waterline and JSON opening inspector fields; custom surface and breath runtime |
| `breath_profile`, `pressure_profile` | Air and crush-depth environments | Dedicated zone/pocket/dome/field/emitter/relay canvas tools, typed tuning fields and object inspector |
| `objective.acoustic_memory` | Bounded sonar chamber, console, echo requirements and reveal behavior (Level 7) | Chamber rectangle, console point tool, numeric inspector and echo-surface multi-select |
| `objective.shade` | Norn's Shade allowed interactions and memory plates (Level 19) | Interaction-device multi-select, Shade plate rectangle tool and plate inspector |
| `objective.companion` | Companion actor start, task target and movement/recovery tuning | Companion actor/task point tools, canvas actor markers and typed objective inspector |
| `predator_prey` | Explicit custom-authored species, directed hunt relationships, creature roster, refuges, occluders and recovery targets | profile inspector JSON fields; Predator actor, Prey actor and Prey refuge canvas tools |
| `kelp_fields` | Growing kelp with linked devices, current response, a thresholded gate platform and entanglement (Level 10) | palette tool, linked-device inspector, canvas overlay/resize, native gate controls |
| `gravity_fields` | Gated attract/repel fields acting on the player (Levels 19–21) | gravity tool, inspector, overlay |
| `moving_platforms` | Moving ice floes with buoyancy, basin water, valve currents and mooring (Level 14) | moving-platform/floe tool, inspector |
| `sonar_range` | Distance at which sonar reveals echo surfaces and hidden devices | level inspector |
| `authored_puzzle`, `campaign_mechanics` | Preserved campaign data from imports (read-only snapshot; inert source) | read-only markers, settings inspector |

Additional objective types beyond the five above: `complete_devices` (inspector syntax `objective=complete_devices:device-id=true,other-id=2`), and `sequence_devices` (alias `complete_sequence`; ordered steps with an optional deadline, inspector syntax `sequence_devices:device-a=true,device-b=2:12`). A `defeat_boss` objective may carry a `boss_station` configuration. Optional `acoustic_memory`, `shade` and `companion` profiles are authored under `objective`; breath and pressure settings live in their top-level profiles.

## Mechanics authoring

The level inspector's advanced property editor accepts `objective=complete_devices:device-id=true,other-id=2`. Each entry names a puzzle device and the exact boolean or integer state required before the exit is enabled. The referenced IDs must exist in the level's puzzle-device collection. Imported campaign levels use this rule when the authored puzzle snapshot exposes required device states; those device records are imported alongside the rule. The original `authored_puzzle` and `campaign_mechanics` snapshots remain preserved.

This required-state rule can coexist with imported boss-station profiles. The seven guardian levels (3, 6, 9, 12, 15, 18 and 21) import their authored sonar/device trigger, completion prerequisite, weakness window, cooldown and station geometry. Level 1's legacy station profile is retained. The generic station runtime also preserves Level 15's frost-recovery requirement and Level 18's guardian-recovery gate. The original campaign snapshots remain inert provenance; the imported profile is the executable custom-level representation.

### Acoustic Memory, Norn's Shade and companion authoring

Use palette group 8 for these profile tools. **Acoustic chamber** draws the Level 7 chamber bounds; **Acoustic console** places its console marker. Select either object to move it, and resize the chamber with its handles. The level inspector exposes the chamber rectangle, console position/radius, pulse and replay limits, reveal timing, and minimum origin separation. **Acoustic required surfaces** is a multi-select of existing echo-surface IDs; the reveal-device field references an existing puzzle device.

**Norn's Shade plate** draws a plate rectangle in the canvas. Select the plate to edit its puzzle-device reference, bounds and active/inactive states. At level properties, **Norn's Shade interactions** is a multi-select of the puzzle devices that the Shade is allowed to activate. References are validated against the level's puzzle-device collection.

Choose **Companion actor** and click to place the companion's initial spawn marker. The marker is drawn as an actor glyph, can be selected and dragged on the canvas, and is reachable with Tab/Shift+Tab. The objective inspector exposes the actor name, spawn coordinates, movement speed, bounds, enabled/recovery settings, command radius, follow/recovery distances and task range. Choose **Companion task** to place its target; the task marker is also selectable and draggable, and its inspector exposes the linked puzzle device, state, hint and prerequisites. The task device must reference an existing puzzle device.

### Breath and pressure authoring

**Breath zone** draws/resizes the active zone and **Air refill pocket** adds a refill rectangle. The inspector exposes maximum air, drain/refill rates, warning threshold, grace time and damage interval.

For pressure, **Pressure zone** draws/resizes the zone; **Pressure safety dome** adds a device-gated or ungated refuge; **Directional pressure field** adds a rectangular force field with editable velocity and strength. **Pressure emitter** and **Pressure relay** place point markers with editable direction/range/cone and strength settings; place an emitter before its relay. Select, drag, nudge, resize and delete the canvas objects as with other mechanic objects. The inspector exposes the profile thresholds, exposure/recovery rates, grace period and damage interval.

These tools edit the existing `orca-level` v1 `objective`, `breath_profile` and `pressure_profile` fields. They do not rewrite imported campaign source snapshots or require a format-version bump.

### Surface profiles

Choose **Surface profile** in the mechanics palette and click the canvas to set the
waterline. The profile inspector exposes `waterline_y` and the authored surface
tuning values. Choose **Surface opening** and click to add an opening in the ice
cover. Each opening is an independent canvas object: select it to edit numeric
`x`, `y`, `w` and `h`; drag or nudge it to move it, use resize handles to
change its bounds, or delete it. The saved file retains the compatible nested
`surface_profile.holes` representation.

The surface section uses `schema_version: 1`. Existing files that omit the
version are treated as legacy v1 and remain loadable; editor-created or edited
profiles are written as v1. A custom level with a surface profile uses the same
surface-crossing system as the Arctic campaign and derives refill pockets from
the authored openings. When both `surface_profile` and `breath_profile` exist,
the active runtime breath-zone rectangle follows `surface_profile.waterline_y`;
the explicit breath profile still supplies its other tuning values and pocket
records, while its exported `breath_profile.zone` snapshot is preserved. The
campaign-vs-custom runtime and editor undo/redo/save/reload regressions passed
in the uploaded 2026-12-15 full-suite report on `f4f13dd`.

### Predator/prey authoring

The Predator/prey profile is optional and applies only to custom-authored levels;
campaign import does not invent a creature roster. At level properties, edit the
**Predator/prey profile (JSON)** field and enter an empty object to seed the
starter `reef-hunter` and `reef-minnow` species plus an explicit hunt
relationship. The inspector then exposes bounds, species, hunt relationships,
roster, refuges, occluders, puzzle tags, prey recovery targets and recovery
speed as structured JSON/numeric fields.

Species and relationship records use the version-1 schema enforced by the
custom-level validator. Species define an ecosystem role and behaviour/movement
parameters; relationships explicitly connect a predator species to a prey
species and choose an outcome and prey-recovery policy. The editor validates
JSON shape and bounds while editing, and the level validation panel reports
semantic errors such as invalid role/capability combinations, unknown species,
missing device references or missing recovery targets.

After defining a predator and prey species, choose **Predator actor** or
**Prey actor** in palette group 8 and click the canvas to place an actor.
Actors are selectable and movable; their inspector exposes species, active,
protected and huntable state. **Prey refuge** creates a resizable refuge
rectangle. Use the profile JSON fields to configure occluders, puzzle tags and
per-actor recovery targets. The runtime advances the authored roster during
custom gameplay and draws active/lifecycle states. A custom level must include
at least one species and one explicit hunt relationship before it can be
played. See `tests/test_editor_predator_prey_inspector.py` and the existing
predator/prey runtime tests for coverage.

### Light-network inspector

Imported optical networks expose bounce and segment limits as native numeric
inspector controls. Sources, mirrors, receivers and light-blocking obstacle
references are separated into their own collections. The canvas supports source,
mirror and receiver placement, selection, movement and deletion. It also draws
the bounded traced-ray preview and provides draggable, state-indexed mirror-normal
handles. Collection-level advanced edits remain available in the inspector.

### Canvas optical-component authoring

The Light mirror and Light receiver tools create canvas objects together with their required puzzle-device records. Mirrors use the schema's `deviceId` reference and a default horizontal normal; receivers use their puzzle-device ID. Both render distinct selection markers, can be selected, dragged or nudged, and delete their linked puzzle-device record with the optical component. Their geometry and device coordinates stay synchronized during editor movement. The editor also exposes draggable, state-indexed mirror-normal handles and a bounded optical ray-tracing preview; these are authoring aids, while the custom runtime remains responsible for evaluating the live network.

### Boss-station canvas authoring

Choose **Boss station** in palette group 8 (Boss/Mechanics), then click the canvas to place the station at that world position. The ring previews its activation radius. Select and drag the marker to reposition it; Delete removes the station profile. The inspector exposes trigger type (sonar or device), device reference, active state, objective-completion prerequisite, weakness-window duration, cooldown and station coordinates/radius. For device-triggered stations, add the referenced puzzle device first and choose it from the inspector. Imported guardian stations retain their source-authored coordinates, recovery requirements and timing values after JSON save/reload. The dedicated regression in `tests/test_custom_level.py` exercises place/select/hit-test, typed station configuration, movement and JSON round-trip before deletion; the guardian parity matrix drives both campaign and imported custom encounters through activation and expiry, with explicit rejection cases for an attacking, defeated or not-yet-recovered Level 18 guardian. These headless tests do not replace manual desktop/browser visual and gameplay acceptance.

### Canvas light-source authoring

The palette now includes a Light source tool. Clicking the canvas places a light emitter with a default rightward direction, range and color. Emitters render a direction/range guide, can be selected and moved/nudged, and can be deleted. This overlay is an authoring guide rather than a full optical ray-tracing preview.

### Currents, echo surfaces, kelp and gravity

The Current zone tool creates a directional rectangle. Select a current to edit
its flow vector, centre/overlap test, device requirements and speed multiplier.
Imported campaign zones preserve each source level's geometry rule: Levels
1–3, 5, 6, 8 and 19–21 use diver-centre tests, while Levels 10–12 and 14 use
player-body overlap.
Level 11's exclusion rectangle belongs to its school/companion entity-current
simulation and does not suppress the player's current. These distinctions are
covered by `tests/test_campaign_current_echo_parity.py`, which also checks
inactive gates and exact edge-touch behaviour.

The Echo Surface tool creates a sonar-return rectangle. Its material can be
selected from the inspector; surfaces are resizable from the canvas. Imported
Level 7, 8, 9 and 19 surfaces are used by the custom sonar systems. Level 7's
acoustic-memory recorder models stone, hollow and absorbing responses, including
attenuation from intersecting surfaces and occlusion by the absorbing wall. Its
chamber and console appear as a canvas overlay; bounds, console position/radius,
recording limits, replay timing, reveal duration, required surface IDs and cache
device can be adjusted in the objective inspector. The material/obstruction
campaign-vs-custom matrix is in `tests/test_campaign_current_echo_parity.py`.

The Kelp field tool requires at least one puzzle device. It creates a bounded
growth/entanglement field linked to the nearest device, and the linked device
can be changed in the inspector. Kelp fields can be selected and resized on the
canvas; the overlay indicates current growth and whether the linked controller
is active. The inspector exposes native gate controls: enable/disable the
blocking gate, edit its X/Y/width/height independently, and set its growth
threshold from 0 to 1. Gate width and height must be positive. The runtime
advances growth, applies current response and damps actors that contact grown
kelp; a gate platform is present exactly while its field growth meets the
configured threshold.

The Gravity field tool creates an attract/repel region. Its gate and polarity
devices are selectable from existing puzzle-device IDs. The overlay displays
whether the field is active, attracting or repelling. The custom runtime applies
the configured force and velocity limits to each active diver.

Campaign import also gives Levels 20–21 their source-authored root objects.
Level 20 has separate western and eastern weights: the World Tree anchor
attracts only the western weight after the root current opens, while the second
rune's repel anchor drives only the eastern weight after the hidden rune is
restored. Each weight is bounded and linked to its own cradle. Level 21's
Ragnarok gravity anchor attracts the final root anchor only after the World Root
valve opens; the sanctum wheel and aurora seal remain gated by the linked cradle.
These are real movable objects using the shared collision-aware magnetic
simulation, not timed position interpolation. Checkpoint snapshots retain their
physical positions and restore them into the movable-object simulation.

Imported Level 14 moving floes are editable as moving-platform objects. Their
water and current profiles are retained in the object inspector, while the
custom runtime simulates buoyancy, valve-driven drift and mooring.

### Breath and pressure profiles

Campaign import extracts the authored Level 13 breath zone and five air pockets,
Level 16's device-gated directional pressure field, and Level 18's crush-depth
zone, conditional safety domes, directional fields and pressure-coil/relay network.
The custom runtime builds the shared breath and pressure systems from these
versioned profile records. These mechanics currently have no dedicated canvas
palette tools; their profile collections are edited through the advanced
inspector. See the RW-4 import and runtime regression coverage in
`tests/test_custom_level.py`.

## Examples

- [`examples/tutorial_reef.orcalevel.json`](examples/tutorial_reef.orcalevel.json) — compact platforming tutorial.
- [`examples/guardian_arena.orcalevel.json`](examples/guardian_arena.orcalevel.json) — Coral Warden boss arena.
- [`examples/ruin_colossus_arena.orcalevel.json`](examples/ruin_colossus_arena.orcalevel.json) — second boss arena (Ruin Colossus).
- [`examples/enemy_showcase.orcalevel.json`](examples/enemy_showcase.orcalevel.json) — all 15 regular enemy types with representative collectibles and hazards.
- [`examples/switchgate_reef.orcalevel.json`](examples/switchgate_reef.orcalevel.json) — device-based `complete_devices` objective with an interactive switch.
- [`examples/mechanics_showcase.orcalevel.json`](examples/mechanics_showcase.orcalevel.json) — combined authoring reference for ordered device sequences, movable/magnetic objects, ecosystem and current fields, echo surfaces, gravity, moving platforms, gated kelp, predator/prey, light routing, breath and pressure profiles.

These are format examples, not evidence of runtime, desktop, browser or screen-reader acceptance. The mechanics showcase is a combined schema example and includes a sonar-triggered boss station; it does not replace per-family interactive play-test evidence.

## Automated editor acceptance checks

Run the following from `ports/pygame/`:

```bash
py -m pytest -q tests/test_editor_acceptance.py tests/test_editor_accessibility.py tests/test_editor_architecture.py tests/test_editor_fuzz.py tests/test_narration.py
```

The acceptance tests cover resizable-layout drawing at 960×540, 1280×720,
1920×1080 and 2560×1440; both UI-scale limits and persistence; and procedural
palette icons when enemy/guardian sprite preview loading is forced to fail.
The existing keyboard-only walkthrough and narration-adapter tests are included
in the CI acceptance job.

A dedicated GitHub Actions workflow runs these headless checks on Ubuntu,
Windows and macOS and builds the Pygbag package on Ubuntu. The OS matrix uses
SDL's dummy video/audio drivers: it is automated cross-platform regression
coverage, not a real native-window or physical HiDPI session. A successful
Pygbag build is not a browser play-test.

## Automated editor interaction fuzzing

Run `py -m pytest -q tests/test_editor_fuzz.py` from `ports/pygame/` to
exercise the real window-backed editor under SDL's dummy video driver. The
regression runs eight fixed random seeds with 30 events per seed, mixing mouse
motion/buttons, wheel scrolling, keyboard down/up and text input. It calls
`Editor.handle()` and `Editor.draw()` after every event. It deliberately avoids
the production `Editor.run()` exception catcher so unexpected errors fail the
test directly. This automated headless regression is not a substitute for
desktop, browser, assistive-technology or cross-platform acceptance.

## Verification status

This document is an implementation and control reference, not a platform acceptance report. The latest uploaded full-suite report was generated 2026-12-15 at 12:41 UTC on `f84a05f`: 1,374/1,375 passed, with one failure in single-click `shade_plate` placement. PR #204 fixed that issue and merged as `41769d0`, but no fresh full-suite report or GitHub Actions/check result is recorded for the merge. The Level 20–21 root-object changes on the current follow-up branch have not been tested. Passing headless tests do not establish native desktop or browser acceptance.

- **Windows desktop — Verified on:** No manual window session recorded; no Actions matrix result was returned for this commit.
- **macOS desktop — Verified on:** No manual window session recorded; no Actions matrix result was returned for this commit.
- **Linux desktop/headless — Verified on:** The latest uploaded suite had 1,374 passing tests and one failure on `f84a05f`; the reported failure was fixed in PR #204, but the merge has no refreshed test report. No interactive desktop session is recorded.
- **Resize/layout — Verified on:** All four simulated sizes (960×540 through 2560×1440) passed in the latest report. Native monitor DPI scaling is not certified.
- **UI scale — Verified on:** Both 0.75 and 1.25 limits plus persisted settings passed in the latest report.
- **Keyboard-only — Verified on:** The synthetic-event authoring/save/play-runtime walkthrough passed in the latest report. It is not a human-operated desktop session.
- **Pygbag/web — Verified on:** A packaging workflow is configured, but no workflow run or browser play-test is recorded for this commit.
- **Screen reader — Verified on:** Standalone editor focus announcements use the shared narrator adapter and have synthetic regression coverage. No physical screen-reader/Braille session or browser speech acceptance is recorded.
- **Sprite fallback — Verified on:** Forced enemy/guardian preview-failure coverage for the palette passed in the latest report.

For the current implementation status, remaining gaps and verification requirements, see [Part A of the agent brief](LEVEL_EDITOR_AGENT_BRIEF.md#part-a--current-state-and-remaining-work). Do not treat the automated report as a native desktop, browser or source-parity sign-off.
