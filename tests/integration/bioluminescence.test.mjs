import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

const advance = game => game.world.update(1 / 60, game.state, game.events, game.input);

test('Deep Sea Trench bioluminescence is wired into the live solo world and clears outside the Trench', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(7);
    game.world.encounters.clearEnemies();
    advance(game);
    const lights = game.world.bioluminescence.sources;
    assert.equal(lights.filter(light => light.kind === 'lantern').length, 1);
    assert.ok(lights.some(light => light.kind === 'glowfish'));
    assert.ok(lights.some(light => light.kind === 'crystal' || light.kind === 'sponge'));
    assert.equal(game.world.bioluminescence.ambientAlpha, 0.72);

    game.startLevel(6);
    game.world.encounters.clearEnemies();
    advance(game);
    assert.deepEqual(game.world.bioluminescence.sources, []);
    assert.equal(game.world.bioluminescence.ambientAlpha, 0);
  } finally {
    game.dispose();
  }
});

test('co-op runtime reserves and updates one lantern for each living player', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.setPlayerCount(2);
    game.startLevel(8);
    game.world.encounters.clearEnemies();
    advance(game);

    const lanterns = game.world.bioluminescence.sources.filter(light => light.kind === 'lantern');
    assert.equal(lanterns.length, 2);
    assert.deepEqual(lanterns.map(light => light.x), game.world.players.map(player => player.x + player.width / 2));

    game.player2.alive = false;
    advance(game);
    assert.equal(game.world.bioluminescence.sources.filter(light => light.kind === 'lantern').length, 1,
      'a defeated/absent player no longer contributes a lantern');
  } finally {
    game.dispose();
  }
});
