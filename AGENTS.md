# AGENTS.md — Python/Pygame port

## Scope

The whole repository is the Pygame Community Edition/Pygbag port. The original JavaScript implementation was removed from `main`; the final JavaScript state is preserved at tag `javascript-final` (`1306e2fe8e`). Its requirements are available under `docs/js-reference/`.

When the port and archived JavaScript source disagree, follow the JavaScript behavior unless the difference is intentionally documented as a Pygame-only feature.

## Repository status and source of truth

- `main` is the current Pygame implementation.
- `docs/js-reference/AGENTS.md` and `docs/js-reference/<module>/AGENTS.md` describe the behavioral reference requirements.
- `docs/js-reference/worlds/AGENTS.md` contains campaign and level identity rules.
- `docs/PARITY_AND_ACCEPTANCE.md` records parity audits and acceptance work.
- Code wins over stale documentation. If code, tests, and documentation disagree, keep the change focused and update the documentation in the same change.

## Campaign identity

- World: a themed campaign region.
- Level: one playable course.
- The canonical campaign has seven regular worlds with 21 levels, three levels per world.
- World 8 — Bonus stages contains Echo 1–7 and The Convergence finale.
- Do not invent an eighth regular world or derive world identity from a level number.
- Keep regular level completion, world completion, Echo unlocks, and Convergence unlocks as separate states.
- Preserve stable source IDs for worlds, levels, puzzle devices, enemies, pickups, guardians, companions, and collectibles.

## Project structure

- `main.py`, `orca_game/app.py`: desktop/browser entry point and event loop.
- `orca_game/game.py`: active game state, update order, player interaction and level completion.
- `orca_game/world.py`: campaign catalogue and world/level records.
- `orca_game/models.py`, `physics.py`, `camera.py`, `controls.py`: data models, simulation, camera and normalized input.
- `orca_game/puzzle.py` and level modules: shared puzzle primitives and level-specific runtimes.
- `orca_game/enemies.py`, `bosses.py`, `orca_game/bonus/`: regular enemies, campaign guardians and bonus encounters.
- `orca_game/sprites.py`, `enemy_sprites.py`, `boss_sprites.py`, `assets/`: artwork and animation loaders.
- `orca_game/save_data.py`, `resume_data.py`, `save_transfer.py`, `javascript_live_import.py`: persistence and live-save conversion.
- `tests/`: deterministic headless regression coverage.

## Implementation rules

### Tracing and data

Before changing or adding a mechanic:

1. Identify the campaign number, stable ID, display name and owning world.
2. Inspect the matching frozen source contract and archived JavaScript implementation.
3. Write a behavior inventory covering geometry, platforms, hazards, spawns, collectibles, checkpoints, exits, puzzle IDs, timers and completion conditions.
4. Preserve authored world-space coordinates and stable IDs.
5. Separate immutable catalogue data from mutable per-run state.
6. Do not copy a neighboring level and rename it.
7. Reuse shared systems rather than creating competing implementations.

### Simulation

- Advance deterministic gameplay in fixed 1/60-second simulation steps.
- Normalize input through `InputState`; event handlers should translate keys/buttons to actions rather than implementing gameplay rules.
- Keep update ordering stable: environment/puzzles, currents, player physics, enemies, projectiles/combat, collectibles/checkpoints, and exit/completion checks.
- Preserve source difficulty, speed, damage, fire-rate, health, gravity and collision tuning unless the documented source contract differs.
- Preserve lives, invulnerability, bubbles, power-ups, checkpoint respawn and last-life recovery behavior.
- Puzzle interactions must validate prerequisites and proximity; proximity alone must not bypass authored requirements.
- Guardian mechanics must preserve identity, health scaling, phase timing, weakness windows, arena bounds, defeat timing and exit unlocking.
- Document intentional Pygame-only mechanics or deliberate simplifications. Do not describe a simplification as source parity.

### Runtime state and saves

Anything that survives save/load or respawn must:

1. Be serialized in the owning system or resume DTO.
2. Validate types, finite values, bounds and known IDs.
3. Restore safely and default safely for older snapshots.
4. Have round-trip and invalid-snapshot tests.
5. Preserve existing snapshots unchanged when import or validation fails.

JavaScript live-save import is a strict supported subset. Unknown IDs, invalid ranges, unsupported co-op state and ambiguous legacy hostile-projectile ownership must return a clear profile/progression fallback rather than corrupting existing stores.

## Assets and rendering

- Use original source artwork from `assets/` or copied from the archived source where licensed for this repository.
- Keep frame dimensions, columns, rows, state-to-row mappings and facing rules consistent with the manifests.
- Package assets relative to the package/Pygbag paths.
- Cache rasterized frames; do not parse SVG files every frame.
- Missing required artwork must be visible in logs/tests or an explicit asset error, not silently replaced with an unrelated placeholder.
- Tests must cover manifest metadata and visible drawing. Successfully opening a file is not enough to prove correct rendering.

## Pygame-only features

Pygame-only features are allowed when explicitly documented and are not source-parity requirements.

- Keep custom-level documentation and validation separate from source campaign data.
- Preserve source IDs and campaign progression when Pygame-only features are used.
- Do not use Pygame-only unlock or feature state to manufacture campaign/Echo/Convergence completion records.

## Testing

Commands run from the repository root:

```powershell
python -m pip install -e ".[test,web]"
python -m compileall -q main.py orca_game tests
python -m pytest
python main.py
python -m pygbag .
```

Headless runs use:

```powershell
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest
```

Test requirements:

- Use `node:test`? No: Pygame tests use pytest and deterministic fixtures.
- Add or update a test for every behavior, bug fix and validation rejection.
- Prefer public APIs and public runtime behavior over private fields.
- Cover metadata, geometry, blocked paths, puzzles, movement/collision, enemies, guardians, checkpoints, pickups, saves and level switching.
- Run the focused test first, then the complete suite and compile check.
- Passing an automated test is not desktop, browser or visual acceptance.
- Record exact commands and actual results.

## Workflow

1. Check the current branch, open pull requests and recent commits before starting.
2. Create a focused branch from `main`.
3. Inspect the relevant archived JavaScript requirement and live Pygame implementation.
4. Make one reviewable behavior or level-sized change.
5. Add deterministic tests and update the relevant documentation in the same change.
6. Run compile checks, focused tests and the complete suite.
7. Run or explicitly mark desktop and Pygbag/browser acceptance as pending.
8. Commit with an imperative message and open a focused pull request.

Do not open duplicate work, force-push `main`, merge your own pull request, or edit generated files by hand.

## Pull-request checklist

- [ ] Campaign identity and stable IDs are correct.
- [ ] Source behavior/data were inspected rather than guessed.
- [ ] No source asset was unintentionally redrawn or omitted.
- [ ] New behavior has deterministic tests, including blocked paths and invalid snapshots.
- [ ] Compile, focused tests and full suite were run with exact results.
- [ ] Desktop and browser acceptance are verified or explicitly pending.
- [ ] README, parity docs and this guide reflect actual implementation.
- [ ] Intentional simplifications or Pygame-only behavior are documented.
- [ ] Level completion, world completion and bonus unlocks are not conflated.

## Handoff report

At the end of a task, use `docs/project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md` and include:

- Implemented behavior and explicitly unimplemented requirements.
- Files changed and public API changes.
- Exact validation commands and actual results.
- Desktop, Pygbag/browser and visual acceptance not performed.
- Save/restore and co-op implications.
- Known bugs, tuning limits and playtesting needs.
- Documentation updated.

## Acceptance boundaries

Automated tests, desktop visual/play acceptance and Pygbag/browser runtime acceptance are separate gates. Do not mark browser-only or manual gameplay items complete until observed in the relevant build. Release documentation must list known limitations and unverified checks plainly.
