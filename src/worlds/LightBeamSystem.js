const EPSILON = 1e-5;
const normalize = vector => {
  const length = Math.hypot(vector.x, vector.y);
  return length > EPSILON ? { x: vector.x / length, y: vector.y / length } : null;
};
const subtract = (a, b) => ({ x: a.x - b.x, y: a.y - b.y });
const addScaled = (origin, direction, distance) => ({
  x: origin.x + direction.x * distance,
  y: origin.y + direction.y * distance
});
const rotate = (direction, angle) => ({
  x: direction.x * Math.cos(angle) - direction.y * Math.sin(angle),
  y: direction.x * Math.sin(angle) + direction.y * Math.cos(angle)
});

function rayRectangle(origin, direction, rectangle) {
  let near = 0, far = Infinity;
  for (const [position, velocity, minimum, maximum] of [
    [origin.x, direction.x, rectangle.x, rectangle.x + rectangle.w],
    [origin.y, direction.y, rectangle.y, rectangle.y + rectangle.h]
  ]) {
    if (Math.abs(velocity) < EPSILON) {
      if (position < minimum || position > maximum) return null;
      continue;
    }
    let first = (minimum - position) / velocity;
    let second = (maximum - position) / velocity;
    if (first > second) [first, second] = [second, first];
    near = Math.max(near, first);
    far = Math.min(far, second);
    if (near > far) return null;
  }
  return far > EPSILON ? Math.max(EPSILON, near) : null;
}

function rayCircle(origin, direction, circle) {
  const offset = subtract(circle, origin);
  const projection = offset.x * direction.x + offset.y * direction.y;
  if (projection <= EPSILON) return null;
  const perpendicularSquared = offset.x ** 2 + offset.y ** 2 - projection ** 2;
  const radius = circle.radius ?? 24;
  if (perpendicularSquared > radius ** 2) return null;
  const distance = projection - Math.sqrt(radius ** 2 - perpendicularSquared);
  return distance > EPSILON ? distance : projection + Math.sqrt(radius ** 2 - perpendicularSquared);
}

function segmentIntersectsRect(from, to, rect) {
  const dx = to.x - from.x, dy = to.y - from.y;
  let t0 = 0, t1 = 1;
  for (const [p, q] of [[-dx, from.x - rect.x], [dx, rect.x + rect.w - from.x],
    [-dy, from.y - rect.y], [dy, rect.y + rect.h - from.y]]) {
    if (Math.abs(p) < EPSILON) { if (q < 0) return false; continue; }
    const t = q / p;
    if (p < 0) t0 = Math.max(t0, t); else t1 = Math.min(t1, t);
    if (t0 > t1) return false;
  }
  return true;
}
function validPrism(prism) {
  return prism && typeof prism.id === 'string' && Number.isFinite(prism.x) && Number.isFinite(prism.y) &&
    Number.isFinite(prism.radius ?? 22) && (prism.radius ?? 22) > 0 &&
    Array.isArray(prism.outputs) && prism.outputs.length >= 2 && prism.outputs.length <= 4 &&
    prism.outputs.every(output => Number.isFinite(output.angle) && typeof output.color === 'string' && output.color.length > 0);
}

/**
 * Trace authored light sources through state-driven mirrors, refraction prisms,
 * receivers and solid world rectangles. Prism output angles are relative to the
 * incoming ray; each branch retains its own colour and intensity. Geometry and
 * device state are inputs, so traces are deterministic and require no saved state.
 */
export function traceLightNetwork(network, states, obstacles = []) {
  if (!network) return { segments: [], receivers: [] };
  const mirrors = (network.mirrors ?? []).map(mirror => {
    const state = states?.get?.(mirror.deviceId) ?? states?.[mirror.deviceId] ?? 0;
    const normal = normalize(mirror.normals?.[state]);
    return { ...mirror, state, normal };
  });
  const prisms = network.prisms ?? [];
  const receivers = (network.receivers ?? []).map(receiver => ({ ...receiver, active: false }));
  const segments = [];
  const maxBounces = network.maxBounces ?? mirrors.length + prisms.length + 1;
  const requestedSegments = network.maxSegments ?? 64;
  const maxSegments = Number.isFinite(requestedSegments) ? Math.max(1, Math.min(128, Math.floor(requestedSegments))) : 64;
  const pending = (network.sources ?? []).map(source => ({
    origin: { x: source.x, y: source.y },
    direction: normalize(source.direction),
    remaining: source.maxDistance ?? network.maxDistance ?? 5000,
    color: source.color ?? '#9feaff',
    intensity: Number.isFinite(source.intensity) ? Math.max(0, Math.min(1, source.intensity)) : 1,
    lastMirror: null,
    lastPrism: null,
    bounces: 0,
    sourceId: source.id, harmful: source.harmful === true,
    hazardId: source.harmful === true ? source.id : null,
    hazardWidth: Number.isFinite(source.hazardWidth) ? Math.max(6, Math.min(48, source.hazardWidth)) : 18
  })).filter(ray => ray.direction && ray.remaining > EPSILON);

  while (pending.length && segments.length < maxSegments) {
    const ray = pending.shift();
    let { origin, direction, remaining, color, intensity, lastMirror, lastPrism, bounces, sourceId, harmful, hazardId, hazardWidth } = ray;
    while (remaining > EPSILON && segments.length < maxSegments) {
      let nearest = null;
      const consider = (distance, kind, item) => {
        if (distance != null && distance <= remaining && (!nearest || distance < nearest.distance ||
          (Math.abs(distance - nearest.distance) <= EPSILON && kind === 'prism'))) {
          nearest = { distance, kind, item };
        }
      };
      for (const obstacle of obstacles) {
        if (obstacle.blocksLight === false || !(obstacle.w > 0 && obstacle.h > 0)) continue;
        consider(rayRectangle(origin, direction, obstacle), 'obstacle', obstacle);
      }
      for (const mirror of mirrors) {
        if (!mirror.normal || mirror.deviceId === lastMirror) continue;
        consider(rayCircle(origin, direction, { x: mirror.x, y: mirror.y, radius: mirror.radius ?? 26 }), 'mirror', mirror);
      }
      for (const prism of prisms) {
        if (!validPrism(prism) || prism.id === lastPrism) continue;
        consider(rayCircle(origin, direction, prism), 'prism', prism);
      }
      for (const receiver of receivers) {
        if (receiver.active) continue;
        consider(rayCircle(origin, direction, receiver), 'receiver', receiver);
      }

      const distance = nearest?.distance ?? remaining;
      const end = addScaled(origin, direction, distance);
      segments.push({ sourceId, from: origin, to: end, hitType: nearest?.kind ?? 'range',
        hitId: nearest?.item?.id ?? nearest?.item?.deviceId ?? null, color, intensity,
        harmful, hazardId, width: harmful ? hazardWidth : 4 });
      remaining -= distance;
      if (!nearest || nearest.kind === 'obstacle' || nearest.kind === 'receiver') {
        if (nearest?.kind === 'receiver') {
          const requiredColor = nearest.item.color;
          if (!requiredColor || requiredColor === color || (Array.isArray(requiredColor) && requiredColor.includes(color))) {
            nearest.item.active = true;
          }
        }
        break;
      }
      if (bounces >= maxBounces) break;
      if (nearest.kind === 'mirror') {
        const mirror = nearest.item;
        const dot = direction.x * mirror.normal.x + direction.y * mirror.normal.y;
        direction = normalize({ x: direction.x - 2 * dot * mirror.normal.x, y: direction.y - 2 * dot * mirror.normal.y });
        if (!direction) break;
        origin = addScaled(end, direction, 0.05);
        remaining = Math.max(0, remaining - 0.05);
        lastMirror = mirror.deviceId;
      } else {
        const prism = nearest.item;
        const branchRemaining = Math.max(0, remaining - 0.05);
        for (const output of prism.outputs) {
          const branchDirection = normalize(rotate(direction, output.angle));
          if (!branchDirection || branchRemaining <= EPSILON || segments.length + pending.length >= maxSegments) continue;
          pending.push({
            origin: addScaled(end, branchDirection, 0.05), direction: branchDirection,
            remaining: branchRemaining, color: output.color,
            intensity: intensity * (Number.isFinite(output.intensity) ? Math.max(0, Math.min(1, output.intensity)) : 1 / prism.outputs.length),
            lastMirror: null, lastPrism: prism.id, bounces: bounces + 1, sourceId, harmful, hazardId, hazardWidth
          });
        }
        break;
      }
      bounces += 1;
    }
  }
  return { segments, receivers };
}

export class LightBeamSystem {
  constructor() {
    this.network = null;
    this.obstacles = [];
    this.result = { segments: [], receivers: [] };
  }

  configure(network, obstacles = []) {
    this.network = network ?? null;
    this.obstacles = obstacles;
    this.result = { segments: [], receivers: [] };
    return this.update(new Map());
  }

  update(states, dynamicObstacles = []) {
    const obstacles = dynamicObstacles.length ? [...this.obstacles, ...dynamicObstacles] : this.obstacles;
    this.result = traceLightNetwork(this.network, states, obstacles);
    return this.result;
  }

  getHazardContacts(bounds) {
    if (!bounds || !(bounds.w > 0 && bounds.h > 0)) return [];
    const contacts = [], seen = new Set();
    for (const segment of this.result.segments) {
      if (!segment.harmful || !segment.hazardId || seen.has(segment.hazardId)) continue;
      const pad = Math.max(0, segment.width ?? 18) / 2;
      if (segmentIntersectsRect(segment.from, segment.to, {
        x: bounds.x - pad, y: bounds.y - pad, w: bounds.w + pad * 2, h: bounds.h + pad * 2
      })) { seen.add(segment.hazardId); contacts.push({ id: segment.hazardId, sourceId: segment.sourceId, segment }); }
    }
    return contacts;
  }

  render(ctx) {
    for (const segment of this.result.segments) {
      ctx.save();
      ctx.strokeStyle = segment.color ?? '#9feaff';
      ctx.globalAlpha = (segment.hitType === 'obstacle' ? 0.38 : 0.92) * Math.max(0.18, Math.min(1, segment.intensity ?? 1));
      ctx.lineWidth = segment.width ?? 4;
      ctx.shadowColor = segment.color ?? '#b9f4ff';
      ctx.shadowBlur = 12;
      ctx.beginPath();
      ctx.moveTo(segment.from.x, segment.from.y);
      ctx.lineTo(segment.to.x, segment.to.y);
      ctx.stroke();
      ctx.restore();
    }
    for (const source of this.network?.sources ?? []) {
      if (source.harmful !== true) continue;
      ctx.save(); ctx.fillStyle = '#ff625d'; ctx.strokeStyle = '#fff0d9';
      ctx.lineWidth = 2.5; ctx.shadowColor = '#ff514b'; ctx.shadowBlur = 16;
      ctx.beginPath(); ctx.arc(source.x, source.y, 10, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
      // Cross-shaped eye mark keeps the danger cue legible without colour.
      ctx.beginPath(); ctx.moveTo(source.x - 5, source.y); ctx.lineTo(source.x + 5, source.y);
      ctx.moveTo(source.x, source.y - 5); ctx.lineTo(source.x, source.y + 5); ctx.stroke();
      ctx.restore();
    }
    for (const prism of this.network?.prisms ?? []) {
      if (!validPrism(prism)) continue;
      ctx.save();
      ctx.shadowColor = '#d9f7ff';
      ctx.shadowBlur = 18;
      ctx.fillStyle = 'rgba(170,225,255,.28)';
      ctx.strokeStyle = '#e5faff';
      ctx.lineWidth = 3;
      ctx.beginPath();
      ctx.moveTo(prism.x, prism.y - (prism.radius ?? 22));
      ctx.lineTo(prism.x + (prism.radius ?? 22), prism.y);
      ctx.lineTo(prism.x, prism.y + (prism.radius ?? 22));
      ctx.lineTo(prism.x - (prism.radius ?? 22), prism.y);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }
    for (const receiver of this.result.receivers) {
      ctx.save();
      ctx.globalAlpha = receiver.active ? 1 : 0.3;
      ctx.fillStyle = receiver.color ?? (receiver.active ? '#fff4a8' : '#9db7c7');
      ctx.strokeStyle = '#eafcff';
      ctx.lineWidth = 3;
      ctx.shadowColor = receiver.active ? (receiver.color ?? '#fff4a8') : 'transparent';
      ctx.shadowBlur = receiver.active ? 18 : 0;
      ctx.beginPath();
      ctx.arc(receiver.x, receiver.y, receiver.radius ?? 24, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      // Shape cues duplicate wavelength information without relying on colour.
      // Cyan uses parallel bars; amber uses a diamond and centre point.
      ctx.strokeStyle = '#16384a';
      ctx.fillStyle = '#16384a';
      ctx.lineWidth = 2.5;
      ctx.lineCap = 'round';
      if (receiver.color === '#62e7ff') {
        for (const offset of [-6, 0, 6]) {
          ctx.beginPath();
          ctx.moveTo(receiver.x - 8, receiver.y + offset);
          ctx.lineTo(receiver.x + 8, receiver.y + offset);
          ctx.stroke();
        }
      } else if (receiver.color === '#ffb45e') {
        ctx.beginPath();
        ctx.moveTo(receiver.x, receiver.y - 9);
        ctx.lineTo(receiver.x + 8, receiver.y);
        ctx.lineTo(receiver.x, receiver.y + 9);
        ctx.lineTo(receiver.x - 8, receiver.y);
        ctx.closePath();
        ctx.stroke();
        ctx.beginPath();
        ctx.arc(receiver.x, receiver.y, 2, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }
  }
}
