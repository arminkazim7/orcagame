import test from 'node:test';
import assert from 'node:assert/strict';
import { createLevel } from '../../src/worlds/levels.js';
import { GAME_CONFIG } from '../../src/game-config.js';

test('the first three worlds use distinct authored-length puzzle levels', () => {
  for (let number = 1; number <= 12; number += 1) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.ok(level.puzzle?.devices?.length, `level ${number} should define puzzle devices`);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
  }
});


test('Kelp Forest levels use individual authored layouts and data-driven puzzles', () => {
  const expected = new Map([
    [10, 'tangled-forest'],
    [11, 'spore-gardens'],
    [12, 'kelp-cathedral']
  ]);
  for (const [number, puzzleId] of expected) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.equal(level.puzzle.id, puzzleId);
    assert.ok(level.puzzle.devices.length >= 4);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
    assert.equal(new Set(level.puzzle.devices.map(item => item.id)).size, level.puzzle.devices.length);
    for (const requirement of level.puzzle.required) {
      assert.ok(level.puzzle.devices.some(item => item.id === requirement.deviceId), `level ${number} requirement references a real device`);
    }
  }
  assert.equal(createLevel(12).puzzle.bossWeakness.windowMs, 2200);
});

test('later campaign levels keep their existing expanded world width', () => {
  const level = createLevel(13);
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
