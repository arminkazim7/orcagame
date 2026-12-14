import test from 'node:test';
import assert from 'node:assert/strict';
import { createLevel, createBonusLevel, createFinalLevel } from '../../src/worlds/levels.js';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

test('all twenty-one campaign levels use distinct authored-length puzzle levels', () => {
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    assert.equal(level.width, 4800);
    assert.ok(level.puzzle?.devices?.length, `level ${number} should define puzzle devices`);
    assert.equal(level.platforms.some(platform => platform.oneWay), false, `level ${number} should not retain jump-and-run platforms`);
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


test('Kelp Forest kelp fields use valid device conditions and safe gate geometry', () => {
  const level = createLevel(10);
  const fields = level.puzzle.kelpFields;
  assert.equal(fields.length, 2);
  for (const field of fields) {
    assert.ok(Number.isFinite(field.x) && Number.isFinite(field.y));
    assert.ok(field.w > 0 && field.h > 0);
    if (field.when?.deviceId) assert.ok(level.puzzle.devices.some(device => device.id === field.when.deviceId));
    if (field.gate) {
      assert.ok(field.gate.w > 0 && field.gate.h > 0);
      assert.ok(field.gate.x >= field.x && field.gate.x + field.gate.w <= field.x + field.w);
      assert.ok(field.gate.y >= field.y && field.gate.y + field.gate.h <= field.y + field.h);
    }
  }
});

test('Level 14 authors three bounded rigid ice floes with matching basin buoyancy', () => {
  const config = createLevel(14).puzzle;
  assert.equal(config.iceFloes.length, 3);
  for (const floe of config.iceFloes) {
    const device = config.devices.find(item => item.id === floe.id);
    assert.ok(device?.pushable);
    assert.ok(floe.mass >= 0.5 && floe.mass <= 5);
    const basin = config.waterVolumes.find(volume => volume.objectIds?.includes(floe.id));
    assert.ok(basin, `${floe.id} has an explicit buoyancy basin`);
    assert.ok(device.bounds.minX <= floe.recovery.x && device.bounds.maxX >= floe.recovery.x);
  }
  const puzzle = new PuzzleSystem(); puzzle.start(config);
  assert.equal(puzzle.iceFloeMotion.size, 3);
});

test('Rune Fjords authors optional sonar surfaces with distinct material profiles', () => {
  const config = createLevel(19).puzzle;
  assert.deepEqual(config.echoSurfaces.map(surface => surface.material), ['stone', 'crystal', 'soft', 'absorbing']);
  assert.equal(config.required.some(item => item.deviceId.startsWith('fjord-') && item.deviceId.includes('return')), false,
    'the optional material study does not add mandatory puzzle requirements');
  const runtime = new PuzzleSystem();
  assert.doesNotThrow(() => runtime.start(config));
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
  const core = level.puzzle.devices.find(item => item.id === 'north-pressure-core');
  assert.equal(core.pressureReactive, true);
  assert.ok(level.puzzle.devices.some(item => item.id === 'north-pressure-cradle' && item.linkedObject === core.id));
  assert.ok(level.puzzle.pressureEmitters.some(emitter => emitter.objectIds.includes(core.id)));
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
  const network = level.puzzle.lightNetwork;
  assert.ok(network.sources.length > 0, 'the engine routes light from authored sources');
  assert.equal(level.puzzle.pressureRelays.length, 1);
  assert.equal(level.puzzle.pressureRelays[0].emitterId, level.puzzle.pressureEmitters[0].id);
  for (const mirror of network.mirrors) {
    assert.ok(level.puzzle.devices.some(item => item.id === mirror.deviceId), `mirror ${mirror.deviceId} is a real device`);
  }
  for (const receiver of network.receivers) {
    assert.ok(level.puzzle.devices.some(item => item.id === receiver.id), `receiver ${receiver.id} is a real device`);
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

test('puzzle device areas are kept clear of the authored enemy spawn points', () => {
  for (let number = 1; number <= 21; number += 1) {
    const level = createLevel(number);
    for (const spawn of level.enemySpawnPoints) {
      assert.ok(spawn.platform >= 0 && spawn.platform < level.platforms.length, `level ${number} enemy should reference a valid platform`);
      // Light receivers are passive targets that enemies cannot block or trigger; every other device keeps its clearance.
      for (const device of level.puzzle.devices.filter(item => item.type !== 'receiver')) {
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
    for (const field of puzzle.magneticFields ?? []) {
      const controller = byId.get(field.controllerDeviceId);
      assert.equal(controller?.type, 'polarity', `level ${number} magnetic field ${field.id} uses a polarity controller`);
      assert.ok(Number.isFinite(field.x) && Number.isFinite(field.y));
      assert.ok(Number.isFinite(field.radius) && field.radius > 0);
      assert.ok(Number.isFinite(field.strength) && field.strength > 0);
      assert.ok(field.objectIds.length > 0);
      for (const objectId of field.objectIds) {
        assert.equal(byId.get(objectId)?.pushable, true, `level ${number} magnetic field targets a pushable object`);
        assert.equal(byId.get(objectId)?.magnetic, true, `level ${number} magnetic field targets a marked magnetic object`);
      }
      if (field.when?.deviceId) assert.ok(byId.has(field.when.deviceId));
      if (field.when?.phaseId) assert.ok(phaseIds.has(field.when.phaseId));
    }
    for (const item of devices.filter(device => device.pushable)) {
      assert.ok(item.bounds && item.stops?.length >= 2, `level ${number} pushable ${item.id} has bounds and recovery stops`);
    }
    for (const beam of puzzle.beams ?? []) {
      assert.ok(byId.has(beam.deviceId), `level ${number} beam references ${beam.deviceId}`);
    }
    if (puzzle.lightNetwork) {
      for (const mirror of puzzle.lightNetwork.mirrors ?? []) {
        assert.ok(byId.has(mirror.deviceId), `level ${number} light mirror references ${mirror.deviceId}`);
        assert.equal(byId.get(mirror.deviceId).type, 'rotate');
        assert.equal(mirror.normals.length, 4);
      }
      for (const receiver of puzzle.lightNetwork.receivers ?? []) {
        assert.ok(byId.has(receiver.id), `level ${number} light receiver references ${receiver.id}`);
        assert.equal(byId.get(receiver.id).type, 'receiver');
        assert.equal(byId.get(receiver.id).external, true);
      }
      for (const prism of puzzle.lightNetwork.prisms ?? []) {
        assert.ok(prism.id && Number.isFinite(prism.x) && Number.isFinite(prism.y));
        assert.ok(Number.isFinite(prism.radius) && prism.radius > 0);
        assert.ok(prism.outputs.length >= 2 && prism.outputs.length <= 4);
        for (const output of prism.outputs) {
          assert.ok(Number.isFinite(output.angle));
          assert.equal(typeof output.color, 'string');
        }
      }
      for (const prism of puzzle.lightNetwork.prisms ?? []) {
        assert.ok(prism.id && Number.isFinite(prism.x) && Number.isFinite(prism.y));
        assert.ok(Number.isFinite(prism.radius) && prism.radius > 0);
        assert.ok(prism.outputs.length >= 2 && prism.outputs.length <= 4);
        for (const output of prism.outputs) {
          assert.ok(Number.isFinite(output.angle));
          assert.equal(typeof output.color, 'string');
        }
      }
    }
    for (const emitter of puzzle.pressureEmitters ?? []) {
      assert.ok(emitter.id && Number.isFinite(emitter.x) && Number.isFinite(emitter.y));
      assert.ok(['toggle', 'activate'].includes(byId.get(emitter.deviceId)?.type));
      assert.ok(Number.isFinite(emitter.direction?.x) && Number.isFinite(emitter.direction?.y));
      assert.ok(Math.hypot(emitter.direction.x, emitter.direction.y) > 0);
      assert.ok(emitter.range >= 80 && emitter.range <= 1400);
      assert.ok(emitter.strength >= 40 && emitter.strength <= 360);
      for (const id of emitter.objectIds ?? []) {
        assert.equal(byId.get(id)?.pushable, true);
        assert.equal(byId.get(id)?.pressureReactive, true);
      }
    }
    for (const gate of puzzle.gates ?? []) {
      assert.ok(gate.id && Number.isFinite(gate.x) && Number.isFinite(gate.y) && gate.w > 0 && gate.h > 0);
      assert.ok(byId.has(gate.when?.deviceId), `level ${number} puzzle gate references a real device`);
    }
    for (const current of puzzle.currents ?? []) {
      const condition = current.when;
      if (condition?.phaseId) assert.ok(phaseIds.has(condition.phaseId), `level ${number} current references phase ${condition.phaseId}`);
      if (condition?.deviceId) assert.ok(byId.has(condition.deviceId), `level ${number} current references device ${condition.deviceId}`);
    }
    for (const companion of puzzle.companions ?? []) {
      assert.ok(companion.id && Number.isFinite(companion.x) && Number.isFinite(companion.y));
      assert.ok(companion.bounds && companion.bounds.minX <= companion.x && companion.bounds.maxX >= companion.x);
      assert.ok(companion.bounds.minY <= companion.y && companion.bounds.maxY >= companion.y);
      for (const task of companion.tasks ?? []) {
        assert.equal(byId.get(task.deviceId)?.type, 'activate', `level ${number} companion task targets an activate device`);
        assert.equal((puzzle.sequence ?? []).includes(task.deviceId), false, `level ${number} companion task does not bypass an ordered sequence`);
      }
    }
    for (const phase of puzzle.phases ?? []) {
      assert.ok(phase.id && Number.isFinite(phase.periodMs) && phase.periodMs > 0);
      assert.ok(Number.isFinite(phase.activeMs) && phase.activeMs >= 0 && phase.activeMs <= phase.periodMs);
    }
    for (const emitter of puzzle.pressureEmitters ?? []) {
      assert.ok(emitter.id && Number.isFinite(emitter.x) && Number.isFinite(emitter.y));
      assert.ok(['toggle', 'activate'].includes(byId.get(emitter.deviceId)?.type));
      assert.ok(Number.isFinite(emitter.range) && emitter.range >= 80 && emitter.range <= 1400);
      assert.ok(Number.isFinite(emitter.strength) && emitter.strength >= 40 && emitter.strength <= 360);
      for (const objectId of emitter.objectIds ?? []) assert.equal(byId.get(objectId)?.pressureReactive, true);
      if (emitter.when?.deviceId) assert.ok(byId.has(emitter.when.deviceId));
      if (emitter.when?.phaseId) assert.ok(phaseIds.has(emitter.when.phaseId));
    }
    for (const relay of puzzle.pressureRelays ?? []) {
      assert.ok(relay.id && Number.isFinite(relay.x) && Number.isFinite(relay.y));
      assert.ok((puzzle.pressureEmitters ?? []).some(emitter => emitter.id === relay.emitterId));
      assert.ok(Number.isFinite(relay.range) && relay.range >= 80 && relay.range <= 1000);
      assert.ok(Number.isFinite(relay.strengthMultiplier ?? 0.8));
      for (const objectId of relay.objectIds ?? []) assert.equal(byId.get(objectId)?.pressureReactive, true);
    }
  }
});

test('the first three puzzle routes use varied vertical positions rather than one flat row', () => {
  for (const number of [1, 2, 3]) {
    const devices = createLevel(number).puzzle.devices;
    const heights = devices.map(item => item.y);
    assert.ok(Math.max(...heights) - Math.min(...heights) >= 100, `level ${number} should use at least 100px of vertical variation`);
    assert.ok(new Set(heights).size >= 3, `level ${number} should use at least three device heights`);
  }
  const firstLevel = createLevel(1).puzzle;
  assert.equal(firstLevel.currents.length, 4, 'the four awakened reef mechanisms open their currents');
  assert.equal(firstLevel.gates.length, 1, 'the bubble mechanism opens a physically sealed upper grotto');
  assert.deepEqual(firstLevel.gates[0].when, { deviceId: 'bubble-vent', value: true });
  assert.ok(firstLevel.devices.some(item => item.id === 'bubble-vent'), 'the first level teaches a mechanism that changes the route');
  const seedshot = firstLevel.devices.find(item => item.id === 'seedshot-bud');
  assert.equal(seedshot?.shootable, true, 'the optional coral target is triggered by projectiles');
  assert.equal(seedshot?.temporaryMs, 14000);
  assert.equal(firstLevel.required.some(item => item.deviceId === 'seedshot-bud'), false,
    'Seedshot remains an optional side route, not a campaign gate');
  assert.deepEqual(firstLevel.growths[0].when, { deviceId: 'seedshot-bud', value: true });
  assert.equal(firstLevel.growths[0].oneWay, true, 'the grown shelf is a temporary landable route');
  for (const current of firstLevel.currents) {
    assert.ok(firstLevel.devices.some(item => item.id === current.when.deviceId), 'each current is linked to a real switch');
  }
});


test('all seven Echo Trials and the Convergence finale use independent, valid puzzle graphs', () => {
  const ids = new Set();
  const levels = Array.from({ length: 7 }, (_, index) => createBonusLevel(index + 1));
  levels.push(createFinalLevel());
  for (const [index, level] of levels.entries()) {
    const puzzle = level.puzzle;
    assert.ok(puzzle?.devices?.length, `special stage ${index + 1} has its own puzzle`);
    assert.equal(ids.has(puzzle.id), false, `special stage ${index + 1} puzzle ID is unique`);
    ids.add(puzzle.id);
    const byId = new Map(puzzle.devices.map(item => [item.id, item]));
    assert.equal(byId.size, puzzle.devices.length, `special stage ${index + 1} device IDs are unique`);
    for (const requirement of puzzle.required ?? []) {
      assert.ok(byId.has(requirement.deviceId), `special stage ${index + 1} required device exists`);
    }
    for (const sequenceId of puzzle.sequence ?? []) {
      assert.ok(byId.has(sequenceId), `special stage ${index + 1} sequence device exists`);
    }
    for (const device of puzzle.devices) {
      for (const requirement of device.requiresDevices ?? []) {
        assert.ok(byId.has(requirement.deviceId), `special stage ${index + 1} prerequisite ${requirement.deviceId} exists`);
      }
      if (device.pushable) assert.ok(device.bounds && device.stops?.length >= 2);
    }
    for (const plate of puzzle.devices.filter(item => item.type === 'plate')) {
      assert.ok(byId.get(plate.linkedObject)?.pushable, `special stage ${index + 1} plate links to a pushable`);
    }
    const phaseIds = new Set((puzzle.phases ?? []).map(phase => phase.id));
    for (const current of puzzle.currents ?? []) {
      if (current.when?.phaseId) assert.ok(phaseIds.has(current.when.phaseId));
      if (current.when?.deviceId) assert.ok(byId.has(current.when.deviceId));
    }
    if (puzzle.lightNetwork) {
      for (const mirror of puzzle.lightNetwork.mirrors ?? []) assert.equal(byId.get(mirror.deviceId)?.type, 'rotate');
      for (const receiver of puzzle.lightNetwork.receivers ?? []) assert.equal(byId.get(receiver.id)?.external, true);
    }
  }
});



test('all Seven Echoes and the Convergence finale use progression-gated gravity-well puzzles', () => {
  const stages = Array.from({ length: 7 }, (_, index) => createBonusLevel(index + 1));
  stages.push(createFinalLevel());

  for (const [index, stage] of stages.entries()) {
    const puzzle = stage.puzzle;
    assert.equal(puzzle.magneticFields?.length, 1, `special stage ${index + 1} has one deliberate gravity-well challenge`);
    const field = puzzle.magneticFields[0];
    const byId = new Map(puzzle.devices.map(device => [device.id, device]));
    const runtime = new PuzzleSystem();
    assert.doesNotThrow(() => runtime.start(puzzle), `special stage ${index + 1} gravity data should validate`);

    const controller = byId.get(field.controllerDeviceId);
    assert.equal(controller?.type, 'polarity');
    const requiredPolarity = puzzle.required.find(item => item.deviceId === controller.id);
    assert.ok([1, 2].includes(requiredPolarity?.value), 'the puzzle requires an explicit attract or repel state');

    assert.ok(field.when?.deviceId, 'the field is gated by the stage progression');
    assert.equal(byId.has(field.when.deviceId), true, 'the field prerequisite references an authored device');
    assert.ok(puzzle.required.some(item => item.deviceId === field.when.deviceId && item.value === field.when.value),
      'the field prerequisite is part of the stage objective');

    assert.equal(field.objectIds.length, 1, 'each stage has one explicit gravity target');
    const targetId = field.objectIds[0];
    const target = byId.get(targetId);
    assert.equal(target?.pushable, true);
    assert.equal(target?.magnetic, true);
    assert.equal(puzzle.required.find(item => item.deviceId === targetId)?.value, target?.target,
      'the gravity target must reach its authored stop');
    const linkedCradles = puzzle.devices.filter(device => device.type === 'plate' && device.linkedObject === targetId);
    assert.equal(linkedCradles.length, 1, 'the gravity target has one unambiguous linked cradle');
    assert.ok(puzzle.required.some(item => item.deviceId === linkedCradles[0].id && item.value === true),
      'the linked cradle is part of the stage objective');
  }
});


test('Hadal Depths levels author pressure bursts as distinct from their current lanes', () => {
  for (const number of [16, 17, 18]) {
    const puzzle = createLevel(number).puzzle;
    assert.ok(puzzle.pressureEmitters?.length, `level ${number} should teach or use pressure bursts`);
    for (const emitter of puzzle.pressureEmitters) {
      assert.ok(puzzle.devices.some(device => device.id === emitter.deviceId));
    }
  }
  const smoker = createLevel(17).puzzle;
  assert.equal(smoker.devices.find(device => device.id === 'smoker-core').pressureReactive, true);
  assert.ok(smoker.pressureEmitters.some(emitter => emitter.objectIds?.includes('smoker-core')));
  const engine = createLevel(18).puzzle;
  assert.equal(engine.pressureRelays?.length, 1);
  assert.equal(engine.pressureRelays[0].emitterId, engine.pressureEmitters[0].id);
});


test('Ragnarok Sanctum authors an optional co-op role secret with a solo fallback', () => {
  const puzzle = createLevel(21).puzzle;
  assert.equal(puzzle.cooperativeGroups.length, 1);
  const group = puzzle.cooperativeGroups[0];
  assert.deepEqual(group.roles.map(role => role.playerIndex), [0, 1]);
  assert.ok(group.roles.every(role => puzzle.devices.some(device => device.id === role.plateId && device.type === 'plate')));
  assert.ok(puzzle.devices.some(device => device.id === group.soloFallbackDeviceId && device.type === 'activate'));
  assert.ok(puzzle.devices.some(device => device.id === group.outputDeviceId && device.external === true));
  assert.equal(puzzle.required.some(item => item.deviceId === group.outputDeviceId), false,
    'the optional role secret must not gate solo campaign completion');
  assert.doesNotThrow(() => new PuzzleSystem().start(puzzle));
});


test('Anemone Gardens authors an optional, validated whistle resonator', () => {
  const puzzle = createLevel(2).puzzle;
  const resonator = puzzle.devices.find(device => device.id === 'garden-resonator');
  assert.equal(resonator?.type, 'activate');
  assert.equal(resonator?.resonant, true);
  assert.deepEqual(resonator?.listensTo, ['whistle']);
  assert.equal(resonator?.optionalOnRestore, true);
  assert.equal(puzzle.required.some(requirement => requirement.deviceId === resonator.id), false,
    'the first voice lesson cannot block solo campaign completion');
  assert.doesNotThrow(() => new PuzzleSystem().start(puzzle));
});


test('Anemone Gardens authors a shell-plate-gated optional glowfish attractor', () => {
  const config = PUZZLE_LEVELS[2];
  const school = config.schools.find(item => item.id === 'glowfish-school');
  assert.deepEqual(school.responseTags, ['attractible']);
  assert.deepEqual(config.ecosystemFields, [{
    id: 'garden-cache-school-attractor', type: 'attract', shape: 'circle',
    center: [3650, 420], radius: 520, strength: 24, falloff: 'smoothstep',
    targets: ['attractible'], source_id: 'shell-plate', max_acceleration: 24
  }]);
  assert.equal(config.required.some(item => item.deviceId === 'garden-ecosystem-plate'), false,
    'the ecosystem cache remains optional');
});


test('Colossus Sanctuary keeps its authored shared-field polarity and cradle conditions', () => {
  const config = PUZZLE_LEVELS[6];
  const core = config.devices.find(item => item.id === 'colossus-magnetic-core');
  assert.equal(config.magneticFields, undefined);
  assert.deepEqual(core.fieldResponseTags, ['attractible', 'repellible']);
  assert.deepEqual(config.ecosystemFields.map(field => ({
    id: field.id, type: field.type, source_id: field.source_id,
    source_value: field.source_value, when: field.when
  })), [
    {
      id: 'colossus-west-attractor', type: 'attract', source_id: 'colossus-attractor',
      source_value: 1, when: { deviceId: 'colossus-core-cradle-west', value: false }
    },
    {
      id: 'colossus-east-repeller', type: 'repel', source_id: 'colossus-repeller',
      source_value: 2, when: { deviceId: 'colossus-core-cradle-west', value: true }
    }
  ]);
  assert.doesNotThrow(() => new PuzzleSystem().start(config));
});
