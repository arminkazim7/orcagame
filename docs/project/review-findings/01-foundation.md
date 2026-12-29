# Review findings: Section 1: Foundation

Findings from the file-by-file source review. The review plan and module status live in [`SOURCE_REVIEW_LEDGER.md`](../SOURCE_REVIEW_LEDGER.md); module requirements go to [`MODULE_REQUIREMENTS.md`](../MODULE_REQUIREMENTS.md). The index is in [`README.md`](README.md).

## How agents use this file

1. Pick an open finding (`- [ ]`). Check open pull requests first so nobody duplicates it.
2. Findings marked *Needs verification* start with the **Verify** command. If the problem is not real, tick the box and explain why in the pull request instead of changing code.
3. Fix it following `AGENTS.md` and the test rules there, make the **Done when** condition true, and tick the box in the same pull request.
4. Only change the checkboxes between the `<!-- review:... -->` markers. The review scripts replace those sections and keep ticked boxes, but they discard any other edit. Put notes in the pull request or below the end marker.
5. Finding IDs are stable. Do not renumber them.

<!-- review:orca_game/world.py:begin -->
## `orca_game/world.py`

Reviewed 2026-12-29 against `main@dad98a6, blob eb11f98`. Tests read: `tests/test_campaign.py`. Findings: 12.

**Strengths**
- Layout builders are pure functions that return fresh immutable objects on every call, so levels cannot share mutable state.
- `TrenchLightSource.__post_init__` validates its fields (finite numbers, positive radius, non-empty strings) and fails fast.
- `create_campaign_level` rejects bool and non-integer level numbers with an explicit type check.
- `tests/test_campaign.py` checks invariants over all 21 levels (support under every spawn and pickup, no pickup inside a hazard) and has edge-case tests for `_nearest_floor_support`.
- The hazard check uses the candidate platform's own height (the bug fixed in PR #563 is gone).

**Findings** (tick the box in the same pull request that fixes it)

- [x] **WLD-001** · Medium · Confirmed in the code read: Level 1 is the implicit fall-through default of the level dispatch
  - Evidence: `_create_campaign_level_without_flora` has `if number == 2` through `if number == 21` branches that return, and Level 1's layout is the code that follows them. The module docstring promises that unsupported levels fail explicitly instead of showing another stage's geometry, and a test docstring records a past regression where Level 7 had no dispatch entry and silently returned Level 1.
  - Impact: Removing or mistyping any branch (or adding a level to the range check without a builder) silently serves Level 1 geometry under another level's name. The regression test only covers numbers 1 to 21 as they exist today.
  - Fix: Replace the if-chain with an explicit table `_LEVEL_BUILDERS = {1: _create_coral_level_one, 2: ..., 21: ...}`, move the Level 1 literal into its own function, and look the builder up with a clear error for missing keys. Derive the valid range from the table.
  - Done when: There is no code path that returns a level whose `number` differs from the request. A test asserts that the table keys are exactly 1 to 21 and that each builder returns its own number.
  - Verify: `grep -n "if number ==" orca_game/world.py | head -30`
  - Related: `tests/test_campaign.py`

- [x] **WLD-002** · Low · Confirmed in the code read: Invalid level numbers raise `NotImplementedError` with a stale message
  - Evidence: Out-of-range and non-integer inputs raise `NotImplementedError("Campaign level N has not been migrated to Python yet")`, although all 21 levels are ported. Three tests assert this exact type and message (`test_campaign_layout_import_supports_all_twenty_one_levels`, `test_campaign_layout_rejects_non_integer_and_out_of_range_numbers`).
  - Impact: Callers cannot tell a bad argument from missing work, and the message tells maintainers a migration is pending when it is not. Code that catches `NotImplementedError` to mean "not ported yet" would swallow real input errors.
  - Fix: Raise `ValueError` (or `LookupError`) with a message such as "Campaign level must be an integer from 1 to 21, got ..." and update the three tests in the same change.
  - Done when: The exception type and message describe invalid input, and no test or caller depends on `NotImplementedError` or "not been migrated".
  - Verify: `grep -rn "has not been migrated\|NotImplementedError" orca_game tests`
  - Related: `tests/test_campaign.py`, `orca_game/game.py`, `orca_game/world_map.py`

- [x] **WLD-003** · Medium · Confirmed in the code read: 21 hand-copied builders repeat shared constants; `WORLD_WIDTH` is imported but unused
  - Evidence: Every builder repeats `width=4_800`, `start=(80, GROUND_Y - 48)`, `exit_bounds=(4_690, GROUND_Y - 90, 70, 90)` and a per-world `background`/`theme`. `WORLD_WIDTH` is imported from `config` and never used. Many levels in a realm repeat identical decoration lists.
  - Impact: A change to the level width, start or exit needs 21 edits and drifts silently. The unused import fails a linter. Per-world identity (background, theme) can differ between sibling levels by typo.
  - Fix: Define per-world presets once (background, theme, flora) and per-level data tables, use `WORLD_WIDTH` and shared start/exit helpers, and keep exact-record parity tests so the refactor is provably behaviour-neutral. Make the Level 6 width an explicit field.
  - Done when: No literal `4_800` or `4_690` remains in the builders, the unused import is gone, and the parity tests pass unchanged.
  - Verify: `grep -c "4_800" orca_game/world.py && grep -n "WORLD_WIDTH" orca_game/world.py orca_game/config.py`
  - Related: `orca_game/config.py`, `tests/test_campaign.py`

- [ ] **WLD-004** · Medium · Needs verification: Level 6 is 8,200 px wide while every other level is 4,800 px
  - Evidence: `_create_sunken_ruins_level_six` is documented as an "Expanded" layout: five floors, width 8,200, exit at x=8,090. All other builders use width 4,800. The repository instructions and level-design briefs describe individually authored 4,800 px levels.
  - Impact: Code or documents that assume 4,800 px (camera limits, world-map or save validation, the parity record, ports) can be wrong for Level 6. If the expansion is intentional it needs to be recorded; if it is a leftover it breaks parity with the source.
  - Fix: Confirm against the archived source and `docs/PARITY_AND_ACCEPTANCE.md`. If intentional, record it in the parity document and add a test that fixes Level 6's width. If not, restore the source layout. Either way, express the width through the shared constant or an explicit field (see WLD-003).
  - Done when: The parity document states Level 6's width and a test asserts it.
  - Verify: `grep -rn "8_200\|8200\|8_090" orca_game tests docs; git show javascript-final:src/worlds/levels.js | grep -n "width\|8200"`
  - Related: `docs/PARITY_AND_ACCEPTANCE.md`, `orca_game/camera.py`, `orca_game/level_six.py`

- [ ] **WLD-005** · Medium · Confirmed in the code read: Floor detection is a size heuristic that the tests duplicate
  - Evidence: `_campaign_floor_platforms` treats any platform with `not one_way and height >= 60 and width >= 100` as bottom terrain. Level 2's solid `garden-flee-light-baffle` (20 x 26) is excluded only because it is small, and `test_campaign_layouts_use_only_bottom_terrain_and_supported_pickups` re-implements the same rule.
  - Impact: A future solid baffle or step of 100 x 60 or more is silently treated as floor, so pickups and enemy spawns snap onto it. Because the tests copy the rule, they would not catch it.
  - Fix: Mark terrain explicitly (a platform role or an authored list of floor IDs) and make production code expose one `campaign_floors(level)` helper that the tests import instead of re-implementing.
  - Done when: Floor identity does not depend on width or height, and tests call the production helper.
  - Verify: `grep -rn "height >= 60" orca_game tests`
  - Related: `orca_game/models.py`, `tests/test_campaign.py`

- [ ] **WLD-006** · Low · Confirmed in the code read: Badge and Double Shot placement ignore hazard clearance
  - Evidence: Badges go to the centre of `floors[len(floors) // 2]` without calling `_nearest_floor_support`, and Double Shot uses `avoid_hazards=not double_shot`. In Level 1 the badge spans x 2480 to 2510 and the `urchins-2` spikes start at x 2510, so the clearance is exactly 0; the test stays green only because it compares with strict inequalities.
  - Impact: Any hazard edit that shifts a few pixels puts a pickup inside spikes. A player collecting the pickup beside zero clearance is exposed to the hazard.
  - Fix: Route badges through `_nearest_floor_support(..., avoid_hazards=True)` and add a named minimum clearance constant that the tests assert (for example at least 12 px). Decide and document why Double Shot is exempt, or remove the exemption.
  - Done when: A test asserts a minimum horizontal clearance between every non-pearl pickup and every hazard in all 21 levels.
  - Verify: `python -c "from orca_game.world import create_campaign_level as c; l=c(1); b=next(i for i in l.collectibles if i.kind=='badge'); h=next(h for h in l.hazards if h.id=='urchins-2'); print(h.x-(b.x+30))"`
  - Related: `tests/test_campaign.py`

- [ ] **WLD-007** · Low · Confirmed in the code read: Only `TrenchLightSource` validates its data; levels and pickups are unchecked
  - Evidence: `CampaignLevel`, `Collectible`, `Hazard`, `EnemySpawnPoint` and `Decoration` have no `__post_init__` checks. Kinds are free strings (`"spikes"`, `"vent"`, `"powerup"`, `"checkpoint"`, `"badge"`, `"pearl"`) and `power_up` is a free string that must be set only for power-ups.
  - Impact: A typo in a kind, a duplicate ID, a `platform_index` out of range or an exit outside the level shows up only later, in a renderer or at runtime.
  - Fix: Use `Literal` or `Enum` types for kinds, add validation (unique IDs, valid indices, start and exit inside the level, `power_up` present exactly when kind is `powerup`) in `__post_init__` or a `validate_campaign_level()` that tests run over all 21 levels.
  - Done when: A single test calls the validator for every level and for a set of deliberately broken fixtures.
  - Verify: `grep -n "__post_init__" orca_game/world.py`
  - Related: `orca_game/models.py`, `orca_game/renderer.py`

- [ ] **WLD-008** · Low · Needs verification: Frozen dataclasses hold mutable dicts
  - Evidence: `CampaignLevel` is `frozen=True, slots=True` but has dict-typed fields (`light_network`, `breath_profile`, `pressure_profile`, `predator_prey`) and tuples of dicts (`puzzle_devices`, `movable_objects`, `current_zones`, ...).
  - Impact: Frozen suggests deep immutability, but the nested dicts can be edited by any consumer, and once populated the generated `__hash__` raises `TypeError`. Shared dicts could leak state between a level and its restored copy.
  - Fix: Check how other modules populate and read these fields. Either deep-freeze them (tuples and `MappingProxyType`), or document them as mutable and stop using the level as a hash key.
  - Done when: A test shows that a populated level cannot be mutated through its nested fields, or the fields are documented as mutable.
  - Verify: `grep -rn "puzzle_devices=\|light_network=\|replace(.*world" orca_game | head -20`
  - Related: `orca_game/game.py`, `orca_game/custom_level.py`

- [x] **WLD-009** · Low · Confirmed in the code read: Docstrings and comments point to the removed JavaScript source
  - Evidence: The module docstring says "translated from src/worlds/level-data.js". Builders cite `AUTHORED_LEVELS[n]` and comments mention `createLevel()` and `levels.js`. The JavaScript source is removed from `main` and kept only at tag `javascript-final`.
  - Impact: Maintainers cannot find the referenced files, and the references suggest a live source of truth that no longer exists.
  - Fix: Reference the tag explicitly (for example "javascript-final:src/worlds/level-data.js") or drop the pointer, and state that the Python data is now authoritative.
  - Done when: No comment refers to a path that does not exist on `main` without naming the tag.
  - Verify: `grep -n "level-data.js\|levels.js\|createLevel\|AUTHORED_LEVELS" orca_game/world.py | head -40`
  - Related: `docs/README.md`

- [ ] **WLD-010** · Low · Needs verification: Exact layout parity is asserted for only some levels in `tests/test_campaign.py`
  - Evidence: Exact platform, hazard, spawn and collectible values are asserted for Levels 1, 2, 3, 8, 9, 10 and 11. For the others the file checks only generic invariants. The ledger says layout parity compares exact records, which may live in another test file.
  - Impact: A coordinate typo in Levels 4 to 7 or 12 to 21 would pass the invariant checks. Some placements (such as the unmapped pearl clams) are not covered at all.
  - Fix: Find where the exact-record comparison lives. If it does not cover all 21 levels, add a data-driven parity test against a snapshot exported from the `javascript-final` tag.
  - Done when: A test compares exact platform, hazard, spawn, decoration and collectible records for every level.
  - Verify: `grep -rln "create_campaign_level" tests; grep -rn "parity" tests/test_campaign_current_echo_parity.py | head`
  - Related: `tests/test_campaign_current_echo_parity.py`, `tests/test_puzzle_data_parity.py`, `docs/PARITY_AND_ACCEPTANCE.md`

- [x] **WLD-011** · Low · Confirmed in the code read: Unnamed placement constants and a doubled hazard filter
  - Evidence: Insets 12/42 (pickup) and 20/50 (spawn), the 20 px search step, the 30 px pickup size, vertical offsets 15/36/38, the badge offsets -15/-38 and the Double Shot x of 2400.0 are inline literals. The hazard-clearance expression evaluates the same vertical-overlap filter twice (once for `min`, once for `any`).
  - Impact: The numbers encode the pickup size and source margins implicitly, so changing the pickup size breaks placement silently, and the duplicated expression is easy to edit in only one place.
  - Fix: Name the constants (for example `PICKUP_SIZE`, `PICKUP_INSET`, `SPAWN_INSET`, `CHECKPOINT_OFFSET`), compute the overlapping hazards once, and take the Double Shot x from data.
  - Done when: No magic placement numbers remain in the placement helpers, and the hazard filter is computed once.
  - Verify: `grep -n "pickup_vertical_offset\|trailing_inset\|2400.0" orca_game/world.py`

- [x] **WLD-012** · Info · Confirmed in the code read: Flora placement assumes three levels per world
  - Evidence: `create_campaign_level` derives the species with `(number - 1) % len(primary_kinds)` and `_WORLD_FLORA[level.world_id]`, with fixed x fractions (0.28, 0.73) and y values (190 + i*18, 235 - i*14).
  - Impact: It works only while each world has exactly three consecutive levels starting at 1 mod 3. A new world or a different level count gives the wrong species, and an unknown world raises a bare `KeyError`.
  - Fix: Compute the index from the level's position within its world (or store the species in the level data) and raise a clear error for an unknown world.
  - Done when: Flora selection is independent of global level numbering, and a test covers an unknown world ID.
  - Verify: `grep -n "_WORLD_FLORA\|species_index" orca_game/world.py`
  - Related: `orca_game/config.py`

<!-- review:orca_game/world.py:end -->
