import test from 'node:test';
import assert from 'node:assert/strict';
import { AnchorSlingshotSystem } from '../../src/worlds/AnchorSlingshotSystem.js';
import { createLevel } from '../../src/worlds/levels.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

const anchor = {
  id: 'kelp-anchor-a', x: 100, y: 80, radius: 90,
  flowX: 240, flowY: -120, launchSpeed: 340, maxHoldMs: 1200
};
const player = (x = 80, y = 60) => ({
  x, y, width: 40, height: 40, vx: 30, vy: -10, alive: true,
  currentFlowX: 0, currentFlowY: 0, currentVectorX: 0, currentVectorY: 0, isAnchored: false, isSlingshotting: false
});
const slot = (p, interact = false, index = 0) => ({
  index, player: p, input: { interact, isDown(action) { return action === 'interact' && this.interact; } }
});

test('holding interact near an authored stalk anchors the player and resists current drift', () => {
  const system = new AnchorSlingshotSystem();
  const p = player();
  const actor = slot(p, true);
  const attached = system.update(1 / 60, [actor], [anchor]);
  assert.deepEqual(attached, [{ type: 'attached', playerIndex: 0, anchorId: anchor.id }]);
  assert.equal(p.isAnchored, true);
  assert.deepEqual([p.x, p.y, p.vx, p.vy], [80, 60, 0, 0]);

  p.currentFlowX = 180;
  p.currentFlowY = -40;
  p.currentVectorX = 180;
  p.currentVectorY = -40;
  system.update(1 / 60, [actor], [anchor]);
  assert.deepEqual([p.x, p.y, p.vx, p.vy], [80, 60, 0, 0]);
  assert.equal(p.isAnchored, true);
});

test('releasing a stalk launches along the live current with a bounded speed', () => {
  const system = new AnchorSlingshotSystem();
  const p = player();
  const actor = slot(p, true);
  system.update(1 / 60, [actor], [anchor]);
  p.currentFlowX = 100;
  p.currentFlowY = -100;
  p.currentVectorX = 100;
  p.currentVectorY = -100;
  actor.input.interact = false;
  const released = system.update(1 / 60, [actor], [anchor]);
  assert.deepEqual(released, [{ type: 'released', playerIndex: 0, anchorId: anchor.id }]);
  assert.equal(p.isAnchored, false);
  assert.equal(p.isSlingshotting, true);
  assert.ok(Math.abs(Math.hypot(p.vx, p.vy) - anchor.launchSpeed) < 0.001);
  assert.ok(p.vx > 0 && p.vy < 0);
});

test('an anchor auto-releases after its authored hold limit', () => {
  const system = new AnchorSlingshotSystem();
  const p = player();
  const actor = slot(p, true);
  system.update(1 / 60, [actor], [anchor]);
  let result = [];
  for (let frame = 0; frame < 25; frame += 1) {
    const next = system.update(0.05, [actor], [anchor]);
    if (next.length) result = next;
  }
  assert.equal(result[0].type, 'released');
  assert.equal(p.isAnchored, false);
  assert.ok(Math.hypot(p.vx, p.vy) <= 380);
});

test('players cannot attach outside range and malformed anchors are rejected', () => {
  const system = new AnchorSlingshotSystem();
  const p = player(500, 300);
  assert.deepEqual(system.update(1 / 60, [slot(p, true)], [anchor]), []);
  assert.equal(p.isAnchored, false);
  assert.throws(() => system.validate([{ ...anchor, launchSpeed: 900 }]), /Invalid anchor point/);
  assert.throws(() => system.validate([{ ...anchor }, { ...anchor }]), /Invalid anchor point/);
});

test('anchor attachment is per-player and clear removes transient state for save/restore and transitions', () => {
  const system = new AnchorSlingshotSystem();
  const first = player(), second = player(500, 300);
  const results = system.update(1 / 60, [slot(first, true, 0), slot(second, true, 1)], [anchor]);
  assert.equal(results.length, 1);
  assert.equal(first.isAnchored, true);
  assert.equal(second.isAnchored, false);
  system.clear([first, second]);
  assert.equal(first.isAnchored, false);
  assert.equal(first.isSlingshotting, false);
  assert.equal(second.isAnchored, false);
});

test('only the Kelp Forest campaign levels author optional anchor points', () => {
  for (const number of [10, 11, 12]) {
    const level = createLevel(number);
    assert.equal(level.anchorPoints.length, 3);
    assert.ok(level.anchorPoints.every(item => item.radius >= 24 && item.launchSpeed <= 380));
  }
  for (const number of [9, 13, 21]) assert.deepEqual(createLevel(number).anchorPoints, []);
});


test('world runtime attaches and releases independently for co-op players', async () => {
  const { createGameRuntime } = await import('../../src/main.js');
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(10);
    game.setPlayerCount(2);
    const [first, second] = game.world.players;
    const target = game.world.level.anchorPoints[0];
    first.x = target.x - first.width / 2;
    first.y = target.y - first.height / 2;
    second.x = 1500;
    second.y = 250;
    game.input.setControl('interact', true);
    game.input2.setControl('interact', true);
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(first.isAnchored, true);
    assert.equal(second.isAnchored, false);

    const snapshot = game.world.serializeState();
    assert.equal(game.world.restore(snapshot), true);
    assert.equal(first.isAnchored, false, 'anchor state is intentionally transient across restore');
    assert.equal(second.isAnchored, false);
    game.input2.setControl('interact', false);

    first.x = target.x - first.width / 2;
    first.y = target.y - first.height / 2;
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(first.isAnchored, true);
    game.input.setControl('interact', false);
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(first.isAnchored, false);
    assert.ok(Math.hypot(first.vx, first.vy) > 100);

    first.x = target.x - first.width / 2;
    first.y = target.y - first.height / 2;
    game.input.setControl('interact', true);
    game.world.update(1 / 60, game.state, game.events, game.input);
    assert.equal(first.isAnchored, true);
    game.events.emit('player.damaged', { playerIndex: 0, applied: true, source: 'test' });
    assert.equal(first.isAnchored, false, 'applied damage detaches through the world event path');
  } finally {
    game.dispose();
    game.world.encounters.clearEnemies();
  }
});


test('applied damage detaches a player and clears the transient anchor state', () => {
  const system = new AnchorSlingshotSystem();
  const p = player();
  const actor = slot(p, true);
  system.update(1 / 60, [actor], [anchor]);
  assert.equal(p.isAnchored, true);
  system.clearPlayer(p);
  assert.equal(p.isAnchored, false);
  assert.equal(p.isSlingshotting, false);
  actor.input.interact = false;
  assert.deepEqual(system.update(1 / 60, [actor], [anchor]), []);
});


test('authored stalks keep Interact prompts clear of nearby puzzle devices', () => {
  for (const number of [10, 11, 12]) {
    const anchors = createLevel(number).anchorPoints;
    const devices = PUZZLE_LEVELS[number].devices ?? [];
    for (const point of anchors) {
      for (const device of devices) {
        assert.ok(
          Math.hypot(point.x - device.x, point.y - device.y) >= 120,
          `${point.id} overlaps the Interact area for ${device.id}`
        );
      }
    }
  }
});
