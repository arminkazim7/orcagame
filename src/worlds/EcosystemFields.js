/** Pure, deterministic evaluation of authored ecosystem influence fields.
 *
 * The evaluator returns acceleration only. Callers own movement integration,
 * speed limits, collision, puzzle state and persistence.
 */
export const FIELD_TYPES = Object.freeze(['attract', 'repel', 'flee_light', 'lure']);
export const FIELD_FALLOFFS = Object.freeze(['linear', 'smoothstep', 'constant']);
export const FIELD_RESPONSE_TAGS = Object.freeze([
  'attractible', 'repellible', 'lureable', 'flee_light', 'field_immune'
]);
const TYPES = new Set(FIELD_TYPES);
const FALLOFFS = new Set(FIELD_FALLOFFS);
const TAGS = new Set(FIELD_RESPONSE_TAGS);
const OCCLUSION = new Set(['none', 'solid_geometry']);
const FIELD_KEYS = new Set([
  'id', 'type', 'shape', 'center', 'radius', 'strength', 'falloff',
  'targets', 'source_id', 'source_value', 'when', 'enabled', 'max_acceleration', 'occlusion'
]);

const finite = value => typeof value === 'number' && Number.isFinite(value);
const nonEmptyString = value => typeof value === 'string' && value.trim().length > 0;

function validateRect(rect) {
  if (!Array.isArray(rect) || rect.length !== 4 || !rect.every(finite) || rect[2] < 0 || rect[3] < 0) {
    throw new TypeError('occluders must be finite [x, y, width, height] rectangles');
  }
  return rect;
}

/** Validate and freeze a plain-data field definition. */
export function createFieldSpec(data) {
  if (!data || typeof data !== 'object' || Array.isArray(data)) {
    throw new TypeError('field definition must be an object');
  }
  const unknown = Object.keys(data).filter(key => !FIELD_KEYS.has(key));
  if (unknown.length) throw new TypeError(`unknown field properties: ${unknown.sort().join(', ')}`);
  if (!nonEmptyString(data.id)) throw new TypeError('field id must be a non-empty string');
  if (!TYPES.has(data.type)) throw new TypeError(`unsupported field type: ${String(data.type)}`);
  if (data.shape != null && data.shape !== 'circle') throw new TypeError('only circle fields are supported');
  if (!Array.isArray(data.center) || data.center.length !== 2 || !data.center.every(finite)) {
    throw new TypeError('field center must contain two finite coordinates');
  }
  if (!finite(data.radius) || data.radius <= 0) throw new TypeError('field radius must be finite and positive');
  if (!finite(data.strength) || data.strength < 0) throw new TypeError('field strength must be finite and non-negative');
  const falloff = data.falloff ?? 'linear';
  if (!FALLOFFS.has(falloff)) throw new TypeError(`unsupported falloff: ${String(falloff)}`);
  if (!Array.isArray(data.targets) && !(data.targets instanceof Set)) {
    throw new TypeError('targets must be an array or Set of response-tag strings');
  }
  const targets = [...data.targets];
  if (!targets.length || targets.some(tag => typeof tag !== 'string' || !TAGS.has(tag))) {
    throw new TypeError('targets must explicitly name known response tags');
  }
  if (new Set(targets).size !== targets.length) throw new TypeError('target response tags must be unique');
  const sourceId = data.source_id ?? null;
  if (sourceId !== null && !nonEmptyString(sourceId)) throw new TypeError('source_id must be a non-empty string');
  const sourceValue = data.source_value ?? true;
  if (typeof sourceValue !== 'boolean' && !finite(sourceValue)) throw new TypeError('source_value must be a boolean or finite number');
  const when = data.when ?? null;
  if (when !== null && (!when || typeof when !== 'object' || Array.isArray(when) ||
      !nonEmptyString(when.deviceId) ||
      (typeof when.value !== 'boolean' && !finite(when.value)) ||
      Object.keys(when).some(key => !['deviceId', 'value'].includes(key)))) {
    throw new TypeError('when must contain a deviceId and boolean or finite numeric value');
  }
  const enabled = data.enabled ?? true;
  if (typeof enabled !== 'boolean') throw new TypeError('enabled must be a boolean');
  const maxAcceleration = data.max_acceleration ?? null;
  if (maxAcceleration !== null && (!finite(maxAcceleration) || maxAcceleration < 0)) {
    throw new TypeError('max_acceleration must be finite and non-negative');
  }
  const occlusion = data.occlusion ?? 'none';
  if (!OCCLUSION.has(occlusion)) throw new TypeError(`unsupported occlusion mode: ${String(occlusion)}`);
  if (data.type === 'flee_light' && sourceId === null) throw new TypeError('flee_light fields require a source_id');
  return Object.freeze({
    id: data.id, type: data.type, center: Object.freeze([...data.center]),
    radius: data.radius, strength: data.strength, falloff,
    targets: Object.freeze([...targets].sort()), source_id: sourceId, source_value: sourceValue, when: when === null ? null : Object.freeze({ ...when }),
    enabled, max_acceleration: maxAcceleration, occlusion
  });
}

function segmentIntersectsRect(a, b, rect) {
  const [x, y, width, height] = rect;
  const dx = b[0] - a[0], dy = b[1] - a[1];
  let t0 = 0, t1 = 1;
  for (const [p, q] of [
    [-dx, a[0] - x], [dx, x + width - a[0]],
    [-dy, a[1] - y], [dy, y + height - a[1]]
  ]) {
    if (p === 0) { if (q < 0) return false; continue; }
    const t = q / p;
    if (p < 0) t0 = Math.max(t0, t);
    else t1 = Math.min(t1, t);
    if (t0 > t1) return false;
  }
  return true;
}

function isEligible(field, target, sources, occluders) {
  if (!field.enabled || target.tags.has('field_immune') ||
      !field.targets.some(tag => target.tags.has(tag))) return false;
  if (field.source_id !== null && sources.get(field.source_id) !== field.source_value) return false;
  if (field.when !== null && sources.get(field.when.deviceId) !== field.when.value) return false;
  const requiredTag = {
    attract: 'attractible', repel: 'repellible',
    flee_light: 'flee_light', lure: 'lureable'
  }[field.type];
  if (!target.tags.has(requiredTag)) return false;
  if (field.type === 'lure' && target.lure_active !== true) return false;
  if (field.type === 'flee_light' && field.occlusion === 'solid_geometry' &&
      occluders.some(rect => segmentIntersectsRect(field.center, [target.x, target.y], rect))) return false;
  return true;
}

/** Return Map<targetId, [ax, ay]> with stable summation and a single total cap. */
export function evaluateFields(fields, targets, {
  sourceStates = {}, occluders = [], maxTotalAcceleration = 900
} = {}) {
  if (!Array.isArray(fields) || !Array.isArray(targets)) {
    throw new TypeError('fields and targets must be arrays');
  }
  if (!finite(maxTotalAcceleration) || maxTotalAcceleration < 0) {
    throw new TypeError('maxTotalAcceleration must be finite and non-negative');
  }
  if (!(sourceStates instanceof Map) && (!sourceStates || typeof sourceStates !== 'object' || Array.isArray(sourceStates))) {
    throw new TypeError('source states must be a mapping');
  }
  const sourceEntries = sourceStates instanceof Map ? [...sourceStates] : Object.entries(sourceStates);
  if (sourceEntries.some(([id, value]) => !nonEmptyString(id) ||
      (typeof value !== 'boolean' && !finite(value)))) {
    throw new TypeError('source states must map non-empty IDs to booleans or finite numbers');
  }
  const sources = new Map(sourceEntries);
  const walls = occluders.map(validateRect);
  const specs = fields.map(field => createFieldSpec(field));
  if (new Set(specs.map(field => field.id)).size !== specs.length) throw new TypeError('field IDs must be unique');
  const ids = new Set();
  const normalizedTargets = targets.map(target => {
    if (!target || typeof target !== 'object' || !nonEmptyString(target.id) ||
        !finite(target.x) || !finite(target.y) ||
        (!Array.isArray(target.tags) && !(target.tags instanceof Set)) ||
        typeof (target.lure_active ?? false) !== 'boolean') {
      throw new TypeError('targets require an ID, finite position and known response tags');
    }
    const tags = [...target.tags];
    if (tags.some(tag => typeof tag !== 'string' || !TAGS.has(tag)) ||
        (tags.includes('field_immune') && tags.length > 1)) {
      throw new TypeError('targets require compatible known response tags');
    }
    if (ids.has(target.id)) throw new TypeError('target IDs must be unique');
    ids.add(target.id);
    return { ...target, tags: new Set(tags), lure_active: target.lure_active ?? false };
  });
  const result = new Map();
  const compareIds = (a, b) => a < b ? -1 : a > b ? 1 : 0;
  specs.sort((a, b) => compareIds(a.id, b.id));
  normalizedTargets.sort((a, b) => compareIds(a.id, b.id));
  for (const target of normalizedTargets) {
    let ax = 0, ay = 0;
    for (const field of specs) {
      if (!isEligible(field, target, sources, walls)) continue;
      const dx = field.center[0] - target.x, dy = field.center[1] - target.y;
      const distance = Math.hypot(dx, dy);
      if (distance === 0 || distance >= field.radius || field.strength === 0) continue;
      const u = 1 - distance / field.radius;
      const falloff = field.falloff === 'linear' ? u
        : field.falloff === 'smoothstep' ? u * u * (3 - 2 * u) : 1;
      let magnitude = field.strength * falloff;
      if (field.max_acceleration !== null) magnitude = Math.min(magnitude, field.max_acceleration);
      const sign = field.type === 'attract' || field.type === 'lure' ? 1 : -1;
      ax += dx / distance * magnitude * sign;
      ay += dy / distance * magnitude * sign;
    }
    const total = Math.hypot(ax, ay);
    if (total > maxTotalAcceleration && total > 0) {
      const scale = maxTotalAcceleration / total;
      ax *= scale; ay *= scale;
    }
    result.set(target.id, Object.freeze([ax, ay]));
  }
  return result;
}
