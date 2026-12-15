# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to setup and run instructions. Implementation status, parity gaps, open acceptance work and the contribution rules are in [AGENTS.md](AGENTS.md).

## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The latest uploaded full-suite report (2026-12-15, commit `f4f13dd`) records 1,358 passed / 1,358 tests, with no failures or errors. This verifies automated tests only; desktop, Pygbag/browser and full source-parity acceptance remain open. See [AGENTS.md](AGENTS.md) for the module-by-module parity map, verified gaps and the open playtest/acceptance list. The F-06 authored custom ecosystem runtime now connects predator capture outcomes to grouped school scatter/reform and includes deterministic school-member checkpoint state; this branch's new regressions still require execution, and direct-refuge routing is not general multi-waypoint pathfinding. Campaign mechanic parity also preserves finite orientation cycles for imported light mirrors and the Level 19 three-state gravity controller, and adapts the Level 11 ordered spore-bell/fan gates and Level 12 tide-light/root-pillar sequence. Campaign-to-custom parity is still partial for other bespoke levels, and the new focused regressions still require execution.

## Requirements and setup

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install the port and its test/browser dependencies from this directory:

```powershell
py -m pip install -e ".[test,web]"
```

Node.js and npm are not required for the Python test suite.

## Run and verify

Run the desktop game:

```powershell
py main.py
```

Run the tests:

```powershell
py -m pytest
```

Package for the browser:

```powershell
py -m pygbag .
```

Pygbag serves the local build at the address it reports (normally `http://localhost:8000`). The app uses an asynchronous `main()` loop and yields with `await asyncio.sleep(0)` each frame. Source sprite sheets are stored under `assets/`; the runtime does not request remote game assets.

## Developer shortcuts

These are development shortcuts for selecting content directly; the normal title and stage selectors remain available.

| Shortcut | Starts |
|---|---|
| F1–F21 | Campaign Levels 1–21, respectively |
| Ctrl+B, Ctrl+N, Ctrl+M, Ctrl+G, Ctrl+H, Ctrl+J, Ctrl+K | Echo 1–7, respectively |

For gameplay controls and in-game menu instructions, use the [main README](../../README.md).

## Technical references

- [Port agent file](AGENTS.md) — module parity map, gaps, open acceptance work, porting workflow, rules and checklists.
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)

## Custom level editor

The Pygame port includes a versioned `.orcalevel.json` format, a desktop editor and a custom-level runtime. Launch the editor with `py -m orca_game.editor` or `py main.py --editor`; launch a saved custom level directly with `py main.py --level examples/tutorial_reef.orcalevel.json`. In the editor, F5 starts a play-test in the same window and Esc returns to the editor. Custom runs are isolated from campaign progression and resume saves.

The editor includes a searchable palette, original enemy/boss palette previews with fallbacks, an interactive properties inspector, resize handles, multi-object align/distribute and a clickable mini-map. See [LEVEL_EDITOR.md](LEVEL_EDITOR.md) for the schema, shortcuts, validation and current limitations. Example files: [tutorial reef](examples/tutorial_reef.orcalevel.json), [guardian arena](examples/guardian_arena.orcalevel.json), and [enemy showcase](examples/enemy_showcase.orcalevel.json).

The title screen and Expedition Atlas also include a **Custom Levels** catalog (shortcut `U`). It lists `custom_levels/*.orcalevel.json` with author and validation status; Enter launches a valid file and Esc returns to the previous menu. Invalid files remain visible with an error instead of crashing the menu. Custom runs do not write campaign progression or resume saves. See [LEVEL_EDITOR.md](LEVEL_EDITOR.md) for the full workflow.
