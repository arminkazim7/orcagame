import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { LEVEL_MOTIFS, BONUS_MOTIFS, getMotifDefinition } from '../../src/audio/level-motifs.js';
import { BONUS_PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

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
    game.events.emit('puzzle.deviceChanged', { puzzleId: 'anemone-gardens', deviceId: 'garden-shell-weight', state: 1 });
    assert.equal(game.audio.levelMotif.solved.size, 0, 'moving a required object away from its target removes its note');
    game.events.emit('puzzle.stateRestored', {
      level: 2,
      states: { 'blue-anemone': true, 'crosscurrent-anemone': true, 'hollow-anemone': true,
        'garden-shell-weight': 2, 'shell-plate': true, 'garden-lantern': true },
      completed: true
    });
    assert.equal(game.audio.levelMotif.completed, true);
    assert.equal(game.audio.levelMotif.cadencePlayed, true, 'restoring a completed puzzle does not replay the cadence');

    game.events.emit('level.started', { level: 4 });
    assert.equal(game.audio.levelMotif.level, 4, 'later campaign levels activate their authored motif');
    const laterNote = LEVEL_MOTIFS[4].notes[0];
    game.events.emit('puzzle.deviceChanged', {
      puzzleId: LEVEL_MOTIFS[4].puzzleId,
      deviceId: laterNote.deviceId,
      state: laterNote.value
    });
    assert.deepEqual([...game.audio.levelMotif.solved], [laterNote.deviceId]);
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});


test('each Echo Trial plays its own adaptive remix and restores its puzzle progress', async () => {
  const previousAudioContext = globalThis.AudioContext;
  globalThis.AudioContext = FakeAudioContext;
  const game = createGameRuntime();
  try {
    await game.unlockAudio();
    for (let index = 1; index <= 7; index += 1) {
      const motif = BONUS_MOTIFS[index];
      assert.ok(motif, `Echo ${index} has an authored motif`);
      assert.equal(motif.notes.length, BONUS_PUZZLE_LEVELS[index].required.length);
      game.events.emit('level.started', { level: index * 3, bonus: true, bonusIndex: index });
      assert.equal(game.audio.currentTrack, `echo-${index}`);
      assert.equal(game.audio.levelMotif.level, `echo-${index}`);
      assert.equal(getMotifDefinition(`echo-${index}`).puzzleId, motif.puzzleId);
      const note = motif.notes[0];
      game.events.emit('puzzle.deviceChanged', { puzzleId: motif.puzzleId, deviceId: note.deviceId, state: note.value });
      assert.deepEqual([...game.audio.levelMotif.solved], [note.deviceId]);
      assert.ok(game.audio.context.nodes.some(node => node.frequency.value === note.frequency),
        `Echo ${index} schedules its adaptive note over the Echo music`);
      game.events.emit('puzzle.completed', { puzzleId: motif.puzzleId });
      assert.equal(game.audio.levelMotif.completed, true);
      game.events.emit('puzzle.stateRestored', {
        level: index * 3, bonusIndex: index, states: { [note.deviceId]: note.value }, completed: true
      });
      assert.equal(game.audio.levelMotif.completed, true);
      assert.equal(game.audio.levelMotif.cadencePlayed, true);
    }
    game.events.emit('level.started', { level: 21, finalStage: true });
    assert.equal(game.audio.levelMotif, null, 'Convergence does not reuse the final Echo motif');
  } finally {
    game.dispose();
    if (previousAudioContext === undefined) delete globalThis.AudioContext;
    else globalThis.AudioContext = previousAudioContext;
  }
});
