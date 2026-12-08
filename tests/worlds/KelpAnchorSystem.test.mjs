import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { createLevel } from '../../src/worlds/levels.js';
import { OrcaPhysics } from '../../src/player/OrcaPhysics.js';

function harness(config, actors) {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const tick = (dt = 1 / 60) => puzzles.update(dt, actors);
  return { puzzles, actors, events, tick };
}

test('holding interact at a kelp anchor pins a player against the current', () => {
  const player = { x: 45, y: 30, width: 30, height: 20, vx: 90, vy: -20, facing: 1 };
  const input = { interact: true, isDown(key) { return key === 'interact' && this.interact; } };
  const h = harness({
    id: 'anchor-grip',
    anchors: [{ id: 'root-grip', x: 60, y: 40, radius: 70, launchSpeed: 240 }],
    currents: [{ x: 0, y: 0, w: 200, h: 100, vx: 120, vy: 0 }],
    devices: [], required: []
  }, [{ index: 0, player, input }]);

  h.tick();
  assert.equal(player.kelpAnchorId, 'root-grip');
  assert.equal(player.x, 45);
  assert.equal(player.y, 30);
  assert.equal(player.vx, 0);
  assert.equal(player.vy, 0);
  assert.equal(player.currentFlowX, 0);
  assert.ok(h.events.some(event => event.name === 'player.kelpAnchorGrabbed'));
});

test('releasing an anchor launches with the active current vector and bounded speed', () => {
  const player = { x: 45, y: 30, width: 30, height: 20, vx: 0, vy: 0, facing: 1 };
  const input = { interact: true, isDown(key) { return key === 'interact' && this.interact; } };
  const h = harness({
    id: 'anchor-release',
    anchors: [{ id: 'root-grip', x: 60, y: 40, radius: 70, launchSpeed: 260 }],
    currents: [{ x: 0, y: 0, w: 200, h: 100, vx: 120, vy: -30 }],
    devices: [], required: []
  }, [{ index: 0, player, input }]);

  h.tick();
  input.interact = false;
  h.tick();

  assert.equal(player.kelpAnchorId, null);
  assert.ok(player.vx > 250);
  assert.ok(player.vy < 0);
  assert.ok(Math.hypot(player.vx, player.vy) <= 260.001);
  assert.ok(h.events.some(event => event.name === 'player.kelpAnchorReleased'));
});

test('co-op players can grip different anchors independently', () => {
  const first = { x: 45, y: 30, width: 30, height: 20, vx: 0, vy: 0, facing: 1 };
  const second = { x: 145, y: 30, width: 30, height: 20, vx: 0, vy: 0, facing: -1 };
  const inputA = { interact: true, isDown(key) { return key === 'interact' && this.interact; } };
  const inputB = { interact: false, isDown(key) { return key === 'interact' && this.interact; } };
  const h = harness({
    id: 'anchor-coop',
    anchors: [
      { id: 'west', x: 60, y: 40, radius: 70, direction: { x: 1, y: 0 } },
      { id: 'east', x: 160, y: 40, radius: 70, direction: { x: -1, y: 0 } }
    ],
    currents: [], devices: [], required: []
  }, [
    { index: 0, player: first, input: inputA },
    { index: 1, player: second, input: inputB }
  ]);

  h.tick();
  assert.equal(first.kelpAnchorId, 'west');
  assert.equal(second.kelpAnchorId, undefined);

  inputB.interact = true;
  h.tick();
  assert.equal(second.kelpAnchorId, 'east');

  inputA.interact = false;
  h.tick();
  assert.equal(first.kelpAnchorId, null);
  assert.equal(second.kelpAnchorId, 'east');
  assert.ok(first.vx > 0);
  assert.equal(second.vx, 0);
});

test('anchor definitions reject duplicate ids and unsafe launch tuning', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'bad-anchor',
    anchors: [
      { id: 'same', x: 10, y: 10 },
      { id: 'same', x: 30, y: 30 }
    ]
  }), /Invalid kelp anchor definition/);
  assert.throws(() => new PuzzleSystem().start({
    id: 'bad-anchor-speed',
    anchors: [{ id: 'fast', x: 10, y: 10, launchSpeed: 900 }]
  }), /Invalid kelp anchor definition/);
});

test('Kelp Forest campaign levels author anchors without changing other realms', () => {
  for (const number of [10, 11, 12]) {
    const level = createLevel(number);
    assert.ok(level.puzzle.anchors.length > 0, `level ${number} should author kelp anchors`);
  }
  for (const number of [9, 13]) {
    const level = createLevel(number);
    assert.deepEqual(level.puzzle.anchors ?? [], []);
  }
});


test('Orca physics holds an attached player stationary until the anchor is released', () => {
  const physics = new OrcaPhysics();
  const player = { kelpAnchorId: 'root-grip', vx: 90, vy: -25, animationState: 'swim' };
  physics.update(player, 1 / 60, { right: true, jump: true }, []);
  assert.equal(player.vx, 0);
  assert.equal(player.vy, 0);
  assert.equal(player.animationState, 'idle');
});


test('resetting or recovering a player clears a stale hold without launching them', () => {
  const player = { x: 45, y: 30, width: 30, height: 20, vx: 0, vy: 0, facing: 1 };
  const input = { interact: true, isDown(key) { return key === 'interact' && this.interact; } };
  const h = harness({
    id: 'anchor-recovery',
    anchors: [{ id: 'root-grip', x: 60, y: 40, radius: 70, launchSpeed: 240 }],
    currents: [{ x: 0, y: 0, w: 200, h: 100, vx: 120, vy: 0 }],
    devices: [], required: []
  }, [{ index: 0, player, input }]);

  h.tick();
  assert.equal(player.kelpAnchorId, 'root-grip');
  player.kelpAnchorId = null;
  player.x = 400;
  input.interact = false;
  h.tick();

  assert.equal(h.puzzles.kelpAnchorHolds.size, 0);
  assert.equal(player.vx, 0);
  assert.equal(h.events.some(event => event.name === 'player.kelpAnchorReleased'), false);
});
