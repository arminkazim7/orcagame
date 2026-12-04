import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';

function harness(config) {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const controls = {
    interact: false,
    sonar: false,
    isDown(action) { return this[action] === true; }
  };
  const player = { x: 0, y: 0, vx: 0, vy: 0, width: 30, height: 24 };
  const actor = { index: 0, player, input: controls };
  const tick = () => puzzles.update(1 / 60, [actor]);
  const interactAt = (x, y) => {
    player.x = x - player.width / 2;
    player.y = y - player.height / 2;
    controls.interact = true;
    tick();
    controls.interact = false;
    tick();
  };
  return { puzzles, controls, player, actor, events, tick, interactAt };
}

const basicMagnetConfig = () => ({
  id: 'magnet-test',
  devices: [
    { id: 'coil', type: 'polarity', x: 30, y: 30, label: 'Magnetic coil' },
    {
      id: 'iron-relic', type: 'move', x: 130, y: 50, label: 'Iron relic',
      pushable: true, magnetic: true, w: 28, h: 24,
      bounds: { minX: 20, maxX: 220, minY: 20, maxY: 100 },
      stops: [{ x: 130, y: 50 }, { x: 210, y: 50 }]
    },
    {
      id: 'stone-weight', type: 'move', x: 145, y: 85, label: 'Stone weight',
      pushable: true, w: 28, h: 24,
      bounds: { minX: 20, maxX: 220, minY: 20, maxY: 100 }
    },
    { id: 'goal', type: 'activate', x: 400, y: 30, label: 'Finish' }
  ],
  magneticFields: [{
    id: 'test-field', controllerDeviceId: 'coil',
    x: 50, y: 50, radius: 180, strength: 240,
    objectIds: ['iron-relic']
  }],
  required: [{ deviceId: 'goal', value: true }]
});

test('polarity control cycles through off, attract, repel, and off', () => {
  const h = harness(basicMagnetConfig());

  assert.equal(h.puzzles.states.get('coil'), 0);
  h.interactAt(30, 30);
  assert.equal(h.puzzles.states.get('coil'), 1);
  h.interactAt(30, 30);
  assert.equal(h.puzzles.states.get('coil'), 2);
  h.interactAt(30, 30);
  assert.equal(h.puzzles.states.get('coil'), 0);
});

test('attraction pulls only explicitly magnetic puzzle objects toward the field centre', () => {
  const h = harness(basicMagnetConfig());
  const iron = h.puzzles.objectPositions.get('iron-relic');
  const stone = h.puzzles.objectPositions.get('stone-weight');
  const initialIronX = iron.x;
  const initialStone = { ...stone };

  h.puzzles.states.set('coil', 1);
  for (let frame = 0; frame < 24; frame += 1) h.tick();

  assert.ok(iron.x < initialIronX, 'magnetic iron should move toward the field');
  assert.deepEqual(stone, initialStone, 'unmarked stone must not be affected');
});

test('repulsion pushes marked objects away from the field centre', () => {
  const h = harness(basicMagnetConfig());
  const iron = h.puzzles.objectPositions.get('iron-relic');
  const initialX = iron.x;

  h.puzzles.states.set('coil', 2);
  for (let frame = 0; frame < 12; frame += 1) h.tick();

  assert.ok(iron.x > initialX, 'repulsion should move the object farther from the coil');
});

test('magnetic fields obey authored device conditions and object prerequisites', () => {
  const config = basicMagnetConfig();
  config.devices[0].requiresDevices = [{ deviceId: 'sluice', value: true }];
  config.devices.push({ id: 'sluice', type: 'toggle', x: 400, y: 30, label: 'Sluice' });
  config.magneticFields[0].when = { deviceId: 'sluice', value: true };
  config.devices[1].requiresDevices = [{ deviceId: 'sluice', value: true }];
  const h = harness(config);
  h.puzzles.states.set('coil', 1);
  const iron = h.puzzles.objectPositions.get('iron-relic');
  const initialX = iron.x;

  for (let frame = 0; frame < 6; frame += 1) h.tick();
  assert.equal(iron.x, initialX, 'closed sluice should keep the field inactive');

  h.puzzles.states.set('sluice', true);
  for (let frame = 0; frame < 6; frame += 1) h.tick();
  assert.ok(iron.x < initialX, 'opening the sluice enables the conditioned field');
});

test('polarity and magnetic object position survive save and restore', () => {
  const config = basicMagnetConfig();
  const h = harness(config);
  h.puzzles.states.set('coil', 2);
  h.puzzles.objectPositions.set('iron-relic', { x: 174, y: 62 });
  const snapshot = h.puzzles.serialize();

  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.states.get('coil'), 2);
  assert.deepEqual(restored.objectPositions.get('iron-relic'), { x: 174, y: 62 });
});

test('older puzzle saves can restore before optional magnetic devices are introduced', () => {
  const oldConfig = {
    id: 'magnetic-save-migration',
    devices: [{ id: 'sluice', type: 'toggle', x: 20, y: 20, label: 'Sluice' }],
    required: [{ deviceId: 'sluice', value: true }]
  };
  const oldPuzzle = new PuzzleSystem();
  oldPuzzle.start(oldConfig);
  const oldSnapshot = oldPuzzle.serialize();

  const updatedConfig = {
    ...oldConfig,
    devices: [
      ...oldConfig.devices,
      { id: 'coil', type: 'polarity', x: 80, y: 20, label: 'Coil', optionalOnRestore: true },
      {
        id: 'iron-relic', type: 'move', x: 120, y: 50, label: 'Iron relic',
        pushable: true, magnetic: true, optionalOnRestore: true,
        bounds: { minX: 20, maxX: 220, minY: 20, maxY: 100 }
      }
    ],
    magneticFields: [{
      id: 'migration-field', controllerDeviceId: 'coil',
      x: 80, y: 50, radius: 180, strength: 180, objectIds: ['iron-relic']
    }],
    required: [
      ...oldConfig.required,
      { deviceId: 'coil', value: 1 },
      { deviceId: 'iron-relic', value: 1 }
    ]
  };

  const resumed = new PuzzleSystem();
  resumed.start(updatedConfig);
  assert.equal(resumed.restore(oldSnapshot), true);
  assert.equal(resumed.states.get('coil'), 0);
  assert.deepEqual(resumed.objectPositions.get('iron-relic'), { x: 120, y: 50 });
  assert.equal(resumed.isComplete(), false, 'an unfinished older save remains unfinished');
});

test('magnetic field definitions reject unknown controllers and non-magnetic targets', () => {
  const config = basicMagnetConfig();
  config.magneticFields[0].controllerDeviceId = 'missing-coil';
  assert.throws(() => new PuzzleSystem().start(config), /Invalid magnetic field definition/);

  const invalidTarget = basicMagnetConfig();
  invalidTarget.magneticFields[0].objectIds = ['stone-weight'];
  assert.throws(() => new PuzzleSystem().start(invalidTarget), /Invalid magnetic field definition/);
});
