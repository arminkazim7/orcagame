import test from 'node:test';
import assert from 'node:assert/strict';
import { LightBeamSystem, traceLightNetwork } from '../../src/worlds/LightBeamSystem.js';
import { createLevel, createBonusLevel, createFinalLevel } from '../../src/worlds/levels.js';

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
  assert.equal(result.receivers[1].active, false, 'a misaligned mirror leaves its receiver dark');
});

test('all migrated campaign light networks reach their authored receivers only at target mirror states', () => {
  for (const number of [4, 6, 12, 13, 15, 18, 19, 20, 21]) {
    const level = createLevel(number);
    const network = level.puzzle.lightNetwork;
    assert.ok(network, `level ${number} has a live light network`);
    const states = new Map(level.puzzle.devices.map(device => [
      device.id,
      device.initial ?? (['toggle', 'activate', 'plate', 'receiver'].includes(device.type) ? false : 0)
    ]));
    for (const mirror of network.mirrors) {
      states.set(mirror.deviceId, level.puzzle.devices.find(device => device.id === mirror.deviceId).target);
    }

    const system = new LightBeamSystem();
    system.configure(network, level.platforms);
    const aligned = system.update(states);
    assert.deepEqual(aligned.receivers.map(receiver => receiver.active), network.receivers.map(() => true), `level ${number} all receivers light`);

    const firstMirror = network.mirrors[0];
    const target = states.get(firstMirror.deviceId);
    states.set(firstMirror.deviceId, (target + 1) % 4);
    const misaligned = system.update(states);
    assert.ok(misaligned.receivers.some(receiver => !receiver.active), `level ${number} loses a receiver when a mirror turns away`);
  }
});


test('Echo Trial and Convergence beam networks reach every authored prism through real platforms', () => {
  const specialLevels = [
    ...Array.from({ length: 7 }, (_, index) => createBonusLevel(index + 1)),
    createFinalLevel()
  ];
  for (const level of specialLevels) {
    const network = level.puzzle.lightNetwork;
    if (!network) continue;
    const states = new Map(level.puzzle.devices.map(device => [
      device.id,
      device.initial ?? (['toggle', 'activate', 'plate', 'receiver'].includes(device.type) ? false : 0)
    ]));
    for (const mirror of network.mirrors) {
      states.set(mirror.deviceId, level.puzzle.devices.find(device => device.id === mirror.deviceId).target);
    }
    const system = new LightBeamSystem();
    system.configure(network, level.platforms);
    const aligned = system.update(states);
    assert.deepEqual(
      aligned.receivers.map(receiver => receiver.active),
      network.receivers.map(() => true),
      `${level.id} should illuminate each prism at target mirror states`
    );
  }
});


const refractedNetwork = {
  maxBounces: 2,
  sources: [{ id: 'white-lamp', x: 0, y: 0, direction: { x: 1, y: 0 }, maxDistance: 500 }],
  prisms: [{
    id: 'ice-prism', x: 100, y: 0, radius: 12,
    outputs: [
      { angle: -0.25, color: '#62e7ff', intensity: 0.6 },
      { angle: 0.25, color: '#ffb45e', intensity: 0.4 }
    ]
  }],
  receivers: [
    { id: 'cyan-receiver', x: 260, y: -42, radius: 18, color: '#62e7ff' },
    { id: 'amber-receiver', x: 260, y: 42, radius: 18, color: '#ffb45e' }
  ]
};

test('a refraction prism deterministically splits a beam into coloured branches', () => {
  const result = traceLightNetwork(refractedNetwork, new Map());
  assert.equal(result.segments[0].hitType, 'prism');
  assert.equal(result.segments[0].hitId, 'ice-prism');
  assert.equal(result.receivers.map(receiver => receiver.active).filter(Boolean).length, 2);
  assert.deepEqual(result.segments.filter(segment => segment.hitType === 'receiver').map(segment => segment.color).sort(), ['#62e7ff', '#ffb45e']);
  assert.deepEqual(result.segments.filter(segment => segment.hitType === 'receiver').map(segment => segment.intensity).sort(), [0.4, 0.6]);
});

test('a colour-specific receiver rejects the wrong refracted wavelength', () => {
  const network = {
    ...refractedNetwork,
    receivers: [
      { id: 'cyan-receiver', x: 260, y: -42, radius: 18, color: '#62e7ff' },
      { id: 'amber-only', x: 260, y: 42, radius: 18, color: '#bd8cff' }
    ]
  };
  const result = traceLightNetwork(network, new Map());
  assert.deepEqual(result.receivers.map(receiver => receiver.active), [true, false]);
});

test('solid geometry occludes refracted branches and prism output remains bounded', () => {
  const wall = { id: 'ice-wall', x: 180, y: -100, w: 12, h: 200 };
  const result = traceLightNetwork(refractedNetwork, new Map(), [wall]);
  assert.equal(result.receivers.some(receiver => receiver.active), false);
  assert.ok(result.segments.every(segment => segment.hitType === 'prism' || segment.hitType === 'obstacle'));
  const capped = traceLightNetwork({ ...refractedNetwork, maxSegments: 2 }, new Map());
  assert.ok(capped.segments.length <= 2);
});


test('Arctic Ice Shelf tutorial and capstone route both authored wavelengths through real platforms', () => {
  for (const number of [13, 15]) {
    const level = createLevel(number);
    const network = level.puzzle.lightNetwork;
    assert.equal(network.prisms.length, 1, `level ${number} authors one refraction prism`);
    assert.equal(network.prisms[0].outputs.length, 2);
    const states = new Map(level.puzzle.devices.map(device => [
      device.id,
      device.initial ?? (['toggle', 'activate', 'plate', 'receiver'].includes(device.type) ? false : 0)
    ]));
    for (const mirror of network.mirrors) {
      states.set(mirror.deviceId, level.puzzle.devices.find(device => device.id === mirror.deviceId).target);
    }
    const result = traceLightNetwork(network, states, level.platforms);
    assert.deepEqual(result.receivers.map(receiver => receiver.active), network.receivers.map(() => true));
    assert.deepEqual(new Set(result.receivers.map(receiver => receiver.color).filter(Boolean)), new Set(['#62e7ff', '#ffb45e']));
  }
});


test('Drifting Ice optional refraction challenge splits cyan and amber beams after mirror alignment', () => {
  const level = createLevel(14);
  const network = level.puzzle.lightNetwork;
  assert.ok(network, 'Level 14 authors a separate optional refraction network');
  assert.equal(level.puzzle.required.some(item =>
    ['refraction-mirror', 'ice-cyan-receiver', 'ice-amber-receiver'].includes(item.deviceId)
  ), false, 'the side challenge is not part of mandatory floe progression');

  const states = new Map(level.puzzle.devices.map(device => [
    device.id,
    device.initial ?? (['toggle', 'activate', 'plate', 'receiver'].includes(device.type) ? false : 0)
  ]));
  const system = new LightBeamSystem();
  system.configure(network, level.platforms);

  let result = system.update(states);
  assert.deepEqual(result.receivers.map(receiver => receiver.active), [false, false],
    'the optional mirror starts misaligned and both colour receivers stay dark');

  states.set('refraction-mirror', 1);
  result = system.update(states);
  assert.deepEqual(result.receivers.map(receiver => receiver.active), [true, true],
    'the prism sends cyan and amber branches to their matching receivers');
  assert.deepEqual(result.segments.filter(segment => segment.hitType === 'receiver').map(segment => segment.color),
    ['#62e7ff', '#ffb45e']);
});


test('colour-specific receivers render distinct shape cues as well as their colours', () => {
  const system = new LightBeamSystem();
  system.configure({
    sources: [],
    receivers: [
      { id: 'cyan', x: 30, y: 30, radius: 18, color: '#62e7ff' },
      { id: 'amber', x: 80, y: 30, radius: 18, color: '#ffb45e' }
    ]
  });
  const lineToCalls = [];
  const ctx = {
    save() {}, restore() {}, beginPath() {}, fill() {}, stroke() {}, closePath() {},
    arc() {}, moveTo() {},
    lineTo(x, y) { lineToCalls.push([x, y]); }
  };
  system.render(ctx);
  assert.equal(lineToCalls.length, 6,
    'cyan has three bar strokes and amber has a closed four-sided diamond');
});
