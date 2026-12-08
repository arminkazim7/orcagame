import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { createLevel, createBonusLevel } from '../../src/worlds/levels.js';

test('Hadal campaign levels author powered pressure domes and other realms remain unaffected', () => {
  for (const number of [16, 17, 18]) {
    const level = createLevel(number);
    assert.ok(level.pressureZone, `level ${number} has a crush-depth zone`);
    assert.equal(level.pressureZone.domes.length, 4);
    assert.ok(level.pressureZone.domes.every(dome => dome.x >= 0 && dome.x + dome.w <= level.width));
    assert.equal(level.pressureZone.domes[0].when, undefined, 'the entry dome is safe before any puzzle progress');
  }
  assert.equal(createLevel(15).pressureZone, undefined);
  assert.equal(createLevel(19).pressureZone, undefined);
  assert.equal(createBonusLevel(6).pressureZone, null);
});

test('world applies pressure exposure per player and honors powered puzzle domes', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.setPlayerCount(2);
    game.startLevel(16);
    game.world.encounters.clearEnemies();
    const [first, second] = game.world.players;
    first.x = 900; first.y = 260;
    second.x = 150; second.y = 260;
    game.world.update(1, game.state, game.events, game.input);
    assert.equal(game.world.pressureDepth.getPlayerState(0).exposure, 16);
    assert.equal(game.world.pressureDepth.getPlayerState(1).exposure, 0);
    game.world.puzzles.states.set('north-deflector', 2);
    const dome = game.world.level.pressureZone.domes.find(item => item.id === 'hadal-16-gallery-dome');
    assert.equal(game.world.pressureDepth.getPoweredDomes(item => !item.when ||
      game.world.puzzles.states.get(item.when.deviceId) === item.when.value).find(item => item.id === dome.id).powered, true);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});

test('pressure exposure survives restore, legacy snapshots default safely, and invalid state is rejected', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(16);
    game.world.encounters.clearEnemies();
    game.world.pressureDepth.update(0, { x: 900, y: 260, width: 48, height: 36 }, 2,
      dome => !dome.when || game.world.puzzles.states.get(dome.when.deviceId) === dome.when.value);
    const snapshot = game.world.serializeState();
    assert.equal(snapshot.pressureDepth.players[0].exposure, 32);
    game.world.restore(snapshot);
    assert.equal(game.world.pressureDepth.getPlayerState(0).exposure, 32);
    const legacy = { ...snapshot }; delete legacy.pressureDepth;
    game.world.restore(legacy);
    assert.equal(game.world.pressureDepth.getPlayerState(0), null);
    const invalid = { ...snapshot, pressureDepth: { version: 1, players: [{ playerIndex: 0, exposure: 999,
      graceRemainingMs: 0, damageCooldownMs: 0, warning: false }] } };
    assert.throws(() => game.world.restore(invalid), /Invalid pressure survival player state/);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});
