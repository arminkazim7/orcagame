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

/**
 * Trace authored light sources through state-driven mirrors, receivers and solid
 * world rectangles. Geometry and device state are inputs, so traces are
 * deterministic and require no separately saved simulation state.
 */
export function traceLightNetwork(network, states, obstacles = []) {
  if (!network) return { segments: [], receivers: [] };
  const mirrors = (network.mirrors ?? []).map(mirror => {
    const state = states?.get?.(mirror.deviceId) ?? states?.[mirror.deviceId] ?? 0;
    const normal = normalize(mirror.normals?.[state]);
    return { ...mirror, state, normal };
  });
  const receivers = (network.receivers ?? []).map(receiver => ({ ...receiver, active: false }));
  const segments = [];
  const maxBounces = network.maxBounces ?? mirrors.length + 1;

  for (const source of network.sources ?? []) {
    let origin = { x: source.x, y: source.y };
    let direction = normalize(source.direction);
    if (!direction) continue;
    let remaining = source.maxDistance ?? network.maxDistance ?? 5000;
    let lastMirror = null;

    for (let bounce = 0; bounce <= maxBounces && remaining > EPSILON; bounce += 1) {
      let nearest = null;
      const consider = (distance, kind, item) => {
        if (distance != null && distance <= remaining && (!nearest || distance < nearest.distance)) {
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
      for (const receiver of receivers) {
        if (receiver.active) continue;
        consider(rayCircle(origin, direction, receiver), 'receiver', receiver);
      }

      const distance = nearest?.distance ?? remaining;
      const end = addScaled(origin, direction, distance);
      segments.push({
        sourceId: source.id,
        from: origin,
        to: end,
        hitType: nearest?.kind ?? 'range',
        hitId: nearest?.item?.id ?? nearest?.item?.deviceId ?? null
      });
      remaining -= distance;
      if (!nearest || nearest.kind === 'obstacle' || nearest.kind === 'receiver') {
        if (nearest?.kind === 'receiver') nearest.item.active = true;
        break;
      }

      const mirror = nearest.item;
      const dot = direction.x * mirror.normal.x + direction.y * mirror.normal.y;
      direction = normalize({
        x: direction.x - 2 * dot * mirror.normal.x,
        y: direction.y - 2 * dot * mirror.normal.y
      });
      if (!direction) break;
      origin = addScaled(end, direction, 0.05);
      remaining = Math.max(0, remaining - 0.05);
      lastMirror = mirror.deviceId;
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

  update(states) {
    this.result = traceLightNetwork(this.network, states, this.obstacles);
    return this.result;
  }

  render(ctx) {
    for (const segment of this.result.segments) {
      ctx.save();
      ctx.strokeStyle = segment.hitType === 'receiver' ? '#fff6b0' : '#9feaff';
      ctx.globalAlpha = segment.hitType === 'obstacle' ? 0.38 : 0.92;
      ctx.lineWidth = 4;
      ctx.shadowColor = '#b9f4ff';
      ctx.shadowBlur = 12;
      ctx.beginPath();
      ctx.moveTo(segment.from.x, segment.from.y);
      ctx.lineTo(segment.to.x, segment.to.y);
      ctx.stroke();
      ctx.restore();
    }
    for (const receiver of this.result.receivers) {
      ctx.save();
      ctx.globalAlpha = receiver.active ? 1 : 0.3;
      ctx.fillStyle = receiver.active ? '#fff4a8' : '#9db7c7';
      ctx.strokeStyle = '#eafcff';
      ctx.lineWidth = 3;
      ctx.shadowColor = receiver.active ? '#fff4a8' : 'transparent';
      ctx.shadowBlur = receiver.active ? 18 : 0;
      ctx.beginPath();
      ctx.arc(receiver.x, receiver.y, receiver.radius ?? 24, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.restore();
    }
  }
}
