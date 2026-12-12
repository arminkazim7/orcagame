import test from 'node:test';
import assert from 'node:assert/strict';
import {
  createSpeciesRegistry, createHuntRelationships, selectPreyTarget, stepPredatorPreySteering,
  assignHuntOwnership, stepHuntState, resolveHuntOutcome, stepSchoolScatterReform,
  planSchoolScatterDestinations, stepSchoolMemberMovement, applyHuntOutcomeToRoster, stepOwnedHunt,
  stepPredatorPreyFrame, commitPredatorPreyFrame, stepPreyLifecycleRecovery, stepPreyRecoveryGrace,
} from '../../src/worlds/PredatorPrey.js';

const species = () => createSpeciesRegistry([
  {
    species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
    perception_radius: 300, cruise_speed: 70, pursuit_speed: 130, escape_speed: 0,
    turn_rate: 2.4, capture_radius: 24, cooldown_seconds: 3,
  },
  {
    species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades', 'schooling', 'refuge_seeking'],
    perception_radius: 100, cruise_speed: 55, pursuit_speed: 0, escape_speed: 105,
    turn_rate: 2.8, capture_radius: 8, cooldown_seconds: 1,
  },
  {
    species_id: 'reef-grazer', ecosystem_role: 'neutral', behavior_tags: [],
    perception_radius: 80, cruise_speed: 40, pursuit_speed: 0, escape_speed: 0,
    turn_rate: 1, capture_radius: 0, cooldown_seconds: 0,
  },
]);
const relationships = registry => createHuntRelationships([{
  id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
  prey_species: 'silver-minnow', outcome: 'scatter',
  prey_recovery: 'return_to_school', max_active_hunts: 1,
}], registry);
const actor = (id, species_id, x, y, extra = {}) => ({
  id, species_id, x, y, active: true, protected: false, ...extra,
});

test('hunt ownership is exclusive, deterministic and preserves valid existing assignments', () => {
  const candidates = [
    { predatorId: 'p1', relationshipId: 'r', targetId: 'a', distanceSquared: 25 },
    { predatorId: 'p1', relationshipId: 'r', targetId: 'b', distanceSquared: 100 },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'a', distanceSquared: 1 },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'b', distanceSquared: 36 },
  ];
  assert.deepEqual(assignHuntOwnership({ candidates }), [
    { predatorId: 'p1', relationshipId: 'r', targetId: 'b' },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'a' },
  ]);
  assert.deepEqual(assignHuntOwnership({
    candidates,
    existingAssignments: [{ predatorId: 'p1', relationshipId: 'r', targetId: 'a' }],
  }), [
    { predatorId: 'p1', relationshipId: 'r', targetId: 'a' },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'b' },
  ]);
  const constrained = [
    { predatorId: 'p1', relationshipId: 'r', targetId: 'a', distanceSquared: 1 },
    { predatorId: 'p1', relationshipId: 'r', targetId: 'b', distanceSquared: 2 },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'a', distanceSquared: 1 },
  ];
  assert.deepEqual(assignHuntOwnership({ candidates: constrained }), [
    { predatorId: 'p1', relationshipId: 'r', targetId: 'b' },
    { predatorId: 'p2', relationshipId: 'r', targetId: 'a' },
  ]);
  assert.throws(() => assignHuntOwnership({
    candidates: [{ predatorId: 'p', relationshipId: 'r', targetId: 'a', distanceSquared: -1 }],
  }), /finite non-negative distanceSquared/);
});

test('species records reject duplicate IDs, unknown tags and unbounded capture radii', () => {
  const valid = {
    species_id: 'minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
    perception_radius: 100, cruise_speed: 40, pursuit_speed: 0, escape_speed: 80,
    turn_rate: 2, capture_radius: 8, cooldown_seconds: 1,
  };
  assert.throws(() => createSpeciesRegistry([valid, valid]), /duplicate species_id/);
  assert.throws(() => createSpeciesRegistry([{ ...valid, behavior_tags: ['hunts-anything'] }]), /known behavior tags/);
  assert.throws(() => createSpeciesRegistry([{ ...valid, capture_radius: 129 }]), /configured maximum/);
  assert.throws(() => createSpeciesRegistry([{ ...valid, pursuit_speed: Infinity }]), /finite and non-negative/);
});

test('relationships require explicit directed permission between compatible species', () => {
  const registry = species();
  assert.throws(() => createHuntRelationships([{
    id: 'unknown', predator_species: 'missing', prey_species: 'silver-minnow',
    outcome: 'scatter', prey_recovery: 'return_to_school',
  }], registry), /unknown species/);
  assert.throws(() => createHuntRelationships([{
    id: 'self', predator_species: 'reef-hunter', prey_species: 'reef-hunter',
    outcome: 'scatter', prey_recovery: 'return_to_school',
  }], registry), /self-predation/);
  assert.throws(() => createHuntRelationships([{
    id: 'bad-outcome', predator_species: 'reef-hunter', prey_species: 'silver-minnow',
    outcome: 'eat', prey_recovery: 'return_to_school',
  }], registry), /valid outcome/);
  assert.throws(() => createHuntRelationships([
    { id: 'same', predator_species: 'reef-hunter', prey_species: 'silver-minnow', outcome: 'scatter', prey_recovery: 'return_to_school' },
    { id: 'same', predator_species: 'reef-hunter', prey_species: 'silver-minnow', outcome: 'scatter', prey_recovery: 'return_to_school' },
  ], registry), /duplicate relationship id/);
  assert.equal(relationships(registry)[0].enabled, true);
});

test('selection requires an explicit relationship and chooses nearest prey deterministically', () => {
  const registry = species();
  const links = relationships(registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const near = actor('minnow-z', 'silver-minnow', 160, 100);
  const tied = actor('minnow-a', 'silver-minnow', 100, 160);
  const distant = actor('minnow-far', 'silver-minnow', 350, 100);
  const result = selectPreyTarget({
    predator: hunter, creatures: [near, distant, tied],
    speciesRegistry: registry, relationships: links,
  });
  assert.deepEqual(result, {
    relationshipId: 'reef-hunter-minnow', targetId: 'minnow-a', distanceSquared: 3600,
  });
  assert.equal(selectPreyTarget({
    predator: hunter, creatures: [near], speciesRegistry: registry, relationships: [],
  }), null);
  assert.equal(selectPreyTarget({
    predator: hunter, creatures: [actor('grazer', 'reef-grazer', 120, 100)],
    speciesRegistry: registry, relationships: links,
  }), null);
});

test('selection excludes protected, inactive, claimed, out-of-range and occluded prey', () => {
  const registry = species();
  const links = relationships(registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const protectedPrey = actor('protected', 'silver-minnow', 120, 100, { protected: true });
  const inactive = actor('inactive', 'silver-minnow', 130, 100, { active: false });
  const unhuntable = actor('unhuntable', 'silver-minnow', 140, 100, { huntable: false });
  const blocked = actor('blocked', 'silver-minnow', 180, 100);
  const far = actor('far', 'silver-minnow', 450, 100);
  const candidate = [protectedPrey, inactive, unhuntable, blocked, far];
  assert.equal(selectPreyTarget({
    predator: hunter, creatures: candidate, speciesRegistry: registry, relationships: links,
    occluders: [[145, 80, 10, 40]],
  }), null);
  assert.equal(selectPreyTarget({
    predator: hunter, creatures: [blocked], speciesRegistry: registry, relationships: links,
    claimedPreyIds: ['blocked'],
  }), null);
  assert.equal(selectPreyTarget({
    predator: hunter, creatures: [blocked], speciesRegistry: registry, relationships: links,
    activeHuntsByRelationship: { 'reef-hunter-minnow': 1 },
  }), null);
});

test('group threshold and solid geometry gate target selection', () => {
  const registry = species();
  const links = createHuntRelationships([{
    id: 'group-hunt', predator_species: 'reef-hunter', prey_species: 'silver-minnow',
    min_predator_count: 2, outcome: 'drive_off', prey_recovery: 'respawn_at_origin',
  }], registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 180, 100);
  const args = { predator: hunter, creatures: [prey], speciesRegistry: registry, relationships: links };
  assert.equal(selectPreyTarget(args), null);
  assert.equal(selectPreyTarget({ ...args, predatorCount: 2 }).targetId, 'minnow-1');
  assert.equal(selectPreyTarget({ ...args, predatorCount: 2, occluders: [[130, 80, 10, 40]] }), null);
});

test('perception boundary, authored puzzle tags and relationship hunt caps are fail-closed', () => {
  const registry = species();
  const links = createHuntRelationships([{
    id: 'gated-hunt', predator_species: 'reef-hunter', prey_species: 'silver-minnow',
    puzzle_tags: ['nursery-open'], max_active_hunts: 1,
    outcome: 'drive_off', prey_recovery: 'return_to_school',
  }], registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const edge = actor('edge', 'silver-minnow', 400, 100);
  const outside = actor('outside', 'silver-minnow', 401, 100);
  const args = { predator: hunter, creatures: [outside, edge], speciesRegistry: registry, relationships: links };
  assert.equal(selectPreyTarget(args), null, 'a relationship with puzzle tags waits for its authored gate');
  assert.equal(selectPreyTarget({ ...args, activePuzzleTags: ['nursery-open'] }).targetId, 'edge',
    'the perception boundary is inclusive');
  assert.equal(selectPreyTarget({
    ...args, activePuzzleTags: ['nursery-open'], activeHuntsByRelationship: { 'gated-hunt': 1 },
  }), null, 'the relationship cap prevents another target assignment');
});

test('target selection retains a valid current target through a bounded release margin', () => {
  const registry = species();
  const links = relationships(registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const current = actor('current', 'silver-minnow', 410, 100);
  const nearer = actor('nearer', 'silver-minnow', 150, 100);
  const args = {
    predator: hunter, creatures: [nearer, current],
    speciesRegistry: registry, relationships: links, currentTargetId: 'current',
  };
  assert.equal(selectPreyTarget(args).targetId, 'current',
    'the existing target is retained within the 1.25x release radius');
  assert.equal(selectPreyTarget({
    ...args, creatures: [nearer, actor('current', 'silver-minnow', 476, 100)],
  }).targetId, 'nearer', 'the target is abandoned beyond the release radius');
  assert.throws(() => selectPreyTarget({ ...args, targetReleaseMultiplier: 0.9 }),
    /between 1 and 2/);
});

test('role labels alone do not authorize a hunt', () => {
  const predatorOnly = createSpeciesRegistry([{
    species_id: 'role-only-hunter', ecosystem_role: 'predator', behavior_tags: [],
    perception_radius: 100, cruise_speed: 50, pursuit_speed: 80, escape_speed: 0,
    turn_rate: 2, capture_radius: 12, cooldown_seconds: 1,
  }, {
    species_id: 'role-only-prey', ecosystem_role: 'prey', behavior_tags: [],
    perception_radius: 100, cruise_speed: 50, pursuit_speed: 0, escape_speed: 80,
    turn_rate: 2, capture_radius: 8, cooldown_seconds: 1,
  }]);
  assert.throws(() => createHuntRelationships([{
    id: 'implicit', predator_species: 'role-only-hunter', prey_species: 'role-only-prey',
    outcome: 'scatter', prey_recovery: 'return_to_school',
  }], predatorOnly), /hunts capability/);
});


test('bounded pursuit advances toward focus and clamps to world bounds', () => {
  const registry = species();
  const result = stepPredatorPreySteering({
    actor: actor('hunter-1', 'reef-hunter', 100, 100, { heading: 0 }),
    species: registry.get('reef-hunter'), mode: 'pursuit',
    focus: { x: 200, y: 100 }, bounds: [0, 0, 110, 110], dt: 0.1,
  });
  assert.ok(result.x > 100 && result.x <= 110);
  assert.equal(result.y, 100);
  assert.equal(result.vy, 0);
  assert.equal(result.state, 'pursuit');
});

test('evasion turns away from threat and refuge halts movement', () => {
  const registry = species();
  const fleeing = stepPredatorPreySteering({
    actor: actor('minnow-1', 'silver-minnow', 100, 100, { heading: Math.PI }),
    species: registry.get('silver-minnow'), mode: 'evade',
    focus: { x: 200, y: 100 }, bounds: [0, 0, 500, 500], dt: 0.1,
  });
  assert.ok(fleeing.x < 100);
  assert.equal(fleeing.state, 'evade');
  const sheltered = stepPredatorPreySteering({
    actor: actor('minnow-1', 'silver-minnow', 50, 50),
    species: registry.get('silver-minnow'), mode: 'evade',
    focus: { x: 100, y: 50 }, bounds: [0, 0, 500, 500], dt: 0.1,
    refuges: [[40, 40, 20, 20]],
  });
  assert.deepEqual(sheltered, { x: 50, y: 50, vx: 0, vy: 0, heading: 0, state: 'in_refuge' });
});

test('solid geometry blocks a steering axis and invalid time steps fail closed', () => {
  const registry = species();
  const blocked = stepPredatorPreySteering({
    actor: actor('hunter-1', 'reef-hunter', 100, 100, { heading: 0 }),
    species: registry.get('reef-hunter'), mode: 'pursuit',
    focus: { x: 200, y: 100 }, bounds: [0, 0, 500, 500], dt: 0.1,
    occluders: [[105, 90, 10, 20]],
  });
  assert.equal(blocked.x, 100);
  assert.equal(blocked.vx, 0);
  assert.throws(() => stepPredatorPreySteering({
    actor: actor('hunter-1', 'reef-hunter', 100, 100), species: registry.get('reef-hunter'),
    mode: 'pursuit', focus: { x: 200, y: 100 }, bounds: [0, 0, 500, 500], dt: 1,
  }), /invalid predator\/prey steering input/);
});


test('hunt state transitions telegraph before pursuit and emits capture readiness once', () => {
  const detected = stepHuntState({ dt: 0.1, targetVisible: true, targetReachable: true, captureRadius: 24 });
  assert.deepEqual(detected, { state: 'alert', telegraph: true, captureReady: false,
    telegraphRemaining: 0.6, unreachableFor: 0, cooldownRemaining: 0 });
  const pursuing = stepHuntState({ state: 'alert', dt: 0.25, targetVisible: true,
    targetReachable: true, captureRadius: 24, telegraphRemaining: 0.2 });
  assert.equal(pursuing.state, 'pursuit');
  const capture = stepHuntState({ state: 'pursuit', dt: 0.1, targetVisible: true,
    targetReachable: true, distance: 12, captureRadius: 24 });
  assert.equal(capture.state, 'capture');
  assert.equal(capture.captureReady, true);
  assert.equal(stepHuntState({ state: 'capture', dt: 0.1, captureRadius: 24 }).state, 'cooldown');
});

test('lost or unreachable prey gets a bounded grace period before recovery', () => {
  const waiting = stepHuntState({ state: 'pursuit', dt: 0.25, targetVisible: false,
    targetReachable: false, captureRadius: 24, unreachableFor: 1.25 });
  assert.equal(waiting.state, 'recover');
  const regained = stepHuntState({ state: 'pursuit', dt: 0.1, targetVisible: true,
    targetReachable: true, distance: 80, captureRadius: 24, unreachableFor: 1.2 });
  assert.equal(regained.unreachableFor, 0);
  assert.equal(regained.state, 'pursuit');
  assert.throws(() => stepHuntState({ dt: 1, captureRadius: 24 }), /invalid hunt state input/);
});


test('capture outcomes are explicit, non-graphic and idempotent by stable event ID', () => {
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 110, 100);
  const ownership = { predatorId: predator.id, relationshipId: 'reef-hunter-minnow', targetId: prey.id };
  const relationship = { id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
    prey_species: 'silver-minnow', enabled: true,
    outcome: 'consume', prey_recovery: 'return_to_school' };
  const consumed = resolveHuntOutcome({ eventId: 'hunt-event-1', relationship, predator, prey,
    ownership, huntState: 'capture', predatorCooldownSeconds: 2 });
  assert.equal(consumed.applied, true);
  assert.deepEqual(consumed.preyTransition, { id: 'minnow-1', active: false,
    lifecycleState: 'consumed', recoveryPolicy: 'return_to_school' });
  assert.deepEqual(consumed.predatorTransition, { id: 'hunter-1', state: 'cooldown', cooldownSeconds: 2 });
  assert.deepEqual(resolveHuntOutcome({ eventId: 'hunt-event-1', relationship, predator, prey,
    ownership, huntState: 'capture', processedEventIds: ['hunt-event-1'] }),
  { applied: false, duplicate: true, eventId: 'hunt-event-1', processedEventIds: ['hunt-event-1'] });
  const scattered = resolveHuntOutcome({ eventId: 'hunt-event-2',
    relationship: { ...relationship, outcome: 'scatter' }, predator, prey, ownership, huntState: 'capture' });
  assert.equal(scattered.preyTransition.active, true);
  assert.equal(scattered.preyTransition.lifecycleState, 'scattered');
  const drivenOff = resolveHuntOutcome({ eventId: 'hunt-event-3',
    relationship: { ...relationship, outcome: 'drive_off' }, predator, prey, ownership, huntState: 'capture' });
  assert.equal(drivenOff.preyTransition.lifecycleState, 'displaced');
  assert.equal(drivenOff.preyTransition.active, true);
});

test('lifecycle outcome resolution fails closed for unauthorized, protected or malformed captures', () => {
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 110, 100);
  const relationship = { id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
    prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'return_to_school' };
  const ownership = { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id };
  const args = { eventId: 'event-1', relationship, predator, prey, ownership, huntState: 'capture' };
  assert.throws(() => resolveHuntOutcome({ ...args, huntState: 'pursuit' }), /active authorized capture/);
  assert.throws(() => resolveHuntOutcome({ ...args, prey: { ...prey, protected: true } }), /active authorized capture/);
  assert.throws(() => resolveHuntOutcome({ ...args, ownership: { ...ownership, targetId: 'other' } }),
    /invalid authorized hunt outcome input/);
  assert.throws(() => resolveHuntOutcome({ ...args, processedEventIds: ['duplicate', 'duplicate'] }),
    /invalid authorized hunt outcome input/);

  assert.throws(() => resolveHuntOutcome({ ...args,
    relationship: { ...relationship, prey_species: 'reef-grazer' } }),
  /invalid authorized hunt outcome input/);
  assert.throws(() => resolveHuntOutcome({ ...args,
    relationship: { ...relationship, enabled: 1 } }), /invalid authorized hunt outcome input/);
});


test('school scatter holds after threat clears, reforms after a delay, and re-scatters on renewed threat', () => {
  const scattered = stepSchoolScatterReform({ dt: 0.1, threatPresent: true });
  assert.deepEqual(scattered, { state: 'scattered', scatterRemaining: 1.5, reformRemaining: 0 });
  const held = stepSchoolScatterReform({ state: 'scattered', dt: 0.5,
    threatPresent: false, scatterRemaining: 0.4 });
  assert.deepEqual(held, { state: 'reforming', scatterRemaining: 0, reformRemaining: 1 });
  const interrupted = stepSchoolScatterReform({ state: 'reforming', dt: 0.1,
    threatPresent: true, reformRemaining: 0.8 });
  assert.deepEqual(interrupted, { state: 'scattered', scatterRemaining: 1.5, reformRemaining: 0 });
  const regrouped = stepSchoolScatterReform({ state: 'reforming', dt: 0.25,
    threatPresent: false, reformRemaining: 0.2 });
  assert.deepEqual(regrouped, { state: 'schooling', scatterRemaining: 0, reformRemaining: 0 });
  assert.throws(() => stepSchoolScatterReform({ dt: 1, threatPresent: true }),
    /invalid school scatter\/reform input/);
});


test('school scatter destinations are stable across input order and prioritize safe points away from threat', () => {
  const members = [
    { id: 'member-b', x: 20, y: 20 }, { id: 'member-a', x: 10, y: 10 },
  ];
  const safePoints = [
    { id: 'near', x: 10, y: 10 }, { id: 'far-b', x: 90, y: 90 },
    { id: 'far-a', x: 90, y: -90 },
  ];
  const planned = planSchoolScatterDestinations({
    members, safePoints, threat: { x: 0, y: 0 },
  });
  assert.deepEqual(planned, [
    { memberId: 'member-a', destinationId: 'far-a', x: 90, y: -90 },
    { memberId: 'member-b', destinationId: 'far-b', x: 90, y: 90 },
  ]);
  assert.deepEqual(planSchoolScatterDestinations({
    members: [...members].reverse(), safePoints: [...safePoints].reverse(),
    threat: { x: 0, y: 0 },
  }), planned);
  assert.throws(() => planSchoolScatterDestinations({
    members, safePoints: safePoints.slice(0, 1), threat: { x: 0, y: 0 },
  }), /invalid school scatter destination input/);
});

test('school member movement is bounded, collision-aware and reports arrival', () => {
  const member = { id: 'member-a', x: 10, y: 10 };
  const moved = stepSchoolMemberMovement({
    member, target: { x: 100, y: 10 }, bounds: [0, 0, 40, 40], dt: 0.1, speed: 100,
  });
  assert.equal(moved.x, 20);
  assert.equal(moved.y, 10);
  assert.equal(moved.vx, 100);
  assert.equal(moved.arrived, false);
  const blocked = stepSchoolMemberMovement({
    member, target: { x: 100, y: 10 }, bounds: [0, 0, 100, 40], dt: 0.1, speed: 100,
    obstacles: [[14, 0, 4, 20]],
  });
  assert.equal(blocked.x, 10);
  assert.equal(blocked.vx, 0);
  const arrived = stepSchoolMemberMovement({
    member, target: { x: 10.2, y: 10 }, bounds: [0, 0, 40, 40], dt: 0.1, speed: 100,
  });
  assert.equal(arrived.arrived, true);
  assert.throws(() => stepSchoolMemberMovement({
    member, target: { x: 100, y: 10 }, bounds: [0, 0, 40, 40], dt: 1, speed: 100,
  }), /invalid school member movement input/);
});


test('resolved hunt outcomes apply atomically to a roster and remain idempotent', () => {
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 110, 100);
  const relationship = { id: 'reef-hunter-minnow', predator_species: 'reef-hunter',
    prey_species: 'silver-minnow', outcome: 'consume', prey_recovery: 'return_to_school' };
  const ownership = { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id };
  const resolved = resolveHuntOutcome({ eventId: 'roster-event-1', relationship,
    predator, prey, ownership, huntState: 'capture', predatorCooldownSeconds: 4 });
  const roster = [
    { id: predator.id, active: true, speciesId: predator.species_id },
    { id: prey.id, active: true, speciesId: prey.species_id },
  ];
  const applied = applyHuntOutcomeToRoster({ roster, outcome: resolved });
  assert.equal(applied.roster[0].huntState, 'cooldown');
  assert.equal(applied.roster[0].cooldownRemaining, 4);
  assert.equal(applied.roster[1].active, false);
  assert.equal(applied.roster[1].lifecycleState, 'consumed');
  assert.deepEqual(roster.map(item => item.active), [true, true], 'input roster remains untouched');
  assert.deepEqual(applied.processedEventIds, ['roster-event-1']);
  const duplicate = applyHuntOutcomeToRoster({
    roster: applied.roster, outcome: resolved, processedEventIds: applied.processedEventIds,
  });
  assert.equal(duplicate.applied, false);
  assert.equal(duplicate.duplicate, true);
  assert.deepEqual(duplicate.roster, applied.roster);
});

test('roster lifecycle application rejects partial, unknown and unsafe transitions atomically', () => {
  const roster = [{ id: 'hunter-1', active: true }, { id: 'minnow-1', active: true }];
  const valid = { applied: true, duplicate: false, eventId: 'event-1',
    preyTransition: { id: 'minnow-1', active: false, lifecycleState: 'consumed', recoveryPolicy: 'return_to_school' },
    predatorTransition: { id: 'hunter-1', state: 'cooldown', cooldownSeconds: 2 } };
  assert.throws(() => applyHuntOutcomeToRoster({ roster, outcome: { ...valid,
    preyTransition: { ...valid.preyTransition, id: 'unknown' } } }), /must exist and be active/);
  assert.throws(() => applyHuntOutcomeToRoster({ roster, outcome: { ...valid,
    predatorTransition: { ...valid.predatorTransition, cooldownSeconds: 61 } } }), /invalid resolved hunt lifecycle event/);
  assert.throws(() => applyHuntOutcomeToRoster({ roster: [...roster, roster[0]], outcome: valid }),
    /invalid creature roster lifecycle input/);
  assert.deepEqual(roster.map(item => item.active), [true, true]);
});


test('roster lifecycle state validation rejects unknown persisted states', () => {
  const roster = [
    { id: 'hunter-1', active: true, lifecycleState: 'active' },
    { id: 'minnow-1', active: true, lifecycleState: 'active' },
  ];
  const invalidRoster = [{ ...roster[0], lifecycleState: 'teleporting' }, roster[1]];
  assert.throws(() => applyHuntOutcomeToRoster({
    roster: invalidRoster, outcome: { eventId: 'event-1' },
  }), /invalid creature roster lifecycle input/);
});


test('owned hunt tick composes visibility, bounded intent and movement without mutating actors', () => {
  const registry = species();
  const relationship = relationships(registry)[0];
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 300, 100);
  const ownership = { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id };
  const first = stepOwnedHunt({
    predator, prey, relationship, ownership, speciesRegistry: registry,
    bounds: [0, 0, 500, 500], dt: 0.1,
  });
  assert.equal(first.targetVisible, true);
  assert.equal(first.hunt.state, 'alert');
  assert.equal(first.predatorMovement, null);
  const second = stepOwnedHunt({
    predator, prey, relationship, ownership, speciesRegistry: registry,
    bounds: [0, 0, 500, 500], dt: 0.1,
    hunt: { state: 'alert', telegraphRemaining: 0.05 },
  });
  assert.equal(second.hunt.state, 'pursuit');
  assert.ok(second.predatorMovement);
  assert.deepEqual(predator, actor('hunter-1', 'reef-hunter', 100, 100));
  assert.deepEqual(prey, actor('minnow-1', 'silver-minnow', 300, 100));
  assert.throws(() => stepOwnedHunt({
    predator, prey, relationship,
    ownership: { ...ownership, targetId: 'other' }, speciesRegistry: registry,
    bounds: [0, 0, 500, 500], dt: 0.1,
  }), /ownership must match/);
  const occluded = stepOwnedHunt({
    predator, prey, relationship, ownership, speciesRegistry: registry,
    bounds: [0, 0, 500, 500], dt: 0.1, occluders: [{ x: 180, y: 0, w: 20, h: 200 }],
  });
  assert.equal(occluded.targetVisible, false);
  assert.equal(occluded.hunt.state, 'idle');
});


test('predator-prey frame dispatch acquires targets and enforces exclusive ownership and relationship caps', () => {
  const registry = species();
  const relationship = { ...relationships(registry)[0], max_active_hunts: 2 };
  const predators = [
    actor('hunter-a', 'reef-hunter', 100, 100),
    actor('hunter-b', 'reef-hunter', 120, 100),
  ];
  const prey = [
    actor('minnow-a', 'silver-minnow', 140, 100),
    actor('minnow-b', 'silver-minnow', 280, 100),
  ];
  const frame = stepPredatorPreyFrame({
    predators, creatures: prey, speciesRegistry: registry,
    relationships: [relationship], bounds: [0, 0, 500, 500], dt: 0.1,
  });
  assert.equal(frame.assignments.length, 2);
  assert.equal(new Set(frame.assignments.map(item => item.targetId)).size, 2);
  assert.deepEqual(frame.encounters.map(item => item.hunt.state), ['alert', 'alert']);
  assert.deepEqual(predators.map(item => item.x), [100, 120]);
  assert.deepEqual(prey.map(item => item.x), [140, 280]);

  const capped = stepPredatorPreyFrame({
    predators, creatures: prey, speciesRegistry: registry,
    relationships: [{ ...relationship, max_active_hunts: 1 }],
    bounds: [0, 0, 500, 500], dt: 0.1,
  });
  assert.equal(capped.assignments.length, 1);
  assert.equal(capped.encounters.length, 1);
});


test('frame commit atomically applies movement, lifecycle and cooldown to a copied roster', () => {
  const registry = species();
  const relationship = relationships(registry)[0];
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 110, 100);
  const roster = [predator, prey];
  const frame = {
    assignments: [{ predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id }],
    encounters: [{
      ownership: { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id },
      hunt: { state: 'capture', captureReady: true },
      predatorMovement: { x: 104, y: 100, vx: 40, vy: 0, heading: 0 },
      preyMovement: { x: 112, y: 100, vx: 20, vy: 0, heading: 0 },
    }],
  };
  const committed = commitPredatorPreyFrame({
    frame, roster, relationships: [relationship], speciesRegistry: registry,
    eventPrefix: 'puzzle-test', tickId: 7,
  });
  assert.equal(committed.roster[0].x, 104);
  assert.equal(committed.roster[0].huntState, 'cooldown');
  assert.equal(committed.roster[0].cooldownRemaining, 3);
  assert.equal(committed.roster[1].lifecycleState, 'scattered');
  assert.equal(committed.roster[1].active, true);
  assert.equal(committed.outcomes.length, 1);
  assert.deepEqual(committed.processedEventIds, ['puzzle-test:7:hunter-1:minnow-1']);
  assert.equal(committed.assignments.length, 0);
  assert.equal(roster[0].x, 100);
  assert.equal(roster[1].x, 110);
});


test('refuge-seeking prey steers toward the nearest reachable refuge and evades when blocked', () => {
  const registry = species();
  const relationship = relationships(registry)[0];
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 160, 100);
  const ownership = { predatorId: predator.id, relationshipId: relationship.id, targetId: prey.id };
  const safe = stepOwnedHunt({
    predator, prey, relationship, ownership, speciesRegistry: registry,
    bounds: [0, 0, 500, 300], dt: 0.1, hunt: { state: 'pursuit' },
    refuges: [[240, 70, 40, 60]],
  });
  assert.equal(safe.preyMovement.state, 'refuge');
  assert.ok(safe.preyMovement.x > prey.x);

  const blocked = stepOwnedHunt({
    predator, prey, relationship, ownership, speciesRegistry: registry,
    bounds: [0, 0, 500, 300], dt: 0.1, hunt: { state: 'pursuit' },
    refuges: [[240, 70, 40, 60]], occluders: [[190, 70, 20, 60]],
  });
  assert.equal(blocked.preyMovement.state, 'evade');
  assert.ok(blocked.preyMovement.x > prey.x);
  assert.equal(prey.x, 160);
});


test('scattered prey cannot be re-acquired and predators in cooldown cannot start another hunt', () => {
  const registry = species();
  const relationship = relationships(registry)[0];
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const scattered = actor('minnow-1', 'silver-minnow', 120, 100, { lifecycleState: 'scattered' });
  assert.equal(selectPreyTarget({
    predator, creatures: [scattered], speciesRegistry: registry,
    relationships: [relationship],
  }), null);
  const stale = stepPredatorPreyFrame({
    predators: [predator], creatures: [scattered], speciesRegistry: registry,
    relationships: [relationship], bounds: [0, 0, 500, 300], dt: 0.1,
    existingAssignments: [{ predatorId: predator.id, relationshipId: relationship.id, targetId: scattered.id }],
  });
  assert.equal(stale.assignments.length, 0);
  const freshPrey = actor('minnow-2', 'silver-minnow', 120, 100);
  const cooling = stepPredatorPreyFrame({
    predators: [predator], creatures: [freshPrey], speciesRegistry: registry,
    relationships: [relationship], bounds: [0, 0, 500, 300], dt: 0.1,
    huntStates: { [predator.id]: { state: 'cooldown', cooldownRemaining: 2 } },
  });
  assert.equal(cooling.assignments.length, 0);
  assert.throws(() => stepOwnedHunt({
    predator, prey: scattered, relationship,
    ownership: { predatorId: predator.id, relationshipId: relationship.id, targetId: scattered.id },
    speciesRegistry: registry, bounds: [0, 0, 500, 300], dt: 0.1,
  }), /eligible actors/);
});


test('prey lifecycle recovery returns to authored anchors and keeps remain-absent prey inactive', () => {
  const base = actor('minnow-1', 'silver-minnow', 180, 100, {
    active: false, lifecycleState: 'consumed', recoveryPolicy: 'respawn_at_origin',
  });
  const first = stepPreyLifecycleRecovery({
    actor: base, target: { x: 100, y: 100 }, bounds: [0, 0, 500, 300],
    dt: 0.25, speed: 80,
  });
  assert.equal(first.actor.lifecycleState, 'recovering');
  assert.equal(first.actor.active, false);
  assert.ok(first.actor.x < base.x);
  let current = first.actor;
  for (let i = 0; i < 20 && !current.active; i++) {
    current = stepPreyLifecycleRecovery({
      actor: current, target: { x: 100, y: 100 }, bounds: [0, 0, 500, 300],
      dt: 0.25, speed: 80,
    }).actor;
  }
  assert.equal(current.active, true);
  assert.equal(current.lifecycleState, 'returned');
  assert.equal(current.x, 100);

  const absent = stepPreyLifecycleRecovery({
    actor: { ...base, recoveryPolicy: 'remain_absent' },
    target: null, bounds: [0, 0, 500, 300], dt: 0.1,
  });
  assert.equal(absent.absent, true);
  assert.equal(absent.actor.active, false);
  assert.equal(absent.actor.lifecycleState, 'consumed');
  assert.throws(() => stepPreyLifecycleRecovery({
    actor: base, target: null, bounds: [0, 0, 500, 300], dt: 0.1,
  }), /authored target/);
});

test('predators in cooldown release retained prey assignments', () => {
  const registry = species();
  const predator = actor('hunter-1', 'reef-hunter', 100, 100);
  const prey = actor('minnow-1', 'silver-minnow', 120, 100);
  const frame = stepPredatorPreyFrame({
    predators: [predator], creatures: [prey], speciesRegistry: registry,
    relationships: relationships(registry), bounds: [0, 0, 500, 300], dt: 0.1,
    existingAssignments: [{
      predatorId: 'hunter-1', relationshipId: 'reef-hunter-minnow', targetId: 'minnow-1'
    }],
    huntStates: { 'hunter-1': { state: 'cooldown', cooldownRemaining: 1 } },
  });
  assert.deepEqual(frame.assignments, [],
    'a cooldown predator must not keep an otherwise valid target reserved');
  assert.deepEqual(frame.encounters, []);
});

test('returned prey remains unhuntable for a bounded recovery grace period', () => {
  const returned = actor('minnow-1', 'silver-minnow', 100, 100, {
    lifecycleState: 'returned', huntable: false, recoveryGraceRemaining: 1.5,
  });
  const first = stepPreyRecoveryGrace({ actor: returned, dt: 0.5 });
  assert.equal(first.huntable, false);
  assert.equal(first.recoveryGraceRemaining, 1);
  assert.equal(returned.recoveryGraceRemaining, 1.5, 'the input actor is not mutated');
  const second = stepPreyRecoveryGrace({ actor: first, dt: 1 });
  assert.equal(second.huntable, true);
  assert.equal(Object.hasOwn(second, 'recoveryGraceRemaining'), false);
  assert.throws(() => stepPreyRecoveryGrace({
    actor: { ...returned, recoveryGraceRemaining: 2 }, dt: 0.1,
  }), /grace timer/);
});


test('authored ecosystem fields steer eligible predator-prey movement in addition to hunt steering', () => {
  const registry = createSpeciesRegistry([
    {
      species_id: 'reef-hunter', ecosystem_role: 'predator', behavior_tags: ['hunts'],
      perception_radius: 300, cruise_speed: 70, pursuit_speed: 130, escape_speed: 0,
      turn_rate: 2.4, capture_radius: 24, cooldown_seconds: 3,
    },
    {
      species_id: 'silver-minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
      perception_radius: 100, cruise_speed: 55, pursuit_speed: 0, escape_speed: 105,
      turn_rate: 2.8, capture_radius: 8, cooldown_seconds: 1,
      field_response_tags: ['attractible'],
    },
  ]);
  const links = relationships(registry);
  const hunter = actor('hunter-1', 'reef-hunter', 100, 100);
  const minnow = actor('minnow-1', 'silver-minnow', 160, 100);
  const ownership = { predatorId: hunter.id, relationshipId: links[0].id, targetId: minnow.id };
  const field = {
    id: 'reef-lure', type: 'attract', center: [160, 0], radius: 220,
    strength: 180, falloff: 'linear', targets: ['attractible'],
  };
  const withoutField = stepOwnedHunt({
    predator: hunter, prey: minnow, relationship: links[0], ownership,
    speciesRegistry: registry, bounds: [0, 0, 500, 500], dt: 0.1,
    hunt: { state: 'pursuit' },
  });
  const withField = stepOwnedHunt({
    predator: hunter, prey: minnow, relationship: links[0], ownership,
    speciesRegistry: registry, bounds: [0, 0, 500, 500], dt: 0.1,
    hunt: { state: 'pursuit' }, ecosystemFields: [field],
  });
  assert.equal(withoutField.preyMovement.y, 100);
  assert.ok(withField.preyMovement.y < withoutField.preyMovement.y,
    'the eligible prey receives the field vector while retaining bounded evasion');
  assert.equal(withField.preyMovement.state, 'evade');
});

test('field response tags are opt-in and field immunity is exclusive', () => {
  const valid = {
    species_id: 'minnow', ecosystem_role: 'prey', behavior_tags: ['evades'],
    perception_radius: 100, cruise_speed: 40, pursuit_speed: 0, escape_speed: 80,
    turn_rate: 2, capture_radius: 8, cooldown_seconds: 1,
  };
  assert.deepEqual(species().get('silver-minnow').field_response_tags, []);
  assert.throws(() => createSpeciesRegistry([{ ...valid, field_response_tags: ['field_immune', 'attractible'] }]),
    /unique compatible ecosystem field tags/);
  assert.throws(() => createSpeciesRegistry([{ ...valid, field_response_tags: ['unknown'] }]),
    /unique compatible ecosystem field tags/);
});
