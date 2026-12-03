import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveKey, createInputController, CONTROL_HINTS } from '../../src/input/controls.js';

test('single-player puzzle controls map to interact and sonar', () => {
  assert.deepEqual(resolveKey('KeyE', 1), [{ slot: 0, action: 'interact' }]);
  assert.deepEqual(resolveKey('KeyQ', 1), [{ slot: 0, action: 'sonar' }]);
  const input = createInputController();
  input.setControl('interact', true);
  assert.equal(input.isDown('interact'), true);
  input.releaseAll();
  assert.equal(input.isDown('interact'), false);
});

test('co-op puzzle controls are available to both players', () => {
  assert.deepEqual(resolveKey('KeyE', 2), [{ slot: 0, action: 'interact' }]);
  assert.deepEqual(resolveKey('Numpad0', 2), [{ slot: 1, action: 'interact' }]);
  assert.deepEqual(resolveKey('KeyQ', 2), [{ slot: 0, action: 'sonar' }]);
  assert.deepEqual(resolveKey('NumpadDecimal', 2), [{ slot: 1, action: 'sonar' }]);
  assert.match(CONTROL_HINTS.solo, /E: interact/);
});
