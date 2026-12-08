import { GAME_CONFIG } from '../game-config.js';

const MAX_LIGHTS = 12;
const MAX_PLAYER_LIGHTS = 2;
const MAX_AUTHORED_LIGHTS = 8;
const MAX_RADIUS = 280;
const EPSILON = 1e-6;

const validLight = light => light && Number.isFinite(light.x) && Number.isFinite(light.y) &&
  Number.isFinite(light.radius) && light.radius > 0;
const boundedRadius = (value, fallback, maximum) =>
  Math.max(1, Math.min(maximum, Number.isFinite(value) ? value : fallback));

function rayRectDistance(origin, direction, rect, maximum) {
  let near = 0, far = maximum;
  for (const [position, velocity, minimum, limit] of [
    [origin.x, direction.x, rect.x, rect.x + rect.w],
    [origin.y, direction.y, rect.y, rect.y + rect.h]
  ]) {
    if (Math.abs(velocity) < EPSILON) {
      if (position < minimum || position > limit) return maximum;
      continue;
    }
    let a = (minimum - position) / velocity;
    let b = (limit - position) / velocity;
    if (a > b) [a, b] = [b, a];
    near = Math.max(near, a);
    far = Math.min(far, b);
    if (near > far) return maximum;
  }
  return near > EPSILON ? Math.min(maximum, near) : maximum;
}

/** Bounded visibility polygon: cast only toward authored rectangle corners. */
export function traceLightVisibility(light, obstacles = []) {
  if (!validLight(light)) return [];
  const angles = Array.from({ length: 32 }, (_, index) => index / 32 * Math.PI * 2);
  for (const rect of obstacles) {
    if (!rect || rect.blocksLight === false || ![rect.x, rect.y, rect.w, rect.h].every(Number.isFinite) ||
        rect.w <= 0 || rect.h <= 0) continue;
    for (const [x, y] of [[rect.x, rect.y], [rect.x + rect.w, rect.y],
      [rect.x + rect.w, rect.y + rect.h], [rect.x, rect.y + rect.h]]) {
      const angle = Math.atan2(y - light.y, x - light.x);
      angles.push(angle - 0.0001, angle, angle + 0.0001);
    }
  }
  angles.sort((a, b) => a - b);
  const radius = Math.min(MAX_RADIUS, light.radius);
  return angles.map(angle => {
    const direction = { x: Math.cos(angle), y: Math.sin(angle) };
    let distance = radius;
    for (const obstacle of obstacles) {
      if (!obstacle || obstacle.blocksLight === false) continue;
      distance = Math.min(distance, rayRectDistance(light, direction, obstacle, radius));
    }
    return { x: light.x + direction.x * distance, y: light.y + direction.y * distance };
  });
}

/**
 * Supplies a modest ambient darkness layer and bounded local light sources.
 * Player lanterns and seedshot spores move with their owners/projectiles;
 * authored glowfish are stable, deterministic world-space lights.
 */
export class BioluminescenceSystem {
  constructor() {
    this.config = null;
    this.sources = [];
    this.obstacles = [];
    this.ambientAlpha = 0;
    this.maskCanvas = null;
  }

  update(config, players = [], projectiles = [], obstacles = []) {
    this.config = config ?? null;
    if (!config?.enabled) {
      this.sources = [];
      this.obstacles = [];
      this.ambientAlpha = 0;
      return this.sources;
    }
    const requestedAmbient = Number.isFinite(config.ambientAlpha) ? config.ambientAlpha : 0.66;
    this.ambientAlpha = Math.max(0, Math.min(0.82, requestedAmbient));
    const sources = [];
    // Reserve slots for both co-op players before authored scenery lights.
    for (const player of players) {
      if (sources.length >= MAX_PLAYER_LIGHTS) break;
      if (!player?.alive) continue;
      sources.push({
        id: `player-lantern-${sources.length}`,
        x: player.x + player.width / 2, y: player.y + player.height / 2,
        radius: boundedRadius(config.playerRadius, 176, MAX_RADIUS), kind: 'lantern'
      });
    }
    let authoredCount = 0;
    for (const light of config.sources ?? []) {
      if (authoredCount >= MAX_AUTHORED_LIGHTS || sources.length >= MAX_LIGHTS) break;
      if (validLight(light)) {
        sources.push({ ...light, radius: Math.min(MAX_RADIUS, light.radius) });
        authoredCount += 1;
      }
    }
    for (const projectile of projectiles) {
      if (sources.length >= MAX_LIGHTS) break;
      if (!projectile || projectile.kind !== 'seedshot' || projectile.consumed || projectile.alive === false) continue;
      sources.push({
        id: `glow-spore-${sources.length}`, x: projectile.x, y: projectile.y,
        radius: boundedRadius(config.sporeRadius, 92, 112), kind: 'spore'
      });
    }
    this.sources = sources;
    this.obstacles = obstacles.filter(item => item && item.blocksLight !== false &&
      [item.x, item.y, item.w, item.h].every(Number.isFinite) && item.w > 0 && item.h > 0);
    return this.sources;
  }

  render(ctx, cameraX = 0, cameraY = 0, hazards = []) {
    if (!this.ambientAlpha || !this.sources.length || !ctx?.canvas?.ownerDocument?.createElement) return false;
    const canvas = ctx.canvas;
    if (!this.maskCanvas) this.maskCanvas = canvas.ownerDocument.createElement('canvas');
    const mask = this.maskCanvas;
    // LevelRenderer draws in logical canvas coordinates even when the backing
    // store is enlarged for device-pixel-ratio rendering.
    const width = GAME_CONFIG.canvas.width;
    const height = GAME_CONFIG.canvas.height;
    if (mask.width !== width) mask.width = width;
    if (mask.height !== height) mask.height = height;
    const layer = mask.getContext('2d');
    if (!layer) return false;
    // Re-establish the base blend mode every frame; destination-out is only
    // for cutting visibility windows from this frame's fresh darkness layer.
    layer.globalCompositeOperation = 'source-over';
    layer.fillStyle = `rgba(1, 7, 24, ${this.ambientAlpha})`;
    layer.fillRect(0, 0, mask.width, mask.height);
    layer.globalCompositeOperation = 'destination-out';
    for (const source of this.sources) {
      const x = source.x - cameraX, y = source.y - cameraY;
      if (x + source.radius < 0 || y + source.radius < 0 ||
          x - source.radius > mask.width || y - source.radius > mask.height) continue;
      const polygon = traceLightVisibility(source, this.obstacles);
      if (polygon.length < 3) continue;
      layer.save();
      layer.beginPath();
      layer.moveTo(polygon[0].x - cameraX, polygon[0].y - cameraY);
      for (let index = 1; index < polygon.length; index += 1) {
        layer.lineTo(polygon[index].x - cameraX, polygon[index].y - cameraY);
      }
      layer.closePath();
      layer.clip();
      const gradient = layer.createRadialGradient(x, y, 0, x, y, source.radius);
      gradient.addColorStop(0, 'rgba(0,0,0,1)');
      gradient.addColorStop(0.72, 'rgba(0,0,0,0.88)');
      gradient.addColorStop(1, 'rgba(0,0,0,0)');
      layer.fillStyle = gradient;
      layer.beginPath();
      layer.arc(x, y, source.radius, 0, Math.PI * 2);
      layer.fill();
      layer.restore();
    }
    ctx.drawImage(mask, 0, 0);
    // Hazard silhouettes remain faintly visible through the darkness; shape,
    // not hue, carries the warning cue.
    ctx.save();
    ctx.strokeStyle = 'rgba(235, 246, 255, 0.24)';
    ctx.lineWidth = 2;
    for (const hazard of hazards) {
      ctx.strokeRect(hazard.x - cameraX, hazard.y - cameraY, hazard.w, hazard.h);
    }
    ctx.restore();
    return true;
  }
}
