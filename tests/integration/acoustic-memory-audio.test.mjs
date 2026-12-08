import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

test('acoustic memory playback reuses sonar pings and sound-radar accessibility settings', () => {
  const game = createGameRuntime({ audioEnabled: true });
  const sounds = [];
  const pings = [];
  try {
    game.audio.playSound = soundId => { sounds.push(soundId); return true; };
    game.audio.playSonarPing = options => { pings.push(options); return true; };
    game.setPlayerCount(2);

    game.events.emit('puzzle.acousticMemoryPlaybackStarted', { memoryId: 'test-memory' });
    const first = game.player;
    const second = game.player2;
    first.x = 100;
    second.x = 700;
    game.events.emit('puzzle.acousticMemoryPulseReplayed', {
      playerIndex: 0, originX: first.x + first.width / 2 + 200, range: 400, echoCount: 2
    });
    game.events.emit('puzzle.acousticMemoryPulseReplayed', {
      playerIndex: 1, originX: second.x + second.width / 2 - 200, range: 400, echoCount: 1
    });

    assert.deepEqual(sounds, ['callResponse']);
    assert.equal(pings.length, 2);
    assert.ok(Math.abs(pings[0].pan - 0.5) < 0.001);
    assert.ok(Math.abs(pings[1].pan + 0.5) < 0.001);
    assert.equal(pings[0].intensity, 0.68);

    game.state.settings.soundRadarEnabled = false;
    game.events.emit('puzzle.acousticMemoryPulseReplayed', {
      playerIndex: 0, originX: first.x, range: 400, echoCount: 2
    });
    assert.equal(pings.length, 2, 'muting Sound Radar also suppresses replay pings');
    game.events.emit('puzzle.acousticMemorySolved', { memoryId: 'test-memory' });
    assert.deepEqual(sounds, ['callResponse', 'powerUp']);
  } finally {
    game.dispose();
  }
});
