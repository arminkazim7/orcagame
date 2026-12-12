/** Pure, deterministic authored predator/prey data validation and target selection.
 *
 * This module does not move creatures, capture prey, mutate lifecycle state, or
 * own puzzle progression. A hunt is possible only through an explicit directed
 * relationship between registered species.
 */
export const ECOSYSTEM_ROLES = Object.freeze(['predator', 'prey', 'neutral', 'scavenger']);
export const CREATURE_BEHAVIOR_TAGS = Object.freeze([
  'hunts', 'evades', 'schooling', 'refuge_seeking', 'field_immune'
]);
export const HUNT_OUTCOMES = Object.freeze(['consume', 'scatter', 'drive_off']);
export const PREY_RECOVERY_POLICIES = Object.freeze([
  'respawn_at_origin', 'return_to_school', 'remain_absent'
]);
export const MAX_CAPTURE_RADIUS = 128;
import { evaluateFields, FIELD_RESPONSE_TAGS } from './EcosystemFields.js';

const ROLES = new Set(ECOSYSTEM_ROLES);
const BEHAVIOR_TAGS = new Set(CREATURE_BEHAVIOR_TAGS);
const OUTCOMES = new Set(HUNT_OUTCOMES);
const RECOVERY = new Set(PREY_RECOVERY_POLICIES);
const SPECIES_KEYS = new Set([
  'species_id', 'ecosystem_role', 'behavior_tags', 'perception_radius',
  'preferred_distance', 'cruise_speed', 'pursuit_speed', 'escape_speed',
  'turn_rate', 'capture_radius', 'cooldown_seconds', 'group_id', 'field_response_tags'
]);
const RELATIONSHIP_KEYS = new Set([
  'id', 'predator_species', 'prey_species', 'enabled', 'min_predator_count',
  'max_active_hunts', 'outcome', 'prey_recovery', 'cooldown_seconds', 'puzzle_tags'
]);

const finite = value => typeof value === 'number' && Number.isFinite(value);
const nonEmpty = value => typeof value === 'string' && value.trim().length > 0;
const compareIds = (a, b) => a < b ? -1 : a > b ? 1 : 0;

function validateTags(value, label) {
  if (!Array.isArray(value) || value.some(tag => !nonEmpty(tag) || !BEHAVIOR_TAGS.has(tag))) {
    throw new TypeError(`${label} must contain known behavior tags`);
  }
  if (new Set(value).size !== value.length) throw new TypeError(`${label} must be unique`);
  return Object.freeze([...value].sort(compareIds));
}

/** Validate species records and return a Map keyed by stable species_id. */
export function createSpeciesRegistry(records) {
  if (!Array.isArray(records)) throw new TypeError('species records must be an array');
  const registry = new Map();
  for (const data of records) {
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      throw new TypeError('species record must be an object');
    }
    const unknown = Object.keys(data).filter(key => !SPECIES_KEYS.has(key));
    if (unknown.length) throw new TypeError(`unknown species properties: ${unknown.sort().join(', ')}`);
    if (!nonEmpty(data.species_id)) throw new TypeError('species_id must be a non-empty string');
    if (!ROLES.has(data.ecosystem_role)) throw new TypeError('unsupported ecosystem_role');
    const behaviorTags = validateTags(data.behavior_tags, 'behavior_tags');
    for (const key of ['perception_radius', 'cruise_speed', 'pursuit_speed', 'escape_speed', 'turn_rate', 'capture_radius', 'cooldown_seconds']) {
      if (!finite(data[key]) || data[key] < 0) throw new TypeError(`${key} must be finite and non-negative`);
    }
    if (data.capture_radius > MAX_CAPTURE_RADIUS) throw new TypeError('capture_radius exceeds the configured maximum');
    const preferredDistance = data.preferred_distance ?? null;
    if (preferredDistance !== null && (!finite(preferredDistance) || preferredDistance < 0)) {
      throw new TypeError('preferred_distance must be finite and non-negative');
    }
    const fieldTags = data.field_response_tags ?? [];
    if (!Array.isArray(fieldTags) || fieldTags.some(tag => !FIELD_RESPONSE_TAGS.includes(tag)) ||
        new Set(fieldTags).size !== fieldTags.length ||
        (fieldTags.includes('field_immune') && fieldTags.length > 1)) {
      throw new TypeError('field_response_tags must contain unique compatible ecosystem field tags');
    }
    const groupId = data.group_id ?? null;
    if (groupId !== null && !nonEmpty(groupId)) throw new TypeError('group_id must be a non-empty string');
    if (registry.has(data.species_id)) throw new TypeError(`duplicate species_id: ${data.species_id}`);
    registry.set(data.species_id, Object.freeze({
      species_id: data.species_id, ecosystem_role: data.ecosystem_role,
      behavior_tags: behaviorTags, perception_radius: data.perception_radius,
      preferred_distance: preferredDistance, cruise_speed: data.cruise_speed,
      pursuit_speed: data.pursuit_speed, escape_speed: data.escape_speed,
      turn_rate: data.turn_rate, capture_radius: data.capture_radius,
      cooldown_seconds: data.cooldown_seconds, group_id: groupId,
      field_response_tags: Object.freeze([...fieldTags].sort(compareIds))
    }));
  }
  return registry;
}

/** Validate directed predator->prey permissions against the species registry. */
export function createHuntRelationships(records, speciesRegistry) {
  if (!Array.isArray(records) || !(speciesRegistry instanceof Map)) {
    throw new TypeError('relationships must be an array and speciesRegistry must be a Map');
  }
  const ids = new Set();
  return Object.freeze(records.map(data => {
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      throw new TypeError('hunt relationship must be an object');
    }
    const unknown = Object.keys(data).filter(key => !RELATIONSHIP_KEYS.has(key));
    if (unknown.length) throw new TypeError(`unknown relationship properties: ${unknown.sort().join(', ')}`);
    if (!nonEmpty(data.id) || !nonEmpty(data.predator_species) || !nonEmpty(data.prey_species)) {
      throw new TypeError('relationship id and species IDs must be non-empty strings');
    }
    if (ids.has(data.id)) throw new TypeError(`duplicate relationship id: ${data.id}`);
    ids.add(data.id);
    if (data.predator_species === data.prey_species) throw new TypeError('self-predation is forbidden');
    const predator = speciesRegistry.get(data.predator_species);
    const prey = speciesRegistry.get(data.prey_species);
    if (!predator || !prey) throw new TypeError('relationship references an unknown species');
    if (predator.ecosystem_role !== 'predator' || !predator.behavior_tags.includes('hunts')) {
      throw new TypeError('predator species must have predator role and hunts capability');
    }
    if (prey.ecosystem_role !== 'prey' || !prey.behavior_tags.includes('evades')) {
      throw new TypeError('prey species must have prey role and evades capability');
    }
    const enabled = data.enabled ?? true;
    if (typeof enabled !== 'boolean') throw new TypeError('enabled must be a boolean');
    const minCount = data.min_predator_count ?? 1;
    if (!Number.isInteger(minCount) || minCount < 1) throw new TypeError('min_predator_count must be a positive integer');
    const maxHunts = data.max_active_hunts ?? null;
    if (maxHunts !== null && (!Number.isInteger(maxHunts) || maxHunts < 1)) {
      throw new TypeError('max_active_hunts must be a positive integer');
    }
    if (!OUTCOMES.has(data.outcome)) throw new TypeError('relationship requires a valid outcome');
    if (!RECOVERY.has(data.prey_recovery)) throw new TypeError('relationship requires a valid prey_recovery policy');
    const cooldown = data.cooldown_seconds ?? null;
    if (cooldown !== null && (!finite(cooldown) || cooldown < 0)) {
      throw new TypeError('relationship cooldown_seconds must be finite and non-negative');
    }
    const puzzleTags = data.puzzle_tags ?? [];
    if (!Array.isArray(puzzleTags) || puzzleTags.some(tag => !nonEmpty(tag)) ||
        new Set(puzzleTags).size !== puzzleTags.length) {
      throw new TypeError('puzzle_tags must be unique non-empty strings');
    }
    return Object.freeze({
      id: data.id, predator_species: data.predator_species, prey_species: data.prey_species,
      enabled, min_predator_count: minCount, max_active_hunts: maxHunts,
      outcome: data.outcome, prey_recovery: data.prey_recovery,
      cooldown_seconds: cooldown, puzzle_tags: Object.freeze([...puzzleTags].sort(compareIds))
    });
  }));
}

function validateRect(rect) {
  if (!Array.isArray(rect) || rect.length !== 4 || !rect.every(finite) || rect[2] < 0 || rect[3] < 0) {
    throw new TypeError('occluders must be finite [x, y, width, height] rectangles');
  }
  return rect;
}

function segmentIntersectsRect(a, b, rect) {
  const [x, y, width, height] = rect;
  const dx = b.x - a.x, dy = b.y - a.y;
  let t0 = 0, t1 = 1;
  for (const [p, q] of [
    [-dx, a.x - x], [dx, x + width - a.x],
    [-dy, a.y - y], [dy, y + height - a.y]
  ]) {
    if (p === 0) { if (q < 0) return false; continue; }
    const t = q / p;
    if (p < 0) t0 = Math.max(t0, t);
    else t1 = Math.min(t1, t);
    if (t0 > t1) return false;
  }
  return true;
}

/** Pick the nearest eligible prey; ties resolve by stable prey ID, then relationship ID.
 * Straight-line reachability is conservative: solid occluders block perception and pursuit.
 */
export function selectPreyTarget({
  predator, creatures, speciesRegistry, relationships, occluders = [],
  predatorCount = 1, activeHuntsByRelationship = {}, claimedPreyIds = [], activePuzzleTags = [],
  currentTargetId = null, targetReleaseMultiplier = 1.25
}) {
  if (!predator || !nonEmpty(predator.id) || !nonEmpty(predator.species_id) ||
      !finite(predator.x) || !finite(predator.y) || predator.active !== true) {
    throw new TypeError('predator must be an active actor with a stable ID and finite position');
  }
  if (!Array.isArray(creatures) || !(speciesRegistry instanceof Map) || !Array.isArray(relationships)) {
    throw new TypeError('creatures, speciesRegistry and relationships have invalid shapes');
  }
  if (!Number.isInteger(predatorCount) || predatorCount < 1) throw new TypeError('predatorCount must be a positive integer');
  if (currentTargetId !== null && !nonEmpty(currentTargetId)) throw new TypeError('currentTargetId must be a non-empty string or null');
  if (!finite(targetReleaseMultiplier) || targetReleaseMultiplier < 1 || targetReleaseMultiplier > 2) {
    throw new TypeError('targetReleaseMultiplier must be finite and between 1 and 2');
  }
  const walls = occluders.map(validateRect);
  const claimed = new Set(claimedPreyIds);
  if (!Array.isArray(activePuzzleTags) || activePuzzleTags.some(tag => !nonEmpty(tag))) {
    throw new TypeError('activePuzzleTags must contain non-empty strings');
  }
  const activeTags = new Set(activePuzzleTags);
  const predatorSpec = speciesRegistry.get(predator.species_id);
  if (!predatorSpec || predatorSpec.ecosystem_role !== 'predator') return null;
  const candidates = [];
  for (const relationship of relationships) {
    if (!relationship.enabled || relationship.predator_species !== predator.species_id ||
        predatorCount < relationship.min_predator_count ||
        relationship.puzzle_tags.some(tag => !activeTags.has(tag))) continue;
    const activeCount = activeHuntsByRelationship[relationship.id] ?? 0;
    if (!Number.isInteger(activeCount) || activeCount < 0) throw new TypeError('active hunt counts must be non-negative integers');
    if (relationship.max_active_hunts !== null && activeCount >= relationship.max_active_hunts) continue;
    for (const prey of creatures) {
      if (!prey || prey.species_id !== relationship.prey_species || prey.id === predator.id ||
          !nonEmpty(prey.id) || !finite(prey.x) || !finite(prey.y) ||
          prey.active !== true || prey.protected === true || prey.huntable === false ||
          (prey.lifecycleState != null && !['active', 'fleeing', 'returned'].includes(prey.lifecycleState)) ||
          claimed.has(prey.id)) continue;
      const dx = prey.x - predator.x, dy = prey.y - predator.y;
      const distanceSquared = dx * dx + dy * dy;
      const perceptionLimit = predatorSpec.perception_radius *
        (prey.id === currentTargetId ? targetReleaseMultiplier : 1);
      if (distanceSquared > perceptionLimit ** 2) continue;
      if (walls.some(rect => segmentIntersectsRect(predator, prey, rect))) continue;
      candidates.push({ relationshipId: relationship.id, targetId: prey.id, distanceSquared });
    }
  }
  candidates.sort((a, b) => Number(b.targetId === currentTargetId) - Number(a.targetId === currentTargetId) ||
    a.distanceSquared - b.distanceSquared || compareIds(a.targetId, b.targetId) ||
    compareIds(a.relationshipId, b.relationshipId));
  if (!candidates.length) return null;
  const { relationshipId, targetId, distanceSquared } = candidates[0];
  return Object.freeze({ relationshipId, targetId, distanceSquared });
}



/**
 * Resolve candidate hunts into exclusive, deterministic predator/prey ownership.
 * Existing assignments are retained only while the same candidate remains valid.
 */
export function assignHuntOwnership({ candidates, existingAssignments = [] }) {
  if (!Array.isArray(candidates) || !Array.isArray(existingAssignments)) {
    throw new TypeError('candidates and existingAssignments must be arrays');
  }
  const validate = (item, label, withDistance) => {
    if (!item || !nonEmpty(item.predatorId) || !nonEmpty(item.relationshipId) ||
        !nonEmpty(item.targetId) ||
        (withDistance && (!finite(item.distanceSquared) || item.distanceSquared < 0))) {
      throw new TypeError(`${label} require non-empty predator, relationship and target IDs${withDistance ? ' and finite non-negative distanceSquared' : ''}`);
    }
  };
  candidates.forEach(item => validate(item, 'hunt candidates', true));
  existingAssignments.forEach(item => validate(item, 'existing assignments', false));
  const candidateOrder = (a, b) =>
    a.distanceSquared - b.distanceSquared ||
    compareIds(a.targetId, b.targetId) ||
    compareIds(a.relationshipId, b.relationshipId);
  const assignmentKey = item => JSON.stringify([item.predatorId, item.relationshipId, item.targetId]);
  const byPredator = new Map();
  for (const candidate of candidates) {
    if (!byPredator.has(candidate.predatorId)) byPredator.set(candidate.predatorId, []);
    byPredator.get(candidate.predatorId).push(candidate);
  }
  for (const options of byPredator.values()) options.sort(candidateOrder);

  // Still-valid assignments are locked before fresh arbitration.
  const retainedCandidates = candidates.filter(candidate =>
    existingAssignments.some(item => assignmentKey(item) === assignmentKey(candidate)))
    .sort((a, b) => compareIds(a.predatorId, b.predatorId) ||
      compareIds(a.targetId, b.targetId) || compareIds(a.relationshipId, b.relationshipId));
  const lockedPredators = new Set(), lockedPrey = new Set(), chosen = new Map();
  for (const candidate of retainedCandidates) {
    if (lockedPredators.has(candidate.predatorId) || lockedPrey.has(candidate.targetId)) continue;
    lockedPredators.add(candidate.predatorId);
    lockedPrey.add(candidate.targetId);
    chosen.set(candidate.predatorId, candidate);
  }

  // Augmenting paths maximize the number of assigned predators without
  // displacing retained ownership; distance/IDs make every path deterministic.
  const ownerByPrey = new Map([...chosen.values()].map(item => [item.targetId, item.predatorId]));
  const visit = (predatorId, seenPrey) => {
    for (const candidate of byPredator.get(predatorId) ?? []) {
      const preyId = candidate.targetId;
      if (lockedPrey.has(preyId) || seenPrey.has(preyId)) continue;
      seenPrey.add(preyId);
      const previousOwner = ownerByPrey.get(preyId);
      if (previousOwner === undefined ||
          (!lockedPredators.has(previousOwner) && visit(previousOwner, seenPrey))) {
        ownerByPrey.set(preyId, predatorId);
        chosen.set(predatorId, candidate);
        return true;
      }
    }
    return false;
  };
  for (const predatorId of [...byPredator.keys()].sort(compareIds)) {
    if (!lockedPredators.has(predatorId)) visit(predatorId, new Set());
  }
  const result = [...chosen.values()].map(candidate => Object.freeze({
    predatorId: candidate.predatorId,
    relationshipId: candidate.relationshipId,
    targetId: candidate.targetId,
  }));
  return Object.freeze(result.sort((a, b) =>
    compareIds(a.predatorId, b.predatorId) || compareIds(a.targetId, b.targetId)));
}

function pointInRect(point, rect) {
  return point.x >= rect[0] && point.x <= rect[0] + rect[2] &&
    point.y >= rect[1] && point.y <= rect[1] + rect[3];
}

function wrapAngle(angle) {
  while (angle > Math.PI) angle -= Math.PI * 2;
  while (angle < -Math.PI) angle += Math.PI * 2;
  return angle;
}

/** Bounded movement only; this never selects targets, captures prey or changes puzzles. */
export function stepPredatorPreySteering({
  actor, species, mode, focus, bounds, dt, occluders = [], refuges = []
}) {
  if (!actor || !nonEmpty(actor.id) || !finite(actor.x) || !finite(actor.y) ||
      !finite(actor.vx ?? 0) || !finite(actor.vy ?? 0) ||
      !species || !['pursuit', 'evade', 'refuge'].includes(mode) ||
      !focus || !finite(focus.x) || !finite(focus.y) ||
      !Array.isArray(bounds) || bounds.length !== 4 ||
      bounds.some(value => !finite(value)) || bounds[2] < bounds[0] || bounds[3] < bounds[1] ||
      !finite(dt) || dt <= 0 || dt > 0.25) {
    throw new TypeError('invalid predator/prey steering input');
  }
  for (const key of ['turn_rate', 'pursuit_speed', 'escape_speed']) {
    if (!finite(species[key]) || species[key] < 0) throw new TypeError('invalid species steering value: ' + key);
  }
  const walls = occluders.map(validateRect);
  const safeZones = refuges.map(validateRect);
  if (mode === 'evade' && safeZones.some(rect => pointInRect(actor, rect))) {
    return Object.freeze({ x: actor.x, y: actor.y, vx: 0, vy: 0,
      heading: finite(actor.heading) ? actor.heading : 0, state: 'in_refuge' });
  }
  const dx = focus.x - actor.x, dy = focus.y - actor.y;
  if (dx === 0 && dy === 0) {
    return Object.freeze({ x: actor.x, y: actor.y, vx: 0, vy: 0,
      heading: finite(actor.heading) ? actor.heading : 0, state: mode });
  }
  const desired = Math.atan2(mode === 'evade' ? -dy : dy, mode === 'evade' ? -dx : dx);
  const current = finite(actor.heading) ? actor.heading :
    (Math.hypot(actor.vx ?? 0, actor.vy ?? 0) > 0 ? Math.atan2(actor.vy ?? 0, actor.vx ?? 0) : desired);
  const delta = wrapAngle(desired - current);
  const heading = current + Math.max(-species.turn_rate * dt, Math.min(species.turn_rate * dt, delta));
  const speed = mode === 'pursuit' ? species.pursuit_speed : species.escape_speed;
  const vx = Math.cos(heading) * speed, vy = Math.sin(heading) * speed;
  const nextX = actor.x + vx * dt, nextY = actor.y + vy * dt;
  const xBlocked = walls.some(rect => segmentIntersectsRect(actor, { x: nextX, y: actor.y }, rect));
  const x = Math.max(bounds[0], Math.min(bounds[2], xBlocked ? actor.x : nextX));
  const yBlocked = walls.some(rect => segmentIntersectsRect({ x, y: actor.y }, { x, y: nextY }, rect));
  const y = Math.max(bounds[1], Math.min(bounds[3], yBlocked ? actor.y : nextY));
  return Object.freeze({ x, y, vx: x === actor.x ? 0 : vx,
    vy: y === actor.y ? 0 : vy, heading, state: mode });
}


function applyEcosystemFieldMovement(movement, actor, species, fields, sourceStates, dt, bounds, occluders) {
  if (!movement || !fields.length || !species.field_response_tags.length || (movement.state === 'in_refuge' || movement.state === 'refuge')) return movement;
  const [ax, ay] = evaluateFields(fields, [{
    id: actor.id, x: actor.x, y: actor.y, tags: species.field_response_tags
  }], { sourceStates, occluders }).get(actor.id) ?? [0, 0];
  let vx = movement.vx + ax * dt, vy = movement.vy + ay * dt;
  const maxSpeed = movement.state === 'pursuit' ? species.pursuit_speed : species.escape_speed;
  const speed = Math.hypot(vx, vy);
  if (speed > maxSpeed && speed > 0) { vx *= maxSpeed / speed; vy *= maxSpeed / speed; }
  const walls = occluders.map(validateRect);
  const nextX = actor.x + vx * dt, nextY = actor.y + vy * dt;
  const xBlocked = walls.some(rect => segmentIntersectsRect(actor, { x: nextX, y: actor.y }, rect));
  const x = Math.max(bounds[0], Math.min(bounds[2], xBlocked ? actor.x : nextX));
  const yBlocked = walls.some(rect => segmentIntersectsRect({ x, y: actor.y }, { x, y: nextY }, rect));
  const y = Math.max(bounds[1], Math.min(bounds[3], yBlocked ? actor.y : nextY));
  return Object.freeze({ ...movement, x, y, vx: x === actor.x ? 0 : vx, vy: y === actor.y ? 0 : vy });
}

/**
 * Compose one exclusively-owned predator/prey encounter tick.
 * Selection/ownership and lifecycle commitment remain caller-owned; this helper
 * advances bounded hunt intent and returns movement proposals without mutation.
 */
export function stepOwnedHunt({
  predator, prey, relationship, ownership, speciesRegistry, bounds, dt,
  hunt = {}, occluders = [], refuges = [], ecosystemFields = [], sourceStates = {},
}) {
  if (!predator || !prey || !relationship || !ownership ||
      ownership.predatorId !== predator.id || ownership.relationshipId !== relationship.id ||
      ownership.targetId !== prey.id || relationship.enabled !== true ||
      relationship.predator_species !== predator.species_id ||
      relationship.prey_species !== prey.species_id ||
      predator.active !== true || prey.active !== true ||
      prey.protected === true || prey.huntable === false ||
      (prey.lifecycleState != null && !['active', 'fleeing', 'returned'].includes(prey.lifecycleState)) ||
      !(speciesRegistry instanceof Map)) {
    throw new TypeError('owned hunt actors, relationship and ownership must match active eligible actors');
  }
  const predatorSpecies = speciesRegistry.get(predator.species_id);
  const preySpecies = speciesRegistry.get(prey.species_id);
  if (!predatorSpecies || !preySpecies ||
      predatorSpecies.ecosystem_role !== 'predator' || preySpecies.ecosystem_role !== 'prey') {
    throw new TypeError('owned hunt requires registered predator and prey species');
  }
  const distance = Math.hypot(prey.x - predator.x, prey.y - predator.y);
  const blocked = occluders.some(rect => segmentIntersectsRect(predator, prey, validateRect(rect)));
  const targetVisible = !blocked && distance <= predatorSpecies.perception_radius;
  const nextHunt = stepHuntState({
    ...hunt, dt, targetVisible, targetReachable: targetVisible, distance,
    captureRadius: predatorSpecies.capture_radius,
    cooldownSeconds: relationship.cooldown_seconds ?? predatorSpecies.cooldown_seconds,
  });
  const predatorMovement = nextHunt.state === 'pursuit'
    ? applyEcosystemFieldMovement(stepPredatorPreySteering({
      actor: predator, species: predatorSpecies, mode: 'pursuit', focus: prey,
      bounds, dt, occluders, refuges
    }), predator, predatorSpecies, ecosystemFields, sourceStates, dt, bounds, occluders) : null;
  const preyVisible = !blocked && distance <= preySpecies.perception_radius;
  const safeZones = refuges.map(validateRect);
  const refugeTarget = preyVisible && preySpecies.behavior_tags.has('refuge_seeking')
    ? safeZones.map(rect => ({
      x: rect[0] + rect[2] / 2, y: rect[1] + rect[3] / 2,
    })).filter(target => !occluders.some(wall =>
      segmentIntersectsRect(prey, target, validateRect(wall))))
      .sort((a, b) => Math.hypot(a.x - prey.x, a.y - prey.y) -
        Math.hypot(b.x - prey.x, b.y - prey.y) || a.x - b.x || a.y - b.y)[0]
    : null;
  const preyMovement = preyVisible
    ? applyEcosystemFieldMovement(stepPredatorPreySteering({
      actor: prey, species: preySpecies, mode: refugeTarget ? 'refuge' : 'evade',
      focus: refugeTarget ?? predator, bounds, dt, occluders, refuges: safeZones
    }), prey, preySpecies, ecosystemFields, sourceStates, dt, bounds, occluders) : null;
  return Object.freeze({
    ownership: Object.freeze({ ...ownership }), targetVisible,
    distance, hunt: nextHunt, predatorMovement, preyMovement,
  });
}


/**
 * Acquire visible prey, arbitrate exclusive ownership and step each encounter once.
 * Returns proposals only; callers commit movement and lifecycle outcomes atomically.
 */
export function stepPredatorPreyFrame({
  predators, creatures, speciesRegistry, relationships, bounds, dt,
  existingAssignments = [], huntStates = {}, occluders = [], refuges = [],
  activePuzzleTags = [], targetReleaseMultiplier = 1.25,
  ecosystemFields = [], sourceStates = {},
}) {
  if (!Array.isArray(predators) || !Array.isArray(creatures) ||
      !(speciesRegistry instanceof Map) || !Array.isArray(relationships) ||
      !Array.isArray(existingAssignments) || !Array.isArray(activePuzzleTags)) {
    throw new TypeError('predators, creatures, registry, relationships and assignments have invalid shapes');
  }
  // Reuse the ownership validator before inspecting caller-provided assignments.
  assignHuntOwnership({ candidates: [], existingAssignments });
  const predatorById = new Map(), creatureById = new Map();
  for (const predator of predators) {
    if (!predator || !nonEmpty(predator.id) || predatorById.has(predator.id)) {
      throw new TypeError('predator IDs must be non-empty and unique');
    }
    predatorById.set(predator.id, predator);
  }
  for (const creature of creatures) {
    if (!creature || !nonEmpty(creature.id) || creatureById.has(creature.id)) {
      throw new TypeError('creature IDs must be non-empty and unique');
    }
    creatureById.set(creature.id, creature);
  }
  const relationshipById = new Map(relationships.map(item => [item.id, item]));
  const predatorCounts = new Map();
  for (const predator of predators) {
    if (predator.active === true) predatorCounts.set(predator.species_id,
      (predatorCounts.get(predator.species_id) ?? 0) + 1);
  }
  const walls = occluders.map(validateRect);
  const activeTags = new Set(activePuzzleTags);
  const validExisting = existingAssignments.filter(item => {
    const predator = predatorById.get(item.predatorId);
    const prey = creatureById.get(item.targetId);
    const relationship = relationshipById.get(item.relationshipId);
    const predatorSpec = predator && speciesRegistry.get(predator.species_id);
    return predator?.active === true && huntStates[item.predatorId]?.state !== 'cooldown' &&
      prey?.active === true && prey.protected !== true &&
      prey.huntable !== false &&
      (prey.lifecycleState == null || ['active', 'fleeing', 'returned'].includes(prey.lifecycleState)) &&
      relationship?.enabled === true &&
      relationship.predator_species === predator.species_id &&
      relationship.prey_species === prey.species_id &&
      relationship.min_predator_count <= (predatorCounts.get(predator.species_id) ?? 0) &&
      relationship.puzzle_tags.every(tag => activeTags.has(tag)) &&
      predatorSpec?.ecosystem_role === 'predator' &&
      Math.hypot(prey.x - predator.x, prey.y - predator.y) <=
        predatorSpec.perception_radius * targetReleaseMultiplier &&
      !walls.some(rect => segmentIntersectsRect(predator, prey, rect));
  });
  const capacityAssignments = [];
  const retainedCounts = new Map();
  for (const item of [...validExisting].sort((x, y) =>
    compareIds(x.relationshipId, y.relationshipId) || compareIds(x.predatorId, y.predatorId))) {
    const relationship = relationshipById.get(item.relationshipId);
    const count = retainedCounts.get(item.relationshipId) ?? 0;
    if (relationship.max_active_hunts !== null && count >= relationship.max_active_hunts) continue;
    capacityAssignments.push(item);
    retainedCounts.set(item.relationshipId, count + 1);
  }
  const candidates = [];
  for (const predator of predators) {
    if (predator.active !== true || huntStates[predator.id]?.state === 'cooldown') continue;
    const current = capacityAssignments.find(item => item.predatorId === predator.id);
    const claimed = [];
    const activeCounts = Object.fromEntries(relationships.map(relationship => [
      relationship.id,
      capacityAssignments.filter(item => item.relationshipId === relationship.id &&
        item.predatorId !== predator.id).length
    ]));
    for (let attempt = 0; attempt < creatures.length; attempt += 1) {
      const selection = selectPreyTarget({
        predator, creatures, speciesRegistry, relationships, occluders,
        predatorCount: predatorCounts.get(predator.species_id) ?? 1,
        activeHuntsByRelationship: activeCounts, claimedPreyIds: claimed,
        activePuzzleTags, currentTargetId: current?.targetId ?? null, targetReleaseMultiplier,
      });
      if (!selection) break;
      candidates.push({
        predatorId: predator.id, relationshipId: selection.relationshipId,
        targetId: selection.targetId, distanceSquared: selection.distanceSquared,
      });
      claimed.push(selection.targetId);
    }
  }
  const proposedAssignments = assignHuntOwnership({ candidates, existingAssignments: capacityAssignments });
  const activeCounts = new Map();
  const assignments = proposedAssignments.filter(ownership => {
    const relationship = relationshipById.get(ownership.relationshipId);
    const count = activeCounts.get(ownership.relationshipId) ?? 0;
    if (relationship.max_active_hunts !== null && count >= relationship.max_active_hunts) return false;
    activeCounts.set(ownership.relationshipId, count + 1);
    return true;
  });
  const encounters = assignments.map(ownership => {
    const predator = predatorById.get(ownership.predatorId);
    const prey = creatureById.get(ownership.targetId);
    const relationship = relationshipById.get(ownership.relationshipId);
    const hunt = huntStates[ownership.predatorId] ?? {};
    return stepOwnedHunt({
      predator, prey, relationship, ownership, speciesRegistry, bounds, dt,
      hunt, occluders, refuges, ecosystemFields, sourceStates,
    });
  });
  return Object.freeze({
    assignments: Object.freeze(assignments),
    encounters: Object.freeze(encounters),
  });
}


/** Advance the deterministic hunt state machine; lifecycle effects remain caller-owned. */
export function stepHuntState({
  state = 'idle', dt, targetVisible = false, targetReachable = false,
  distance = Infinity, captureRadius, telegraphRemaining = 0,
  unreachableFor = 0, cooldownRemaining = 0,
  telegraphSeconds = 0.6, unreachableGraceSeconds = 1.5, cooldownSeconds = 3,
}) {
  const states = new Set(['idle', 'alert', 'pursuit', 'capture', 'cooldown', 'recover']);
  if (!states.has(state) || !finite(dt) || dt <= 0 || dt > 0.25 ||
      typeof targetVisible !== 'boolean' || typeof targetReachable !== 'boolean' ||
      (!finite(distance) && distance !== Infinity) || distance < 0 || !finite(captureRadius) || captureRadius < 0 ||
      ![telegraphRemaining, unreachableFor, cooldownRemaining, telegraphSeconds,
        unreachableGraceSeconds, cooldownSeconds].every(value => finite(value) && value >= 0)) {
    throw new TypeError('invalid hunt state input');
  }
  let next = state, telegraph = state === 'alert', captureReady = false;
  let nextTelegraph = telegraphRemaining, nextUnreachable = unreachableFor;
  let nextCooldown = cooldownRemaining;
  if (state === 'idle') {
    if (targetVisible && targetReachable) {
      next = 'alert'; nextTelegraph = telegraphSeconds; nextUnreachable = 0;
    }
  } else if (state === 'alert') {
    if (!targetVisible || !targetReachable) {
      next = 'idle'; nextTelegraph = 0;
    } else {
      nextTelegraph = Math.max(0, telegraphRemaining - dt);
      if (nextTelegraph === 0) next = 'pursuit';
    }
  } else if (state === 'pursuit') {
    if (targetVisible && targetReachable) {
      nextUnreachable = 0;
      if (distance <= captureRadius) { next = 'capture'; captureReady = true; }
    } else {
      nextUnreachable = unreachableFor + dt;
      if (nextUnreachable >= unreachableGraceSeconds) next = 'recover';
    }
  } else if (state === 'capture') {
    next = 'cooldown'; nextCooldown = cooldownSeconds;
  } else if (state === 'cooldown') {
    nextCooldown = Math.max(0, cooldownRemaining - dt);
    if (nextCooldown === 0) next = 'idle';
  } else if (state === 'recover') {
    next = 'idle'; nextUnreachable = 0;
  }
  return Object.freeze({ state: next, telegraph: next === 'alert', captureReady,
    telegraphRemaining: nextTelegraph, unreachableFor: nextUnreachable,
    cooldownRemaining: nextCooldown });
}


const LIFECYCLE_OUTCOMES = new Set(['consume', 'scatter', 'drive_off']);
const LIFECYCLE_RECOVERY = new Set(['respawn_at_origin', 'return_to_school', 'remain_absent']);

/**
 * Resolve one authorized capture into an idempotent, caller-applied lifecycle event.
 * This pure helper never mutates actors, rosters, puzzles or persistence.
 */
export function resolveHuntOutcome({
  eventId, relationship, predator, prey, ownership, huntState,
  processedEventIds = [], predatorCooldownSeconds = 0,
}) {
  if (!nonEmpty(eventId) || !Array.isArray(processedEventIds) ||
      processedEventIds.some(id => !nonEmpty(id)) ||
      new Set(processedEventIds).size !== processedEventIds.length ||
      !finite(predatorCooldownSeconds) || predatorCooldownSeconds < 0 ||
      !relationship || !LIFECYCLE_OUTCOMES.has(relationship.outcome) ||
      !LIFECYCLE_RECOVERY.has(relationship.prey_recovery) ||
      !nonEmpty(relationship.id) || !nonEmpty(relationship.predator_species) ||
      !nonEmpty(relationship.prey_species) ||
      (relationship.enabled !== undefined && relationship.enabled !== true) ||
      !predator || !nonEmpty(predator.id) || !prey || !nonEmpty(prey.id) ||
      predator.species_id !== relationship.predator_species ||
      prey.species_id !== relationship.prey_species ||
      !ownership || ownership.predatorId !== predator.id ||
      ownership.relationshipId !== relationship.id || ownership.targetId !== prey.id) {
    throw new TypeError('invalid authorized hunt outcome input');
  }
  if (processedEventIds.includes(eventId)) {
    return Object.freeze({ applied: false, duplicate: true, eventId,
      processedEventIds: Object.freeze([...processedEventIds]) });
  }
  if (huntState !== 'capture' || predator.active !== true || prey.active !== true ||
      prey.protected === true || prey.huntable === false || predator.id === prey.id) {
    throw new TypeError('hunt outcome requires an active authorized capture');
  }
  const lifecycleState = relationship.outcome === 'consume' ? 'consumed' :
    relationship.outcome === 'scatter' ? 'scattered' : 'displaced';
  return Object.freeze({
    applied: true,
    duplicate: false,
    eventId,
    outcome: relationship.outcome,
    preyTransition: Object.freeze({
      id: prey.id,
      active: relationship.outcome !== 'consume',
      lifecycleState,
      recoveryPolicy: relationship.prey_recovery,
    }),
    predatorTransition: Object.freeze({
      id: predator.id,
      state: 'cooldown',
      cooldownSeconds: predatorCooldownSeconds,
    }),
    processedEventIds: Object.freeze([...processedEventIds, eventId]),
  });
}


/**
 * Commit one frame of pure encounter proposals as a single copied-roster transaction.
 * The caller persists the returned roster, hunt states, ownership and event ledger together.
 */
export function commitPredatorPreyFrame({
  frame, roster, relationships, speciesRegistry, huntStates = {}, processedEventIds = [],
  eventPrefix, tickId,
}) {
  if (!frame || !Array.isArray(frame.assignments) || !Array.isArray(frame.encounters) ||
      !Array.isArray(roster) || roster.length > 256 ||
      roster.some(actor => !actor || typeof actor.id !== 'string' || !actor.id || typeof actor.active !== 'boolean') ||
      new Set(roster.map(actor => actor.id)).size !== roster.length ||
      !Array.isArray(relationships) || new Set(relationships.map(item => item?.id)).size !== relationships.length ||
      !(speciesRegistry instanceof Map) || !Array.isArray(processedEventIds) ||
      processedEventIds.length > 512 || processedEventIds.some(id => typeof id !== 'string' || !id) ||
      new Set(processedEventIds).size !== processedEventIds.length ||
      !eventPrefix || typeof eventPrefix !== 'string' ||
      !(typeof tickId === 'string' || (Number.isSafeInteger(tickId) && tickId >= 0))) {
    throw new TypeError('invalid predator-prey frame commit input');
  }
  const relationshipById = new Map(relationships.map(item => [item.id, item]));
  const nextHuntStates = { ...huntStates };
  let nextRoster = roster.map(actor => ({ ...actor }));
  let ledger = [...processedEventIds];
  const outcomes = [];
  const completedPredators = new Set();
  const actorById = new Map(nextRoster.map(actor => [actor.id, actor]));
  for (const encounter of frame.encounters) {
    const { ownership, hunt, predatorMovement, preyMovement } = encounter;
    if (!ownership || !actorById.has(ownership.predatorId) || !actorById.has(ownership.targetId)) {
      throw new TypeError('frame encounter actors must exist in the committed roster');
    }
    nextHuntStates[ownership.predatorId] = hunt;
    for (const [id, movement] of [[ownership.predatorId, predatorMovement], [ownership.targetId, preyMovement]]) {
      if (!movement) continue;
      const actor = actorById.get(id);
      Object.assign(actor, { x: movement.x, y: movement.y, vx: movement.vx, vy: movement.vy, heading: movement.heading });
    }
    if (!hunt?.captureReady) continue;
    const predator = actorById.get(ownership.predatorId);
    const prey = actorById.get(ownership.targetId);
    const relationship = relationshipById.get(ownership.relationshipId);
    if (!relationship) throw new TypeError('frame encounter relationship is not authored');
    const eventId = `${eventPrefix}:${tickId}:${predator.id}:${prey.id}`;
    const predatorSpecies = speciesRegistry.get(predator.species_id);
    if (!predatorSpecies) throw new TypeError('capture predator species is not registered');
    const cooldown = relationship.cooldown_seconds ?? predatorSpecies.cooldown_seconds;
    const outcome = resolveHuntOutcome({
      eventId, relationship, predator, prey, ownership, huntState: 'capture',
      processedEventIds: ledger, predatorCooldownSeconds: cooldown,
    });
    if (!outcome.applied) continue;
    const transition = applyHuntOutcomeToRoster({
      roster: nextRoster, outcome, processedEventIds: ledger,
    });
    if (!transition.applied) throw new TypeError('capture roster transaction was not applied');
    nextRoster = transition.roster.map(actor => ({ ...actor }));
    ledger = [...transition.processedEventIds];
    nextHuntStates[predator.id] = { state: 'cooldown', cooldownRemaining: cooldown };
    completedPredators.add(predator.id);
    outcomes.push(outcome);
  }
  const assignments = frame.assignments.filter(item => !completedPredators.has(item.predatorId));
  return Object.freeze({
    roster: Object.freeze(nextRoster.map(actor => Object.freeze(actor))),
    assignments: Object.freeze(assignments),
    huntStates: Object.freeze(nextHuntStates),
    processedEventIds: Object.freeze(ledger),
    outcomes: Object.freeze(outcomes),
  });
}

/**
 * Advance deterministic school scatter/reform intent timers.
 * This reports formation intent only; callers own movement and roster mutation.
 */
export function stepSchoolScatterReform({
  state = 'schooling', dt, threatPresent = false,
  scatterRemaining = 0, reformRemaining = 0,
  scatterSeconds = 1.5, reformSeconds = 1,
}) {
  const states = new Set(['schooling', 'scattered', 'reforming']);
  const timers = [scatterRemaining, reformRemaining, scatterSeconds, reformSeconds];
  if (!states.has(state) || !finite(dt) || dt <= 0 || dt > 0.25 ||
      typeof threatPresent !== 'boolean' ||
      !timers.every(value => finite(value) && value >= 0 && value <= 10)) {
    throw new TypeError('invalid school scatter/reform input');
  }

  let nextState = state;
  let nextScatter = scatterRemaining;
  let nextReform = reformRemaining;
  if (state === 'schooling') {
    if (threatPresent) {
      nextState = 'scattered';
      nextScatter = scatterSeconds;
      nextReform = 0;
    } else {
      nextScatter = 0;
      nextReform = 0;
    }
  } else if (state === 'scattered') {
    if (threatPresent) {
      nextScatter = Math.max(scatterRemaining, scatterSeconds);
      nextReform = 0;
    } else {
      nextScatter = Math.max(0, scatterRemaining - dt);
      if (nextScatter === 0) {
        nextState = 'reforming';
        nextReform = reformSeconds;
      }
    }
  } else if (threatPresent) {
    nextState = 'scattered';
    nextScatter = scatterSeconds;
    nextReform = 0;
  } else {
    nextReform = Math.max(0, reformRemaining - dt);
    if (nextReform === 0) nextState = 'schooling';
  }

  return Object.freeze({ state: nextState, scatterRemaining: nextScatter,
    reformRemaining: nextReform });
}


/**
 * Assign authored safe destinations to school members deterministically.
 * Members are ordered by stable ID; safe points are ordered farthest from the
 * threat first, then by stable point ID. This is a pure planning primitive.
 */
export function planSchoolScatterDestinations({ members, safePoints, threat }) {
  const validPoint = point => point && typeof point === 'object' &&
    nonEmpty(point.id) && finite(point.x) && finite(point.y);
  const validId = id => typeof id === 'string' && /^[a-z0-9][a-z0-9._:-]{0,63}$/.test(id);
  if (!Array.isArray(members) || members.length > 32 ||
      !Array.isArray(safePoints) || safePoints.length > 64 ||
      safePoints.length < members.length || !threat || !finite(threat.x) || !finite(threat.y) ||
      members.some(member => !validPoint(member) || !validId(member.id)) ||
      safePoints.some(point => !validPoint(point) || !validId(point.id)) ||
      new Set(members.map(member => member.id)).size !== members.length ||
      new Set(safePoints.map(point => point.id)).size !== safePoints.length) {
    throw new TypeError('invalid school scatter destination input');
  }
  const orderedMembers = [...members].sort((a, b) => compareIds(a.id, b.id));
  const orderedPoints = [...safePoints].sort((a, b) => {
    const adx = a.x - threat.x, ady = a.y - threat.y;
    const bdx = b.x - threat.x, bdy = b.y - threat.y;
    return (bdx * bdx + bdy * bdy) - (adx * adx + ady * ady) ||
      compareIds(a.id, b.id);
  });
  return orderedMembers.map((member, index) => Object.freeze({
    memberId: member.id, destinationId: orderedPoints[index].id,
    x: orderedPoints[index].x, y: orderedPoints[index].y
  }));
}

/** Move one school member toward its assigned point with bounded, axis-resolved collision. */
export function stepSchoolMemberMovement({ member, target, bounds, dt, speed, obstacles = [] }) {
  const validActor = item => item && typeof item === 'object' &&
    nonEmpty(item.id) && finite(item.x) && finite(item.y);
  if (!validActor(member) || !target || !finite(target.x) || !finite(target.y) ||
      !Array.isArray(bounds) || bounds.length !== 4 || !bounds.every(finite) ||
      bounds[0] > bounds[2] || bounds[1] > bounds[3] ||
      member.x < bounds[0] || member.x > bounds[2] ||
      member.y < bounds[1] || member.y > bounds[3] ||
      !finite(dt) || dt <= 0 || dt > 0.25 || !finite(speed) || speed < 0 || speed > 260 ||
      !Array.isArray(obstacles) || obstacles.length > 32 ||
      obstacles.some(rect => !Array.isArray(rect) || rect.length !== 4 ||
        !rect.every(finite) || rect[2] <= 0 || rect[3] <= 0)) {
    throw new TypeError('invalid school member movement input');
  }
  const dx = target.x - member.x, dy = target.y - member.y;
  const distanceToTarget = Math.hypot(dx, dy);
  const travel = Math.min(distanceToTarget, speed * dt);
  if (distanceToTarget === 0 || travel === 0) {
    return { x: member.x, y: member.y, vx: 0, vy: 0, arrived: distanceToTarget <= 0.5 };
  }
  const desiredX = member.x + dx / distanceToTarget * travel;
  const desiredY = member.y + dy / distanceToTarget * travel;
  const xBlocked = obstacles.some(rect => segmentIntersectsRect(
    member, { x: desiredX, y: member.y }, rect));
  const x = Math.max(bounds[0], Math.min(bounds[2], xBlocked ? member.x : desiredX));
  const yBlocked = obstacles.some(rect => segmentIntersectsRect(
    { x, y: member.y }, { x, y: desiredY }, rect));
  const y = Math.max(bounds[1], Math.min(bounds[3], yBlocked ? member.y : desiredY));
  return {
    x, y, vx: (x - member.x) / dt, vy: (y - member.y) / dt,
    arrived: Math.hypot(target.x - x, target.y - y) <= 0.5
  };
}


const ROSTER_LIFECYCLE_STATES = new Set([
  'active', 'fleeing', 'in-refuge', 'consumed', 'scattered', 'displaced',
  'recovering', 'returned'
]);

/**
 * Atomically apply one resolved hunt event to a stable-ID creature roster.
 * Returns a new roster; inputs are never mutated. Duplicate event IDs are no-ops.
 */
/**
 * Advance a prey actor through its authored post-hunt recovery policy.
 * A recovery target is supplied by the owning puzzle, never inferred from live coordinates.
 */
export function stepPreyRecoveryGrace({ actor, dt, duration = 1.5 }) {
  if (!actor || typeof actor !== 'object' || !finite(dt) || dt < 0 || dt > 0.25 ||
      !finite(duration) || duration <= 0 || duration > 5) {
    throw new TypeError('invalid prey recovery grace input');
  }
  if (actor.lifecycleState !== 'returned' || actor.huntable !== false) {
    return Object.freeze({ ...actor });
  }
  if (!finite(actor.recoveryGraceRemaining) ||
      actor.recoveryGraceRemaining <= 0 || actor.recoveryGraceRemaining > duration) {
    throw new TypeError('invalid returned prey grace timer');
  }
  const remaining = Math.max(0, actor.recoveryGraceRemaining - dt);
  if (remaining <= 1e-9) {
    const nextActor = { ...actor, huntable: true };
    delete nextActor.recoveryGraceRemaining;
    return Object.freeze(nextActor);
  }
  return Object.freeze({ ...actor, recoveryGraceRemaining: remaining });
}

export function stepPreyLifecycleRecovery({ actor, target, bounds, dt, speed = 90, obstacles = [] }) {
  const recoverable = new Set(['consumed', 'scattered', 'displaced', 'recovering']);
  if (!actor || typeof actor !== 'object' || typeof actor.id !== 'string' ||
      typeof actor.active !== 'boolean' || !finite(actor.x) || !finite(actor.y) ||
      !recoverable.has(actor.lifecycleState) ||
      !LIFECYCLE_RECOVERY.has(actor.recoveryPolicy)) {
    throw new TypeError('invalid prey lifecycle recovery actor');
  }
  if (actor.recoveryPolicy === 'remain_absent') {
    return Object.freeze({ actor: Object.freeze({ ...actor }), recovered: false, absent: true });
  }
  if (!target || !finite(target.x) || !finite(target.y)) {
    throw new TypeError('prey recovery requires an authored target');
  }
  const movement = stepSchoolMemberMovement({
    member: actor, target, bounds, dt, speed, obstacles
  });
  const nextActor = {
    ...actor, x: movement.x, y: movement.y, vx: movement.vx, vy: movement.vy,
    active: movement.arrived, lifecycleState: movement.arrived ? 'returned' : 'recovering'
  };
  return Object.freeze({
    actor: Object.freeze(nextActor), movement: Object.freeze(movement),
    recovered: movement.arrived, absent: false
  });
}

export function applyHuntOutcomeToRoster({ roster, outcome, processedEventIds = [] }) {
  const validId = id => typeof id === 'string' && /^[a-z0-9][a-z0-9._:-]{0,63}$/.test(id);
  if (!Array.isArray(roster) || roster.length > 256 ||
      roster.some(actor => !actor || typeof actor !== 'object' || !validId(actor.id) ||
        typeof actor.active !== 'boolean' ||
        (actor.lifecycleState != null && !ROSTER_LIFECYCLE_STATES.has(actor.lifecycleState))) ||
      new Set(roster.map(actor => actor.id)).size !== roster.length ||
      !Array.isArray(processedEventIds) || processedEventIds.length > 4096 ||
      processedEventIds.some(id => !nonEmpty(id)) ||
      new Set(processedEventIds).size !== processedEventIds.length ||
      !outcome || typeof outcome !== 'object' || !nonEmpty(outcome.eventId)) {
    throw new TypeError('invalid creature roster lifecycle input');
  }
  if (processedEventIds.includes(outcome.eventId)) {
    return Object.freeze({ applied: false, duplicate: true,
      roster: Object.freeze(roster.map(actor => Object.freeze({ ...actor }))),
      processedEventIds: Object.freeze([...processedEventIds]) });
  }
  const prey = outcome.preyTransition, predator = outcome.predatorTransition;
  if (outcome.applied !== true || outcome.duplicate !== false ||
      !prey || !predator || !validId(prey.id) || !validId(predator.id) ||
      prey.id === predator.id || !ROSTER_LIFECYCLE_STATES.has(prey.lifecycleState) ||
      typeof prey.active !== 'boolean' || !LIFECYCLE_RECOVERY.has(prey.recoveryPolicy) ||
      (prey.lifecycleState === 'consumed') !== (prey.active === false) ||
      predator.state !== 'cooldown' || !finite(predator.cooldownSeconds) ||
      predator.cooldownSeconds < 0 || predator.cooldownSeconds > 60) {
    throw new TypeError('invalid resolved hunt lifecycle event');
  }
  const preyIndex = roster.findIndex(actor => actor.id === prey.id);
  const predatorIndex = roster.findIndex(actor => actor.id === predator.id);
  if (preyIndex < 0 || predatorIndex < 0 ||
      roster[preyIndex].active !== true || roster[predatorIndex].active !== true) {
    throw new TypeError('hunt lifecycle actors must exist and be active in roster');
  }
  const nextRoster = roster.map(actor => ({ ...actor }));
  nextRoster[preyIndex] = { ...nextRoster[preyIndex], active: prey.active,
    lifecycleState: prey.lifecycleState, recoveryPolicy: prey.recoveryPolicy };
  nextRoster[predatorIndex] = { ...nextRoster[predatorIndex], huntState: 'cooldown',
    cooldownRemaining: predator.cooldownSeconds };
  return Object.freeze({ applied: true, duplicate: false,
    roster: Object.freeze(nextRoster.map(actor => Object.freeze(actor))),
    processedEventIds: Object.freeze([...processedEventIds, outcome.eventId]) });
}
