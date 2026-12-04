import test from 'node:test';
import assert from 'node:assert/strict';
import { enemyFilter, chooseEnemyState, resolveEnemyState, ENEMY_STATES, drawEnemySprite } from '../../src/enemies/EnemySprites.js';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { getCharacterSprites } from '../../src/player/CharacterSprites.js';
import { ENEMY_GRID } from '../../src/enemies/EnemySprites.js';
import '../../src/enemies/enemyManifests.js';
import { DESIGNS, sheetFor } from '../../src/assets/enemies/generate-sheets.mjs';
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

// Every enemy with a design in the generator must be registered, have a sheet on the 4 x 5 grid, and match the generator.
for (const type of Object.keys(DESIGNS)) {
  test(`${type}: manifest, sheet size and generated art agree`, () => {
    const m = getCharacterSprites(`enemy:${type}`);
    assert.ok(m, `${type} needs registerEnemySprites('${type}') in enemyManifests.js`);
    assert.deepEqual({ ...m.states }, { ...ENEMY_STATES });
    const file = fileURLToPath(new URL(`../../src/assets/enemies/${type}/sheet.svg`, import.meta.url));
    assert.ok(existsSync(file), `missing ${file}`);
    const text = readFileSync(file, 'utf8');
    assert.match(text.slice(0, 400), new RegExp(`width="${ENEMY_GRID.columns * ENEMY_GRID.frameWidth}" height="${Object.keys(ENEMY_STATES).length * ENEMY_GRID.frameHeight}"`));
    assert.equal(text, sheetFor(type), 'sheet is out of date: run node src/assets/enemies/generate-sheets.mjs');
  });
}

test('worlds tint enemies and hard mode sharpens them, without changing world 1 on easy', () => {
  assert.equal(enemyFilter(createEnemy('walker', 0, 0, { level: 1 })), 'none');
  assert.match(enemyFilter(createEnemy('walker', 0, 0, { level: 4 })), /hue-rotate/);
  assert.notEqual(enemyFilter(createEnemy('walker', 0, 0, { level: 4 })), enemyFilter(createEnemy('walker', 0, 0, { level: 7 })));
  assert.match(enemyFilter(createEnemy('walker', 0, 0, { level: 1, difficulty: 'hard' })), /saturate/);
});
