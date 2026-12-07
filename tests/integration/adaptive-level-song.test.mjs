import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

class FakeParam {
  constructor() { this.value = 0; this.events = []; }
  setValueAtTime(value, time) { this.value = value; this.events.push(['set', value, time]); }
  setTargetAtTime(value, time, constant) { this.value = value; this.events.push(['target', value, time, constant]); }
  exponentialRampToValueAtTime(value, time) { this.value = value; this.events.push(['ramp', value, time]); }
}
class FakeNode {
  constructor() { this.gain = new FakeParam(); this.frequency = new FakeParam(); this.pan = new FakeParam(); this.connections = []; }
  connect(node) { this.connections.push(node); }
  disconnect() { this.disconnected = true; }
  start(time) { this.startedAt = time; }
  stop(time) { this.stoppedAt = time; }
}
class FakeAudioContext {
  constructor() { this.state = 'suspended'; this.currentTime = 1; this.destination = {}; this.nodes = []; }
  createGain() { const node = new FakeNode(); this.nodes.push(node); return node; }
  createOscillator() { const node = new FakeNode(); this.nodes.push(node); return node; }
  createStereoPanner() { const node = new FakeNode(); this.nodes.push(node); return node; }
  async resume() { this.state = 'running'; }
  async suspend() { this.state = 'suspended'; }
  async close() { this.state = 'closed'; }
}

test('adaptive Coral Coast music follows puzzle events and reconstructs from restored device state', async () => {
  const previousAudioContext = globalThis.AudioContext;
  globalThis.AudioContext = FakeAudioContext;
  const game = createGameRuntime();
  try {
    await game.unlockAudio();
    game.events.emit('level.started', { level: 1 });
    assert.equal(game.audio.levelMotif.level, 1);
    assert.equal(game.audio.levelMotif.solved.size, 0);

    game.events.emit('puzzle.deviceChanged', { puzzleId: 'living-reef', deviceId: 'outer-bud', state: true });
    game.events.emit('puzzle.deviceChanged', { puzzleId: 'living-reef', deviceId: 'bubble-vent', state: true });
    assert.deepEqual([...game.audio.levelMotif.solved], ['outer-bud', 'bubble-vent']);

    game.events.emit('puzzle.stateRestored', {
      level: 1,
      states: { 'outer-bud': true, 'bubble-vent': true, 'shell-organism': true }
    });
    assert.deepEqual([...game.audio.levelMotif.solved], ['outer-bud', 'bubble-vent', 'shell-organism']);

    game.events.emit('puzzle.completed', { puzzleId: 'living-reef' });
    assert.equal(game.audio.levelMotif.completed, true);

    game.events.emit('level.started', { level: 2 });
    game.events.emit('puzzle.deviceChanged', { puzzleId: 'anemone-gardens', deviceId: 'garden-shell-weight', state: true });
    assert.equal(game.audio.levelMotif.solved.size, 0, 'movable devices do not add a note before reaching their target');
    game.events.emit('puzzle.deviceChanged', { puzzleId: 'anemone-gardens', deviceId: 'garden-shell-weight', state: 2 });
    assert.deepEqual([...game.audio.levelMotif.solved], ['garden-shell-weight'], 'the authored target value activates its note');

    game.events.emit('level.started', { level: 4 });
    assert.equal(game.audio.levelMotif, null, 'non-Coral levels clear the Coral motif');
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});


test('adaptive motif removes moved devices, ignores bonus levels and restores completion state', async () => {
  const previousAudioContext = globalThis.AudioContext;
  globalThis.AudioContext = FakeAudioContext;
  const game = createGameRuntime();
  try {
    await game.unlockAudio();
    game.events.emit('level.started', { level: 2 });
    game.events.emit('puzzle.deviceChanged', {
      puzzleId: 'anemone-gardens', deviceId: 'garden-shell-weight', state: 2
    });
    assert.deepEqual([...game.audio.levelMotif.solved], ['garden-shell-weight']);
    game.events.emit('puzzle.deviceChanged', {
      puzzleId: 'anemone-gardens', deviceId: 'garden-shell-weight', state: 1
    });
    assert.equal(game.audio.levelMotif.solved.size, 0,
      'moving a required object away from its target removes its motif note');

    const states = {
      'blue-anemone': true,
      'crosscurrent-anemone': true,
      'hollow-anemone': true,
      'garden-shell-weight': 2,
      'shell-plate': true,
      'garden-lantern': true
    };
    game.events.emit('puzzle.stateRestored', { level: 2, states, completed: true });
    assert.equal(game.audio.levelMotif.solved.size, 6);
    assert.equal(game.audio.levelMotif.completed, true);
    assert.equal(game.audio.levelMotif.cadencePlayed, true,
      'loading an already completed puzzle does not replay its cadence');

    game.events.emit('level.started', { level: 3, bonus: true, bonusIndex: 1 });
    assert.equal(game.audio.levelMotif, null,
      'bonus stages do not inherit a regular Coral Coast motif');
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});


test('actual portable-save restore rebuilds numeric motif targets and completion state', async () => {
  const previousAudioContext = globalThis.AudioContext;
  globalThis.AudioContext = FakeAudioContext;
  const game = createGameRuntime();
  try {
    await game.unlockAudio();
    game.progression.unlockAllLevels();
    game.startLevel(2);
    const states = {
      'blue-anemone': true,
      'crosscurrent-anemone': true,
      'hollow-anemone': true,
      'garden-shell-weight': 2,
      'shell-plate': true,
      'garden-lantern': true
    };
    for (const [id, value] of Object.entries(states)) game.world.puzzles.states.set(id, value);
    game.world.puzzles.completed = true;
    const save = game.saves.createSave();
    const result = await game.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true);
    assert.equal(game.audio.levelMotif.level, 2);
    assert.equal(game.audio.levelMotif.solved.size, 6);
    assert.equal(game.audio.levelMotif.completed, true);
    assert.equal(game.audio.levelMotif.cadencePlayed, true,
      'restoring a completed puzzle does not replay the resolution cadence');
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});
