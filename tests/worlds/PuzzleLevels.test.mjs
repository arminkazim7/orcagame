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

test('each world finale has a configured sonar weak-point window', () => {
  for (const number of [3, 6, 9, 12, 15, 18, 21]) {
    const weakness = createLevel(number).puzzle.bossWeakness;
    assert.ok(weakness?.label, `level ${number} should name its boss weak point`);
    assert.ok(weakness.windowMs > 0, `level ${number} should define a positive exposure window`);
  }
});

test('pushable puzzle devices define recoverable bounds and authored stops', () => {
  for (let number = 1; number <= 21; number += 1) {
    for (const device of createLevel(number).puzzle.devices.filter(item => item.pushable)) {
      assert.ok(device.bounds, `level ${number} pushable ${device.id} needs bounds`);
      assert.ok(device.stops?.length >= 2, `level ${number} pushable ${device.id} needs at least two stops`);
      assert.ok(device.bounds.minX <= device.stops[0].x && device.bounds.maxX >= device.stops.at(-1).x,
        `level ${number} pushable ${device.id} stops must fit inside bounds`);
    }
  }
});

test('current-driven pushable puzzles have a current field across each object start', () => {
  for (let number = 1; number <= 21; number += 1) {
    const puzzle = createLevel(number).puzzle;
    for (const object of puzzle.devices.filter(item => item.pushable)) {
      if (!(puzzle.currents ?? []).length) continue;
      const covered = puzzle.currents.some(current =>
        object.x + (object.w ?? 48) / 2 > current.x &&
        object.x - (object.w ?? 48) / 2 < current.x + current.w &&
        object.y + (object.h ?? 38) / 2 > current.y &&
        object.y - (object.h ?? 38) / 2 < current.y + current.h
      );
      assert.ok(covered, `level ${number} pushable ${object.id} should start in a current field`);
    }
  }
});
