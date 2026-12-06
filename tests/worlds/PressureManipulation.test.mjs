import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { EncounterSystem } from '../../src/enemies/index.js';
import { createLevel } from '../../src/worlds/levels.js';

function setup({ pressureRelays = [] } = {}) {
  const events = [];
  const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzle.start({
    id: 'pressure-test',
    devices: [
      { id: 'burst-valve', type: 'toggle', x: 100, y: 100 },
      {
        id: 'pressure-core', type: 'move', x: 250, y: 100, positions: 2,
        pushable: true, pressureReactive: true, w: 40, h: 30,
        bounds: { minX: 200, maxX: 500, minY: 70, maxY: 130 },
        stops: [{ x: 250, y: 100 }, { x: 500, y: 100 }]
      }
    ],
    pressureEmitters: [{
      id: 'test-burst', deviceId: 'burst-valve', x: 100, y: 100,
      direction: { x: 1, y: 0 }, range: 400, halfAngle: 0.5,
      strength: 300, cooldownMs: 1000, objectIds: ['pressure-core']
    }],
    pressureRelays,
    required: [{ deviceId: 'burst-valve', value: true }]
  });
  const player = { x: 100, y: 90, width: 20, height: 20, vx: 0, vy: 0 };
  const input = { interact: false, isDown(action) { return action === 'interact' && this.interact; } };
  const actors = [{ player, input, index: 0 }];
  return { puzzle, events, player, input, actors };
}

test('activating a pressure valve applies a directional impulse to the player and authored reactive objects', () => {
  const { puzzle, events, player, input, actors } = setup();
  input.interact = true;
  puzzle.update(0.1, actors);
  assert.equal(player.vx, 0, 'the burst does not fire before its warning window');
  assert.ok(events.some(event => event.name === 'puzzle.pressureWarning'), 'the emitter announces its direction and warning window');
  puzzle.update(0.35, actors);
  assert.ok(player.vx > 0, 'player is propelled in the emitter direction after the warning');
  assert.ok(puzzle.objectPositions.get('pressure-core').x > 250, 'marked core receives the pressure impulse');
  const burst = events.find(event => event.name === 'puzzle.pressureBurst');
  assert.equal(burst.payload.affectedPlayers, 1);
  assert.equal(burst.payload.affectedObjects, 1);
});

test('pressure emitter cooldown prevents rapid toggle retriggers', () => {
  const { puzzle, events, input, actors } = setup();
  input.interact = true;
  puzzle.update(0.1, actors);
  puzzle.update(0.35, actors);
  input.interact = false;
  puzzle.update(0.1, actors);
  input.interact = true;
  puzzle.update(0.1, actors);
  input.interact = false;
  puzzle.update(0.1, actors);
  input.interact = true;
  puzzle.update(0.1, actors);
  puzzle.update(0.35, actors);
  assert.equal(events.filter(event => event.name === 'puzzle.pressureBurst').length, 1);
});

test('pressure impulse is transient across puzzle restore', () => {
  const { puzzle, input, actors } = setup();
  input.interact = true;
  puzzle.update(0.1, actors);
  const snapshot = puzzle.serialize();
  puzzle.restore(snapshot);
  assert.equal(puzzle.pressureObjectVelocities.size, 0);
  assert.equal(puzzle.pressureCooldowns.size, 0);
  assert.equal(puzzle.pressureWarnings.size, 0);
});

test('invalid pressure emitters are rejected during puzzle initialization', () => {
  const puzzle = new PuzzleSystem();
  assert.throws(() => puzzle.start({
    id: 'invalid-pressure',
    devices: [{ id: 'valve', type: 'toggle', x: 0, y: 0 }],
    pressureEmitters: [{
      id: 'bad-burst', deviceId: 'valve', x: 0, y: 0,
      direction: { x: 0, y: 0 }, range: 200, strength: 120
    }]
  }), /Invalid pressure emitter definition/);
});


test('pressure bursts affect both local co-op players inside the authored cone', () => {
  const { puzzle, events, player, input, actors } = setup();
  const secondPlayer = { x: 150, y: 90, width: 20, height: 20, vx: 0, vy: 0 };
  actors.push({ player: secondPlayer, input: { interact: false, isDown: () => false }, index: 1 });
  input.interact = true;
  puzzle.update(0.1, actors);
  puzzle.update(0.35, actors);
  assert.ok(player.vx > 0);
  assert.ok(secondPlayer.vx > 0);
  const burst = events.find(event => event.name === 'puzzle.pressureBurst');
  assert.equal(burst.payload.affectedPlayers, 2);
});

test('a pressure relay redirects a secondary pulse and reports its source', () => {
  const relay = {
    id: 'upper-relay', emitterId: 'test-burst', x: 200, y: 100,
    direction: { x: 0, y: -1 }, range: 300, halfAngle: 0.6,
    strengthMultiplier: 0.8
  };
  const { puzzle, events, input, actors } = setup({ pressureRelays: [relay] });
  input.interact = true;
  puzzle.update(0.1, actors);
  puzzle.update(0.35, actors);
  const redirected = events.find(event => event.name === 'puzzle.pressureBurst' && event.payload.relayId === 'upper-relay');
  assert.ok(redirected);
  assert.equal(redirected.payload.direction.y, -1);
  assert.equal(redirected.payload.strength, 240);
});

test('pressure relay definitions must reference an existing emitter and bounded direction', () => {
  const puzzle = new PuzzleSystem();
  assert.throws(() => puzzle.start({
    id: 'invalid-relay',
    devices: [{ id: 'valve', type: 'toggle', x: 0, y: 0 }],
    pressureEmitters: [{ id: 'burst', deviceId: 'valve', x: 0, y: 0, direction: { x: 1, y: 0 }, range: 200, strength: 120 }],
    pressureRelays: [{ id: 'orphan', emitterId: 'missing', x: 10, y: 0, direction: { x: 1, y: 0 }, range: 200 }]
  }), /Invalid pressure relay definition/);
});

test('Hadal campaign levels initialize pressure emitters and the engine relay', () => {
  for (const number of [16, 17, 18]) {
    const level = createLevel(number);
    const puzzle = new PuzzleSystem();
    assert.ok(level.puzzle.pressureEmitters.length > 0, `level ${number} has a pressure emitter`);
    assert.doesNotThrow(() => puzzle.start(level.puzzle));
  }
  const engine = createLevel(18).puzzle;
  assert.equal(engine.pressureRelays.length, 1);
  assert.equal(engine.pressureRelays[0].emitterId, engine.pressureEmitters[0].id);
  const stations = createLevel(16).puzzle;
  assert.equal(stations.devices.find(item => item.id === 'north-pressure-core').pressureReactive, true);
});


test('Pressure Stations burst moves the marked core into its linked cradle', () => {
  const level = createLevel(16);
  const puzzle = new PuzzleSystem();
  puzzle.start(level.puzzle);
  const player = { x: 700, y: 330, width: 20, height: 20, vx: 0, vy: 0 };
  const input = { interact: true, isDown(action) { return action === 'interact' && this.interact; } };
  const actors = [{ player, input, index: 0 }];
  puzzle.update(0.1, actors);
  puzzle.update(0.4, actors);
  input.interact = false;
  for (let frame = 0; frame < 80; frame += 1) puzzle.update(0.05, actors);
  assert.equal(puzzle.states.get('north-pressure-core'), 1);
  assert.equal(puzzle.states.get('north-pressure-cradle'), true);
});


test('Abyssal Engine relay redirects the coil burst into a solo-player firing lane', () => {
  const puzzle = new PuzzleSystem();
  puzzle.start(createLevel(18).puzzle);
  puzzle.states.set('hidden-echo-receiver', true);
  const player = { x: 3060, y: 270, width: 20, height: 20, vx: 0, vy: 0 };
  const input = { interact: true, isDown(action) { return action === 'interact' && this.interact; } };
  const actors = [{ player, input, index: 0 }];
  puzzle.update(0.1, actors);
  puzzle.update(0.4, actors);
  assert.ok(player.vx > 0, 'the east-facing relay catches the player in its cone');
  assert.ok(puzzle.pressurePulseMs.get('engine-crossflow-relay') > 0);
});


test('pressure bursts interrupt enemies in their cone and persist the stagger snapshot', () => {
  const emitted = [];
  const bus = { on() {}, emit(name, payload) { emitted.push({ name, payload }); } };
  const encounters = new EncounterSystem(bus, { rng: () => 0.5 });
  encounters.spawnEnemies({
    level: 16, difficulty: 'easy',
    platforms: [{ x: 0, y: 500, w: 900, h: 40 }],
    spawnPoints: [{ x: 300, y: 180, platform: 0 }], rng: () => 0.5
  });
  const enemy = encounters.getEnemiesForCollision()[0];
  assert.ok(enemy, 'the Hadal encounter has an enemy to interrupt');
  enemy.x = 220; enemy.y = 100;
  const interrupted = encounters.applyPressureBurst({
    x: 100, y: 100, range: 400, halfAngle: 0.55,
    direction: { x: 1, y: 0 }, strength: 220, emitterId: 'test-burst'
  });
  assert.equal(interrupted, 1);
  assert.equal(enemy.pressureStunMs, 0.55);
  assert.ok(enemy.pressureVx > 0);
  assert.ok(emitted.some(event => event.name === 'enemy.pressureInterrupted'));
  const snapshot = encounters.serializeEncounter();
  assert.ok(snapshot.enemies.some(saved => saved.pressureStunMs > 0));
  assert.equal(encounters.validateEncounterSnapshot(snapshot), true);
});


test('a Hadal pressure burst cancels an in-cone boss charge telegraph and enforces recovery', () => {
  const emitted = [];
  const bus = { on() {}, emit(name, payload) { emitted.push({ name, payload }); } };
  const encounters = new EncounterSystem(bus, { rng: () => 0.5 });
  const boss = encounters.spawnBoss({
    bossId: 'hadal-sovereign', difficulty: 'easy',
    arena: { x: 0, y: 100, w: 900, h: 400 }
  });
  boss.x = 220; boss.y = 100;
  boss.dashState = { phase: 'telegraph', timer: 0.5 };
  boss.attackTimer = 0.1;
  encounters.applyPressureBurst({
    x: 100, y: 130, range: 400, halfAngle: 0.6,
    direction: { x: 1, y: 0 }, strength: 220, emitterId: 'hadal-test'
  });
  assert.equal(boss.dashState, null, 'the visible telegraph is cancelled before the dash');
  assert.equal(boss.vx, 0, 'cancelled charge cannot retain dash velocity');
  assert.equal(boss.attackTimer, 1.25, 'the boss enters a bounded recovery window');
  assert.ok(emitted.some(event => event.name === 'boss.pressureInterrupted' &&
    event.payload.bossId === 'hadal-sovereign' && event.payload.recoveryMs === 1250));
});

test('pressure bursts cannot interrupt a Hadal boss outside the cone or after the telegraph', () => {
  const bus = { on() {}, emit() {} };
  const encounters = new EncounterSystem(bus, { rng: () => 0.5 });
  const boss = encounters.spawnBoss({
    bossId: 'hadal-sovereign', difficulty: 'easy',
    arena: { x: 0, y: 100, w: 900, h: 400 }
  });
  boss.x = 220; boss.y = 100;
  boss.dashState = { phase: 'telegraph', timer: 0.5 };
  encounters.applyPressureBurst({
    x: 100, y: 130, range: 400, halfAngle: 0.3,
    direction: { x: 0, y: -1 }, strength: 220
  });
  assert.equal(boss.dashState.phase, 'telegraph', 'a burst outside the cone does not cancel');
  boss.dashState = { phase: 'dashing', timer: 0.5 };
  encounters.applyPressureBurst({
    x: 100, y: 130, range: 400, halfAngle: 0.6,
    direction: { x: 1, y: 0 }, strength: 220
  });
  assert.equal(boss.dashState.phase, 'dashing', 'an already launched dash is not cancelled');
});
