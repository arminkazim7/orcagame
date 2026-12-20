# Working instructions for coding agents

> **Archived (JavaScript era).** Paths such as `src/...` refer to tag `javascript-final`. The Python/Pygame port is the current implementation; see the repository `AGENTS.md`. Only the repository-wide rules were carried into `AGENTS.md`.


Orca Adventure is a browser underwater platform game: HTML5 Canvas, plain JavaScript ES modules, no runtime dependencies, Node's built-in test runner. These instructions apply to any agent (or person) changing this repository. Read this file first, then the docs for the area you touch.

## 1. Source of truth (highest first)

1. The code and the latest CI run on `main`.
2. `docs/project/architecture/INTEGRATION_STATUS.md` and `docs/project/architecture/INTERFACES.md` for module contracts.
3. `docs/` (`docs/level-design/` for puzzle and level design, `docs/js-reference/assets/AGENTS.md`).
4. `docs/project/ACCEPTANCE_CHECKLIST.md` for what "done" means for release.

The Python/Pygame port has its own agent files: `AGENTS.md` (module map and parity gaps against the JS modules); further agent files are listed there and live under `orca_game/`.

Per-module requirements, invariants and guarding tests live in one place: `docs/js-reference/AGENTS.md` and `src/<module>/AGENTS.md` (checklist: `docs/AGENTS_COVERAGE_CHECKLIST.md`). Each module file ends with its API reference (methods, events, schemas), so there is exactly one file per module. `docs/level-design/DESIGN_PRINCIPLES.md` is the design authority for levels. `docs/project/architecture/handoffs/` holds resumable task handoffs (use the template).

If documents disagree with the code, the code wins; then fix the document in the same change.

## 2. Commands

Run everything from `src/`. Node 20+.

| Command | What it does |
|---|---|
| `npm test` | Runs every `*.test.js` / `*.test.mjs` under `tests/` with `node --test` (no install needed) |
| `npm run check` | Syntax-checks every `.js`/`.mjs` in `src/` and `tests/` |
| `npm install --no-audit --no-fund` then `npm run build` | Bundles the standalone game to `dist/orca-adventure.html` (needs `esbuild`) |

Play locally from the repo root: `python3 -m http.server 8000`, then open `/index.html`. The game uses ES modules, so it must be served over HTTP.

Every test run writes a report for agents: JUnit XML plus a failure-first `REPORT.md` and `report.json` in `test-reports/js/` (`npm test`) or `test-reports/` (`python -m pytest`). Feed `REPORT.md` to an agent instead of the raw console log. The directories are gitignored and CI uploads them as artifacts; `tools/test_report.py` builds the summary from any JUnit XML.

To run one test file: `node --experimental-default-type=module --test tests/worlds/PuzzleSystem.test.mjs` (from the repo root).

CI (`.github/workflows/node-tests.yml`) runs test, check, install and build on every push and pull request to `main`. A change is not finished until all four pass.

## 3. Non-negotiable rules

1. **Never claim something passed unless you ran it.** Report exact commands and results. If you could not run something (no network, no browser), say so plainly and list what is unverified.
2. **No silent omissions.** If you cannot do part of a request, say which part and why.
3. **Original assets only.** All art, audio and text must be original; no copyrighted material.
4. **No runtime network.** The standalone HTML must work offline. No CDN scripts, fonts or remote images.
5. **Complete files, not fragments.** Do not leave TODO stubs or pseudocode in committed code.
6. **Use the event bus** (`src/event-bus.js`) for cross-module communication. Do not reach into another module's private state.
7. **Do not create competing versions of shared systems.** Extend `PuzzleSystem`, `LightBeamSystem`, `EncounterSystem`, `SaveManager` etc. rather than adding a parallel one.
8. **Ask before changing public APIs** documented in a module's `AGENTS.md` API reference or `docs/project/architecture/INTERFACES.md`, and update those documents in the same change.
9. **Browser-only acceptance stays unchecked** in the acceptance checklist until someone has played it in a real browser. Passing tests is not visual or gameplay acceptance.

## 3a. Pitfalls this codebase has already hit

- Node has no `Image`/`document`. Sprite loaders must return `false` (and the caller must fall back to procedural drawing) instead of throwing.
- Tests call `renderEnemies` and level renderers with a recording `Proxy` canvas. Render code must only use standard 2D context calls and must not crash on a missing method.
- Hard-mode boss health is exactly double Easy for every boss (a test asserts it).
- Campaign level layouts are guarded by `tests/worlds/levels.test.mjs`: platform and spawn counts, minimum clearance between enemy spawns and puzzle devices, jump reachability, distinct layouts per level, and badge placement. Read it before editing `level-data.js`.
- Puzzle device IDs are saved. Renaming or removing a device invalidates mid-puzzle saves, so migrate, keep the ID, or call the break out in the PR.
- `src/build.mjs` does not inline separate image assets by default; sprite sheets are fetched by URL at runtime. Check `build.mjs` before assuming a standalone file contains sheets.

## 4. Code map

```
src/
  main.js              wires the game together, owns the loop, input mapping
  game-config.js       playable characters, colours, physics and world constants
  game-state.js        shared game state
  event-bus.js         the cross-module message bus
  engine/ input/ audio/ progression/   simulation loop, input, sound, lives/score/badges
  player/              Orca.js (player entity), OrcaPhysics.js, OrcaAnimation.js,
                       CharacterSprites.js + characterManifests.js (sprite sheets)
  enemies/             index.js (EncounterSystem: spawning, updates, rendering, save),
                       bosses.js (definitions + patterns), entities.js, BossSprites.js
  worlds/              levels.js, level-data.js (authored layouts), puzzle-data.js (puzzles),
                       PuzzleSystem.js, LightBeamSystem.js, WorldSystem.js, LevelRenderer.js,
                       level-introductions.js, CombatResolver.js
  save/SaveManager.js  portable save, validation, rollback
  ui/UIManager.js      menus, HUD, profile, atlas
  assets/              characters/, bosses/, templates/ (sprite sheets and templates)
tests/                 mirrors src/ (player, enemies, worlds, save, ...)
docs/                  gameplay notes and level-design docs
```

Rules of thumb:
- Puzzles and levels are **data-driven**. Put behaviour in a generic primitive in `PuzzleSystem` / `LightBeamSystem` and author levels in `puzzle-data.js`. Do not add level-number checks to `WorldSystem`.
- Each of the 21 campaign levels is an individually authored 4,800 px layout. Bonus stages derive from campaign layouts in `levels.js`.
- Enemy and boss behaviour lives in `enemies/`; echo-boss rules, if present, are in `enemies/bonusBosses.js`.

## 5. Adding or changing runtime state

Anything that must survive save/load or a respawn needs all of the following in the same change:

1. **Serialize** it (the owning system's `serialize` / the `SaveManager` allow-list).
2. **Validate** it on load: type, finite numbers, bounded sizes, known IDs. Reject bad data with no partial mutation.
3. **Restore** it, and default safely when old saves lack it.
4. **Test** the round trip, an invalid snapshot, and an old snapshot without the new field.
5. Keep the API reference in `docs/js-reference/save/AGENTS.md` (and the owning module's `AGENTS.md`) in step.

## 6. New or changed mechanics

The canonical roadmap is `docs/level-design/MECHANIC_BACKLOG.md`.

- A mechanic is "done" only when code, tests, save/restore and visible/audio feedback exist. A level brief mentioning it is not enough.
- When a mechanic ships, update `docs/level-design/PUZZLE_RUNTIME.md`, the level brief and the backlog together.
- Teach every mandatory mechanic in a safe space before combining it with hazards or boss combat.
- Every puzzle must be solvable solo. Co-op may add convenience, never a hard requirement.
- Prefer small, generic, data-authored primitives with strict definition validation (throw `TypeError`/`RangeError` with the offending ID in the message).
- Keep numbers bounded: speeds, counts, array lengths, timer ranges. Fuzz or simulate for at least a minute of play where practical.

## 7. Art, sprites and levels

- Characters and bosses are drawn from sprite sheets on fixed templates (`src/assets/templates/`, `docs/js-reference/assets/AGENTS.md`). Keep the grid, facing and anchor rules; keep the procedural fallback working when a sheet is missing.
- Sheets generated by scripts (`generate-sheets.mjs`, `generate-sheet.mjs`) must stay reproducible: change the script and regenerate, do not hand-edit the SVG.
- Changing a level layout means re-running the level tests and re-checking checkpoint reachability, spawn clearance from puzzle devices, and badge placement.

## 8. Tests

- Framework: `node:test` with `node:assert/strict`. File names end in `.test.mjs` (or `.test.js`) and live under `tests/<area>/`.
- Tests must be deterministic: inject a seeded `rng`, avoid wall-clock time, no network, no real browser.
- Write a test for every new behaviour, every new validation error, and every bug you fix (the test should fail before the fix).
- Prefer driving the public API (`PuzzleSystem.update`, `EncounterSystem.updateBoss`, `SaveManager.applySave`) over poking private fields.
- Run the focused test first, then the full `npm test`, then `npm run check`, then `npm run build`.

## 9. Workflow

1. **Before starting:** check open pull requests and recent commits for the same work. Do not open a competing duplicate; extend or coordinate with the existing branch.
2. **Branch** from `main`: `feature/<topic>`, `fix/<topic>`, `docs/<topic>`. One topic per branch.
3. **Commit** in small, reviewable steps with imperative messages ("Validate magnetic polarity and stop radius").
4. **Pull request:** describe what changed and why, the exact commands you ran with their results, known limitations, and which acceptance-checklist items or backlog entries the change touches. Link related issues.
5. **Do not** force-push `main`, merge your own pull request, rewrite history others rely on, or edit generated files by hand.
6. **Keep diffs focused.** Unrelated cleanups go in a separate pull request.
7. When a request is ambiguous, state your assumption in the PR (or ask) instead of guessing silently.

## 10. Handoff report (end of every task)

Use `docs/project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md`. At minimum include:

- What was implemented, and which requirements were **not** implemented
- Files changed and any public API changes
- Commands run with real results, plus anything you could not run
- Save/restore and co-op implications
- Known bugs, limits and tuning that needs playtesting
- Docs updated

## 11. Definition of done

- [ ] Behaviour implemented, data-driven where possible, no level-number special cases
- [ ] New runtime state is serialized, validated, restored and tested (including old saves)
- [ ] Tests added and passing: `npm test`
- [ ] `npm run check` and `npm run build` pass
- [ ] Render code is safe under the recording-canvas tests and without `Image`
- [ ] Docs and backlog updated in the same change
- [ ] Mechanic is taught safely and solvable solo
- [ ] PR lists exact results; browser-only items are explicitly left unchecked


## 12. Python/Pygame port agent workflow

When a task concerns the Python port, read `AGENTS.md` before editing. That file is the detailed implementation contract for the Pygame CE/Pygbag port; this section defines the required incremental agent workflow.

### 12.1 Work in small, verifiable steps

Do not attempt a broad port in one change. Work through the following sequence, completing and reporting each step before starting the next:

1. **Establish the baseline.** Inspect the Python entry point, game loop, campaign catalogue, player, physics, puzzles, enemies, guardians, renderer, assets and tests. Run the existing compile and test commands. Record implemented, partial and missing behavior; do not infer test success.
2. **Reconcile campaign identity.** Compare `src/game-config.js`, `docs/js-reference/worlds/AGENTS.md` (authored campaign), authored level data and the player-facing campaign guide. The canonical structure is seven regular worlds (21 levels) plus **World 8 — Bonus stages** (seven Echo encounters and The Convergence finale). Keep the seven regular-world records separate from the World 8 bonus grouping; do not invent an eighth regular realm, level range or regular guardian.
3. **Map the architecture.** Trace the JavaScript source behavior and map each responsibility to the existing Python modules. Extend shared systems instead of creating competing implementations. Keep level data, shared mechanics and mutable runtime state separate.
4. **Select the next confirmed level.** Work in campaign level-number order only after its source record, stable ID and owning world are known. The current guide baseline is Python levels 1–7; verify the live repository before relying on that snapshot.
5. **Write a behavior inventory before coding.** Record layout dimensions and world-space coordinates, platforms, collision types, hazards, enemy and guardian spawns, pickups, checkpoints, exits, puzzle IDs/dependencies, timers, environmental effects, hints, failure/recovery behavior and completion conditions.
6. **Port authored data faithfully.** Preserve stable source IDs and authored values. Do not copy a neighboring level and merely rename it. Explain any unavoidable coordinate or representation conversion.
7. **Implement layout and collision first.** Add geometry, boundaries, spawn points and collision regions. Test reachability and traversal before adding the level's puzzle or encounter complexity.
8. **Implement level gameplay.** Add puzzle prerequisites and interactions, hazards, enemies, pickups, checkpoints and exit gating. Keep immutable catalogue data separate from per-run mutable state.
9. **Implement special encounters.** Where applicable, match guardian identity, health/scaling, attack timing, vulnerability windows, arena constraints, defeat behavior and exit gating.
10. **Integrate the level.** Register its data and runtime systems; confirm selection loads the intended level and owning world, with no silent fallback or stale state.
11. **Add focused tests.** Cover metadata, geometry, interactions and blocked paths, movement/collision, hazards, pickups, checkpoints/recovery, enemies/guardians, exit conditions and level switching. Tests must be deterministic.
12. **Run validation.** Run the focused tests first, then the complete Python test suite and compile check. Launch desktop and build/run Pygbag when the environment permits. Record every command and its actual result; explicitly mark unrun acceptance gates as pending.
13. **Update documentation.** Keep `README.md`, and the migration checklist in `AGENTS.md` aligned with actual implementation. Do not call a level playable merely because its data or assets exist.
14. **Repeat for the next level.** Continue in campaign order, one independently reviewable level-sized change at a time.
15. **Complete shared systems.** Audit and implement remaining player physics, enemy and guardian behaviors, environmental systems and puzzle primitives. Document any temporary simplification and never claim source parity for it.
16. **Complete campaign progression.** Implement progression and atlas navigation against the canonical structure: seven regular-world records plus the separately unlocked World 8 — Bonus stages grouping. Keep regular level completion, regular-world completion and bonus unlock rules distinct. Keep level completion distinct from world completion.
17. **Complete additional content and platform features.** Port Echo content and the Convergence finale according to their authored identities; then complete save/load, menus, audio and co-op as required by the product scope.
18. **Release acceptance.** Verify automated tests, desktop visual/play acceptance, and browser/Pygbag build/runtime acceptance as separate gates. Update documentation and prepare a focused PR with known limitations and exact validation results.

### 12.2 Required status reporting

For each step, report:
- **Status:** Not started, In progress, Needs review, or Complete.
- **Scope:** the specific behavior or files being handled.
- **Changes:** what was actually implemented.
- **Validation:** exact commands run and their results.
- **Remaining work:** known gaps, assumptions, and acceptance checks not performed.

A step is **Complete** only when its stated acceptance check is satisfied. Writing code or adding a data record alone is not completion. Do not silently skip a step; explain blockers and ask for canonical design input when required.

### 12.3 Incremental branch and review discipline

- Check the current repository state, open PRs and recent commits before creating a branch or PR. Extend an existing relevant branch/PR when appropriate; do not create duplicates.
- Keep each change focused and reviewable. Prefer one level or one shared mechanic per change, with tests and documentation.
- Do not bundle campaign-catalogue guesses, unrelated refactors or multiple unverified levels into one change.
- PR descriptions must state what changed, what did not change, exact test/build outcomes, known simplifications and pending desktop/browser checks.
- Never claim desktop or browser acceptance from automated tests alone.
