import test from 'node:test';
import assert from 'node:assert/strict';
import { LightBeamSystem, traceLightNetwork } from '../../src/worlds/LightBeamSystem.js';
import { createLevel } from '../../src/worlds/levels.js';

const network = {
  maxBounces: 2,
  sources: [{ id: 'lamp', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 300 }],
  mirrors: [{
    deviceId: 'mirror',
    x: 100,
    y: 0,
    radius: 10,
    normals: [
      { x: 0, y: 1 },
      { x: Math.SQRT1_2, y: -Math.SQRT1_2 }
    ]
  }],
  receivers: [{ id: 'receiver', x: 90, y: 80, radius: 12 }]
};

test('a correctly oriented mirror reflects a ray into its receiver', () => {
  const result = traceLightNetwork(network, new Map([['mirror', 1]]));
  assert.equal(result.segments.length, 2);
  assert.equal(result.segments[0].hitType, 'mirror');
  assert.equal(result.segments[0].hitId, 'mirror');
  assert.equal(result.segments[1].hitType, 'receiver');
  assert.equal(result.receivers[0].active, true);
  assert.ok(Math.abs(result.segments[1].to.x - 90) < 0.1);
  assert.ok(result.segments[1].to.y > 60);
});

test('a mirror in the wrong orientation does not activate the receiver', () => {
  const result = traceLightNetwork(network, new Map([['mirror', 0]]));
  assert.equal(result.receivers[0].active, false);
  assert.equal(result.segments[0].hitType, 'mirror');
  assert.equal(result.segments[1].hitType, 'range');
});

test('solid world geometry occludes the beam before it reaches a mirror', () => {
  const wall = { id: 'wall', x: 40, y: -8, w: 12, h: 16 };
  const result = traceLightNetwork(network, new Map([['mirror', 1]]), [wall]);
  assert.equal(result.segments.length, 1);
  assert.equal(result.segments[0].hitType, 'obstacle');
  assert.equal(result.segments[0].hitId, 'wall');
  assert.equal(result.receivers[0].active, false);
});

test('non-blocking geometry does not occlude light and invalid zero directions are ignored', () => {
  const result = traceLightNetwork(network, new Map([['mirror', 1]]), [
    { id: 'glass', x: 40, y: -8, w: 12, h: 16, blocksLight: false }
  ]);
  assert.equal(result.receivers[0].active, true);
  const invalid = traceLightNetwork({
    sources: [{ id: 'bad-lamp', x: 0, y: 0, direction: { x: 0, y: 0 } }]
  }, new Map());
  assert.deepEqual(invalid.segments, []);
});

test('LightBeamSystem refreshes deterministic traces when mirror states change', () => {
  const system = new LightBeamSystem();
  system.configure(network);
  assert.equal(system.update(new Map([['mirror', 0]])).receivers[0].active, false);
  assert.equal(system.update(new Map([['mirror', 1]])).receivers[0].active, true);
});

test('Forgotten Entrance routes all three authored rays into their receivers and reacts to mirror changes', () => {
  const level = createLevel(4);
  const states = new Map(level.puzzle.devices.map(device => [device.id, 0]));
  states.set('forecourt-mirror', 1);
  states.set('gallery-mirror', 3);
  states.set('court-mirror', 2);
  const system = new LightBeamSystem();
  system.configure(level.puzzle.lightNetwork, level.platforms);
  let result = system.update(states);
  assert.deepEqual(result.receivers.map(receiver => receiver.active), [true, true, true]);

  states.set('gallery-mirror', 0);
  result = system.update(states);
  assert.deepEqual(result.receivers.map(receiver => receiver.active), [true, false, true]);
  assert.ok(result.segments.some(segment => segment.hitType === 'obstacle'), 'authored platforms remain eligible to occlude rays');
});

test('all migrated campaign mirror rooms trace to their authored receivers', () => {
  const cases = [
    { level: 6, mirrors: [['observatory-mirror', 2]] },
    { level: 13, mirrors: [['shore-mirror', 1], ['blue-mirror', 3], ['aurora-mirror', 2]] },
    { level: 15, mirrors: [['prism-wheel', 2]] },
    { level: 20, mirrors: [['world-tree-mirror', 2]] },
    { level: 21, mirrors: [['sanctum-wheel', 2]] }
  ];

  for (const entry of cases) {
    const level = createLevel(entry.level);
    const states = new Map(level.puzzle.devices.map(device => [device.id, 0]));
    for (const [id, target] of entry.mirrors) states.set(id, target);
    const system = new LightBeamSystem();
    system.configure(level.puzzle.lightNetwork, level.platforms);
    const aligned = system.update(states);
    assert.ok(aligned.receivers.length > 0, `level ${entry.level} defines receivers`);
    assert.ok(aligned.receivers.every(receiver => receiver.active), `level ${entry.level} reaches all receivers`);

    const [mirrorId] = entry.mirrors[0];
    states.set(mirrorId, (states.get(mirrorId) + 1) % 4);
    const misaligned = system.update(states);
    assert.equal(misaligned.receivers[0].active, false, `level ${entry.level} loses the first receiver when its mirror turns away`);
  }
});
