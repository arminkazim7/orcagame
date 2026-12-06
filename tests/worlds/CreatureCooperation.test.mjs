import test from 'node:test';
import assert from 'node:assert/strict';
import { PuzzleSystem } from '../../src/worlds/PuzzleSystem.js';
import { PUZZLE_LEVELS } from '../../src/worlds/puzzle-data.js';

function makeHarness(config) {
  const events = [];
  const puzzle = new PuzzleSystem({ emit: (name, payload) => events.push({ name, payload }) });
  puzzle.start(config);
  const input = { interact: false, isDown(action) { return this[action] === true; } };
  const player = { x: 80, y: 88, width: 30, height: 24, vx: 0, vy: 0, facing: 1 };
  const actor = { index: 0, player, input };
  return { puzzle, events, input, player, actor, tick(dt = 0) { puzzle.update(dt, [actor]); } };
}

const fixture = {
  id: 'companion-fixture',
  devices: [
    { id: 'key', type: 'activate', x: 400, y: 100, label: 'Key', initial: true },
    { id: 'helper-switch', type: 'activate', x: 200, y: 100, label: 'Helper switch', requiresDevices: [{ deviceId: 'key', value: true }] }
  ],
  required: [{ deviceId: 'helper-switch', value: true }],
  companions: [{ id: 'sprite', x: 100, y: 100, speed: 100, commandRadius: 120, recoverDistance: 900, followDistance: 20, bounds: { minX: 50, maxX: 500, minY: 50, maxY: 200 }, recovery: { x: 100, y: 100 }, tasks: [{ deviceId: 'helper-switch', range: 44 }] }]
};

test('companion commands cycle follow, wait and assist without also using a device', () => {
  const h = makeHarness(fixture);
  h.input.interact = true; h.tick();
  assert.equal(h.puzzle.companions[0].mode, 'wait');
  assert.equal(h.puzzle.states.get('helper-switch'), false);
  h.input.interact = false; h.tick();
  h.input.interact = true; h.tick();
  assert.equal(h.puzzle.companions[0].mode, 'assist');
  assert.equal(h.events.filter(event => event.name === 'puzzle.companionCommand').length, 2);
});

test('follow moves toward the player and wait holds the authored command position', () => {
  const h = makeHarness(fixture);
  h.puzzle.companions[0].x = 50;
  h.tick(0.1);
  assert.ok(h.puzzle.companions[0].x > 50);
  h.puzzle.companions[0].mode = 'wait';
  h.puzzle.companions[0].waitX = 120;
  h.puzzle.companions[0].waitY = 100;
  h.puzzle.companions[0].x = 120;
  h.tick(0.1);
  assert.equal(h.puzzle.companions[0].x, 120);
});

test('assist activates only its authored task after prerequisites are met', () => {
  const h = makeHarness(fixture);
  const companion = h.puzzle.companions[0];
  companion.mode = 'assist'; companion.x = 160; companion.y = 100;
  h.tick(0);
  assert.equal(h.puzzle.states.get('helper-switch'), true);
  assert.equal(h.puzzle.completed, true);
  assert.ok(h.events.some(event => event.name === 'puzzle.deviceChanged' && event.payload.source === 'companion'));
});

test('assist remains pending when a device prerequisite is not met', () => {
  const blocked = { ...fixture, id: 'blocked-companion', devices: fixture.devices.map(device => device.id === 'key' ? { ...device, initial: false } : device), required: [] };
  const h = makeHarness(blocked);
  h.puzzle.companions[0].mode = 'assist'; h.puzzle.companions[0].x = 160;
  h.tick(0);
  assert.equal(h.puzzle.states.get('helper-switch'), false);
  assert.equal(h.puzzle.companions[0].mode, 'assist');
});

test('companion position, mode and task progress survive save and restore', () => {
  const h = makeHarness(fixture);
  Object.assign(h.puzzle.companions[0], { x: 150, y: 110, mode: 'wait', waitX: 150, waitY: 110, taskIndex: 0, ownerIndex: 1 });
  const snapshot = h.puzzle.serialize();
  const restored = new PuzzleSystem(); restored.start(fixture);
  assert.equal(restored.restore(snapshot), true);
  assert.deepEqual({ x: restored.companions[0].x, y: restored.companions[0].y, mode: restored.companions[0].mode, ownerIndex: restored.companions[0].ownerIndex }, { x: 150, y: 110, mode: 'wait', ownerIndex: 1 });
  const legacy = { ...snapshot }; delete legacy.companions;
  assert.equal(restored.restore(legacy), true);
  assert.equal(restored.companions[0].mode, 'follow');
  assert.deepEqual({ x: restored.companions[0].x, y: restored.companions[0].y }, { x: 100, y: 100 });
});

test('invalid companion task targets are rejected and campaign companions are authored', () => {
  const invalid = { ...fixture, id: 'invalid-companion', companions: [{ ...fixture.companions[0], tasks: [{ deviceId: 'missing-switch' }] }] };
  assert.throws(() => new PuzzleSystem().start(invalid), /Invalid companion definition/);
  for (const level of [10, 11, 12]) {
    assert.equal(PUZZLE_LEVELS[level].companions.length, 1);
    assert.ok(PUZZLE_LEVELS[level].companions[0].tasks.length > 0);
  }
});

test('companion recovers to its safe spawn after excessive separation', () => {
  const h = makeHarness(fixture);
  h.player.x = -1000;
  h.puzzle.companions[0].x = 490;
  h.tick(0);
  assert.equal(h.puzzle.companions[0].x, 100);
  assert.ok(h.events.some(event => event.name === 'puzzle.companionRecovered'));
});

test('co-op commands assign companion ownership to the commanding player', () => {
  const h = makeHarness(fixture);
  const secondInput = { interact: true, isDown(action) { return this[action] === true; } };
  const secondPlayer = { x: 80, y: 88, width: 30, height: 24, vx: 0, vy: 0, facing: 1 };
  h.player.x = -500;
  h.puzzle.companions[0].mode = 'assist';
  h.tick(0);
  h.puzzle.update(0, [{ index: 0, player: h.player, input: h.input }, { index: 1, player: secondPlayer, input: secondInput }]);
  assert.equal(h.puzzle.companions[0].ownerIndex, 1);
  secondInput.interact = false;
  secondPlayer.x = 300;
  h.puzzle.update(0.1, [{ index: 0, player: h.player, input: h.input }, { index: 1, player: secondPlayer, input: secondInput }]);
  assert.ok(h.puzzle.companions[0].x > 100, 'companion follows the player who issued the command');
});

test('all three Kelp Forest companion task graphs initialize and assist their authored mechanisms', () => {
  const taskIds = new Map([[10, 'heart-root-gate'], [11, 'central-bloom'], [12, 'root-current-switch']]);
  for (const levelNumber of [10, 11, 12]) {
    const config = PUZZLE_LEVELS[levelNumber];
    const puzzle = new PuzzleSystem();
    puzzle.start(config);
    const companion = puzzle.companions[0];
    const target = config.devices.find(device => device.id === taskIds.get(levelNumber));
    assert.ok(target, `level ${levelNumber} has its authored companion target`);
    if (levelNumber === 10) {
      puzzle.states.set('kelp-fan', 1);
      puzzle.sequenceProgress = 2;
    } else if (levelNumber === 11) {
      puzzle.states.set('violet-spore-bell', true);
      puzzle.states.set('crosswind-fan', 1);
      puzzle.states.set('mooncap-frond', true);
      puzzle.sequenceProgress = 3;
    }
    companion.x = target.x - 20;
    companion.y = target.y;
    companion.mode = 'assist';
    const player = { x: target.x - 70, y: target.y - 12, width: 30, height: 24, vx: 0, vy: 0 };
    puzzle.update(0, [{ index: 0, player, input: { isDown: () => false } }]);
    assert.equal(puzzle.states.get(target.id), true, `level ${levelNumber} companion assists its authored target`);
  }
});


test('follow navigation detours around authored companion obstacles', () => {
  const obstacle = { x: 145, y: 75, w: 40, h: 50 };
  const config = {
    ...fixture,
    id: 'obstacle-aware-companion',
    companions: [{ ...fixture.companions[0], obstacles: [obstacle] }]
  };
  const h = makeHarness(config);
  h.player.x = 235; h.player.y = 88;
  const companion = h.puzzle.companions[0];
  companion.x = 100; companion.y = 100;

  let movedAround = false;
  for (let frame = 0; frame < 100; frame += 1) {
    h.tick(0.05);
    const insideObstacle = companion.x > obstacle.x - 14 && companion.x < obstacle.x + obstacle.w + 14 &&
      companion.y > obstacle.y - 14 && companion.y < obstacle.y + obstacle.h + 14;
    assert.equal(insideObstacle, false, 'companion must not enter the obstacle safety margin');
    if (companion.y < obstacle.y - 14) movedAround = true;
  }
  assert.equal(movedAround, true, 'companion should choose a route around the obstacle');
  assert.ok(Math.hypot(companion.x - 230, companion.y - 82) < 12, 'companion should rejoin its follow target after the detour');
});

test('companion obstacle definitions are validated', () => {
  const invalid = {
    ...fixture,
    id: 'invalid-companion-obstacles',
    companions: [{ ...fixture.companions[0], obstacles: [{ x: 120, y: 80, w: -10, h: 40 }] }]
  };
  assert.throws(() => new PuzzleSystem().start(invalid), /Invalid companion definition/);
});


test('assist companions reach authored tasks by routing around obstacles', () => {
  const config = {
    ...fixture,
    id: 'obstacle-aware-assist',
    companions: [{ ...fixture.companions[0], obstacles: [{ x: 135, y: 75, w: 40, h: 50 }] }]
  };
  const h = makeHarness(config);
  const companion = h.puzzle.companions[0];
  companion.x = 100; companion.y = 100; companion.mode = 'assist';
  for (let frame = 0; frame < 100; frame += 1) h.tick(0.05);
  assert.equal(h.puzzle.states.get('helper-switch'), true, 'companion should reach and activate its authored task');
});


test('glowfish follow an activated lure, detour around obstacles, then rejoin their route', () => {
  const config = {
    id: 'lure-school-test',
    devices: [{ id: 'lure', type: 'activate', x: 230, y: 100, label: 'Glowfish lure' }],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 100, route: [{ x: 450, y: 100 }],
      lureDeviceId: 'lure', lureRadius: 400, lureArrivalRadius: 20,
      bounds: { minX: 50, maxX: 500, minY: 40, maxY: 200 },
      recovery: { x: 100, y: 100 }, obstacles: [{ x: 160, y: 70, w: 40, h: 60 }]
    }]
  };
  const h = makeHarness(config);
  const school = h.puzzle.schools[0];
  h.puzzle.states.set('lure', true);
  for (let frame = 0; frame < 60; frame += 1) {
    h.tick(0.05);
    const insideSafetyMargin = school.x > 145 && school.x < 215 && school.y > 55 && school.y < 145;
    assert.equal(insideSafetyMargin, false, 'school stays outside the obstacle safety margin');
  }
  assert.equal(school.lureSatisfied, true, 'school reaches the lure once');
  assert.ok(h.events.some(event => event.name === 'puzzle.schoolLured'));
  const lureX = school.x;
  h.tick(0.1);
  assert.ok(school.x > lureX, 'school resumes its authored route after visiting the lure');
});

test('glowfish blend authored current flow without exceeding their speed envelope', () => {
  const config = {
    id: 'current-school-test',
    schools: [{
      id: 'school', x: 100, y: 100, speed: 100, route: [{ x: 350, y: 100 }],
      currentInfluence: 0.5,
      bounds: { minX: 50, maxX: 400, minY: 40, maxY: 180 },
      recovery: { x: 100, y: 100 }
    }],
    currents: [{ x: 80, y: 50, w: 160, h: 100, vx: 100, vy: 0 }]
  };
  const h = makeHarness(config);
  h.tick(0.1);
  assert.ok(h.puzzle.schools[0].x > 110, 'active current increases downstream movement');
  assert.ok(h.puzzle.schools[0].x <= 113.6, 'combined steering remains inside the 1.35x speed cap');
});

test('glowfish recover to their safe basin and persist lure progress', () => {
  const config = {
    id: 'school-recovery-test',
    schools: [{
      id: 'school', x: 100, y: 100, speed: 80, route: [{ x: 300, y: 100 }],
      bounds: { minX: 50, maxX: 350, minY: 40, maxY: 180 },
      recovery: { x: 100, y: 100 }
    }]
  };
  const h = makeHarness(config);
  const school = h.puzzle.schools[0];
  school.x = 400;
  h.tick(0);
  assert.deepEqual({ x: school.x, y: school.y }, { x: 100, y: 100 });
  assert.ok(h.events.some(event => event.name === 'puzzle.schoolRecovered'));
  school.x = 180; school.y = 110; school.lureSatisfied = true;
  const snapshot = h.puzzle.serialize();
  const restored = new PuzzleSystem(); restored.start(config);
  assert.equal(restored.restore(snapshot), true);
  assert.deepEqual({ x: restored.schools[0].x, y: restored.schools[0].y, lureSatisfied: restored.schools[0].lureSatisfied },
    { x: 180, y: 110, lureSatisfied: true });
  const invalid = { ...snapshot, schools: [{ id: 'school', x: 999, y: 110, lureSatisfied: true }] };
  assert.throws(() => restored.validateSnapshot(invalid), /Saved glowfish school states/);
  const legacy = { ...snapshot }; delete legacy.schools;
  assert.equal(restored.restore(legacy), true);
  assert.deepEqual({ x: restored.schools[0].x, y: restored.schools[0].y, lureSatisfied: restored.schools[0].lureSatisfied },
    { x: 100, y: 100, lureSatisfied: false });
});

test('glowfish school definitions reject invalid lure, obstacle and recovery bounds', () => {
  const base = {
    id: 'invalid-school-test',
    devices: [{ id: 'lure', type: 'activate', x: 100, y: 100 }],
    schools: [{ id: 'school', x: 100, y: 100, speed: 80, route: [{ x: 200, y: 100 }] }]
  };
  assert.throws(() => new PuzzleSystem().start({ ...base, schools: [{ ...base.schools[0], lureDeviceId: 'missing' }] }),
    /Invalid glowfish school/);
  assert.throws(() => new PuzzleSystem().start({ ...base, schools: [{ ...base.schools[0], lureDeviceId: 'lure' }] }),
    /Invalid glowfish school/);
  assert.throws(() => new PuzzleSystem().start({ ...base, schools: [{ ...base.schools[0], obstacles: [{ x: 0, y: 0, w: -1, h: 20 }] }] }),
    /Invalid glowfish school/);
  assert.throws(() => new PuzzleSystem().start({ ...base, schools: [{ ...base.schools[0], bounds: { minX: 0, maxX: 50, minY: 0, maxY: 50 } }] }),
    /Invalid glowfish school/);
});

test('Spore Gardens authors a lure, bounded glowfish route and obstacle avoidance', () => {
  const config = PUZZLE_LEVELS[11];
  const puzzle = new PuzzleSystem();
  assert.doesNotThrow(() => puzzle.start(config));
  const school = puzzle.schools.find(item => item.id === 'spore-glowfish');
  assert.equal(school.lureDeviceId, 'glowfish-lure');
  assert.ok(school.obstacles.length > 0);
  assert.ok(school.bounds && school.recovery);
});

test('authored current entity groups move selected creatures with mass, drag, bounds and exclusion zones', () => {
  const config = {
    id: 'current-entity-group-test',
    devices: [{ id: 'drift-weight', type: 'move', x: 140, y: 100, pushable: true, w: 24, h: 24,
      bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 }, stops: [{ x: 140, y: 100 }, { x: 250, y: 100 }] }],
    schools: [{ id: 'school', x: 100, y: 100, speed: 100,
      bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 }, recovery: { x: 100, y: 100 } }],
    companions: [{ id: 'sprite', x: 120, y: 100, speed: 100, followDistance: 50, recoverDistance: 900,
      bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 }, recovery: { x: 120, y: 100 }, tasks: [] }],
    entityGroups: [{ id: 'reef-life', members: [
      { type: 'school', id: 'school', mass: 2, drag: 1 },
      { type: 'companion', id: 'sprite', mass: 2, drag: 1 },
      { type: 'object', id: 'drift-weight', mass: 1, drag: 0 }
    ] }],
    currents: [{ x: 0, y: 0, w: 300, h: 200, vx: 100, vy: 0,
      entityGroupIds: ['reef-life'], entityMaxSpeed: 160,
      exclusionZones: [{ x: 110, y: 80, w: 25, h: 40 }] }]
  };
  const h = makeHarness(config);
  h.puzzle.companions[0].mode = 'wait';
  h.tick(0.1);
  assert.ok(h.puzzle.schools[0].x > 100 && h.puzzle.schools[0].x < 105, 'mass and drag damp school drift');
  assert.equal(h.puzzle.companions[0].x, 120, 'excluded creature remains in its authored refuge');
  assert.ok(h.puzzle.objectPositions.get('drift-weight').x > 140, 'explicitly grouped pushable receives the current');
});

test('current entity group definitions reject missing entities, unbounded objects and invalid tuning', () => {
  const base = {
    id: 'invalid-current-group',
    devices: [{ id: 'weight', type: 'move', x: 100, y: 100, pushable: true }],
    entityGroups: [{ id: 'group', members: [{ type: 'object', id: 'weight' }] }]
  };
  assert.throws(() => new PuzzleSystem().start(base), /Invalid current entity group definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, entityGroups: [{ id: 'group', members: [{ type: 'school', id: 'missing' }] }]
  }), /Invalid current entity group definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...base, entityGroups: [{ id: 'group', members: [{ type: 'object', id: 'weight', mass: 0 }] }]
  }), /Invalid current entity group definition/);
});

test('current group selectors and exclusion zones are validated', () => {
  const config = {
    id: 'invalid-current-selector',
    schools: [{ id: 'school', x: 100, y: 100, speed: 100, bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 } }],
    entityGroups: [{ id: 'group', members: [{ type: 'school', id: 'school' }] }],
    currents: [{ x: 0, y: 0, w: 200, h: 200, vx: 10, vy: 0, entityGroupIds: ['missing'] }]
  };
  assert.throws(() => new PuzzleSystem().start(config), /Invalid current field definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...config, currents: [{ ...config.currents[0], entityGroupIds: ['group'], exclusionZones: [{ x: 0, y: 0, w: -1, h: 20 }] }]
  }), /Invalid current field definition/);
});


test('Level 11 authors the crosswind current for its selected living entity group', () => {
  const config = PUZZLE_LEVELS[11];
  const group = config.entityGroups.find(item => item.id === 'spore-garden-living-school');
  assert.deepEqual(group.members.map(member => [member.type, member.id]), [
    ['school', 'spore-glowfish'], ['companion', 'spore-sprite']
  ]);
  assert.deepEqual(config.currents[0].entityGroupIds, ['spore-garden-living-school']);
  const puzzle = new PuzzleSystem();
  puzzle.start(config);
  assert.equal(puzzle.entityGroupById.has(group.id), true);
});


test('glowfish lure is one-shot and only attracts while the activated lure is within range', () => {
  const config = {
    id: 'one-shot-lure-test',
    devices: [{ id: 'lure', type: 'activate', x: 180, y: 100 }],
    schools: [{
      id: 'school', x: 100, y: 100, speed: 80, route: [{ x: 400, y: 100 }],
      lureDeviceId: 'lure', lureRadius: 120, lureArrivalRadius: 16,
      bounds: { minX: 40, maxX: 450, minY: 40, maxY: 180 }
    }]
  };
  const h = makeHarness(config);
  const school = h.puzzle.schools[0];
  h.puzzle.states.set('lure', true);
  for (let frame = 0; frame < 40 && !school.lureSatisfied; frame += 1) h.tick(0.05);
  assert.equal(school.lureSatisfied, true);
  const arrivalX = school.x;
  h.puzzle.states.set('lure', false);
  h.tick(0.1);
  assert.ok(school.x > arrivalX, 'after the lure is satisfied the school resumes its authored route');
  assert.equal(h.events.filter(event => event.name === 'puzzle.schoolLured').length, 1);
});

test('glowfish current steering refuses obstacle-crossing drift and clamps to authored bounds', () => {
  const config = {
    id: 'school-current-obstacle-test',
    schools: [{
      id: 'school', x: 100, y: 100, speed: 100, route: [{ x: 350, y: 100 }],
      currentInfluence: 0.75,
      bounds: { minX: 50, maxX: 400, minY: 40, maxY: 180 },
      obstacles: [{ x: 145, y: 70, w: 40, h: 60 }]
    }],
    currents: [{ x: 80, y: 50, w: 160, h: 100, vx: 300, vy: 0 }]
  };
  const h = makeHarness(config);
  const school = h.puzzle.schools[0];
  h.tick(0.1);
  assert.ok(school.x > 100 && school.x <= 110, 'route movement continues while unsafe current drift is rejected');
  assert.equal(school.x < 130, true, 'school does not jump through the obstacle safety margin');
  school.x = 399; school.y = 179;
  h.tick(0.1);
  assert.ok(school.x <= 400 && school.y <= 180, 'movement remains inside authored bounds');
});

test('current entity groups leave unselected pushables untouched and preserve legacy currents', () => {
  const config = {
    id: 'current-group-selection-test',
    devices: [
      { id: 'selected-weight', type: 'move', x: 100, y: 100, pushable: true,
        bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 } },
      { id: 'unselected-weight', type: 'move', x: 140, y: 100, pushable: true,
        bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 } }
    ],
    entityGroups: [{ id: 'selected-only', members: [{ type: 'object', id: 'selected-weight' }] }],
    currents: [{ x: 0, y: 0, w: 300, h: 200, vx: 100, vy: 0, entityGroupIds: ['selected-only'] }]
  };
  const h = makeHarness(config);
  h.tick(0.1);
  assert.ok(h.puzzle.objectPositions.get('selected-weight').x > 100);
  assert.equal(h.puzzle.objectPositions.get('unselected-weight').x, 140,
    'an authored selector must not implicitly move unrelated pushables');

  const legacy = {
    id: 'legacy-current-pushable-test',
    devices: [{ id: 'legacy-weight', type: 'move', x: 100, y: 100, pushable: true,
      bounds: { minX: 0, maxX: 300, minY: 0, maxY: 200 } }],
    currents: [{ x: 0, y: 0, w: 300, h: 200, vx: 100, vy: 0 }]
  };
  const legacyHarness = makeHarness(legacy);
  legacyHarness.tick(0.1);
  assert.ok(legacyHarness.puzzle.objectPositions.get('legacy-weight').x > 100,
    'currents without group selectors retain legacy pushable behaviour');
});

test('current entity group members recover from invalid positions before drift is applied', () => {
  const config = {
    id: 'current-group-recovery-test',
    schools: [{
      id: 'school', x: 100, y: 100, speed: 80,
      bounds: { minX: 50, maxX: 250, minY: 40, maxY: 180 },
      recovery: { x: 90, y: 90 }
    }],
    entityGroups: [{ id: 'school-group', members: [
      { type: 'school', id: 'school', recovery: { x: 90, y: 90 } }
    ] }],
    currents: [{ x: 0, y: 0, w: 300, h: 200, vx: 100, vy: 0, entityGroupIds: ['school-group'] }]
  };
  const h = makeHarness(config);
  h.puzzle.schools[0].x = 260;
  h.tick(0.1);
  assert.ok(h.puzzle.schools[0].x >= 90 && h.puzzle.schools[0].x <= 100,
    'out-of-bounds group member is restored before receiving current drift');
});

test('current entity group definitions reject duplicate group and member identities', () => {
  const config = {
    id: 'duplicate-current-group-test',
    schools: [{ id: 'school', x: 100, y: 100, speed: 80,
      bounds: { minX: 0, maxX: 200, minY: 0, maxY: 200 } }],
    entityGroups: [{ id: 'same-group', members: [
      { type: 'school', id: 'school' }, { type: 'school', id: 'school' }
    ] }]
  };
  assert.throws(() => new PuzzleSystem().start(config), /Invalid current entity group definition/);
  assert.throws(() => new PuzzleSystem().start({
    ...config,
    entityGroups: [
      { id: 'same-group', members: [{ type: 'school', id: 'school' }] },
      { id: 'same-group', members: [{ type: 'school', id: 'school' }] }
    ]
  }), /Invalid current entity group definition/);
});
