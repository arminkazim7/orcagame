import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

function harness(config) {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const controls = { interact: false, sonar: false, isDown(action) { return this[action] === true; } };
  const player = { x: 0, y: 0, vx: 0, vy: 0, width: 30, height: 24 };
  const actor = { index: 0, player, input: controls };
  return { puzzles, events, controls, player, actor, tick: () => puzzles.update(1 / 60, [actor]) };
}

test('activating a nearby device completes a puzzle-gated objective', () => {
  const h = harness({
    id: 'reef-test',
    devices: [{ id: 'bud', type: 'activate', x: 45, y: 12, label: 'Bud' }],
    required: [{ deviceId: 'bud', value: true }]
  });
  h.tick();
  h.controls.interact = true;
  h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.getProgress().solved, 1);
  assert.ok(h.events.some(event => event.name === 'puzzle.completed'));
});

test('toggle and movable devices cycle predictably and survive save/restore', () => {
  const config = {
    id: 'archive-test',
    devices: [
      { id: 'valve', type: 'toggle', x: 40, y: 12, label: 'Valve' },
      { id: 'weight', type: 'move', x: 220, y: 12, label: 'Weight', positions: 3 }
    ],
    required: [{ deviceId: 'valve', value: true }, { deviceId: 'weight', value: 2 }]
  };
  const h = harness(config);
  h.tick();
  h.controls.interact = true; h.tick(); h.controls.interact = false; h.tick();
  // Move the test player close to the weight after the valve has been toggled.
  h.player.x = 205; h.player.y = 0;
  h.controls.interact = true; h.tick(); h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);
});

test('sequence puzzles reset on an incorrect interaction and unlock dependent devices', () => {
  const h = harness({
    id: 'sequence-test',
    sequence: ['a', 'b'],
    devices: [
      { id: 'a', type: 'activate', x: 45, y: 12, label: 'A' },
      { id: 'b', type: 'activate', x: 145, y: 12, label: 'B' },
      { id: 'finish', type: 'activate', x: 245, y: 12, label: 'Finish', requiresSequence: true }
    ],
    required: ['a', 'b', 'finish'].map(deviceId => ({ deviceId, value: true }))
  });
  h.tick();
  h.controls.interact = true; h.tick(); // A
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick(); // A again: wrong next step, reset
  assert.equal(h.puzzles.serialize().sequenceProgress, 0);
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick(); // A
  h.controls.interact = false; h.tick();
  h.player.x = 130;
  h.controls.interact = true; h.tick(); // B
  assert.equal(h.puzzles.serialize().sequenceProgress, 2);
});

test('sonar reveals hidden devices only within pulse range', () => {
  const h = harness({
    id: 'sonar-test',
    sonarRange: 100,
    devices: [{ id: 'hidden', type: 'activate', x: 70, y: 12, label: 'Echo', hidden: true }],
    required: [{ deviceId: 'hidden', value: true }]
  });
  h.tick();
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.devices[0].revealMs > 0, true);
  h.controls.sonar = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
});


test('pushable weights respond to player movement and update their target state', () => {
  const h = harness({
    id: 'push-test',
    devices: [{
      id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true,
      stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }],
      bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 }
    }],
    required: [{ deviceId: 'weight', value: 1 }]
  });
  h.player.vx = 180;
  const before = h.puzzles.objectPositions.get('weight').x;
  h.tick();
  assert.ok(h.puzzles.objectPositions.get('weight').x > before);
  const saved = h.puzzles.serialize();
  assert.equal(saved.objects.weight.x, h.puzzles.objectPositions.get('weight').x);
  const restored = new PuzzleSystem();
  restored.start({ id: 'push-test', devices: [{ id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true, stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }], bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 } }], required: [{ deviceId: 'weight', value: 1 }] });
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.objectPositions.get('weight').x, saved.objects.weight.x);
});

test('linked-object pressure plates activate only when their puzzle weight reaches them', () => {
  const h = harness({
    id: 'plate-test',
    devices: [
      { id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true, stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }], bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 } },
      { id: 'plate', type: 'plate', x: 100, y: 12, label: 'Plate', w: 60, h: 40, linkedObject: 'weight' }
    ],
    required: [{ deviceId: 'plate', value: true }]
  });
  h.puzzles.objectPositions.set('weight', { x: 100, y: 12 });
  h.tick();
  assert.equal(h.puzzles.states.get('plate'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('active current volumes influence swimming physics', () => {
  const h = harness({
    id: 'current-test',
    devices: [{ id: 'sluice', type: 'toggle', x: 900, y: 900, label: 'Sluice' }],
    currents: [{ x: 0, y: 0, w: 120, h: 100, vx: 180, vy: -30 }],
    required: [{ deviceId: 'sluice', value: true }]
  });
  h.tick();
  assert.ok(h.player.vx > 0);
  assert.ok(h.player.vy < 0);
});

test('current fields can carry pushable puzzle objects', () => {
  const h = harness({
    id: 'object-current-test',
    devices: [{
      id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true,
      stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }],
      bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 }
    }],
    currents: [{ x: 0, y: 0, w: 120, h: 100, vx: 120, vy: 0 }],
    required: [{ deviceId: 'weight', value: 1 }]
  });
  const before = h.puzzles.objectPositions.get('weight').x;
  h.tick();
  assert.ok(h.puzzles.objectPositions.get('weight').x > before);
});

test('glowfish school advances along its route as the sequence progresses', () => {
  const h = harness({
    id: 'school-test',
    sequence: ['a', 'b'],
    devices: [
      { id: 'a', type: 'activate', x: 45, y: 12, label: 'A' },
      { id: 'b', type: 'activate', x: 145, y: 12, label: 'B' }
    ],
    schools: [{ id: 'school', x: 0, y: 0, route: [{ x: 60, y: 20 }, { x: 160, y: 20 }, { x: 260, y: 20 }], speed: 100 }],
    required: [{ deviceId: 'a', value: true }, { deviceId: 'b', value: true }]
  });
  h.tick();
  const startX = h.puzzles.schools[0].x;
  h.controls.interact = true; h.tick();
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.player.x = 130; h.tick();
  assert.ok(h.puzzles.schools[0].x > startX);
});

test('saved puzzle state rejects mismatched or inconsistent data', () => {
  const h = harness({
    id: 'validation-test',
    devices: [{ id: 'switch', type: 'toggle', x: 45, y: 12, label: 'Switch' }],
    required: [{ deviceId: 'switch', value: true }]
  });
  const invalid = { id: 'validation-test', states: { switch: false }, objects: {}, sequenceProgress: 0, completed: true };
  assert.throws(() => h.puzzles.validateSnapshot(invalid), /inconsistent/);
});


test('sonar exposes an early-world boss weak point only after its puzzle is solved', () => {
  const h = harness({
    id: 'boss-window-test',
    bossWeakness: { label: 'Test core', windowMs: 900 },
    devices: [{ id: 'heart', type: 'activate', x: 45, y: 12, label: 'Heart' }],
    required: [{ deviceId: 'heart', value: true }]
  });
  h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), false);
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  h.controls.interact = false; h.tick();
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true);
  assert.ok(h.events.some(event => event.name === 'boss.weakpointExposed'));
  h.controls.sonar = false; h.tick();
  for (let i = 0; i < 60; i++) h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), false);
});


test('Kelp Forest puzzle definitions have valid references and save snapshots', () => {
  for (const number of [10, 11, 12]) {
    const config = PUZZLE_LEVELS[number];
    const ids = config.devices.map(item => item.id);
    assert.equal(new Set(ids).size, ids.length, `level ${number} device IDs should be unique`);
    for (const required of config.required) assert.ok(ids.includes(required.deviceId), `level ${number} required device should exist`);
    for (const id of config.sequence ?? []) assert.ok(ids.includes(id), `level ${number} sequence device should exist`);
    for (const current of config.currents ?? []) {
      if (current.when) assert.ok(ids.includes(current.when.deviceId), `level ${number} current condition should reference a device`);
    }
    const h = harness(config);
    assert.equal(h.puzzles.isComplete(), false);
    assert.equal(h.puzzles.validateSnapshot(h.puzzles.serialize()), true);
  }
  assert.equal(PUZZLE_LEVELS[12].bossWeakness.label, 'Kelp Guardian heart');
  assert.equal(PUZZLE_LEVELS[12].devices.find(item => item.id === 'root-cradle').linkedObject, 'seed-stone');
});

test('Spore Gardens sequence and bloom gate can be completed in the authored order', () => {
  const h = harness(PUZZLE_LEVELS[11]);
  const tap = (x, y) => {
    h.player.x = x - h.player.width / 2;
    h.player.y = y - h.player.height / 2;
    h.controls.interact = true; h.tick();
    h.controls.interact = false; h.tick();
  };
  tap(700, 345);
  tap(1800, 345);
  tap(2800, 340);
  assert.equal(h.puzzles.serialize().sequenceProgress, 3);
  tap(3900, 340);
  tap(4650, 325);
  assert.equal(h.puzzles.isComplete(), true);
});


test('Tangled Forest sonar reveals its hidden root switch for interaction', () => {
  const h = harness(PUZZLE_LEVELS[10]);
  h.player.x = 3500 - h.player.width / 2;
  h.player.y = 350 - h.player.height / 2;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-root-switch').revealMs > 0);
  h.controls.sonar = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.states.get('hidden-root-switch'), true);
});

test('Kelp Cathedral seed stone can reach and activate its linked root cradle', () => {
  const h = harness(PUZZLE_LEVELS[12]);
  const weight = h.puzzles.objectPositions.get('seed-stone');
  for (let i = 0; i < 160; i += 1) {
    h.player.x = weight.x - 45;
    h.player.y = weight.y - h.player.height / 2;
    h.player.vx = 180;
    h.tick();
  }
  assert.equal(h.puzzles.states.get('seed-stone'), 1);
  assert.equal(h.puzzles.states.get('root-cradle'), true);
});
