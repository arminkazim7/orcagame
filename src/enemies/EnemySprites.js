import { drawCharacterSprite, getCharacterSprites, registerCharacterSprites } from '../player/CharacterSprites.js';

// Enemy sheets share one template: 4 columns x 5 rows of 256 px square frames, facing right.
// Rows: idle, move, telegraph, attack, hurt. Enemies that are defeated vanish, so there is no defeat row.
export const ENEMY_GRID = Object.freeze({ columns: 4, frameWidth: 256, frameHeight: 256 });
export const ENEMY_STATES = Object.freeze({ idle: 0, move: 1, telegraph: 2, attack: 3, hurt: 4 });
export const ENEMY_DRAW_SCALE = 1.6;

const STATE_FALLBACKS = Object.freeze({ telegraph: ['attack', 'idle'], attack: ['telegraph', 'idle'], hurt: ['idle'], move: ['idle'], idle: [] });
const enemySheet = type => () => new URL(`../assets/enemies/${type}/sheet.svg`, import.meta.url).href;

export function registerEnemySprites(type, overrides = {}) {
  registerCharacterSprites(`enemy:${type}`, {
    layout: { ...ENEMY_GRID, rows: Object.keys(ENEMY_STATES).length },
    states: ENEMY_STATES,
    fps: { default: 6, move: 8, telegraph: 8, attack: 10, hurt: 24 },
    sheet: enemySheet(type),
    drawScale: ENEMY_DRAW_SCALE,
    ...overrides
  });
}

export function resolveEnemyState(manifest, wanted) {
  for (const name of [wanted, ...(STATE_FALLBACKS[wanted] ?? ['idle'])]) if (Object.hasOwn(manifest.states, name)) return name;
  return 'idle';
}

// Per-type attack state machines: [state field, telegraph value, attack value], or a timer for shooters.
const PHASES = {
  swordfish: ['chargeState', 'windup', 'charge'], barracuda: ['chaseState', 'windup', 'dash'],
  piranha: ['biteState', null, 'bite'], undertowEel: ['lungeState', 'windup', 'lunge'], frostWisp: ['blinkState', null, 'vanish']
};
const SHOOTERS = { shooter: 'fireTimer', electricRay: 'fireTimer', lionfish: 'spineTimer', lanternfish: 'lureTimer' };

export function chooseEnemyState(e) {
  if (e.hitFlash > 0) return 'hurt';
  const phase = PHASES[e.type];
  if (phase) {
    const value = e[phase[0]];
    if (value === phase[2]) return 'attack';
    if (phase[1] && value === phase[1]) return 'telegraph';
    return 'move';
  }
  if (e.type === 'razorfin') return e.dashing ? 'attack' : (e.dashTimer < .3 ? 'telegraph' : 'move');
  const timer = SHOOTERS[e.type];
  if (timer) return e[timer] > 0 && e[timer] < .4 ? 'telegraph' : 'idle';
  if (e.type === 'bubbleMine') return e.burstTimer > 0 ? 'attack' : 'idle';
  return e.type === 'walker' || e.type === 'flyer' || e.type === 'clownfish' || e.type === 'angelfish' ? 'move' : 'idle';
}

// Each world tints its enemies (a canvas filter on the shared sheet, so no extra art) and hard mode looks fiercer.
const WORLD_FILTERS = ['', 'hue-rotate(45deg)', 'hue-rotate(165deg)', 'hue-rotate(-35deg) saturate(.9)', 'hue-rotate(205deg)', 'hue-rotate(95deg) saturate(1.1)', 'hue-rotate(-65deg)'];
const HARD_FILTER = 'saturate(1.35) contrast(1.1)';

export function enemyFilter(e) {
  const world = WORLD_FILTERS[Math.max(0, Math.floor(((e.level ?? 1) - 1) / 3))] ?? '';
  return [world, e.difficultyKey === 'hard' ? HARD_FILTER : ''].filter(Boolean).join(' ') || 'none';
}

/** Draws at the enemy centre (the caller has translated there and mirrored for facing). False = use the procedural art. */
export function drawEnemySprite(g, e) {
  const id = `enemy:${e.type}`;
  const manifest = getCharacterSprites(id);
  if (!manifest) return false;
  const size = Math.max(e.w, e.h) * (manifest.drawScale ?? ENEMY_DRAW_SCALE);
  const filter = enemyFilter(e);
  const tinted = filter !== 'none' && 'filter' in g;
  if (tinted) { g.save(); g.filter = filter; }
  const drawn = drawCharacterSprite(g, id, -size / 2, -size / 2, size, size, { state: resolveEnemyState(manifest, chooseEnemyState(e)), time: e.t ?? 0 });
  if (tinted) g.restore();
  return drawn;
}
