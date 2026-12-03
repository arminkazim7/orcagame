import test from 'node:test';
import assert from 'node:assert/strict';
import { chooseEnemyState, resolveEnemyState, ENEMY_STATES, drawEnemySprite } from '../../src/enemies/EnemySprites.js';
import { createEnemy } from '../../src/enemies/entities.js';

test('enemy state follows combat state', () => {
  const sword = createEnemy('swordfish', 0, 0);
  assert.equal(chooseEnemyState(sword), 'move');
  sword.chargeState = 'windup'; assert.equal(chooseEnemyState(sword), 'telegraph');
  sword.chargeState = 'charge'; assert.equal(chooseEnemyState(sword), 'attack');
  sword.hitFlash = .1; assert.equal(chooseEnemyState(sword), 'hurt');
  const ray = createEnemy('electricRay', 0, 0);
  ray.fireTimer = .2; assert.equal(chooseEnemyState(ray), 'telegraph');
  ray.fireTimer = 2; assert.equal(chooseEnemyState(ray), 'idle');
  const fin = createEnemy('razorfin', 0, 0); fin.dashing = true;
  assert.equal(chooseEnemyState(fin), 'attack');
});

test('missing rows fall back toward idle', () => {
  assert.equal(resolveEnemyState({ states: { idle: 0 } }, 'attack'), 'idle');
  assert.equal(resolveEnemyState({ states: { idle: 0, attack: 1 } }, 'telegraph'), 'attack');
});

test('a type without a manifest reports false so the procedural art is used', () => {
  assert.equal(drawEnemySprite({}, { type: 'no-such-enemy', w: 10, h: 10 }), false);
});
