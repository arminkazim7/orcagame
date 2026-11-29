import { getDifficulty } from './difficulty.js';


/** Shared combatant protection interface (duck-typed):
 *  players/power-ups implement: getBounds(), isInvulnerable(), onDamaged?(amount, source) */

export function createEnemy(type, x, y, { level = 1, difficulty = 'easy', platform = null, rng = Math.random, idFactory = () => 0 } = {}) {
  const d = getDifficulty(difficulty);
  const base = {
    id: idFactory(),
    type,
    x, y,
    vx: 0, vy: 0,
    dead: false,
    hitFlash: 0,
    touchCooldown: 0,
    t: rng() * Math.PI * 2,
    difficultyKey: difficulty,
    palette: { walker: '#7a4fd0', flyer: '#c94f9e', shooter: '#4fae5c', razorfin: '#ed6b55', electricRay: '#45c8d8' }[type] || '#888',
  };

  if (type === 'walker') {
    return Object.assign(base, {
      w: 26, h: 24, hp: 2, speed: d.enemySpeed, dir: rng() < 0.5 ? -1 : 1,
      patrolMin: platform ? platform.x : 0,
      patrolMax: platform ? platform.x + platform.w - 26 : Infinity,
    });
  }
  if (type === 'flyer') {
    return Object.assign(base, {
      w: 24, h: 20, hp: 2, speed: d.flyerSpeed, dir: rng() < 0.5 ? -1 : 1,
      hoverAmp: 14, hoverFreq: 2.2,
      patrolMin: platform ? platform.x - 40 : 0,
      patrolMax: platform ? platform.x + platform.w + 14 : Infinity,
    });
  }
  if (type === 'razorfin') return Object.assign(base, {
    w: 34, h: 20, hp: 2, speed: d.flyerSpeed * 1.25, dir: rng() < 0.5 ? -1 : 1,
    hoverAmp: 5, hoverFreq: 4.5, dashTimer: 0.5 + rng() * 1.2,
    patrolMin: platform ? platform.x - 24 : 0,
    patrolMax: platform ? platform.x + platform.w + 24 : Infinity,
  });
  if (type === 'electricRay') return Object.assign(base, {
    w: 38, h: 24, hp: 3, speed: d.flyerSpeed * 0.72, dir: rng() < 0.5 ? -1 : 1,
    hoverAmp: 10, hoverFreq: 1.8, fireCooldown: 2.4 * d.fireRateScale,
    fireTimer: 0.8 + rng(), range: 360,
    patrolMin: platform ? platform.x - 48 : 0,
    patrolMax: platform ? platform.x + platform.w + 48 : Infinity,
  });
  // shooter
  return Object.assign(base, {
    w: 24, h: 28, hp: 3, speed: d.enemySpeed * 0.4, dir: 1,
    fireCooldown: 1.6 * d.fireRateScale, fireTimer: 0.6 + rng(),
    range: 320,
    patrolMin: platform ? platform.x : 0,
    patrolMax: platform ? platform.x + platform.w - 24 : Infinity,
  });
}

export function createProjectile(x, y, vx, vy, { owner = 'enemy', damage = 1, radius = 5, gravity = 0, color = null, ttl = 4, idFactory = () => 0 } = {}) {
  return {
    id: idFactory(), x, y, vx, vy,
    owner, damage, radius, gravity, ttl,
    color: color || (owner === 'player' ? '#ffe066' : '#ff6b6b'),
  };
}

export function createParticle(x, y, color, rng = Math.random) {
  const a = rng() * Math.PI * 2;
  const s = 40 + rng() * 120;
  return { x, y, vx: Math.cos(a) * s, vy: Math.sin(a) * s - 60, life: 0.5 + rng() * 0.4, maxLife: 0.9, size: 2 + rng() * 3, color };
}
