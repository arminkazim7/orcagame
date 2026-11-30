import { GAME_CONFIG } from '../game-config.js';
import { AUTHORED_LEVELS, WORLD_THEMES } from './level-data.js';

const AUTHORED_SEGMENT_WIDTH = GAME_CONFIG.physics.worldWidth;
const CAMPAIGN_LENGTH_MULTIPLIER = 5;

/**
 * Builds a long campaign route from five authored-length legs. Alternate legs
 * are mirrored so the player encounters the same world language in a new
 * traversal rhythm instead of walking across one enormous stretched platform.
 * Bonus arenas opt into a single authored-length leg.
 */
export function createLevel(levelNumber, { lengthMultiplier = CAMPAIGN_LENGTH_MULTIPLIER } = {}) {
  const number = Number(levelNumber);
  if (!Number.isInteger(number) || number < 1 || number > GAME_CONFIG.progression.totalLevels) {
    throw new RangeError(`Level must be between 1 and ${GAME_CONFIG.progression.totalLevels}`);
  }
  if (!Number.isInteger(lengthMultiplier) || lengthMultiplier < 1 || lengthMultiplier > 5) {
    throw new RangeError('Level length multiplier must be an integer from 1 to 5');
  }
  const authored = AUTHORED_LEVELS[number - 1];
  if (!authored || authored.number !== number) throw new Error(`Missing authored layout for level ${number}`);
  const worldIndex = Math.floor((number - 1) / 3);
  const world = GAME_CONFIG.worlds[worldIndex];
  const segmentWidth = AUTHORED_SEGMENT_WIDTH;
  const width = segmentWidth * lengthMultiplier;
  const platforms = [];
  const hazards = [];
  const decorations = [];
  const enemySpawnPoints = [];
  const collectibles = [];

  for (let segment = 0; segment < lengthMultiplier; segment++) {
    const offset = segment * segmentWidth;
    const mirrored = segment % 2 === 1;
    const mapX = (x, itemWidth = 0) => offset + (mirrored ? segmentWidth - x - itemWidth : x);
    const idSuffix = segment === 0 ? '' : `-leg-${segment + 1}`;

    authored.platforms.forEach(platform => {
      platforms.push({
        ...platform,
        id: platform.id + idSuffix,
        x: mapX(platform.x, platform.w)
      });
    });
    authored.hazards.forEach(item => hazards.push({
      ...item, id: item.id + idSuffix, x: mapX(item.x, item.w)
    }));
    authored.decorations.forEach(item => decorations.push({
      ...item, x: mapX(item.x)
    }));
    authored.enemySpawnPoints.forEach(point => enemySpawnPoints.push({
      ...point,
      x: mapX(point.x, 36),
      platform: point.platform + segment * authored.platforms.length
    }));
    authored.pickups.forEach(([authoredX, authoredY, type], index) => {
      let x = mapX(authoredX, type === 'checkpoint' ? 30 : 30);
      let y = authoredY;
      if (type === 'checkpoint') {
        const support = platforms.reduce((best, platform) => {
          const supportedX = Math.max(platform.x + 8, Math.min(platform.x + platform.w - 38, x));
          const distance = Math.abs(supportedX - x) + Math.abs(platform.y - y) * 0.05;
          return !best || distance < best.distance ? { platform, x: supportedX, distance } : best;
        }, null);
        x = support.x;
        y = support.platform.y - 15;
      }
      collectibles.push({
        id: `${type}-${number}-${index + 1}${idSuffix}`,
        type: type === 'checkpoint' ? 'checkpoint' : type === 'life' ? 'life' : 'powerup',
        ...(type !== 'checkpoint' && type !== 'life' ? { powerUp: type } : {}),
        x, y
      });
    });
  }

  const oneWayPlatforms = platforms.filter(platform => platform.oneWay);
  const badgePlatform = oneWayPlatforms[Math.floor(oneWayPlatforms.length / 2)];
  collectibles.push({
    id: `badge-${number}`, type: 'badge', badgeId: number,
    x: badgePlatform.x + Math.floor(badgePlatform.w / 2) - 15, y: badgePlatform.y - 38
  });
  const bossFloor = platforms.filter(platform => !platform.oneWay).sort((a, b) => a.x - b.x).at(-1);
  return {
    id: `level-${String(number).padStart(2, '0')}`, number,
    name: `${world.name} — Dive ${((number - 1) % 3) + 1}`,
    world, worldIndex: worldIndex + 1, width,
    height: GAME_CONFIG.physics.worldHeight, gravity: GAME_CONFIG.physics.gravity,
    platforms, hazards, decorations, enemySpawnPoints,
    collectibles, start: { x: 80, y: GAME_CONFIG.physics.groundY - 48 },
    exit: { x: width - 110, y: GAME_CONFIG.physics.groundY - 90, w: 70, h: 90 },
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


export const BONUS_BACKDROPS = Object.freeze([{"style":"coral-reef","palette":["#180d31","#74304e"],"theme":{"terrain":"#642b48","trim":"#ff8d86","accent":"#ffbd83","detail":"#ffe0b0"},"glow":"#ff8a9e","motif":"coral arches and branching reef fans"},{"style":"sunken-ruins","palette":["#171a36","#66502f"],"theme":{"terrain":"#57462f","trim":"#d7b56e","accent":"#f0d18a","detail":"#fff0bd"},"glow":"#e9bd70","motif":"broken temple columns and carved lintels"},{"style":"deep-trench","palette":["#080b28","#39205e"],"theme":{"terrain":"#29234d","trim":"#9b77d8","accent":"#d29aff","detail":"#f0d7ff"},"glow":"#b47cff","motif":"abyssal spires and violet rift halos"},{"style":"kelp-cathedral","palette":["#061e2b","#174d43"],"theme":{"terrain":"#1c493c","trim":"#65b878","accent":"#b0e47c","detail":"#e0ffc0"},"glow":"#8de7a0","motif":"towering kelp fronds and root arches"},{"style":"whiteout-glacier","palette":["#10243e","#487da0"],"theme":{"terrain":"#426d8a","trim":"#b7e9f8","accent":"#e2fbff","detail":"#ffffff"},"glow":"#b4f5ff","motif":"jagged ice ridges and aurora ribbons"},{"style":"hadal-vent-cathedral","palette":["#020d25","#0b4054"],"theme":{"terrain":"#12364d","trim":"#25bdbb","accent":"#75f6dc","detail":"#d0fff2"},"glow":"#43f4df","motif":"black-smoker chimneys and bioluminescent vent plumes"},{"style":"ragnarok-fjord","palette":["#111b36","#355e80"],"theme":{"terrain":"#344f6d","trim":"#b9dce9","accent":"#d9c6ff","detail":"#fff3e1"},"glow":"#c4d9ff","motif":"Yggdrasil roots, rune stones and northern aurora"}]);

export const BONUS_BOSS_IDS = Object.freeze([
  'coral-warden-ascendant','ruin-colossus-echo','abyss-emperor-void',
  'kelp-guardian-thorn','ice-leviathan-whiteout','hadal-sovereign-pressure','frost-jotunn-ragnarok'
]);
export function createBonusLevel(index) {
  const n = Number(index);
  if (!Number.isInteger(n) || n < 1 || n > 7) throw new RangeError('Bonus stage must be between 1 and 7');
  const source = createLevel(n * 3, { lengthMultiplier: 1 });
  const bossId = BONUS_BOSS_IDS[n - 1];
  const bonusBackdrop = BONUS_BACKDROPS[n - 1];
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
    boss: {...source.boss,id:bossId,arena:{...source.boss.arena}},
    background: bonusBackdrop.palette,
    theme: bonusBackdrop.theme,
    bonusBackdrop
  };
}

/** One-off endgame arena unlocked after all seven Echoes are defeated. */
export function createFinalLevel() {
  const source = createBonusLevel(7);
  const bossFloor = source.platforms.filter(platform => !platform.oneWay).sort((a, b) => a.x - b.x).at(-1);
  return { ...source, id:'final-convergence', bonus:false, finalStage:true,
    name:'The Convergence — Heart of All Realms',
    collectibles:source.collectibles.map(item=>({...item,id:'final-'+item.id})),
    hazards:source.hazards.map((item,i)=>({...item,id:'final-'+item.id,x:Math.min(4400,item.x+(i%2?140:260))})),
    boss:{world:8,id:'primordial-convergence',arena:{x:bossFloor.x,y:GAME_CONFIG.physics.groundY,w:bossFloor.w,h:250}},
    background:['#090d2c','#38285e'],
    theme:{terrain:'#25284e',trim:'#8ce9e4',accent:'#f5bd72',detail:'#fff2cf',style:'convergence'},
    bonusBackdrop:{style:'convergence',palette:['#090d2c','#38285e'],theme:{terrain:'#25284e',trim:'#8ce9e4',accent:'#f5bd72',detail:'#fff2cf'},glow:'#b8fff0',motif:'seven realm fragments orbiting a luminous central rift'}
  };
}
