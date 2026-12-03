// One entry per boss that has sprite art. Bosses without a manifest or ready sheet
// continue to use the procedural renderer in index.js.
import { registerCharacterSprites } from '../player/CharacterSprites.js';

export const BOSS_GRID = Object.freeze({ columns: 4, frameWidth: 512, frameHeight: 512 });
export const BOSS_STATES = Object.freeze({ idle: 0, move: 1, telegraph: 2, attack: 3, hurt: 4, defeat: 5 });
export const BOSS_DRAW_SCALE = 1.6;

const bossSheet = id => () => new URL(`../assets/bosses/${id}/sheet.svg`, import.meta.url).href;

export function registerBossSprites(id, overrides = {}) {
  registerCharacterSprites(id, {
    layout: { ...BOSS_GRID, rows: Object.keys(BOSS_STATES).length },
    states: BOSS_STATES,
    fps: { default: 6, move: 7, telegraph: 8, attack: 10, hurt: 24, defeat: 3 },
    sheet: bossSheet(id),
    drawScale: BOSS_DRAW_SCALE,
    ...overrides
  });
}

registerBossSprites('coral-warden');
registerBossSprites('ruin-colossus');
registerBossSprites('frost-jotunn');
registerBossSprites('abyss-emperor');
registerBossSprites('hadal-sovereign');
registerBossSprites('kelp-guardian');
registerBossSprites('ice-leviathan');
registerBossSprites('primordial-convergence');
registerBossSprites('coral-warden-ascendant');
registerBossSprites('ruin-colossus-echo');
registerBossSprites('abyss-emperor-void');
registerBossSprites('kelp-guardian-thorn');
registerBossSprites('ice-leviathan-whiteout');
registerBossSprites('hadal-sovereign-pressure');
registerBossSprites('frost-jotunn-ragnarok');
