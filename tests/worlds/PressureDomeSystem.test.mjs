import test from 'node:test';
import assert from 'node:assert/strict';
import { PressureDomeSystem } from '../../src/worlds/PressureDomeSystem.js';

const swimmer = (x, y = 260) => ({ x, y, width: 48, height: 36 });
const config = {
  bounds: { x: 0, y: 70, w: 4800, h: 410 },
  domes: [
    { id: 'entry-dome', x: 80, y: 210, w: 220, h: 150 },
    { id: 'relay-dome', x: 1400, y: 210, w: 220, h: 150, when: { deviceId: 'relay', value: true } }
  ],
  settings: { exposurePerSecond: 20, recoveryPerSecond: 40, warningAt: 60, graceMs: 5000, damageIntervalMs: 2500 }
};

test('deep-water exposure rises outside domes and a powered dome reverses it', () => {
  const pressure = new PressureDomeSystem(config);
  let result = pressure.update(0, swimmer(500), 2);
  assert.equal(result.exposure, 40);
  result = pressure.update(0, swimmer(100, 250), 1);
  assert.equal(result.protected, true);
  assert.equal(result.exposure, 0);
});

test('unpowered domes do not protect and puzzle activation powers the authored dome', () => {
  const pressure = new PressureDomeSystem(config);
  const isPowered = dome => !dome.when || dome.when.deviceId === 'relay';
  assert.equal(pressure.update(0, swimmer(1420, 250), 1, () => false).protected, false);
  assert.equal(pressure.update(0, swimmer(1420, 250), 1, isPowered).protected, true);
});

test('co-op exposure, grace and damage cadence are independent per player', () => {
  const pressure = new PressureDomeSystem(config);
  const player = swimmer(500);
  let first = pressure.update(0, player, 5);
  pressure.update(1, player, 2);
  assert.equal(first.warning, true);
  assert.equal(pressure.getPlayerState(0).exposure, 100);
  assert.equal(pressure.getPlayerState(1).exposure, 40);
  first = pressure.update(0, player, 5);
  assert.equal(first.damage, true);
  pressure.update(1, swimmer(100, 250), 1);
  assert.equal(pressure.getPlayerState(1).exposure, 0);
  assert.equal(pressure.getPlayerState(0).exposure, 100);
});

test('entering a powered dome cancels grace and damage timers', () => {
  const pressure = new PressureDomeSystem(config);
  pressure.update(0, swimmer(500), 5);
  const safe = pressure.update(0, swimmer(100, 250), 0.1);
  assert.equal(safe.protected, true);
  assert.equal(safe.exposure, 96);
  assert.equal(safe.graceRemainingMs, 0);
});

test('pressure state is versioned, bounded and validated before restore', () => {
  const pressure = new PressureDomeSystem(config);
  pressure.update(0, swimmer(500), 2);
  const snapshot = pressure.serialize();
  const restored = new PressureDomeSystem(config);
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.getPlayerState(0).exposure, 40);
  assert.throws(() => restored.restore({ ...snapshot, players: [{ ...snapshot.players[0], exposure: 999 }] }), /Invalid pressure survival player state/);
  assert.throws(() => new PressureDomeSystem({ ...config, domes: [] }), /Invalid pressure survival zone/);
});


test('authored safe pockets must remain fully inside the configured deep-water bounds', () => {
  assert.throws(() => new PressureDomeSystem({
    ...config, domes: [{ id: 'outside', x: -1, y: 210, w: 220, h: 150 }]
  }), /Invalid pressure dome definition/);
  assert.throws(() => new PressureDomeSystem({
    ...config, domes: [{ id: 'outside-bottom', x: 100, y: 400, w: 220, h: 150 }]
  }), /Invalid pressure dome definition/);
});

test('snapshot validation rejects inconsistent warning and grace/damage timers', () => {
  const pressure = new PressureDomeSystem(config);
  pressure.update(0, swimmer(500), 2);
  const snapshot = pressure.serialize();
  assert.throws(() => pressure.validateSnapshot({
    ...snapshot, players: [{ ...snapshot.players[0], warning: true }]
  }), /Invalid pressure survival player state/);
  assert.throws(() => pressure.validateSnapshot({
    ...snapshot, players: [{ ...snapshot.players[0], graceRemainingMs: 1000 }]
  }), /Invalid pressure survival player state/);
});
