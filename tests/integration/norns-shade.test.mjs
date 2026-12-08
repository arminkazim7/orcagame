import test from 'node:test';
import assert from 'node:assert/strict';
import { NornsShadeSystem } from '../../src/worlds/NornsShadeSystem.js';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

const swimmer = (x, y = 90) => ({ x, y, width: 40, height: 20 });

test('Level 19 authors an optional shade plate, safe cache switch and allowlisted echo sigil', () => {
  const puzzle = new PuzzleSystem();
  puzzle.start(PUZZLE_LEVELS[19]);
  assert.deepEqual(puzzle.config.shade.deviceIds, ['shade-memory-sigil']);
  assert.equal(puzzle.deviceById.get('shade-memory-plate').acceptShade, true);
  assert.equal(puzzle.deviceById.get('shade-memory-plate').acceptPlayer, false);
  assert.equal(puzzle.deviceById.get('shade-memory-plate').acceptPushable, false);
  assert.equal(puzzle.config.required.some(item => item.deviceId.startsWith('shade-')), false);
});

test('a recorded shade can hold the optional plate while a live player opens the cache', () => {
  const puzzle = new PuzzleSystem();
  puzzle.start({
    id: 'norns-shade-test',
    devices: [
      { id: 'memory-plate', type: 'plate', x: 100, y: 100, w: 100, h: 40, acceptPlayer: false, acceptShade: true },
      { id: 'memory-switch', type: 'activate', x: 300, y: 100, requiresDevices: [{ deviceId: 'memory-plate', value: true }] }
    ],
    required: [{ deviceId: 'memory-switch', value: true }]
  });
  const shade = new NornsShadeSystem();
  assert.equal(shade.startRecording(swimmer(80)), true);
  for (let frame = 0; frame < 12; frame += 1) shade.record(0.05, swimmer(80));
  assert.equal(shade.stopRecording(), true);
  assert.equal(shade.startPlayback(), true);
  while (shade.isPlaying) shade.update(0.1);
  assert.ok(shade.actor);

  const shadeActor = { index: -1, player: null, shadeActor: shade.actor, ownerIndex: 0 };
  puzzle.update(0.05, [shadeActor]);
  assert.equal(puzzle.states.get('memory-plate'), true);
  assert.deepEqual(puzzle.platePlayerOccupancy.get('memory-plate'), []);

  const player = swimmer(280, 90);
  const input = { interact: true, isDown(action) { return action === 'interact' && this.interact; } };
  puzzle.update(0.05, [{ index: 0, player, input }, shadeActor]);
  assert.equal(puzzle.states.get('memory-switch'), true);
});

test('shade replay rejects unapproved devices, unmet prerequisites and out-of-range activations', () => {
  const puzzle = new PuzzleSystem();
  puzzle.start({
    id: 'norns-shade-allowlist-test',
    shade: { deviceIds: ['approved-switch'] },
    devices: [
      { id: 'gate', type: 'activate', x: 100, y: 100 },
      { id: 'approved-switch', type: 'activate', x: 300, y: 100, shadeInteractable: true,
        requiresDevices: [{ deviceId: 'gate', value: true }] }
    ],
    required: [{ deviceId: 'approved-switch', value: true }]
  });
  assert.equal(puzzle.interactFromShade('approved-switch', swimmer(280, 90)), false);
  puzzle.states.set('gate', true);
  assert.equal(puzzle.interactFromShade('approved-switch', swimmer(900, 90)), false);
  assert.equal(puzzle.interactFromShade('gate', swimmer(80, 90)), false);
  assert.equal(puzzle.interactFromShade('approved-switch', swimmer(280, 90)), true);
  assert.equal(puzzle.states.get('approved-switch'), true);
});

test('normal player interactions emit the device ID needed for bounded trace recording', () => {
  const emitted = [];
  const events = { emit(type, payload) { emitted.push({ type, payload }); } };
  const puzzle = new PuzzleSystem(events);
  puzzle.start({
    id: 'norns-shade-recording-test',
    devices: [
      { id: 'memory-sigil', type: 'activate', x: 100, y: 100, shadeInteractable: true }
    ],
    shade: { deviceIds: ['memory-sigil'] },
    required: [{ deviceId: 'memory-sigil', value: true }]
  });
  const input = { interact: true, isDown(action) { return action === 'interact' && this.interact; } };
  puzzle.update(0.05, [{ index: 1, player: swimmer(80), input }]);
  const interaction = emitted.find(item => item.type === 'puzzle.deviceInteracted');
  assert.deepEqual(interaction?.payload, {
    puzzleId: 'norns-shade-recording-test', deviceId: 'memory-sigil', playerIndex: 1
  });
  assert.equal(puzzle.states.get('memory-sigil'), true);
});
