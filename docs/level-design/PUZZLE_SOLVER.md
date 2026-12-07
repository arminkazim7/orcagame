# Authored Puzzle State Solver

**Feature:** F-07 — Tide Trials  
**Slice:** 1 — bounded solver for existing authored puzzles  
**Runtime:** Test/development tool only; it is not called by the game loop.

## Purpose

src/worlds/PuzzleSolver.js searches for a sequence of device actions that completes a data-authored puzzle. Each candidate plan is advanced through the real PuzzleSystem update loop. The shared LightBeamSystem is also updated so mirror orientation and receiver state are part of the proof rather than being treated as decorative output.

The first slice is deliberately a state-level mechanism solver. It allows the simulated player to move directly to a selected mechanism. Push actions still advance the runtime's pushable-object, current, magnetic, water, pressure-plate and light-receiver updates, but the solver does not prove that a human player can swim safely from one mechanism to the next.

## Usage

\`\`\`js
import { solvePuzzle, replayPuzzleSolution } from '../../src/worlds/PuzzleSolver.js';
import { createLevel } from '../../src/worlds/levels.js';

const level = createLevel(1);
const result = solvePuzzle(level.puzzle, {
  collisionRects: level.platforms,
  maxStates: 50000,
  maxDepth: 64
});

if (!result.solved) {
  console.error(result.reason, result.missingRequired);
} else {
  const replay = replayPuzzleSolution(level.puzzle, result.actions, {
    collisionRects: level.platforms
  });
  if (!replay.solved) throw new Error('Solver plan did not replay');
  console.log(result.length, result.actions);
}
\`\`\`

solvePuzzle(config, options) returns:

- solved and verified: the final PuzzleSystem state reached its authored required state.
- actions and length: a replayable abstract action plan and its action count.
- expanded, visited and deepest: bounded-search diagnostics.
- reason: no-solution, depth-limit or search-limit when no plan is returned.

replayPuzzleSolution(config, actions, options) replays a returned plan in a fresh runtime instance and reports whether the puzzle completed.

## Simulated action model

| Action | Runtime operation |
|---|---|
| interact | Releases prior controls, positions the test actor at the device and presses Interact. Hidden devices are sonar-scanned first. |
| push | Applies bounded player contact against a pushable device until its authored stop state is reached or the push-frame limit is exhausted. |
| seedshot | Simulates a projectile hit against an authored shootable device. |
| call | Emits the authored whistle, low-pulse or contact call at the listener/school. |
| stand | Positions the test actor on an accepting pressure plate for its authored hold duration. |
| wait | Advances the deterministic runtime in bounded sub-steps for phase, creature or temporary-device progression. |

Device prerequisites, sequence order, momentary/latching plate occupancy, magnetic/pressure/current updates and external light receivers are evaluated by the existing runtime. When one linked object must visit several required cradles in sequence, a plate authored with `latch: true` records each visit and the solver plans the intermediate stop states. The solver does not maintain a second copy of the puzzle rules.

## Search bounds and determinism

Defaults are:

| Limit | Default |
|---|---:|
| Expanded states | 50,000 |
| Abstract action depth | 64 |
| Frames per push action | 120 |
| One wait action | 8,000 ms |

The search is bounded. A search-limit or depth-limit result is not proof that a puzzle is unsolvable. Run the same authored configuration with the same limits to get deterministic state transitions and action ordering.

The action count is not elapsed gameplay time: a push or stand action can advance multiple simulation frames, and travel between controls is abstracted.

## What this proof does not cover

This slice is not a full playability or daily-puzzle fairness proof:

- Player travel between mechanisms is abstracted; swimming routes, collision with level geometry, hazards and softlocks are not path-searched.
- Pressure-plate enemy occupancy is not simulated; the test actor is a single player. Solo fallback devices are included when authored.
- Browser presentation, player feedback, audio, accessibility and co-op acceptance are not tested by this solver.
- The solver does not generate Tide Trials, select templates, seed a daily challenge, rank difficulty or publish share codes.
- A runtime-simulated solution does not replace manual browser acceptance.

The 29 authored puzzle definitions (21 campaign, seven Echo Trials and The Convergence) are included in the F-07 solver test file. The Node test suite is the gate for those catalogue checks; consult the GitHub Actions run for the exact commit before treating the test as passed.

## Daily Tide Trials generation

The generated daily feature is implemented in src/worlds/TideTrials.js; see docs/level-design/TIDE_TRIALS_API.md for its public API. The main menu and pause menu expose three tiers, a compact playable arena and share-code entry. UTC date hashing is timezone-independent; each tier derives a deterministic stream from the shared date seed. The current templates use prerequisite switches, ordered resonators, pushable objects and persistent pressure plates across seven realm themes. Each candidate passes generated-layout validation and the real bounded solver before the UI offers it. Tier solution lengths are constrained to 2–5, 3–7 and 3–9 actions respectively. Share codes encode the format version, seed and tier and reconstruct the challenge offline.

The current layout validator uses a fixed safe arena and rejects out-of-bounds devices, unintended device overlaps, device/platform or device/hazard intersections, unsafe spawn/exit positions and unsupported endpoints. The generator currently authors no hazards; the hazard rule is retained so future templates cannot silently introduce unsafe geometry.

**Implementation status:** Runtime and regression coverage are present. Automated tests, syntax checks, build, GitHub Actions and browser/co-op acceptance remain pending. A solver proof is still a mechanism-state proof; the player must be able to reach and complete each challenge in the browser before F-07 can be marked Done.

No server is required by the F-07 design.
