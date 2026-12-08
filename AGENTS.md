# Working instructions for coding agents

Orca Adventure is a browser underwater platform game: HTML5 Canvas, plain JavaScript ES modules, no runtime dependencies, Node's built-in test runner. These instructions apply to any agent (or person) changing this repository. Read this file first, then the docs for the area you touch.

## 1. Source of truth (highest first)

1. The code and the latest CI run on `main`.
2. `project/architecture/INTEGRATION_STATUS.md` and `project/architecture/INTERFACES.md` for module contracts.
3. `docs/` (API docs, `docs/level-design/` for puzzle and level design, `docs/BOSS_SPRITES.md`, `docs/ENEMY_SPRITES.md`).
4. `project/ACCEPTANCE_CHECKLIST.md` for what "done" means for release.
5. `project/UNIVERSAL_AGENT_RULES.md` (written for the original multi-agent build; "work only on assigned files" and "lead architect" apply whenever a task names an owner).

`project/agents/` contains specialist role briefs and level-design instructions. They define responsibilities and constraints; they are not evidence that requested features have been implemented. The `src/AGENT_*_HANDOFF.md` files are historical planning material, not current status.

If documents disagree with the code, the code wins; then fix the document in the same change.

## 2. Commands

Run everything from `src/`. Node 20+.

| Command | What it does |
|---|---|
| `npm test` | Runs every `*.test.js` / `*.test.mjs` under `tests/` with `node --test` (no install needed) |
| `npm run check` | Syntax-checks every `.js`/`.mjs` in `src/` and `tests/` |
| `npm install --no-audit --no-fund` then `npm run build` | Bundles the standalone game to `dist/orca-adventure.html` (needs `esbuild`) |

Play locally from the repo root: `python3 -m http.server 8000`, then open `/index.html`. The game uses ES modules, so it must be served over HTTP.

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
8. **Ask before changing public APIs** documented in `docs/*_API.md` or `project/architecture/INTERFACES.md`, and update those documents in the same change.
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
docs/                  API docs and level-design docs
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
5. Keep `docs/SAVE_API.md` (and the owning module's API doc) in step.

## 6. New or changed mechanics

The canonical roadmap is `docs/level-design/MECHANIC_BACKLOG.md`.

- A mechanic is "done" only when code, tests, save/restore and visible/audio feedback exist. A level brief mentioning it is not enough.
- When a mechanic ships, update `docs/level-design/PUZZLE_RUNTIME.md`, the level brief and the backlog together.
- Teach every mandatory mechanic in a safe space before combining it with hazards or boss combat.
- Every puzzle must be solvable solo. Co-op may add convenience, never a hard requirement.
- Prefer small, generic, data-authored primitives with strict definition validation (throw `TypeError`/`RangeError` with the offending ID in the message).
- Keep numbers bounded: speeds, counts, array lengths, timer ranges. Fuzz or simulate for at least a minute of play where practical.

## 7. Art, sprites and levels

- Characters and bosses are drawn from sprite sheets on fixed templates (`src/assets/templates/`, `src/assets/README.md`, `docs/BOSS_SPRITES.md`, `docs/ENEMY_SPRITES.md`). Keep the grid, facing and anchor rules; keep the procedural fallback working when a sheet is missing.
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

Use `project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md`. At minimum include:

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
