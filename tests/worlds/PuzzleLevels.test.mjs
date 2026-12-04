import test from 'node:test';
import assert from 'node:assert/strict';
import { createLevel } from '../../src/worlds/levels.js';

test('all twenty-one campaign levels use distinct authored-length puzzle levels', () => {
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.ok(level.puzzle?.devices?.length, `level ${number} should define puzzle devices`);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
  }
});


test('all campaign levels have distinct authored platform and hazard geometry', () => {
  const signatures = new Set();
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    const signature = JSON.stringify({
      platforms: level.platforms.map(({ id, x, y, w, h, oneWay }) => ({ id, x, y, w, h, oneWay })),
      hazards: level.hazards.map(({ id, type, x, y, w, h }) => ({ id, type, x, y, w, h }))
    });
    assert.equal(signatures.has(signature), false, `level ${number} must not reuse another level's spatial layout`);
    signatures.add(signature);
  }
  assert.equal(signatures.size, 21);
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


test('Arctic Ice Shelf levels use distinct authored layouts and valid puzzle links', () => {
  const expected = new Map([
    [13, 'frozen-labyrinth'],
    [14, 'drifting-ice-fields'],
    [15, 'aurora-vault']
  ]);
  for (const [number, puzzleId] of expected) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.equal(level.puzzle.id, puzzleId);
    assert.ok(level.platforms.some(platform => platform.id === 'ice-shore' || platform.id === 'frozen-cove' || platform.id === 'final-shore'));
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
    assert.equal(new Set(level.puzzle.devices.map(item => item.id)).size, level.puzzle.devices.length);
    for (const requirement of level.puzzle.required) {
      assert.ok(level.puzzle.devices.some(item => item.id === requirement.deviceId), `level ${number} requirement references a real device`);
    }
    for (const plate of level.puzzle.devices.filter(item => item.type === 'plate')) {
      assert.ok(level.puzzle.devices.some(item => item.id === plate.linkedObject && item.pushable), `level ${number} plate links to its own pushable object`);
    }
    for (const current of level.puzzle.currents ?? []) {
      assert.ok(!current.when || level.puzzle.devices.some(item => item.id === current.when.deviceId), `level ${number} current condition references a real device`);
    }
  }
  assert.equal(createLevel(15).puzzle.bossWeakness.windowMs, 1900);
});

test('Pressure Stations uses its authored Hadal layout and valid current network', () => {
  const level = createLevel(16);
  assert.equal(level.width, 4800);
  assert.equal(level.puzzle.id, 'pressure-stations');
  assert.equal(new Set(level.puzzle.devices.map(item => item.id)).size, level.puzzle.devices.length);
  for (const requirement of level.puzzle.required) {
    assert.ok(level.puzzle.devices.some(item => item.id === requirement.deviceId));
  }
  for (const current of level.puzzle.currents) {
    assert.ok(level.puzzle.devices.some(item => item.id === current.when.deviceId));
  }
});

test('Black Smoker Fields defines a valid periodic phase and direct authored layout', () => {
  const level = createLevel(17);
  assert.equal(level.width, 4800);
  assert.equal(level.puzzle.id, 'black-smoker-fields');
  assert.equal(level.puzzle.phases.length, 1);
  const phaseIds = new Set(level.puzzle.phases.map(phase => phase.id));
  for (const current of level.puzzle.currents) {
    if (current.when?.phaseId) assert.ok(phaseIds.has(current.when.phaseId));
    if (current.when?.deviceId) assert.ok(level.puzzle.devices.some(item => item.id === current.when.deviceId));
  }
  const plate = level.puzzle.devices.find(item => item.id === 'smoker-cradle');
  assert.ok(level.puzzle.devices.some(item => item.id === plate.linkedObject && item.pushable));
});

test('Abyssal Engine uses its authored layout and gates the Hadal Sovereign', () => {
  const level = createLevel(18);
  assert.equal(level.width, 4800);
  assert.equal(level.puzzle.id, 'abyssal-engine');
  assert.equal(level.puzzle.bossWeakness.windowMs, 1700);
  assert.equal(new Set(level.puzzle.devices.map(item => item.id)).size, level.puzzle.devices.length);
  for (const requirement of level.puzzle.required) {
    assert.ok(level.puzzle.devices.some(item => item.id === requirement.deviceId));
  }
  for (const beam of level.puzzle.beams) {
    assert.ok(level.puzzle.devices.some(item => item.id === beam.deviceId));
  }
});

test('Nordic Realms levels use authored layouts and distinct rune/object puzzle chains', () => {
  const expected = new Map([
    [19, 'rune-fjords'],
    [20, 'roots-of-yggdrasil'],
    [21, 'ragnarok-sanctum']
  ]);
  for (const [number, puzzleId] of expected) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.equal(level.puzzle.id, puzzleId);
    assert.equal(level.exit.x + level.exit.w <= level.width, true);
    assert.equal(new Set(level.puzzle.devices.map(item => item.id)).size, level.puzzle.devices.length);
    for (const requirement of level.puzzle.required) {
      assert.ok(level.puzzle.devices.some(item => item.id === requirement.deviceId), `level ${number} requirement references a real device`);
    }
    for (const plate of level.puzzle.devices.filter(item => item.type === 'plate')) {
      assert.ok(level.puzzle.devices.some(item => item.id === plate.linkedObject && item.pushable), `level ${number} plate links to its own pushable object`);
    }
  }
  assert.equal(createLevel(21).puzzle.bossWeakness.windowMs, 1600);
  assert.equal(createLevel(20).puzzle.devices.filter(item => item.pushable).length, 2);
});

test('all migrated mirror rooms define valid reflected light networks', () => {
  for (const number of [4, 6, 13, 15, 20, 21]) {
    const level = createLevel(number);
    const network = level.puzzle.lightNetwork;
    const deviceIds = new Set(level.puzzle.devices.map(device => device.id));
    assert.ok(network, `level ${number} defines a light network`);
    assert.ok(network.sources.length > 0);
    assert.ok(network.mirrors.length > 0);
    assert.ok(network.receivers.length > 0);
    for (const mirror of network.mirrors) {
      assert.ok(deviceIds.has(mirror.deviceId));
      assert.equal(level.puzzle.devices.find(device => device.id === mirror.deviceId).type, 'rotate');
      assert.equal(mirror.normals.length, 4);
      for (const normal of mirror.normals) {
        assert.ok(Number.isFinite(normal.x) && Number.isFinite(normal.y));
        assert.ok(Math.hypot(normal.x, normal.y) > 0.9);
      }
    }
    for (const source of network.sources) {
      assert.ok(Number.isFinite(source.x) && Number.isFinite(source.y));
      assert.ok(Math.hypot(source.direction.x, source.direction.y) > 0);
      assert.ok(source.maxDistance > 0);
    }
    assert.ok(network.receivers.every(receiver => receiver.radius > 0));
    assert.equal(level.puzzle.beams, undefined);
  }
});

test('puzzle device areas are kept clear of the authored enemy spawn points', () => {
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    for (const spawn of level.enemySpawnPoints) {
      assert.ok(spawn.platform >= 0 && spawn.platform < level.platforms.length, `level ${number} enemy should reference a valid platform`);
      for (const device of level.puzzle.devices) {
        assert.ok(Math.abs(spawn.x - device.x) >= 250, `level ${number} enemy overlaps puzzle device ${device.id}`);
      }
    }
  }
});

test('all campaign puzzle graphs have valid device, phase, plate and beam references', () => {
  for (let number = 1; number <= 21; number += 1) {
    const puzzle = createLevel(number).puzzle;
    const devices = puzzle.devices;
    const byId = new Map(devices.map(item => [item.id, item]));
    const phaseIds = new Set((puzzle.phases ?? []).map(phase => phase.id));

    assert.equal(byId.size, devices.length, `level ${number} device IDs are unique`);
    for (const requirement of puzzle.required ?? []) {
      assert.ok(byId.has(requirement.deviceId), `level ${number} requirement references ${requirement.deviceId}`);
    }
    for (const id of puzzle.sequence ?? []) {
      assert.ok(byId.has(id), `level ${number} sequence references ${id}`);
    }
    for (const device of devices) {
      for (const requirement of device.requiresDevices ?? []) {
        assert.ok(byId.has(requirement.deviceId), `level ${number} device ${device.id} prerequisite references ${requirement.deviceId}`);
      }
    }
    for (const plate of devices.filter(item => item.type === 'plate')) {
      const linkedIds = plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : []);
      for (const linkedId of linkedIds) {
        assert.ok(byId.get(linkedId)?.pushable, `level ${number} plate ${plate.id} links to pushable device ${linkedId}`);
      }
      if (plate.requiredCount != null) assert.ok(Number.isInteger(plate.requiredCount) && plate.requiredCount > 0);
    }
    for (const item of devices.filter(device => device.pushable)) {
      assert.ok(item.bounds && item.stops?.length >= 2, `level ${number} pushable ${item.id} has bounds and recovery stops`);
    }
    for (const beam of puzzle.beams ?? []) {
      assert.ok(byId.has(beam.deviceId), `level ${number} beam references ${beam.deviceId}`);
    }
    for (const current of puzzle.currents ?? []) {
      const condition = current.when;
      if (condition?.phaseId) assert.ok(phaseIds.has(condition.phaseId), `level ${number} current references phase ${condition.phaseId}`);
      if (condition?.deviceId) assert.ok(byId.has(condition.deviceId), `level ${number} current references device ${condition.deviceId}`);
    }
    for (const phase of puzzle.phases ?? []) {
      assert.ok(phase.id && Number.isFinite(phase.periodMs) && phase.periodMs > 0);
      assert.ok(Number.isFinite(phase.activeMs) && phase.activeMs >= 0 && phase.activeMs <= phase.periodMs);
    }
  }
});
