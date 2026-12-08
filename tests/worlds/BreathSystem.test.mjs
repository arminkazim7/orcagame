import test from 'node:test';
import assert from 'node:assert/strict';
import { BreathSystem } from '../../src/worlds/BreathSystem.js';

const swimmer = (x, y = 260) => ({ x, y, width: 48, height: 36 });
const config = {
  bounds: { x: 0, y: 70, w: 4800, h: 410 },
  holes: [{ id: 'shore-hole', x: 400, y: 70, w: 180, h: 170 }],
  settings: { drainPerSecond: 10, refillPerSecond: 50, warningAt: 30, graceMs: 5000, damageIntervalMs: 2500 }
};

test('air drains only inside the authored under-ice zone and breathing holes refill it', () => {
  const breath = new BreathSystem(config);
  const player = swimmer(100);
  const initial = breath.update(0, player, 1);
  assert.equal(initial.air, 90);
  const outside = breath.update(0, swimmer(100, 520), 1);
  assert.equal(outside.air, 100);
  const inHole = breath.update(0, swimmer(420, 120), 1);
  assert.equal(inHole.inHole, true);
  assert.equal(inHole.holeId, 'shore-hole');
  assert.equal(inHole.air, 100);
});

test('each co-op player has an independent air supply', () => {
  const breath = new BreathSystem(config);
  breath.update(0, swimmer(100), 2);
  breath.update(1, swimmer(100), 1);
  assert.equal(breath.getPlayerState(0).air, 80);
  assert.equal(breath.getPlayerState(1).air, 90);
  breath.update(1, swimmer(420, 120), 1);
  assert.equal(breath.getPlayerState(1).air, 100);
  assert.equal(breath.getPlayerState(0).air, 80);
});

test('low air warns, depletion grants a grace period, then applies periodic damage ticks', () => {
  const breath = new BreathSystem(config);
  const player = swimmer(100);
  let result = breath.update(0, player, 7.1);
  assert.equal(result.warningStarted, true);
  result = breath.update(0, player, 3);
  assert.equal(result.depleted, true);
  assert.equal(result.damage, false);
  result = breath.update(0, player, 5);
  assert.equal(result.damage, true);
  result = breath.update(0, player, 2.5);
  assert.equal(result.damage, true);
});

test('reaching a breathing hole cancels the grace and damage timers', () => {
  const breath = new BreathSystem(config);
  const player = swimmer(100);
  breath.update(0, player, 10.1);
  breath.update(0, player, 2);
  const safe = breath.update(0, swimmer(420, 120), 0.1);
  assert.equal(safe.air, 5);
  assert.equal(safe.inHole, true);
  assert.equal(safe.depleted, false);
  assert.equal(breath.getPlayerState(0).graceRemainingMs, 0);
});

test('survival state is versioned, bounded and validated before restore', () => {
  const breath = new BreathSystem(config);
  breath.update(0, swimmer(100), 3);
  const snapshot = breath.serialize();
  const restored = new BreathSystem(config);
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.getPlayerState(0).air, 70);
  assert.throws(() => restored.restore({ ...snapshot, players: [{ ...snapshot.players[0], air: 999 }] }), /Invalid breath survival player state/);
  assert.throws(() => restored.restore({ ...snapshot, players: [{ ...snapshot.players[0], playerIndex: 2 }] }), /Invalid breath survival player state/);
});

test('invalid breathing holes and unsafe survival settings are rejected', () => {
  assert.throws(() => new BreathSystem({ ...config, holes: [] }), /Invalid breath survival zone/);
  assert.throws(() => new BreathSystem({ ...config, settings: { graceMs: 10 } }), /Invalid breath survival settings/);
});


test('breathing holes must be fully contained by the authored survival bounds', () => {
  assert.throws(() => new BreathSystem({
    ...config,
    holes: [{ id: 'outside', x: 4790, y: 70, w: 30, h: 40 }]
  }), /Invalid breathing-hole definition/);
  assert.throws(() => new BreathSystem({
    ...config,
    holes: [{ id: 'above', x: 20, y: 60, w: 30, h: 40 }]
  }), /Invalid breathing-hole definition/);
});

test('snapshot validation rejects inconsistent warning and depletion timers', () => {
  const breath = new BreathSystem(config);
  const player = swimmer(100);
  breath.update(0, player, 7.1);
  const warningSnapshot = breath.serialize();
  assert.equal(warningSnapshot.players[0].warning, true);
  assert.throws(() => breath.restore({
    ...warningSnapshot,
    players: [{ ...warningSnapshot.players[0], warning: false }]
  }), /Invalid breath survival player state/);

  breath.update(0, player, 3);
  const depletedSnapshot = breath.serialize();
  assert.equal(depletedSnapshot.players[0].air, 0);
  assert.equal(depletedSnapshot.players[0].graceRemainingMs, 5000);
  assert.throws(() => breath.restore({
    ...depletedSnapshot,
    players: [{ ...depletedSnapshot.players[0], damageCooldownMs: 1000 }]
  }), /Invalid breath survival player state/);
  assert.throws(() => breath.restore({
    ...depletedSnapshot,
    players: [{ ...depletedSnapshot.players[0], graceRemainingMs: 0, damageCooldownMs: 0 }]
  }), /Invalid breath survival player state/);
});
