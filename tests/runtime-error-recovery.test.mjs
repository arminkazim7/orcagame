import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../src/main.js';

test('a frame failure pauses simulation, releases input and reports once without killing the RAF loop', () => {
  const originalRequest = globalThis.requestAnimationFrame;
  const originalCancel = globalThis.cancelAnimationFrame;
  const queue = [];
  globalThis.requestAnimationFrame = callback => { queue.push(callback); return queue.length; };
  globalThis.cancelAnimationFrame = () => {};

  try {
    const errors = [];
    const runtime = createGameRuntime({ audioEnabled: false, onRuntimeError: error => errors.push(error) });
    const unregister = runtime.registerSystem({ update() { throw new Error('system failed'); } });

    assert.equal(runtime.start(), true);
    queue.shift()(16); // establish the first frame timestamp
    queue.shift()(32); // the next fixed-step update invokes the failing system

    assert.equal(runtime.state.gameplay.paused, true);
    assert.equal(runtime.runtimeError?.message, 'system failed');
    assert.equal(errors.length, 1);
    assert.equal(queue.length, 1, 'the frame loop remains available for UI recovery');

    queue.shift()(48);
    assert.equal(errors.length, 1, 'a paused fault is not reported on every frame');

    unregister();
    assert.equal(runtime.resume(), true);
    assert.equal(runtime.state.gameplay.paused, false);
    queue.shift()(64);
    assert.equal(runtime.runtimeError, null);
    runtime.dispose();
  } finally {
    globalThis.requestAnimationFrame = originalRequest;
    globalThis.cancelAnimationFrame = originalCancel;
  }
});
