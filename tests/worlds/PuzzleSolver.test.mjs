import test from 'node:test';
import assert from 'node:assert/strict';
import {
  solvePuzzle, replayPuzzleSolution
} from '../../src/worlds/PuzzleSolver.js';
import {
  PUZZLE_LEVELS, BONUS_PUZZLE_LEVELS, FINAL_CONVERGENCE_PUZZLE
} from '../../src/worlds/puzzle-data.js';
import { createLevel, createBonusLevel, createFinalLevel } from '../../src/worlds/levels.js';

test('solver finds and replays a dependency-ordered device plan', () => {
  const config = {
    id: 'solver-linear-dependencies',
    devices: [
      { id: 'switch', type: 'toggle', x: 100, y: 100 },
      { id: 'mirror', type: 'rotate', x: 200, y: 100, target: 1,
        requiresDevices: [{ deviceId: 'switch', value: true }] },
      { id: 'seal', type: 'activate', x: 300, y: 100,
        requiresDevices: [{ deviceId: 'mirror', value: 1 }] }
    ],
    required: [
      { deviceId: 'switch', value: true },
      { deviceId: 'mirror', value: 1 },
      { deviceId: 'seal', value: true }
    ]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.equal(result.verified, true);
  assert.equal(result.length, 3);
  assert.deepEqual(result.actions.map(action => action.deviceId), ['switch', 'mirror', 'seal']);

  const replay = replayPuzzleSolution(config, result.actions);
  assert.equal(replay.solved, true);
});

test('solver uses runtime sequence rules instead of accepting out-of-order activations', () => {
  const config = {
    id: 'solver-sequence',
    sequence: ['rune-a', 'rune-b'],
    devices: [
      { id: 'rune-a', type: 'activate', x: 100, y: 100 },
      { id: 'rune-b', type: 'activate', x: 200, y: 100 },
      { id: 'final-seal', type: 'activate', x: 300, y: 100, requiresSequence: true }
    ],
    required: [
      { deviceId: 'rune-a', value: true },
      { deviceId: 'rune-b', value: true },
      { deviceId: 'final-seal', value: true }
    ]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions.map(action => action.deviceId), ['rune-a', 'rune-b', 'final-seal']);
});

test('solver pushes a weight onto its linked pressure plate through PuzzleSystem updates', () => {
  const config = {
    id: 'solver-push-plate',
    devices: [
      {
        id: 'weight', type: 'move', x: 45, y: 12, positions: 2, pushable: true,
        stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }],
        bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 }
      },
      { id: 'plate', type: 'plate', x: 100, y: 12, w: 60, h: 40, linkedObject: 'weight' }
    ],
    required: [
      { deviceId: 'weight', value: 1 },
      { deviceId: 'plate', value: true }
    ]
  };

  const result = solvePuzzle(config, { maxPushFrames: 20 });
  assert.equal(result.solved, true);
  assert.equal(result.actions.length, 1);
  assert.deepEqual(result.actions[0], { type: 'push', deviceId: 'weight', targetState: 1 });
  assert.equal(replayPuzzleSolution(config, result.actions, { maxPushFrames: 20 }).solved, true);
});

test('solver follows light-beam receiver state while searching mirror orientations', () => {
  const network = {
    maxBounces: 2,
    sources: [{ id: 'lamp', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 300 }],
    mirrors: [{
      deviceId: 'mirror', x: 100, y: 0, radius: 10,
      normals: [
        { x: 0, y: 1 },
        { x: Math.SQRT1_2, y: -Math.SQRT1_2 }
      ]
    }],
    receivers: [{ id: 'receiver', x: 90, y: 80, radius: 12 }]
  };
  const config = {
    id: 'solver-light-receiver',
    devices: [
      { id: 'mirror', type: 'rotate', x: 100, y: 0, target: 1 },
      { id: 'receiver', type: 'receiver', x: 90, y: 80, external: true }
    ],
    lightNetwork: network,
    required: [
      { deviceId: 'mirror', value: 1 },
      { deviceId: 'receiver', value: true }
    ]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [{ type: 'interact', deviceId: 'mirror' }]);
  assert.equal(replayPuzzleSolution(config, result.actions).solved, true);
});

test('solver searches mirror orientations until the required receiver actually lights', () => {
  const network = {
    sources: [{ id: 'beam-source', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 300 }],
    mirrors: [{
      deviceId: 'mirror', x: 100, y: 0, radius: 10,
      normals: [
        { x: 0, y: 1 },
        { x: 1, y: 0 },
        { x: Math.SQRT1_2, y: -Math.SQRT1_2 }
      ]
    }],
    receivers: [{ id: 'receiver', x: 90, y: 80, radius: 12 }]
  };
  const config = {
    id: 'solver-orientation-search',
    devices: [
      { id: 'mirror', type: 'rotate', x: 100, y: 0 },
      { id: 'receiver', type: 'receiver', x: 90, y: 80, external: true }
    ],
    lightNetwork: network,
    required: [{ deviceId: 'receiver', value: true }]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [
    { type: 'interact', deviceId: 'mirror' },
    { type: 'interact', deviceId: 'mirror' }
  ]);
  assert.equal(replayPuzzleSolution(config, result.actions).solved, true);
});

test('solver unlocks prerequisites for an optional mirror before searching its light path', () => {
  const network = {
    sources: [{ id: 'beam-source', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 300 }],
    mirrors: [{
      deviceId: 'mirror', x: 100, y: 0, radius: 10,
      normals: [
        { x: 0, y: 1 },
        { x: 1, y: 0 },
        { x: Math.SQRT1_2, y: -Math.SQRT1_2 }
      ]
    }],
    receivers: [{ id: 'receiver', x: 90, y: 80, radius: 12 }]
  };
  const config = {
    id: 'solver-light-prerequisite',
    devices: [
      { id: 'power-switch', type: 'toggle', x: 40, y: 120 },
      { id: 'mirror', type: 'rotate', x: 100, y: 0,
        requiresDevices: [{ deviceId: 'power-switch', value: true }] },
      { id: 'receiver', type: 'receiver', x: 90, y: 80, external: true }
    ],
    lightNetwork: network,
    required: [{ deviceId: 'receiver', value: true }]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [
    { type: 'interact', deviceId: 'power-switch' },
    { type: 'interact', deviceId: 'mirror' },
    { type: 'interact', deviceId: 'mirror' }
  ]);
});

test('solver sonar-reveals a hidden device before interacting with it', () => {
  const config = {
    id: 'solver-hidden-device',
    sonarRange: 300,
    devices: [{ id: 'hidden-rune', type: 'activate', x: 180, y: 120, hidden: true }],
    required: [{ deviceId: 'hidden-rune', value: true }]
  };

  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [{ type: 'interact', deviceId: 'hidden-rune' }]);
});

test('solver distinguishes a genuinely unreachable objective from a search-limit result', () => {
  const config = {
    id: 'solver-unreachable-external',
    devices: [{ id: 'receiver', type: 'receiver', x: 100, y: 100, external: true }],
    required: [{ deviceId: 'receiver', value: true }]
  };

  const result = solvePuzzle(config, { maxStates: 20 });
  assert.equal(result.solved, false);
  assert.equal(result.reason, 'no-solution');
});

test('solver activates Seedshot devices with a simulated projectile hit', () => {
  const config = {
    id: 'solver-seedshot',
    devices: [{ id: 'shootable-bud', type: 'activate', x: 120, y: 80, shootable: true, temporaryMs: 1200 }],
    required: [{ deviceId: 'shootable-bud', value: true }]
  };
  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [{ type: 'seedshot', deviceId: 'shootable-bud' }]);
});

test('solver emits the configured Orca Voice call for resonant listeners', () => {
  const config = {
    id: 'solver-whistle-listener',
    devices: [{
      id: 'resonant-door', type: 'activate', x: 160, y: 90,
      listensTo: ['whistle'], callRadius: 180, cooldownMs: 900
    }],
    required: [{ deviceId: 'resonant-door', value: true }]
  };
  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [{ type: 'call', deviceId: 'resonant-door', call: 'whistle' }]);
});

test('solver moves one core through sequential latching cradles', () => {
  const config = {
    id: 'solver-sequential-cradles',
    devices: [
      {
        id: 'core', type: 'move', x: 100, y: 100, positions: 3, pushable: true,
        stops: [{ x: 100, y: 100 }, { x: 200, y: 100 }, { x: 300, y: 100 }],
        bounds: { minX: 80, maxX: 320, minY: 70, maxY: 130 }
      },
      { id: 'west-cradle', type: 'plate', x: 200, y: 100, w: 80, h: 50, linkedObject: 'core', latch: true },
      { id: 'east-cradle', type: 'plate', x: 300, y: 100, w: 80, h: 50, linkedObject: 'core', latch: true }
    ],
    required: [
      { deviceId: 'core', value: 2 },
      { deviceId: 'west-cradle', value: true },
      { deviceId: 'east-cradle', value: true }
    ]
  };
  const result = solvePuzzle(config, { maxPushFrames: 40 });
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [
    { type: 'push', deviceId: 'core', targetState: 1 },
    { type: 'push', deviceId: 'core', targetState: 2 }
  ]);
  assert.equal(replayPuzzleSolution(config, result.actions, { maxPushFrames: 40 }).solved, true);
});

test('solver satisfies a player-occupied pressure plate and its hold timer', () => {
  const config = {
    id: 'solver-stand-plate',
    devices: [{
      id: 'pressure-plate', type: 'plate', x: 140, y: 100, w: 80, h: 48,
      acceptPlayer: true, acceptPushable: false, holdMs: 250
    }],
    required: [{ deviceId: 'pressure-plate', value: true }]
  };
  const result = solvePuzzle(config);
  assert.equal(result.solved, true);
  assert.deepEqual(result.actions, [{ type: 'stand', deviceId: 'pressure-plate' }]);
});

test('solver reports a search limit separately from an unsolvable puzzle', () => {
  const config = {
    id: 'solver-search-limit',
    devices: [{ id: 'switch', type: 'toggle', x: 100, y: 100 }],
    required: [{ deviceId: 'switch', value: true }]
  };
  const result = solvePuzzle(config, { maxStates: 1 });
  assert.equal(result.solved, false);
  assert.equal(result.reason, 'search-limit');
});

test('solver proves the authored campaign, Echo Trials and Convergence puzzle states', t => {
  const cases = [
    ...Object.entries(PUZZLE_LEVELS).map(([level, config]) => ({
      label: 'campaign-' + level + '-' + config.id,
      config,
      collisionRects: createLevel(Number(level)).platforms
    })),
    ...Object.entries(BONUS_PUZZLE_LEVELS).map(([stage, config]) => ({
      label: 'echo-' + stage + '-' + config.id,
      config,
      collisionRects: createBonusLevel(Number(stage)).platforms
    })),
    {
      label: 'final-convergence-' + FINAL_CONVERGENCE_PUZZLE.id,
      config: FINAL_CONVERGENCE_PUZZLE,
      collisionRects: createFinalLevel().platforms
    }
  ];
  const failures = [];
  for (const entry of cases) {
    const result = solvePuzzle(entry.config, {
      collisionRects: entry.collisionRects,
      maxStates: 50000,
      maxDepth: 64
    });
    if (!result.solved) failures.push({
      puzzle: entry.label, reason: result.reason,
      expanded: result.expanded, visited: result.visited, deepest: result.deepest
    });
  }
  assert.deepEqual(failures, [], 'Every authored puzzle should have a runtime-simulated solution');
  assert.equal(cases.length, 29);
});
