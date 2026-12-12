import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { LightBeamSystem } from '../../src/worlds/LightBeamSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';
import { EncounterSystem, BOSS_DEFS } from '../../src/enemies/index.js';
import { createLevel, createBonusLevel, createFinalLevel } from '../../src/worlds/levels.js';

function harness(config) {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const controls = { interact: false, sonar: false, isDown(action) { return this[action] === true; } };
  const player = { x: 0, y: 0, vx: 0, vy: 0, width: 30, height: 24 };
  const actor = { index: 0, player, input: controls };
  const lightBeams = new LightBeamSystem();
  lightBeams.configure(config?.lightNetwork ?? null, []);
  const tick = () => {
    puzzles.update(1 / 60, [actor]);
    const result = lightBeams.update(puzzles.states);
    for (const receiver of result.receivers) puzzles.setExternalState(receiver.id, receiver.active);
  };
  return { puzzles, events, controls, player, actor, lightBeams, tick };
}

test('PuzzleSystem runs and atomically commits an authored predator-prey frame', () => {
  const config = {
    id: 'live-hunt-test',
    devices: [],
    predatorPrey: {
      species: [
        { species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 20, cooldown_seconds: 2 },
        { species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 0, cooldown_seconds: 0 }
      ],
      relationships: [{
        id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
        prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'remain_absent'
      }],
      roster: [
        { id: 'hunter-1', species_id: 'reef-hunter', x: 100, y: 100, active: true },
        { id: 'minnow-1', species_id: 'silver-minnow', x: 110, y: 100, active: true }
      ],
      bounds: [0, 0, 500, 300]
    }
  };
  const h = harness(config);
  for (let index = 0; index < 8; index += 1) h.puzzles.update(0.1, []);
  const state = h.puzzles.serialize().predatorPrey;
  assert.equal(state.roster.find(actor => actor.id === 'minnow-1').active, false);
  assert.equal(state.roster.find(actor => actor.id === 'minnow-1').lifecycleState, 'consumed');
  assert.equal(state.roster.find(actor => actor.id === 'hunter-1').huntState, 'cooldown');
  assert.equal(state.processedEventIds?.length ?? h.puzzles.serialize().processedHuntEventIds.length, 1);
  assert.equal(state.assignments.length, 0);
  assert.equal(h.events.filter(event => event.name === 'puzzle.predatorPreyOutcome').length, 1);
  const restored = harness(config);
  assert.equal(restored.puzzles.restore(h.puzzles.serialize()), true);
  assert.equal(restored.puzzles.serialize().predatorPrey.roster
    .find(actor => actor.id === 'minnow-1').lifecycleState, 'consumed');
  assert.equal(restored.puzzles.serialize().processedHuntEventIds.length, 1);
});

test('Level 2 authors a switch-gated flee-light field for the glowfish school', () => {
  const h = harness(PUZZLE_LEVELS[2]);
  const lamp = PUZZLE_LEVELS[2].devices.find(device => device.id === 'garden-flee-lamp');
  const field = h.puzzles.ecosystemFields.find(item => item.id === 'garden-flee-lamp-field');
  assert.equal(lamp?.type, 'toggle');
  assert.equal(h.puzzles.states.get('garden-flee-lamp'), false);
  assert.equal(field?.type, 'flee_light');
  assert.equal(field?.source_id, 'garden-flee-lamp');
  assert.equal(field?.occlusion, 'solid_geometry');
  assert.ok(PUZZLE_LEVELS[2].schools[0].responseTags.includes('flee_light'));
  assert.equal(PUZZLE_LEVELS[2].schools[0].holdForDeviceId, 'garden-ecosystem-plate');
  assert.ok(!PUZZLE_LEVELS[2].required.some(item => item.deviceId === 'garden-flee-lamp'),
    'the lamp remains an optional solo puzzle interaction');
  h.player.x = 3105; h.player.y = 288;
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.states.get('garden-flee-lamp'), true, 'the player can switch the lamp on');
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.states.get('garden-flee-lamp'), false, 'the player can switch the lamp back off');
});


test('Level 2 authors a solid baffle between the flee-light lamp and school route', () => {
  const baffle = createLevel(2).platforms.find(platform => platform.id === 'garden-flee-light-baffle');
  assert.deepEqual(
    baffle && { x: baffle.x, y: baffle.y, w: baffle.w, h: baffle.h },
    { x: 3350, y: 330, w: 20, h: 26 },
  );
});

test('ecosystem fields steer explicitly tagged movable puzzle objects with bounded collision-safe motion', () => {
  const config = {
    id: 'movable-ecosystem-field',
    devices: [
      { id: 'field-switch', type: 'toggle', x: 100, y: 100 },
      { id: 'field-shell', type: 'activate', x: 260, y: 100, pushable: true,
        w: 30, h: 24, bounds: { minX: 40, maxX: 300, minY: 70, maxY: 130 },
        fieldResponseTags: ['attractible'] }
    ],
    ecosystemFields: [{
      id: 'shell-attractor', type: 'attract', shape: 'circle', center: [100, 100],
      radius: 220, strength: 180, falloff: 'linear', targets: ['attractible'],
      source_id: 'field-switch', max_acceleration: 180
    }]
  };
  const make = () => { const puzzles = new PuzzleSystem(); puzzles.start(config); return puzzles; };
  const inactive = make(), active = make();
  inactive.update(0.05, []);
  active.states.set('field-switch', true);
  active.update(0.05, []);
  assert.equal(inactive.objectPositions.get('field-shell').x, 260,
    'a source-gated field is inert while its switch is off');
  assert.ok(active.objectPositions.get('field-shell').x < 260,
    'the tagged movable object is attracted when its source is active');
  assert.ok(active.objectPositions.get('field-shell').x >= 40,
    'field movement remains inside the authored object bounds');
  assert.equal(active.isComplete(), false, 'field influence does not complete puzzle objectives');
});

test('Level 2 flee-light changes school steering and solid geometry casts a true shadow', () => {
  const step = (lampOn, collisionRects = [], schoolY = 420) => {
    const puzzles = new PuzzleSystem();
    puzzles.start(PUZZLE_LEVELS[2]);
    for (const id of ['blue-anemone', 'crosscurrent-anemone', 'shell-plate', 'hollow-anemone']) {
      puzzles.states.set(id, true);
    }
    puzzles.states.set('garden-flee-lamp', lampOn);
    const school = puzzles.schools[0];
    school.x = 3400; school.y = schoolY;
    puzzles.update(0.1, [], null, [], collisionRects);
    return school.x;
  };
  const lampOff = step(false);
  const lampOn = step(true);
  const authoredBaffle = createLevel(2).platforms.find(platform => platform.id === 'garden-flee-light-baffle');
  assert.ok(authoredBaffle && !authoredBaffle.oneWay, 'the authored baffle is solid world geometry');
  const lampOffInShadowLane = step(false, [], 300);
  const shadowed = step(true, [{ x: authoredBaffle.x, y: authoredBaffle.y, w: authoredBaffle.w, h: authoredBaffle.h }], 300);
  assert.ok(lampOn > lampOff, 'an exposed school receives flee-light acceleration away from the lamp');
  assert.ok(Math.abs(shadowed - lampOffInShadowLane) < 1e-8,
    'a solid wall blocks the light field without blocking the school movement path');
});

test('sonar pulse emits a per-player scan event with its world-space origin and range', () => {
  const h = harness({ id: 'journal-sonar-test', sonarRange: 540, devices: [] });
  h.player.x = 100; h.player.y = 80; h.controls.sonar = true; h.tick();
  const pulse = h.events.find(event => event.name === 'player.sonarPulse');
  assert.deepEqual(pulse.payload, { puzzleId: 'journal-sonar-test', playerIndex: 0, originX: 115, originY: 92, range: 540 });
  h.tick();
  assert.equal(h.events.filter(event => event.name === 'player.sonarPulse').length, 1, 'holding sonar does not repeat pulses');
});

test('kelp fields grow and retract from puzzle conditions while responding to active water flow', () => {
  const config = {
    id: 'kelp-growth-test',
    devices: [{ id: 'fan', type: 'rotate', x: 300, y: 300 }],
    currents: [{ x: 0, y: 0, w: 120, h: 100, vx: 200, vy: 0, when: { deviceId: 'fan', value: 1 } }],
    kelpFields: [{
      id: 'root-gate', x: 0, y: 0, w: 120, h: 100, growthRate: 1,
      initialGrowth: 0, flowResponse: 1, entangleStrength: 0.5,
      when: { deviceId: 'fan', value: 1 },
      gate: { x: 48, y: 0, w: 24, h: 100 }, gateThreshold: 0.9
    }]
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);
  const field = puzzles.kelpFields[0];
  assert.equal(field.growth, 0);
  puzzles.states.set('fan', 1);
  puzzles.update(0.1, []);
  assert.ok(field.growth > 0.1, 'flow accelerates bounded growth');
  assert.ok(field.flowX > 0, 'the field records the active current direction');
  for (let i = 0; i < 12; i += 1) puzzles.update(0.1, []);
  assert.equal(field.growth, 1, 'growth is clamped at its full stage');
  puzzles.states.set('fan', 0);
  puzzles.update(0.1, []);
  assert.ok(field.growth < 1, 'the kelp retracts when its controlling fan changes state');
  assert.equal(field.flowX, 0, 'inactive current no longer bends the kelp');
});

test('kelp entanglement gently damps motion without immobilizing players and emits contact transitions once', () => {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start({
    id: 'kelp-contact-test',
    kelpFields: [{ id: 'tangle', x: 0, y: 0, w: 100, h: 80, initialGrowth: 1, entangleStrength: 0.8 }]
  });
  const player = { x: 10, y: 10, width: 24, height: 20, vx: 140, vy: -60 };
  const actor = { index: 0, player };
  puzzles.update(0.1, [actor]);
  assert.ok(player.vx > 0 && player.vx < 140);
  assert.ok(player.vy < 0 && player.vy > -60);
  assert.equal(events.filter(event => event.name === 'puzzle.kelpEntangled').length, 1);
  puzzles.update(0.1, [actor]);
  assert.equal(events.filter(event => event.name === 'puzzle.kelpEntangled').length, 1, 'continuous contact does not spam events');
  player.x = 140;
  puzzles.update(0.1, [actor]);
  assert.equal(events.filter(event => event.name === 'puzzle.kelpFreed').length, 1);
});

test('kelp growth survives save restore, accepts legacy snapshots, and rejects invalid growth data', () => {
  const config = {
    id: 'kelp-save-test',
    devices: [{ id: 'fan', type: 'toggle', x: 300, y: 300 }],
    kelpFields: [{ id: 'vine', x: 0, y: 0, w: 100, h: 80, initialGrowth: 0.25, when: { deviceId: 'fan', value: true } }]
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);
  puzzles.states.set('fan', true);
  puzzles.update(0.2, []);
  const snapshot = puzzles.serialize();
  const restoredEvents = [];
  const restored = new PuzzleSystem({ emit: (name, payload) => restoredEvents.push({ name, payload }) });
  restored.start(config);
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.kelpFields[0].growth, snapshot.kelpGrowth.vine);

  const legacy = { ...snapshot };
  delete legacy.kelpGrowth;
  assert.equal(restored.restore(legacy), true);
  assert.equal(restored.kelpFields[0].growth, 0.25, 'legacy snapshots use the authored initial growth stage');
  assert.throws(() => restored.validateSnapshot({ ...snapshot, kelpGrowth: { vine: 1.2 } }), /Saved kelp growth/);
  assert.throws(() => restored.validateSnapshot({ ...snapshot, kelpGrowth: { unknown: 0.5 } }), /Saved kelp growth/);
});

test('kelp field definitions reject invalid bounds, conditions, growth rates and gates', () => {
  const base = { id: 'kelp-validation', devices: [{ id: 'fan', type: 'toggle', x: 0, y: 0 }] };
  assert.throws(() => new PuzzleSystem().start({
    ...base, kelpFields: [{ id: 'bad', x: 0, y: 0, w: 0, h: 20 }]
  }), /Invalid kelp field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, kelpFields: [{ id: 'bad', x: 0, y: 0, w: 20, h: 20, growthRate: 9 }]
  }), /Invalid kelp field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, kelpFields: [{ id: 'bad', x: 0, y: 0, w: 20, h: 20, when: { deviceId: 'missing' } }]
  }), /Invalid kelp field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, kelpFields: [{ id: 'bad', x: 0, y: 0, w: 20, h: 20, gate: { x: 0, y: 0, w: 0, h: 20 } }]
  }), /Invalid kelp field definition/);
});

test('Level 10 authors a retractable kelp gate and a current-responsive entanglement patch', () => {
  const puzzles = new PuzzleSystem();
  puzzles.start(PUZZLE_LEVELS[10]);
  assert.equal(puzzles.kelpFields.length, 2);
  assert.equal(puzzles.kelpFields[0].growth, 1);
  assert.equal(puzzles.kelpFields[0].gate.w, 28);
  assert.equal(puzzles.kelpFields[0].when.deviceId, 'kelp-fan');
  assert.equal(puzzles.kelpFields[1].when.deviceId, 'side-root-switch');
});

test('latched linked pressure plates record sequential object visits and survive restore', () => {
  const config = {
    id: 'latched-cradle-test',
    devices: [
      {
        id: 'core', type: 'move', x: 100, y: 100, positions: 3, pushable: true,
        stops: [{ x: 100, y: 100 }, { x: 200, y: 100 }, { x: 300, y: 100 }],
        bounds: { minX: 80, maxX: 320, minY: 70, maxY: 130 }
      },
      { id: 'west-cradle', type: 'plate', x: 200, y: 100, w: 80, h: 50, linkedObject: 'core', latch: true },
      { id: 'east-cradle', type: 'plate', x: 300, y: 100, w: 80, h: 50, linkedObject: 'core', latch: true },
      { id: 'momentary-cradle', type: 'plate', x: 100, y: 100, w: 80, h: 50, linkedObject: 'core' }
    ]
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);

  puzzles.objectPositions.set('core', { x: 200, y: 100 });
  puzzles.states.set('core', 1);
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('west-cradle'), true);
  assert.equal(puzzles.states.get('momentary-cradle'), false);

  puzzles.objectPositions.set('core', { x: 300, y: 100 });
  puzzles.states.set('core', 2);
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('west-cradle'), true, 'the first cradle remains recorded after the core moves away');
  assert.equal(puzzles.states.get('east-cradle'), true);

  const snapshot = puzzles.serialize();
  const restoredEvents = [];
  const restored = new PuzzleSystem({ emit: (name, payload) => restoredEvents.push({ name, payload }) });
  restored.start(config);
  assert.equal(restored.restore(snapshot), true);
  restored.objectPositions.set('core', { x: 100, y: 100 });
  restored.states.set('core', 0);
  restored.update(1 / 60, []);
  assert.equal(restored.states.get('west-cradle'), true);
  assert.equal(restored.states.get('east-cradle'), true);
  assert.equal(restored.states.get('momentary-cradle'), true);
  restored.objectPositions.set('core', { x: 300, y: 100 });
  restored.states.set('core', 2);
  restored.update(1 / 60, []);
  assert.equal(restored.states.get('momentary-cradle'), false, 'ordinary plates still release when their occupant leaves');

  assert.throws(() => new PuzzleSystem().start({
    ...config,
    devices: [...config.devices, { id: 'bad-latch', type: 'plate', x: 0, y: 0, latch: 'yes' }]
  }), /Invalid pressure plate definition/);
});

test('activating a nearby device completes a puzzle-gated objective', () => {
  const h = harness({
    id: 'reef-test',
    devices: [{ id: 'bud', type: 'activate', x: 45, y: 12, label: 'Bud' }],
    required: [{ deviceId: 'bud', value: true }]
  });
  h.tick();
  h.controls.interact = true;
  h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.getProgress().solved, 1);
  assert.ok(h.events.some(event => event.name === 'puzzle.completed'));
});

test('authored boss stations open a shared timed weakpoint window after puzzle completion', () => {
  const config = {
    id: 'boss-station-test',
    devices: [{ id: 'seal', type: 'activate', x: 45, y: 12, label: 'Seal' }],
    required: [{ deviceId: 'seal', value: true }],
    bossWeakness: { label: 'Guardian core', windowMs: 1800 },
    bossStation: { id: 'guardian-console', x: 200, y: 12, radius: 90, windowMs: 1800, cooldownMs: 3000 }
  };
  const h = harness(config);
  h.tick();
  h.controls.interact = true;
  h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.bossWindowMs, 0, 'solving the room alone does not expose the boss');

  h.controls.interact = false;
  h.tick();
  h.controls.interact = true;
  h.tick();
  assert.equal(h.puzzles.bossWindowMs, 0, 'the station cannot be activated outside its safe interaction radius');

  h.controls.interact = false;
  h.tick();
  h.player.x = 185;
  const partnerControls = { interact: true, isDown(action) { return this[action] === true; } };
  const partner = { x: 185, y: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, input: partnerControls };
  h.puzzles.update(1 / 60, [h.actor, partnerActor], { state: 'telegraph', remainingMs: 0 });
  assert.equal(h.puzzles.bossWindowMs, 0, 'stations reject activation during attack telegraphs');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && /finish its attack/.test(event.payload.message)));
  partnerControls.interact = false;
  h.puzzles.update(1 / 60, [h.actor, partnerActor], { state: 'telegraph', remainingMs: 0 });
  partnerControls.interact = true;
  h.puzzles.update(1 / 60, [h.actor, partnerActor], { state: 'recovery', remainingMs: 900 });
  assert.equal(h.puzzles.bossWindowMs, 900, 'exposure is capped by the remaining safe recovery window');
  assert.equal(h.events.find(event => event.name === 'boss.stationActivated')?.payload.actorIndex, 1,
    'either co-op player may activate the shared station');
  assert.equal(h.events.filter(event => event.name === 'boss.stationActivated').length, 1);
  assert.equal(h.events.filter(event => event.name === 'boss.weakpointExposed').length, 1);
  partnerControls.interact = false;
  h.puzzles.update(1 / 60, [h.actor, partnerActor], { state: 'telegraph', remainingMs: 0 });
  assert.equal(h.puzzles.bossWindowMs, 0, 'the weak point closes immediately when the boss leaves recovery');
  partnerControls.interact = true;
  h.puzzles.update(1 / 60, [h.actor, partnerActor], { state: 'recovery', remainingMs: 900 });
  assert.equal(h.events.filter(event => event.name === 'boss.stationActivated').length, 1,
    'the cooldown is shared and prevents a second player from retriggering the station');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && /recharging/.test(event.payload.message)));

  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.bossWindowMs, 0, 'save restore never grants a free boss damage window');
  assert.equal(restored.bossStationCooldownMs, 0, 'the station cooldown is encounter-local');
});

test('boss station definitions are bounded and all four campaign guardian rooms author one', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-boss-station', devices: [],
    bossStation: { x: 0, y: 0, radius: 500 }
  }), /Invalid boss station/);
  const guardians = new Map([[12, 'kelp-guardian'], [15, 'ice-leviathan'], [18, 'hadal-sovereign'], [21, 'frost-jotunn']]);
  for (const [level, bossId] of guardians) {
    assert.ok(PUZZLE_LEVELS[level]?.bossStation, `level ${level} authors a guardian station`);
    assert.equal(PUZZLE_LEVELS[level].bossStation.bossId, bossId, `level ${level} binds its station to the matching guardian`);
    assert.deepEqual(PUZZLE_LEVELS[level].bossStation.safeStates, ['recovery']);
  }
});

test('boss phase changes emit a hook and persist the phase across encounter saves', () => {
  const events = [];
  const listeners = new Map();
  const bus = {
    on(name, callback) {
      if (!listeners.has(name)) listeners.set(name, []);
      listeners.get(name).push(callback);
    },
    emit(name, payload) {
      events.push({ name, payload });
      for (const callback of listeners.get(name) ?? []) callback(payload);
    }
  };
  const encounters = new EncounterSystem(bus);
  const bossId = Object.keys(BOSS_DEFS)[0];
  const boss = encounters.spawnBoss({ bossId, arena: { x: 0, y: 0, w: 800, h: 600 } });
  assert.equal(encounters.getBossCombatState(bossId).state, 'recovery');
  const combatWorld = {
    player: { x: 80, y: 80, w: 30, h: 24 }, players: [],
    platforms: [], bounds: { w: 800, h: 600 }, playerProjectiles: [], bossVulnerable: true
  };
  encounters.updateBoss(1 / 60, combatWorld);
  boss.dashState = { phase: 'telegraph', timer: 0.5 };
  encounters.updateBoss(1 / 60, combatWorld);
  assert.equal(encounters.getBossCombatState(bossId).state, 'telegraph');
  boss.dashState = null;
  boss.attackTimer = 1.5;
  encounters.updateBoss(1 / 60, combatWorld);
  assert.equal(encounters.getBossCombatState(bossId).state, 'recovery');
  assert.ok(events.some(event => event.name === 'boss.combatStateChanged' && event.payload.state === 'telegraph'));
  assert.ok(events.some(event => event.name === 'boss.combatStateChanged' && event.payload.state === 'recovery'));
  encounters.damageBoss(boss, boss.maxHealth / 2);
  const transition = events.find(event => event.name === 'boss.phaseChanged');
  assert.deepEqual(
    { previousPhase: transition?.payload.previousPhase, phase: transition?.payload.phase },
    { previousPhase: 1, phase: 2 }
  );

  const snapshot = encounters.serializeEncounter();
  assert.equal(snapshot.bosses[0].phase, 2);
  const restored = new EncounterSystem(bus);
  assert.equal(restored.restoreEncounter(snapshot), true);
  assert.equal(restored.getBoss(bossId).phase, 2);
  assert.equal(restored.getBoss(bossId).health, boss.health);
});

test('external puzzle receivers are non-interactable and gate completion from traced state', () => {
  const config = {
    id: 'beam-receiver-test',
    devices: [
      { id: 'mirror', type: 'rotate', x: 45, y: 12, label: 'Mirror' },
      { id: 'receiver', type: 'receiver', x: 45, y: 12, label: 'Receiver', external: true }
    ],
    required: [{ deviceId: 'receiver', value: true }]
  };
  const h = harness(config);
  h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.states.get('receiver'), false, 'players cannot manually activate an external receiver');
  assert.equal(h.puzzles.isComplete(), false);
  assert.equal(h.puzzles.setExternalState('receiver', true), true);
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.states.get('receiver'), true);
});

test('legacy puzzle snapshots may omit newly introduced external light receivers', () => {
  const config = {
    id: 'legacy-beam-save',
    devices: [
      { id: 'mirror', type: 'rotate', x: 45, y: 12, label: 'Mirror', target: 1 },
      { id: 'receiver', type: 'receiver', x: 145, y: 12, label: 'Receiver', external: true }
    ],
    required: [{ deviceId: 'mirror', value: 1 }, { deviceId: 'receiver', value: true }]
  };
  const oldSnapshot = {
    id: config.id,
    states: { mirror: 1 },
    objects: {},
    phases: {},
    plateHoldTimes: {},
    sequenceProgress: 0,
    completed: true
  };
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(oldSnapshot), true);
  assert.equal(restored.states.get('receiver'), false, 'new external state starts safely dark');
  restored.setExternalState('receiver', true);
  assert.equal(restored.isComplete(), true, 'the restored mirror alignment can relight the receiver');
});

test('toggle and movable devices cycle predictably and survive save/restore', () => {
  const config = {
    id: 'archive-test',
    devices: [
      { id: 'valve', type: 'toggle', x: 40, y: 12, label: 'Valve' },
      { id: 'weight', type: 'move', x: 220, y: 12, label: 'Weight', positions: 3 }
    ],
    required: [{ deviceId: 'valve', value: true }, { deviceId: 'weight', value: 2 }]
  };
  const h = harness(config);
  h.tick();
  h.controls.interact = true; h.tick(); h.controls.interact = false; h.tick();
  // Move the test player close to the weight after the valve has been toggled.
  h.player.x = 205; h.player.y = 0;
  h.controls.interact = true; h.tick(); h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);
});

test('sequence puzzles reset on an incorrect interaction and unlock dependent devices', () => {
  const h = harness({
    id: 'sequence-test',
    sequence: ['a', 'b'],
    devices: [
      { id: 'a', type: 'activate', x: 45, y: 12, label: 'A' },
      { id: 'b', type: 'activate', x: 145, y: 12, label: 'B' },
      { id: 'finish', type: 'activate', x: 245, y: 12, label: 'Finish', requiresSequence: true }
    ],
    required: ['a', 'b', 'finish'].map(deviceId => ({ deviceId, value: true }))
  });
  h.tick();
  h.controls.interact = true; h.tick(); // A
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick(); // A again: wrong next step, reset
  assert.equal(h.puzzles.serialize().sequenceProgress, 0);
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.tick(); // A
  h.controls.interact = false; h.tick();
  h.player.x = 130;
  h.controls.interact = true; h.tick(); // B
  assert.equal(h.puzzles.serialize().sequenceProgress, 2);
});

test('sonar reveals hidden devices only within pulse range', () => {
  const h = harness({
    id: 'sonar-test',
    sonarRange: 100,
    devices: [{ id: 'hidden', type: 'activate', x: 70, y: 12, label: 'Echo', hidden: true }],
    required: [{ deviceId: 'hidden', value: true }]
  });
  h.tick();
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.devices[0].revealMs > 0, true);
  const returnEvent = h.events.find(event => event.name === 'puzzle.sonarTarget');
  assert.deepEqual(
    { x: returnEvent.payload.x, originX: returnEvent.payload.originX, range: returnEvent.payload.range, source: returnEvent.payload.source },
    { x: 70, originX: 15, range: 100, source: 'device' }
  );
  h.controls.sonar = false; h.tick();
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
});


test('sonar material profiles produce distinct non-colour signatures and bounded echo traces', () => {
  const cases = [
    ['stone', 'sharp'],
    ['hollow', 'ring'],
    ['absorbing', 'damped'],
    ['crystal', 'faceted'],
    ['soft', 'muffled']
  ];
  for (const [material, signature] of cases) {
    const h = harness({
      id: `sonar-${material}-test`, sonarRange: 180, devices: [],
      echoSurfaces: [{ id: 'surface', x: 60, y: 0, w: 20, h: 24, material }]
    });
    h.controls.sonar = true; h.tick();
    const trace = h.puzzles.echoTraces.find(item => item.signature === signature);
    assert.ok(trace, `${material} should emit its ${signature} signature`);
    assert.ok(trace.intensity > 0 && trace.intensity <= 1);
    assert.ok(trace.remainingMs > 0 && trace.remainingMs <= 4000);
  }
});

test('partial acoustic attenuation shortens hidden reveals while absorbing walls occlude sonar', () => {
  const attenuated = harness({
    id: 'sonar-attenuation-test', sonarRange: 180,
    devices: [{ id: 'hidden', type: 'activate', x: 100, y: 12, hidden: true }],
    echoSurfaces: [{ id: 'soft-bank', x: 42, y: 0, w: 14, h: 24, material: 'soft' }]
  });
  attenuated.controls.sonar = true; attenuated.tick();
  const revealMs = attenuated.puzzles.devices.find(item => item.id === 'hidden').revealMs;
  assert.ok(revealMs > 0 && revealMs < 4200, 'a soft material attenuates but does not block the hidden-device reveal');

  const blocked = harness({
    id: 'sonar-occlusion-test', sonarRange: 180,
    devices: [{ id: 'hidden', type: 'activate', x: 100, y: 12, hidden: true }],
    echoSurfaces: [{ id: 'basalt-wall', x: 42, y: 0, w: 14, h: 24, material: 'absorbing' }]
  });
  blocked.controls.sonar = true; blocked.tick();
  assert.equal(blocked.puzzles.devices.find(item => item.id === 'hidden').revealMs, 0,
    'an absorbing wall fully occludes the hidden device');
});

test('acoustic surface definitions reject invalid profiles and unbounded response overrides', () => {
  for (const surface of [
    { id: 'unknown', x: 0, y: 0, w: 10, h: 10, material: 'unknown' },
    { id: 'reflectivity', x: 0, y: 0, w: 10, h: 10, material: 'stone', reflectivity: 1.1 },
    { id: 'attenuation', x: 0, y: 0, w: 10, h: 10, material: 'stone', attenuation: 0.96 },
    { id: 'duration', x: 0, y: 0, w: 10, h: 10, material: 'stone', echoDurationMs: 4001 },
    { id: 'blocking', x: 0, y: 0, w: 10, h: 10, material: 'soft', blocksEcho: 'yes' }
  ]) {
    assert.throws(() => new PuzzleSystem().start({ id: 'invalid-acoustic-surface', devices: [], echoSurfaces: [surface] }),
      /Invalid acoustic surface/);
  }
});

test('pushable weights respond to player movement and update their target state', () => {
  const h = harness({
    id: 'push-test',
    devices: [{
      id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true,
      stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }],
      bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 }
    }],
    required: [{ deviceId: 'weight', value: 1 }]
  });
  h.player.vx = 180;
  const before = h.puzzles.objectPositions.get('weight').x;
  h.tick();
  assert.ok(h.puzzles.objectPositions.get('weight').x > before);
  const saved = h.puzzles.serialize();
  assert.equal(saved.objects.weight.x, h.puzzles.objectPositions.get('weight').x);
  const restored = new PuzzleSystem();
  restored.start({ id: 'push-test', devices: [{ id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true, stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }], bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 } }], required: [{ deviceId: 'weight', value: 1 }] });
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.objectPositions.get('weight').x, saved.objects.weight.x);
});

test('linked-object pressure plates activate only when their puzzle weight reaches them', () => {
  const h = harness({
    id: 'plate-test',
    devices: [
      { id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true, stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }], bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 } },
      { id: 'plate', type: 'plate', x: 100, y: 12, label: 'Plate', w: 60, h: 40, linkedObject: 'weight' }
    ],
    required: [{ deviceId: 'plate', value: true }]
  });
  h.puzzles.objectPositions.set('weight', { x: 100, y: 12 });
  h.tick();
  assert.equal(h.puzzles.states.get('plate'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('pressure plates can require both co-op players and preserve occupancy rules', () => {
  const h = harness({
    id: 'co-op-plate-test',
    devices: [
      { id: 'team-plate', type: 'plate', x: 100, y: 12, w: 110, h: 48, acceptPlayer: true, acceptPushable: false, requiredCount: 2 }
    ],
    required: [{ deviceId: 'team-plate', value: true }]
  });
  h.player.x = 82;
  h.player.y = 0;
  h.tick();
  assert.equal(h.puzzles.states.get('team-plate'), false);
  assert.deepEqual(h.puzzles.plateOccupancy.get('team-plate'), { count: 1, required: 2, elapsedMs: 0, holdMs: 0 });

  const partner = { x: 92, y: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, input: { isDown: () => false } };
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('team-plate'), true);
  assert.deepEqual(h.puzzles.plateOccupancy.get('team-plate'), { count: 2, required: 2, elapsedMs: 0, holdMs: 0 });

  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start({
    id: 'co-op-plate-test',
    devices: [
      { id: 'team-plate', type: 'plate', x: 100, y: 12, w: 110, h: 48, acceptPlayer: true, acceptPushable: false, requiredCount: 2 }
    ],
    required: [{ deviceId: 'team-plate', value: true }]
  });
  assert.equal(restored.restore(saved), true);
  restored.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(restored.isComplete(), true);
  restored.update(1 / 60, [h.actor]);
  assert.equal(restored.states.get('team-plate'), false, 'a dual-player plate releases when one player leaves');
});

test('pressure plate dwell time must elapse continuously and survives save/restore', () => {
  const config = {
    id: 'dwell-plate-test',
    devices: [
      { id: 'team-plate', type: 'plate', x: 100, y: 12, w: 110, h: 48, acceptPlayer: true, acceptPushable: false, requiredCount: 2, holdMs: 500 }
    ],
    required: [{ deviceId: 'team-plate', value: true }]
  };
  const h = harness(config);
  h.player.x = 82;
  h.player.y = 0;
  const partner = { x: 92, y: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, input: { isDown: () => false } };

  h.puzzles.update(0.25, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('team-plate'), false);
  assert.equal(h.puzzles.plateHoldTimes.get('team-plate'), 250);

  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.plateHoldTimes.get('team-plate'), 250);
  restored.update(0.25, [h.actor, partnerActor]);
  assert.equal(restored.states.get('team-plate'), true);
  assert.equal(restored.isComplete(), true);

  restored.update(1 / 60, [h.actor]);
  assert.equal(restored.plateHoldTimes.get('team-plate'), 0);
  assert.equal(restored.states.get('team-plate'), false, 'leaving the plate resets its dwell timer');
});

test('saved pressure plate dwell timers reject impossible activation states', () => {
  const config = {
    id: 'dwell-validation-test',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, holdMs: 800 }],
    required: [{ deviceId: 'plate', value: true }]
  };
  const h = harness(config);
  const snapshot = h.puzzles.serialize();
  snapshot.states.plate = true;
  snapshot.completed = true;
  snapshot.plateHoldTimes.plate = 300;
  assert.throws(() => h.puzzles.validateSnapshot(snapshot), /dwell timer/);
});

test('multi-object pressure plates filter tags and count distinct linked weights', () => {
  const h = harness({
    id: 'multi-weight-plate-test',
    devices: [
      { id: 'ice-weight', type: 'move', x: 100, y: 12, pushable: true, tags: ['ice'], w: 36, h: 28, stops: [{ x: 100, y: 12 }, { x: 160, y: 12 }] },
      { id: 'stone-weight', type: 'move', x: 100, y: 12, pushable: true, tags: ['stone'], w: 36, h: 28, stops: [{ x: 100, y: 12 }, { x: 160, y: 12 }] },
      { id: 'weight-cradle', type: 'plate', x: 100, y: 12, w: 100, h: 50, linkedObjects: ['ice-weight', 'stone-weight'], acceptedTags: ['ice'], requiredCount: 2 }
    ],
    required: [{ deviceId: 'weight-cradle', value: true }]
  });
  h.puzzles.objectPositions.set('ice-weight', { x: 100, y: 12 });
  h.puzzles.objectPositions.set('stone-weight', { x: 100, y: 12 });
  h.tick();
  assert.equal(h.puzzles.plateOccupancy.get('weight-cradle').count, 1, 'non-matching material is ignored');
  assert.equal(h.puzzles.states.get('weight-cradle'), false);

  h.puzzles.objectPositions.set('stone-weight', { x: 100, y: 12 });
  h.puzzles.devices.find(item => item.id === 'stone-weight').tags = ['ice'];
  h.tick();
  assert.equal(h.puzzles.plateOccupancy.get('weight-cradle').count, 2);
  assert.equal(h.puzzles.states.get('weight-cradle'), true);
});

test('pressure plate definitions reject unknown linked objects and invalid thresholds', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-plate',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, linkedObject: 'missing' }]
  }), /Invalid pressure plate/);
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-threshold',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, requiredCount: 0 }]
  }), /Invalid pressure plate/);
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-links',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, linkedObjects: 'not-an-array' }]
  }), /Invalid pressure plate/);
});

test('pressure plate hysteresis keeps an activated plate latched until occupancy falls below releaseCount', () => {
  const h = harness({
    id: 'plate-hysteresis-test',
    devices: [{
      id: 'team-plate', type: 'plate', x: 100, y: 12, w: 110, h: 48,
      acceptPlayer: true, acceptPushable: false, requiredCount: 2, releaseCount: 1
    }],
    required: [{ deviceId: 'team-plate', value: true }]
  });
  h.player.x = 82; h.player.y = 0;
  const partner = { x: 92, y: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, input: { isDown: () => false } };

  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('team-plate'), true);
  assert.equal(h.events.filter(event => event.name === 'puzzle.plateActivated').length, 1);

  h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('team-plate'), true, 'one remaining occupant is above the release threshold');
  assert.equal(h.puzzles.plateOccupancy.get('team-plate').count, 1);
  assert.equal(h.events.filter(event => event.name === 'puzzle.plateReleased').length, 0);

  h.puzzles.update(1 / 60, []);
  assert.equal(h.puzzles.states.get('team-plate'), false, 'the plate releases below releaseCount');
  assert.equal(h.events.filter(event => event.name === 'puzzle.plateReleased').length, 1);
});

test('pressure plates can sense live enemies without counting defeated enemies', () => {
  const h = harness({
    id: 'enemy-pressure-sensor-test',
    devices: [{
      id: 'enemy-plate', type: 'plate', x: 100, y: 12, w: 100, h: 48,
      acceptPushable: false, acceptEnemies: true
    }],
    required: [{ deviceId: 'enemy-plate', value: true }]
  });
  const enemies = [
    { id: 7, type: 'walker', x: 90, y: 0, w: 24, h: 24, dead: false },
    { id: 8, type: 'flyer', x: 90, y: 0, w: 24, h: 24, dead: true }
  ];
  h.puzzles.update(1 / 60, [h.actor], null, enemies);
  assert.equal(h.puzzles.plateOccupancy.get('enemy-plate').count, 1);
  assert.equal(h.puzzles.states.get('enemy-plate'), true);

  enemies[0].x = 240;
  h.puzzles.update(1 / 60, [h.actor], null, enemies);
  assert.equal(h.puzzles.states.get('enemy-plate'), false);
});

test('pressure plates can sense authored glowfish and companion creatures', () => {
  const h = harness({
    id: 'creature-pressure-sensor-test',
    devices: [{
      id: 'creature-plate', type: 'plate', x: 100, y: 12, w: 110, h: 54,
      acceptPushable: false, acceptCreatures: true, requiredCount: 2
    }],
    schools: [{ id: 'glowfish-school', x: 100, y: 12, speed: 40 }],
    companions: [{
      id: 'reef-turtle', x: 100, y: 12, speed: 40,
      bounds: { minX: 0, maxX: 200, minY: 0, maxY: 100 }, tasks: []
    }],
    required: [{ deviceId: 'creature-plate', value: true }]
  });
  h.puzzles.update(1 / 60, []);
  assert.equal(h.puzzles.plateOccupancy.get('creature-plate').count, 2);
  assert.equal(h.puzzles.states.get('creature-plate'), true);
});

test('pressure plate definitions reject invalid release thresholds and actor filters', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-release-count',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, requiredCount: 2, releaseCount: 3 }]
  }), /Invalid pressure plate/);
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-enemy-filter',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, acceptEnemies: 'yes' }]
  }), /Invalid pressure plate/);
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-creature-filter',
    devices: [{ id: 'plate', type: 'plate', x: 0, y: 0, acceptCreatures: 1 }]
  }), /Invalid pressure plate/);
});

test('ice floes drift, rotate under player push, collide with platforms and persist orientation', () => {
  const config = {
    id: 'ice-floe-physics-test',
    devices: [{ id: 'floe', type: 'move', x: 60, y: 80, positions: 2, pushable: true, w: 58, h: 48,
      bounds: { minX: 30, maxX: 170, minY: 40, maxY: 140 }, stops: [{ x: 60, y: 80 }, { x: 160, y: 80 }] }],
    iceFloes: [{ id: 'floe', mass: 1, gravity: 0, buoyancy: 120, drag: 0.2, angularDrag: 0.1,
      pushForce: 1.5, currentResponse: 1, maxSpeed: 160, recovery: { x: 60, y: 80 } }],
    currents: [{ x: 0, y: 0, w: 130, h: 130, vx: 80, vy: 0 }],
    waterVolumes: [{ id: 'basin', x: 0, y: 0, w: 180, h: 140, surfaceY: 40, buoyancy: 120,
      drag: 0.2, objectIds: ['floe'] }]
  };
  const puzzles = new PuzzleSystem(); puzzles.start(config);
  const player = { x: 55, y: 65, width: 30, height: 24, vx: 120, vy: 0 };
  puzzles.update(1 / 30, [{ index: 0, player }], null, [], []);
  const motion = puzzles.iceFloeMotion.get('floe');
  assert.ok(motion.vx > 0, 'current and player contact accelerate the floe');
  assert.ok(motion.vy < 0, 'the submerged floe receives upward buoyancy');
  assert.ok(Math.abs(motion.angle) > 0, 'off-centre player contact adds angular velocity');
  assert.ok(puzzles.objectPositions.get('floe').x > 60, 'the floe moves continuously rather than snapping between stops');
  assert.equal(puzzles.states.get('floe'), 0, 'a floe between moorings retains a valid puzzle state');
  const saved = puzzles.serialize();
  assert.ok(saved.iceFloeAngles.floe >= 0 && saved.iceFloeAngles.floe < Math.PI * 2);
  const restored = new PuzzleSystem(); restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.iceFloeMotion.get('floe').angle, saved.iceFloeAngles.floe);
  assert.equal(restored.iceFloeMotion.get('floe').vx, 0, 'linear velocity is transient on restore');
  assert.equal(restored.iceFloeMotion.get('floe').angularVelocity, 0, 'angular velocity is transient on restore');
  const legacy = { ...saved }; delete legacy.iceFloeAngles;
  assert.equal(restored.restore(legacy), true, 'older saves default floe orientation to zero');
});

test('ice floes resolve platform contact, stay inside bounds and recover from invalid drift', () => {
  const config = {
    id: 'ice-floe-collision-test',
    devices: [{ id: 'floe', type: 'move', x: 80, y: 60, pushable: true, w: 58, h: 48,
      bounds: { minX: 30, maxX: 150, minY: 40, maxY: 100 }, stops: [{ x: 80, y: 60 }] }],
    iceFloes: [{ id: 'floe', gravity: 0, drag: 0, angularDrag: 0, recovery: { x: 80, y: 60 } }]
  };
  const puzzles = new PuzzleSystem(); puzzles.start(config);
  const motion = puzzles.iceFloeMotion.get('floe'); motion.vx = 120; motion.vy = 80;
  puzzles.update(0.05, [], null, [], [{ x: 110, y: 30, w: 30, h: 100 }]);
  assert.ok(puzzles.objectPositions.get('floe').x <= 81, 'solid platform blocks horizontal drift');
  assert.ok(puzzles.objectPositions.get('floe').y >= 40 && puzzles.objectPositions.get('floe').y <= 100);
  puzzles.objectPositions.get('floe').x = 220; motion.vx = 100;
  puzzles.update(0.05, [], null, [], []);
  assert.equal(puzzles.objectPositions.get('floe').x, 80, 'out-of-bounds floes recover to their authored safe position');
  assert.equal(motion.vx, 0);
});

test('ice floes separate from one another instead of occupying the same space', () => {
  const config = {
    id: 'ice-floe-pair-collision',
    devices: [
      { id: 'a', type: 'move', x: 70, y: 70, pushable: true, w: 58, h: 48, bounds: { minX: 20, maxX: 160, minY: 20, maxY: 160 }, stops: [{ x: 70, y: 70 }] },
      { id: 'b', type: 'move', x: 70, y: 70, pushable: true, w: 58, h: 48, bounds: { minX: 20, maxX: 160, minY: 20, maxY: 160 }, stops: [{ x: 70, y: 70 }] }
    ],
    iceFloes: [{ id: 'a', gravity: 0, drag: 0 }, { id: 'b', gravity: 0, drag: 0 }]
  };
  const puzzles = new PuzzleSystem(); puzzles.start(config);
  puzzles.update(1 / 60, [], null, [], []);
  const a = puzzles.objectPositions.get('a'), b = puzzles.objectPositions.get('b');
  assert.ok(Math.abs(a.y - b.y) >= 48, 'overlapping floes are separated along their shallowest overlap axis');
});

test('ice floe definitions and saved orientation reject unknown, duplicate or unbounded data', () => {
  const base = { id: 'ice-floe-validation', devices: [{ id: 'floe', type: 'move', x: 50, y: 50, pushable: true,
    bounds: { minX: 0, maxX: 100, minY: 0, maxY: 100 } }] };
  assert.throws(() => new PuzzleSystem().start({ ...base, iceFloes: [{ id: 'missing' }] }), /Invalid ice floe definition/);
  assert.throws(() => new PuzzleSystem().start({ ...base, iceFloes: [{ id: 'floe' }, { id: 'floe' }] }), /Invalid ice floe definition/);
  assert.throws(() => new PuzzleSystem().start({ ...base, iceFloes: [{ id: 'floe', mass: 0 }] }), /Invalid ice floe definition/);
  const config = { ...base, iceFloes: [{ id: 'floe' }] };
  const puzzle = new PuzzleSystem(); puzzle.start(config); const snapshot = puzzle.serialize();
  assert.throws(() => puzzle.validateSnapshot({ ...snapshot, iceFloeAngles: { floe: Math.PI * 2 } }), /Saved ice floe angles/);
  assert.throws(() => puzzle.validateSnapshot({ ...snapshot, iceFloeAngles: { unknown: 0 } }), /Saved ice floe angles/);
});

test('dynamic water levels apply bounded buoyancy and persist their surface on save restore', () => {
  const config = {
    id: 'water-volume-test',
    devices: [
      { id: 'valve', type: 'toggle', x: 900, y: 900 },
      { id: 'float', type: 'move', x: 110, y: 80, pushable: true, w: 20, h: 20,
        bounds: { minX: 0, maxX: 180, minY: 0, maxY: 180 }, stops: [{ x: 110, y: 80 }, { x: 110, y: 100 }] }
    ],
    waterVolumes: [{
      id: 'basin', x: 0, y: 0, w: 200, h: 200, surfaceY: 150, activeSurfaceY: 50,
      transitionSpeed: 500, buoyancy: 150, drag: 1.2, objectIds: ['float'],
      when: { deviceId: 'valve', value: true }
    }]
  };
  const h = harness(config);
  h.player.x = 40; h.player.y = 70;
  h.puzzles.states.set('valve', true);
  const initialObjectY = h.puzzles.objectPositions.get('float').y;
  for (let index = 0; index < 8; index += 1) h.puzzles.update(0.05, [h.actor]);
  assert.equal(h.puzzles.waterSurfaceLevels.get('basin'), 50, 'the authored valve raises the water surface to its bounded target');
  assert.ok(h.player.vy < 0, 'submerged players receive upward buoyancy');
  assert.ok(h.puzzles.objectPositions.get('float').y < initialObjectY, 'allowlisted pushables receive buoyancy too');

  const saved = h.puzzles.serialize();
  assert.equal(saved.waterLevels.basin, 50);
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.waterSurfaceLevels.get('basin'), 50, 'the current water level survives save/restore');
  assert.equal(restored.objectPositions.get('float').y, saved.objects.float.y);
});

test('water volume definitions and saved water levels reject out-of-bounds values', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-water', devices: [],
    waterVolumes: [{ id: 'bad', x: 0, y: 0, w: 100, h: 100, surfaceY: 120 }]
  }), /Invalid water volume/);
  const h = harness({
    id: 'water-snapshot-test', devices: [],
    waterVolumes: [{ id: 'basin', x: 0, y: 0, w: 100, h: 100, surfaceY: 60 }]
  });
  const saved = h.puzzles.serialize();
  saved.waterLevels.basin = 120;
  assert.throws(() => h.puzzles.validateSnapshot(saved), /Saved water levels/);
});

test('continuous pressure fields move players and only allowlisted pressure-reactive objects', () => {
  assert.throws(() => new PuzzleSystem().start({
    id: 'invalid-pressure-field', devices: [],
    pressureFields: [{ id: 'bad-field', x: 0, y: 0, w: 100, h: 100, vx: 80, vy: 0, objectIds: ['missing'] }]
  }), /Invalid pressure field/);
  const config = {
    id: 'pressure-field-test',
    devices: [
      { id: 'valve', type: 'toggle', x: 900, y: 900 },
      { id: 'core', type: 'move', x: 45, y: 12, pushable: true, pressureReactive: true, w: 20, h: 20,
        bounds: { minX: 0, maxX: 180, minY: 0, maxY: 80 }, stops: [{ x: 45, y: 12 }, { x: 150, y: 12 }] },
      { id: 'ordinary', type: 'move', x: 45, y: 12, pushable: true, w: 20, h: 20,
        bounds: { minX: 0, maxX: 180, minY: 0, maxY: 80 }, stops: [{ x: 45, y: 12 }, { x: 150, y: 12 }] }
    ],
    pressureFields: [{
      id: 'gallery-flow', x: 0, y: 0, w: 120, h: 100, vx: 120, vy: -30,
      objectIds: ['core'], when: { deviceId: 'valve', value: true }
    }]
  };
  const h = harness(config);
  h.puzzles.states.set('valve', true);
  const coreBefore = h.puzzles.objectPositions.get('core').x;
  const ordinaryBefore = h.puzzles.objectPositions.get('ordinary').x;
  h.puzzles.update(0.05, [h.actor]);
  assert.ok(h.player.vx > 0 && h.player.vy < 0, 'the bounded pressure vector accelerates players');
  assert.ok(h.puzzles.objectPositions.get('core').x > coreBefore, 'allowlisted pressure-reactive objects are carried');
  assert.equal(h.puzzles.objectPositions.get('ordinary').x, ordinaryBefore, 'other pushables are excluded');

  const velocity = h.player.vx;
  h.puzzles.states.set('valve', false);
  h.puzzles.update(0.05, [h.actor]);
  assert.equal(h.player.vx, velocity, 'a sealed field stops adding force immediately');
});

test('campaign water and pressure field definitions are present only in the authored target rooms', () => {
  for (const level of [14, 16, 18]) {
    assert.ok(PUZZLE_LEVELS[level].waterVolumes?.length, `level ${level} authors a bounded water volume`);
    assert.ok(PUZZLE_LEVELS[level].waterVolumes.every(volume => Number.isFinite(volume.surfaceY) && Number.isFinite(volume.activeSurfaceY)));
    if (level === 14) assert.equal(PUZZLE_LEVELS[level].pressureFields?.length ?? 0, 0, 'level 14 uses water level and current routing without a pressure jet');
    else assert.ok(PUZZLE_LEVELS[level].pressureFields?.length, `level ${level} authors sustained pressure fields`);
  }
});

test('active current volumes influence swimming physics', () => {
  const h = harness({
    id: 'current-test',
    devices: [{ id: 'sluice', type: 'toggle', x: 900, y: 900, label: 'Sluice' }],
    currents: [{ x: 0, y: 0, w: 120, h: 100, vx: 180, vy: -30 }],
    required: [{ deviceId: 'sluice', value: true }]
  });
  h.tick();
  assert.ok(h.player.vx > 0);
  assert.ok(h.player.vy < 0);
});

test('current fields can carry pushable puzzle objects', () => {
  const h = harness({
    id: 'object-current-test',
    devices: [{
      id: 'weight', type: 'move', x: 45, y: 12, label: 'Weight', positions: 2, pushable: true,
      stops: [{ x: 45, y: 12 }, { x: 100, y: 12 }],
      bounds: { minX: 30, maxX: 110, minY: 0, maxY: 30 }
    }],
    currents: [{ x: 0, y: 0, w: 120, h: 100, vx: 120, vy: 0 }],
    required: [{ deviceId: 'weight', value: 1 }]
  });
  const before = h.puzzles.objectPositions.get('weight').x;
  h.tick();
  assert.ok(h.puzzles.objectPositions.get('weight').x > before);
});

test('glowfish school advances along its route as the sequence progresses', () => {
  const h = harness({
    id: 'school-test',
    sequence: ['a', 'b'],
    devices: [
      { id: 'a', type: 'activate', x: 45, y: 12, label: 'A' },
      { id: 'b', type: 'activate', x: 145, y: 12, label: 'B' }
    ],
    schools: [{ id: 'school', x: 0, y: 0, route: [{ x: 60, y: 20 }, { x: 160, y: 20 }, { x: 260, y: 20 }], speed: 100 }],
    required: [{ deviceId: 'a', value: true }, { deviceId: 'b', value: true }]
  });
  h.tick();
  const startX = h.puzzles.schools[0].x;
  h.controls.interact = true; h.tick();
  h.controls.interact = false; h.tick();
  h.controls.interact = true; h.player.x = 130; h.tick();
  assert.ok(h.puzzles.schools[0].x > startX);
});

test('saved puzzle state rejects mismatched or inconsistent data', () => {
  const h = harness({
    id: 'validation-test',
    devices: [{ id: 'switch', type: 'toggle', x: 45, y: 12, label: 'Switch' }],
    required: [{ deviceId: 'switch', value: true }]
  });
  const invalid = { id: 'validation-test', states: { switch: false }, objects: {}, sequenceProgress: 0, completed: true };
  assert.throws(() => h.puzzles.validateSnapshot(invalid), /inconsistent/);
});


test('sonar exposes an early-world boss weak point only after its puzzle is solved', () => {
  const h = harness({
    id: 'boss-window-test',
    bossWeakness: { label: 'Test core', windowMs: 900 },
    devices: [{ id: 'heart', type: 'activate', x: 45, y: 12, label: 'Heart' }],
    required: [{ deviceId: 'heart', value: true }]
  });
  h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), false);
  h.controls.interact = true; h.tick();
  assert.equal(h.puzzles.isComplete(), true);
  h.controls.interact = false; h.tick();
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true);
  assert.ok(h.events.some(event => event.name === 'boss.weakpointExposed'));
  h.controls.sonar = false; h.tick();
  for (let i = 0; i < 60; i++) h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), false);
});


function pushObjectToStop(h, deviceId, frames = 300) {
  for (let frame = 0; frame < frames; frame += 1) {
    const position = h.puzzles.objectPositions.get(deviceId);
    h.player.x = position.x - 20;
    h.player.y = position.y - 12;
    h.player.vx = 180;
    h.player.vy = 0;
    h.tick();
  }
  h.player.vx = 0;
  h.player.vy = 0;
  h.tick();
}

function interactAt(h, x, y) {
  h.player.x = x - h.player.width / 2;
  h.player.y = y - h.player.height / 2;
  h.controls.interact = true;
  h.tick();
  h.controls.interact = false;
  h.tick();
}

test('Seedshot grows a temporary coral shelf from swept projectile hits and restores its timer', () => {
  const config = {
    id: 'seedshot-growth-test',
    devices: [
      { id: 'anchor', type: 'activate', x: 60, y: 100 },
      {
        id: 'seed-bud', type: 'activate', x: 220, y: 100,
        shootable: true, shootRadius: 26, temporaryMs: 1200, optionalOnRestore: true
      }
    ],
    growths: [{
      id: 'reef-shelf', x: 150, y: 120, w: 150, h: 18, oneWay: true,
      when: { deviceId: 'seed-bud', value: true }
    }],
    required: [{ deviceId: 'anchor', value: true }]
  };
  const h = harness(config);
  const projectile = {
    prevX: 100, prevY: 100, x: 300, y: 100, radius: 4,
    vx: 560, vy: 0, alive: true, consumed: false
  };
  h.player.projectiles = { items: [projectile] };

  h.tick();
  assert.equal(h.puzzles.states.get('seed-bud'), true, 'the swept shot activates the distant coral target');
  assert.equal(projectile.consumed, true, 'a successful seedshot cannot continue through other targets');
  assert.equal(projectile.alive, false);
  assert.equal(h.puzzles.shootableTimers.get('seed-bud'), 1200);
  assert.deepEqual(h.puzzles.growths[0], config.growths[0]);
  assert.ok(h.events.some(event => event.name === 'puzzle.seedshotHit' && event.payload.deviceId === 'seed-bud'));

  h.puzzles.update(0.3, [h.actor]);
  const saved = h.puzzles.serialize();
  assert.equal(saved.shootableTimers['seed-bud'], 900);
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.states.get('seed-bud'), true);
  assert.equal(restored.shootableTimers.get('seed-bud'), 900);

  restored.update(0.91, []);
  assert.equal(restored.states.get('seed-bud'), false, 'the bud retracts after its growth timer expires');
  assert.equal(restored.shootableTimers.has('seed-bud'), false);
});

test('Seedshot respects authored prerequisites and rejects malformed growth definitions and timers', () => {
  const blocked = {
    id: 'seedshot-prerequisite-test',
    devices: [
      { id: 'anchor', type: 'activate', x: 60, y: 100 },
      {
        id: 'seed-bud', type: 'activate', x: 220, y: 100,
        shootable: true, temporaryMs: 1200, requiresDevices: [{ deviceId: 'anchor', value: true }],
        blockedHint: 'Wake the anchor first.'
      }
    ],
    required: [{ deviceId: 'anchor', value: true }]
  };
  const h = harness(blocked);
  h.player.projectiles = { items: [{
    prevX: 100, prevY: 100, x: 300, y: 100, radius: 4, alive: true, consumed: false
  }] };
  h.tick();
  assert.equal(h.puzzles.states.get('seed-bud'), false);
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.message === 'Wake the anchor first.'));

  assert.throws(() => {
    const invalid = new PuzzleSystem();
    invalid.start({
      id: 'invalid-seedshot-growth',
      devices: [{ id: 'bud', type: 'activate', x: 10, y: 10 }],
      growths: [{ id: 'shelf', x: 0, y: 20, w: 100, h: 18, when: { deviceId: 'bud', value: true } }]
    });
  }, /Invalid coral growth platform/);

  const config = { ...blocked, id: 'seedshot-timer-validation' };
  const valid = new PuzzleSystem();
  valid.start(config);
  const snapshot = valid.serialize();
  assert.throws(() => valid.validateSnapshot({
    ...snapshot, shootableTimers: { unknown: 400 }
  }), /Saved Seedshot timers/);
});

test('legacy puzzle saves cannot leave a temporary Seedshot shelf permanently grown', () => {
  const config = {
    id: 'seedshot-legacy-save-test',
    devices: [
      { id: 'anchor', type: 'activate', x: 60, y: 100 },
      { id: 'seed-bud', type: 'activate', x: 220, y: 100, shootable: true, temporaryMs: 1200, optionalOnRestore: true }
    ],
    required: [{ deviceId: 'anchor', value: true }]
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);
  puzzles.states.set('seed-bud', true);
  const legacy = puzzles.serialize();
  delete legacy.shootableTimers;
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(legacy), true);
  assert.equal(restored.states.get('seed-bud'), false);
  assert.equal(restored.shootableTimers.size, 0);

  const preSeedshot = puzzles.serialize();
  delete preSeedshot.states['seed-bud'];
  delete preSeedshot.shootableTimers;
  const fromOlderSave = new PuzzleSystem();
  fromOlderSave.start(config);
  assert.equal(fromOlderSave.restore(preSeedshot), true,
    'saves created before the optional Seedshot device existed remain loadable');
  assert.equal(fromOlderSave.states.get('seed-bud'), false);
});

test('Living Reef opens a physically sealed upper grotto after awakening the bubble gate', () => {
  const level = createLevel(1);
  const h = harness(level.puzzle);

  assert.equal(level.puzzle.gates.length, 1);
  assert.deepEqual(level.puzzle.gates[0].when, { deviceId: 'bubble-vent', value: true });
  assert.ok(level.platforms.some(platform => platform.id === 'bubble-perch'));
  assert.ok(level.platforms.some(platform => platform.id === 'upper-reef-crown'));
  assert.ok(level.collectibles.some(item => item.type === 'powerup' && item.powerUp === 'golden-krill' && item.x === 1660 && item.y === 250),
    'the sealed upper grotto contains a reward on its crown ledge');

  interactAt(h, 850, 430);
  assert.equal(h.puzzles.states.get('bubble-vent'), false, 'the gate switch waits for the first bloom');
  interactAt(h, 620, 385);
  assert.equal(h.puzzles.states.get('outer-bud'), true);
  interactAt(h, 850, 430);
  assert.equal(h.puzzles.states.get('bubble-vent'), true, 'the bubble mechanism opens the passage');
  assert.equal(level.puzzle.gates[0].when.deviceId, 'bubble-vent');
  assert.equal(level.puzzle.currents.some(current => current.when?.deviceId === 'bubble-vent'), false,
    'the switch changes world access rather than adding a redundant upward push');

  for (const [x, y] of [[1510, 260], [2130, 395], [3020, 255], [3900, 375]]) interactAt(h, x, y);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Anemone Gardens uses the pearl shell as a pressure-plate key and opens a crossing current', () => {
  const h = harness(createLevel(2).puzzle);
  interactAt(h, 700, 390);
  interactAt(h, 2100, 255);
  assert.equal(h.puzzles.sequenceProgress, 2);

  pushObjectToStop(h, 'garden-shell-weight', 220);
  assert.equal(h.puzzles.states.get('garden-shell-weight'), 2);
  assert.equal(h.puzzles.states.get('shell-plate'), true, 'the shell activates its linked pressure plate');
  assert.equal(h.puzzles.schools[0].route.length, 5);
  assert.deepEqual(h.puzzles.schools[0].routeDevices, [
    'blue-anemone', 'crosscurrent-anemone', 'shell-plate', 'hollow-anemone', 'garden-lantern'
  ]);

  h.player.x = 3150;
  h.player.y = 410;
  h.player.vx = 0;
  h.player.vy = 0;
  h.tick();
  assert.ok(h.player.vx > 0 && h.player.vy < 0, 'the open current carries the player across the sharp-shell gap');

  interactAt(h, 3300, 390);
  interactAt(h, 4100, 270);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Heart of the Reef teaches sonar discovery before the hidden echo shell unlocks the final heart', () => {
  const h = harness(createLevel(3).puzzle);
  interactAt(h, 820, 260);
  interactAt(h, 2250, 390);

  interactAt(h, 3650, 265);
  assert.equal(h.puzzles.states.get('root-heart'), false, 'the root heart is locked before the echo shell is restored');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && /echo shell/i.test(event.payload.message)));

  h.player.x = 3200 - h.player.width / 2;
  h.player.y = 340 - h.player.height / 2;
  h.controls.sonar = true;
  h.tick();
  h.controls.sonar = false;
  h.tick();
  const echoShell = h.puzzles.devices.find(item => item.id === 'deep-echo-shell');
  assert.ok(echoShell.revealMs > 0, 'sonar reveals the hidden echo shell in the reef passage');

  interactAt(h, 3200, 340);
  assert.equal(h.puzzles.states.get('deep-echo-shell'), true);
  interactAt(h, 3650, 265);
  assert.equal(h.puzzles.isComplete(), true);

  h.controls.sonar = true;
  h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true, 'sonar still exposes the Warden core after the expanded puzzle');
});



test('Flooded Archives combines magnetic repulsion with sluice and stone-weight routing', () => {
  const h = harness(PUZZLE_LEVELS[5]);
  interactAt(h, 720, 340);
  interactAt(h, 1900, 340);
  assert.equal(h.puzzles.states.get('west-current-gate'), true);

  interactAt(h, 3250, 220);
  interactAt(h, 3250, 220);
  for (let frame = 0; frame < 420; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('archive-iron-relic'), 1, 'repulsion moves the iron relic into its magnetic cradle');
  assert.equal(h.puzzles.states.get('archive-magnetic-cradle'), true);

  interactAt(h, 3050, 340);
  assert.equal(h.puzzles.states.get('east-waterwheel-gate'), true);
  const weight = h.puzzles.objectPositions.get('archive-weight');
  assert.equal(weight.x, 3860, 'opening the sluices does not pull the stone weight into the current');
  for (let frame = 0; frame < 60; frame += 1) h.tick();
  assert.equal(weight.x, 3860, 'the stone weight stays put until the player pushes it east');

  for (let frame = 0; frame < 260 && !h.puzzles.isComplete(); frame += 1) {
    const position = h.puzzles.objectPositions.get('archive-weight');
    h.player.x = position.x - 20; h.player.y = 338; h.player.vx = 180; h.player.vy = 0;
    h.tick();
  }
  assert.equal(h.puzzles.states.get('archive-weight'), 2, 'the current helps seat the stone weight at the final stop');
  assert.equal(h.puzzles.states.get('archive-cradle'), true, 'the linked cradle recognizes the stone weight');
  assert.equal(h.puzzles.isComplete(), true, 'magnetic routing, all sluices and the stone weight are required');
});

test('Colossus Sanctuary seats its weight before the traced observatory beam opens the gate', () => {
  const h = harness(PUZZLE_LEVELS[6]);
  for (let frame = 0; frame < 220; frame += 1) {
    const position = h.puzzles.objectPositions.get('weight-gallery');
    h.player.x = position.x - 20;
    h.player.y = 333;
    h.player.vx = 180;
    h.tick();
  }
  h.player.vx = 0;
  assert.equal(h.puzzles.states.get('weight-gallery'), 1);
  assert.equal(h.puzzles.objectPositions.get('weight-gallery').x, 1150);
  assert.equal(h.puzzles.states.get('colossus-pressure-plate'), true);

  interactAt(h, 1200, 230);
  for (let frame = 0; frame < 240; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('colossus-core-cradle-west'), true,
    'attraction seats the magnetic core in the western cradle');

  interactAt(h, 2850, 230);
  interactAt(h, 2850, 230);
  for (let frame = 0; frame < 650; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('colossus-core-cradle-east'), true,
    'repulsion carries the magnetic core to the eastern cradle');

  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 2300, 330);
  interactAt(h, 3400, 340);
  interactAt(h, 3900, 340);

  assert.equal(h.puzzles.states.get('colossus-prism'), true);
  assert.equal(h.puzzles.isComplete(), true);

  h.player.x = 3400; h.player.y = 330; h.player.vx = 0; h.player.vy = 0;
  h.tick();
  assert.ok(h.player.vx > 0 && h.player.vy < 0, 'the first pressure valve opens an up-current');
  h.player.x = 3900; h.player.y = 330; h.player.vx = 0; h.player.vy = 0;
  h.tick();
  assert.ok(h.player.vx > 0 && h.player.vy > 0, 'the second pressure valve opens a down-current');
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true, 'sonar still exposes the boss core after the sanctuary is restored');
});

test('Tangled Forest and Spore Gardens complete through their authored environmental chains', () => {
  const forest = harness(PUZZLE_LEVELS[10]);
  for (const [x, y] of [[540, 340], [1370, 330], [2350, 340], [3910, 340]]) interactAt(forest, x, y);
  assert.equal(forest.puzzles.isComplete(), true);
  assert.equal(forest.puzzles.states.get('kelp-fan'), 1);

  const garden = harness(PUZZLE_LEVELS[11]);
  for (const [x, y] of [[520, 340], [1710, 330], [2200, 330], [3020, 335], [3650, 340], [4200, 320]]) interactAt(garden, x, y);
  assert.equal(garden.puzzles.isComplete(), true);
  assert.equal(garden.puzzles.sequenceProgress, 3);
  assert.ok(garden.puzzles.schools[0].route.length >= 6);
  assert.deepEqual(garden.puzzles.schools[0].routeDevices, [
    'amber-spore-bell', 'teal-spore-bell', 'crosswind-fan',
    'violet-spore-bell', 'mooncap-frond', 'central-bloom'
  ]);
});

test('Spore Gardens glowfish guide the fan and frond steps between the three bells', () => {
  const h = harness(PUZZLE_LEVELS[11]);
  const school = h.puzzles.schools[0];
  interactAt(h, 520, 340);
  for (let frame = 0; frame < 20; frame += 1) h.tick();
  assert.ok(school.x > 330, 'the school leaves the first bell toward the teal bell');

  interactAt(h, 1710, 330);
  for (let frame = 0; frame < 20; frame += 1) h.tick();
  assert.ok(school.x < 2200, 'the school guides the player to the crosswind fan before the violet bell');

  interactAt(h, 2200, 330);
  for (let frame = 0; frame < 20; frame += 1) h.tick();
  assert.ok(school.x < 3020, 'the school moves on to the violet bell after the fan is aligned');
});

test('Kelp Cathedral completes when the seed stone reaches its linked root cradle', () => {
  const h = harness(PUZZLE_LEVELS[12]);
  interactAt(h, 3190, 350);
  assert.equal(h.puzzles.objectPositions.get('root-seed-stone').x, 3190, 'seed stone is locked until all root pillars are restored');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && /all three root pillars/i.test(event.payload.message)));

  interactAt(h, 470, 340);
  assert.equal(h.puzzles.states.get('tide-valve'), true);
  interactAt(h, 1010, 330);
  assert.equal(h.puzzles.states.get('tide-deflector'), 1);
  assert.equal(h.puzzles.states.get('tide-receiver'), true, 'the aligned deflector lights the external receiver');

  for (const [x, y] of [[1980, 340], [2300, 340], [2610, 340]]) interactAt(h, x, y);

  for (let frame = 0; frame < 220; frame += 1) {
    const position = h.puzzles.objectPositions.get('root-seed-stone');
    h.player.x = position.x - 20;
    h.player.y = 338;
    h.player.vx = 180;
    h.player.vy = 0;
    h.tick();
  }

  assert.equal(h.puzzles.states.get('root-seed-stone'), 1);
  assert.equal(h.puzzles.states.get('root-cradle'), true);
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(PUZZLE_LEVELS[12]);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);
});


test('Frozen Labyrinth uses sonar discovery before the mirror chain can complete', () => {
  const h = harness(PUZZLE_LEVELS[13]);
  h.player.x = 2700 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-frost-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 2820, 330);
  assert.equal(h.puzzles.states.get('hidden-frost-receiver'), false, 'receiver stays dormant until both mirrors are aligned');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'shore-mirror'));
  interactAt(h, 2130, 335);
  assert.equal(h.puzzles.states.get('blue-mirror'), 0, 'the blue mirror stays locked until the shore prism is lit');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'shore-prism'));
  interactAt(h, 700, 340);
  for (let turn = 0; turn < 3; turn += 1) interactAt(h, 2130, 335);

  const saved = h.puzzles.serialize();
  const resumed = harness(PUZZLE_LEVELS[13]);
  assert.equal(resumed.puzzles.restore(saved), true, 'mirror alignment survives a save');
  resumed.player.x = 2700 - resumed.player.width / 2;
  resumed.player.y = 318;
  resumed.controls.sonar = true; resumed.tick();
  resumed.controls.sonar = false; resumed.tick();
  interactAt(resumed, 2820, 330);
  for (let turn = 0; turn < 2; turn += 1) interactAt(resumed, 3980, 335);
  assert.equal(resumed.puzzles.states.get('shore-mirror'), 1);
  assert.equal(resumed.puzzles.states.get('blue-mirror'), 3);
  assert.equal(resumed.puzzles.states.get('hidden-frost-receiver'), true);
  assert.equal(resumed.puzzles.states.get('aurora-mirror'), 2);
  assert.equal(resumed.puzzles.isComplete(), true);
});

test('Drifting Ice Fields gates each floe behind the previous mooring and keeps currents off seated floes', () => {
  const h = harness(PUZZLE_LEVELS[14]);
  interactAt(h, 1690, 340);
  assert.equal(h.puzzles.states.get('west-current-valve'), false, 'the first crossing cannot open before its floe is moored');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'west-mooring'));

  const middleStart = h.puzzles.objectPositions.get('middle-floe');
  h.player.x = middleStart.x - 20; h.player.y = 333; h.player.vx = 180; h.player.vy = 0; h.tick();
  assert.equal(middleStart.x, 2200, 'the middle floe stays locked until the western crossing opens');
  h.player.vx = 0;

  const pushToMooring = (deviceId) => {
    for (let frame = 0; frame < 600; frame += 1) {
      const position = h.puzzles.objectPositions.get(deviceId);
      h.player.x = position.x - 20; h.player.y = 333; h.player.vx = 180; h.player.vy = 0;
      h.tick();
    }
    h.player.vx = 0;
    h.tick();
  };

  pushToMooring('west-floe');
  assert.equal(h.puzzles.states.get('west-mooring'), true);
  interactAt(h, 1690, 340);
  assert.equal(h.puzzles.states.get('west-current-valve'), true);
  const westFloeX = h.puzzles.objectPositions.get('west-floe').x;
  for (let frame = 0; frame < 120; frame += 1) h.tick();
  assert.equal(h.puzzles.objectPositions.get('west-floe').x, westFloeX, 'the crossing current does not dislodge the moored western floe');

  pushToMooring('middle-floe');
  assert.equal(h.puzzles.states.get('middle-mooring'), true);
  interactAt(h, 2860, 340);
  pushToMooring('east-floe');
  assert.equal(h.puzzles.states.get('east-mooring'), true);
  interactAt(h, 4100, 340);
  h.player.x = 4550; h.player.y = 440; h.player.vx = 0; h.player.vy = 0;
  for (let frame = 0; frame < 120; frame += 1) h.tick();

  for (const id of ['west-floe', 'middle-floe', 'east-floe']) {
    assert.equal(h.puzzles.states.get(id), 1, `${id} reaches its authored mooring stop`);
  }
  for (const id of ['west-mooring', 'middle-mooring', 'east-mooring']) {
    assert.equal(h.puzzles.states.get(id), true, `${id} only registers its linked floe`);
  }
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(PUZZLE_LEVELS[14]);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);

  const wrongObject = new PuzzleSystem();
  wrongObject.start(PUZZLE_LEVELS[14]);
  wrongObject.objectPositions.set('west-floe', { x: 2520, y: 345 });
  wrongObject.update(1 / 60, []);
  assert.equal(wrongObject.states.get('middle-mooring'), false, 'a floe cannot activate another floe\'s linked mooring');
});

test('Aurora Vault gates the beacon order, then places the sonar archive beside the final prism', () => {
  const h = harness(PUZZLE_LEVELS[15]);
  h.player.x = 4200 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-archive-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 2240, 335);
  assert.equal(h.puzzles.states.get('vault-beacon'), false, 'the vault beacon cannot precede the low beacon');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'low-beacon'));
  interactAt(h, 4250, 330);
  assert.equal(h.puzzles.states.get('hidden-archive-receiver'), false, 'the archive waits for the aurora prism');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'aurora-prism'));
  for (const [x, y] of [[760, 335], [2240, 335], [3730, 335], [4050, 330], [4050, 330], [4250, 330]]) {
    interactAt(h, x, y);
  }
  assert.equal(h.puzzles.sequenceProgress, 3);
  assert.equal(h.puzzles.states.get('prism-wheel'), 2);
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.config.bossWeakness.windowMs, 1900);
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true);
  assert.ok(h.events.some(event => event.name === 'boss.weakpointExposed'));
});


test('Pressure Stations completes after sonar discovery and the three station routes are restored', () => {
  const h = harness(PUZZLE_LEVELS[16]);
  h.player.x = 2500 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-sponge-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();

  interactAt(h, 1450, 335);
  assert.equal(h.puzzles.states.get('north-deflector'), 0, 'the deflector remains locked until the intake valve opens');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'north-station-valve'));
  interactAt(h, 700, 340);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 1450, 335);
  interactAt(h, 3500, 340);
  assert.equal(h.puzzles.states.get('lower-lock-valve'), false, 'the lower lock waits for the sonar relay');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'hidden-sponge-receiver'));
  interactAt(h, 2500, 330);
  interactAt(h, 3500, 340);
  interactAt(h, 4250, 330);

  assert.equal(h.puzzles.states.get('north-station-valve'), true);
  assert.equal(h.puzzles.states.get('north-deflector'), 2);
  assert.equal(h.puzzles.states.get('hidden-sponge-receiver'), true);
  assert.equal(h.puzzles.states.get('lower-lock-valve'), true);
  assert.equal(h.puzzles.states.get('transit-relief-wheel'), 1);
  assert.equal(h.puzzles.isComplete(), true);
});


test('Black Smoker Fields repeats a save-safe surge phase to move its basalt core', () => {
  const h = harness(PUZZLE_LEVELS[17]);
  h.player.x = 760 - h.player.width / 2;
  h.player.y = 323;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-smoker-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();

  interactAt(h, 1500, 335);
  assert.equal(h.puzzles.states.get('west-basalt-baffle'), 0, 'the western baffle waits for the hidden sonar receiver');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'hidden-smoker-receiver'));
  const coreStart = h.puzzles.objectPositions.get('smoker-core');
  h.puzzles.phaseTimes.set('smoker-pulse', 0);
  h.player.x = 4550; h.player.y = 440; h.player.vx = 0; h.player.vy = 0;
  h.tick();
  assert.equal(coreStart.x, 2500, 'the active surge cannot move the locked core');

  interactAt(h, 760, 335);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 1500, 335);
  for (let frame = 0; frame < 650; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('smoker-cradle'), true, 'the timed surge seats the core');
  for (let turn = 0; turn < 3; turn += 1) interactAt(h, 3600, 335);
  interactAt(h, 4250, 330);

  assert.equal(h.puzzles.states.get('smoker-core'), 1);
  assert.equal(h.puzzles.states.get('smoker-cradle'), true);
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  assert.ok(saved.phases['smoker-pulse'] >= 0 && saved.phases['smoker-pulse'] < 4200);
  const restored = new PuzzleSystem();
  restored.start(PUZZLE_LEVELS[17]);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);
  assert.equal(restored.serialize().phases['smoker-pulse'], saved.phases['smoker-pulse']);
});


test('Abyssal Engine restores its three rings and exposes the Sovereign core with sonar', () => {
  const h = harness(PUZZLE_LEVELS[18]);
  h.player.x = 2300 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-echo-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();

  interactAt(h, 2300, 330);
  assert.equal(h.puzzles.states.get('hidden-echo-receiver'), false, 'the echo coil waits for the intake prism');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'intake-prism'));
  interactAt(h, 1450, 335);
  assert.equal(h.puzzles.states.get('intake-deflector'), 0, 'the intake deflector waits for its valve');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'intake-valve'));
  interactAt(h, 700, 340);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 1450, 335);
  interactAt(h, 2300, 330);
  interactAt(h, 3000, 340);
  for (let turn = 0; turn < 3; turn += 1) interactAt(h, 3600, 335);
  interactAt(h, 4250, 330);

  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.states.get('intake-deflector'), 2);
  assert.equal(h.puzzles.states.get('light-coil'), 3);
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true);
  assert.ok(h.events.some(event => event.name === 'boss.weakpointExposed'));
});


test('Rune Fjords reveals the final rune and opens the gate after the ordered sequence', () => {
  const h = harness(PUZZLE_LEVELS[19]);
  h.player.x = 3650 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'sky-rune').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 2150, 335);
  assert.equal(h.puzzles.states.get('tide-rune'), false, 'the tide rune waits for the shore rune');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'shore-rune'));
  interactAt(h, 3650, 335);
  assert.equal(h.puzzles.states.get('sky-rune'), false, 'the sky rune waits for the tide rune');
  interactAt(h, 4250, 330);
  assert.equal(h.puzzles.states.get('fjord-gate'), 0, 'the fjord gate remains locked until the runes are restored');
  interactAt(h, 700, 335);
  interactAt(h, 2150, 335);
  interactAt(h, 3650, 335);
  interactAt(h, 4250, 330);
  assert.equal(h.puzzles.sequenceProgress, 3);
  assert.equal(h.puzzles.states.get('fjord-gate'), 1);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Roots of Yggdrasil seats two distinct root weights and preserves both in a save', () => {
  const h = harness(PUZZLE_LEVELS[20]);
  h.player.x = 2450 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-root-rune-a').revealMs > 0);
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-root-rune-b').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 2650, 330);
  assert.equal(h.puzzles.states.get('hidden-root-rune-b'), false, 'the second root rune waits for the first');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'hidden-root-rune-a'));
  interactAt(h, 2300, 330);
  interactAt(h, 2300, 330);
  assert.equal(h.puzzles.states.get('hidden-root-rune-a'), false, 'the root runes wait for the World Tree current');
  interactAt(h, 2200, 340);
  interactAt(h, 2300, 330);
  interactAt(h, 2650, 330);
  interactAt(h, 4150, 335);
  assert.equal(h.puzzles.states.get('world-tree-mirror'), 0, 'the mirror waits for both root weights');
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 4150, 335);

  h.player.x = 4550; h.player.y = 440; h.player.vx = 0; h.player.vy = 0;
  for (let frame = 0; frame < 240; frame += 1) h.tick();

  assert.equal(h.puzzles.states.get('west-root-weight'), 1);
  assert.equal(h.puzzles.states.get('west-root-plate'), true);
  assert.equal(h.puzzles.states.get('east-root-weight'), 1);
  assert.equal(h.puzzles.states.get('east-root-plate'), true);
  interactAt(h, 4150, 335);
  interactAt(h, 4150, 335);
  assert.equal(h.puzzles.states.get('world-tree-mirror'), 2);
  assert.equal(h.puzzles.isComplete(), true);
  const saved = h.puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(PUZZLE_LEVELS[20]);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.isComplete(), true);
});

test('Ragnarok Sanctum combines the rune sequence, root anchor and aurora seal', () => {
  const h = harness(PUZZLE_LEVELS[21]);
  h.player.x = 2500 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'fjord-rune-c').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 1500, 335);
  assert.equal(h.puzzles.states.get('fjord-rune-b'), false, 'the second rune waits for the first');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'fjord-rune-a'));
  interactAt(h, 2850, 340);
  assert.equal(h.puzzles.states.get('root-valve'), false, 'the World Root valve waits for the rune sequence');
  interactAt(h, 4250, 330);
  assert.equal(h.puzzles.states.get('sanctum-wheel'), 0, 'the Ragnarok wheel waits for the root anchor');
  interactAt(h, 700, 335);
  interactAt(h, 1500, 335);
  interactAt(h, 2500, 335);

  h.player.x = 3650 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-aurora-receiver').revealMs > 0);
  h.controls.sonar = false; h.tick();
  interactAt(h, 3650, 330);
  assert.equal(h.puzzles.states.get('hidden-aurora-receiver'), false, 'the aurora seal waits for the sanctum prism');
  interactAt(h, 2850, 340);

  h.player.x = 4550; h.player.y = 440; h.player.vx = 0; h.player.vy = 0;
  for (let frame = 0; frame < 240; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('root-anchor'), 1);
  assert.equal(h.puzzles.states.get('root-cradle'), true);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 4250, 330);

  h.player.x = 3650 - h.player.width / 2;
  h.player.y = 318;
  h.controls.sonar = true; h.tick();
  h.controls.sonar = false; h.tick();
  interactAt(h, 3650, 330);

  assert.equal(h.puzzles.sequenceProgress, 3);
  assert.equal(h.puzzles.isComplete(), true);
  h.controls.sonar = true; h.tick();
  assert.equal(h.puzzles.isBossVulnerable(), true);
  assert.ok(h.events.some(event => event.name === 'boss.weakpointExposed'));
});

test('successful interactions create a visible pulse that fades without affecting saved puzzle state', () => {
  const h = harness(PUZZLE_LEVELS[1]);
  interactAt(h, 620, 385);
  const bud = h.puzzles.devices.find(item => item.id === 'outer-bud');
  assert.equal(h.puzzles.states.get('outer-bud'), true);
  assert.ok(bud.pulseMs > 1000, 'a successful press starts a strong activation pulse');
  const saved = h.puzzles.serialize();
  assert.equal(Object.hasOwn(saved.states, 'outer-bud'), true);
  h.puzzles.update(1.5, [h.actor]);
  assert.equal(bud.pulseMs, 0, 'the visual pulse naturally fades');
  assert.equal(h.puzzles.states.get('outer-bud'), true, 'the activated state remains persistent');
});

test('the first reef bloom activates a gentle current toward the next raised switch', () => {
  const h = harness(PUZZLE_LEVELS[1]);
  interactAt(h, 620, 385);
  h.player.x = 900;
  h.player.y = 320;
  h.player.vx = 0;
  h.player.vy = 0;
  h.tick();
  assert.ok(h.player.vx > 0, 'the first bloom pushes the player along the reef route');
  assert.ok(h.player.vy < 0, 'the current also guides the player toward the higher next bloom');
});

test('first-three puzzle families render distinct vector icon details', () => {
  const calls = [];
  const ctx = new Proxy({}, {
    get(target, key) {
      if (!(key in target)) target[key] = (...args) => calls.push(String(key));
      return target[key];
    },
    set(target, key, value) {
      target[key] = value;
      return true;
    }
  });

  for (const levelNumber of [1, 2, 3]) {
    const puzzle = new PuzzleSystem();
    puzzle.start(PUZZLE_LEVELS[levelNumber]);
    calls.length = 0;
    puzzle.render(ctx);
    assert.ok(calls.includes('bezierCurveTo'), `level ${levelNumber} should draw illustrated icon curves`);
    assert.ok(calls.includes('ellipse'), `level ${levelNumber} should draw layered icon shapes`);
    assert.ok(calls.includes('stroke') && calls.includes('fill'), `level ${levelNumber} should draw outlined, filled art`);
  }
});

test('Reef Hearts glowfish join the player after the Tide Heart is restored', () => {
  const h = harness(PUZZLE_LEVELS[3]);
  const school = h.puzzles.schools[0];
  const startingX = school.x;
  h.tick();
  assert.equal(school.x, startingX, 'the glowfish wait near the dormant Tide Heart');

  interactAt(h, 820, 260);
  assert.equal(h.puzzles.states.get('tide-heart'), true);
  assert.equal(school.following, true, 'the school switches into companion mode after the Tide Heart is restored');

  h.player.x = 1100;
  h.player.y = 310;
  h.player.facing = 1;
  for (let frame = 0; frame < 90; frame += 1) h.tick();

  const followTargetX = h.player.x + h.player.width / 2 - 108;
  const followTargetY = h.player.y + h.player.height / 2 - 14;
  assert.ok(school.x > startingX, 'the school swims after the player as they progress');
  assert.ok(Math.abs(school.x - followTargetX) < 24, 'the school settles behind the player');
  assert.ok(Math.abs(school.y - followTargetY) < 24, 'the school follows the player vertically too');
});

test('Forgotten Entrance, Flooded Archives and Colossus mechanisms render purpose-built vector icons', () => {
  const calls = [];
  const ctx = new Proxy({}, {
    get(target, key) { if (!(key in target)) target[key] = (...args) => calls.push(String(key)); return target[key]; },
    set(target, key, value) { target[key] = value; return true; }
  });
  for (const levelNumber of [4, 5, 6]) {
    const puzzle = new PuzzleSystem();
    puzzle.start(PUZZLE_LEVELS[levelNumber]);
    calls.length = 0;
    puzzle.render(ctx);
    assert.ok(calls.includes('quadraticCurveTo') || calls.includes('bezierCurveTo'), `level ${levelNumber} should draw illustrated mechanism details`);
    assert.ok(calls.includes('stroke') && calls.includes('fill'), `level ${levelNumber} should draw layered, outlined art`);
  }
});

test('Living Reef glowfish join the player after the first coral bud is awakened', () => {
  const h = harness(PUZZLE_LEVELS[1]);
  const school = h.puzzles.schools[0];
  const startingX = school.x;
  h.tick();
  assert.equal(school.x, startingX, 'the glowfish wait near the dormant first bloom');

  interactAt(h, 620, 385);
  assert.equal(h.puzzles.states.get('outer-bud'), true);
  assert.equal(school.following, true, 'the school switches into companion mode after the first bloom');

  h.player.x = 900;
  h.player.y = 300;
  h.player.facing = 1;
  for (let frame = 0; frame < 90; frame += 1) h.tick();

  const followTargetX = h.player.x + h.player.width / 2 - 108;
  const followTargetY = h.player.y + h.player.height / 2 - 14;
  assert.ok(school.x > startingX, 'the school swims after the player as they progress');
  assert.ok(Math.abs(school.x - followTargetX) < 24, 'the school settles behind the player');
  assert.ok(Math.abs(school.y - followTargetY) < 24, 'the school follows the player vertically too');
});


test('Echo 1: the Tidal Chorus follows the glowfish sequence and lights the crown prism', () => {
  const h = harness(createBonusLevel(1).puzzle);
  interactAt(h, 1650, 330);
  assert.equal(h.puzzles.states.get('echo-pearl-b'), false, 'the second pearl stays locked until the first is awakened');
  interactAt(h, 650, 345);
  interactAt(h, 1650, 330);
  interactAt(h, 2920, 345);
  interactAt(h, 3550, 330);
  assert.equal(h.puzzles.states.get('tidal-vane'), 1);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 4100, 330);
  assert.equal(h.puzzles.states.get('coral-crown-mirror'), 2);
  assert.equal(h.puzzles.states.get('coral-echo-prism'), true);
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.config.bossWeakness.label, 'Ascendant Warden heart');
});

test('Echo 2: the Foundry bridge unlocks the second weight only after the first cradle seats', () => {
  const h = harness(createBonusLevel(2).puzzle);
  interactAt(h, 1600, 340);
  assert.equal(h.puzzles.states.get('resonance-switch'), false);
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' && event.payload.requiredDeviceId === 'foundry-west-cradle'));

  pushObjectToStop(h, 'foundry-west-weight', 280);
  assert.equal(h.puzzles.states.get('foundry-west-cradle'), true);
  interactAt(h, 1600, 340);
  assert.equal(h.puzzles.states.get('resonance-switch'), true);

  const eastStart = h.puzzles.objectPositions.get('foundry-east-weight');
  h.player.x = eastStart.x - 20; h.player.y = eastStart.y - 12; h.player.vx = 180; h.player.vy = 0; h.tick();
  assert.ok(eastStart.x > 2700, 'the eastern weight becomes pushable after the bridge opens');
  pushObjectToStop(h, 'foundry-east-weight', 280);
  assert.equal(h.puzzles.states.get('foundry-east-cradle'), true);
  interactAt(h, 3650, 330);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 4100, 330);
  assert.equal(h.puzzles.states.get('foundry-seal-prism'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Echo 3: sonar finds the ordered void signatures while the void tide changes currents', () => {
  const h = harness(createBonusLevel(3).puzzle);
  h.player.x = 1100; h.player.y = 300; h.player.vx = 0; h.player.vy = 0;
  h.puzzles.phaseTimes.set('void-tide', 0);
  h.tick();
  assert.ok(h.player.vx > 0, 'the active void tide pulls the player through the first current lane');

  const findAndActivate = (x, y, id) => {
    h.player.x = x - h.player.width / 2; h.player.y = y - h.player.height / 2;
    h.controls.sonar = true; h.tick();
    h.controls.sonar = false; h.tick();
    assert.ok(h.puzzles.devices.find(item => item.id === id).revealMs > 0, id + ' is revealed by sonar');
    interactAt(h, x, y);
  };
  findAndActivate(680, 330, 'void-signature-a');
  findAndActivate(2220, 330, 'void-signature-b');
  findAndActivate(3650, 330, 'void-signature-c');
  interactAt(h, 4310, 330);
  assert.equal(h.puzzles.sequenceProgress, 3);
  assert.equal(h.puzzles.states.get('void-heart-anchor'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Echo 4: the Thornheart current carries its seed into the cradle after the bloom sequence', () => {
  const h = harness(createBonusLevel(4).puzzle);
  interactAt(h, 1680, 335);
  assert.equal(h.puzzles.states.get('thorn-bloom-b'), false);
  interactAt(h, 620, 340);
  interactAt(h, 1680, 335);
  interactAt(h, 2820, 335);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 3340, 330);
  assert.equal(h.puzzles.states.get('thornheart-fan'), 2);

  for (let frame = 0; frame < 260; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('thornheart-seed'), 1);
  assert.equal(h.puzzles.states.get('thornheart-cradle'), true);
  interactAt(h, 4450, 330);
  assert.equal(h.puzzles.states.get('thornheart-seal'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Echo 5: Whiteout prisms form a staged three-beam route with a sonar shard gate', () => {
  const h = harness(createBonusLevel(5).puzzle);
  for (let turn = 0; turn < 3; turn += 1) interactAt(h, 2130, 335);
  assert.equal(h.puzzles.states.get('whiteout-mirror-b'), 0, 'the glacier mirror waits for the shoreline prism');
  interactAt(h, 700, 340);
  assert.equal(h.puzzles.states.get('whiteout-prism-a'), true);

  for (let turn = 0; turn < 3; turn += 1) interactAt(h, 2130, 335);
  assert.equal(h.puzzles.states.get('whiteout-prism-b'), true);
  h.player.x = 3400 - h.player.width / 2; h.player.y = 318;
  h.controls.sonar = true; h.tick();
  h.controls.sonar = false; h.tick();
  assert.ok(h.puzzles.devices.find(item => item.id === 'hidden-whiteout-shard').revealMs > 0);
  interactAt(h, 3400, 330);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 3980, 335);
  assert.equal(h.puzzles.states.get('whiteout-prism-c'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Echo 6: the deep pressure cycle respects valve locks and transports the core in pulses', () => {
  const h = harness(createBonusLevel(6).puzzle);
  const core = h.puzzles.objectPositions.get('deep-pressure-core');
  h.puzzles.phaseTimes.set('deep-pressure-pulse', 0);
  h.player.x = 4550; h.player.y = 440; h.tick();
  assert.equal(core.x, 2500, 'the pressure pulse cannot move a locked core');

  interactAt(h, 1550, 340);
  assert.equal(h.puzzles.states.get('deep-pressure-valve-b'), false);
  interactAt(h, 700, 340);
  interactAt(h, 1550, 340);
  for (let frame = 0; frame < 650; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('deep-pressure-core'), 1);
  assert.equal(h.puzzles.states.get('deep-pressure-cradle'), true);
  interactAt(h, 3600, 335);
  interactAt(h, 4300, 330);
  assert.equal(h.puzzles.states.get('pressure-relief-wheel'), 1);
  assert.equal(h.puzzles.states.get('deep-pressure-seal'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('Echo 7: the last root current seats its anchor before the prism and aurora seal', () => {
  const h = harness(createBonusLevel(7).puzzle);
  const reveal = (x, y, id) => {
    h.player.x = x - h.player.width / 2; h.player.y = y - h.player.height / 2;
    h.controls.sonar = true; h.tick();
    h.controls.sonar = false; h.tick();
    assert.ok(h.puzzles.devices.find(item => item.id === id).revealMs > 0);
  };
  interactAt(h, 1600, 335);
  assert.equal(h.puzzles.states.get('echo-rune-b'), false);
  interactAt(h, 650, 335);
  interactAt(h, 1600, 335);
  reveal(2550, 335, 'echo-rune-c');
  interactAt(h, 2550, 335);
  interactAt(h, 2950, 340);
  for (let frame = 0; frame < 260; frame += 1) h.tick();
  assert.equal(h.puzzles.states.get('echo-root-anchor'), 1);
  assert.equal(h.puzzles.states.get('echo-root-cradle'), true);

  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 4200, 330);
  assert.equal(h.puzzles.states.get('ragnarok-echo-prism'), true);
  reveal(3900, 330, 'hidden-aurora-seal');
  interactAt(h, 3900, 330);
  assert.equal(h.puzzles.states.get('hidden-aurora-seal'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('The Convergence finale combines four ordered fragments with two live beam relays', () => {
  const h = harness(createFinalLevel().puzzle);
  interactAt(h, 1600, 335);
  assert.equal(h.puzzles.states.get('convergence-shard-b'), false);
  interactAt(h, 620, 340);
  interactAt(h, 1600, 335);
  interactAt(h, 2700, 335);
  interactAt(h, 3650, 335);
  assert.equal(h.puzzles.sequenceProgress, 4);

  interactAt(h, 1050, 330);
  assert.equal(h.puzzles.states.get('convergence-west-prism'), true);
  for (let turn = 0; turn < 2; turn += 1) interactAt(h, 3450, 330);
  assert.equal(h.puzzles.states.get('convergence-east-prism'), true);
  interactAt(h, 4200, 330);
  assert.equal(h.puzzles.states.get('convergence-heart'), true);
  assert.equal(h.puzzles.isComplete(), true);
});


test('surf-enabled currents provide independent flow vectors to both co-op players and clear when a player leaves', () => {
  const h = harness({
    id: 'coop-current-surf-test',
    devices: [],
    currents: [{ x: 0, y: 0, w: 180, h: 100, vx: 120, vy: -30, surfMultiplier: 1.28 }]
  });
  const partner = {
    x: 80, y: 10, vx: 0, vy: 0, width: 30, height: 24,
    currentFlowX: 0, currentFlowY: 0, currentSurfMultiplier: 1,
    isSurfingCurrent: false
  };
  const partnerActor = {
    index: 1,
    player: partner,
    input: { isDown: () => false }
  };

  h.puzzles.update(1 / 60, [h.actor, partnerActor]);

  for (const player of [h.player, partner]) {
    assert.equal(player.currentFlowX, 120);
    assert.equal(player.currentFlowY, -30);
    assert.equal(player.currentSurfMultiplier, 1.28);
  }

  partner.x = 240;
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);

  assert.equal(partner.currentFlowX, 0, 'leaving the current clears the partner flow vector');
  assert.equal(partner.currentFlowY, 0);
  assert.equal(partner.currentSurfMultiplier, 1, 'leaving the current clears the partner surf bonus');
  assert.equal(h.player.currentFlowX, 120, 'the lead player remains inside the active current');
  assert.equal(h.player.currentSurfMultiplier, 1.28);
});


test('authored gravity wells pull and repel players with bounded acceleration', () => {
  const make = initial => harness({
    id: 'player-gravity-test',
    devices: [{ id: 'rune-anchor', type: 'polarity', x: 100, y: 100, initial }],
    magneticFields: [{
      id: 'player-well', controllerDeviceId: 'rune-anchor',
      x: 100, y: 100, radius: 200, strength: 180,
      affectsPlayers: true, objectIds: []
    }]
  });
  const attracted = make(1);
  attracted.player.x = 130; attracted.player.y = 90;
  attracted.tick();
  assert.ok(attracted.player.vx < 0, 'attraction accelerates the player toward the rune');
  assert.ok(attracted.player.vy < 0, 'attraction also acts vertically');

  const repelled = make(2);
  repelled.player.x = 130; repelled.player.y = 90;
  repelled.tick();
  assert.ok(repelled.player.vx > 0, 'repulsion accelerates the player away from the rune');
  assert.ok(repelled.player.vy > 0, 'repulsion acts vertically as well');
  assert.ok(Math.abs(repelled.player.vx) <= 300 && Math.abs(repelled.player.vy) <= 260,
    'gravity acceleration respects the player velocity limits');
});

test('gravity wells stay dormant behind prerequisites and affect co-op players independently', () => {
  const h = harness({
    id: 'gravity-coop-gate-test',
    devices: [
      { id: 'rune', type: 'polarity', x: 100, y: 100, initial: 0 },
      { id: 'valve', type: 'toggle', x: 300, y: 100 }
    ],
    magneticFields: [{
      id: 'gated-player-well', controllerDeviceId: 'rune', x: 100, y: 100,
      radius: 200, strength: 180, affectsPlayers: true, objectIds: [],
      when: { deviceId: 'valve', value: true }
    }]
  });
  const partner = { x: 55, y: 90, vx: 0, vy: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, input: { interact: false, isDown() { return false; } } };
  h.player.x = 130; h.player.y = 90;

  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.player.vx, 0, 'dormant fields apply no force');
  assert.equal(partner.vx, 0);

  h.puzzles.states.set('rune', 1);
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.player.vx, 0, 'a closed prerequisite disables the field immediately');

  h.puzzles.states.set('valve', true);
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.ok(h.player.vx < 0, 'the first player is attracted from the right');
  assert.ok(partner.vx > 0, 'the partner is independently attracted from the left');
});

test('overlapping gravity wells combine before a shared acceleration cap is applied', () => {
  const h = harness({
    id: 'stacked-gravity-test',
    devices: [
      { id: 'west-rune', type: 'polarity', x: 0, y: 100, initial: 2 },
      { id: 'east-rune', type: 'polarity', x: 200, y: 100, initial: 1 }
    ],
    magneticFields: [
      { id: 'west-well', controllerDeviceId: 'west-rune', x: 0, y: 100, radius: 500, strength: 500, affectsPlayers: true, objectIds: [] },
      { id: 'east-well', controllerDeviceId: 'east-rune', x: 200, y: 100, radius: 500, strength: 500, affectsPlayers: true, objectIds: [] }
    ]
  });
  h.player.x = 85; h.player.y = 88;
  h.puzzles.update(0.05, [h.actor]);
  assert.ok(h.player.vx > 12.9 && h.player.vx <= 13.000001, 'combined force is capped at 260 units/s²');
});

test('overlapping object wells share a bounded per-tick displacement', () => {
  const puzzles = new PuzzleSystem();
  puzzles.start({
    id: 'stacked-object-gravity-test',
    devices: [
      { id: 'rune-a', type: 'polarity', x: 200, y: 100, initial: 2 },
      { id: 'rune-b', type: 'polarity', x: 300, y: 100, initial: 2 },
      { id: 'relic', type: 'move', x: 100, y: 100, positions: 2, pushable: true, magnetic: true, w: 20, h: 20,
        bounds: { minX: 20, maxX: 400, minY: 20, maxY: 180 }, stops: [{ x: 100, y: 100 }, { x: 400, y: 100 }] }
    ],
    magneticFields: [
      { id: 'well-a', controllerDeviceId: 'rune-a', x: 200, y: 100, radius: 500, strength: 500, objectIds: ['relic'] },
      { id: 'well-b', controllerDeviceId: 'rune-b', x: 300, y: 100, radius: 500, strength: 500, objectIds: ['relic'] }
    ]
  });
  puzzles.update(0.05, []);
  const moved = 100 - puzzles.objectPositions.get('relic').x;
  assert.ok(moved > 0 && moved <= 16.000001, 'combined object displacement is capped once per simulation tick');
});

test('gravity-driven pushables stop at solid and one-way platforms', () => {
  const make = (x, y, field, platforms) => {
    const puzzles = new PuzzleSystem();
    puzzles.start({
      id: 'gravity-platform-collision-test',
      devices: [
        { id: 'rune', type: 'polarity', x: field.x, y: field.y, initial: 2 },
        { id: 'relic', type: 'move', x, y, positions: 2, pushable: true, magnetic: true, w: 20, h: 20,
          bounds: { minX: 20, maxX: 280, minY: 10, maxY: 180 }, stops: [{ x, y }, { x: 260, y: 160 }] }
      ],
      magneticFields: [{ id: 'gravity-relic', controllerDeviceId: 'rune', x: field.x, y: field.y, radius: 220, strength: 500, stopRadius: 12, objectIds: ['relic'] }]
    });
    puzzles.update(0.05, [], null, [], platforms);
    return puzzles.objectPositions.get('relic');
  };
  const solid = make(160, 50, { x: 220, y: 50 }, [{ x: 100, y: 0, w: 50, h: 100 }]);
  assert.equal(solid.x, 160, 'repulsion cannot push the relic through a solid wall');
  const oneWay = make(100, 20, { x: 100, y: 0 }, [{ x: 0, y: 40, w: 200, h: 10, oneWay: true }]);
  assert.equal(oneWay.y, 30, 'downward gravity motion lands on a one-way platform');
});

test('Nordic campaign levels author player-directed gravity behind their rune and route prerequisites', () => {
  for (const [level, controller, prerequisite] of [
    [19, 'fjord-gravity-anchor', 'tide-rune'],
    [20, 'yggdrasil-gravity-anchor', 'root-current-valve'],
    [21, 'ragnarok-gravity-anchor', 'root-valve']
  ]) {
    const config = PUZZLE_LEVELS[level];
    assert.ok(config.devices.some(item => item.id === controller && item.type === 'polarity'));
    const field = config.magneticFields?.find(item => item.affectsPlayers === true && item.controllerDeviceId === controller);
    assert.ok(field, `level ${level} includes a player-directed gravity well`);
    assert.deepEqual(field.objectIds, []);
    assert.equal(field.when.deviceId, prerequisite);
  }

  const yggdrasil = PUZZLE_LEVELS[20];
  assert.ok(yggdrasil.devices.some(item => item.id === 'yggdrasil-repel-anchor' && item.type === 'polarity'));
  assert.ok(yggdrasil.magneticFields.some(field => field.objectIds.includes('west-root-weight') && field.controllerDeviceId === 'yggdrasil-gravity-anchor'));
  assert.ok(yggdrasil.magneticFields.some(field => field.objectIds.includes('east-root-weight') && field.controllerDeviceId === 'yggdrasil-repel-anchor'));
  assert.ok(yggdrasil.required.some(item => item.deviceId === 'yggdrasil-gravity-anchor' && item.value === 1));
  assert.ok(yggdrasil.required.some(item => item.deviceId === 'yggdrasil-repel-anchor' && item.value === 2));

  const ragnarok = PUZZLE_LEVELS[21];
  assert.ok(ragnarok.magneticFields.some(field => field.objectIds.includes('root-anchor')));
  assert.ok(ragnarok.required.some(item => item.deviceId === 'ragnarok-gravity-anchor' && item.value === 1));
});


test('Nordic gravity wells route the authored root weights into their own cradles', () => {
  const roots = harness(PUZZLE_LEVELS[20]);
  roots.puzzles.states.set('root-current-valve', true);
  roots.puzzles.states.set('hidden-root-rune-b', true);
  roots.puzzles.states.set('yggdrasil-gravity-anchor', 1);
  roots.puzzles.states.set('yggdrasil-repel-anchor', 2);
  for (let frame = 0; frame < 240; frame += 1) {
    roots.puzzles.update(0.05, [], null, [], []);
    if (roots.puzzles.states.get('west-root-plate') && roots.puzzles.states.get('east-root-plate')) break;
  }
  assert.equal(roots.puzzles.states.get('west-root-weight'), 1);
  assert.equal(roots.puzzles.states.get('west-root-plate'), true);
  assert.equal(roots.puzzles.states.get('east-root-weight'), 1);
  assert.equal(roots.puzzles.states.get('east-root-plate'), true);

  const savedRoots = roots.puzzles.serialize();
  const resumedRoots = new PuzzleSystem();
  resumedRoots.start(PUZZLE_LEVELS[20]);
  assert.equal(resumedRoots.restore(savedRoots), true);
  assert.equal(resumedRoots.states.get('yggdrasil-gravity-anchor'), 1);
  assert.equal(resumedRoots.states.get('yggdrasil-repel-anchor'), 2);
  assert.deepEqual(resumedRoots.objectPositions.get('west-root-weight'), roots.puzzles.objectPositions.get('west-root-weight'));
  assert.deepEqual(resumedRoots.objectPositions.get('east-root-weight'), roots.puzzles.objectPositions.get('east-root-weight'));

  const sanctum = harness(PUZZLE_LEVELS[21]);
  sanctum.puzzles.states.set('root-valve', true);
  sanctum.puzzles.states.set('ragnarok-gravity-anchor', 1);
  for (let frame = 0; frame < 240; frame += 1) {
    sanctum.puzzles.update(0.05, [], null, [], []);
    if (sanctum.puzzles.states.get('root-cradle')) break;
  }
  assert.equal(sanctum.puzzles.states.get('root-anchor'), 1);
  assert.equal(sanctum.puzzles.states.get('root-cradle'), true);
});

test('thermal fields drive external devices with separate activation and release thresholds', () => {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  const config = {
    id: 'thermal-hysteresis-test',
    devices: [{ id: 'frost-relay', type: 'activate', x: 100, y: 100, label: 'Frost relay', external: true }],
    thermalFields: [{ id: 'frost', x: 0, y: 0, w: 200, h: 200, temperature: -45 }],
    thermalControls: [{ deviceId: 'frost-relay', mode: 'cold', activateAt: -35, releaseAt: -24 }]
  };
  puzzles.start(config);
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('frost-relay'), true);
  assert.equal(events.filter(event => event.name === 'puzzle.thermalThreshold').length, 1);
  config.thermalFields[0].temperature = -30;
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('frost-relay'), true, 'hysteresis holds state above the release threshold');
  config.thermalFields[0].temperature = -18;
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('frost-relay'), false);
  assert.equal(events.filter(event => event.name === 'puzzle.thermalThreshold').length, 2);
});

test('thermal exposure warns after its safe window and clears after leaving and recovering', () => {
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  const config = {
    id: 'thermal-exposure-test',
    devices: [],
    thermalFields: [{ id: 'hot-vent', x: 0, y: 0, w: 120, h: 100, temperature: 60,
      maxExposureMs: 3000, recoveryMs: 3000 }]
  };
  puzzles.start(config);
  const player = { x: 10, y: 10, width: 20, height: 20 };
  const actor = { index: 0, player };
  puzzles.update(3.1, [actor]);
  assert.equal(events.filter(event => event.name === 'puzzle.thermalExposure').length, 1);
  player.x = 200;
  puzzles.update(3.1, [actor]);
  assert.equal(events.filter(event => event.name === 'puzzle.thermalRecovered').length, 1);
});

test('thermal fields and threshold controls reject unsafe or inconsistent definitions', () => {
  const base = { id: 'invalid-thermal', devices: [] };
  assert.throws(() => new PuzzleSystem().start({
    ...base, thermalFields: [{ id: 'bad', x: 0, y: 0, w: -1, h: 20, temperature: 20 }]
  }), /Invalid thermal field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, thermalFields: [{ id: 'bad', x: 0, y: 0, w: 20, h: 20, temperature: 101 }]
  }), /Invalid thermal field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, devices: [{ id: 'manual', type: 'activate', x: 0, y: 0 }],
    thermalControls: [{ deviceId: 'manual', mode: 'heat', activateAt: 40, releaseAt: 30 }]
  }), /Invalid thermal control definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, devices: [{ id: 'relay', type: 'activate', x: 0, y: 0, external: true }],
    thermalControls: [{ deviceId: 'relay', mode: 'heat', activateAt: 30, releaseAt: 40 }]
  }), /Invalid thermal control definition/);
});

test('thermal threshold outputs persist as device state while exposure timers remain transient', () => {
  const config = {
    id: 'thermal-save-test',
    devices: [{ id: 'heat-relay', type: 'activate', x: 50, y: 50, external: true }],
    thermalFields: [{ id: 'vent', x: 0, y: 0, w: 100, h: 100, temperature: 55, maxExposureMs: 5000 }],
    thermalControls: [{ deviceId: 'heat-relay', mode: 'heat', activateAt: 40, releaseAt: 28 }]
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);
  puzzles.update(1 / 60, []);
  const snapshot = puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(snapshot), true);
  assert.equal(restored.states.get('heat-relay'), true);
  assert.equal(restored.thermalExposure.size, 0, 'transient player exposure does not survive a save');
});

test('Levels 15 and 17 author bounded thermal routes and hysteretic device outputs', () => {
  for (const level of [15, 17]) {
    const config = PUZZLE_LEVELS[level];
    assert.ok(config.thermalFields?.length, `level ${level} authors thermal fields`);
    assert.ok(config.thermalControls?.length, `level ${level} authors a thermal threshold output`);
    const puzzle = new PuzzleSystem();
    puzzle.start(config);
    assert.ok(puzzle.thermalFields.length <= 8);
  }
});


test('Level 17 smoker relay follows the hot plume and releases outside the pulse phase', () => {
  const puzzle = new PuzzleSystem();
  puzzle.start(PUZZLE_LEVELS[17]);
  assert.equal(puzzle.states.get('smoker-thermal-relay'), false);
  puzzle.phaseTimes.set('smoker-pulse', 0);
  puzzle.update(1 / 60, []);
  assert.equal(puzzle.states.get('smoker-thermal-relay'), true,
    'the relay activates above its heat threshold inside the hot plume');
  puzzle.phaseTimes.set('smoker-pulse', 2200);
  puzzle.update(1 / 60, []);
  assert.equal(puzzle.states.get('smoker-thermal-relay'), false,
    'the relay releases when the plume is inactive');
});

test('thermal exposure clears when its authored field is switched off', () => {
  const puzzle = new PuzzleSystem();
  const config = {
    id: 'thermal-field-shutdown',
    devices: [{ id: 'vent-switch', type: 'toggle', x: 0, y: 0 }],
    thermalFields: [{ id: 'vent', x: 0, y: 0, w: 100, h: 100, temperature: 60,
      maxExposureMs: 3000, when: { deviceId: 'vent-switch', value: true } }]
  };
  puzzle.start(config);
  puzzle.states.set('vent-switch', true);
  const actor = { index: 0, player: { x: 10, y: 10, width: 20, height: 20 } };
  puzzle.update(1, [actor]);
  assert.equal(puzzle.thermalExposure.has('vent:0'), true);
  puzzle.states.set('vent-switch', false);
  puzzle.update(1 / 60, [actor]);
  assert.equal(puzzle.thermalExposure.has('vent:0'), false);
});


test('cooperative puzzle roles require distinct player slots and release when a partner leaves', () => {
  const config = {
    id: 'cooperative-role-test',
    devices: [
      { id: 'dawn', type: 'plate', x: 50, y: 12, w: 90, h: 48, acceptPlayer: true, acceptPushable: false },
      { id: 'dusk', type: 'plate', x: 200, y: 12, w: 90, h: 48, acceptPlayer: true, acceptPushable: false },
      { id: 'solo', type: 'activate', x: 125, y: 12 },
      { id: 'cache', type: 'activate', x: 300, y: 12, external: true, hidden: true }
    ],
    cooperativeGroups: [{
      id: 'duet',
      roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'dusk', playerIndex: 1 }],
      soloFallbackDeviceId: 'solo', outputDeviceId: 'cache'
    }]
  };
  const h = harness(config);
  h.player.x = 35;
  const partner = { x: 185, y: 0, width: 30, height: 24 };
  const partnerActor = { index: 1, player: partner, fall: 0, input: { isDown: () => false } };

  h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('cache'), false, 'one player cannot occupy both distinct roles');
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('cache'), true, 'each player occupying their assigned plate activates the shared output');
  assert.equal(h.events.filter(event => event.name === 'puzzle.cooperativeGroupActivated').length, 1);

  partnerActor.fall = 500;
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('cache'), false, 'a falling partner no longer occupies a role plate');
  partnerActor.fall = 0;
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('cache'), true, 'the role challenge reactivates when the partner recovers');

  h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('cache'), false, 'removing a co-op slot clears transient role occupancy');
  assert.equal(h.events.filter(event => event.name === 'puzzle.cooperativeGroupReleased').length, 2);

  partner.x = 185;
  h.puzzles.update(1 / 60, [h.actor, partnerActor]);
  assert.equal(h.puzzles.states.get('cache'), true, 'rejoining restores the role challenge without stale occupancy');
});

test('cooperative role groups use a persistent solo fallback only when fewer players are active', () => {
  const config = {
    id: 'cooperative-solo-fallback-test',
    devices: [
      { id: 'dawn', type: 'plate', x: 50, y: 12, acceptPlayer: true },
      { id: 'dusk', type: 'plate', x: 200, y: 12, acceptPlayer: true },
      { id: 'solo', type: 'activate', x: 125, y: 12 },
      { id: 'cache', type: 'activate', x: 300, y: 12, external: true }
    ],
    cooperativeGroups: [{
      id: 'duet',
      roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'dusk', playerIndex: 1 }],
      soloFallbackDeviceId: 'solo', outputDeviceId: 'cache'
    }]
  };
  const h = harness(config);
  h.puzzles.states.set('solo', true);
  h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('cache'), true, 'solo fallback opens the optional shared output');
  const saved = h.puzzles.serialize();

  const restored = new PuzzleSystem();
  restored.start(config);
  restored.restore(saved);
  assert.equal(restored.states.get('cache'), false, 'role output is transient across restore');
  restored.update(1 / 60, [h.actor]);
  assert.equal(restored.states.get('cache'), true, 'the shared fallback switch persists and re-derives the output');

  const partner = { x: 0, y: 0, width: 30, height: 24 };
  restored.update(1 / 60, [h.actor, { index: 1, player: partner, input: { isDown: () => false } }]);
  assert.equal(restored.states.get('cache'), false, 'two active players must perform the distinct role challenge');
});

test('cooperative role group definitions reject duplicate roles and invalid shared outputs', () => {
  const base = {
    id: 'invalid-cooperative-role-test',
    devices: [
      { id: 'dawn', type: 'plate', x: 50, y: 12, acceptPlayer: true },
      { id: 'dusk', type: 'plate', x: 200, y: 12, acceptPlayer: true },
      { id: 'solo', type: 'activate', x: 125, y: 12 },
      { id: 'cache', type: 'activate', x: 300, y: 12, external: true }
    ]
  };
  assert.throws(() => new PuzzleSystem().start({
    ...base,
    cooperativeGroups: [{ id: 'duet', roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'dusk', playerIndex: 0 }], outputDeviceId: 'cache' }]
  }), /Invalid cooperative puzzle role group/);
  assert.throws(() => new PuzzleSystem().start({
    ...base,
    cooperativeGroups: [{ id: 'duet', roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'missing', playerIndex: 1 }], outputDeviceId: 'cache' }]
  }), /Invalid cooperative puzzle role group/);
  assert.throws(() => new PuzzleSystem().start({
    ...base,
    cooperativeGroups: [{ id: 'duet', roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'dusk', playerIndex: 1 }], outputDeviceId: 'solo' }]
  }), /Invalid cooperative puzzle role group/);
});


test('one player cannot satisfy two overlapping cooperative roles by occupying both plates', () => {
  const h = harness({
    id: 'cooperative-overlap-role-test',
    devices: [
      { id: 'dawn', type: 'plate', x: 50, y: 12, w: 90, h: 48, acceptPlayer: true, acceptPushable: false },
      { id: 'dusk', type: 'plate', x: 50, y: 12, w: 90, h: 48, acceptPlayer: true, acceptPushable: false },
      { id: 'cache', type: 'activate', x: 300, y: 12, external: true }
    ],
    cooperativeGroups: [{
      id: 'duet',
      roles: [{ plateId: 'dawn', playerIndex: 0 }, { plateId: 'dusk', playerIndex: 1 }],
      outputDeviceId: 'cache'
    }]
  });
  h.player.x = 35;
  h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('dawn'), true);
  assert.equal(h.puzzles.states.get('dusk'), true);
  assert.equal(h.puzzles.states.get('cache'), false,
    'the same slot occupying both role plates cannot impersonate the missing partner');
});


test('whistle calls emit per-player events and activate a nearby resonant listener', () => {
  const h = harness({
    id: 'whistle-resonator-test',
    devices: [{
      id: 'garden-crystal', type: 'activate', x: 180, y: 12, resonant: true,
      listensTo: ['whistle'], callRadius: 220, cooldownMs: 900
    }],
    required: [{ deviceId: 'garden-crystal', value: true }]
  });
  h.player.x = 100;
  h.player.y = 0;
  h.controls.interact = true;
  h.tick();
  h.controls.interact = false;
  h.tick();
  assert.equal(h.puzzles.states.get('garden-crystal'), false,
    'a resonant listener cannot be activated with the ordinary interact action');

  h.controls.callWhistle = true;
  h.tick();

  assert.equal(h.puzzles.states.get('garden-crystal'), true);
  assert.equal(h.puzzles.isComplete(), true);
  assert.equal(h.puzzles.callWaves.length, 1, 'a visible expanding call ring is created');
  assert.ok(h.events.some(event => event.name === 'player.call' &&
    event.payload.call === 'whistle' && event.payload.playerIndex === 0 &&
    event.payload.x === h.player.x + h.player.width / 2));
  assert.ok(h.events.some(event => event.name === 'puzzle.callResponse' &&
    event.payload.deviceId === 'garden-crystal'));
  assert.ok(h.events.some(event => event.name === 'puzzle.deviceChanged' &&
    event.payload.source === 'call' && event.payload.deviceId === 'garden-crystal'));

  for (let frame = 0; frame < 5; frame += 1) h.tick();
  assert.equal(h.events.filter(event => event.name === 'player.call').length, 1,
    'holding the call key does not repeat the call');
  assert.equal(h.events.filter(event => event.name === 'puzzle.callResponse').length, 1,
    'an already-awake crystal does not retrigger its response');
});

test('whistle listeners respect range and prerequisites', () => {
  const h = harness({
    id: 'whistle-range-test',
    devices: [
      { id: 'blue-anemone', type: 'activate', x: 40, y: 12 },
      {
        id: 'garden-crystal', type: 'activate', x: 300, y: 12, resonant: true,
        listensTo: ['whistle'], callRadius: 120, cooldownMs: 900,
        requiresDevices: [{ deviceId: 'blue-anemone', value: true }],
        blockedHint: 'Wake the blue anemone first.'
      }
    ],
    required: [{ deviceId: 'blue-anemone', value: true }]
  });
  h.player.x = 0;
  h.player.y = 0;
  h.controls.callWhistle = true;
  h.tick();
  assert.equal(h.puzzles.states.get('garden-crystal'), false,
    'a device outside call radius does not respond');
  assert.equal(h.events.filter(event => event.name === 'puzzle.callResponse').length, 0);

  h.controls.callWhistle = false;
  h.tick();
  h.player.x = 280;
  h.controls.callWhistle = true;
  for (let frame = 0; frame < 40; frame += 1) {
    h.tick();
    h.controls.callWhistle = false;
    h.tick();
  }
  assert.equal(h.puzzles.states.get('garden-crystal'), false,
    'the crystal remains dormant while its prerequisite is unsolved');
  assert.ok(h.events.some(event => event.name === 'puzzle.hint' &&
    event.payload.message === 'Wake the blue anemone first.'));
});

test('whistle cooldowns are independent for the two co-op players', () => {
  const h = harness({
    id: 'whistle-coop-test',
    devices: [
      { id: 'crystal-one', type: 'activate', x: 20, y: 12, resonant: true, listensTo: ['whistle'], callRadius: 100 },
      { id: 'crystal-two', type: 'activate', x: 420, y: 12, resonant: true, listensTo: ['whistle'], callRadius: 100 }
    ],
    required: [
      { deviceId: 'crystal-one', value: true },
      { deviceId: 'crystal-two', value: true }
    ]
  });
  const secondControls = { callWhistle: true, isDown(action) { return this[action] === true; } };
  const secondPlayer = { x: 400, y: 0, width: 30, height: 24 };
  const actors = [
    h.actor,
    { index: 1, player: secondPlayer, input: secondControls }
  ];
  h.controls.callWhistle = true;
  h.puzzles.update(1 / 60, actors);

  const calls = h.events.filter(event => event.name === 'player.call');
  assert.deepEqual(calls.map(event => event.payload.playerIndex), [0, 1]);
  assert.equal(h.puzzles.states.get('crystal-one'), true);
  assert.equal(h.puzzles.states.get('crystal-two'), true);
  assert.equal(h.puzzles.isComplete(), true);
});

test('whistle temporarily attracts the nearest authored glowfish school to its caller', () => {
  const h = harness({
    id: 'whistle-school-test',
    devices: [],
    schools: [{
      id: 'school', x: 320, y: 100, speed: 90, followSpeed: 150,
      listensTo: ['whistle'], callRadius: 360, callDurationMs: 1200,
      route: [{ x: 700, y: 100 }]
    }]
  });
  h.player.x = 100;
  h.player.y = 88;
  const school = h.puzzles.schools[0];
  const startX = school.x;

  h.controls.callWhistle = true;
  h.tick();
  h.controls.callWhistle = false;
  assert.ok(school.callFollowMs > 0);
  assert.equal(school.callOwnerIndex, 0);
  assert.ok(h.events.some(event => event.name === 'puzzle.schoolCalled' &&
    event.payload.schoolId === 'school' && event.payload.playerIndex === 0));
  assert.ok(h.events.some(event => event.name === 'puzzle.callResponse' &&
    event.payload.schoolId === 'school' && event.payload.source === 'school'));

  for (let frame = 0; frame < 12; frame += 1) h.tick();
  assert.ok(school.x < startX, 'the school turns away from its route and swims toward the caller');

  for (let frame = 0; frame < 80; frame += 1) h.tick();
  assert.equal(school.callFollowMs, 0, 'the call attraction expires without persistent save state');
  assert.equal(school.callOwnerIndex, null);
  const resumedX = school.x;
  for (let frame = 0; frame < 12; frame += 1) h.tick();
  assert.ok(school.x > resumedX, 'the school resumes its authored route after the call expires');
});


test('ecosystem fields steer tagged schools without replacing route steering or speed limits', () => {
  const config = {
    id: 'school-field-steering-test',
    devices: [],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 60,
      route: [{ x: 0, y: 100 }], responseTags: ['attractible']
    }],
    ecosystemFields: [{
      id: 'reef-lure', type: 'attract', center: [250, 100], radius: 300,
      strength: 900, targets: ['attractible']
    }]
  };
  const withField = harness(config);
  const withoutField = harness({ ...config, ecosystemFields: [] });
  withField.tick();
  withoutField.tick();
  assert.ok(withField.puzzles.schools[0].x > withoutField.puzzles.schools[0].x,
    'the field acceleration bends the school toward the field while route steering remains active');
  assert.ok(withField.puzzles.schools[0].x < 100, 'the field does not replace the authored route target');
  assert.ok(withField.puzzles.schools[0].x > 99, 'movement remains bounded by the existing per-step speed cap');
});

test('ecosystem fields respect source activation, response tags, immunity and solid occlusion', () => {
  const base = {
    id: 'school-field-gates-test',
    devices: [{ id: 'reef-switch', type: 'activate', x: 900, y: 900 }],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 60,
      route: [{ x: 0, y: 100 }], responseTags: ['attractible']
    }],
    ecosystemFields: [{
      id: 'gated-reef-lure', type: 'attract', center: [250, 100], radius: 300,
      strength: 900, targets: ['attractible'], source_id: 'reef-switch'
    }]
  };
  const inactive = harness(base);
  const baseline = harness({ ...base, ecosystemFields: [] });
  inactive.tick(); baseline.tick();
  assert.equal(inactive.puzzles.schools[0].x, baseline.puzzles.schools[0].x,
    'an inactive source contributes no acceleration');

  const active = harness(base);
  active.puzzles.states.set('reef-switch', true);
  active.tick();
  assert.ok(active.puzzles.schools[0].x > inactive.puzzles.schools[0].x,
    'an active source enables the authored field');

  const immune = harness({
    ...base,
    schools: [{ ...base.schools[0], responseTags: ['field_immune'] }]
  });
  immune.puzzles.states.set('reef-switch', true);
  immune.tick();
  assert.equal(immune.puzzles.schools[0].x, inactive.puzzles.schools[0].x,
    'field_immune schools ignore all fields');

  const fleeConfig = {
    id: 'school-field-occlusion-test',
    devices: [{ id: 'reef-lamp', type: 'activate', x: 900, y: 900 }],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 60,
      route: [{ x: 0, y: 100 }], responseTags: ['flee_light']
    }],
    ecosystemFields: [{
      id: 'reef-light', type: 'flee_light', center: [250, 100], radius: 300,
      strength: 900, targets: ['flee_light'], source_id: 'reef-lamp',
      occlusion: 'solid_geometry'
    }]
  };
  const clearPath = harness(fleeConfig);
  const blockedPath = harness(fleeConfig);
  clearPath.puzzles.states.set('reef-lamp', true);
  blockedPath.puzzles.states.set('reef-lamp', true);
  clearPath.puzzles.update(1 / 60, [clearPath.actor]);
  blockedPath.puzzles.update(1 / 60, [blockedPath.actor], null, [], [
    { x: 160, y: 80, w: 20, h: 40 }
  ]);
  assert.ok(blockedPath.puzzles.schools[0].x > clearPath.puzzles.schools[0].x,
    'solid geometry blocks flee-light influence between the source and school');

  assert.throws(() => new PuzzleSystem().start({
    ...base, schools: [{ ...base.schools[0], responseTags: ['field_immune', 'attractible'] }]
  }), /Invalid glowfish school definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, ecosystemFields: [{ ...base.ecosystemFields[0], targets: ['unknown'] }]
  }), /response tags/);
});

test('whistle school attraction respects its authored range and configuration bounds', () => {
  const h = harness({
    id: 'whistle-school-range-test',
    devices: [],
    schools: [{
      id: 'school', x: 900, y: 100, speed: 80, listensTo: ['whistle'],
      callRadius: 160, route: [{ x: 1200, y: 100 }]
    }]
  });
  h.player.x = 0;
  h.player.y = 88;
  h.controls.callWhistle = true;
  h.tick();
  assert.equal(h.puzzles.schools[0].callFollowMs, 0);
  assert.equal(h.events.filter(event => event.name === 'puzzle.schoolCalled').length, 0);

  const invalid = [
    { ...h.puzzles.schools[0], listensTo: ['pulse'] },
    { ...h.puzzles.schools[0], callRadius: 20 },
    { ...h.puzzles.schools[0], callDurationMs: 9000 }
  ];
  for (const school of invalid) {
    assert.throws(() => new PuzzleSystem().start({ id: 'invalid-school-call', devices: [], schools: [school] }),
      /Invalid glowfish school definition/);
  }
});

test('Anemone Gardens whistle-lured glowfish school latches its optional ecosystem gate plate', () => {
  const h = harness(PUZZLE_LEVELS[2]);
  const school = h.puzzles.schools.find(item => item.id === 'glowfish-school');
  assert.ok(school);
  assert.equal(PUZZLE_LEVELS[2].gates[0].when.deviceId, 'garden-ecosystem-plate');
  assert.equal(PUZZLE_LEVELS[2].devices.find(item => item.id === 'garden-ecosystem-plate').acceptCreatures, true);

  school.x = 4000;
  school.y = 270;
  h.player.x = 3650;
  h.player.y = 408;
  h.controls.callWhistle = true;
  h.tick();
  h.controls.callWhistle = false;

  assert.ok(school.callFollowMs >= 7900, 'the authored school responds to a nearby whistle');
  assert.ok(h.events.some(event => event.name === 'puzzle.schoolCalled' &&
    event.payload.schoolId === 'glowfish-school'));

  for (let frame = 0; frame < 180; frame += 1) h.tick();

  assert.equal(h.puzzles.states.get('garden-ecosystem-plate'), true,
    'the school follows the caller onto and latches the creature-only pressure plate');
  assert.ok(h.events.some(event => event.name === 'puzzle.plateActivated' &&
    event.payload.plateId === 'garden-ecosystem-plate'));
  assert.deepEqual(PUZZLE_LEVELS[2].gates[0].when, {
    deviceId: 'garden-ecosystem-plate', value: true
  });
  assert.equal(h.puzzles.isComplete(), false, 'the ecosystem gate is optional, not a campaign requirement');
});

test('Orca Voice harmony gate opens for two distinct players calling different notes inside its window', () => {
  const h = harness({ id: 'harmony-gate-test',
    devices: [{ id: 'fallback', type: 'activate', x: 80, y: 12 }, { id: 'cache', type: 'activate', x: 360, y: 12, external: true }],
    harmonyGates: [{ id: 'duet', calls: ['whistle', 'pulse'], windowMs: 700, soloFallbackDeviceId: 'fallback', outputDeviceId: 'cache' }]
  });
  const partner = { index: 1, player: { x: 220, y: 0, width: 30, height: 24 },
    input: { callPulse: true, isDown(action) { return this[action] === true; } } };
  h.controls.callWhistle = true; h.puzzles.update(1 / 60, [h.actor, partner]);
  assert.equal(h.puzzles.states.get('cache'), true);
  assert.ok(h.events.some(event => event.name === 'puzzle.harmonyGateOpened' && event.payload.mode === 'harmony'));
  assert.ok(h.puzzles.callWaves.some(wave => wave.call === 'harmony-response'));
});

test('harmony gate rejects same-player calls and calls outside its time window', () => {
  const make = () => harness({ id: 'harmony-window-test',
    devices: [{ id: 'cache', type: 'activate', x: 200, y: 12, external: true }],
    harmonyGates: [{ id: 'duet', calls: ['whistle', 'pulse'], windowMs: 300, outputDeviceId: 'cache' }]
  });
  const h = make();
  h.controls.callWhistle = true; h.puzzles.update(1 / 60, [h.actor]);
  h.controls.callWhistle = false; h.controls.callPulse = true; h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('cache'), false);
  const expired = make();
  const partner = { index: 1, player: { x: 240, y: 0, width: 30, height: 24 }, input: { callPulse: false, isDown(action) { return this[action] === true; } } };
  expired.controls.callWhistle = true; expired.puzzles.update(1 / 60, [expired.actor, partner]);
  expired.controls.callWhistle = false;
  for (let i = 0; i < 24; i += 1) expired.puzzles.update(1 / 60, [expired.actor, partner]);
  partner.input.callPulse = true; expired.puzzles.update(1 / 60, [expired.actor, partner]);
  assert.equal(expired.puzzles.states.get('cache'), false);
});

test('harmony gate uses its authored solo fallback when only one player is active', () => {
  const h = harness({ id: 'harmony-solo-test',
    devices: [{ id: 'fallback', type: 'activate', x: 80, y: 12 }, { id: 'cache', type: 'activate', x: 360, y: 12, external: true }],
    harmonyGates: [{ id: 'duet', calls: ['whistle', 'pulse'], windowMs: 700, soloFallbackDeviceId: 'fallback', outputDeviceId: 'cache' }]
  });
  h.puzzles.states.set('fallback', true); h.puzzles.update(1 / 60, [h.actor]);
  assert.equal(h.puzzles.states.get('cache'), true);
  assert.ok(h.events.some(event => event.name === 'puzzle.harmonyGateOpened' && event.payload.mode === 'solo-fallback'));
});

test('harmony gate definitions reject invalid call pairs, windows and device references', () => {
  const base = { id: 'invalid-harmony-test', devices: [{ id: 'fallback', type: 'activate', x: 80, y: 12 }, { id: 'cache', type: 'activate', x: 360, y: 12, external: true }] };
  for (const gate of [
    { id: 'duet', calls: ['whistle', 'whistle'], windowMs: 700, outputDeviceId: 'cache' },
    { id: 'duet', calls: ['whistle', 'pulse'], windowMs: 80, outputDeviceId: 'cache' },
    { id: 'duet', calls: ['whistle', 'pulse'], windowMs: 700, outputDeviceId: 'missing' }
  ]) assert.throws(() => new PuzzleSystem().start({ ...base, harmonyGates: [gate] }), /Invalid Orca Voice harmony gate definition/);
});

test('malformed whistle listener definitions are rejected with their device ID', () => {
  for (const device of [
    { id: 'bad-call-name', type: 'activate', x: 20, y: 12, listensTo: ['ultrasonic'] },
    { id: 'bad-call-range', type: 'activate', x: 20, y: 12, listensTo: ['whistle'], callRadius: 20 },
    { id: 'bad-call-cooldown', type: 'activate', x: 20, y: 12, listensTo: ['whistle'], cooldownMs: 50 },
    { id: 'bad-call-kind', type: 'move', x: 20, y: 12, listensTo: ['whistle'] },
    { id: 'orphan-call-range', type: 'activate', x: 20, y: 12, callRadius: 300 }
  ]) {
    const puzzles = new PuzzleSystem();
    assert.throws(() => puzzles.start({ id: 'invalid-whistle-test', devices: [device] }),
      new RegExp(`Invalid call listener definition: ${device.id}`));
  }
});


test('resonant device cooldown prevents repeat responses after the player call cooldown expires', () => {
  const h = harness({
    id: 'whistle-device-cooldown-test',
    devices: [{
      id: 'garden-crystal', type: 'toggle', x: 20, y: 12, resonant: true,
      listensTo: ['whistle'], callRadius: 100, cooldownMs: 900
    }]
  });
  const call = () => {
    h.controls.callWhistle = true;
    h.tick();
    h.controls.callWhistle = false;
    h.tick();
  };
  const advance = frames => {
    for (let frame = 0; frame < frames; frame += 1) h.tick();
  };

  call();
  assert.equal(h.puzzles.states.get('garden-crystal'), true);
  assert.equal(h.events.filter(event => event.name === 'puzzle.callResponse').length, 1);

  advance(36); // 600 ms: the player can call again, but the crystal is still cooling down.
  call();
  assert.equal(h.puzzles.states.get('garden-crystal'), true);
  assert.equal(h.events.filter(event => event.name === 'puzzle.callResponse').length, 1,
    'the crystal ignores a repeat call during its authored 900ms response cooldown');

  advance(24); // Another 400 ms takes the crystal past its 900ms cooldown.
  call();
  assert.equal(h.puzzles.states.get('garden-crystal'), false,
    'a toggle listener can respond again once its device cooldown expires');
  assert.equal(h.events.filter(event => event.name === 'puzzle.callResponse').length, 2);
});

test('puzzle restore clears transient whistle edges, cooldowns and call waves', () => {
  const config = {
    id: 'whistle-restore-test',
    devices: [{
      id: 'garden-crystal', type: 'activate', x: 20, y: 12, resonant: true,
      listensTo: ['whistle'], callRadius: 100
    }]
  };
  const h = harness(config);
  h.controls.callWhistle = true;
  h.controls.callPulse = true;
  h.controls.callContact = true;
  h.tick();
  assert.equal(h.puzzles.callWaves.length, 1);
  assert.equal(h.puzzles.callPulseHeld.size, 1);
  assert.equal(h.puzzles.callContactHeld.size, 1);
  assert.equal(h.puzzles.callCooldowns.has(0), true);
  const saved = h.puzzles.serialize();

  h.puzzles.restore(saved);
  assert.equal(h.puzzles.callWaves.length, 0);
  assert.equal(h.puzzles.callCooldowns.size, 0);
  assert.equal(h.puzzles.callResponseCooldowns.size, 0);
  assert.equal(h.puzzles.callWhistleHeld.size, 0);
  assert.equal(h.puzzles.callPulseHeld.size, 0);
  assert.equal(h.puzzles.callContactHeld.size, 0);
});


test('contact call rallies nearby companions and sends a co-op partner response', () => {
  const h = harness({
    id: 'contact-call-rally',
    devices: [],
    companions: [{
      id: 'pod-companion', x: 90, y: 12, speed: 80, followDistance: 60,
      bounds: { minX: 0, maxX: 800, minY: 0, maxY: 400 },
      tasks: []
    }]
  });
  const partnerControls = { callContact: false, isDown(action) { return this[action] === true; } };
  const partner = { index: 1, player: { x: 260, y: 0, vx: 0, vy: 0, width: 30, height: 24 }, input: partnerControls };
  h.controls.callContact = true;
  h.puzzles.update(1 / 60, [h.actor, partner]);

  const companion = h.puzzles.companions[0];
  assert.equal(companion.mode, 'follow');
  assert.equal(companion.ownerIndex, 0);
  assert.equal(companion.taskIndex, 0);
  assert.ok(h.events.some(event => event.name === 'puzzle.companionCommand' &&
    event.payload.companionId === 'pod-companion' && event.payload.source === 'contact'));
  assert.ok(h.events.some(event => event.name === 'player.call' && event.payload.call === 'contact'));
  assert.ok(h.events.some(event => event.name === 'player.callHeard' &&
    event.payload.fromPlayerIndex === 0 && event.payload.playerIndex === 1));
  assert.ok(h.puzzles.callWaves.some(wave => wave.call === 'contact-response' && wave.playerIndex === 1));

  h.puzzles.update(1 / 60, [h.actor, partner]);
  assert.equal(h.events.filter(event => event.name === 'player.call' && event.payload.call === 'contact').length, 1,
    'holding contact call does not repeat');
});

test('low-pulse calls activate only matching listeners with a distinct visible wave', () => {
  const h = harness({
    id: 'low-pulse-listener-test',
    devices: [{
      id: 'heavy-relay', type: 'activate', x: 120, y: 12, resonant: true,
      listensTo: ['pulse'], callRadius: 180, cooldownMs: 900
    }]
  });
  h.player.x = 90;
  h.player.y = 0;
  h.controls.callPulse = true;
  h.tick();

  assert.equal(h.puzzles.states.get('heavy-relay'), true);
  assert.equal(h.puzzles.callWaves.length, 1);
  assert.equal(h.puzzles.callWaves[0].call, 'pulse');
  assert.ok(h.events.some(event => event.name === 'player.call' &&
    event.payload.call === 'pulse' && event.payload.playerIndex === 0));
  assert.ok(h.events.some(event => event.name === 'puzzle.callResponse' &&
    event.payload.deviceId === 'heavy-relay' && event.payload.call === 'pulse'));

  for (let frame = 0; frame < 5; frame += 1) h.tick();
  assert.equal(h.events.filter(event => event.name === 'player.call').length, 1,
    'holding low pulse does not repeat the call');
});


test('Anemone Gardens shell plate gates its authored optional glowfish attractor', () => {
  const config = PUZZLE_LEVELS[2];
  const influenced = harness(config);
  const baseline = harness({ ...config, ecosystemFields: [] });
  for (const h of [influenced, baseline]) {
    const school = h.puzzles.schools.find(item => item.id === 'glowfish-school');
    school.x = 3300; school.y = 390;
    h.puzzles.states.set('blue-anemone', true);
    h.puzzles.states.set('crosscurrent-anemone', true);
  }
  influenced.puzzles.update(1 / 60, [influenced.actor]);
  baseline.puzzles.update(1 / 60, [baseline.actor]);
  assert.equal(influenced.puzzles.schools[0].x, baseline.puzzles.schools[0].x,
    'the source-gated field is inert before the shell plate is active');
  assert.equal(influenced.puzzles.schools[0].y, baseline.puzzles.schools[0].y);

  influenced.puzzles.states.set('shell-plate', true);
  baseline.puzzles.states.set('shell-plate', true);
  influenced.puzzles.update(1 / 60, [influenced.actor]);
  baseline.puzzles.update(1 / 60, [baseline.actor]);
  assert.ok(influenced.puzzles.schools[0].x > baseline.puzzles.schools[0].x);
  assert.ok(influenced.puzzles.schools[0].y > baseline.puzzles.schools[0].y);
  assert.equal(influenced.puzzles.isComplete(), false,
    'the optional field does not satisfy mandatory campaign objectives');
});


test('authored school members scatter through the live runtime and restore their lifecycle snapshot', () => {
  const config = {
    id: 'school-scatter-runtime-test', devices: [],
    schools: [{
      id: 'school', x: 200, y: 200, speed: 40,
      bounds: { minX: 0, maxX: 500, minY: 0, maxY: 500 },
      members: [
        { id: 'member-a', x: 100, y: 100 },
        { id: 'member-b', x: 120, y: 100 },
      ],
      scatterSafePoints: [
        { id: 'safe-a', x: 400, y: 400 },
        { id: 'safe-b', x: 400, y: 100 },
      ],
      scatterSeconds: 1.5, reformSeconds: 0.5, memberSpeed: 100,
    }]
  };
  const runtimeEvents = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => runtimeEvents.push({ name, payload }) });
  puzzles.start(config);
  const school = puzzles.schools[0];
  const before = school.members.map(member => ({ ...member }));
  assert.equal(puzzles.scatterSchool('school', { x: 110, y: 100 }), true);
  assert.equal(school.scatterState, 'scattered');
  for (let frame = 0; frame < 10; frame += 1) puzzles.update(0.1, []);
  assert.ok(school.members.some((member, index) =>
    Math.hypot(member.x - before[index].x, member.y - before[index].y) > 20));
  assert.equal(school.scatterState, 'scattered');

  const snapshot = puzzles.serialize();
  assert.equal(puzzles.validateSnapshot(snapshot), true);
  const restored = new PuzzleSystem();
  restored.start(config);
  restored.restore(snapshot);
  assert.deepEqual(restored.schools[0].members, school.members);
  assert.equal(restored.schools[0].scatterState, 'scattered');
  assert.equal(restored.schools[0].scatterDestinations.size, 2);

  const resumedSchool = restored.schools[0];
  assert.equal(restored.scatterSchool('school', { x: 410, y: 410 }), true);
  assert.equal(resumedSchool.scatterRemaining, 1.5,
    'a renewed threat interrupts recovery and restarts the scatter hold');
  for (let frame = 0; frame < 20; frame += 1) restored.update(0.1, []);
  assert.equal(resumedSchool.scatterState, 'schooling');
  assert.ok(restoredEvents.some(event => event.name === 'puzzle.schoolReformed'));
  assert.ok(runtimeEvents.some(event => event.name === 'puzzle.schoolScattered'));
});

test('school member scatter configuration and saved roster reject invalid identities and positions', () => {
  const base = {
    id: 'school-scatter-validation-test', devices: [],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 40,
      bounds: { minX: 0, maxX: 200, minY: 0, maxY: 200 },
      members: [{ id: 'member-a', x: 90, y: 90 }],
      scatterSafePoints: [{ id: 'safe-a', x: 180, y: 180 }],
    }]
  };
  assert.throws(() => new PuzzleSystem().start({
    ...base, schools: [{ ...base.schools[0], scatterSafePoints: [] }]
  }), /Invalid glowfish school definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, schools: [{ ...base.schools[0], members: [{ id: 'member-a', x: 250, y: 90 }] }]
  }), /Invalid glowfish school definition/);

  const puzzles = new PuzzleSystem();
  puzzles.start(base);
  const snapshot = puzzles.serialize();
  snapshot.schools[0].members[0].x = 250;
  assert.throws(() => puzzles.validateSnapshot(snapshot),
    /Saved glowfish school states do not match the active level/);
});


test('scattered school members can occupy a creature-only pressure plate independently of the school centroid', () => {
  const config = {
    id: 'school-member-plate-test',
    devices: [{
      id: 'member-plate', type: 'plate', x: 300, y: 300, w: 80, h: 80,
      acceptCreatures: true, acceptPlayer: false, holdMs: 0, latch: true,
    }],
    schools: [{
      id: 'school', x: 80, y: 80, speed: 40,
      bounds: { minX: 0, maxX: 500, minY: 0, maxY: 500 },
      members: [{ id: 'member-a', x: 300, y: 300 }],
      scatterSafePoints: [{ id: 'safe-a', x: 400, y: 400 }],
    }],
  };
  const puzzles = new PuzzleSystem();
  puzzles.start(config);
  puzzles.update(1 / 60, []);
  assert.equal(puzzles.states.get('member-plate'), true);
});


test('authorized scatter capture outcomes bridge only to their explicitly assigned school', () => {
  const config = {
    id: 'school-hunt-bridge-test', devices: [],
    schools: [{
      id: 'school', x: 200, y: 200, speed: 40,
      bounds: { minX: 0, maxX: 500, minY: 0, maxY: 500 },
      members: [{ id: 'member-a', x: 100, y: 100 }],
      scatterSafePoints: [{ id: 'safe-a', x: 400, y: 400 }],
    }]
  };
  const events = [];
  const puzzles = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzles.start(config);
  const relationship = {
    id: 'reef-hunt', predator_species: 'reef-shark', prey_species: 'silver-fish',
    enabled: true, outcome: 'scatter', prey_recovery: 'return_to_school'
  };
  const predator = { id: 'predator-1', species_id: 'reef-shark', active: true, x: 80, y: 90 };
  const prey = {
    id: 'school-actor', species_id: 'silver-fish', group_id: 'school',
    active: true, protected: false, huntable: true
  };
  const ownership = { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id };
  const creatureRoster = [
    { id: 'predator-1', active: true, species_id: 'reef-shark' },
    { id: 'school-actor', active: true, species_id: 'silver-fish' },
  ];
  const args = { schoolId: 'school', eventId: 'capture-1', relationship, predator, prey, ownership,
    huntState: 'capture', creatureRoster };

  const result = puzzles.applyHuntOutcomeToSchool(args);
  assert.equal(result.applied, true);
  assert.equal(result.rosterTransition.applied, true);
  assert.equal(result.rosterTransition.roster.find(actor => actor.id === 'school-actor').lifecycleState, 'scattered');
  assert.equal(result.rosterTransition.roster.find(actor => actor.id === 'predator-1').huntState, 'cooldown');
  assert.equal(creatureRoster.every(actor => actor.lifecycleState == null && actor.huntState == null), true,
    'the caller roster is not mutated');
  assert.equal(puzzles.schools[0].scatterState, 'scattered');
  const rejected = new PuzzleSystem();
  rejected.start(config);
  assert.throws(() => rejected.applyHuntOutcomeToSchool({
    ...args, eventId: 'capture-invalid-roster', creatureRoster: [creatureRoster[1]]
  }), /hunt lifecycle actors must exist and be active in roster/);
  assert.equal(rejected.schools[0].scatterState, 'schooling',
    'invalid roster transitions cannot partially scatter the school');
  assert.deepEqual(rejected.serialize().processedHuntEventIds, []);
  assert.ok(events.some(event => event.name === 'puzzle.schoolHuntOutcomeApplied'));
  assert.equal(puzzles.applyHuntOutcomeToSchool(args).duplicate, true);
  const saved = puzzles.serialize();
  const restored = new PuzzleSystem();
  restored.start(config);
  assert.equal(restored.restore(saved), true);
  assert.equal(restored.applyHuntOutcomeToSchool(args).duplicate, true);

  const unrelated = { ...prey, id: 'unrelated-fish', group_id: 'other-school' };
  assert.equal(puzzles.applyHuntOutcomeToSchool({ ...args, eventId: 'capture-2', prey: unrelated }), null);
  const protectedPrey = { ...prey, protected: true };
  assert.equal(puzzles.applyHuntOutcomeToSchool({ ...args, eventId: 'capture-3', prey: protectedPrey }), null);
});


test('PuzzleSystem rejects tampered predator metadata, assignments and hunt timers on restore', () => {
  const config = {
    id: 'snapshot-hunt-validation',
    devices: [],
    predatorPrey: {
      species: [
        { species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 20, cooldown_seconds: 2 },
        { species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 0, cooldown_seconds: 0 }
      ],
      relationships: [{ id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
        prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'remain_absent' }],
      roster: [
        { id: 'hunter-1', species_id: 'reef-hunter', x: 100, y: 100, active: true },
        { id: 'minnow-1', species_id: 'silver-minnow', x: 110, y: 100, active: true }
      ],
      bounds: [0, 0, 500, 300]
    }
  };
  const h = harness(config);
  h.puzzles.update(0.1, []);
  const snapshot = h.puzzles.serialize();
  const clone = () => JSON.parse(JSON.stringify(snapshot));

  const tamperedMetadata = clone();
  tamperedMetadata.predatorPrey.roster[1].protected = true;
  assert.throws(() => h.puzzles.validateSnapshot(tamperedMetadata), /roster/);

  const invalidAssignment = clone();
  invalidAssignment.predatorPrey.assignments[0].targetId = 'hunter-1';
  assert.throws(() => h.puzzles.validateSnapshot(invalidAssignment), /assignment/);

  const invalidTimer = clone();
  invalidTimer.predatorPrey.huntStates['hunter-1'].cooldownRemaining = 61;
  assert.throws(() => h.puzzles.validateSnapshot(invalidTimer), /hunt state/);
});


test('PuzzleSystem advances consumed prey toward its authored school anchor and reactivates on arrival', () => {
  const config = {
    id: 'prey-recovery-test', devices: [],
    predatorPrey: {
      species: [
        { species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 20, cooldown_seconds: 2 },
        { species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 0, cooldown_seconds: 0 }
      ],
      relationships: [{
        id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
        prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'return_to_school'
      }],
      roster: [
        { id: 'hunter-1', species_id: 'reef-hunter', x: 20, y: 20, active: false },
        { id: 'minnow-1', species_id: 'silver-minnow', x: 180, y: 100, active: false,
          lifecycleState: 'consumed', recoveryPolicy: 'return_to_school' }
      ],
      recoveryTargets: { 'minnow-1': { x: 100, y: 100 } },
      bounds: [0, 0, 500, 300]
    }
  };
  const h = harness(config);
  h.puzzles.update(0.1, []);
  let state = h.puzzles.serialize().predatorPrey.roster.find(actor => actor.id === 'minnow-1');
  assert.equal(state.lifecycleState, 'recovering');
  assert.equal(state.active, false);
  assert.ok(state.x < 180);
  for (let index = 0; index < 12 && !state.active; index += 1) {
    h.puzzles.update(0.1, []);
    state = h.puzzles.serialize().predatorPrey.roster.find(actor => actor.id === 'minnow-1');
  }
  assert.equal(state.active, true);
  assert.equal(state.lifecycleState, 'returned');
  assert.equal(state.x, 100);
});

test('PuzzleSystem rejects return-to-school prey without an authored recovery anchor', () => {
  const config = {
    id: 'prey-recovery-anchor-required', devices: [],
    predatorPrey: {
      species: [
        { species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 20, cooldown_seconds: 2 },
        { species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
          perception_radius: 100, cruise_speed: 0, pursuit_speed: 0, escape_speed: 0,
          turn_rate: 0, capture_radius: 0, cooldown_seconds: 0 }
      ],
      relationships: [{
        id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
        prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'return_to_school'
      }],
      roster: [
        { id: 'hunter-1', species_id: 'reef-hunter', x: 20, y: 20, active: true },
        { id: 'minnow-1', species_id: 'silver-minnow', x: 100, y: 100, active: true }
      ],
      bounds: [0, 0, 500, 300]
    }
  };
  assert.throws(() => harness(config), /Invalid predator-prey recovery targets/);
});


test('Level 6 magnetic core uses shared attraction and repulsion fields', () => {
  const config = PUZZLE_LEVELS[6];
  assert.equal(config.magneticFields, undefined, 'legacy magnetic-field definitions are removed');
  const core = config.devices.find(item => item.id === 'colossus-magnetic-core');
  assert.deepEqual(core.fieldResponseTags, ['attractible', 'repellible']);
  assert.deepEqual(config.ecosystemFields.map(field => field.type), ['attract', 'repel']);

  const attracted = new PuzzleSystem();
  attracted.start(config);
  attracted.states.set('colossus-attractor', 1);
  const startX = attracted.objectPositions.get('colossus-magnetic-core').x;
  attracted.update(0.05, []);
  assert.ok(attracted.objectPositions.get('colossus-magnetic-core').x < startX,
    'the west coil pulls the core toward the western cradle');

  const repelled = new PuzzleSystem();
  repelled.start(config);
  repelled.states.set('colossus-core-cradle-west', true);
  repelled.states.set('colossus-repeller', 2);
  const cradleX = repelled.objectPositions.get('colossus-magnetic-core').x;
  repelled.update(0.05, []);
  assert.ok(repelled.objectPositions.get('colossus-magnetic-core').x > cradleX,
    'after the west latch, the east coil pushes the core toward the eastern cradle');
});
