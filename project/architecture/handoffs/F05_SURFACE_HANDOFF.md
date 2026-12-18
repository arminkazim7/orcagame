# F-05 The Surface — implementation handoff

- Agent number and module: Shared Pygame environmental mechanics; integrated Arctic surface traversal slice.
- Source files created/modified: `ports/pygame/orca_game/surface.py`, `environment.py`, `world.py`, `game.py`, `camera.py`, `renderer.py`, `resume_data.py`, `tests/test_surface.py`, `README.md`, and `MIGRATION_STATUS.md`.
- Public API: `SurfaceProfile`, `SurfaceSystem`, `arctic_surface_profile()`, per-diver `state_for()`, `update_after_swim()`, `update_airborne()`, `camera_lookahead()`, `resume_state()`, `validate_resume_state()`, and `restore_resume_state()`.
- Dependencies and expected interfaces: Existing `Player`, `InputState`, `SwimPhysics`, `BreathSystem`, `Camera`, and `CampaignLevel` data models. The surface system is opt-in via `CampaignLevel.surface_profile`.
- Authored integration: Campaign Levels 13–15 use the five existing under-ice breath-pocket coordinates as openings in a waterline at Y=70. Non-Arctic campaign levels and Tide Trials do not instantiate surface traversal.
- Behavior: Ice cover blocks upward crossings outside openings. An upward crossing through an opening requires the authored minimum vertical momentum; a successful breach follows a bounded ballistic arc with water/air drag; re-entry is permitted only through an authored opening, while solid ice blocks other returns. Low-speed upward contact at an opening supports a held-input spyhop. Camera look-ahead is updated during play and restored with the run.
- Per-diver state: Breath, grace and damage timers are independent for P1/P2. Surface airborne/spyhop state is also independent. Checkpoint and void-fall recovery reset the affected diver's air and surface state.
- Persistence: Resume snapshots include validated per-diver breath timers and surface airborne/spyhop timers/flags, in addition to the player's motion state. Validation rejects malformed, non-finite, out-of-range and unowned co-op state. JavaScript live-save import remains unchanged and does not claim support for this Pygame-only extension.
- Test command: `python -m pytest tests/test_surface.py tests/test_environment.py` from `ports/pygame/`.
- Tests actually executed: Not run in this environment; GitHub Actions has no run for the current feature head.
- Passed / failed / not run: Not run; no test result is claimed.
- Requirement status: Intentional Pygame-only Arctic traversal extension; its scope is documented in `ports/pygame/AGENTS.md` under *Port-only features*. This is not a pending source-parity feature.
- Source parity decision: The JavaScript reference defines under-ice breath zones but no waterline crossing, breach, ballistic re-entry or spyhop. Pygame owns these additional actions; no JavaScript behavior is implied or required.
- Remaining acceptance: Run focused and full pytest suites, inspect the desktop build, and package/run Pygbag in a browser. These are runtime-quality gates, not PP-6 documentation or source-parity gates.
