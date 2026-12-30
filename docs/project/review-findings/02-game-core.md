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



> Follow-up after GAM-002: Tide Trial isolation is being hardened independently of the broader puzzle-runtime protocol refactor. The remaining GAM-001 work is still open.

<!-- review:orca_game/game.py:end -->
