import { solvePuzzle, replayPuzzleSolution } from './PuzzleSolver.js';

export const TIDE_TRIAL_TIERS = Object.freeze(['easy', 'medium', 'hard']);
export const TIDE_TRIAL_REALMS = Object.freeze([
  Object.freeze({ id: 'coral-coast', name: 'Coral Coast', accent: '#ff9b83' }),
  Object.freeze({ id: 'sunken-ruins', name: 'Sunken Ruins', accent: '#e9c27c' }),
  Object.freeze({ id: 'deep-sea-trench', name: 'Deep Sea Trench', accent: '#b79aff' }),
  Object.freeze({ id: 'kelp-forest', name: 'Kelp Forest', accent: '#8fdb9b' }),
  Object.freeze({ id: 'arctic-ice-shelf', name: 'Arctic Ice Shelf', accent: '#a8e8f4' }),
  Object.freeze({ id: 'hadal-depths', name: 'Hadal Depths', accent: '#66d9d0' }),
  Object.freeze({ id: 'nordic-realms', name: 'Nordic Realms', accent: '#c7d7ff' })
]);
export const TIDE_TRIAL_LAYOUT = Object.freeze({
  width: 960, height: 840,
  floor: Object.freeze({ id: 'tide-trial-floor', x: 0, y: 480, w: 960, h: 360, oneWay: false }),
  start: Object.freeze({ x: 72, y: 420 }),
  exit: Object.freeze({ x: 900, y: 412, w: 34, h: 52 })
});
const TIER_CODES = Object.freeze({ easy: 'E', medium: 'M', hard: 'H' });
const CODE_TIERS = Object.freeze({ E: 'easy', M: 'medium', H: 'hard' });
const MIN_SOLUTION_LENGTH = Object.freeze({ easy: 2, medium: 3, hard: 3 });
const MAX_SOLUTION_LENGTH = Object.freeze({ easy: 5, medium: 7, hard: 9 });

function assertTier(tier) {
  if (!TIDE_TRIAL_TIERS.includes(tier)) throw new RangeError('Tide Trials tier must be easy, medium or hard');
  return tier;
}
function normalizeUtcDate(value) {
  if (value instanceof Date) {
    if (!Number.isFinite(value.getTime())) throw new TypeError('Tide Trials date must be valid');
    return value.toISOString().slice(0, 10);
  }
  if (typeof value !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(value)) {
    throw new TypeError('Tide Trials date must use YYYY-MM-DD in UTC');
  }
  const parsed = new Date(value + 'T00:00:00.000Z');
  if (!Number.isFinite(parsed.getTime()) || parsed.toISOString().slice(0, 10) !== value) {
    throw new RangeError('Tide Trials date is not a real UTC calendar date');
  }
  return value;
}
function hashSeed(value) {
  let hash = 2166136261;
  for (let index = 0; index < value.length; index += 1) {
    hash ^= value.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }
  return hash >>> 0 || 0x6d2b79f5;
}
function tierSeed(seed, tier) { return hashSeed(String(seed >>> 0) + ':' + tier); }
function createRandom(seed) {
  let state = seed >>> 0 || 0x6d2b79f5;
  return () => {
    state ^= state << 13; state ^= state >>> 17; state ^= state << 5;
    return (state >>> 0) / 0x100000000;
  };
}
function rectForDevice(device) {
  const width = device.w ?? (device.type === 'plate' ? 100 : 42);
  const height = device.h ?? (device.type === 'plate' ? 62 : 42);
  return { x: device.x - width / 2, y: device.y - height / 2, w: width, h: height };
}
function overlaps(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}
function plateObjectPair(config, left, right) {
  return (left.type === 'plate' && (left.linkedObject === right.id || left.linkedObjects?.includes(right.id))) ||
    (right.type === 'plate' && (right.linkedObject === left.id || right.linkedObjects?.includes(left.id)));
}

/** Validate bounds, spawn/exit safety, device separation and hazard/platform clearance. */
export function validateTideTrialLayout(config, layout) {
  const errors = [];
  if (!config || typeof config !== 'object' || !Array.isArray(config.devices) ||
      config.devices.length < 2 || config.devices.length > 12) {
    return { valid: false, errors: ['Puzzle must contain between 2 and 12 devices'] };
  }
  if (!layout || layout.width !== TIDE_TRIAL_LAYOUT.width || layout.height !== TIDE_TRIAL_LAYOUT.height ||
      !Array.isArray(layout.platforms) || !layout.platforms.length || layout.platforms.length > 32 ||
      !Array.isArray(layout.hazards) || layout.hazards.length > 16 || !layout.start || !layout.exit) {
    return { valid: false, errors: ['Layout dimensions or geometry are invalid'] };
  }
  for (const [kind, rectangles] of [['platform', layout.platforms], ['hazard', layout.hazards]]) {
    for (const rect of rectangles) {
      if (!rect || ![rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) ||
          rect.w <= 0 || rect.h <= 0 || rect.x < 0 || rect.y < 0 ||
          rect.x + rect.w > layout.width || rect.y + rect.h > layout.height) {
        errors.push('Invalid or out-of-bounds ' + kind + ' rectangle');
      }
    }
  }
  if (errors.length) return { valid: false, errors };
  const ids = new Set();
  for (const device of config.devices) {
    if (!device || typeof device.id !== 'string' || !device.id || ids.has(device.id)) {
      errors.push('Device IDs must be unique non-empty strings'); continue;
    }
    ids.add(device.id);
    if (!Number.isFinite(device.x) || !Number.isFinite(device.y) ||
        (device.w != null && (!Number.isFinite(device.w) || device.w <= 0 || device.w > 220)) ||
        (device.h != null && (!Number.isFinite(device.h) || device.h <= 0 || device.h > 160)) ||
        device.x < 54 || device.x > layout.width - 54 || device.y < 48 || device.y > layout.height - 120) {
      errors.push('Device ' + device.id + ' is outside the safe playfield');
    }
    const rect = rectForDevice(device);
    if (layout.hazards.some(hazard => overlaps(rect, hazard))) errors.push('Device ' + device.id + ' intersects a hazard');
    if (layout.platforms.some(platform => overlaps(rect, platform))) errors.push('Device ' + device.id + ' intersects solid platform geometry');
  }
  if (errors.length) return { valid: false, errors };
  if (!Array.isArray(config.required) || config.required.length === 0 || config.required.length > 12 ||
      config.required.some(item => !item || !ids.has(item.deviceId))) {
    errors.push('Required objectives must reference known generated devices');
  }
  if (config.sequence != null && (!Array.isArray(config.sequence) || config.sequence.length > 12 ||
      config.sequence.some(id => !ids.has(id)) || new Set(config.sequence).size !== config.sequence.length)) {
    errors.push('Sequence must contain unique known device IDs');
  }
  for (const device of config.devices) {
    if (device.requiresDevices != null && (!Array.isArray(device.requiresDevices) ||
        device.requiresDevices.length > 12 ||
        device.requiresDevices.some(requirement => !requirement || !ids.has(requirement.deviceId)))) {
      errors.push('Device ' + device.id + ' has an invalid prerequisite reference');
    }
    if (device.type === 'plate') {
      const linked = device.linkedObjects ?? (device.linkedObject ? [device.linkedObject] : []);
      if (!Array.isArray(linked) || linked.some(id => !ids.has(id))) errors.push('Plate ' + device.id + ' links to an unknown object');
    }
  }
  if (errors.length) return { valid: false, errors };
  for (let i = 0; i < config.devices.length; i += 1) {
    for (let j = i + 1; j < config.devices.length; j += 1) {
      const a = config.devices[i], b = config.devices[j];
      if (overlaps(rectForDevice(a), rectForDevice(b)) && !plateObjectPair(config, a, b)) {
        errors.push('Devices ' + a.id + ' and ' + b.id + ' overlap without a linked-plate relationship');
      }
    }
  }
  const startRect = { x: layout.start.x, y: layout.start.y - 12, w: 56, h: 54 };
  const exitRect = { x: layout.exit.x, y: layout.exit.y, w: layout.exit.w ?? 36, h: layout.exit.h ?? 52 };
  if (![layout.start.x, layout.start.y].every(Number.isFinite) ||
      startRect.x < 0 || startRect.y < 0 || startRect.x + startRect.w > layout.width ||
      startRect.y + startRect.h > layout.height) {
    errors.push('Start position is outside the playfield');
  }
  if (![exitRect.x, exitRect.y, exitRect.w, exitRect.h].every(Number.isFinite) ||
      exitRect.w <= 0 || exitRect.h <= 0 || exitRect.x < 0 || exitRect.y < 0 ||
      exitRect.x + exitRect.w > layout.width || exitRect.y + exitRect.h > layout.height) {
    errors.push('Exit position is outside the playfield');
  }
  if (layout.hazards.some(hazard => overlaps(startRect, hazard))) errors.push('Start position intersects a hazard');
  if (layout.hazards.some(hazard => overlaps(exitRect, hazard))) errors.push('Exit position intersects a hazard');
  if (config.devices.some(device => overlaps(rectForDevice(device), startRect))) {
    errors.push('A puzzle device overlaps the player start');
  }
  if (config.devices.some(device => overlaps(rectForDevice(device), exitRect))) {
    errors.push('A puzzle device overlaps the exit');
  }
  if (Math.abs(layout.exit.x - layout.start.x) < 400) errors.push('Start and exit must be meaningfully separated');
  if (!layout.platforms.some(p => layout.start.x >= p.x && layout.start.x <= p.x + p.w && Math.abs(layout.start.y + 24 - p.y) <= 48)) {
    errors.push('Start position has no nearby supporting platform');
  }
  if (!layout.platforms.some(p => layout.exit.x >= p.x && layout.exit.x <= p.x + p.w && Math.abs(layout.exit.y + 26 - p.y) <= 64)) {
    errors.push('Exit position has no nearby supporting platform');
  }
  return { valid: errors.length === 0, errors };
}

function createPuzzleForTier(tier, realm, variant) {
  const x = value => value + variant * 14;
  const puzzle = { realmId: realm.id, realmName: realm.name, devices: [], required: [] };
  if (tier === 'easy') {
    puzzle.id = 'tide-trial-current-switch'; puzzle.title = 'Wake the Tide Lantern';
    puzzle.devices = [
      { id: 'current-switch', type: 'toggle', x: x(310), y: 350, label: 'Current switch' },
      { id: 'tide-lantern', type: 'activate', x: x(650), y: 350, label: 'Tide lantern',
        requiresDevices: [{ deviceId: 'current-switch', value: true }] }
    ];
    puzzle.required = [{ deviceId: 'current-switch', value: true }, { deviceId: 'tide-lantern', value: true }];
  } else if (tier === 'medium') {
    puzzle.id = 'tide-trial-resonance-sequence'; puzzle.title = 'Answer the Resonance';
    puzzle.sequence = ['low-resonator', 'high-resonator'];
    puzzle.devices = [
      { id: 'low-resonator', type: 'activate', x: x(230), y: 350, label: 'Low resonator' },
      { id: 'high-resonator', type: 'activate', x: x(480), y: 350, label: 'High resonator' },
      { id: 'tide-gate', type: 'activate', x: x(730), y: 350, label: 'Tide gate', requiresSequence: true }
    ];
    puzzle.required = [
      { deviceId: 'low-resonator', value: true },
      { deviceId: 'high-resonator', value: true },
      { deviceId: 'tide-gate', value: true }
    ];
  } else {
    puzzle.id = 'tide-trial-echo-cradles'; puzzle.title = 'Carry the Echo Core';
    puzzle.devices = [
      { id: 'echo-core', type: 'move', x: x(220), y: 350, label: 'Echo core',
        positions: 3, pushable: true,
        stops: [{ x: x(220), y: 350 }, { x: x(450), y: 350 }, { x: x(680), y: 350 }],
        bounds: { minX: 120, maxX: 840, minY: 310, maxY: 390 } },
      { id: 'west-cradle', type: 'plate', x: x(450), y: 350, label: 'First echo cradle',
        w: 100, h: 62, linkedObject: 'echo-core', latch: true },
      { id: 'east-cradle', type: 'plate', x: x(680), y: 350, label: 'Second echo cradle',
        w: 100, h: 62, linkedObject: 'echo-core', latch: true },
      { id: 'echo-switch', type: 'toggle', x: x(790), y: 350, label: 'Wake the echo switch' },
      { id: 'echo-gate', type: 'activate', x: x(840), y: 350, label: 'Echo gate',
        requiresDevices: [
          { deviceId: 'west-cradle', value: true },
          { deviceId: 'east-cradle', value: true },
          { deviceId: 'echo-switch', value: true }
        ] }
    ];
    puzzle.required = [
      { deviceId: 'echo-core', value: 2 }, { deviceId: 'west-cradle', value: true },
      { deviceId: 'east-cradle', value: true }, { deviceId: 'echo-switch', value: true },
      { deviceId: 'echo-gate', value: true }
    ];
  }
  return puzzle;
}
function createLayout() {
  return {
    width: TIDE_TRIAL_LAYOUT.width, height: TIDE_TRIAL_LAYOUT.height,
    platforms: [{ ...TIDE_TRIAL_LAYOUT.floor }], hazards: [],
    start: { ...TIDE_TRIAL_LAYOUT.start }, exit: { ...TIDE_TRIAL_LAYOUT.exit }
  };
}
function createShareCode(seed, tier) {
  return 'TT1-' + (seed >>> 0).toString(36).toUpperCase() + '-' + TIER_CODES[tier];
}
function deepFreeze(value) {
  if (value && typeof value === 'object' && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const child of Object.values(value)) deepFreeze(child);
  }
  return value;
}
function buildTrial(seed, tier, date = null, options = {}) {
  assertTier(tier);
  const random = createRandom(tierSeed(seed, tier));
  const realm = TIDE_TRIAL_REALMS[Math.floor(random() * TIDE_TRIAL_REALMS.length)];
  const variant = Math.floor(random() * 4);
  const puzzle = createPuzzleForTier(tier, realm, variant);
  const layout = createLayout();
  const validation = validateTideTrialLayout(puzzle, layout);
  if (!validation.valid) throw new Error('Generated Tide Trial layout failed validation: ' + validation.errors.join('; '));
  const solverOptions = {
    collisionRects: layout.platforms,
    maxStates: options.maxStates ?? 5000,
    maxDepth: options.maxDepth ?? 16,
    maxPushFrames: options.maxPushFrames ?? 120,
    maxWaitMs: options.maxWaitMs ?? 8000
  };
  const solution = solvePuzzle(puzzle, solverOptions);
  const minLength = MIN_SOLUTION_LENGTH[tier], maxLength = MAX_SOLUTION_LENGTH[tier];
  if (!solution.solved || solution.length < minLength || solution.length > maxLength) {
    throw new Error('Generated ' + tier + ' Tide Trial did not meet its solution bounds (' +
      (solution.reason ?? solution.length ?? 'unknown') + ')');
  }
  const replay = replayPuzzleSolution(puzzle, solution.actions, solverOptions);
  if (!replay.solved) throw new Error('Generated ' + tier + ' Tide Trial failed independent solution replay');
  return Object.freeze({
    id: 'tide-' + (seed >>> 0).toString(36) + '-' + TIER_CODES[tier],
    title: puzzle.title, date, seed: seed >>> 0, tier, realm, templateId: puzzle.id, variant,
    puzzle: deepFreeze(puzzle), layout: deepFreeze(layout),
    solution: Object.freeze({
      verified: solution.verified === true,
      replayed: replay.solved === true,
      actions: Object.freeze(solution.actions.map(action => Object.freeze({ ...action }))),
      length: solution.length
    }),
    shareCode: createShareCode(seed, tier)
  });
}

/** Stable unsigned seed for a calendar day interpreted in UTC, never local time. */
export function tideTrialSeedForUtcDate(date = new Date()) {
  return hashSeed(normalizeUtcDate(date));
}
/** Generate one solver-proven daily challenge. */
export function generateTideTrial({ date = new Date(), tier = 'easy', seed = null } = {}) {
  assertTier(tier);
  const normalizedDate = seed == null ? normalizeUtcDate(date) : null;
  const dailySeed = seed == null ? tideTrialSeedForUtcDate(normalizedDate) : seed;
  if (!Number.isInteger(dailySeed) || dailySeed < 0 || dailySeed > 0xffffffff) {
    throw new RangeError('Tide Trials seed must be an unsigned 32-bit integer');
  }
  return buildTrial(dailySeed, tier, normalizedDate);
}
/** Generate all three difficulties from the same UTC daily seed. */
export function generateDailyTideTrials(date = new Date()) {
  const normalizedDate = normalizeUtcDate(date);
  const seed = tideTrialSeedForUtcDate(normalizedDate);
  return Object.freeze(Object.fromEntries(TIDE_TRIAL_TIERS.map(tier => [tier, buildTrial(seed, tier, normalizedDate)])));
}
/** Recreate a challenge from its compact seed+tier share code. */
export function generateTideTrialFromShareCode(code) {
  if (typeof code !== 'string') throw new TypeError('Tide Trials share code must be a string');
  const match = /^TT1-([0-9A-Z]{1,7})-([EMH])$/.exec(code.trim().toUpperCase());
  if (!match) throw new RangeError('Invalid Tide Trials share code');
  const seed = Number.parseInt(match[1], 36);
  if (!Number.isSafeInteger(seed) || seed < 0 || seed > 0xffffffff) {
    throw new RangeError('Tide Trials share code contains an invalid seed');
  }
  return buildTrial(seed, CODE_TIERS[match[2]], null);
}
