import test from 'node:test';
import assert from 'node:assert/strict';
import { resolveKey, createInputController, codeForEvent, COOP_KEYS, SOLO_KEYS } from '../../src/input/controls.js';

test('solo keeps every existing binding on player 1', () => {
  for (const [code, action] of Object.entries(SOLO_KEYS)) assert.deepEqual(resolveKey(code, 1), [{ slot: 0, action }]);
  assert.deepEqual(resolveKey('Enter', 1), []);
});

test('two players split the keyboard with no shared key', () => {
  const [p1, p2] = COOP_KEYS;
  assert.deepEqual(Object.keys(p1).filter(key => key in p2), []);
  assert.deepEqual(resolveKey('KeyA', 2), [{ slot: 0, action: 'left' }]);
  assert.deepEqual(resolveKey('Space', 2), [{ slot: 0, action: 'jump' }]);
  assert.deepEqual(resolveKey('ArrowLeft', 2), [{ slot: 1, action: 'left' }]);
  assert.deepEqual(resolveKey('Enter', 2), [{ slot: 1, action: 'shoot' }]);
  assert.deepEqual(resolveKey('KeyP', 2), []);
  for (const map of COOP_KEYS) for (const action of ['left', 'right', 'jump', 'down', 'shoot']) assert.ok(Object.values(map).includes(action), `each player can ${action}`);
});

test('whistle input is independent in solo and two-player layouts', () => {
  assert.deepEqual(resolveKey('KeyC', 1), [{ slot: 0, action: 'callWhistle' }]);
  assert.deepEqual(resolveKey('KeyC', 2), [{ slot: 0, action: 'callWhistle' }]);
  assert.deepEqual(resolveKey('NumpadMultiply', 2), [{ slot: 1, action: 'callWhistle' }]);
  assert.deepEqual(resolveKey('NumpadMultiply', 1), []);
  const [p1, p2] = COOP_KEYS;
  assert.ok(Object.values(p1).includes('callWhistle'));
  assert.ok(Object.values(p2).includes('callWhistle'));
  assert.deepEqual(Object.keys(p1).filter(key => key in p2), []);
  assert.equal(codeForEvent({ key: 'c' }), 'KeyC');
  assert.equal(codeForEvent({ key: '*' }), 'NumpadMultiply');
});

test('low-pulse input is independent in solo and two-player layouts', () => {
  assert.deepEqual(resolveKey('KeyV', 1), [{ slot: 0, action: 'callPulse' }]);
  assert.deepEqual(resolveKey('KeyV', 2), [{ slot: 0, action: 'callPulse' }]);
  assert.deepEqual(resolveKey('NumpadAdd', 2), [{ slot: 1, action: 'callPulse' }]);
  assert.deepEqual(resolveKey('NumpadAdd', 1), []);
  const [p1, p2] = COOP_KEYS;
  assert.ok(Object.values(p1).includes('callPulse'));
  assert.ok(Object.values(p2).includes('callPulse'));
  assert.deepEqual(Object.keys(p1).filter(key => key in p2), []);
  assert.equal(codeForEvent({ key: 'v' }), 'KeyV');
  assert.equal(codeForEvent({ key: '+' }), 'NumpadAdd');
});

test('contact-call input is independent in solo and two-player layouts', () => {
  assert.deepEqual(resolveKey('KeyB', 1), [{ slot: 0, action: 'callContact' }]);
  assert.deepEqual(resolveKey('KeyB', 2), [{ slot: 0, action: 'callContact' }]);
  assert.deepEqual(resolveKey('NumpadSubtract', 2), [{ slot: 1, action: 'callContact' }]);
  assert.deepEqual(resolveKey('NumpadSubtract', 1), []);
  assert.equal(codeForEvent({ key: 'b' }), 'KeyB');
  assert.equal(codeForEvent({ key: '-' }), 'NumpadSubtract');
  assert.deepEqual(Object.keys(COOP_KEYS[0]).filter(key => key in COOP_KEYS[1]), []);
});

test('controllers are independent but release together when linked', () => {
  const second = createInputController();
  const first = createInputController({ linked: [second] });
  first.setControl('left', true); second.setControl('shoot', true);
  assert.equal(first.isDown('left'), true);
  assert.equal(second.isDown('left'), false, 'no crosstalk');
  first.releaseAll();
  assert.equal(second.isDown('shoot'), false, 'linked controller released too');
});

test('key codes fall back to the key name for synthetic events', () => {
  assert.equal(codeForEvent({ code: 'KeyA', key: 'q' }), 'KeyA');
  assert.equal(codeForEvent({ key: 'a' }), 'KeyA');
  assert.equal(codeForEvent({ key: 'Enter' }), 'Enter');
  assert.equal(codeForEvent({ key: '?' }), '');
});


test('Norn shade record/play controls are isolated between solo and co-op players', () => {
  assert.deepEqual(resolveKey('KeyR', 1), [{ slot: 0, action: 'shadeRecord' }]);
  assert.deepEqual(resolveKey('KeyT', 1), [{ slot: 0, action: 'shadePlay' }]);
  assert.deepEqual(resolveKey('KeyR', 2), [{ slot: 0, action: 'shadeRecord' }]);
  assert.deepEqual(resolveKey('KeyT', 2), [{ slot: 0, action: 'shadePlay' }]);
  assert.deepEqual(resolveKey('NumpadDivide', 2), [{ slot: 1, action: 'shadeRecord' }]);
  assert.deepEqual(resolveKey('Numpad5', 2), [{ slot: 1, action: 'shadePlay' }]);
  assert.deepEqual(resolveKey('NumpadDivide', 1), []);
  assert.deepEqual(resolveKey('Numpad5', 1), []);
});
