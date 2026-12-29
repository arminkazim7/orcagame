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

- [ ] **GAM-001** · Medium · Confirmed in the code read: Level-number special cases and level geometry live inside the generic `Game`
  - Evidence: `__init__`, `_step`, `_sync_puzzle_geometry` and `_try_interact` branch on `level_number` / `world.number` for 1, 10, 11, 12, 14, 18 and 19. Level-specific platforms are hard-coded in the constructor (`upper-reef-seal`, `seedshot-reef-shelf`, `norns-shade-cache-gate`).
  - Impact: Every new level mechanic needs an edit in `Game`, and these branches run for any mode that reuses a campaign level number (see GAM-002). The class cannot be reasoned about without knowing every level.
  - Fix: Give each puzzle runtime a small protocol (for example `geometry(game)`, `update_for_game(game, dt)`, `completion_message`) and move the three hard-coded platforms next to their puzzles. `Game` should call the protocol, not test level numbers.
  - Done when: `game.py` contains no `world.number == N` or `level_number == N` comparisons except in tests, and the level modules own their geometry.
  - Verify: `grep -n "world.number ==\|level_number ==" orca_game/game.py | wc -l`
  - Related: `orca_game/puzzle.py`, `orca_game/level_ten.py`, `orca_game/level_fourteen.py`, `orca_game/level_nineteen.py`

- [ ] **GAM-002** · Medium · Needs verification: Tide Trials keep the realm's level number, so level-specific branches may act on `TideTrialPuzzle`
  - Evidence: For a trial, `level_number` and `world.number` stay equal to the realm's level (the world is only resized with `replace`). `_sync_puzzle_geometry` then runs the number-keyed code, for example `self.puzzle.states["bubble-vent"]` for 1, `gate_blocked` for 10, `floe_transform` for 14 and `interact_from_shade` for 19, while the active puzzle is `TideTrialPuzzle`. Level 18 also creates `PressureDepthSystem`.
  - Impact: If `TideTrialPuzzle` does not provide those attributes, a trial for the affected realm raises `KeyError` or `AttributeError` at construction or on the first step. If it does, the trial silently inherits behaviour from the campaign level.
  - Fix: Check each realm level the trial catalogue can produce. Skip every number-keyed branch for trials (see GAM-001) and add a test that constructs and steps a `Game` for every realm level.
  - Done when: A test builds `Game(tide_trial=...)` for every catalogue realm and steps it for at least 120 frames without error.
  - Verify: `grep -rn "tide_trial=" tests orca_game | head -20   # then construct and step a Game per realm level`
  - Related: `orca_game/tide_trials.py`, `tests/test_tide_trials.py`

- [ ] **GAM-003** · Medium · Confirmed in the code read: The initial status text has no Level 7 entry; Level 7 and custom levels get Level 14's text
  - Evidence: The conditional chain that sets `status_message` covers levels 1 to 6, then 8 to 13 and 15 to 21, and its final `else` is the text "Moor the western, middle and eastern ice floes in sequence...". Level 7 (and custom levels, whose `level_number` is 0) fall into that `else`. `status_remaining` starts at 0.0, so whether the player sees it depends on the HUD.
  - Impact: Level 7 (Echo Caverns) can show the objective of Level 14, and custom levels start with an unrelated ice-floe instruction.
  - Fix: Replace the chain with a table keyed by level number with an explicit entry for all 21 levels, a custom-level default taken from the custom objective, and an error for a missing entry. Add a test that checks the initial text of each level.
  - Done when: A test shows that every level's initial message mentions its own objective, and Level 14 is no longer the default.
  - Verify: `python -c "from orca_game.game import Game; print(Game(7).status_message)"`
  - Related: `orca_game/hud.py`, `orca_game/level_seven.py`

- [ ] **GAM-004** · Medium · Confirmed in the code read: Player 2's sonar skips the sound-radar ticks, edge markers and captions
  - Evidence: `_try_sonar` calls `_capture_sonar_returns` (positional audio events, `sonar_markers`, captions). `_try_partner_sonar` only emits a generic sonar event, calls `puzzle.sonar` and records a journal scan.
  - Impact: In co-op, the second diver gets no spatial audio ticks, markers or captions from their pulse, which breaks the accessibility feature (Sound Radar, F-03) that expects each pulse to produce its own returns.
  - Fix: Call `_capture_sonar_returns(self.partner)` and the same caption logic in `_try_partner_sonar`. Share one `_pulse_sonar(actor, index)` helper for both divers.
  - Done when: A co-op test shows that a partner pulse produces `sonarReturn` events, markers and captions positioned from the partner.
  - Verify: `sed -n '/def _try_partner_sonar/,/def _fire/p' orca_game/game.py | grep -c "_capture_sonar_returns"`
  - Related: `orca_game/sonar_radar.py`, `docs/FEATURE_BACKLOG.md`

- [ ] **GAM-005** · Medium · Needs verification: Calls (whistle, low pulse, contact) only work in Level 2 and custom levels
  - Evidence: `_try_calls` returns immediately unless `self.world.number == 2` or the level is custom (and always for Tide Trials).
  - Impact: If calls are meant to work elsewhere (low pulse against small fish, contact calls to companions in Levels 10 to 12, harmony gates), they do nothing there, which would be a parity gap with the JavaScript game.
  - Fix: Compare with `docs/PARITY_AND_ACCEPTANCE.md` and the archived source. If calls are intended everywhere, dispatch by a puzzle capability (`emit_call`) instead of a level number. If not, document the restriction.
  - Done when: The parity document states where calls work and a test covers a call in each level that has a listener.
  - Verify: `grep -n "emit_call" orca_game/*.py | head; git show javascript-final:src/worlds/PuzzleSystem.js | grep -n "hearCall\|player.call"`
  - Related: `docs/PARITY_AND_ACCEPTANCE.md`, `orca_game/level_ten.py`, `orca_game/level_eleven.py`

- [ ] **GAM-006** · Medium · Confirmed in the code read: Pressure-emitter edge and warning state is keyed by device ID only
  - Evidence: `custom_pressure_network_active` and `custom_pressure_network_warnings` are dictionaries keyed by `device_id`. Two emitters controlled by the same device (for example different `device_value` states) read and write the same entries.
  - Impact: One emitter's "inactive" update pops the other emitter's pending warning, and `was_active` is overwritten between the two, so edge detection can fire early, late or never.
  - Fix: Key the state by emitter ID (or by the tuple of emitter and device), and store the active flag and warning timer on a small per-emitter object instead of two parallel dictionaries.
  - Done when: A test with two emitters sharing one device, one active at value 1 and one at value 2, fires each exactly once per activation.
  - Verify: `grep -n "custom_pressure_network_active\|custom_pressure_network_warnings" orca_game/game.py`
  - Related: `orca_game/custom_level.py`, `orca_game/environment.py`

- [ ] **GAM-007** · Low · Confirmed in the code read: Emitter activation during cooldown is swallowed; the network tuple shape is inconsistent
  - Evidence: A warning is armed only when `active and not was_active and cooldown <= 0.0`. If the device switches on during a cooldown there is no retrigger while it stays on. `custom_pressure_networks` is annotated as 3-tuples, but 4-tuples are stored and `_apply_custom_pressure_fields` also accepts the legacy 3-tuples.
  - Impact: Authors see a device that is on but inert; the annotation misleads readers; two tuple formats double the tests needed.
  - Fix: Decide the intended behaviour (queue the burst until the cooldown ends, or document the swallow), replace the tuples with a small dataclass, and drop the legacy format once fixtures are updated.
  - Done when: Behaviour is documented and tested for activation during cooldown, and only one network record format exists.
  - Verify: `grep -n "custom_pressure_networks" orca_game/game.py tests/*.py | head`

- [ ] **GAM-008** · Medium · Confirmed in the code read: Harmful beam damage uses the segment's bounding box, not the beam
  - Evidence: `_apply_light_hazards` builds `left/top/width/height` from the min and max of the two endpoints (plus padding) and tests the diver against that rectangle.
  - Impact: For a diagonal beam the bounding box is large, so a diver can be damaged while far from the visible beam, inside the empty corner of the rectangle.
  - Fix: Test the player rectangle against the segment itself (slab or Liang-Barsky segment-versus-rectangle test, expanded by the beam half-width).
  - Done when: A test places a diver in the corner of a diagonal beam's bounding box, away from the beam, and expects no damage; a diver on the beam is damaged.
  - Verify: `grep -n "harmful" orca_game/*.py | head`
  - Related: `orca_game/light_beams.py`

- [ ] **GAM-009** · Medium · Needs verification: Any shootable device triggers the Level 1 seedshot activation
  - Evidence: `_update_projectiles` finds the first device with `item.shootable` within 32 px and calls `self.puzzle.activate_seedshot_bud()` without passing the device. Level 1's gate and shelf platforms are also hard-coded in `Game`.
  - Impact: A custom or later-level puzzle with a shootable device either lacks that method (an `AttributeError` on the first shot) or activates the wrong device.
  - Fix: Pass the hit device to a generic `puzzle.activate_shootable(device_id)`, with the Level 1 bud implementing it, and move the Level 1 shelf and gate into `LevelOnePuzzle` (see GAM-001).
  - Done when: A test shoots a shootable device in a custom level and in Level 1 and each activates its own device.
  - Verify: `grep -n "activate_seedshot_bud\|shootable" orca_game/*.py | head -20`
  - Related: `orca_game/puzzle.py`, `orca_game/custom_puzzle.py`

- [ ] **GAM-010** · Low · Confirmed in the code read: `_check_exit` rewrites the status message on every simulation step
  - Evidence: While one diver is in the exit, or while the puzzle is incomplete or the boss alive, `_check_exit` calls `_set_message(...)` each `_step`, resetting the message timer.
  - Impact: Hints, sonar captions and interaction messages are overwritten within one frame whenever a diver stands in the exit area, so they cannot be read.
  - Fix: Show each exit hint only when its condition changes or after a short cooldown, and do not override a message that is still active.
  - Done when: A test shows that a sonar caption set while one diver stands in the exit is still the status message on the next frame.
  - Verify: `sed -n '/def _check_exit/,/def stop/p' orca_game/game.py | grep -c "_set_message"`
  - Related: `orca_game/hud.py`

- [ ] **GAM-011** · Low · Confirmed in the code read: Gameplay constants are scattered as literals in `game.py`
  - Evidence: Starting and recovery lives (3), the life cap (99), `SCORE_LIFE_THRESHOLD`, the 250 and 500 point awards, shot cooldown 0.22, projectile speed 560 and spread 65, invulnerability times (0.9, 1.1, 1.5, 0.65), freeze times, the 30 px pickup box, the fall margin `GROUND_Y + 120`, the journal radius 680 and the contact-call range 900.
  - Impact: The values cannot be tuned or tested in one place, and ports and tools must copy them.
  - Fix: Move them into `config.py` (or a `balance.py`) with units and comments, and import them in `game.py` and the tests.
  - Done when: No tuning literals remain in `game.py`.
  - Verify: `grep -n "0\.22\|560\|SCORE_LIFE_THRESHOLD\|GROUND_Y + 120\|min(99" orca_game/game.py`
  - Related: `orca_game/config.py`

- [ ] **GAM-012** · Low · Confirmed in the code read: Invalid constructor arguments raise `NotImplementedError`, and `difficulty` is never validated
  - Evidence: An unknown Echo stage or campaign level raises `NotImplementedError` ("currently plays campaign levels 1-21 only") and the allowed values are hard-coded tuples. `difficulty` is stored as given; only `"explorer"` is ever compared here.
  - Impact: A typo such as `"hrad"` is accepted at construction and may fail later, at boss spawn time, deep in a play session.
  - Fix: Raise `ValueError` for bad arguments, derive the allowed ranges and difficulties from one source, and validate `difficulty` in the constructor.
  - Done when: `Game(1, difficulty="hrad")` fails immediately with a clear message, and tests cover each bad argument.
  - Verify: `grep -rn "difficulty" orca_game/enemies.py orca_game/bosses.py | head`
  - Related: `orca_game/enemies.py`, `orca_game/bosses.py`, `orca_game/world.py`

- [x] **GAM-013** · Low · Confirmed in the code read: `Any` is used in an annotation but never imported
  - Evidence: `self.custom_water_volumes: list[dict[str, Any]] = []` uses `Any`, and `typing.Any` is not imported. It works at runtime only because of `from __future__ import annotations`.
  - Impact: A linter (F821) or type checker reports an undefined name, and any code that evaluates the annotation raises `NameError`.
  - Fix: Add `from typing import Any`, and run a linter in CI.
  - Done when: `typing.Any` is explicitly imported for the custom water-volume annotation.
  - Verify: `grep -n "from typing import Any" orca_game/game.py`

- [ ] **GAM-014** · Low · Confirmed in the code read: `__init__` and `_step` are very large
  - Evidence: The constructor is roughly 340 lines (pressure, breath, shade, boss and platform setup plus a 22-way conditional-expression message). `_step` is roughly 250 lines with 25 responsibilities. Breath and pressure setup each have duplicated profile-versus-campaign branches.
  - Impact: Hard to read and test, and a likely place for the next level-number regression (compare GAM-003).
  - Fix: Extract factory helpers (`_build_pressure_systems`, `_build_breath_system`, `_initial_status_message`) and split `_step` into named phases (puzzle, environment, movement, combat, boss, collection).
  - Done when: No method is longer than about 80 lines, and the extracted helpers have unit tests.
  - Verify: `awk '/def __init__/,/def transition_environment/' orca_game/game.py | wc -l`

- [ ] **GAM-015** · Low · Confirmed in the code read: Puzzle update dispatch is an exact-type lookup with a silent default
  - Evidence: `_PUZZLE_UPDATE_ADAPTERS.get(type(self.puzzle), _update_default_puzzle)` ignores subclasses, and many puzzle types (Levels 7, 8, 10 to 15, 19, 20 and the custom puzzle) are not registered and fall to `puzzle.update(dt)` without divers.
  - Impact: A subclass or a new puzzle type silently gets the default signature, which may be the wrong one, and the failure shows up as a `TypeError` or missing behaviour at runtime.
  - Fix: Give puzzles a common update protocol, or use an ordered `isinstance` registry plus a test that every class returned by the factories is either registered or explicitly marked as default.
  - Done when: A test enumerates the puzzle classes from `_CAMPAIGN_PUZZLE_FACTORIES` and checks each has a deliberate adapter.
  - Verify: `grep -n "_PUZZLE_UPDATE_ADAPTERS" orca_game/game.py`
  - Related: `orca_game/puzzle.py`, `orca_game/custom_puzzle.py`

- [ ] **GAM-016** · Low · Needs verification: `audio_events` and `journal_events` are append-only inside `Game`
  - Evidence: `_emit_audio_event` appends to `self.audio_events`, and journal scans append to `journal_events`. Nothing in `game.py` removes entries.
  - Impact: If the application does not drain them every frame (audio unavailable, headless runs, tests, long sessions), the lists grow without bound.
  - Fix: Confirm that `app.py` drains both lists each frame, add a bounded deque with a drop policy, and test the no-audio path.
  - Done when: The event lists cannot grow past a fixed size.
  - Verify: `grep -rn "audio_events\|journal_events" orca_game | grep -v "append"`
  - Related: `orca_game/app.py`, `orca_game/audio.py`

- [ ] **GAM-017** · Low · Confirmed in the code read: The HUD air contract is injected into the active puzzle for Player 1 only
  - Evidence: `_step` writes `self.puzzle.air`, `air_grace_remaining`, `air_damage_remaining` and `air_warning_shown` from diver 0's breath state, with a comment about keeping the existing HUD contract.
  - Impact: A reusable breath system is exposed through mutable attributes on unrelated puzzle objects, Player 2's air cannot be shown, and a puzzle using `__slots__` would break.
  - Fix: Let the HUD read `game.breath_system.state_for(index)` for each diver and remove the attribute injection.
  - Done when: The HUD shows both divers' air and no code assigns `puzzle.air`.
  - Verify: `grep -rn "puzzle.air\|\.air_grace" orca_game | head`
  - Related: `orca_game/hud.py`, `orca_game/environment.py`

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

- [ ] **GAM-020** · Info · Confirmed in the code read: Co-op asymmetries: boss start uses Player 1 only, and the partner is always a raccoon
  - Evidence: `_start_boss_if_ready` compares only `self.player.x` with the arena edge, and the partner is always created with `character_type="raccoon"`.
  - Impact: If Player 2 enters the arena first nothing starts; Player 1 choosing the raccoon gives two identical-looking divers.
  - Fix: Start the encounter when any active diver crosses the arena edge, and let the second diver's character come from the profile or a different default.
  - Done when: A co-op test starts the boss when only Player 2 crosses the arena edge.
  - Verify: `grep -n "character_type=\"raccoon\"\|def _start_boss_if_ready" orca_game/game.py`
  - Related: `orca_game/app.py`

<!-- review:orca_game/game.py:end -->
