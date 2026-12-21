# Module requirements (derived from the current Pygame source)

Requirements recorded from reading `orca_game/` against its tests. Each section states what the module must keep doing, the interfaces other modules rely on, and open gaps. Review status per module is tracked in [SOURCE_REVIEW_LEDGER.md](SOURCE_REVIEW_LEDGER.md). Code wins over this document; when they disagree, fix both in one change. "Open gap" items are observations from reading the code, not verified defects, unless stated.

## 1. Foundation

### `models.py`
- `Platform` is a frozen world-space rectangle: `width` and `height` must be positive and `angle` finite, otherwise `ValueError`. `angle` is radians, positive clockwise in screen coordinates; it only affects one-way platforms (rotated top edge about the centre). `id` defaults to the empty string; stable IDs must be set for authored platforms.
- `Player` is mutable runtime state with defaults `x 80, y 300`, base size 66 × 43, `facing` ±1. Effective `width`/`height` are `base × size_scale`; `size_scale` and `jump_scale` carry power-up effects. Current-flow fields (`current_flow_x/y`, `current_surf_multiplier`, `is_surfing_current`) are written by the environment step and read by physics. Kelp-anchor fields (`kelp_anchor_id`, `kelp_anchor_launch_impulse`) belong to the Kelp Forest anchor mechanic.
- `Projectile` is the player seedshot: radius 5, damage 1, `alive` flag. Anything that survives save/load must be serialised by the owning system, not by `models.py`.

### `config.py`
- Holds the logical canvas (960 × 540), target 60 FPS, fixed step 1/60 s, physics clamp 1/30 s, world height 840, ground line 480, level start (80, 432), camera lead 0.36 and the background gradient. All gameplay modules import these rather than redefining them.
- Open gap: the module docstring refers to `src/game-config.js` and `OrcaPhysics.js`, which no longer exist on `main`; point it at tag `javascript-final`. `WORLD_WIDTH` is 4,800 while `Camera` defaults to 24,000; the actual level width must always be passed to the camera.

### `camera.py`
- Follows the lead player with the horizontal lead 0.36 of the viewport and vertical target 55 % of the viewport height, clamped to `[0, world − viewport]`. With a partner the focus is the midpoint of both centres. `look_ahead_y` shifts the vertical target and `allow_above_world` lets the camera go up to `min(0, look_ahead_y)`; this is used by the Arctic surface.
- Requirement: `world_to_screen` is a pure offset. Rendering code must not apply its own camera maths.
- Open gap: with no partner the horizontal focus is `player.x` (left edge) but with a partner it is the centre. Decide whether solo play should use `center_x`; the difference is half the player width (33 px at base size) and would shift every solo screenshot, so any change needs a test and a parity note.

### `controls.py`
- `InputState` maps held key names to the ten actions `left right up down shoot interact sonar call_whistle call_pulse call_contact`. Key names are lower-cased and normalised through `KEY_NAME_ALIASES` (`return`, `keypad enter`, `/` and `slash` all become `enter`; keypad operators become `keypad decimal/multiply/add/subtract`).
- `configure_bindings` requires every action to be present, every key non-empty and distinct; any change releases all held keys. Invalid bindings raise `ValueError` and leave the previous bindings unchanged.
- Cross-player aliases (`KEY_TO_ACTION`) apply only while the bindings equal one of the two built-in layouts; customised bindings are strict and never inherit aliases. Player 2's default layout (arrows, `enter`, `keypad 0`, …) must stay equal to `save_data.DEFAULT_CONTROL_BINDINGS["player2"]`; a test should assert this equality.
- Event handlers translate keys to `press_key`/`release_key`; gameplay reads only `is_down`/`pressed_actions`.

### `display_scale.py`
- Letterboxed scaling of the fixed logical canvas into any window size: `fit` returns `(scale, left, top, width, height)` with sizes of at least 1 px; `to_logical` inverts it with rounding. `map_event` converts mouse position and `rel` and touch `x`/`y` (normalised and clamped to 0–1 inside the canvas area) and returns other events unchanged. `present` fills the window black and uses `smoothscale` only when the sizes differ.
- Pygame is imported lazily so `fit` and `to_logical` stay unit-testable without Pygame.
- Open gap: touch coordinates are clamped into the canvas, so a touch in the letterbox bars lands on the canvas edge instead of being ignored. Confirm this is intended for menus.

### `physics.py`
- `SwimPhysics.update` clamps `dt` to `[0, 1/30]`, accelerates toward `move_speed × size_scale` horizontally (acceleration 1,800) and `swim_speed × jump_scale (upward only)` vertically (1,400), and applies exponential drag `exp(-8·dt)` on any axis with no input. There is no gravity; vertical motion is swim input only.
- Current surfing: `current_surf_multiplier` is clamped to 1–1.4 and applies only while input and flow have cosine alignment ≥ 0.5; `is_surfing_current` is set from it each step. Non-finite flow or multiplier values are treated as no flow.
- Collision order is fixed: move X and resolve against solid platforms, move Y and resolve (solid, then one-way), then compute `grounded`, then the rotated one-way resolution. One-way platforms only catch a descending player whose previous bottom was at most 2 px below the top; rotated one-way platforms catch on the top face using the normal projection (support ≤ 0.75, previous support ≥ −2) and remove the normal velocity component. Swimming up through one-way platforms stays free.
- `grounded` is true only when `|vy| < 0.01`, the feet are within 0.5 px of an unrotated top, or the rotated resolver reports support. `animation_state` is `swim` when either speed exceeds 12, otherwise `idle`.
- Open gap: there is no world-bounds clamp in physics; level bounds are enforced elsewhere (`game.py`). Verify that the leftmost bound and the exit side cannot be passed by a fast surf at the 1/30 s clamp.

### `visuals.py`
- Four accessible palette presets (`ocean`, `twilight`, `abyss`, `sunrise`), each with label, two background hex colours, terrain and trim colours and `primary`/`accent` RGB tuples. Menu labels and the saved palette setting use these keys; adding a key needs a save-validation update.

### `journal.py`
- `SPECIES_CATALOG` is the single catalogue of creatures, guardians and flora; entries are `(id, name, realm, category, runtime type, note, source URL)`. IDs are stable save keys and mirror the removed JavaScript `species.js`; do not rename them. The lookup tables are `SPECIES_BY_ID`, `SPECIES_BY_TYPE` (creature and flora) and `SPECIES_BY_GUARDIAN`.
- `sanitize_species_ids` drops non-strings, unknown IDs and duplicates, preserving order. `realm_progress` returns `(realm, found, total, reward, mark, complete)` for the seven realms. `nearest_species` returns the nearest living, unrecorded target within the sonar radius (default 680), looking at enemies, ambient decorations and guardians, and ignores `dead`/`defeated` targets.
- Requirement: every enemy type produced by `enemies.py`, every guardian ID in `bosses.py` and every ambient flora kind in `world.py` must resolve through these tables, or be intentionally excluded; add a test that fails when a new type has no journal entry.
- Open gap: several entries carry a note that is not a species fact (the guardian "Guardian record" lines); keep them factual and avoid claims the code does not implement.

### `narration.py`
- `Narrator` speaks short announcements without blocking the frame loop. Desktop order: installed screen reader through `accessible_output3`, then `pyttsx3`; Pygbag (`emscripten`) uses the browser `speechSynthesis`. Messages are truncated to 500 characters; the desktop queue holds 8 and drops the oldest. Disabled, unavailable or empty input is a no-op. `set_enabled(False)` cancels browser speech; `close()` drains the queue and joins the worker thread with a 1 s timeout.
- Failure is reported through `available` and `error`, never raised into the game loop.

### `surface.py` (partial)
- `SurfaceProfile` is the validated Arctic surface contract: finite values, positive waterline, breach speed, gravity, airtime, spyhop hold and offset; `0 < surface_drag ≤ 1`; at most 16 openings, each with an ID and positive size. Only the Arctic world opts in (`arctic_surface_profile`: five holes at x centres 480, 1,510, 2,580, 3,690 and 4,470, waterline 70).
- Remaining (not yet reviewed): `SurfaceState` transitions, crossing rules and `Game` integration.
