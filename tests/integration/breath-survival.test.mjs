import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { createLevel, createBonusLevel } from '../../src/worlds/levels.js';

test('Arctic campaign levels author reachable breathing holes while other realms stay unaffected', () => {
  for (const number of [13, 14, 15]) {
    const level = createLevel(number);
    assert.ok(level.breathZone, `level ${number} has an under-ice air zone`);
    assert.equal(level.breathZone.holes.length, 5);
    assert.ok(level.breathZone.holes.every(hole => hole.x >= 0 && hole.x + hole.w <= level.width));
  }
  assert.equal(createLevel(12).breathZone, undefined);
  assert.equal(createLevel(16).breathZone, undefined);
  assert.equal(createBonusLevel(5).breathZone, null);
});

test('world updates air independently for two co-op players and refills at a breathing hole', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.setPlayerCount(2);
    game.startLevel(13);
    game.world.encounters.clearEnemies();
    const [first, second] = game.world.players;
    first.x = 100; first.y = 260;
    second.x = 450; second.y = 120;
    game.world.update(0.5, game.state, game.events, game.input);
    assert.equal(game.world.breath.getPlayerState(0).air, 98);
    assert.equal(game.world.breath.getPlayerState(1).air, 100);
    second.x = 900; second.y = 260;
    game.world.update(0.5, game.state, game.events, game.input);
    assert.equal(game.world.breath.getPlayerState(1).air, 98);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});

test('air state survives world snapshot restore and legacy snapshots default to full air', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(13);
    game.world.encounters.clearEnemies();
    game.player.x = 100; game.player.y = 260;
    game.world.breath.update(0, game.player, 5);
    const snapshot = game.world.serializeState();
    assert.equal(snapshot.breath.players[0].air, 80);
    game.world.breath.update(0, game.player, 2);
    game.world.restore(snapshot);
    assert.equal(game.world.breath.getPlayerState(0).air, 80);
    const legacy = { ...snapshot };
    delete legacy.breath;
    game.world.restore(legacy);
    assert.equal(game.world.breath.getPlayerState(0), null);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});

test('invalid saved air values are rejected before world state changes', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(13);
    game.world.encounters.clearEnemies();
    const snapshot = game.world.serializeState();
    const invalid = { ...snapshot, breath: { version: 1, players: [{ playerIndex: 0, air: 1000,
      graceRemainingMs: 0, damageCooldownMs: 0, warning: false }] } };
    assert.throws(() => game.world.restore(invalid), /Invalid breath survival player state/);
    assert.equal(game.world.level.number, 13);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});

test('checkpoint recovery resets only the recovering player air budget', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.setPlayerCount(2);
    game.startLevel(13);
    game.world.encounters.clearEnemies();
    game.world.breath.update(0, game.world.players[0], 5);
    game.world.breath.update(1, game.world.players[1], 8);
    assert.equal(game.world.breath.getPlayerState(0).air, 80);
    assert.equal(game.world.breath.getPlayerState(1).air, 68);
    game.world.events.emit('player.recovered', {});
    assert.equal(game.world.breath.getPlayerState(0), null);
    assert.equal(game.world.breath.getPlayerState(1), null);
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});
