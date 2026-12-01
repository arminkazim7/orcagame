import { test } from 'node:test';
import assert from 'node:assert/strict';
import { FixedStepper } from '../src/engine/FixedStepper.js';

const collect = (stepper, frames) => {
  const steps = [];
  for (const dt of frames) stepper.advance(dt, step => steps.push(step));
  return steps;
};

test('runs constant slices regardless of frame time', () => {
  for (const fps of [30, 60, 144]) {
    const stepper = new FixedStepper({ step: 1 / 60 });
    const steps = collect(stepper, Array(fps * 2).fill(1 / fps));
    assert.ok(steps.every(step => step === 1 / 60), `${fps} fps only produces 1/60 slices`);
    assert.ok(Math.abs(steps.length - 120) <= 1, `${fps} fps simulates ~2s (${steps.length} steps)`);
  }
});

test('clamps a long frame and drops the excess instead of spiralling', () => {
  const stepper = new FixedStepper({ step: 1 / 60, maxFrameTime: 0.1, maxSubSteps: 3 });
  const result = stepper.advance(5, () => {});
  assert.equal(result.steps, 3, 'at most maxSubSteps slices per frame');
  assert.equal(stepper.accumulator, 0, 'leftover time is dropped');
});

test('reports the interpolation factor and keeps the remainder', () => {
  const stepper = new FixedStepper({ step: 0.01 });
  const { steps, alpha } = stepper.advance(0.025, () => {});
  assert.equal(steps, 2);
  assert.ok(Math.abs(alpha - 0.5) < 1e-9);
});

test('canContinue stops slicing mid-frame (e.g. the game paused)', () => {
  const stepper = new FixedStepper({ step: 0.01, maxSubSteps: 10 });
  let calls = 0;
  stepper.advance(0.05, () => { calls++; }, () => calls < 2);
  assert.equal(calls, 2);
});

test('variable-step mode runs one clamped update per frame', () => {
  const stepper = new FixedStepper({ step: 0, maxFrameTime: 0.1 });
  const seen = [];
  stepper.advance(0.5, dt => seen.push(dt));
  stepper.advance(0, dt => seen.push(dt));
  assert.deepEqual(seen, [0.1]);
});

test('ignores negative and non-finite frame times; reset forgets time', () => {
  const stepper = new FixedStepper({ step: 0.01 });
  assert.equal(stepper.advance(-1, () => {}).steps, 0);
  assert.equal(stepper.advance(NaN, () => {}).steps, 0);
  stepper.advance(0.005, () => {});
  stepper.reset();
  assert.equal(stepper.accumulator, 0);
});
