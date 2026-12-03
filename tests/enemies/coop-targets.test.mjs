import test from 'node:test';
import assert from 'node:assert/strict';
import { EventBus } from '../../src/event-bus.js';
import { EncounterSystem } from '../../src/enemies/index.js';

const combatant = (index, x, y = 300) => ({
  index, x, y, vx: 0, vy: 0, hits: 0,
  getBounds() { return { x: this.x, y: this.y, w: 66, h: 43 }; },
  isInvulnerable: () => false,
  onDamaged() { this.hits++; return true; }
});
const floor = [{ x: 0, y: 343, w: 4000, h: 40 }];
const setup = () => {
  const bus = new EventBus(), system = new EncounterSystem(bus, { stompEnabled: false });
  const damaged = [];
  bus.on('player.damaged', event => damaged.push(event));
  const [enemy, ...others] = system.spawnEnemies({ level: 1, difficulty: 'easy', platforms: floor, spawnPoints: [{ x: 1000, y: 300 }] });
  for (const other of others) other.dead = true; // spawning yields a pack; keep one enemy under test
  return { system, enemy, damaged };
};

test('contact damage hits the player who is touching, and reports which one', () => {
  const { system, enemy, damaged } = setup();
  const p1 = combatant(0, 100), p2 = combatant(1, enemy.x);
  p2.y = enemy.y;
  system.updateEnemies(1 / 60, { player: p1, players: [p1, p2], platforms: floor, playerProjectiles: [], bounds: { w: 4000, h: 600 } });
  assert.equal(p1.hits, 0);
  assert.equal(p2.hits, 1);
  assert.equal(damaged.length, 1);
  assert.equal(damaged[0].playerIndex, 1);
});

test('single-player worlds still work without a players list', () => {
  const { system, enemy, damaged } = setup();
  const p1 = combatant(0, enemy.x); p1.y = enemy.y;
  system.updateEnemies(1 / 60, { player: p1, platforms: floor, playerProjectiles: [], bounds: { w: 4000, h: 600 } });
  assert.equal(p1.hits, 1);
  assert.equal(damaged[0].playerIndex, 0);
});

test('a shooter aims at the nearest player', () => {
  const bus = new EventBus(), system = new EncounterSystem(bus, { rng: () => 0.5 });
  const [shooter, ...others] = system.spawnEnemies({ level: 5, difficulty: 'easy', platforms: floor, spawnPoints: [{ x: 1500, y: 300 }] });
  for (const other of others) other.dead = true;
  shooter.type = 'shooter'; shooter.fireTimer = 0; shooter.range = 2000; shooter.fireCooldown = 5;
  const far = combatant(0, 100), near = combatant(1, shooter.x + 300);
  system.updateEnemies(1 / 60, { player: far, players: [far, near], platforms: floor, playerProjectiles: [], bounds: { w: 4000, h: 600 } });
  const shot = system.serializeEncounter().projectiles?.[0];
  assert.ok(shot, 'the shooter fired');
  assert.ok(shot.vx > 0, 'it fires toward the nearer player on its right, not the far one on its left');
});
