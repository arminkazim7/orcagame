# AGENTS.md — Python/Pygame port

## Scope

The whole repository is the Pygame Community Edition/Pygbag port. The original JavaScript implementation was removed from `main`; the final JavaScript state is preserved at tag `javascript-final` (`1306e2fe8e`). For direct behavioral comparison, inspect that tag rather than maintaining a second documentation tree.

When the port and archived JavaScript source disagree, follow the JavaScript behavior unless the difference is intentionally documented as a deliberate implementation choice.

## Repository status and source of truth

- `main` is the current Pygame implementation.
- `docs/PARITY_AND_ACCEPTANCE.md` records behavioral parity audits and the source-vs-Pygame comparison boundary.
- `docs/level-design/` contains campaign identity, puzzle and level-design contracts.
- The archived JavaScript source at tag `javascript-final` remains available for direct source comparison.
- Approved requirement documents are the source of truth. Existing code and tests are evidence of the current baseline, not authorization for undocumented behavior. If code, tests, and requirements disagree, stop and reconcile the contract against the archived source/design decision; update requirements, tests and implementation together. Do not silently promote current code into the specification.

## Repository governance requirement — OG-DOC-005

- This root guide is the normative repository-wide contributor contract: define source-of-truth boundaries, architecture and campaign identity, safety and implementation constraints, asset rules, test/acceptance boundaries, branch/PR workflow and handoff evidence. Keep subsystem-specific feature contracts in their nearest owning package documents; do not duplicate them here. Update this guide when repository-wide policy changes and keep the module index aligned.

## Root entry-point requirement — OG-DOC-001

- `main.py` is the single desktop/browser bootstrap. It selects the game or editor only from explicit supported desktop arguments or the documented browser query parameter; ordinary browser launch and desktop launch default to the game. Browser detection and query parsing must be deterministic, and no incidental argument or URL may launch the editor. Keep the SDL lifecycle in the bootstrap and delegate application behavior to `orca_game/app.py`. Preserve the existing CLI/browser contract and cover both routes plus default isolation in editor browser/acceptance tests.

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
- Document intentional implementation choices or deliberate simplifications. Do not describe a simplification as source parity.

### Runtime state and saves

Anything that survives save/load or respawn must:

1. Be serialized in the owning system or resume DTO.
2. Validate types, finite values, bounds and known IDs.
3. Restore safely and default safely for older snapshots.
4. Have round-trip and invalid-snapshot tests.
5. Preserve existing snapshots unchanged when import or validation fails.

Level 2 predator/prey resume data must be validated against a fresh instance of the authored runtime (including roster identity, species, hunt ownership, relationship IDs, hunt-state keys and event ledger) before any live game fields are mutated. A top-level JSON shape check is not sufficient.

JavaScript live-save import is a strict supported subset. Unknown IDs, invalid ranges, unsupported co-op state and ambiguous legacy hostile-projectile ownership must return a clear profile/progression fallback rather than corrupting existing stores.

## Assets and rendering

- Use original source artwork from `assets/` or copied from the archived source where licensed for this repository.
- Keep frame dimensions, columns, rows, state-to-row mappings and facing rules consistent with the manifests and the actual per-asset atlas layout; do not assume every PNG shares the same grid.
- For boss PNG discovery, prefer canonical `sheet.png`; accept a descriptive PNG only when it is the sole PNG candidate; reject multiple noncanonical candidates with an actionable error; use `sheet.svg` only when no PNG candidate exists. If multiple PNGs are present, asset authors must name the intended atlas `sheet.png`.
- Preserve source-frame aspect ratio in previews and drawing; fit frames within their size bounds and centre them without stretching.
- Package assets relative to the package/Pygbag paths.
- Cache rasterized frames; do not parse SVG files every frame.
- Missing or ambiguous required artwork must be visible in logs/tests or an explicit asset error, not silently replaced with an unrelated placeholder or selected arbitrarily.
- Tests must cover manifest metadata, per-atlas slicing, aspect ratio and visible drawing for campaign and Echo guardians. Successfully opening a file is not enough to prove correct rendering.
- Boss PNG generation tools and CI workflows must use per-variant atlas authority/grid metadata. Never rasterize a legacy 4×6 SVG over a separately authored 6×6 PNG; verify dimensions, alpha and frame layout against `boss_sprites.py` before writing or committing generated atlases. The Coral Warden installer is a legacy 4×6-only tool and must not be used for alternate guardians.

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
- [ ] Intentional simplifications or implementation choices are documented.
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


## Recent merged contracts to preserve

- Live-save imports must validate Echo phase cursors and hostile projectile owner IDs before mutating runtime state. Never guess ambiguous legacy projectile ownership. Validate Level 2 predator/prey checkpoints against a fresh authored runtime; do not synthesize an ecosystem for campaign saves that have no authored profile.
- Custom puzzle device comparisons are type-strict as well as value-strict: `True` is not integer `1`. Pressure emitter timers and queued bursts are per-emitter, deterministic, and cancelled when their controlling device becomes inactive.
- Tide Trials are a separate mode, not a campaign level with a reused number. Do not construct campaign-only systems from realm-number checks; use exact puzzle types or explicit capabilities. Unknown puzzle update contracts should fail clearly.
- Preserve simulation call order when extracting `Game` phases. Validate environment-transition candidates fully before committing mutations.
- Co-op behavior must account for both divers: release both input states and touch/mouse holds on menu transitions, prevent menu key leakage, preserve partner interaction edges, and route shared sonar/audio/HUD feedback to both players.
- Boss Mode progression is separate from campaign progression. Validate defeated IDs against the registered standard/alternate/Convergence roster; never turn a standalone boss victory into a campaign clear, badge or resume snapshot.
- The canonical campaign catalogue is the source for regular world/level identity. Level 6's expanded arena is an explicit Pygame divergence, not a reason to alter the archived base catalogue.
- Keep authored Level 13 breathing holes and use the shared `BreathSystem`; do not introduce a second puzzle-owned air state.
- Editor/browser contracts include single-click tide-pool placement, unique IDs, unsnapped drag deltas, complete keyboard traversal and a cooperative async browser editor loop.
- Treat automated tests, Pygbag packaging, real browser interaction, desktop play, visual parity, accessibility and performance profiling as separate acceptance gates. Record only checks actually run on the exact candidate commit.


## Requirement placement rule

Maintain requirements in the closest owning document: the root bootstrap (`main.py`) in this file; core runtime in `orca_game/REQUIREMENTS.md`; persistence in `orca_game/PERSISTENCE_REQUIREMENTS.md`; editor in `orca_game/editor/AGENTS.md`; bonus runtime in `orca_game/bonus/AGENTS.md`; test fixtures and test modules (including root `conftest.py`) in `tests/REQUIREMENTS.md`; maintenance tools (including root-level review scripts) in `tools/REQUIREMENTS.md`; assets in `assets/REQUIREMENTS.md`; CI workflows in `.github/REQUIREMENTS.md`; and repository documentation, examples, reports and configuration in `docs/REQUIREMENTS.md`. The central audit remains an index. When a file is moved, renamed or added, update its local package map and the central index together.


## Requirements-first source generation — mandatory

The purpose of this repository's agent documents is to let an agent derive correct source code from an explicit contract, not to reverse-engineer intent from existing code. Follow [the requirements-first development contract](docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md) for every source, test, asset, tool and workflow change.

**No feature without an approved requirement.** Every shipped behavior, mechanic, UI/control flow, stable API, state field, configuration value, authored record, asset/render/audio behavior, persistence effect and external side effect must map to a stable requirement ID in its owning document. A per-file inventory row only identifies ownership; it does not authorize an unlisted feature.

### Required agent behavior

1. Read the root and nearest package `AGENTS.md` before generating or modifying code.
2. Identify the approved requirement IDs before implementation. The owning requirements document is normative; the source review ledger and file audit are indexes only.
3. When a behavior has no precise requirement, add the requirement and observable acceptance criteria to the owning document first. Do not invent behavior or use a proposal/backlog item as authorization.
4. Add tests from those acceptance criteria. Tests must identify the requirement IDs they verify.
5. Keep implementation strictly within the approved contract. Internal helpers are allowed, but a new observable behavior, side effect, default, fallback, control, configuration option, schema field or state transition needs a requirement.
6. In the PR, map every behavior-changing source diff to requirement IDs and tests, and every changed requirement to its source implementation and tests. Unmapped behavior is a blocker: document it as an approved requirement or remove it.
7. Mark requirement verification separately from source review and manual acceptance. Never infer test success from a test definition, CI configuration, or old report.

### Ownership map for coding agents

- Core runtime: `orca_game/AGENTS.md` and `orca_game/REQUIREMENTS.md`.
- Persistence and imports: `orca_game/PERSISTENCE_REQUIREMENTS.md`.
- Editor: `orca_game/editor/AGENTS.md`.
- Echo and Convergence: `orca_game/bonus/AGENTS.md`.
- Tests: `tests/AGENTS.md` and `tests/REQUIREMENTS.md`.
- Tools: `tools/AGENTS.md` and `tools/REQUIREMENTS.md`.
- Assets: `assets/AGENTS.md` and `assets/REQUIREMENTS.md`.
- CI/deployment: `.github/AGENTS.md` and `.github/REQUIREMENTS.md`.
- Product, architecture and authored design docs: `docs/AGENTS.md`, `docs/REQUIREMENTS.md` and `docs/level-design/`.

A requirement ID must remain stable when its implementation moves. Update all affected local ownership maps and the central traceability index when files or responsibility move.


The Python PR workflow enforces this policy through `tools/validate_requirement_traceability.py`: changed production modules must carry an owning feature-level requirement ID in the header, and changed tests must carry feature-level requirement links plus a row in `tests/REQUIREMENTS.md`. This is a linkage gate; semantic completeness still requires review.
