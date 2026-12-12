# Pygame custom levels and editor

The Python/Pygame port includes a versioned JSON level format and an in-app editor.

## Launch

From `ports/pygame/` after installing the project:

```sh
py -m orca_game.editor
py -m orca_game.editor examples/tutorial_reef.orcalevel.json
```

The editor currently provides a scrollable world canvas, a placeable palette, selection/move, grid and zoom controls, validation feedback, and JSON open/save dialogs. Use Ctrl+S to save, Ctrl+O to open, Ctrl+Z/Ctrl+Y for undo/redo, G for the grid, +/- to zoom, Delete to remove a selected item, and F1 for the shortcut reminder. Files created from the editor are stored under `custom_levels/`.

## File format v1

Files use UTF-8 JSON with the `.orcalevel.json` extension. The root object has `format: "orca-level"` and `version: 1`. Its main fields are:

- `name`, `author`, `description`, `realm`
- `width`, `height`, `start: {x,y}`, `exit: {x,y,w,h}`
- `background: {top,bottom}` and `theme: {terrain,trim,accent,detail,style}`
- `objective: {type}` and optional `boss: {id}`
- `platforms`: `{id,x,y,w,h,one_way,angle}`; enemy platform references use platform IDs
- `hazards`: `{id,kind,x,y,w,h}`
- `decorations`: `{kind,x,y,scale}`
- `enemies`: `{id,type,x,y,platform}`
- `collectibles`: `{id,kind,power_up?,x,y}`

Supported objectives are `reach_exit`, `collect_all_badges`, `collect_n`, `defeat_boss`, and `defeat_all_enemies`. The loader/validator reports structural errors separately from warnings. Unknown top-level fields are retained when the document is loaded and saved, allowing forward-compatible extensions.

The pure-Python conversion and IO functions live in `orca_game.custom_level`: `loads_level`, `load_level`, `dumps_level`, `save_level`, `validate_level`, `to_campaign_level`, and `from_campaign_level`. Saving uses a temporary file and atomic replacement, retaining the previous version as `.bak`.

## Current scope

The format and editor are being delivered in phases. The editor UI is an authoring shell; full runtime play-test integration, complete properties editing, keyboard-only command parity, autosave/recovery, and custom-run campaign isolation are still in progress. Special authored mechanics such as currents, pressure domes, bespoke puzzle devices, and ice floes remain outside v1.
