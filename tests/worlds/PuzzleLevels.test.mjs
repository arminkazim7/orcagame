import test from 'node:test';
import assert from 'node:assert/strict';
import { createLevel } from '../../src/worlds/levels.js';
import { GAME_CONFIG } from '../../src/game-config.js';

test('the first three worlds use distinct authored-length puzzle levels', () => {
  for (let number = 1; number <= 9; number += 1) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.ok(level.puzzle?.devices?.length, `level ${number} should define puzzle devices`);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
  }
});

test('later campaign levels keep their existing expanded world width', () => {
  const level = createLevel(10);
  assert.equal(level.width, GAME_CONFIG.physics.worldWidth);
  assert.equal(level.puzzle, null);
});

test('puzzle device areas are kept clear of the authored enemy spawn points', () => {
  for (let number = 1; number <= 9; number += 1) {
    const level = createLevel(number);
    for (const spawn of level.enemySpawnPoints) {
      assert.ok(spawn.platform >= 0 && spawn.platform < 4, `level ${number} enemy should use a floor region`);
      for (const device of level.puzzle.devices) {
        assert.ok(Math.abs(spawn.x - device.x) >= 250, `level ${number} enemy overlaps puzzle device ${device.id}`);
      }
    }
  }
});
