# F-05 The Surface — implementation handoff

- Agent number and module: Shared Pygame environmental mechanics; first isolated implementation slice.
- Source files created/modified: `ports/pygame/orca_game/surface.py`, `ports/pygame/tests/test_surface.py`, `ports/pygame/README.md`.
- Public API: `SurfaceOpening(id, x, width)`; `SurfaceSystem(surface_y, openings, minimum_breach_speed=175, breach_damping=0.72)`; `opening_for(player)`, `try_cross(player, previous_top=None)`, and `camera_look_ahead(player, maximum=105)`.
- Dependencies and expected interfaces: Existing `Player` model; does not replace `SwimPhysics`, `BreathSystem`, or `Camera`.
- State fields read: Player world position, dimensions, and vertical velocity.
- State fields this module may mutate: Player y-position and vertical velocity only when a crossing attempt is blocked or successfully damped.
- Setup and usage instructions: Level authors must supply the actual surface Y coordinate and stable, authored opening IDs/widths. Call `try_cross` after the movement step with the pre-step player top; use `camera_look_ahead` as a bounded camera offset.
- Test command: `python -m pytest tests/test_surface.py` from `ports/pygame/`.
- Tests actually executed: Not run in this environment.
- Passed / failed / not run: Not run; no test result is claimed.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Partial. The isolated crossing/momentum/camera model and focused tests are added but are not integrated into gameplay.
- Known issues and limitations: No authored surface geometry is configured; no live breach/return state, spyhop animation/camera integration, surface rendering, or air-hole-to-surface route has been connected. The thresholds are defaults for the reusable primitive, not a claim of source-tuned parity.
- Integration notes and initialization order: Configure the system from authored level data; invoke after `SwimPhysics.update` before world-bound clamping; feed its camera offset into `Camera.follow`. Keep per-diver state independent when adding co-op surface transitions.
