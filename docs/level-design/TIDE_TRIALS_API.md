# Tide Trials API

**Feature:** F-07 — Tide Trials  
**Module:** src/worlds/TideTrials.js  
**Runtime:** Offline, deterministic generation. No server or network request is used.

## Generate today's challenges

~~~js
import { generateDailyTideTrials } from '../../src/worlds/TideTrials.js';

const trials = generateDailyTideTrials();
// trials.easy, trials.medium, trials.hard
~~~

The date is interpreted in UTC. Pass an explicit YYYY-MM-DD string for deterministic tests, replay tools or a date preview:

~~~js
const trials = generateDailyTideTrials('2026-12-07');
~~~

## Generate one tier or reproduce a share code

~~~js
import {
  generateTideTrial,
  generateTideTrialFromShareCode
} from '../../src/worlds/TideTrials.js';

const hard = generateTideTrial({ date: '2026-12-07', tier: 'hard' });
const sameChallenge = generateTideTrialFromShareCode(hard.shareCode);
~~~

A share code contains the format version, unsigned seed and tier (for example TT1-SEED-H). It is self-contained and works offline. A future format can use a new version prefix without changing the meaning of existing codes. The composed game runtime exposes startTideTrial(trial) to launch a generated result in the standalone arena without changing campaign progression or portable campaign saves.

## Returned challenge

Each result contains:
- seed, date, tier, realm, templateId and variant.
- puzzle: a normal data-authored PuzzleSystem configuration.
- layout: bounded platform, hazard, start and exit geometry.
- solution.actions and solution.length: a plan found by solvePuzzle through the real runtime; verified and replayed are true only after a fresh PuzzleSystem instance independently completes it.
- shareCode: the seed+tier reproduction code.

## Validation and fairness bounds

validateTideTrialLayout(config, layout) checks the generated playfield before solving: fixed dimensions, unique device IDs, device bounds, device/platform and device/hazard intersections, unintended device overlaps, safe start/exit positions, meaningful separation and nearby supporting platforms.

Every generated candidate must also be solved by solvePuzzle within bounded search limits and satisfy its tier's solution-length interval:
- Easy: 2–5 actions.
- Medium: 3–7 actions.
- Hard: 3–9 actions.

A generator error is explicit; it never silently publishes an unvalidated or unproven candidate. The templates are small authored compositions of existing toggle, activate, sequence, pushable-object and latching-plate primitives.

## Determinism

The UTC date is hashed into a stable unsigned 32-bit seed. Each tier derives its own deterministic stream from that shared daily seed. The generator does not read local time for challenge identity, use Math.random, persist state, or fetch remote data. Supplying the same seed and tier recreates the same realm, template variant, puzzle, layout and solver plan.


## Pygame parity

The Pygame port mirrors the same tier templates, realm selection and variant stream, 960×840 safe arena, floor/start/exit geometry, device prerequisites, ordered resonator sequence, pushable Echo Core and latching cradle objectives. The Python generator validates the authored template and arena before solving.

The Pygame solver performs a bounded breadth-first search over the supported Tide Trial action model. Its returned actions are replayed in a fresh TideTrialPuzzle instance; a challenge is not returned unless both the search and independent runtime replay complete. The same 2–5 / 3–7 / 3–9 action bounds are enforced for easy, medium and hard.

Pygame keeps devices and share_code aliases for its renderer/save/UI call sites while also returning puzzle, layout, template_id, solution, and the JavaScript-style shareCode field. Seed, realm, variant and share-code generation use the same unsigned 32-bit hash/xorshift stream as the browser implementation.
