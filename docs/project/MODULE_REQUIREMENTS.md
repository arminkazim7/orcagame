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

### `surface.py`
- `SurfaceSystem` keeps one `SurfaceState` per player index (non-negative `int`; anything else raises). Two APIs coexist: the integrated path built from a `SurfaceProfile`, and a compatibility path built from `surface_y` + `SurfaceOpening`s (unique IDs required, `breach_damping` in (0, 1], default 0.72) used by `try_cross`/`resolve_return`.
- Integrated rules (`update_after_swim`, dt clamped to 0.05 s): the ice roof is solid everywhere except inside an authored opening, where "inside" means the player's centre x lies within the opening. Ice top is `waterline − 10`. Crossing the waterline upward outside an opening stops the player at the waterline; inside an opening a breach needs `vy ≤ −breach_min_speed` (default 155 in the profile, 175 in the compatibility constructor) and starts the airborne state; slower crossings settle at `waterline − height + spyhop_offset` and accumulate `spyhop_seconds` while up is held, turning on `spyhop_active` after `spyhop_hold_seconds`. A spyhopping diver stays pinned while up is held and inside the opening and ends the state when either stops.
- Airborne motion (`update_airborne`): gravity `air_gravity`, horizontal drag `surface_drag` per step, ends on timeout (`max_airtime`), on touching the waterline inside an opening (returns to the water) or on touching the ice top outside an opening (lands on top of the ice and can swim to find a gap).
- Camera look-ahead: `camera_look_ahead(player)` scales up to −105 px with proximity (within 180 px of the waterline) and upward speed; the state-based `camera_lookahead()` returns −108 while any diver is airborne, −82 while spyhopping, otherwise 0.
- Persistence: `resume_state` emits `{"version": 1, "states": {"0": {airborne, airtime, spyhop_seconds, spyhop_active, breached}}}`. `validate_resume_state(data, coop=…)` accepts exactly that key set, index keys `"0"` (and `"1"` in co-op), booleans that are real `bool`s, and must be called before any field is mutated.
- `reset(player_index=None)` clears one or all diver states; `update_*` returns `{airborne, spyhop, opening, breached}`.
- Open gap: the two APIs have different breach-speed defaults (155 vs 175) and the compatibility API is only needed by the original tests; once no caller uses `surface_y`/`openings`, remove it so one rule set remains.

### `moving_platforms.py`
- `MovingPlatformSet` is the data-driven floe runtime for custom levels and Level 14. Each definition needs `id, x, y, w, h, target_x`; `x, y` are the centre. Motion state per ID: position, velocity, angle (clamped to ±0.18 rad) and angular velocity (clamped to ±1.25).
- Collision: `platforms()` returns one one-way `Platform` per floe, 16 px thick, positioned at the rotated top edge with `id = "moving-platform-<id>"`; riders are carried by `carry()` using the previous transform.
- Update (dt clamped to 1/30 s): vertical buoyancy spring `buoyancy_stiffness` (15) toward the authored `y`; optional `water` basin (surface eases at `transition_speed` 90 toward `active_surface_y` when its `valve_device` equals `device_value`; buoyancy and exponential drag scale with submerged fraction); optional `current` zone (flow ×2 acceleration plus torque 0.06) gated by `device_id`; player pushes from either end when the relative speed exceeds 12 and the player is within `push_band` (15), with impulse capped by `max_push_acceleration` (520) and speed by `max_speed` (185); horizontal damping 3.6; position clamped to `min_x/max_x` (default `x`..`target_x`) and `min_y/max_y` (default `y ± 22`).
- Mooring: docked when within `mooring_radius` (12) of `target_x` and slower than `dock_speed` (22); docking snaps to `(target_x, y)`, zeroes velocity and angle, writes `states[id] = 1` (0 otherwise) and `states[mooring_device] = bool(docked)`.
- Open gap: definitions are read with `float(item[...])` and no validation here; bounds and required keys must be validated by the custom-level validator. Add a test that every Level 14 definition satisfies `min_x ≤ x ≤ target_x ≤ max_x`.

### `movable_objects.py` (partial)
- Pushable stones and magnetic objects share `ObjectSpec` (centre-based `w/h`, `bounds` as min_x/max_x/min_y/max_y, optional `stops`, `snap_radius` 34, `initial_position`) with `MagneticFieldSpec` for attract (polarity 1) / repel (polarity 2) fields. An object needs an initial position or at least one stop, otherwise `ValueError`.
- Positions are plain `{"x", "y"}` dicts so they survive the resume snapshot. `nearest_stop` returns the nearest stop within `snap_radius`, else −1 (the object's discrete puzzle state). `clamp_to_bounds` snaps to a hard bound within 0.25 px.
- A moving swimmer touching an object pushes it by `vx × 0.55` (cap 180) and `vy × 0.45` (cap 150) per second, with dt clamped to 0.05 s, skipping locked objects and respecting solids.
- Remaining (not yet reviewed): `resolve_player_object_collisions`, `apply_magnetic_fields`, `apply_ecosystem_fields` and `step`.

### `world.py` (partial)
- `CampaignLevel` is the immutable catalogue record for one level: identity (`number`, `id`, `name`, `world_id`, `world_name`), geometry (`width`, `height`, `start`, `exit_bounds`, `platforms`, `hazards`), scenery, `enemy_spawn_points` (each tied to a `platform_index`), `collectibles`, optional `boss_id` and the per-mechanic data blocks (`surface_profile`, `puzzle_devices`, `movable_objects/fields`, `ecosystem_fields`, `current_zones`, `echo_surfaces`, `sonar_range` 800, `light_network`, `breath_profile`, `pressure_profile`, `gravity_fields`, `moving_platforms`, `kelp_fields`, `predator_prey`). Mutable per-run state must never be stored here; `create_campaign_level` returns fresh data on every call.
- `create_campaign_level(n)` supports 1–21 and raises `NotImplementedError` otherwise. It adds two flora decorations per level at 28 % and 73 % of the level width, chosen from the realm table by `(n − 1) mod 3`.
- Checkpoints snap to the nearest platform top (`_checkpoint_position`: x clamped to `platform.x + 8 … platform.x + width − 38`, y = top − 15).
- Verified gap: the secondary flora kinds (21 kinds such as `flora-sea-fan`, `flora-urn-kelp`, `flora-rune-fan`) appear in the levels but have no `journal.py` entry, so they can never be discovered; the JavaScript reference at commit `1306e2fe8e` has no flora at all, so this is a port-side decision. Either add 21 catalogue entries (save-compatible, IDs are save keys) or document that only the primary kinds are collectible.
- Remaining (not yet reviewed): per-level authored data (`_create_*` functions, 1,100 lines); these are covered by `tests/test_level_*.py` and the level contracts in `docs/level-design/`.
