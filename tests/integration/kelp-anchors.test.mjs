import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';

function makeGame(coop = false) {
  const game = createGameRuntime({ audioEnabled: false });
  if (coop) game.setPlayerCount(2);
  game.startLevel(10);
  game.world.encounters.clearEnemies();
  // The west/east anchor currents are intentionally gated by the Kelp Fan.
  game.world.puzzles.states.set('kelp-fan', 1);
  return game;
}

const advance = game => game.world.update(1 / 60, game.state, game.events, game.input);

test('live Level 10 anchor grip suppresses current and release launches along its flow', () => {
  const game = makeGame();
  const events = [];
  const offGrab = game.events.on('player.kelpAnchorGrabbed', event => events.push({ type: 'grab', ...event }));
  const offRelease = game.events.on('player.kelpAnchorReleased', event => events.push({ type: 'release', ...event }));
  try {
    const anchor = game.world.puzzles.kelpAnchors.find(item => item.id === 'root-anchor-west');
    assert.ok(anchor, 'Level 10 authors the west root anchor');
    game.player.x = anchor.x - game.player.width / 2;
    game.player.y = anchor.y - game.player.height / 2;
    game.player.vx = 90;
    game.player.vy = -20;
    game.input.interact = true;

    advance(game);
    assert.equal(game.player.kelpAnchorId, anchor.id);
    assert.equal(game.player.vx, 0);
    assert.equal(game.player.vy, 0);
    assert.equal(game.player.currentFlowX, 0, 'the active current does not push a held player');
    assert.ok(events.some(event => event.type === 'grab' && event.playerIndex === 0));

    game.input.interact = false;
    advance(game);
    const released = events.find(event => event.type === 'release');
    assert.ok(released, 'release event is emitted through the live runtime bus');
    assert.equal(game.player.kelpAnchorId, null);
    assert.ok(released.vx > 0);
    assert.ok(released.vy < 0);
    assert.ok(Math.hypot(released.vx, released.vy) <= anchor.launchSpeed + 0.001);
  } finally {
    offGrab?.();
    offRelease?.();
    game.dispose();
  }
});

test('co-op players hold separate Level 10 anchors and release independently', () => {
  const game = makeGame(true);
  try {
    const [west, east] = game.world.puzzles.kelpAnchors;
    assert.equal(west.id, 'root-anchor-west');
    assert.equal(east.id, 'root-anchor-east');
    game.player.x = west.x - game.player.width / 2;
    game.player.y = west.y - game.player.height / 2;
    game.player2.x = east.x - game.player2.width / 2;
    game.player2.y = east.y - game.player2.height / 2;
    game.input.interact = true;
    game.input2.interact = true;

    advance(game);
    assert.equal(game.player.kelpAnchorId, west.id);
    assert.equal(game.player2.kelpAnchorId, east.id);

    game.input.interact = false;
    advance(game);
    assert.equal(game.player.kelpAnchorId, null);
    assert.equal(game.player2.kelpAnchorId, east.id);
    assert.ok(game.player.vx > 0, 'Player 1 receives the launch');
    assert.equal(game.player2.vx, 0, 'Player 2 remains pinned until their own release');

    game.input2.interact = false;
    advance(game);
    assert.equal(game.player2.kelpAnchorId, null);
    assert.ok(game.player2.vx > 0, 'Player 2 launches only after their own release');
  } finally {
    game.dispose();
  }
});
