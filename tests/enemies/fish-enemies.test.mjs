import test from 'node:test';
import assert from 'node:assert/strict';
import { EventBus } from '../../src/event-bus.js';
import { EncounterSystem } from '../../src/enemies/index.js';

const fish = [
  ['clownfish', 3, 0.93],
  ['piranha', 4, 0.80],
  ['angelfish', 6, 0.65],
  ['swordfish', 9, 0.45],
  ['lionfish', 12, 0.35],
  ['lanternfish', 14, 0.25],
  ['barracuda', 19, 0.05],
];
const platform = [{ x: 0, y: 400, w: 800, h: 20 }];
const makeWorld = (enemy, player = { x: enemy.x + 45, y: enemy.y + 5, w: 20, h: 24, vy: 0 }) => ({
  player: { ...player, getBounds() { return this; }, isInvulnerable() { return false; }, onDamaged() { return true; } },
  platforms: platform, playerProjectiles: [], bounds: { w: 1000, h: 600 }, gravity: 1200
});

test('all seven fish spawn at their campaign introduction and serialize their behavior state', () => {
  for (const [type, level, roll] of fish) {
    const system = new EncounterSystem(new EventBus(), { rng: () => roll });
    const spawned = system.spawnEnemies({ level, difficulty: 'easy', platforms: platform, rng: () => roll });
    const enemy = spawned.find(e => e.type === type);
    assert.ok(enemy, `expected ${type} in level ${level}`);
    const snapshot = system.serializeEncounter();
    assert.ok(snapshot.enemies.some(e => e.type === type));
    try { assert.equal(system.validateEncounterSnapshot(snapshot), true); } catch (error) { throw new Error(`${type} snapshot invalid: ${error.message}`); }
    system.clearEnemies();
  }
});

test('lionfish and lanternfish fire their projectile attacks', () => {
  for (const [type, level, roll, timerKey] of [['lionfish', 12, 0.35, 'spineTimer'], ['lanternfish', 14, 0.25, 'lureTimer']]) {
    const system = new EncounterSystem(new EventBus(), { rng: () => roll });
    const e = system.spawnEnemies({ level, difficulty: 'easy', platforms: platform, rng: () => roll }).find(e => e.type === type);
    assert.ok(e);
    e[timerKey] = 0;
    system.updateEnemies(0.02, makeWorld(e));
    assert.ok(system.serializeEncounter().projectiles.length >= (type === 'lionfish' ? 3 : 1), type);
    system.clearEnemies();
  }
});

test('piranha, swordfish and barracuda enter their attack states with a nearby player', () => {
  for (const [type, level, roll, cooldown, stateKey, expected] of [
    ['piranha', 4, 0.80, 'biteCooldown', 'biteState', 'bite'],
    ['swordfish', 9, 0.45, 'chargeCooldown', 'chargeState', 'windup'],
    ['barracuda', 19, 0.05, 'chaseCooldown', 'chaseState', 'windup']
  ]) {
    const system = new EncounterSystem(new EventBus(), { rng: () => roll });
    const e = system.spawnEnemies({ level, difficulty: 'easy', platforms: platform, rng: () => roll }).find(e => e.type === type);
    assert.ok(e);
    e[cooldown] = 0;
    const player = { x: e.x + 70, y: e.y + 8, w: 20, h: 24, vy: 0 };
    system.updateEnemies(0.02, makeWorld(e, player));
    assert.equal(e[stateKey], expected, type);
    system.clearEnemies();
  }
});

test('fish renderer handles every species without throwing', () => {
  const system = new EncounterSystem(new EventBus());
  const ctx = new Proxy({ canvas: { width: 960, height: 540 } }, {
    get: (target, key) => key in target ? target[key] : (...args) => /Gradient$/.test(String(key)) ? { addColorStop() {} } : undefined,
    set: (target, key, value) => (target[key] = value, true)
  });
  for (const [type, level, roll] of fish) {
    system.spawnEnemies({ level, difficulty: 'easy', platforms: platform, rng: () => roll });
    assert.doesNotThrow(() => system.renderEnemies(ctx), type);
    system.clearEnemies();
  }
});

test('every fish type still applies shared contact damage', () => {
  for (const [type, level, roll] of fish) {
    const bus = new EventBus();
    const system = new EncounterSystem(bus, { rng: () => roll, contactGrace: 0 });
    const [e] = system.spawnEnemies({ level, difficulty: 'easy', platforms: platform, rng: () => roll });
    assert.equal(e.type, type);
    e.speed = 0; e.vy = 0; e.touchCooldown = 0;
    const damaged = [];
    bus.on('player.damaged', event => damaged.push(event));
    system.updateEnemies(0.016, makeWorld(e, { x: e.x, y: e.y, w: e.w, h: e.h, vy: 0 }));
    assert.ok(damaged.some(event => event.enemyType === type && event.source === 'contact'), type);
    system.clearEnemies();
  }
});