# Pygame editor keyboard-only walkthrough

This walkthrough describes a keyboard-only authoring sequence. A corresponding regression test exists at `tests/test_editor_accessibility.py::test_keyboard_only_walkthrough_builds_saves_and_runs_mechanics`; that test was not run for this WP-9 handoff, so the sequence is not being reported as verified.

## Start and place

1. Launch the editor with `py -m orca_game.editor`.
2. Press `8` to open the Boss/Mechanics palette group.
3. Press `Ctrl+K`, type `movable object`, then press `Enter` to arm that tool.
4. Press `Enter` again to place the object at the placement cursor.
5. Press `Ctrl+K`, `Ctrl+A`, type `movable stop`, then `Enter`. Press `L` twice and `I` once; press `Enter` to add the first stop. Press `L` twice and `K` once; press `Enter` to add the second stop.
6. Use the same palette-search sequence for `magnetic field`, then press `Enter` to place it. If needed, the editor creates its controller and target object prerequisites.
7. Search for `current zone`, move the cursor with `L` three times, and press `Enter`.
8. Search for `surface profile`, move the cursor with `I` twice, and press `Enter`.

## Save and play

- Press `F6` to inspect validation; fix any structural errors before play-testing.
- Press `Ctrl+Shift+S`, type a filename, and press `Enter` to save.
- Press `F5` to play-test; press `Esc` to return to the editor.
- `I/J/K/L` move the placement cursor by one grid step; hold `Shift` for ten grid steps. `Enter` places the active tool. Arrow keys continue to nudge the selected object.
- Hold `Space` and left-drag to pan the canvas.

## Text editing and import

- `Ctrl+L` edits level name, author, description and realm. `Tab` moves between fields.
- `P` on an object opens native editing for string properties. Use caret arrows, `Home`/`End`, `Shift+Arrow`, `Ctrl+A`, `Ctrl+C`, `Ctrl+X`, and `Ctrl+V`. Clipboard access depends on the desktop platform.
- `Ctrl+I` opens all 21 authored campaign levels. Use arrow keys to inspect realm/name and the summary of preserved mechanic source versus currently editable geometry; press `Enter` to import.
- `Esc` closes the active dialog or exits a focused control.

## Accessibility and verification notes

- Focused palette entries, inspector fields, menu items, import rows and text inputs use a high-contrast outline.
- UI scale is intentionally clamped to 0.75–1.25 (75–125%) so the current fixed side panels remain usable; it does not claim 100–200% support.
- Selection, validation and play-test changes appear in the editor status line. There is no bundled speech/screen-reader backend, so spoken output is not claimed.
- The regression test is intended to drive keyboard events, validate, save/reload and construct the playable runtime. It was not executed for this handoff. Manual desktop testing on Windows, macOS and Linux and screen-reader verification also remain outstanding.
