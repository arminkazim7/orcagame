# Python porting guide

This guide is the working contract for extending Orca Adventure's Pygame CE implementation. The JavaScript game in `src/` is the behavioral reference; `ports/pygame/` is a separate implementation that must preserve campaign identity, authored content, mechanics, assets and progression.

## 1. Campaign vocabulary

Use these terms consistently:

- **World**: a major themed campaign region. The confirmed campaign structure has **8 worlds**.
- **Level**: one playable course inside a world. Each world contains multiple levels.
- **Campaign level number**: the stable one-based number used to identify a playable level across source data, Python code, tests, shortcuts and saves.

Do not use “stage” as a synonym for a world or level. Do not infer the number of worlds from the number of implemented Python levels. A level number is not a world number.

The Python runtime currently plays levels 1–9: Coral Coast levels 1–3, Sunken Ruins levels 4–6, and Deep Sea Trench levels 7–9. Level 10's authored Kelp Forest layout is now ported as data only; the Tangled Forest puzzle/runtime is not selectable yet. Its source objective includes a seedling bud, gated kelp fan, side-root switch, companion-assisted heart-root gate, growing kelp fields, root anchors and conditional currents.

**Campaign catalogue reconciliation:** the current JavaScript `src/game-config.js` lists seven named world records and 21 regular campaign levels, while the confirmed product structure is eight worlds. Treat eight worlds as the product requirement. Before implementing world-atlas navigation, world unlock progression or final-world navigation, reconcile the missing eighth world with canonical design/source material. Do not invent its name, level range, guardian or unlock rule. Keep the discrepancy visible until resolved.

## 2. Repository map

### JavaScript reference

- `src/game-config.js`: global dimensions, physics/progression constants, character catalogue and world records.
- `src/worlds/level-data.js`: authored per-level geometry, hazards, decoration, spawn points and pickup coordinates.
- `src/worlds/levels.js`: level construction, world assignment, layout normalization and puzzle association.
- `src/worlds/puzzle-data.js`: authored puzzle device definitions and dependencies.
- `src/worlds/WorldSystem.js`: active-level lifecycle and composition of puzzles, encounters, combat, environmental systems and progression.
- `src/player/`, `src/engine/`, `src/enemies/`, `src/progression/`, `src/save/`, `src/audio/`, `src/ui/`: player, simulation, enemies/guardians, progression, persistence, audio and interface behavior.

Read the JavaScript implementation before translating a mechanic. Comments and current Python behavior are useful context, but source behavior and authored data take precedence when parity is the goal.

### Python implementation

- `main.py`, `orca_game/app.py`: desktop/browser entry point and event loop.
- `game.py`: active game state, update order, player/enemy/projectile interaction and level completion.
- `world.py`: campaign-level data records and Python-authored layouts.
- `models.py`, `physics.py`, `camera.py`, `controls.py`: data models, movement/collision, camera and normalized input.
- `puzzle.py`, `level_five.py`, `level_six.py`, `level_seven.py`, `level_eight.py`, `level_nine.py`: puzzle/runtime logic for campaign levels 1–9. Level 10's `level_ten.py` is the next puzzle/runtime module.
- `enemies.py`, `bosses.py`: regular enemy and campaign guardian behavior.
- `sprite_manifest.py`, `sprites.py`, `enemy_sprites.py`, `boss_sprites.py`: animation metadata and SVG sprite loading.
- `renderer.py`: drawing and HUD.
- `tests/`: headless regression tests for data, simulation, puzzles, combat, sprites and controls.
- `assets/`: packaged source SVG artwork used by the Python runtime.

Keep modules focused. Prefer adding a level-specific data/runtime module over growing a single conditional-heavy function. Share mechanics only when their behavior is genuinely shared.

## 3. Porting workflow for each level

1. **Identify it.** Record campaign number, stable ID, display name, owning world ID/name, guardian (if any), and puzzle/runtime dependencies. Never derive a world index from a shortcut or treat a world as a level.
2. **Trace the source.** Read the matching `AUTHORED_LEVELS` entry, `src/worlds/levels.js`, relevant `puzzle-data.js` records and `WorldSystem` branches. Follow referenced systems such as light beams, breath, pressure, bioluminescence, shades, Tide Trials and companions.
3. **Write a behavior inventory before coding.** Capture world-space coordinates, dimensions, platform types, hazards, enemy spawns, pickups, checkpoints, exit bounds, puzzle IDs/dependencies, timers, current fields, boss arena bounds and completion conditions. Include player-visible hints and failure/recovery behavior.
4. **Port data faithfully.** Preserve stable IDs and authored values. Make explicit conversions only where Python's model differs, and document why. Do not copy a neighboring level and merely rename it.
5. **Implement runtime logic.** Separate immutable layout data from mutable puzzle/game state. Make prerequisites, interactions, timers, collision effects and completion rules explicit. Reuse shared systems where possible; isolate genuinely level-specific rules.
6. **Integrate.** Register data, puzzle/runtime, enemy spawns, guardian (if any), renderer/HUD requirements and completion path. Confirm selection loads the intended level and world, never a fallback.
7. **Add tests.** Cover catalogue metadata/layout, puzzle ordering and rejected interactions, movement/collision, hazards, pickups, checkpoints/recovery, enemy/guardian behavior, exit gating and regressions.
8. **Run checks and inspect.** Run the Python suite, compile check, desktop launch and Pygbag build. Visually compare against the JavaScript game. Record anything not verified as pending.
9. **Update docs.** Update `README.md` and `MIGRATION_STATUS.md` with exact world/level coverage and remaining differences. Data or sprite presence alone does not mean a level is playable.

## 4. Data and identity rules

- Use stable source IDs for worlds, levels, puzzle devices, enemies, pickups and guardians wherever they exist.
- Keep numeric campaign level separate from world identity. Levels 4, 5 and 6 belong to Sunken Ruins; they are not worlds 4, 5 and 6.
- Store world identity explicitly on each Python `CampaignLevel`. Do not reconstruct it from display-name strings.
- Keep authored coordinates in world space; convert to screen coordinates only in the renderer using the camera.
- Preserve one-way/solid platform distinctions, dimensions, collision bounds and spawn platform references.
- Keep puzzle state mutable and per active level; never mutate shared catalogue data.
- Keep level completion distinct from world completion. A level can complete without its whole world being complete. World completion/unlock rules belong in progression logic and must follow the source design.
- Keep bonus content, empowered Echo encounters and the finale distinct from regular campaign levels unless the source explicitly registers them as regular levels.

## 5. Simulation and gameplay parity

- Preserve fixed-step simulation intent. The Python game currently advances gameplay in 1/60-second substeps and clamps unusually large frame deltas.
- Normalize input through `InputState`; event handlers translate keys to actions rather than implementing gameplay rules.
- Keep update ordering deterministic: puzzle/environment state, currents, player physics, enemy updates, projectiles/combat, collectibles/checkpoints and exit/completion checks must not depend on rendering frame rate.
- Use source tuning and coordinate conventions as the starting point. Do not fix one behavior by changing unrelated global physics.
- Handle damage, invulnerability, protection power-ups, lives, checkpoint respawn and last-life recovery consistently.
- Puzzle interactions must validate prerequisites and provide useful feedback. Proximity alone must not bypass item, sonar, beam alignment, companion, pressure or sequence requirements.
- Guardian encounters must preserve source IDs, health/difficulty scaling, attack timing, vulnerability windows, arena constraints, defeat animation and exit gating.
- If Python deliberately simplifies a mechanic (for example, moving a magnetic object between authored stops instead of simulating continuous forces), document the difference. Never describe a simplified mechanic as source parity.

## 6. Asset and animation rules

- Prefer original SVG assets from `src/assets/`; copy them unchanged into `ports/pygame/assets/` unless a documented technical conversion is required.
- Treat sprite sheets as data contracts: frame dimensions, columns, rows, semantic state-to-row mapping, frame rate, draw scale and facing must match the source manifest.
- Do not assume all characters share row counts or animation names. Use explicit manifests and documented fallbacks.
- Keep asset paths package-relative for desktop and Pygbag.
- Cache rasterized frames/surfaces; do not parse SVG files every frame.
- Missing required artwork should be visible in logs/tests or an explicit asset error, not silently replaced by an unrelated placeholder.
- Test manifest metadata and visible drawing. Reading a file successfully does not prove correct rendering.

## 7. Build, test and acceptance

Run from `ports/pygame/`:

```bash
python -m pip install -e ".[test,web]"
python -m compileall -q main.py orca_game tests
python -m pytest
python main.py
python -m pygbag .
```

For headless CI/tests, use SDL dummy drivers:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest
```

On Windows PowerShell, set `$env:SDL_VIDEODRIVER = "dummy"` and `$env:SDL_AUDIODRIVER = "dummy"` before pytest.

Minimum test coverage for a new level:

- correct level number, stable ID, display name and owning world;
- geometry, hazards, decoration, spawns, pickups and checkpoint metadata;
- puzzle IDs, prerequisite order, invalid interactions and completion state;
- player physics/current/hazard behavior;
- collectibles, power-ups, lives and recovery;
- enemy and guardian behavior where applicable;
- exit remains locked until every required condition is satisfied;
- level selection/switching loads the correct level without stale mutable state.

Acceptance has separate gates: **automated tests**, **desktop visual/play test**, and **browser/Pygbag build and runtime test**. Passing one gate does not imply the others passed. Report exact commands and outcomes; never claim an unrun test passed.

## 8. Pull-request checklist

- [ ] “World” means campaign region; “level” means playable course; no campaign use of “stage”.
- [ ] The level belongs to the correct world and retains its stable ID.
- [ ] Source behavior/data were inspected, not guessed from a neighboring level.
- [ ] No source asset was unintentionally redrawn, renamed or omitted.
- [ ] New logic has deterministic tests, including negative/blocked paths.
- [ ] Existing Python tests and compile check were run.
- [ ] Desktop and browser acceptance are verified or explicitly pending.
- [ ] README and migration status reflect what is actually implemented.
- [ ] Simplifications and known differences are documented.
- [ ] World unlock, level unlock and campaign completion are not conflated.

## 9. Current baseline and next work

At the time of this update, Python supports playable levels 1–7: Coral Coast 1–3, Sunken Ruins 4–6 and Deep Sea Trench 7 (Echo Caverns). Level 8 (Deep Sea Trench — Dive 2) has authored static layout data in Python, but its puzzle/runtime is not integrated and it is not playable. Levels 9–21 are not available in the Python runtime. The port includes player movement, core combat, 15 regular enemy implementations, two guardian encounters, original character/enemy/guardian art and level-specific puzzle slices. Advanced environmental systems, progression/persistence, menus, local co-op and full source-parity tuning remain incomplete.

The next implementation unit should be the next unported level in campaign order, with its source data, puzzle rules and tests. Do not prioritize world-atlas or unlock UI until the campaign catalogue and eight-world metadata are reconciled.
