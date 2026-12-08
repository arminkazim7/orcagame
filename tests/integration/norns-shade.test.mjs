import test from 'node:test';
import assert from 'node:assert/strict';
import { NornsShadeSystem } from '../../src/worlds/NornsShadeSystem.js';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';
import { createGameRuntime } from '../../src/main.js';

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


test('runtime binds independent solo and co-op shade controls and restores both player traces', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.setPlayerCount(2);
    game.startLevel(19);
    game.world.fallRecoveryMs = 10000;
    game.player.x = 120; game.player.y = 160;
    game.player2.x = 260; game.player2.y = 160;

    const step = () => game.world.update(0.05, game.state, game.events, game.input);
    const setBoth = (action, pressed) => {
      game.input.setControl(action, pressed);
      game.input2.setControl(action, pressed);
    };

    setBoth('shadeRecord', true);
    step();
    setBoth('shadeRecord', false);
    for (let frame = 0; frame < 5; frame += 1) step();
    setBoth('shadeRecord', true);
    step();
    setBoth('shadeRecord', false);

    assert.equal(game.world.shades[0].hasTrace, true, 'player 1 records through its own input slot');
    assert.equal(game.world.shades[1].hasTrace, true, 'player 2 records through its own input slot');
    assert.notDeepEqual(game.world.shades[0].frames, game.world.shades[1].frames,
      'each player stores their own world-space movement');

    setBoth('shadePlay', true);
    step();
    setBoth('shadePlay', false);
    assert.equal(game.world.shades[0].isPlaying, true);
    assert.equal(game.world.shades[1].isPlaying, true);

    const save = game.saves.createSave();
    assert.equal(save.gameplayState.world.shadeTraces.length, 2);
    game.world.shades[0].clear();
    game.world.shades[1].clear();
    const restored = await game.saves.loadSave(JSON.stringify(save));
    assert.equal(restored.loaded, true, restored.errors?.join('; '));
    assert.equal(game.world.shades[0].isPlaying, true, 'player 1 playback restarts after restore');
    assert.equal(game.world.shades[1].isPlaying, true, 'player 2 playback restarts after restore');

    const legacySave = game.saves.createSave();
    delete legacySave.gameplayState.world.shadeTraces;
    const legacyRestored = await game.saves.loadSave(JSON.stringify(legacySave));
    assert.equal(legacyRestored.loaded, true, legacyRestored.errors?.join('; '));
    assert.equal(game.world.shades[0].hasTrace, false, 'legacy saves without shade data remain loadable');
    assert.equal(game.world.shades[1].hasTrace, false, 'legacy co-op saves start without stale shades');
  } finally {
    game.dispose();
  }
});

test('invalid saved shade interactions are rejected before active level state changes', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(19);
    const save = game.saves.createSave();
    const trace = {
      version: 1,
      frames: [
        { t: 0, x: 10, y: 10, w: 40, h: 20, interactDeviceId: null },
        { t: 50, x: 20, y: 10, w: 40, h: 20, interactDeviceId: 'not-allowlisted' }
      ]
    };
    save.gameplayState.world.shadeTraces = [trace];
    const before = game.world.level.number;
    const result = game.saves.applySave(save);
    assert.equal(result.applied, false);
    assert.equal(game.world.level.number, before);
    assert.equal(game.world.shades[0].hasTrace, false);
  } finally {
    game.dispose();
  }
});


test('real Level 19 input records and replays the authored memory sigil activation', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(19);
    game.world.fallRecoveryMs = 10000;
    game.player.x = 1096;
    game.player.y = 225;
    game.world.puzzles.states.set('shore-rune', true);
    game.world.puzzles.deviceById.get('shade-memory-sigil').revealMs = 5000;

    const step = () => game.world.update(0.05, game.state, game.events, game.input);
    game.input.setControl('shadeRecord', true);
    step();
    game.input.setControl('shadeRecord', false);
    step();

    game.input.setControl('interact', true);
    step();
    game.input.setControl('interact', false);
    step();

    assert.equal(game.world.puzzles.states.get('shade-memory-sigil'), true,
      'the live player activates the sigil while recording');
    assert.ok(game.world.shades[0].frames.some(frame =>
      frame.interactDeviceId === 'shade-memory-sigil'),
    'the actual puzzle interaction is captured in the trace');

    game.input.setControl('shadeRecord', true);
    step();
    game.input.setControl('shadeRecord', false);
    game.world.puzzles.states.set('shade-memory-sigil', false);

    game.input.setControl('shadePlay', true);
    step();
    game.input.setControl('shadePlay', false);
    for (let frame = 0; frame < 3; frame += 1) step();
    assert.equal(game.world.puzzles.states.get('shade-memory-sigil'), true,
      'playback reactivates the allowlisted sigil through PuzzleSystem');
    assert.ok(game.world.shades[0].actor, 'the completed echo remains available as a shade actor');
  } finally {
    game.dispose();
  }
});


test('level transitions and returning to the menu clear live Norn shade actors', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(19);
    const shade = game.world.shades[0];
    shade.startRecording(swimmer(100));
    shade.record(0.05, swimmer(120));
    shade.stopRecording();
    shade.startPlayback();
    assert.ok(shade.actor);

    game.startLevel(18);
    assert.equal(game.world.shadesEnabled, false);
    assert.equal(shade.actor, null);
    assert.equal(shade.hasTrace, false);

    game.startLevel(19);
    shade.startRecording(swimmer(100));
    shade.record(0.05, swimmer(120));
    shade.stopRecording();
    shade.startPlayback();
    game.world.stop();
    assert.equal(shade.actor, null);
    assert.equal(shade.hasTrace, false);
  } finally {
    game.dispose();
  }
});
