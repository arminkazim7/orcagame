import { PuzzleSystem } from './PuzzleSystem.js';
import { LightBeamSystem } from './LightBeamSystem.js';

export const DEFAULT_PUZZLE_SOLVER_LIMITS = Object.freeze({
  maxStates: 50000,
  maxDepth: 64,
  maxPushFrames: 120,
  maxWaitMs: 8000
});

const CALL_ACTIONS = Object.freeze({
  whistle: 'callWhistle',
  pulse: 'callPulse',
  contact: 'callContact'
});
const INTERACTABLE_TYPES = new Set(['activate', 'toggle', 'rotate', 'polarity', 'move']);

function cloneRuntimeValue(value, seen = new WeakMap()) {
  if (value === null || typeof value !== 'object') return value;
  if (seen.has(value)) return seen.get(value);
  if (value instanceof Map) {
    const copy = new Map();
    seen.set(value, copy);
    for (const [key, entry] of value) copy.set(cloneRuntimeValue(key, seen), cloneRuntimeValue(entry, seen));
    return copy;
  }
  if (value instanceof Set) {
    const copy = new Set();
    seen.set(value, copy);
    for (const entry of value) copy.add(cloneRuntimeValue(entry, seen));
    return copy;
  }
  if (Array.isArray(value)) {
    const copy = [];
    seen.set(value, copy);
    for (const entry of value) copy.push(cloneRuntimeValue(entry, seen));
    return copy;
  }
  const copy = Object.create(Object.getPrototypeOf(value));
  seen.set(value, copy);
  for (const key of Reflect.ownKeys(value)) {
    copy[key] = cloneRuntimeValue(value[key], seen);
  }
  return copy;
}

function clonePuzzleSystem(source) {
  // Construct normally so PuzzleSystem's private-method brand remains valid,
  // then copy its public runtime state while preserving shared Map references.
  const copy = new PuzzleSystem();
  const seen = new WeakMap();
  for (const key of Object.keys(source)) {
    // Puzzle definitions are read-only inputs; sharing them avoids cloning the
    // large authored catalogue for every expanded search state.
    copy[key] = key === 'config' ? source[key] : cloneRuntimeValue(source[key], seen);
  }
  copy.events = null;
  return copy;
}

function sortedEntries(map) {
  return [...(map ?? new Map()).entries()]
    .sort(([left], [right]) => String(left).localeCompare(String(right)));
}

function rounded(value) {
  return Number.isFinite(value) ? Math.round(value * 1000) / 1000 : value;
}

function getDevicePosition(puzzle, device) {
  return puzzle.objectPositions.get(device.id) ??
    device.stops?.[puzzle.states.get(device.id)] ??
    { x: device.x, y: device.y };
}

function getActor(puzzle) {
  if (!puzzle.__solverPlayer) {
    puzzle.__solverPlayer = {
      x: 0, y: 0, vx: 0, vy: 0, width: 30, height: 24,
      alive: true, facing: 1, projectiles: { items: [] }
    };
  }
  const controls = {
    interact: false, sonar: false, callWhistle: false, callPulse: false, callContact: false,
    isDown(action) { return this[action] === true; }
  };
  return {
    actor: { index: 0, player: puzzle.__solverPlayer, input: controls },
    controls
  };
}

function moveActorTo(puzzle, player, position) {
  player.x = position.x - player.width / 2;
  player.y = position.y - player.height / 2;
  player.vx = 0;
  player.vy = 0;
  player.projectiles.items = [];
}

function syncLightReceivers(puzzle, lightBeams) {
  const result = lightBeams.update(puzzle.states);
  let changed = false;
  for (const receiver of result.receivers) {
    const previous = puzzle.states.get(receiver.id);
    puzzle.setExternalState(receiver.id, receiver.active);
    if (previous !== receiver.active) changed = true;
  }
  return changed;
}

function createLightBeams(puzzle, collisionRects) {
  const beams = new LightBeamSystem();
  beams.configure(puzzle.config?.lightNetwork ?? null, collisionRects);
  syncLightReceivers(puzzle, beams);
  return beams;
}

function advance(puzzle, lightBeams, actor, dt, collisionRects) {
  puzzle.update(dt, [actor], null, [], collisionRects);
  syncLightReceivers(puzzle, lightBeams);
}

function releaseControls(puzzle, lightBeams, actor, controls, collisionRects) {
  for (const key of Object.keys(CALL_ACTIONS)) controls[CALL_ACTIONS[key]] = false;
  controls.interact = false;
  controls.sonar = false;
  advance(puzzle, lightBeams, actor, 0, collisionRects);
}

function addCondition(conditions, id, value) {
  if (!id) return false;
  if (conditions.has(id)) return conditions.get(id) === value;
  conditions.set(id, value);
  return true;
}

function linkedObjects(plate) {
  return plate.linkedObjects ?? (plate.linkedObject ? [plate.linkedObject] : []);
}

function stopOverlapsPlate(object, stop, plate) {
  const plateWidth = plate.w ?? 84;
  const plateHeight = plate.h ?? 28;
  const objectWidth = object.w ?? 48;
  const objectHeight = object.h ?? 38;
  return stop.x + objectWidth / 2 > plate.x - plateWidth / 2 &&
    stop.x - objectWidth / 2 < plate.x + plateWidth / 2 &&
    stop.y + objectHeight / 2 > plate.y - plateHeight / 2 &&
    stop.y - objectHeight / 2 < plate.y + plateHeight / 2;
}

function buildGoalConditions(config) {
  const devices = new Map((config.devices ?? []).map(device => [device.id, device]));
  const conditions = new Map();
  const pending = [];
  for (const requirement of config.required ?? []) {
    if (addCondition(conditions, requirement.deviceId, requirement.value)) pending.push(requirement.deviceId);
  }
  const requiredLightReceiver = [...conditions].some(([id, value]) =>
    value === true && devices.get(id)?.type === 'receiver' && devices.get(id)?.external === true);
  if (requiredLightReceiver) {
    for (const mirror of config.lightNetwork?.mirrors ?? []) {
      const mirrorDevice = devices.get(mirror.deviceId);
      if (!mirrorDevice) continue;
      for (const requirement of mirrorDevice.requiresDevices ?? []) {
        if (addCondition(conditions, requirement.deviceId, requirement.value)) pending.push(requirement.deviceId);
      }
      if (mirrorDevice.requiresSequence) {
        for (const sequenceId of config.sequence ?? []) {
          if (addCondition(conditions, sequenceId, true)) pending.push(sequenceId);
        }
      }
    }
  }
  const visit = new Set();
  while (pending.length) {
    const id = pending.shift();
    if (visit.has(id)) continue;
    visit.add(id);
    const device = devices.get(id);
    if (!device) continue;

    for (const requirement of device.requiresDevices ?? []) {
      if (addCondition(conditions, requirement.deviceId, requirement.value)) pending.push(requirement.deviceId);
    }
    if (device.requiresSequence || (config.sequence ?? []).includes(id)) {
      for (const sequenceId of config.sequence ?? []) {
        if (addCondition(conditions, sequenceId, true)) pending.push(sequenceId);
      }
    }
    if (device.type === 'plate') {
      for (const objectId of linkedObjects(device)) {
        const object = devices.get(objectId);
        if (!object?.pushable) continue;
        const matchingStop = (object.stops ?? []).findIndex(stop => stopOverlapsPlate(object, stop, device));
        const target = matchingStop >= 0 ? matchingStop : (object.target ?? ((object.stops?.length ?? 2) - 1));
        if (addCondition(conditions, objectId, target)) pending.push(objectId);
      }
    }
    for (const group of config.cooperativeGroups ?? []) {
      if (group.outputDeviceId !== id || !group.soloFallbackDeviceId) continue;
      if (addCondition(conditions, group.soloFallbackDeviceId, true)) pending.push(group.soloFallbackDeviceId);
    }
    for (const gate of config.harmonyGates ?? []) {
      if (gate.outputDeviceId !== id || !gate.soloFallbackDeviceId) continue;
      if (addCondition(conditions, gate.soloFallbackDeviceId, true)) pending.push(gate.soloFallbackDeviceId);
    }
  }
  return conditions;
}

function runtimeKey(puzzle) {
  const snapshot = puzzle.serialize();
  const schools = (puzzle.schools ?? []).map(school => ({
    id: school.id, x: rounded(school.x), y: rounded(school.y),
    lureSatisfied: school.lureSatisfied === true,
    callFollowMs: rounded(school.callFollowMs ?? 0),
    callOwnerIndex: school.callOwnerIndex ?? null,
    followingCall: school.followingCall === true
  }));
  const companions = (puzzle.companions ?? []).map(companion => ({
    id: companion.id, x: rounded(companion.x), y: rounded(companion.y),
    mode: companion.mode, taskIndex: companion.taskIndex,
    ownerIndex: companion.ownerIndex ?? 0
  }));
  const elapsed = puzzle.elapsedMs ?? 0;
  const pressureCooldowns = sortedEntries(puzzle.pressureCooldowns).map(([id, last]) => {
    const emitter = (puzzle.pressureEmitters ?? []).find(item => item.id === id);
    return [id, rounded(Math.max(0, (emitter?.cooldownMs ?? 900) - (elapsed - last)))];
  });
  const solverPlayer = puzzle.__solverPlayer;
  const actorPositionMatters = (puzzle.devices ?? []).some(device =>
    device.type === 'plate' && device.acceptPlayer === true) ||
    (puzzle.schools ?? []).length > 0 || (puzzle.companions ?? []).length > 0;
  const callPlayerPosition = actorPositionMatters && solverPlayer ? [
    rounded(solverPlayer.x ?? 0), rounded(solverPlayer.y ?? 0),
    rounded(solverPlayer.vx ?? 0), rounded(solverPlayer.vy ?? 0)
  ] : null;
  const thermalExposure = sortedEntries(puzzle.thermalExposure).map(([id, value]) => [
    id, rounded(value.elapsedMs ?? 0), value.warned === true
  ]);
  return JSON.stringify({
    snapshot,
    schools,
    companions,
    callPlayerPosition,
    thermalExposure,
    callCooldowns: sortedEntries(puzzle.callCooldowns).map(([id, value]) => [id, rounded(value)]),
    callResponseCooldowns: sortedEntries(puzzle.callResponseCooldowns).map(([id, value]) => [id, rounded(value)]),
    harmonyCallHistory: (puzzle.harmonyCallHistory ?? []).map(item => [
      item.playerIndex, item.call, rounded(elapsed - item.atMs)
    ]),
    pressureCooldowns,
    pressureWarnings: sortedEntries(puzzle.pressureWarnings).map(([id, value]) => [id, rounded(value)]),
    pressurePulseMs: sortedEntries(puzzle.pressurePulseMs).map(([id, value]) => [id, rounded(value)]),
    waterObjectVelocities: sortedEntries(puzzle.waterObjectVelocities).map(([id, value]) =>
      [id, rounded(value.x), rounded(value.y)]),
    pressureObjectVelocities: sortedEntries(puzzle.pressureObjectVelocities).map(([id, value]) =>
      [id, rounded(value.x), rounded(value.y)]),
    iceFloeMotion: sortedEntries(puzzle.iceFloeMotion).map(([id, value]) =>
      [id, rounded(value.vx), rounded(value.vy), rounded(value.angularVelocity), rounded(value.angle)]),
    hiddenReveal: (puzzle.devices ?? []).filter(device => device.hidden).map(device =>
      [device.id, rounded(device.revealMs ?? 0)])
  });
}

function heuristic(puzzle, conditions) {
  let missing = 0;
  for (const [id, value] of conditions) {
    if (puzzle.states.get(id) !== value) missing += 1;
  }
  return missing;
}

function createActionCandidates(puzzle, conditions, config, options) {
  const candidates = [];
  const devices = puzzle.devices;
  const deviceById = puzzle.deviceById;
  const requiredLightReceiver = [...conditions].some(([id, value]) =>
    value === true && deviceById.get(id)?.type === 'receiver' && deviceById.get(id)?.external === true);
  const supportMirrors = requiredLightReceiver
    ? new Set((config.lightNetwork?.mirrors ?? []).map(mirror => mirror.deviceId))
    : new Set();
  for (const device of devices) {
    if (!conditions.has(device.id) && !supportMirrors.has(device.id)) continue;
    const state = puzzle.states.get(device.id);
    const target = conditions.get(device.id);
    if (device.type === 'plate') {
      if (device.acceptPlayer === true && state !== target) {
        candidates.push({ type: 'stand', deviceId: device.id });
      }
      continue;
    }
    if (device.external) continue;
    if (device.shootable === true) {
      if (state !== target && target === true) candidates.push({ type: 'seedshot', deviceId: device.id });
      continue;
    }
    if (device.listensTo?.length) {
      if (state === target) continue;
      for (const call of device.listensTo) candidates.push({ type: 'call', deviceId: device.id, call });
      continue;
    }
    if (device.pushable) {
      if (!Array.isArray(device.stops)) continue;
      const targetStates = new Set();
      if (conditions.has(device.id) && Number.isInteger(target)) targetStates.add(target);
      for (const plate of devices) {
        if (plate.type !== 'plate' || plate.latch !== true ||
            conditions.get(plate.id) !== true || puzzle.states.get(plate.id) === true ||
            !linkedObjects(plate).includes(device.id)) continue;
        const stopIndex = device.stops.findIndex(stop => stopOverlapsPlate(device, stop, plate));
        if (stopIndex >= 0) targetStates.add(stopIndex);
      }
      for (const targetState of targetStates) {
        if (state !== targetState) candidates.push({ type: 'push', deviceId: device.id, targetState });
      }
      continue;
    }
    if (!INTERACTABLE_TYPES.has(device.type) || (conditions.has(device.id) && state === target)) continue;
    candidates.push({ type: 'interact', deviceId: device.id });
  }

  const needsCreatureWait = (config.devices ?? []).some(device =>
    device.type === 'plate' && device.acceptCreatures === true) ||
    (config.schools ?? []).some(school => school.lureDeviceId && conditions.has(school.lureDeviceId));
  if (needsCreatureWait) {
    candidates.push({ type: 'wait', durationMs: 1000 });
    for (const school of puzzle.schools ?? []) {
      if (!school.listensTo?.length) continue;
      for (const call of school.listensTo) {
        candidates.push({ type: 'call', targetType: 'school', targetId: school.id, call });
      }
    }
  }
  const requiredPushableOutstanding = puzzle.devices.some(device =>
    (device.pushable && conditions.has(device.id) &&
      puzzle.states.get(device.id) !== conditions.get(device.id)) ||
    (device.type === 'plate' && device.latch === true && conditions.get(device.id) === true &&
      puzzle.states.get(device.id) !== true && linkedObjects(device).length > 0));
  if (requiredPushableOutstanding) candidates.push({ type: 'wait', durationMs: 100 });

  const timedTransitions = [
    ...(puzzle.shootableTimers ?? new Map()).values(),
    ...(puzzle.callCooldowns ?? new Map()).values(),
    ...(puzzle.callResponseCooldowns ?? new Map()).values(),
    ...(puzzle.pressureWarnings ?? new Map()).values()
  ].filter(value => Number.isFinite(value) && value > 0);
  for (const [id, last] of puzzle.pressureCooldowns ?? []) {
    const emitter = (puzzle.pressureEmitters ?? []).find(item => item.id === id);
    const remaining = (emitter?.cooldownMs ?? 900) - ((puzzle.elapsedMs ?? 0) - last);
    if (remaining > 0) timedTransitions.push(remaining);
  }
  const nextTimedTransition = Math.min(...timedTransitions);
  if (Number.isFinite(nextTimedTransition)) {
    candidates.push({ type: 'wait', durationMs: Math.max(1, Math.min(options.maxWaitMs, nextTimedTransition)) });
  }
  if ((puzzle.waterObjectVelocities?.size ?? 0) > 0 ||
      (puzzle.pressureObjectVelocities?.size ?? 0) > 0 ||
      (puzzle.iceFloeMotion?.size ?? 0) > 0) {
    candidates.push({ type: 'wait', durationMs: 100 });
  }

  for (const phase of config.phases ?? []) {
    const time = puzzle.phaseTimes.get(phase.id) ?? 0;
    let boundary = time < phase.activeMs ? phase.activeMs : phase.periodMs;
    let durationMs = boundary - time;
    if (durationMs < 1) durationMs = phase.periodMs - time;
    durationMs = Math.max(1, Math.min(options.maxWaitMs, durationMs));
    candidates.push({ type: 'wait', durationMs: rounded(durationMs) });
  }
  return candidates;
}

function simulateFrames(puzzle, lightBeams, actor, controls, durationMs, collisionRects) {
  let remaining = durationMs;
  while (remaining > 0.0001) {
    const dt = Math.min(0.1, remaining / 1000);
    advance(puzzle, lightBeams, actor, dt, collisionRects);
    remaining -= dt * 1000;
  }
}

function simulateAction(source, action, options) {
  const puzzle = clonePuzzleSystem(source);
  const lightBeams = createLightBeams(puzzle, options.collisionRects);
  const { actor, controls } = getActor(puzzle);
  releaseControls(puzzle, lightBeams, actor, controls, options.collisionRects);

  const device = action.deviceId
    ? puzzle.deviceById.get(action.deviceId)
    : null;
  if (action.deviceId && !device) return null;

  if (action.type === 'wait') {
    simulateFrames(puzzle, lightBeams, actor, controls, action.durationMs, options.collisionRects);
    return puzzle;
  }

  if (action.type === 'stand') {
    moveActorTo(puzzle, actor.player, getDevicePosition(puzzle, device));
    const durationMs = Math.max(100, device.holdMs ?? 0);
    simulateFrames(puzzle, lightBeams, actor, controls, durationMs, options.collisionRects);
    return puzzle;
  }

  if (action.type === 'push') {
    const target = device.stops[action.targetState];
    let position = puzzle.objectPositions.get(device.id);
    if (!target || !position) return null;
    const objectWidth = device.w ?? 48;
    const objectHeight = device.h ?? 38;
    for (let frame = 0; frame < options.maxPushFrames; frame += 1) {
      position = puzzle.objectPositions.get(device.id);
      if (puzzle.states.get(device.id) === action.targetState) break;
      const dx = target.x - position.x;
      const dy = target.y - position.y;
      if (Math.hypot(dx, dy) <= (device.snapRadius ?? 34)) break;
      if (Math.abs(dx) >= Math.abs(dy)) {
        const direction = Math.sign(dx);
        actor.player.x = position.x - direction * (objectWidth / 2 + actor.player.width - 4);
        actor.player.y = position.y - actor.player.height / 2;
        actor.player.vx = direction * 300;
        actor.player.vy = 0;
      } else {
        const direction = Math.sign(dy);
        actor.player.x = position.x - actor.player.width / 2;
        actor.player.y = position.y - direction * (objectHeight / 2 + actor.player.height - 4);
        actor.player.vx = 0;
        actor.player.vy = direction * 260;
      }
      advance(puzzle, lightBeams, actor, 0.1, options.collisionRects);
    }
    actor.player.vx = 0;
    actor.player.vy = 0;
    const linkedPlates = puzzle.devices.filter(plate =>
      plate.type === 'plate' && linkedObjects(plate).includes(device.id));
    const holdMs = linkedPlates.reduce((max, plate) => Math.max(max, plate.holdMs ?? 0), 0);
    if (holdMs > 0) simulateFrames(puzzle, lightBeams, actor, controls, holdMs + 100, options.collisionRects);
    return puzzle;
  }

  const position = action.targetType === 'school'
    ? puzzle.schools.find(school => school.id === action.targetId)
    : getDevicePosition(puzzle, device);
  if (!position) return null;
  moveActorTo(puzzle, actor.player, position);

  if (action.type === 'call') {
    controls[CALL_ACTIONS[action.call]] = true;
    advance(puzzle, lightBeams, actor, 1 / 60, options.collisionRects);
    controls[CALL_ACTIONS[action.call]] = false;
    return puzzle;
  }

  if (action.type === 'seedshot') {
    if (device.hidden && (device.revealMs ?? 0) <= 0) {
      controls.sonar = true;
      advance(puzzle, lightBeams, actor, 1 / 60, options.collisionRects);
      controls.sonar = false;
    }
    const target = getDevicePosition(puzzle, device);
    actor.player.projectiles.items = [{
      x: target.x, y: target.y, prevX: target.x, prevY: target.y,
      radius: 2, alive: true
    }];
    advance(puzzle, lightBeams, actor, 1 / 60, options.collisionRects);
    actor.player.projectiles.items = [];
    return puzzle;
  }

  if (action.type === 'interact') {
    if (device.hidden && (device.revealMs ?? 0) <= 0) {
      controls.sonar = true;
      advance(puzzle, lightBeams, actor, 1 / 60, options.collisionRects);
      controls.sonar = false;
      advance(puzzle, lightBeams, actor, 0, options.collisionRects);
    }
    controls.interact = true;
    advance(puzzle, lightBeams, actor, 1 / 60, options.collisionRects);
    controls.interact = false;
    return puzzle;
  }
  return null;
}

function nextPhaseWait(puzzle, config, maxWaitMs) {
  let shortest = Infinity;
  for (const phase of config.phases ?? []) {
    const current = puzzle.phaseTimes.get(phase.id) ?? 0;
    const boundary = current < phase.activeMs ? phase.activeMs : phase.periodMs;
    let distance = boundary - current;
    if (distance < 1) distance = phase.periodMs - current;
    if (distance > 0) shortest = Math.min(shortest, distance);
  }
  return Number.isFinite(shortest) ? Math.max(1, Math.min(maxWaitMs, shortest)) : null;
}

class MinHeap {
  constructor() { this.items = []; }
  get size() { return this.items.length; }
  push(item) {
    const items = this.items;
    items.push(item);
    let index = items.length - 1;
    while (index > 0) {
      const parent = Math.floor((index - 1) / 2);
      if (items[parent].score <= item.score) break;
      items[index] = items[parent];
      index = parent;
    }
    items[index] = item;
  }
  pop() {
    const items = this.items;
    if (!items.length) return null;
    const first = items[0];
    const last = items.pop();
    if (items.length) {
      let index = 0;
      while (true) {
        const left = index * 2 + 1, right = left + 1;
        if (left >= items.length) break;
        const child = right < items.length && items[right].score < items[left].score ? right : left;
        if (items[child].score >= last.score) break;
        items[index] = items[child];
        index = child;
      }
      items[index] = last;
    }
    return first;
  }
}

function buildRuntime(config, options) {
  const puzzle = new PuzzleSystem();
  puzzle.start(config);
  puzzle.__solverPlayer = {
    x: 0, y: 0, vx: 0, vy: 0, width: 30, height: 24,
    alive: true, facing: 1, projectiles: { items: [] }
  };
  createLightBeams(puzzle, options.collisionRects);
  return puzzle;
}

/**
 * Find a bounded sequence of device actions that completes an authored
 * puzzle in the real PuzzleSystem update loop. Player travel between controls is
 * abstracted: each action positions the solver actor at the selected mechanism.
 */
export function solvePuzzle(config, solverOptions = {}) {
  if (!config || typeof config !== 'object' || typeof config.id !== 'string' || !config.id) {
    throw new TypeError('Puzzle solver requires a data-authored puzzle configuration with an id');
  }
  const options = { ...DEFAULT_PUZZLE_SOLVER_LIMITS, ...solverOptions };
  for (const key of ['maxStates', 'maxDepth', 'maxPushFrames', 'maxWaitMs']) {
    if (!Number.isInteger(options[key]) || options[key] < 1) {
      throw new RangeError('Puzzle solver limit ' + key + ' must be a positive integer');
    }
  }
  options.collisionRects ??= [];

  const conditions = buildGoalConditions(config);
  const initial = buildRuntime(config, options);
  const initialKey = runtimeKey(initial);
  const frontier = new MinHeap();
  frontier.push({
    puzzle: initial, actions: [], depth: 0,
    heuristic: heuristic(initial, conditions),
    score: heuristic(initial, conditions)
  });
  const bestDepth = new Map([[initialKey, 0]]);
  let expanded = 0;
  let deepest = 0;
  let hitDepthLimit = false;

  while (frontier.size && expanded < options.maxStates) {
    const node = frontier.pop();
    const nodeKey = runtimeKey(node.puzzle);
    if (bestDepth.get(nodeKey) !== node.depth) continue;
    if (node.puzzle.isComplete()) {
      return {
        solved: true,
        verified: true,
        puzzleId: config.id,
        actions: node.actions,
        length: node.actions.length,
        expanded,
        visited: bestDepth.size,
        deepest
      };
    }
    if (node.depth >= options.maxDepth) { hitDepthLimit = true; continue; }
    expanded += 1;
    deepest = Math.max(deepest, node.depth);

    const candidates = createActionCandidates(node.puzzle, conditions, config, options);
    const phaseWait = nextPhaseWait(node.puzzle, config, options.maxWaitMs);
    if (phaseWait != null && !candidates.some(action => action.type === 'wait' && action.durationMs === phaseWait)) {
      candidates.push({ type: 'wait', durationMs: rounded(phaseWait) });
    }

    for (const action of candidates) {
      const next = simulateAction(node.puzzle, action, options);
      if (!next) continue;
      const nextDepth = node.depth + 1;
      const key = runtimeKey(next);
      const previousDepth = bestDepth.get(key);
      if (previousDepth != null && previousDepth <= nextDepth) continue;
      bestDepth.set(key, nextDepth);
      const nextHeuristic = heuristic(next, conditions);
      frontier.push({
        puzzle: next,
        actions: [...node.actions, action],
        depth: nextDepth,
        heuristic: nextHeuristic,
        score: nextDepth + nextHeuristic
      });
    }
  }

  const limited = frontier.size > 0 || expanded >= options.maxStates;
  return {
    solved: false,
    verified: false,
    puzzleId: config.id,
    actions: [],
    length: null,
    reason: limited ? 'search-limit' : hitDepthLimit ? 'depth-limit' : 'no-solution',
    expanded,
    visited: bestDepth.size,
    deepest,
    missingRequired: (config.required ?? []).filter(requirement =>
      initial.states.get(requirement.deviceId) !== requirement.value
    ).map(requirement => ({ ...requirement }))
  };
}

/** Replay a solver plan through a fresh PuzzleSystem instance. */
export function replayPuzzleSolution(config, actions, solverOptions = {}) {
  if (!Array.isArray(actions)) throw new TypeError('Puzzle solution actions must be an array');
  const options = { ...DEFAULT_PUZZLE_SOLVER_LIMITS, ...solverOptions };
  options.collisionRects ??= [];
  const puzzle = buildRuntime(config, options);
  for (const action of actions) {
    const next = simulateAction(puzzle, action, options);
    if (!next) return { solved: false, failedAction: action, puzzle };
    Object.assign(puzzle, next);
  }
  return { solved: puzzle.isComplete(), puzzle };
}
