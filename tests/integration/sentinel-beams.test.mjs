import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

const make = (players = 1) => {
  const game = createGameRuntime({ audioEnabled: false });
  if (players === 2) game.setPlayerCount(2);
  game.startLevel(4);
  game.world.encounters.clearEnemies();
  // Isolate the damage integration from Level 4's authored beam geometry.
  game.world.lightBeams.configure({
    sources: [{
      id: 'test-sentinel-eye', x: 1024, y: 100,
      direction: { x: 0, y: 1 }, maxDistance: 320,
      harmful: true, hazardWidth: 18
    }]
  }, []);
  return game;
};

const tick = game => game.world.update(1 / 60, game.state, game.events, game.input);

test('an exposed sentinel beam damages the player once and ordinary invulnerability prevents repeat hits', () => {
  const game = make();
  try {
    game.player.x = 1000;
    game.player.y = 200;
    game.world.slots[0].fall = 500; // hold position while the world simulation runs
    game.player.setInvulnerable(0);
    const before = game.lives.getLives();

    tick(game);
    assert.equal(game.lives.getLives(), before - 1, 'beam contact costs one shared life');

    tick(game);
    assert.equal(game.lives.getLives(), before - 1, 'the normal damage grace window prevents repeated drain');
    assert.ok(game.player.invulnerabilityMs > 0, 'the normal player damage path grants invulnerability');
  } finally {
    game.dispose();
  }
});

test('sentinel beam contacts are evaluated independently for both co-op players', () => {
  const game = make(2);
  try {
    for (const [index, player] of game.world.players.entries()) {
      player.x = 1000;
      player.y = 200;
      player.setInvulnerable(0);
      game.world.slots[index].fall = 500;
    }
    const before = game.lives.getLives();

    tick(game);

    assert.equal(game.lives.getLives(), before - 2,
      'both exposed players take one hit; shared lives are charged per player contact');
    assert.ok(game.player.invulnerabilityMs > 0);
    assert.ok(game.player2.invulnerabilityMs > 0);
  } finally {
    game.dispose();
  }
});
