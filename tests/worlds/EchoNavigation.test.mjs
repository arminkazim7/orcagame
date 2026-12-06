import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

function createHarness(config) {
  const events = [];
  const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzle.start(config);
  const controls = { sonar: false, interact: false, isDown(action) { return this[action] === true; } };
  const player = { x: 0, y: 0, width: 30, height: 24 };
  const tick = () => puzzle.update(1 / 60, [{ index: 0, player, input: controls }]);
  return { puzzle, events, controls, player, tick };
}

test('sonar produces distinct sharp, resonant and damped acoustic signatures', () => {
  const h = createHarness({
    id: 'echo-material-test',
    sonarRange: 500,
    devices: [],
    echoSurfaces: [
      { id: 'stone', x: 80, y: 0, w: 30, h: 30, material: 'stone' },
      { id: 'hollow', x: 140, y: 0, w: 30, h: 30, material: 'hollow' },
      { id: 'absorber', x: 220, y: 0, w: 30, h: 30, material: 'absorbing' }
    ]
  });
  h.tick();
  h.controls.sonar = true;
  h.tick();
  assert.deepEqual(new Set(h.puzzle.echoTraces.map(trace => trace.signature)), new Set(['sharp', 'ring', 'damped']));
  const pulse = h.events.find(event => event.name === 'puzzle.sonar');
  assert.equal(pulse.payload.echoes, 3);
});

test('absorbing rock blocks a relay until the resonant crystal is moved around it', () => {
  const h = createHarness({
    id: 'echo-relay-test',
    sonarRange: 240,
    devices: [
      {
        id: 'crystal', type: 'move', x: 120, y: 12, label: 'Resonant crystal',
        pushable: true, resonant: true, positions: 2,
        stops: [{ x: 120, y: 12 }, { x: 160, y: 60 }]
      },
      { id: 'receiver', type: 'activate', x: 260, y: 12, label: 'Remote receiver', hidden: true }
    ],
    echoSurfaces: [{ id: 'wall', x: 185, y: 0, w: 15, h: 40, material: 'absorbing' }],
    echoRelays: [{ id: 'crystal-link', deviceId: 'crystal', receiverIds: ['receiver'], range: 240 }]
  });
  h.tick();
  h.controls.sonar = true;
  h.tick();
  assert.equal(h.puzzle.devices.find(item => item.id === 'receiver').revealMs, 0);
  h.controls.sonar = false;
  h.tick();
  h.puzzle.objectPositions.set('crystal', { x: 160, y: 60 });
  h.controls.sonar = true;
  h.tick();
  assert.ok(h.puzzle.devices.find(item => item.id === 'receiver').revealMs > 0);
  assert.ok(h.events.some(event => event.name === 'puzzle.sonar' && event.payload.relayed === 1));
  assert.ok(h.puzzle.echoTraces.some(trace => trace.signature === 'relay'));
});

test('echo relay definitions require a marked resonant pushable and real receivers', () => {
  assert.throws(() => {
    const puzzle = new PuzzleSystem();
    puzzle.start({
      id: 'invalid-relay',
      devices: [
        { id: 'stone', type: 'move', x: 0, y: 0, pushable: true },
        { id: 'receiver', type: 'activate', x: 100, y: 0 }
      ],
      echoRelays: [{ id: 'bad-link', deviceId: 'stone', receiverIds: ['receiver'] }]
    });
  }, /Invalid echo relay definition/);
});

test('acoustic surface definitions reject unsupported materials and invalid bounds', () => {
  assert.throws(() => {
    const puzzle = new PuzzleSystem();
    puzzle.start({
      id: 'invalid-acoustic-surface',
      devices: [],
      echoSurfaces: [{ id: 'unknown', x: 0, y: 0, w: 20, h: 20, material: 'glass' }]
    });
  }, /Invalid acoustic surface definition/);
});

test('Deep Sea Trench levels author valid acoustic surfaces and relay receivers', () => {
  for (const number of [7, 8, 9]) {
    const config = PUZZLE_LEVELS[number];
    const puzzle = new PuzzleSystem();
    assert.doesNotThrow(() => puzzle.start(config), `level ${number} acoustic data should validate`);
    for (const relay of config.echoRelays ?? []) {
      assert.ok(config.devices.some(item => item.id === relay.deviceId && item.pushable && item.resonant));
      for (const receiverId of relay.receiverIds) {
        assert.ok(config.devices.some(item => item.id === receiverId));
      }
    }
  }
});

test('pre-echo campaign saves remain loadable after optional relay crystals are added', () => {
  const config = PUZZLE_LEVELS[7];
  const oldSnapshot = {
    id: config.id,
    states: { 'mouth-beacon': true, 'gallery-beacon': true, 'vault-beacon': true },
    objects: {},
    phases: {},
    plateHoldTimes: {},
    sequenceProgress: 0,
    completed: true
  };
  const puzzle = new PuzzleSystem();
  puzzle.start(config);
  assert.equal(puzzle.restore(oldSnapshot), true);
  assert.equal(puzzle.states.get('resonant-crystal'), 0);
  assert.deepEqual(puzzle.objectPositions.get('resonant-crystal'), { x: 1700, y: 445 });
  assert.equal(puzzle.isComplete(), true, 'a previously completed save stays completed');
});

test('Rift Below reveals its hidden current anchor only after the crystal clears the sound wall', () => {
  const h = createHarness(PUZZLE_LEVELS[9]);
  h.player.x = 1785;
  h.player.y = 323;
  h.tick();
  h.controls.sonar = true;
  h.tick();
  const receiver = h.puzzle.devices.find(item => item.id === 'current-anchor');
  assert.equal(receiver.revealMs, 0, 'the initial relay path is occluded');
  h.controls.sonar = false;
  h.tick();
  h.puzzle.objectPositions.set('rift-resonant-crystal', { x: 1920, y: 455 });
  h.controls.sonar = true;
  h.tick();
  assert.ok(receiver.revealMs > 0, 'the lower relay path reveals the hidden anchor');
});


test('echo authoring limits reject oversized surface and relay graphs', () => {
  const surfaces = Array.from({ length: 65 }, (_, index) => ({
    id: `surface-${index}`, x: index * 30, y: 0, w: 20, h: 20, material: 'stone'
  }));
  assert.throws(() => new PuzzleSystem().start({ id: 'too-many-surfaces', devices: [], echoSurfaces: surfaces }), /Invalid acoustic surface definition/);

  const devices = [
    { id: 'crystal', type: 'move', x: 0, y: 0, pushable: true, resonant: true },
    ...Array.from({ length: 9 }, (_, index) => ({ id: `receiver-${index}`, type: 'activate', x: 100 + index * 20, y: 0 }))
  ];
  assert.throws(() => new PuzzleSystem().start({
    id: 'too-many-relay-targets', devices,
    echoRelays: [{ id: 'relay', deviceId: 'crystal', receiverIds: devices.slice(1).map(item => item.id) }]
  }), /Invalid echo relay definition/);
});

test('sonar trace rendering buffer stays bounded during rapid repeated pulses', () => {
  const h = createHarness({
    id: 'echo-trace-cap',
    sonarRange: 500,
    devices: [],
    echoSurfaces: [{ id: 'stone', x: 80, y: 0, w: 30, h: 30, material: 'stone' }]
  });
  for (let index = 0; index < 300; index += 1) {
    h.controls.sonar = true;
    h.puzzle.update(0, [{ index: 0, player: h.player, input: h.controls }]);
    h.controls.sonar = false;
    h.puzzle.update(0, [{ index: 0, player: h.player, input: h.controls }]);
  }
  assert.equal(h.puzzle.echoTraces.length, 256);
});


test('co-op players can pulse sonar independently in the same update', () => {
  const events = [];
  const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzle.start({
    id: 'echo-coop-sonar',
    sonarRange: 500,
    devices: [],
    echoSurfaces: [
      { id: 'west-stone', x: 80, y: 0, w: 30, h: 30, material: 'stone' },
      { id: 'east-hollow', x: 380, y: 0, w: 30, h: 30, material: 'hollow' }
    ]
  });
  const firstInput = { sonar: false, isDown(action) { return this[action] === true; } };
  const secondInput = { sonar: false, isDown(action) { return this[action] === true; } };
  const firstPlayer = { x: 0, y: 0, width: 30, height: 24 };
  const secondPlayer = { x: 300, y: 0, width: 30, height: 24 };
  const actors = [
    { index: 0, player: firstPlayer, input: firstInput },
    { index: 1, player: secondPlayer, input: secondInput }
  ];

  puzzle.update(1 / 60, actors);
  firstInput.sonar = true;
  secondInput.sonar = true;
  puzzle.update(1 / 60, actors);

  const pulses = events.filter(event => event.name === 'puzzle.sonar');
  assert.equal(pulses.length, 2);
  assert.deepEqual(new Set(pulses.map(event => event.payload.x)), new Set([15, 315]));
  assert.ok(puzzle.echoTraces.some(trace => trace.x1 === 15));
  assert.ok(puzzle.echoTraces.some(trace => trace.x1 === 315));
});



test('co-op sonar edge tracking stays independent across releases and actor reordering', () => {
  const events = [];
  const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzle.start({ id: 'echo-coop-sonar-edges', devices: [] });
  const firstInput = { sonar: false, isDown(action) { return this[action] === true; } };
  const secondInput = { sonar: false, isDown(action) { return this[action] === true; } };
  const actors = [
    { index: 0, player: { x: 0, y: 0, width: 30, height: 24 }, input: firstInput },
    { index: 1, player: { x: 300, y: 0, width: 30, height: 24 }, input: secondInput }
  ];

  puzzle.update(1 / 60, actors);
  firstInput.sonar = true;
  secondInput.sonar = true;
  puzzle.update(1 / 60, actors);
  firstInput.sonar = false;
  puzzle.update(1 / 60, [...actors].reverse());
  firstInput.sonar = true;
  puzzle.update(1 / 60, [...actors].reverse());

  const pulses = events.filter(event => event.name === 'puzzle.sonar');
  assert.equal(pulses.length, 3, 'only the player who released and re-pressed sonar should pulse again');
  assert.deepEqual(pulses.map(event => event.payload.x), [15, 315, 15]);
});

test('authored Deep Sea Trench levels preserve independent same-frame co-op sonar pulses', () => {
  for (const number of [7, 8, 9]) {
    const events = [];
    const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
    puzzle.start(PUZZLE_LEVELS[number]);
    const inputs = [0, 1].map(() => ({ sonar: false, isDown(action) { return this[action] === true; } }));
    const players = [
      { x: 120, y: 330, width: 30, height: 24 },
      { x: 4380, y: 330, width: 30, height: 24 }
    ];
    const actors = players.map((player, index) => ({ index, player, input: inputs[index] }));

    puzzle.update(1 / 60, actors);
    for (const input of inputs) input.sonar = true;
    puzzle.update(1 / 60, actors);

    const pulses = events.filter(event => event.name === 'puzzle.sonar');
    assert.equal(pulses.length, 2, `level ${number} should emit one pulse per player`);
    assert.deepEqual(
      new Set(pulses.map(event => event.payload.x)),
      new Set(players.map(player => player.x + player.width / 2)),
      `level ${number} should preserve each player's sonar origin`
    );
  }
});


test('echo relay range is enforced independently on both relay legs', () => {
  const makeRelayHarness = (crystalX, receiverX) => createHarness({
    id: 'echo-relay-range',
    sonarRange: 500,
    devices: [
      { id: 'crystal', type: 'move', x: crystalX, y: 12, label: 'Resonant crystal', pushable: true, resonant: true },
      { id: 'receiver', type: 'activate', x: receiverX, y: 12, label: 'Remote receiver', hidden: true }
    ],
    echoRelays: [{ id: 'bounded-link', deviceId: 'crystal', receiverIds: ['receiver'], range: 110 }]
  });

  const destinationTooFar = makeRelayHarness(120, 260);
  destinationTooFar.tick();
  destinationTooFar.controls.sonar = true;
  destinationTooFar.tick();
  assert.equal(destinationTooFar.puzzle.devices.find(item => item.id === 'receiver').revealMs, 0,
    'a receiver outside the crystal-to-receiver range must remain hidden');

  const sourceTooFar = makeRelayHarness(180, 220);
  sourceTooFar.tick();
  sourceTooFar.controls.sonar = true;
  sourceTooFar.tick();
  assert.equal(sourceTooFar.puzzle.devices.find(item => item.id === 'receiver').revealMs, 0,
    'a crystal outside the sonar-to-crystal range must not relay the pulse');
});
