# Review findings: Section 2: Game core

Findings from the file-by-file source review. The review plan and module status live in [`SOURCE_REVIEW_LEDGER.md`](../SOURCE_REVIEW_LEDGER.md); module requirements go to [`MODULE_REQUIREMENTS.md`](../MODULE_REQUIREMENTS.md). The index is in [`README.md`](README.md).

## How agents use this file

1. Pick an open finding (`- [ ]`). Check open pull requests first so nobody duplicates it.
2. Findings marked *Needs verification* start with the **Verify** command. If the problem is not real, tick the box and explain why in the pull request instead of changing code.
3. Fix it following `AGENTS.md` and the test rules there, make the **Done when** condition true, and tick the box in the same pull request.
4. Only change the checkboxes between the `<!-- review:... -->` markers. The review scripts replace those sections and keep ticked boxes, but they discard any other edit. Put notes in the pull request or below the end marker.
5. Finding IDs are stable. Do not renumber them.

<!-- review:orca_game/game.py:begin -->
## `orca_game/game.py`

Reviewed 2026-12-29 against `main, blob 85b1ed6 (head was dad98a6 when the review started)`. Tests read: none. Findings: 20.

**Strengths**
- Fixed-step simulation: the frame delta is clamped (NaN and infinity become safe values) and split into at most four 1/60 s steps.
- `transition_environment` validates every requested geometry change before committing any of it, and per-diver air and exposure state survives the move.
- Typed state matching (`_same_typed_state`) is used consistently for custom gates, fields, water volumes and pressure devices.
- Co-op is handled symmetrically for shooting, interaction edges, breath, pressure depth and void falls.
- `add_score` rejects non-finite and negative input and derives life milestones from the score, so old snapshots cannot replay a milestone.

No test file was read for this module, so none of the findings below depends on test coverage. Findings marked *Needs verification* include the command that settles them.

**Findings** (tick the box in the same pull request that fixes it)

- [x] **GAM-001** · Medium · Resolved: campaign runtime dispatch no longer branches on numeric level identities
  - Evidence: The campaign runtime factory is the only numeric lookup used to select the initial puzzle class. Constructor setup, simulation updates, geometry synchronization and interaction completion now dispatch through exact puzzle types or puzzle capabilities; no `world.number == N` or `level_number == N` comparisons remain in `game.py`.
  - Impact: Tide Trials and other modes that reuse a campaign realm number no longer inherit campaign-only behavior through numeric comparisons. Campaign geometry factories are defined alongside their owning level modules.
  - Fix: Extracted campaign startup and completion copy into `campaign_objectives.py`; moved level-specific platform construction into the owning level modules; replaced numeric simulation and interaction branches with puzzle-owned update methods and capabilities.
  - Done when: `game.py` contains no `world.number == N` or `level_number == N` comparisons, and level modules own their geometry. Verified against the current `main` source after PR #610.
  - Verify: `grep -n "world.number ==\\|level_number ==" orca_game/game.py | wc -l`
  - Related: `orca_game/puzzle.py`, `orca_game/level_ten.py`, `orca_game/level_fourteen.py`, `orca_game/level_nineteen.py`

- [x] **GAM-002** · Medium · Verified and fixed: Tide Trials retain realm numbers, so campaign-only runtime dispatch must be isolated
  - Evidence: For a trial, `level_number` and `world.number` stay equal to the realm's level (the world is only resized with `replace`). `_sync_puzzle_geometry` then runs the number-keyed code, for example `self.puzzle.states["bubble-vent"]` for 1, `gate_blocked` for 10, `floe_transform` for 14 and `interact_from_shade` for 19, while the active puzzle is `TideTrialPuzzle`. Level 18 also creates `PressureDepthSystem`.
  - Impact: If `TideTrialPuzzle` does not provide those attributes, a trial for the affected realm raises `KeyError` or `AttributeError` at construction or on the first step. If it does, the trial silently inherits behaviour from the campaign level.
  - Fix: Kept the Level 11 campaign entity-current update out of Tide Trial steps and gave Tide Trial puzzle completion its own title-based message instead of falling through to campaign-level completion text. Added coverage that constructs and advances a Tide Trial for every realm.
  - Done when: Regression coverage constructs `Game(tide_trial=...)` for every catalogue realm and advances each for 120 frames; campaign-only runtime dispatch and messages remain isolated.
  - Verify: `grep -rn "tide_trial=" tests orca_game | head -20   # then construct and step a Game per realm level`
  - Related: `orca_game/tide_trials.py`, `tests/test_tide_trials.py`

- [x] **GAM-003** · Medium · Confirmed in the code read: The initial status text has no Level 7 entry; Level 7 and custom levels get Level 14's text
  - Evidence: The conditional chain that sets `status_message` covers levels 1 to 6, then 8 to 13 and 15 to 21, and its final `else` is the text "Moor the western, middle and eastern ice floes in sequence...". Level 7 (Echo Caverns) and custom levels (whose `level_number` is 0) fall into that `else`.
  - Impact: Level 7 (Echo Caverns) can show the objective of Level 14, and custom levels start with an unrelated ice-floe instruction.
  - Fix: Added a Level 7 objective and a custom-level message derived from the authored objective title.
  - Done when: Regression coverage confirms Level 7 has its own objective and custom levels display their authored objective title.
  - Verify: Inspect the `status_message` conditional in `orca_game/game.py`.
  - Related: `orca_game/hud.py`, `orca_game/level_seven.py`

- [x] **GAM-004** · Medium · Confirmed in the code read: Player 2's sonar skips the sound-radar ticks, edge markers and captions
  - Evidence: `_try_partner_sonar` previously emitted only a generic sonar event, called `puzzle.sonar` and recorded a journal scan.
  - Impact: In co-op, the second diver received no spatial audio ticks, markers or captions from their pulse.
  - Fix: Both diver input paths now use `_pulse_sonar(actor, player_index)`, which shares puzzle dispatch, positional returns, marker creation, accessibility captions and journal scanning.
  - Done when: Regression coverage confirms a partner pulse emits positional `sonarReturn` events, creates markers and captions relative to Player 2.
  - Verify: `grep -n "def _pulse_sonar\|_capture_sonar_returns(actor)" orca_game/game.py`
  - Related: `orca_game/sonar_radar.py`, `docs/FEATURE_BACKLOG.md`

- [x] **GAM-005** · Medium · Needs verification: Calls (whistle, low pulse, contact) only work in Level 2 and custom levels
  - Evidence: `_try_calls` returns immediately unless `self.world.number == 2` or the level is custom (and always for Tide Trials).
  - Impact: If calls are meant to work elsewhere (low pulse against small fish, contact calls to companions in Levels 10 to 12, harmony gates), they do nothing there, which would be a parity gap with the JavaScript game.
  - Fix: Compare with `docs/PARITY_AND_ACCEPTANCE.md` and the archived source. If calls are intended everywhere, dispatch by a puzzle capability (`emit_call`) instead of a level number. If not, document the restriction.
  - Done when: The parity document states where calls work and a test covers a call in each level that has a listener.
  - Verify: `grep -n "emit_call" orca_game/*.py | head; git show javascript-final:src/worlds/PuzzleSystem.js | grep -n "hearCall\|player.call"`
  - Related: `docs/PARITY_AND_ACCEPTANCE.md`, `orca_game/level_ten.py`, `orca_game/level_eleven.py`

- [x] **GAM-006** · Medium · Confirmed in the code read: Pressure-emitter edge and warning state is keyed by device ID only
  - Evidence: The active-edge and warning dictionaries previously used only the controlling device ID, allowing emitters with different typed activation values to overwrite one another's state.
  - Impact: One emitter's inactive update could clear another emitter's pending warning and corrupt edge detection.
  - Fix: Both state dictionaries are now keyed by the unique emitter ID while activation still checks the shared device's typed value.
  - Done when: Regression coverage confirms two emitters sharing one device maintain independent activation state and only the matching emitter fires.
  - Verify: `grep -n "emitter_id = network.emitter.id" orca_game/game.py`
  - Related: `orca_game/custom_level.py`, `orca_game/environment.py`

- [x] **GAM-007** · Low · Confirmed in the code read: Emitter activation during cooldown is swallowed; the network tuple shape is inconsistent
  - Evidence: The runtime previously accepted legacy three-tuples alongside four-tuples, and rising-edge activations during cooldown were discarded.
  - Impact: An emitter could remain active without producing its expected burst after cooldown.
  - Fix: Replaced tuple records with `CustomPressureNetworkRuntime` and queue each rising-edge burst until its warning and cooldown have both elapsed; deactivation cancels a queued burst.
  - Done when: Regression coverage verifies a cooldown-time activation remains queued and fires once when ready.
  - Verify: `grep -n "class CustomPressureNetworkRuntime\|pending_burst" orca_game/game.py`

- [x] **GAM-008** · Medium · Confirmed in the code read: Harmful beam damage used the segment's bounding box, not the beam
  - Evidence: `_apply_light_hazards` previously tested the diver against the endpoints' bounding rectangle.
  - Impact: Diagonal beams could damage divers in empty corners far from the visible beam.
  - Fix: Beam collision now uses segment-versus-rectangle clipping against the diver's rectangle expanded by half the beam width.
  - Done when: Regression coverage confirms a rectangle in the empty corner of a diagonal beam's bounding box is safe, while a rectangle crossed by the beam intersects.
  - Verify: `grep -n "_segment_intersects_rect" orca_game/game.py`
  - Related: `orca_game/light_beams.py`

- [x] **GAM-009** · Medium · Confirmed: Projectile hits previously called the Level 1-specific activation method for every shootable device
  - Evidence: `_update_projectiles` now passes the hit device ID to the puzzle's `activate_shootable` handler; custom puzzles validate and activate only the matching shootable device.
  - Impact: A shootable device in a custom puzzle no longer causes a missing-method exception or accidentally invokes the Level 1 seedshot behavior.
  - Fix: Added device-ID-specific activation to `LevelOnePuzzle` and `CustomLevelPuzzle`; projectile handling safely ignores puzzle runtimes without that capability.
  - Done when: Regression coverage verifies unknown IDs are ignored and the matching Level 1/custom shootable device activates.
  - Verify: `grep -n "activate_shootable" orca_game/game.py orca_game/puzzle.py orca_game/custom_puzzle.py`
  - Related: `orca_game/puzzle.py`, `orca_game/custom_puzzle.py`

- [x] **GAM-010** · Low · Confirmed in the code read: `_check_exit` rewrites the status message on every simulation step
  - Evidence: While one diver is in the exit, or while the puzzle is incomplete or the boss alive, `_check_exit` called `_set_message(...)` each `_step`, resetting the message timer.
  - Impact: Hints, sonar captions and interaction messages were overwritten within one frame whenever a diver stood in the exit area, so they could not be read.
  - Fix: Exit hints now use a guarded setter that preserves an active gameplay message and only refreshes the same hint.
  - Done when: A regression test confirms a sonar caption set while a diver stands in the exit remains visible and its timer is not reset.
  - Verify: `grep -n "_set_exit_hint" orca_game/game.py`
  - Related: `orca_game/hud.py`

- [x] **GAM-011** · Low · Confirmed in the code read: Gameplay constants are scattered as literals in `game.py`
  - Evidence: Starting and recovery lives (3), the life cap (99), `SCORE_LIFE_THRESHOLD`, the 250 and 500 point awards, shot cooldown 0.22, projectile speed 560 and spread 65, invulnerability times (0.9, 1.1, 1.5, 0.65), freeze times, the 30 px pickup box, the fall margin `GROUND_Y + 120`, the journal radius 680 and the contact-call range 900.
  - Impact: The values cannot be tuned or tested in one place, and ports and tools must copy them.
  - Fix: Move them into `config.py` (or a `balance.py`) with units and comments, and import them in `game.py` and the tests.
  - Done when: No tuning literals remain in `game.py`.
  - Verify: `grep -n "0\.22\|560\|SCORE_LIFE_THRESHOLD\|GROUND_Y + 120\|min(99" orca_game/game.py`
  - Related: `orca_game/config.py`

- [x] **GAM-012** · Low · Confirmed in the code read: Invalid constructor arguments raise `NotImplementedError`, and `difficulty` is never validated
  - Evidence: An unknown Echo stage or campaign level raises `NotImplementedError` ("currently plays campaign levels 1-21 only") and the allowed values are hard-coded tuples. `difficulty` is stored as given; only `"explorer"` is ever compared here.
  - Impact: A typo such as `"hrad"` is accepted at construction and may fail later, at boss spawn time, deep in a play session.
  - Fix: Constructor validation now raises `ValueError` for invalid campaign levels, Echo stages and difficulty names; difficulty choices come from the shared `DIFFICULTY` registry.
  - Done when: Invalid values fail immediately with clear messages, with regression coverage for level, bonus-stage and difficulty arguments.
  - Verify: `grep -n "difficulty not in DIFFICULTY\|level_number must be\|bonus_stage must be" orca_game/game.py`
  - Related: `orca_game/enemies.py`, `orca_game/bosses.py`, `orca_game/world.py`

- [x] **GAM-013** · Low · Confirmed in the code read: `Any` is used in an annotation but never imported
  - Evidence: `self.custom_water_volumes: list[dict[str, Any]] = []` uses `Any`, and `typing.Any` is not imported. It works at runtime only because of `from __future__ import annotations`.
  - Impact: A linter (F821) or type checker reports an undefined name, and any code that evaluates the annotation raises `NameError`.
  - Fix: Add `from typing import Any`, and run a linter in CI.
  - Done when: `typing.Any` is explicitly imported for the custom water-volume annotation.
  - Verify: `grep -n "from typing import Any" orca_game/game.py`

- [x] **GAM-014** · Low · Resolved: `Game` initialization and simulation responsibilities are split into bounded helpers
  - Evidence: `Game.__init__`, `_step`, and `transition_environment` have been decomposed into named setup, simulation, validation, and commit helpers. A source scan confirms no method in `game.py` exceeds 80 lines.
  - Impact: Hard to read and test, and a likely place for the next level-number regression (compare GAM-003).
  - Fix: Extracted pressure, breath, visual/shade, boss, platform, world, player/control, and level-runtime initialization helpers; split `_step` into named simulation phases; and split environment transition preparation, validation, and commit work into focused helpers.
  - Done when: No method is longer than about 80 lines, and the extracted helpers have regression coverage. Added focused coverage for breathing-pocket and pressure-dome validation plus the environment commit phase; existing campaign tests cover the initialization and simulation paths.
  - Verify: `awk '/def __init__/,/def transition_environment/' orca_game/game.py | wc -l`

- [x] **GAM-015** · Low · Confirmed in the code read: Puzzle update dispatch is an exact-type lookup with a silent default
  - Evidence: Exact-type adapter dispatch now distinguishes registered multi-argument adapters from an explicit set of runtimes whose update contract is `update(dt)`; unknown types and subclasses are rejected instead of silently receiving the default signature.
  - Impact: Newly added or subclassed puzzle runtimes cannot accidentally receive an incompatible update call.
  - Fix: Added `_PUZZLE_DEFAULT_UPDATE_TYPES` and `_puzzle_update_adapter()`; every campaign factory runtime is checked against the deliberate adapter/default registry.
  - Done when: Regression coverage enumerates all campaign puzzle factories, confirms every runtime has an explicit update contract, and confirms an unregistered subclass raises a clear error.
  - Verify: `grep -n "_PUZZLE_DEFAULT_UPDATE_TYPES\|def _puzzle_update_adapter" orca_game/game.py`
  - Related: `orca_game/puzzle.py`, `orca_game/custom_puzzle.py`

- [x] **GAM-016** · Low · Confirmed: game audio and journal event buffers could grow without a consumer
  - Evidence: Audio events are drained by the audio system, but `app.py` has no corresponding journal-event drain and headless or disabled-audio runs may not consume audio events.
  - Impact: Unconsumed transient events could accumulate during long sessions.
  - Fix: Added bounded append behavior retaining the newest 256 audio events and 128 journal events.
  - Done when: Both event buffers enforce fixed limits and regression coverage verifies oldest-event eviction.
  - Verify: `grep -n "MAX_AUDIO_EVENTS\\|MAX_JOURNAL_EVENTS\\|_append_bounded_event" orca_game/game.py`
- [x] **GAM-017** · Low · Confirmed in the code read: The HUD air contract is injected into the active puzzle for Player 1 only
  - Evidence: `_step` no longer writes breath state onto the puzzle; the HUD reads each diver's state from the shared breath system.
  - Impact: Puzzle objects no longer carry unrelated mutable HUD state, and co-op air values are sourced consistently for both divers.
  - Fix: Removed the puzzle attribute injection and changed the Level 13 HUD to read `game.breath_system.state_for(index)`.
  - Done when: Regression coverage confirms both divers' air chips render from the breath system and the puzzle has no injected air attributes.
  - Verify: `grep -rn "puzzle.air\|\.air_grace" orca_game | head`
- [x] **GAM-018** · Info · Confirmed in the code read: `add_score` accepts numeric strings and loops once per milestone
  - Evidence: The amount is converted with `float(points)` before the bool check, so `"250"` is accepted. Milestones are awarded in a `while` loop, one iteration per 10,000 points.
  - Impact: Harmless for current callers. A very large amount (for example from a bad import) would loop for a long time.
  - Fix: Reject non-numeric types before converting, compute the number of milestones arithmetically, and cap the amount.
  - Done when: `add_score` rejects non-numeric and oversized increments, and milestone calculation uses arithmetic with a bounded increment.
  - Verify: `grep -n "MAX_SCORE_INCREMENT\|milestone_count" orca_game/game.py`

- [x] **GAM-019** · Low · Confirmed in the code read: Boss-arena setup uses `next()` with no default
  - Evidence: `boss_floor = next(platform for platform in reversed(self.world.platforms) if not platform.one_way)` runs for any world with a `boss_id` or any bonus stage.
  - Impact: A custom or bonus world without a solid platform raises a bare `StopIteration` with no explanation.
  - Fix: Validate in the level model, or give `next()` a default and raise a `ValueError` naming the level.
  - Done when: A test shows a clear error for a boss world without a solid platform.
  - Verify: `grep -n "boss_floor" orca_game/game.py`
  - Related: `orca_game/custom_level.py`

- [x] **GAM-020** · Info · Confirmed in the code read: Co-op asymmetries: boss start uses Player 1 only, and the partner is always a raccoon
  - Evidence: `_start_boss_if_ready` compares only `self.player.x` with the arena edge, and the partner is always created with `character_type="raccoon"`.
  - Impact: If Player 2 enters the arena first nothing starts; Player 1 choosing the raccoon gives two identical-looking divers.
  - Fix: Boss entry now checks every active diver; the default partner character is octopus, distinct from Player 1's default orca.
  - Done when: Regression coverage starts the boss when only Player 2 crosses the arena edge and confirms the distinct partner default.
  - Verify: `grep -n "character_type=\"octopus\"\|def _start_boss_if_ready" orca_game/game.py`
  - Related: `orca_game/app.py`





<!-- review:orca_game/game.py:end -->

<!-- review:orca_game/app.py:begin -->
## `orca_game/app.py`

Reviewed 2026-12-30 against `main, blob 430f336`. Tests read: `tests/test_app_controls.py`, `tests/test_app_resume.py`, `tests/test_dev_shortcuts.py`, `main.py (entry point)`. Findings: 17.

**Strengths**
- Development stage shortcuts are opt-in through `ORCAGAME_ENABLE_DEV_SHORTCUTS`, disabled in the browser and in custom runs, and covered by four tests.
- A key press that starts a game from a menu cannot leak into that game (`_routes_gameplay_keydown`), with a regression test.
- Portable-save import builds and validates the whole restored game before either store is written, and custom runs are kept away from the campaign stores by small, testable helpers.
- Custom-level resume is bound to a SHA-256 of the file bytes, so editing the level invalidates old run state.
- Focus loss releases every held key, display scaling maps events to the logical canvas, and the loop yields with `await asyncio.sleep(0)` so it works in the browser.
- Missing mixer, speech and file-picker support degrade to a visible notice instead of a crash.

`tests/test_import_transaction.py` and `tests/test_custom_level_presentation.py` were not read; the import and custom-level findings below may be partly covered there.

**Findings** (tick the box in the same pull request that fixes it)

- [x] **APP-001** · Medium · Resolved: application orchestration is owned by `AppController`
  - Evidence: `AppController.handle_event` now owns import confirmation, browser upload handling, shortcut routing, presentation event dispatch, custom-level transitions and input routing. `AppController.update` owns the injected clock/audio frame update and autosave progression; `AppController.draw` owns scene rendering and narration. The controller accepts the resume store and injectable file-picker functions, while the save store, audio manager and clock are passed at the relevant operation boundary. `main()` is now a bootstrap/event-pump/shutdown function with no `nonlocal` state.
  - Impact: The critical state transitions and per-frame orchestration can be exercised independently of the SDL application bootstrap.
  - Fix: Extracted event, update and draw responsibilities into `AppController`; retained the SDL lifecycle and window presentation in `main()`.
  - Done when: Existing controller tests cover custom-run entry/exit, valid and failing imports, and campaign/custom autosave intervals; new controller-event tests exercise shade and character shortcuts and injected file picking. The controller also has a dedicated frame-update test for clock clamping, audio and autosave dispatch.
  - Verify: `grep -c "nonlocal" orca_game/app.py` returns 0; `main()` is 117 lines.
  - Related: `orca_game/presentation.py`, `tests/test_app_controller.py`, `tests/test_import_transaction.py`

- [x] **APP-002** · Medium · Confirmed in the code read: Campaign progress is checked for saving after every pygame event
  - Evidence: `_save_campaign_progress(save_store, presentation, custom_mode)` runs at the end of the body of `for event in pygame.event.get()` and then again every frame while playing. It calls `presentation.export_progress()` and `save_if_changed`, which build and compare the progress document each time.
  - Impact: Mouse-motion and touch events can arrive hundreds of times per second, so the app rebuilds and compares the progress document that often, wasting CPU on the main thread (and in the browser build).
  - Fix: Check once per frame, or only when the presentation reports a change (a dirty flag set by profile, options, badges and level completion), and keep the existing change comparison as the final guard.
  - Done when: A test counts `export_progress` calls for 500 mouse-motion events and expects at most one per frame.
  - Verify: `grep -n "_save_campaign_progress" orca_game/app.py`
  - Related: `orca_game/save_data.py`, `orca_game/presentation.py`

- [x] **APP-003** · Medium · Resolved: portable-save import confirms before replacing progress and backs up existing stores
  - Evidence: Ctrl+I is handled in every mode. `apply_import` commits both stores, stops the current game and replaces it with the imported run. The stores are written by `commit_import_stores`; the app asks no question and makes no backup.
  - Impact: An accidental Ctrl+I followed by a file choice overwrites the profile, badges, options and the run in progress. The previous resume slot is overwritten by the import.
  - Fix: Ask for confirmation when a run is active or progress exists, and keep a one-step backup of both stores before the commit (unless the stores already do).
  - Done when: A test shows that an import over existing progress needs a confirmation step and that a backup exists after a commit.
  - Verify: `grep -n "backup\|\.bak" orca_game/save_data.py orca_game/resume_data.py orca_game/import_transaction.py`
  - Related: `orca_game/import_transaction.py`, `orca_game/save_data.py`, `orca_game/resume_data.py`

- [x] **APP-004** · Medium · Confirmed in the code read: Shade actions were not included in the remappable control schema
  - Evidence: Shade actions now use the same per-player configurable bindings as other gameplay actions, and the raw-key pre-handler has been removed.
  - Impact: Players could not remap shade recording or playback independently, and raw shortcuts could consume keys assigned to other actions. Documentation can only describe one of them.
  - Fix: Added `shade_record` and `shade_play` to both players' control maps, routed both through `Game.handle_shade_key`, removed the raw app-level keycode handler, and migrated v14 saves to the expanded control schema.
  - Done when: Changing shade bindings in the controls screen changes the actions received in gameplay, and the duplicate raw-key shade handler is absent from `app.py`.
  - Verify: `grep -n "def handle_shade_key" -A 25 orca_game/game.py; grep -n "K_KP1\|K_KP2\|toggle_shade_recording" orca_game/app.py`
  - Related: `orca_game/game.py`, `orca_game/controls.py`

- [x] **APP-005** · Low · Confirmed in the code read: Hard-coded character hotkeys 1 to 4 during solo play
  - Evidence: With no partner, `K_1` to `K_4` call `game.select_character(("orca", "raccoon", "octopus", "fox")[event.key - pygame.K_1])` and `continue` before bindings are consulted.
  - Impact: Players who bind a digit key cannot use it in solo play, a stray key switches the character mid-run, the tuple duplicates the character catalogue and ignores the unfinished-Fox question (see CFG-005 in the Lead Architect findings, if present).
  - Fix: Derive the list from the character catalogue, skip the shortcut when the key is bound, or move character switching to a menu.
  - Done when: A test shows that a bound digit key reaches the game and that adding a character to the catalogue extends the shortcut automatically.
  - Verify: `grep -n "select_character" orca_game/app.py orca_game/game.py`
  - Related: `orca_game/controls.py`, `orca_game/models.py`

- [x] **APP-006** · Low · Confirmed in the code read: `--level` argument parsing is duplicated in `main.py` and `app.py`
  - Evidence: Both `main.py` and the `__main__` block of `app.py` search `sys.argv` for `--level`, with the same usage message. The block in `app.py` runs only for `python -m orca_game.app`.
  - Impact: A change to the command line (for example a second option) must be made in two places, and nothing tests either parser.
  - Fix: Put one `parse_arguments(argv)` helper in `app.py`, call it from both entry points, and test the missing-path case.
  - Done when: A test checks that `--level` with no path raises `SystemExit` with the usage text, and both entry points use the same helper.
  - Verify: `grep -n "\-\-level" main.py orca_game/app.py`
  - Related: `main.py`

- [x] **APP-007** · Medium · Needs verification: Startup exception handling may miss `LevelFileError`
  - Evidence: `main()` catches `(OSError, ValueError, TypeError, KeyError)` around `create_custom_level_game`, which raises `LevelFileError`. Whether `LevelFileError` derives from one of these is not visible in this file.
  - Impact: If it does not, an invalid level passed with `--level` ends in a raw traceback instead of "Could not start custom level", and the same applies to the in-app launch path.
  - Fix: Catch `LevelFileError` explicitly (or make it derive from `ValueError`), and test the error path for the command line and the menu.
  - Done when: A test passes a malformed level file and expects a clean `SystemExit` message and a notice in the menu path.
  - Verify: `grep -n "class LevelFileError" orca_game/custom_level.py`
  - Related: `orca_game/custom_level.py`

- [x] **APP-008** · Low · Confirmed in the code read: The level file is read twice, so the resume ID can describe different bytes
  - Evidence: `create_custom_level_game` calls `load_level(path)` and then `hashlib.sha256(Path(path).read_bytes())`.
  - Impact: If the file changes between the two reads (an editor saving), the game runs the old content under the new content's resume ID, which defeats the stale-state protection.
  - Fix: Read the bytes once, hash those bytes and parse the document from the same bytes.
  - Done when: `load_level` accepts bytes (or the hash is returned with the document), and a test shows the ID matches the parsed content.
  - Verify: `grep -n "read_bytes\|def load_level" orca_game/app.py orca_game/custom_level.py`
  - Related: `orca_game/custom_level.py`, `orca_game/resume_data.py`

- [x] **APP-009** · Low · Confirmed in the code read: Desktop export writes the chosen file directly
  - Evidence: `export_save` calls `path.write_text(serialized, encoding="utf-8", newline="\n")` on the user-chosen path. The picker dialog also blocks the loop while it is open.
  - Impact: An interrupted write (crash, full disk) leaves a truncated save at the path the player chose, possibly replacing a good older export.
  - Fix: Write to a temporary file in the same folder and `os.replace` it into place.
  - Done when: A test simulates a failure during the write and confirms the original file is unchanged.
  - Verify: `grep -n "write_text" orca_game/app.py orca_game/save_transfer.py`
  - Related: `orca_game/save_transfer.py`

- [x] **APP-010** · Low · Confirmed in the code read: Timing and message literals are scattered through the loop
  - Evidence: The 1.0 s autosave interval appears in two branches, the frame clamp `1.0 / 15.0` duplicates the clamp in `Game.update`, and notice strings are inline.
  - Impact: Tuning or translating requires edits in several places, and the two clamps can drift apart.
  - Fix: Name the constants in `config.py` (`AUTOSAVE_INTERVAL`, `MAX_FRAME_DELTA`) and share one clamp helper.
  - Done when: No literal timing numbers remain in the loop, and the clamp is defined once.
  - Verify: `grep -n "1.0 / 15\|>= 1.0" orca_game/app.py orca_game/game.py`
  - Related: `orca_game/config.py`, `orca_game/game.py`

- [x] **APP-011** · Low · Confirmed in the code read: Control bindings are reapplied to both inputs for every event, twice
  - Evidence: `game.input.configure_bindings(...)` and `game.partner_input.configure_bindings(...)` run at the start of each event iteration and again right after `presentation.handle_event`.
  - Impact: Pure repeated work for every event, and it hides the real signal of when bindings change.
  - Fix: Apply bindings once per frame or when the presentation reports that bindings changed.
  - Done when: A test shows that `configure_bindings` is called when bindings change and not per event.
  - Verify: `grep -n "configure_bindings" orca_game/app.py`
  - Related: `orca_game/controls.py`

- [x] **APP-012** · Low · Confirmed in the code read: Narration text is rebuilt every frame while the screen reader is on
  - Evidence: `presentation.narration_text(game)` is called each frame and compared with the last string.
  - Impact: Wasted work every frame for a value that rarely changes, plus allocations on the browser build.
  - Fix: Compare a cheap state signature (mode, selection, message id) first and build the text only when it changes.
  - Done when: A test shows that `narration_text` is not called again while the signature is unchanged.
  - Verify: `grep -n "narration_text" orca_game/app.py orca_game/presentation.py`
  - Related: `orca_game/narration.py`

- [x] **APP-013** · Info · Confirmed in the code read: Thin coverage in the app tests that were read
  - Evidence: `test_function_keys_select_first_seven_playable_levels` checks only F1 to F7 although `LEVEL_KEYS` maps up to 21 (with `hasattr` guards for F16 to F21). The Echo shortcut is tested only for `K_b`, and the pre-handler shortcuts (shade, character, Ctrl+E, Ctrl+I) are not tested.
  - Impact: A wrong entry in `LEVEL_KEYS` or `ECHO_KEYS` for any other stage would pass.
  - Fix: Parametrize the tests over every entry of both tables and over the guarded F-keys.
  - Done when: Each key in `LEVEL_KEYS` and `ECHO_KEYS` has an assertion.
  - Verify: `grep -n "LEVEL_KEYS\|ECHO_KEYS" tests/*.py`
  - Related: `tests/test_app_controls.py`, `tests/test_dev_shortcuts.py`

- [x] **APP-014** · Low · Needs verification: A key bound for both players only reaches Player 2
  - Evidence: In the routed branch the partner input is tested first (`game.partner_input.accepts_key`), and Player 1 only gets the key if the partner does not accept it.
  - Impact: If the controls table allows the same key for both players, Player 1 silently loses that action in co-op.
  - Fix: Confirm that the controls reject duplicate keys across players, or deliver the key to both inputs.
  - Done when: A test binds a key for both players and the expected behaviour (rejection, or both receive it) holds.
  - Verify: `grep -n "duplicate\|conflict" orca_game/controls.py`
  - Related: `orca_game/controls.py`

- [x] **APP-015** · Low · Confirmed in the code read: `apply_import` builds a full game before checking custom mode, and swallows all exceptions
  - Evidence: `_build_campaign_game` runs before `_commit_campaign_import_stores` reports that imports are unavailable during a custom run. Both `apply_import` and `export_save` catch `Exception` and show only the message.
  - Impact: Wasted work in the custom-run case, and programming errors (for example `AttributeError`) become a one-line notice with no traceback in any log.
  - Fix: Test `custom_mode` first, catch the specific expected errors for the notice and log unexpected ones with `logging.exception`.
  - Done when: A custom run rejects an import before building anything, and an unexpected exception is logged.
  - Verify: `grep -n "except Exception" orca_game/app.py`

- [x] **APP-016** · Low · Needs verification: The campaign stage shortcut ignores the return value of `request_campaign_level`
  - Evidence: For `("echo", n)` the code assigns `game = presentation.begin(bonus=stage)`, but for `("campaign", n)` it calls `presentation.request_campaign_level(stage)` and discards the result, then continues.
  - Impact: If the call returns a new `Game` (as `begin` does), the campaign shortcut starts nothing; if it only queues a briefing, that behaviour is undocumented in this file.
  - Fix: Check `request_campaign_level`; assign or document the result, and test that F-key shortcuts start the requested level.
  - Done when: A test presses a stage shortcut and observes the requested level (or its briefing).
  - Verify: `grep -n "def request_campaign_level" -A 20 orca_game/presentation.py`
  - Related: `orca_game/presentation.py`

- [x] **APP-017** · Info · Confirmed in the code read: Switching to a custom level discards the campaign game without a final save
  - Evidence: On a pending custom level, `game.stop()` runs and `game` is replaced. The campaign resume snapshot is saved only by the one-second autosave and at exit.
  - Impact: Up to one second of campaign progress can be lost when moving from a campaign run to a custom level.
  - Fix: Call `_save_campaign_resume(resume_store, game, custom_mode)` before replacing the game.
  - Done when: A test shows the resume slot matches the game at the moment of the switch.
  - Verify: `grep -n "pending_custom_level_path" orca_game/app.py`
  - Related: `orca_game/resume_data.py`

<!-- review:orca_game/app.py:end -->

> APP-003 resolution: PR #634 adds one-step backups for the profile and resume stores, and PR #635 adds an explicit confirmation step for desktop and browser imports. Both are merged into `main`; the import transaction retains rollback behavior on write failure.


> Follow-up after APP-001–APP-017 review: APP-002 now exports campaign progress once per frame rather than once per pygame event; APP-007 was verified as already handled because `LevelFileError` derives from `ValueError`; APP-008 now parses and hashes the same bounded source-byte read; APP-009 writes desktop exports to a same-directory temporary file and atomically replaces the destination; APP-011 now compares normalized bindings and only reconfigures player inputs when a mapping changes; APP-014 was verified because control capture rejects duplicate keys across players; APP-016 was verified because `request_campaign_level` deliberately queues the briefing and returns no Game; APP-017 snapshots campaign resume state before entering a custom run. Regression coverage was added for source-byte identity and atomic export failure handling.



> Follow-up after APP-002–APP-017: APP-005 now derives solo character shortcuts from the supported character catalogue and yields to configured digit bindings; APP-006 shares one `--level` parser between both entry points; APP-013 now asserts every level and Echo shortcut mapping; APP-015 rejects imports before conversion/game construction during custom runs and logs unexpected import/export exceptions.


> Follow-up: APP-010 now uses shared `MAX_FRAME_DELTA_SECONDS` and `AUTOSAVE_INTERVAL_SECONDS` constants in the app loop and gameplay update. APP-012 now computes a lightweight narration signature and only rebuilds spoken text when relevant UI/game state changes.

<!-- review:orca_game/world_map.py:begin -->
## `orca_game/world_map.py`

Reviewed 2026-12-31 against `main@6cdcbbf, blob 9915e75`. Tests read: `tests/test_world_map.py`. Findings: 7.

**Strengths**
- Level availability is a pure, tested function (`unlocked_campaign_levels`) that ignores invalid, boolean and out-of-range entries.
- Status is shown with text labels (CLEAR, READY, LOCK and the difficulty names) as well as colour, and a legend is drawn.
- The draw and hit-test geometry is deterministic and scales with the window size; all eight map tests pass on the latest head.
- Checked against the real default font with `font.metrics`: the realm glyphs, the legend dot and the footer arrows are all present, so no missing-glyph boxes appear.
- The caller keeps completion sets consistent: every difficulty clear is also added to `completed_levels`.

Verified by running the real code with `pygame-ce` 2.5.9 on the latest head (full suite: 1993 passed, 4 failed, 9 skipped; none of the four is in the world map). Measurements were taken on the dummy video driver, so absolute times will differ on real hardware.

**Findings** (tick the box in the same pull request that fixes it)

- [x] **WMP-001** · Medium · Confirmed in the code read: Hit-testing returns the first matching level, not the nearest, and the hit circles overlap
  - Evidence: `hit_test_world_map` loops over levels 1 to 21 and returns the first whose circle (radius `max(18, min(27, round(min(size) * 0.031))) + 9`) contains the point. Adjacent realms are only `0.139 * map height` apart, which is 40 px at 640 x 480 and 45 px at 960 x 540, so the 27 px circles overlap. Measured with the real function: at 640 x 480, 18 pixels inside drawn nodes select the wrong level and 13% of the selection ring (13 of 100 sample pixels) selects the wrong level; at 960 x 540 the ring is wrong 1.5% of the time; at 1280 x 720 it is exact. The existing tests only click exact node centres.
  - Impact: At the default and small window sizes (including phones), a click just above a node can select the realm above it. The ring around the selected node is the area players naturally click.
  - Fix: Collect every candidate within the hit radius and return the one with the smallest distance to its centre (ties by level number).
  - Done when: A test samples off-centre points around every node at 640 x 480, 960 x 540 and 1280 x 720 and expects the nearest node's level, and the centre-click tests still pass.
  - Verify: `python - <<'EOF'
import os; os.environ['SDL_VIDEODRIVER']='dummy'
import pygame
from orca_game.world_map import hit_test_world_map, level_position, MAP_RECT
size=(640,480); r=pygame.Rect(*[round(v*s) for v,s in zip(MAP_RECT,(size[0],size[1],size[0],size[1]))])
x,y=level_position(4,r); print(hit_test_world_map((x,y-15),size,set(),all_unlocked=True), '(expected 4)')
EOF`
  - Related: `tests/test_world_map.py`, `orca_game/presentation.py`

- [ ] **WMP-002** · Medium · Static atlas layers are cached; steady-state performance acceptance remains unverified
  - Evidence: `draw_world_map` now caches the full static atlas surface by size, pixel format, accessibility mode and completion/access state, then blits it on later frames. The changing footer and selected-node ring are redrawn separately. `test_repeated_atlas_draw_uses_cached_pixels_and_selection_overlay` checks stable repeated output, and `test_atlas_static_cache_rebuilds_only_when_visual_state_changes` checks that selection-only changes do not rebuild the static atlas while completion-state changes do.
  - Remaining impact: The prior 9.66 ms measurement predates the static-surface cache. Current steady-state cost, especially the dynamic footer, has not yet been measured on the current implementation.
  - Pixel-equivalence coverage: `test_cached_static_atlas_matches_uncached_render` compares the cached static surface byte-for-byte with a direct uncached `_render_world_map` render at 960×540, including high-contrast, large-text and mixed completion-state inputs. The existing repeated-draw test separately checks that the selected overlay changes and remains stable for repeated selection.
  - Remaining acceptance: Run `python3 -m tools.benchmark_world_map` at 960×540 and record a result below 3 ms/frame before closing this finding. The new and existing tests have not been executed in this environment.
  - Benchmark: `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python3 -m tools.benchmark_world_map`
  - Related: `orca_game/world_map.py`, `tools/benchmark_world_map.py`, `tests/test_world_map.py`

- [x] **WMP-003** · Low · Confirmed in the code read: `reduced_motion` is accepted and never used
  - Evidence: `draw_world_map(..., reduced_motion=False, ...)` has no reference to the parameter in its body, and `presentation.py` passes `self.options["reduced_motion"]` to it. The test `test_atlas_renders_accessible_modes_without_relying_on_motion` passes the flag but asserts nothing about motion.
  - Impact: The option appears to do something on this screen but cannot. The next person who adds an animation may assume the flag is already honoured.
  - Fix: Remove the parameter (and update the caller and test), or implement the contract: any future animation reads it, with a test that two frames differ only when it is false.
  - Done when: No unused parameter remains and the test name matches what it checks.
  - Verify: `grep -n "reduced_motion" orca_game/world_map.py orca_game/presentation.py`
  - Related: `tests/test_world_map.py`

- [x] **WMP-004** · Low · Confirmed in the code read: Node geometry is computed separately for drawing and for hit-testing
  - Evidence: Drawing uses `node_radius = max(13, min(21, round(scale * 0.024)))`, and `hit_test_world_map` uses `0.031`, `18`, `27` and `+ 9` independently. `presentation.py` calls the hit test with the constants `(WINDOW_WIDTH, WINDOW_HEIGHT)` while drawing uses `screen.get_size()`.
  - Impact: Changing a node size in one place silently moves the click target away from what is drawn, and the two sizes can diverge if the logical canvas ever differs from the window constants. Only exact-centre clicks are tested.
  - Fix: Add one `node_metrics(size)` helper returning the node radius, hit radius and positions, use it in both functions, and have the presentation pass the surface size that was drawn.
  - Done when: Draw and hit-test read the same helper, and a test checks that every drawn node's visible radius is inside its hit radius at several sizes.
  - Verify: `grep -n "0.024\|0.031\|WINDOW_WIDTH" orca_game/world_map.py orca_game/presentation.py | head`
  - Related: `orca_game/presentation.py`, `orca_game/display_scale.py`

- [x] **WMP-005** · Low · Confirmed in the code read: The campaign shape (21 levels, 3 per realm) is repeated as literals
  - Evidence: `world_map.py` has a `WORLDS` table with level ranges, names and colours, plus `range(1, 22)`, `min(21, ...)`, `(level - 1) // 3` and `/ 21`. `presentation.py` repeats `range(1, 22)` for the Orcalord unlock and the level state text.
  - Impact: Adding a level or a realm needs edits in several files, and the map would silently draw the wrong grid.
  - Fix: Define the campaign structure once (the config or a small `campaign.py`) and derive the map table, the unlock rules and the Orcalord condition from it.
  - Done when: No literal 21 or `// 3` remains in the map, and a test proves the map tracks the campaign definition.
  - Verify: `grep -n "21\|// 3\|range(1, 22)" orca_game/world_map.py orca_game/presentation.py | head -20`
  - Related: `orca_game/config.py`, `orca_game/world.py`

- [x] **WMP-006** · Info · Confirmed in the code read: Clicking a locked level gives no feedback
  - Evidence: `hit_test_world_map` returns `None` for locked levels. `presentation.py` then falls through to the footer-button check, which also does nothing for a point on a node.
  - Impact: A player who taps a locked level sees no response and cannot tell whether the click registered. The keyboard path shows "locked" through narration text.
  - Fix: Return the locked level (or a result object with a `locked` flag) so the presentation can show a short "Locked: clear the previous realm" notice and announce it to screen readers.
  - Done when: A test clicks a locked node and expects the notice.
  - Verify: `sed -n 814,822p orca_game/presentation.py`
  - Related: `orca_game/presentation.py`

- [x] **WMP-007** · Low · Confirmed in the code read: Map labels use very small text, and high contrast changes only a few colours
  - Evidence: At 540 px height `micro_font` is 10 px (`max(10, min(13, round(height * 0.018)))`) and `tiny_font` is 12 px; node status labels, realm tags and the legend use these. The high-contrast option only swaps a handful of colours.
  - Impact: Status labels and tags are hard to read for low-vision players, and the option does not enlarge them.
  - Fix: Raise the minimum sizes (for example 12 and 14 px), scale labels with the accessibility text-size option if one exists, and make high contrast also raise stroke widths and text contrast.
  - Done when: No label renders below 12 px at the default size, and a contrast check covers the lock, ready and clear states in high-contrast mode.
  - Verify: `grep -n "micro_font =\|tiny_font =" orca_game/world_map.py`
  - Related: `orca_game/accessibility.py`

<!-- review:orca_game/world_map.py:end -->
