import { GAME_CONFIG } from '../game-config.js';
import { AUTHORED_LEVELS, WORLD_THEMES } from './level-data.js';

export function createLevel(levelNumber) {
  const number = Number(levelNumber);
  if (!Number.isInteger(number) || number < 1 || number > GAME_CONFIG.progression.totalLevels) {
    throw new RangeError(`Level must be between 1 and ${GAME_CONFIG.progression.totalLevels}`);
  }
  const authored = AUTHORED_LEVELS[number - 1];
  if (!authored || authored.number !== number) throw new Error(`Missing authored layout for level ${number}`);
  const worldIndex = Math.floor((number - 1) / 3);
  const world = GAME_CONFIG.worlds[worldIndex];
  const platforms = authored.platforms.map(platform => ({ ...platform }));
  const collectibles = authored.pickups.map(([authoredX,authoredY,type], index) => {
    let x = authoredX, y = authoredY;
    if (type === 'checkpoint') {
      const support = platforms.reduce((best, platform) => {
        const supportedX = Math.max(platform.x + 8, Math.min(platform.x + platform.w - 38, authoredX));
        const distance = Math.abs(supportedX - authoredX) + Math.abs(platform.y - authoredY) * 0.05;
        return !best || distance < best.distance ? { platform, x: supportedX, distance } : best;
      }, null);
      x = support.x;
      y = support.platform.y - 15;
    }
    return {
      id: `${type}-${number}-${index + 1}`, type: type === 'checkpoint' ? 'checkpoint' : type === 'life' ? 'life' : 'powerup',
      ...(type !== 'checkpoint' && type !== 'life' ? { powerUp: type } : {}), x, y
    };
  });
  const badgePlatform = platforms.filter(platform => platform.oneWay).at(Math.floor(platforms.filter(platform => platform.oneWay).length / 2));
  collectibles.push({ id: `badge-${number}`, type: 'badge', badgeId: number,
    x: badgePlatform.x + Math.floor(badgePlatform.w / 2) - 15, y: badgePlatform.y - 38 });
  const bossFloor = platforms.filter(platform => !platform.oneWay).at(-1);
  return {
    id: `level-${String(number).padStart(2, '0')}`, number,
    name: `${world.name} — Dive ${((number - 1) % 3) + 1}`,
    world, worldIndex: worldIndex + 1, width: GAME_CONFIG.physics.worldWidth,
    height: GAME_CONFIG.physics.worldHeight, gravity: GAME_CONFIG.physics.gravity,
    platforms, hazards: authored.hazards.map(item => ({ ...item })),
    decorations: authored.decorations.map(item => ({ ...item })),
    enemySpawnPoints: authored.enemySpawnPoints.map(point => ({ ...point })),
    collectibles, start: { x: 80, y: GAME_CONFIG.physics.groundY - 48 },
    exit: { x: GAME_CONFIG.physics.worldWidth - 110, y: GAME_CONFIG.physics.groundY - 90, w: 70, h: 90 },
    boss: number % 3 === 0 ? { world: worldIndex + 1, id: world.bossId,
      arena: { x: bossFloor.x, y: GAME_CONFIG.physics.groundY, w: bossFloor.w, h: 210 } } : null,
    background: world.palette, theme: WORLD_THEMES[world.id]
  };
}

const deepFreeze = value => {
  if (value && typeof value === 'object' && !Object.isFrozen(value)) {
    Object.freeze(value);
    for (const child of Object.values(value)) deepFreeze(child);
  }
  return value;
};

// Immutable catalogue for menus/tests. Runtime code must call createLevel() for a fresh run.
export const LEVELS = deepFreeze(Array.from({ length: GAME_CONFIG.progression.totalLevels }, (_, index) => createLevel(index + 1)));


export const BONUS_BOSS_IDS = Object.freeze([
  'coral-warden-ascendant','ruin-colossus-echo','abyss-emperor-void',
  'kelp-guardian-thorn','ice-leviathan-whiteout','hadal-sovereign-pressure','frost-jotunn-ragnarok'
]);
export function createBonusLevel(index) {
  const n = Number(index);
  if (!Number.isInteger(n) || n < 1 || n > 7) throw new RangeError('Bonus stage must be between 1 and 7');
  const source = createLevel(n * 3);
  const bossId = BONUS_BOSS_IDS[n - 1];
  return {
    ...source,
    id: 'bonus-' + String(n).padStart(2,'0'),
    bonus: true,
    bonusIndex: n,
    name: source.world.name + ' — Echo ' + n,
    collectibles: source.collectibles.filter(item => item.type !== 'badge').map(item => ({...item,id:'bonus-' + n + '-' + item.id})),
    hazards: source.hazards.map((item,i) => ({...item,id:'bonus-' + n + '-' + item.id,x:Math.min(4500,item.x+(i%2===0?180:0))})),
    platforms: source.platforms.map((item,i) => ({...item,y:item.oneWay?Math.max(300,item.y+(i%2?12:-10)):item.y})),
    enemySpawnPoints: source.enemySpawnPoints.map(item => ({...item})),
    boss: {...source.boss,id:bossId,arena:{...source.boss.arena}}
  };
}
