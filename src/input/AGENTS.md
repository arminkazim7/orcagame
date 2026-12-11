# src/input/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. The code wins over this file.

## controls.js — player controls used by the game
Requirements implemented:
- **Control names** (`CONTROL_NAMES`): `left`, `right`, `jump`, `down`, `shoot`, `interact`, `sonar`, `callWhistle`, `callPulse`, `callContact`, `shadeRecord`, `shadePlay`, `dropThrough`.
- **Solo layout** (`SOLO_KEYS`): arrows and WASD move; Space/ArrowUp/W swim up; S/ArrowDown swim down; X or F shoot; E interact; Q sonar; C whistle; V low pulse; B contact call; R record shade; T play shade.
- **Two-player layout** (`COOP_KEYS`): player 1 on the left hand (A/D/W/Space/S, F or X shoot, E, Q, C, V, B, R, T); player 2 on the arrows plus numpad (arrows move, Enter/NumpadEnter/Slash shoot, Numpad0 interact, NumpadDecimal sonar, NumpadMultiply/Add/Subtract calls, NumpadDivide/Numpad5 shades). In co-op mode the solo bindings are not used.
- `resolveKey(code, playerCount)` returns the `{ slot, action }` pairs for a key (empty for unbound keys); `codeForEvent(event)` uses `event.code` and falls back to `event.key` for synthetic events; `PREVENT_DEFAULT_CODES` lists keys the browser must not act on (scroll, quick-find, button activation); `CONTROL_HINTS` holds the printed hint strings for menus; `CONTROL_ALIASES` maps legacy key names/characters to controls for `input.isDown(alias)`.
- `createInputController({ linked })` returns a controller object with a boolean property per control, `isDown(action)` (alias-aware), `setControl(action, pressed)` (returns false for unknown controls; `dropThrough` also sets `down` and `jump`) and `releaseAll()` (also releases every linked controller, so releasing player 1 releases player 2).
Invariants: changing a binding changes the printed hints in `CONTROL_HINTS` and the player-facing guide in the same change. This module is separate from `engine/InputManager.js`, which the game does not use.
Tests: `tests/input/controls.test.mjs`, `tests/input/PuzzleControls.test.mjs`, `tests/integration/coop.test.mjs`.
