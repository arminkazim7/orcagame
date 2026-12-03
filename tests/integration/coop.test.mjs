import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

const make = () => {
  const game = createGameRuntime({ audioEnabled: false });
  game.setPlayerCount(2);
  game.startLevel(1);
  // An empty arena keeps these tests about the players, not the level's enemies.
  game.world.encounters.clearEnemies();
  return game;
};
const run = (game, seconds) => { for (let i = 0; i < Math.round(seconds * 60); i++) game.world.update(1 / 60, game.state, game.events, game.input); };
const settle = game => run(game, 1.5);

test('two-player mode adds an independent second player', () => {
  const game = make();
  try {
    assert.equal(game.playerCount, 2);
    assert.equal(game.world.players.length, 2);
    assert.notEqual(game.player2, game.player);
    assert.notEqual(game.player2.characterType, game.player.characterType, 'players look different by default');
    settle(game);
    const before = { p1: game.player.x, p2: game.player2.x };
    game.input2.right = true;
    run(game, 0.5);
    assert.ok(game.player2.x > before.p2 + 20, 'player 2 moved');
    assert.ok(Math.abs(game.player.x - before.p1) < 1, 'player 1 did not');
    game.input2.right = false; game.input.right = true;
    const p2Stopped = game.player2.x;
    run(game, 0.5);
    assert.ok(game.player.x > before.p1 + 20, 'player 1 moves on its own keys');
    assert.ok(Math.abs(game.player2.x - p2Stopped) < 20, 'player 2 only drifts to a stop');
  } finally { game.dispose(); }
});

test('each player shoots with their own key and the shots are tracked separately', () => {
  const game = make();
  try {
    settle(game);
    game.input2.shoot = true;
    run(game, 0.2);
    assert.ok(game.player2.projectiles.items.length > 0, 'player 2 fired');
    assert.equal(game.player.projectiles.items.length, 0, 'player 1 did not');
  } finally { game.dispose(); }
});

test('lives are shared: damage to player 2 costs the team a life and spares player 1', () => {
  const game = make();
  try {
    settle(game);
    game.player2.setInvulnerable(0); game.player.setInvulnerable(0);
    const before = game.lives.getLives();
    game.events.emit('player.damaged', { amount: 1, source: 'test', playerIndex: 1, applied: true });
    assert.equal(game.lives.getLives(), before - 1);
    assert.equal(game.state.gameplay.paused, false);
  } finally { game.dispose(); }
});

test('power-ups and shields belong to whoever collected them', () => {
  const game = make();
  try {
    settle(game);
    game.world.slots[1].powerUps.collectPowerUp('golden-krill');
    assert.equal(game.player2.sizeScale, 1.8);
    assert.equal(game.player.sizeScale, 1, 'player 1 is not enlarged');
    assert.equal(game.powerUps.protectionHits, 0);
    game.player2.setInvulnerable(0);
    assert.equal(game.player2.takeDamage({ emitEvent: false }), false, "player 2's shield absorbs the hit");
    assert.equal(game.world.slots[1].powerUps.protectionHits, 0, 'only the owner shield is spent');
    assert.equal(game.player2.sizeScale, 1.8, 'size tier stays');
  } finally { game.dispose(); }
});

test('the camera follows the leader and keeps the trailing player on screen', () => {
  const game = make();
  try {
    settle(game);
    game.player.x = 2000; game.player2.x = 100;
    run(game, 0.05);
    assert.ok(game.world.cameraX > 1000, 'camera follows the leader');
    assert.ok(game.player2.x >= game.world.cameraX - 0.001, 'trailing player is pulled onto the screen');
    assert.ok(game.player2.x + game.player2.width <= game.world.cameraX + game.config.canvas.width + 0.001);
  } finally { game.dispose(); }
});

test('a player who falls rejoins the partner and the fall costs one shared life', () => {
  const game = make();
  try {
    settle(game);
    const lives = game.lives.getLives();
    game.player2.y = game.config.physics.groundY + game.config.physics.fallMargin + 50;
    run(game, 0.05);
    assert.equal(game.lives.getLives(), lives - 1);
    assert.ok(game.player2.y < game.config.physics.groundY, 'player 2 is back above the void');
    assert.ok(Math.abs(game.player2.x - game.player.x) < 120, 'player 2 rejoined player 1');
  } finally { game.dispose(); }
});

test('losing every life recovers both players together', () => {
  const game = make();
  try {
    settle(game);
    game.player.x = 900; game.player2.x = 1000; run(game, 0.05);
    const lifeCount = game.lives.getLives();
    for (let i = 0; i < lifeCount; i++) { game.player.setInvulnerable(0); game.events.emit('player.damaged', { amount: 1, source: 'test', playerIndex: i % 2 }); }
    assert.equal(game.state.gameplay.paused, true, 'recovery pauses the game');
    assert.ok(game.player.x < 400 && game.player2.x < 500, 'both players went back to the start');
    assert.ok(game.player2.invulnerabilityMs > 0, 'player 2 is protected after recovery');
  } finally { game.dispose(); }
});

test('switching back to one player removes player 2 cleanly', () => {
  const game = make();
  try {
    game.setPlayerCount(1);
    assert.equal(game.playerCount, 1);
    assert.equal(game.world.players.length, 1);
    game.input2.right = true; settle(game);
    assert.ok(game.player.x < 400, 'player 2 keys do nothing in single player');
    game.setPlayerCount(2);
    assert.equal(game.world.players.length, 2);
  } finally { game.dispose(); }
});

test('loading a save keeps player 2 beside player 1', () => {
  const game = make();
  try {
    settle(game);
    game.player.x = 1500; game.world.alignCoop();
    assert.ok(Math.abs(game.player2.x - game.player.x - 72) < 1);
  } finally { game.dispose(); }
});
