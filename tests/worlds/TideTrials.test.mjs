import test from 'node:test';
import assert from 'node:assert/strict';
import {
  TIDE_TRIAL_TIERS,
  generateDailyTideTrials,
  generateTideTrial,
  generateTideTrialFromShareCode,
  tideTrialSeedForUtcDate,
  validateTideTrialLayout
} from '../../src/worlds/TideTrials.js';
import { createGameRuntime } from '../../src/main.js';

test('daily Tide Trials are deterministic for the UTC calendar date and expose all tiers', () => {
  const first = generateDailyTideTrials('2026-12-07');
  const second = generateDailyTideTrials('2026-12-07');
  assert.deepEqual(Object.keys(first), TIDE_TRIAL_TIERS);
  for (const tier of TIDE_TRIAL_TIERS) {
    assert.equal(first[tier].seed, tideTrialSeedForUtcDate('2026-12-07'));
    assert.equal(first[tier].shareCode, second[tier].shareCode);
    assert.deepEqual(first[tier].puzzle, second[tier].puzzle);
    assert.deepEqual(first[tier].solution, second[tier].solution);
    assert.equal(first[tier].solution.verified, true);
    assert.equal(first[tier].solution.replayed, true);
    assert.ok(first[tier].solution.length >= ({ easy: 2, medium: 3, hard: 3 })[tier]);
    assert.ok(first[tier].solution.length <= ({ easy: 5, medium: 7, hard: 9 })[tier]);
  }
});

test('daily seed uses UTC rather than the machine local calendar date', () => {
  const instant = new Date('2026-12-07T23:30:00-05:00');
  assert.equal(tideTrialSeedForUtcDate(instant), tideTrialSeedForUtcDate('2026-12-08'));
  assert.notEqual(tideTrialSeedForUtcDate('2026-12-07'), tideTrialSeedForUtcDate('2026-12-08'));
});

test('share codes reproduce the same generated puzzle and solver plan', () => {
  const daily = generateDailyTideTrials('2026-12-07');
  for (const tier of TIDE_TRIAL_TIERS) {
    const restored = generateTideTrialFromShareCode(daily[tier].shareCode);
    assert.equal(restored.seed, daily[tier].seed);
    assert.equal(restored.tier, tier);
    assert.deepEqual(restored.puzzle, daily[tier].puzzle);
    assert.deepEqual(restored.solution, daily[tier].solution);
    assert.equal(restored.solution.verified, true);
    assert.equal(restored.solution.replayed, true);
  }
});

test('explicit seed generation is stable and independent of a wall-clock date', () => {
  const first = generateTideTrial({ seed: 123456789, tier: 'medium' });
  const second = generateTideTrial({ seed: 123456789, tier: 'medium' });
  assert.deepEqual(first.puzzle, second.puzzle);
  assert.deepEqual(first.solution, second.solution);
  assert.equal(first.date, null);
});

test('generated layout validation rejects hazards, overlapping mechanisms and unsafe coordinates', () => {
  const trial = generateTideTrial({ date: '2026-12-07', tier: 'easy' });
  const hazardLayout = {
    ...trial.layout,
    hazards: [{ x: trial.puzzle.devices[0].x - 30, y: 320, w: 60, h: 60 }]
  };
  assert.equal(validateTideTrialLayout(trial.puzzle, hazardLayout).valid, false);

  const overlapPuzzle = {
    ...trial.puzzle,
    devices: trial.puzzle.devices.map(device => ({ ...device, x: 320 }))
  };
  assert.equal(validateTideTrialLayout(overlapPuzzle, trial.layout).valid, false);

  const unsafePuzzle = {
    ...trial.puzzle,
    devices: trial.puzzle.devices.map((device, index) => index ? device : { ...device, x: -40 })
  };
  assert.equal(validateTideTrialLayout(unsafePuzzle, trial.layout).valid, false);
});

test('invalid dates, tiers, seeds and share codes are rejected', () => {
  assert.throws(() => generateDailyTideTrials('2026-02-30'), /calendar date/);
  assert.throws(() => generateTideTrial({ date: '12/07/2026', tier: 'easy' }), /YYYY-MM-DD/);
  assert.throws(() => generateTideTrial({ date: '2026-12-07', tier: 'expert' }), /tier/);
  assert.throws(() => generateTideTrial({ seed: -1, tier: 'easy' }), /unsigned 32-bit/);
  assert.throws(() => generateTideTrialFromShareCode('not-a-code'), /share code/);
  assert.throws(() => generateTideTrialFromShareCode('TT1-zzzzzzz-E'), /invalid seed/);
});

test('Tide Trials launch in an isolated arena without advancing campaign progression', () => {
  const runtime = createGameRuntime({ audioEnabled: false });
  try {
    const currentLevel = runtime.progression.currentLevel;
    const trial = generateTideTrial({ date: '2026-12-07', tier: 'easy' });
    runtime.startTideTrial(trial);
    assert.equal(runtime.world.level.tideTrial, true);
    assert.equal(runtime.world.level.tideTrialShareCode, trial.shareCode);
    assert.equal(runtime.world.level.puzzle.id, trial.puzzle.id);
    assert.equal(runtime.world.levelLabel, 'TIDE TRIAL · EASY');
    assert.equal(runtime.progression.currentLevel, currentLevel);
    assert.equal(runtime.world.level.boss, null);
  } finally {
    runtime.dispose();
  }
});

test('hard tier includes a separate final switch so the core route is not the whole solution', () => {
  const hard = generateDailyTideTrials('2026-12-07').hard;
  const gate = hard.puzzle.devices.find(device => device.id === 'echo-gate');
  assert.ok(hard.puzzle.devices.some(device => device.id === 'echo-switch' && device.type === 'toggle'));
  assert.ok(gate.requiresDevices.some(requirement => requirement.deviceId === 'echo-switch'));
  assert.ok(hard.puzzle.required.some(requirement => requirement.deviceId === 'echo-switch'));
  assert.ok(hard.solution.length >= 3);
});
