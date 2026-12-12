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
- Ctrl+N new document; Ctrl+I import an authored campaign level (enter 1–21).
- Ctrl+Z / Ctrl+Y undo and redo; Ctrl+C / Ctrl+X / Ctrl+V copy, cut and paste; Ctrl+D duplicate.
- Ctrl+L opens a level-property field editor. Press P with an object selected to edit a property using `field=value`.
- Arrow keys nudge the selection; Shift+Arrow nudges by ten grid steps; Alt+Arrow nudges by one pixel. Tab cycles through placed objects in horizontal order.
- Enter places the armed palette item at the last cursor position. Drag with platform, hazard or exit tools to size a rectangle; click places a sensible default. Drag on empty canvas space with Select to box-select objects. Select a platform/hazard/exit and drag one of its eight handles to resize; drag the platform's upper handle to rotate in 5° increments (hold Shift for free rotation). Alt-drag moves/resizes without grid snapping. G toggles the grid; Shift+G cycles 10/20/40/80 px; S toggles snapping.
- Home/End jump the camera to the start/exit; +/- zoom; 0 resets zoom.
- F1 or ? opens the shortcut overlay; F5 play-tests; Shift+F5 starts at the cursor/checkpoint; F6 toggles validation; F7 toggles IDs/patrol/boss/jump-reach overlays; F8 toggles the clickable mini-map.

The editor includes procedural palette icons, an in-app file list and filename entry, authored-level import, rectangle placement and resize/rotate handles, multi-selection, cursor-anchored zoom, overlays and a clickable mini-map, basic keyboard property editing, undo/redo, validation feedback, periodic recovery autosave and an autosave recovery prompt. Files are stored under `custom_levels/`; only autosave artifacts are git-ignored.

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

Supported objectives are `reach_exit`, `collect_all_badges`, `collect_n` (target `badge`, `powerup`, or `either`), `defeat_boss`, and `defeat_all_enemies`. The loader/validator reports structural errors separately from warnings. Unknown top-level fields are retained when the document is loaded and saved, allowing forward-compatible extensions.

The pure-Python conversion and IO functions live in `orca_game.custom_level`: `loads_level`, `load_level`, `dumps_level`, `save_level`, `validate_level`, `to_campaign_level`, and `from_campaign_level`. Saving uses a temporary file and atomic replacement, retaining the previous version as `.bak`.

## Examples

- `examples/tutorial_reef.orcalevel.json`: compact platforming tutorial.
- `examples/guardian_arena.orcalevel.json`: boss arena with a valid wide final platform.
- `examples/enemy_showcase.orcalevel.json`: all 15 regular enemy types and the collectible/hazard set.

## Current limitations

This is an incremental editor implementation, not yet the full UX in `LEVEL_EDITOR_AGENT_BRIEF.md`. The canvas still lacks box selection, multi-selection alignment/distribution, context menus, palette tabs/search, real enemy/boss sprite previews, a full numeric/dropdown/colour properties panel, file rename/delete, per-level autosave recovery history, UI scaling and the complete keyboard menu-navigation model. Play-test uses the real runtime but has not yet been manually acceptance-tested on desktop platforms. Special authored mechanics such as currents, pressure domes, bespoke puzzle devices and ice floes remain outside v1.
