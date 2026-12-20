# Campaign Terrain: Swim-Through Layout — Handoff

- Date: 2026-12-08
- Branch: `main`
- Status: Static authored jump-and-run ledges removed from all 21 campaign layouts. Local verification is still pending.

## User request

The raised platforms were part of the old jump-and-run design and are no longer useful. Keep the bottom terrain/floor layer and remove the old elevated platforms.

## Completed

1. Removed all 190 static `p(...)` jump-platform entries from `src/worlds/level-data.js`.
2. Kept each level's authored bottom-floor sections, including the gaps and world-specific floor geometry.
3. Updated `createLevel()` in `src/worlds/levels.js` to expose only solid bottom terrain in campaign runtime geometry.
4. Remapped enemy spawn-point platform indices to the nearest retained floor and clamped their X positions into supported floor sections.
5. Moved authored pickups, checkpoints and badges onto the retained floor sections so they are not left floating at former ledge heights.
6. Relocated enemy spawns to retained floors while maintaining at least 250 px clearance from non-receiver puzzle devices; moved pickups away from floor hazards.
7. Kept temporary puzzle-created platforms (for example, Seedshot's timed coral shelf) intact; these are puzzle mechanics, not obsolete traversal ledges.
8. Replaced the old jump-reachability tests with checks that campaign levels contain only bottom terrain and that pickups/enemy spawns remain supported. Updated the final-arena platform-count expectation.
9. Removed empty array slots left during static platform deletion.

## Files changed

- `src/worlds/level-data.js`
- `src/worlds/levels.js`
- `tests/worlds/levels.test.mjs`
- `tests/worlds/PuzzleLevels.test.mjs`

Latest implementation commits: `ec90791`, `3f22544`, `8f62d27`, `49d122e`, `861ad89`, `8971f26`, `e42b0d5`, `8886fb6`, `cccb9d3`, `e59e78a`, `73417a0`.

## Verification

- Static source review: confirmed there are no remaining authored `p(...)` platform calls or empty platform-array slots in `level-data.js`.
- Static geometry review: all 21 levels retain four bottom-floor sections; pickup positions were checked against hazards, and enemy spawn candidates were checked against puzzle-device clearance.
- Test files updated, but tests have **not** been executed in this environment.
- Do not claim the build or tests pass until run locally.

Run from the repository root:

```sh
cd src
node --experimental-default-type=module --test ../tests/worlds/levels.test.mjs ../tests/worlds/PuzzleLevels.test.mjs
npm test
npm run check
npm run build
```

## Next step

Run the focused tests first. Fix any failures caused by changed terrain geometry. Then open the game and inspect representative levels from each world, checking enemy positions, checkpoint/pickup height, boss arenas, and any puzzle that intentionally creates temporary platforms. Verify that the retained bottom-floor gaps still behave as designed.

## Important scope distinction

This change removes the static raised platforms authored for jump-and-run traversal. It does not remove:
- bottom floor sections or their gaps;
- temporary platforms created by puzzle mechanics;
- solid puzzle gates and other authored collision objects;
- decorations, hazards, puzzle devices, enemies or bosses.


## Follow-up: remove Docker and Fly.io deployment files

- Date: 2026-12-08
- Deleted root-level `Dockerfile` and `fly.toml` from `main` at the user's request.
- This removes the repository's Docker image build recipe and Fly.io app/deployment configuration. It does not remove application source code or the existing `deploy/nginx.conf` file.
- Verification: both file-deletion operations were accepted by GitHub. No application tests or build were run because this change only removes deployment configuration.


## Follow-up: move verification plan into project folder

- Date: 2026-12-08
- Moved `VERIFICATION_PLAN.md` from the repository root to `docs/project/VERIFICATION_PLAN.md`.
- Updated the plan's relative links to the feature and mechanic backlogs so they resolve from the new location.
- Updated the Bioluminescence design document to point to `docs/project/VERIFICATION_PLAN.md`.
- The original root-level file was deleted after the new copy and reference update were committed.
- Verification: the GitHub operations completed successfully; no application tests were run because this was a documentation-only relocation.


## Follow-up: remove obsolete scripts folder

- Date: 2026-12-08
- Deleted `scripts/apply-bonus-bosses.mjs`. It was a one-off, marker-based migration script for wiring the Echo-boss rules into the source, not a runtime or build script.
- Confirmed the migration's resulting implementation is already present in `src/enemies/bonusBosses.js`, `src/enemies/bosses.js` and `src/enemies/index.js`.
- Repository code search found no other references to the migration script; `src/package.json` defines the current test, check and build commands independently.
- The now-empty `scripts/` directory is removed from the repository automatically with its only tracked file.
- Verification: the script deletion and this handoff update were committed to `main`. No application tests or build were run because this was removal of an unused maintenance script.


## Follow-up: remove obsolete deploy folder

- Date: 2026-12-08
- Deleted `deploy/nginx.conf`, the only tracked file in `deploy/`.
- The file configured an Nginx container serving the built game and a simple health endpoint. The Dockerfile that consumed this configuration was already removed in the earlier deployment cleanup.
- Repository search found no remaining active references to `deploy/nginx.conf`; the only match was in the historical deleted Dockerfile.
- The now-empty `deploy/` directory is removed from the repository automatically.
- Verification: GitHub accepted the file deletion and this handoff update. No application tests or build were run because this was removal of an unused deployment configuration file.


## Follow-up: consolidate browser demos with the test suite

- Date: 2026-12-08
- Moved the standalone engine, player, progression, save/load and UI browser harnesses from `demo/` into `tests/manual/`, grouped by subsystem.
- Moved the reusable engine demo scene into `tests/manual/engine/DemoScene.js`; the automated engine demo test now imports that location.
- Moved the production game launcher from `demo/orca-adventure.html` to the repository-root `index.html`. Updated its browser-entry module path and changed the build script to use the root entry point.
- Updated the automated test import, syntax-check roots, README files, agent instructions, engine/progression documentation and verification plan to use the new paths.
- Added `tests/manual/README.md` as the index for the five interactive harnesses and moved the engine's automated regression test to `tests/engine/DemoScene.test.js`.
- Manual browser harnesses remain separate from automated Node tests, but are now grouped under the single `tests/` tree. `npm test` still discovers only `.test.js` and `.test.mjs` files.
- Verification status: files and references were reorganized; tests, syntax check, build and browser smoke tests have not yet been run.


## Follow-up: organise architecture handoffs and clarify project documentation

- Date: 2026-12-08
- Kept `docs/project/` and `docs/project/architecture/` as separate top-level areas because they serve different purposes: project scope, rules and acceptance live in `docs/project/`; technical contracts and integration status remain in `docs/project/architecture/`.
- Created `docs/project/architecture/handoffs/` and moved all seven handoff/template documents there. The architecture root now contains only its shared technical references and this current terrain handoff.
- Updated the root README repository guide, `AGENTS.md` template reference, `docs/project/PROJECT_STRUCTURE.txt`, and the acoustic-memory handoff's verification-plan path.
- Verification: checked the GitHub tree and confirmed the handoff folder contains the moved documents. Documentation-only change; application tests, syntax checks, build and browser acceptance were not run.


## Follow-up: move specialist agent briefs into project

- Date: 2026-12-08
- Moved all eleven specialist role and level-design briefs from the root `agents/` directory into `docs/project/agents/`, preserving filenames and file contents.
- Kept the root `AGENTS.md` in place as the repository-wide entry point for coding-agent instructions.
- Updated the README, root agent instructions, project structure map and architecture integration status to use the new location and explain the distinction.
- Verification: the GitHub tree was checked after the move; all eleven destination files are present and the old root `agents/` directory is absent. Documentation-only relocation; application tests and build were not run.


## Follow-up: consolidate project and architecture documentation

- Date: 2026-12-08
- Moved the complete architecture documentation tree from the repository root into `docs/project/architecture/`, preserving the existing files and handoff subdirectory.
- `docs/project/agents/` remains alongside it for specialist role briefs. The project directory now groups project rules, acceptance criteria, verification, agent briefs, technical contracts, integration status and handoffs.
- Kept root `AGENTS.md` as the repository-wide instruction entry point.
- Updated repository guidance, source documentation, specialist references and this handoff to use the consolidated paths.
- Verification: the GitHub tree was checked for the new paths and the old root architecture directory. Documentation-only relocation; application tests and build were not run.
