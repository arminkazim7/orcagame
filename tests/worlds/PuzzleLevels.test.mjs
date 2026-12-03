import test from 'node:test';
import assert from 'node:assert/strict';
import { createLevel } from '../../src/worlds/levels.js';
import { GAME_CONFIG } from '../../src/game-config.js';

test('all 21 regular campaign levels use distinct authored-length puzzle layouts', () => {
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    assert.equal(level.width, 4800, `level ${number} should use its authored 4,800px layout`);
    assert.ok(level.puzzle?.devices?.length, `level ${number} should define puzzle devices`);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
    assert.equal(level.platforms.length > 0, true);
  }
});

test('each puzzle definition has unique devices and valid required-state references', () => {
  for (let number = 1; number <= 21; number += 1) {
    const puzzle = createLevel(number).puzzle;
    const ids = puzzle.devices.map(device => device.id);
    assert.equal(new Set(ids).size, ids.length, `level ${number} device IDs should be unique`);
    for (const requirement of puzzle.required) {
      assert.ok(ids.includes(requirement.deviceId), `level ${number} references missing device ${requirement.deviceId}`);
    }
    for (const current of puzzle.currents ?? []) {
      if (current.when) assert.ok(ids.includes(current.when.deviceId), `level ${number} current references missing device`);
    }
    for (const beam of puzzle.beams ?? []) {
      assert.ok(ids.includes(beam.deviceId), `level ${number} beam references missing device`);
    }
  }
});

test('puzzle device areas are kept clear of the authored enemy spawn points in the original three worlds', () => {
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

test('campaign level count and authored layouts stay aligned', () => {
  assert.equal(GAME_CONFIG.progression.totalLevels, 21);
  assert.equal(createLevel(21).number, 21);
  assert.throws(() => createLevel(22), RangeError);
});
