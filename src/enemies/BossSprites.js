import { drawCharacterSprite, getCharacterSprites } from '../player/CharacterSprites.js';
import { DEFEAT_ANIMATION_DURATION } from './bosses.js';
import './bossManifests.js';

export const BOSS_STATE_FALLBACKS = Object.freeze({
  telegraph: ['attack', 'idle'],
  attack: ['telegraph', 'idle'],
  hurt: ['idle'],
  defeat: ['hurt', 'idle'],
  move: ['idle'],
  idle: []
});

export function resolveBossState(manifest, wanted) {
  for (const name of [wanted, ...(BOSS_STATE_FALLBACKS[wanted] ?? ['idle'])]) {
    if (Object.hasOwn(manifest.states, name)) return name;
  }
  return 'idle';
}

/** Choose the visual state from combat state only; sprite animation never affects combat. */
export function chooseBossState(boss, anim = boss.animationTime ?? 0) {
  if (boss.defeated) return { state: 'defeat', time: DEFEAT_ANIMATION_DURATION - Math.max(0, boss.defeatTimer) };
  if (boss.hitFlash > 0) return { state: 'hurt', time: Math.max(0, 0.12 - boss.hitFlash) };
  const interval = Math.max(0.25, boss.def.attackInterval * (boss.phase === 2 ? 0.65 : 1));
  const dash = boss.dashState?.phase;
  if (dash === 'dashing') return { state: 'attack', time: anim };
  if (dash === 'telegraph') return { state: 'telegraph', time: anim };
  const sinceShot = interval - boss.attackTimer;
  if (sinceShot >= 0 && sinceShot < 0.35) return { state: 'attack', time: sinceShot };
  if (boss.attackTimer / interval < 0.25) return { state: 'telegraph', time: anim };
  return { state: boss.def.walkSpeed > 0 ? 'move' : 'idle', time: anim };
}

/** Draw at the already-translated boss centre. False preserves the procedural fallback. */
export function drawBossSprite(ctx, boss, anim = boss.animationTime ?? 0) {
  const manifest = getCharacterSprites(boss.id);
  if (!manifest) return false;
  const { state, time } = chooseBossState(boss, anim);
  const size = Math.max(boss.w, boss.h) * (manifest.drawScale ?? 1.6);
  return drawCharacterSprite(ctx, boss.id, -size / 2, -size / 2, size, size, {
    state: resolveBossState(manifest, state), time, facing: boss.dir < 0 ? -1 : 1
  });
}
