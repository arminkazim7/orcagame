import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';
import { createLevel } from '../../src/worlds/levels.js';

function chamberConfig(overrides = {}) {
  const config = {
    id: 'acoustic-memory-test',
    sonarRange: 760,
    devices: [{
      id: 'memory-cache', type: 'activate', x: 550, y: 120,
      label: 'Forgotten cache', hidden: true, memoryLocked: true, optionalOnRestore: true
    }],
    echoSurfaces: [
      { id: 'memory-west-stone', x: 120, y: 80, w: 30, h: 30, material: 'stone' },
      { id: 'memory-east-hollow', x: 480, y: 80, w: 30, h: 30, material: 'hollow' }
    ],
    acousticMemory: {
      id: 'test-memory',
      bounds: { x: 0, y: 0, w: 600, h: 240 },
      console: { x: 300, y: 120, radius: 112 },
      maxPulses: 3,
      maxEchoesPerPulse: 8,
      replayIntervalMs: 300,
      solution: {
        revealDeviceId: 'memory-cache',
        requiredSurfaceIds: ['memory-west-stone', 'memory-east-hollow'],
        minPulses: 2,
        minDistinctOrigins: 2,
        minOriginSeparation: 220,
        revealMs: 9000
      }
    },
    ...overrides
  };
  return config;
}

function harness(config = chamberConfig()) {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const controls = {
    sonar: false, interact: false,
    isDown(action) { return this[action] === true; }
  };
  const player = { x: 80, y: 80, vx: 0, vy: 0, width: 30, height: 24 };
  const actor = { index: 0, player, input: controls };
  const tick = (count = 1) => {
    for (let i = 0; i < count; i += 1) puzzles.update(1 / 60, [actor]);
  };
  return { puzzles, events, controls, player, actor, tick };
}

function pulse(h, x, y = 80) {
  h.controls.sonar = false;
  h.tick();
  h.player.x = x;
  h.player.y = y;
  h.controls.sonar = true;
  h.tick();
  h.controls.sonar = false;
  h.tick();
}

function approachConsole(h) {
  h.player.x = 285;
  h.player.y = 100;
  h.controls.interact = true;
  h.tick();
  h.controls.interact = false;
  h.tick();
}

test('Level 7 authors the memory chamber as an optional cache outside its required objective', () => {
  const config = PUZZLE_LEVELS[7];
  const level = createLevel(7);
  assert.equal(config.acousticMemory.id, 'echo-cavern-memory');
  assert.equal(level.puzzle.acousticMemory.id, 'echo-cavern-memory');
  assert.ok(config.devices.some(device => device.id === 'memory-cache' &&
    device.hidden === true && device.memoryLocked === true && device.optionalOnRestore === true));
  assert.equal(config.required.some(item => item.deviceId === 'memory-cache'), false);
  assert.deepEqual(config.acousticMemory.solution.requiredSurfaceIds,
    ['memory-west-stone', 'memory-east-hollow']);
});

test('acoustic memory records world-space pulse origins, player slots and material echoes inside its bounds', () => {
  const h = harness();
  pulse(h, 80);
  const record = h.puzzles.acousticMemoryRecords[0];
  assert.equal(record.playerIndex, 0);
  assert.deepEqual({ x: record.x, y: record.y }, { x: 95, y: 92 });
  assert.deepEqual(record.echoes.map(echo => echo.surfaceId).sort(),
    ['memory-east-hollow', 'memory-west-stone']);
  assert.ok(record.echoes.some(echo => echo.signature === 'sharp'));
  assert.ok(record.echoes.some(echo => echo.signature === 'ring'));
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemoryRecorded').length, 1);
});

test('acoustic memory ignores pulses outside the authored chamber and bounds pulse/echo buffers', () => {
  const config = chamberConfig({
    acousticMemory: {
      ...chamberConfig().acousticMemory,
      maxPulses: 2,
      maxEchoesPerPulse: 1
    }
  });
  const h = harness(config);
  pulse(h, -70);
  assert.equal(h.puzzles.acousticMemoryRecords.length, 0);
  pulse(h, 80);
  pulse(h, 180);
  pulse(h, 350);
  assert.equal(h.puzzles.acousticMemoryRecords.length, 2);
  assert.deepEqual(h.puzzles.acousticMemoryRecords.map(record => record.x), [195, 365]);
  assert.ok(h.puzzles.acousticMemoryRecords.every(record => record.echoes.length <= 1));
});

test('ordinary sonar cannot reveal a memory-locked cache before the multi-position solution', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 350);
  assert.equal(h.puzzles.devices.find(device => device.id === 'memory-cache').revealMs, 0);
  assert.equal(h.puzzles.states.get('memory-cache'), false);
});

test('console playback replays saved traces in sequence and reveals the optional cache without activating it', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 350);
  approachConsole(h);
  assert.ok(h.puzzles.acousticMemoryPlayback);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemoryPlaybackStarted').length, 1);

  h.tick(150);
  const replayed = h.events.filter(event => event.name === 'puzzle.acousticMemoryPulseReplayed');
  assert.equal(replayed.length, 2);
  assert.deepEqual(replayed.map(event => event.payload.pulseIndex), [0, 1]);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemorySolved').length, 1);
  assert.ok(h.puzzles.devices.find(device => device.id === 'memory-cache').revealMs > 0);
  assert.equal(h.puzzles.states.get('memory-cache'), false, 'playback is informational and does not activate devices');
  assert.ok(h.puzzles.echoTraces.some(trace => trace.memoryReplay === true));
  assert.equal(h.puzzles.acousticMemoryPlayback, null);
});

test('revealed optional memory cache remains interactable after main puzzle completion', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 350);
  approachConsole(h);
  h.tick(150);
  assert.ok(h.puzzles.devices.find(device => device.id === 'memory-cache').revealMs > 0);

  h.puzzles.completed = true;
  h.player.x = 535;
  h.player.y = 108;
  h.controls.interact = true;
  h.tick();
  h.controls.interact = false;
  h.tick();
  assert.equal(h.puzzles.states.get('memory-cache'), true);
});

test('missing a required material return keeps the hidden cache locked', () => {
  const base = chamberConfig();
  const config = {
    ...base,
    echoSurfaces: [
      ...base.echoSurfaces,
      { id: 'memory-blocking-wall', x: 350, y: 0, w: 40, h: 240, material: 'absorbing' }
    ]
  };
  const h = harness(config);
  pulse(h, 80);
  pulse(h, 320);
  assert.ok(h.puzzles.acousticMemoryRecords.every(record =>
    !record.echoes.some(echo => echo.surfaceId === 'memory-east-hollow')));
  approachConsole(h);
  h.tick(150);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemorySolved').length, 0);
  assert.equal(h.puzzles.devices.find(device => device.id === 'memory-cache').revealMs, 0);
});

test('console refuses replay until its minimum pulse count is met', () => {
  const h = harness();
  pulse(h, 80);
  approachConsole(h);
  assert.equal(h.puzzles.acousticMemoryPlayback, null);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemoryPlaybackStarted').length, 0);
  assert.match(h.events.find(event => event.name === 'puzzle.hint').payload.message, /at least 2 sonar pulses/);
});

test('large updates never collapse several recorded pulses into one replay frame', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 200);
  pulse(h, 350);
  approachConsole(h);
  const replayEvents = () => h.events.filter(event => event.name === 'puzzle.acousticMemoryPulseReplayed');
  assert.equal(replayEvents().length, 1, 'the first pulse begins playback');
  h.puzzles.update(2, [h.actor]);
  assert.equal(replayEvents().length, 2, 'a long update emits only one additional pulse');
  h.puzzles.update(0.01, [h.actor]);
  assert.equal(replayEvents().length, 2, 'the next pulse still respects its replay interval');
  h.puzzles.update(0.7, [h.actor]);
  assert.equal(replayEvents().length, 3, 'the third pulse emits after the interval');
  assert.deepEqual(replayEvents().map(event => event.payload.pulseIndex), [0, 1, 2]);
});

test('recordings from one position do not solve the chamber', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 80);
  approachConsole(h);
  h.tick(150);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemorySolved').length, 0);
  assert.equal(h.puzzles.devices.find(device => device.id === 'memory-cache').revealMs, 0);
  const completed = h.events.find(event => event.name === 'puzzle.acousticMemoryPlaybackCompleted');
  assert.equal(completed.payload.solved, false);
});

test('co-op pulses share the chamber buffer but retain independent origins and player indices', () => {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(chamberConfig());
  const firstControls = { sonar: true, interact: false, isDown(action) { return this[action] === true; } };
  const secondControls = { sonar: false, interact: false, isDown(action) { return this[action] === true; } };
  const first = { index: 0, player: { x: 80, y: 80, width: 30, height: 24 }, input: firstControls };
  const second = { index: 1, player: { x: 350, y: 80, width: 30, height: 24 }, input: secondControls };
  puzzles.update(1 / 60, [first, second]);
  firstControls.sonar = false;
  secondControls.sonar = true;
  puzzles.update(1 / 60, [first, second]);
  assert.deepEqual(puzzles.acousticMemoryRecords.map(record => record.playerIndex), [0, 1]);
  assert.deepEqual(puzzles.acousticMemoryRecords.map(record => record.x), [95, 365]);
  assert.equal(events.filter(event => event.name === 'puzzle.acousticMemoryRecorded').length, 2);
});

test('pressing interact at the console cancels active playback without erasing recordings', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 350);
  h.player.x = 285; h.player.y = 100;
  h.controls.interact = true; h.tick();
  h.controls.interact = false; h.tick();
  assert.ok(h.puzzles.acousticMemoryPlayback);
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.acousticMemoryPlayback, null);
  assert.equal(h.puzzles.acousticMemoryRecords.length, 2);
  assert.equal(h.events.filter(event => event.name === 'puzzle.acousticMemoryPlaybackCancelled').length, 1);
  assert.equal(h.puzzles.echoTraces.some(trace => trace.memoryReplay === true), false);
});

test('recording and playback are transient and clear on validated puzzle restore', () => {
  const h = harness();
  pulse(h, 80);
  pulse(h, 350);
  const snapshot = h.puzzles.serialize();
  assert.equal(Object.hasOwn(snapshot, 'acousticMemoryRecords'), false);
  assert.equal(Object.hasOwn(snapshot, 'acousticMemoryPlayback'), false);
  h.player.x = 285; h.player.y = 100;
  h.controls.interact = true; h.tick();
  assert.ok(h.puzzles.acousticMemoryPlayback);
  h.puzzles.restore(snapshot);
  assert.deepEqual(h.puzzles.acousticMemoryRecords, []);
  assert.equal(h.puzzles.acousticMemoryPlayback, null);
  assert.deepEqual(h.puzzles.acousticMemoryWaves, []);
  assert.equal(h.puzzles.echoTraces.some(trace => trace.memoryReplay === true), false);
  assert.equal(h.puzzles.states.get('memory-cache'), false);
});

test('acoustic memory definitions reject invalid bounds, unknown surface ids and non-locked reveal targets', () => {
  const base = chamberConfig();
  const cases = [
    { ...base, acousticMemory: { ...base.acousticMemory, bounds: { x: 0, y: 0, w: 80, h: 80 } } },
    { ...base, acousticMemory: { ...base.acousticMemory, solution: { ...base.acousticMemory.solution, requiredSurfaceIds: ['missing-surface'] } } },
    { ...base, devices: [{ ...base.devices[0], memoryLocked: false }] }
  ];
  for (const config of cases) {
    assert.throws(() => new PuzzleSystem().start(config), /Invalid acoustic memory chamber/);
  }
});
