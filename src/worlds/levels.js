import { GAME_CONFIG } from '../game-config.js';
import { AUTHORED_LEVELS, WORLD_THEMES } from './level-data.js';
import { PUZZLE_LEVELS, BONUS_PUZZLE_LEVELS, FINAL_CONVERGENCE_PUZZLE } from './puzzle-data.js';

const LEVEL_LENGTH_MULTIPLIER = 5;
const AUTHORED_SEGMENT_WIDTH = 4800;

/** Tile an authored course five times, alternating direction to keep the extended route varied. */
function expandAuthoredLayout(authored) {
  const platforms = [], hazards = [], decorations = [], enemySpawnPoints = [], pickups = [];
  for (let section = 0; section < LEVEL_LENGTH_MULTIPLIER; section++) {
    const offset = section * AUTHORED_SEGMENT_WIDTH;
    const mirrored = section % 2 === 1 && section < LEVEL_LENGTH_MULTIPLIER - 1;
    const mapX = (x, width = 0) => offset + (mirrored ? AUTHORED_SEGMENT_WIDTH - x - width : x);
    const platformOffset = platforms.length;
    for (const platform of authored.platforms) {
      platforms.push({
        ...platform,
        id: section === 0 ? platform.id : `${platform.id}-stretch-${section + 1}`,
        x: mapX(platform.x, platform.w)
      });
    }
    for (const hazard of authored.hazards) {
      hazards.push({
        ...hazard,
        id: section === 0 ? hazard.id : `${hazard.id}-stretch-${section + 1}`,
        x: mapX(hazard.x, hazard.w)
      });
    }
    for (const decoration of authored.decorations) {
      decorations.push({ ...decoration, x: mapX(decoration.x) });
    }
    for (const point of authored.enemySpawnPoints) {
      enemySpawnPoints.push({ ...point, x: mapX(point.x), platform: point.platform + platformOffset });
    }
    for (const [x, y, type] of authored.pickups) pickups.push([mapX(x), y, type]);
  }
  return { platforms, hazards, decorations, enemySpawnPoints, pickups };
}

export function createLevel(levelNumber) {
  const number = Number(levelNumber);
  if (!Number.isInteger(number) || number < 1 || number > GAME_CONFIG.progression.totalLevels) {
    throw new RangeError(`Level must be between 1 and ${GAME_CONFIG.progression.totalLevels}`);
  }
  const authored = AUTHORED_LEVELS[number - 1];
  if (!authored || authored.number !== number) throw new Error(`Missing authored layout for level ${number}`);
  const worldIndex = Math.floor((number - 1) / 3);
  const world = GAME_CONFIG.worlds[worldIndex];
  // All 21 regular campaign levels use their individual authored 4,800px layouts directly.
  const usesPuzzleLayout = number <= 21;
  // Direct layouts are cloned so each runtime level owns its data (the catalogue below is deep-frozen).
  const layout = usesPuzzleLayout ? structuredClone(authored) : expandAuthoredLayout(authored);
  const levelWidth = usesPuzzleLayout ? AUTHORED_SEGMENT_WIDTH : GAME_CONFIG.physics.worldWidth;
  // Campaign routes are swim-through spaces: retain only the authored bottom terrain.
  const platforms = layout.platforms.filter(platform => platform && !platform.oneWay);
  const { hazards, decorations, pickups } = layout;
  const puzzle = PUZZLE_LEVELS[number] ?? null;
  const occupiedPuzzleDevices = (puzzle?.devices ?? []).filter(device => device.type !== 'receiver');
  const nearestFloor = (authoredX, minimumDeviceClearance = 0, enemySpawn = false, avoidHazards = false) => {
    const inset = enemySpawn ? 20 : 12;
    const trailingInset = enemySpawn ? 50 : 42;
    const candidates = [];
    for (const platform of platforms) {
      const minX = platform.x + inset;
      const maxX = platform.x + platform.w - trailingInset;
      const preferredX = Math.max(minX, Math.min(maxX, authoredX));
      const addCandidate = x => {
        const clearance = occupiedPuzzleDevices.length
          ? Math.min(...occupiedPuzzleDevices.map(device => Math.abs(x - device.x)))
          : Infinity;
        const hazardClearance = hazards.reduce((minimum, hazard) => {
          const distance = x + 30 <= hazard.x ? hazard.x - (x + 30) : x >= hazard.x + hazard.w ? x - (hazard.x + hazard.w) : -1;
          return Math.min(minimum, distance);
        }, Infinity);
        candidates.push({ platform, x, distance: Math.abs(x - authoredX), clearance, hazardClearance });
      };
      addCandidate(preferredX);
      for (let x = minX; x <= maxX; x += 20) addCandidate(x);
    }
    const safe = candidates.filter(candidate => candidate.clearance >= minimumDeviceClearance && (!avoidHazards || candidate.hazardClearance >= 0));
    const pool = safe.length ? safe : candidates;
    return pool.sort((a, b) => a.distance - b.distance || b.clearance - a.clearance)[0];
  };
  const enemySpawnPoints = layout.enemySpawnPoints.map(point => {
    const support = nearestFloor(point.x, 250, true);
    return { ...point, x: support.x, platform: platforms.indexOf(support.platform) };
  });
  const collectibles = pickups.map(([authoredX, _authoredY, type], index) => {
    const support = nearestFloor(authoredX, 0, false, true);
    return {
      id: `${type}-${number}-${index + 1}`, type: type === 'checkpoint' ? 'checkpoint' : type === 'life' ? 'life' : 'powerup',
      ...(type !== 'checkpoint' && type !== 'life' ? { powerUp: type } : {}),
      x: support.x, y: support.platform.y - (type === 'checkpoint' ? 15 : 38)
    };
  });
  // One pearl clam in each campaign world (levels 1, 4, 7, 10, 13, 16, 19).
  const pearlClamSpots = { 1: [1080, 382], 4: [1280, 382], 7: [1180, 382], 10: [1280, 382], 13: [1180, 382], 16: [1280, 382], 19: [1180, 382] };
  if (pearlClamSpots[number]) {
    const [x, y] = pearlClamSpots[number];
    collectibles.push({ id: `pearl-clam-${number}`, type: 'pearl', x, y });
  }
  // Introduce Double Shot once in each world, on a safe section of solid floor.
  if ([2, 5, 8, 11, 14, 17, 20].includes(number)) {
    const targetX = 2400;
    const support = platforms.filter(platform => !platform.oneWay).reduce((best, platform) => {
      const x = Math.max(platform.x + 12, Math.min(platform.x + platform.w - 42, targetX));
      const distance = Math.abs(x - targetX);
      return !best || distance < best.distance ? { platform, x, distance } : best;
    }, null);
    if (support) collectibles.push({
      id: `double-shot-${number}`, type: 'powerup', powerUp: 'double-shot',
      x: support.x, y: support.platform.y - 36
    });
  }
  const badgeFloor = platforms[Math.floor(platforms.length / 2)];
  collectibles.push({ id: `badge-${number}`, type: 'badge', badgeId: number,
    x: badgeFloor.x + Math.floor(badgeFloor.w / 2) - 15, y: badgeFloor.y - 38 });
  const bossFloor = platforms.filter(platform => !platform.oneWay).at(-1);
  return {
    id: `level-${String(number).padStart(2, '0')}`, number,
    name: `${world.name} — Dive ${((number - 1) % 3) + 1}`,
    world, worldIndex: worldIndex + 1, width: levelWidth,
    height: GAME_CONFIG.physics.worldHeight, upperBound: GAME_CONFIG.physics.upperBound, gravity: GAME_CONFIG.physics.gravity,
    platforms, hazards, decorations, enemySpawnPoints,
    collectibles,
    ...(number >= 13 && number <= 15 ? {
      breathZone: {
        label: 'ARCTIC UNDER-ICE AIR',
        bounds: { x: 0, y: 70, w: levelWidth, h: GAME_CONFIG.physics.groundY - 70 },
        holes: [480, 1510, 2580, 3690, 4470].map((x, index) => ({
          id: `arctic-breathing-hole-${number}-${index + 1}`,
          x: Math.max(0, Math.min(levelWidth - 190, x - 95)), y: 70, w: 190, h: 180
        })),
        settings: { maxAir: 100, drainPerSecond: 4, refillPerSecond: 40, warningAt: 30, graceMs: 5000, damageIntervalMs: 2500 }
      }
    } : {}),
    ...(number >= 16 && number <= 18 ? {
      pressureZone: {
        label: 'HADAL CRUSH DEPTH',
        bounds: { x: 0, y: 70, w: levelWidth, h: GAME_CONFIG.physics.groundY - 70 },
        domes: ({
          16: [
            { id: 'hadal-16-entry-dome', x: 80, y: 220, w: 260, h: 170 },
            { id: 'hadal-16-gallery-dome', x: 1320, y: 220, w: 260, h: 170, when: { deviceId: 'north-deflector', value: 2 } },
            { id: 'hadal-16-sponge-dome', x: 2470, y: 220, w: 260, h: 170, when: { deviceId: 'hidden-sponge-receiver', value: true } },
            { id: 'hadal-16-transit-dome', x: 3500, y: 220, w: 260, h: 170, when: { deviceId: 'lower-lock-valve', value: true } }
          ],
          17: [
            { id: 'hadal-17-entry-dome', x: 80, y: 220, w: 260, h: 170 },
            { id: 'hadal-17-west-dome', x: 650, y: 220, w: 260, h: 170, when: { deviceId: 'hidden-smoker-receiver', value: true } },
            { id: 'hadal-17-smoker-dome', x: 2050, y: 220, w: 260, h: 170, when: { deviceId: 'smoker-burst-valve', value: true } },
            { id: 'hadal-17-east-dome', x: 3500, y: 220, w: 260, h: 170, when: { deviceId: 'east-basalt-baffle', value: 3 } }
          ],
          18: [
            { id: 'hadal-18-entry-dome', x: 80, y: 220, w: 260, h: 170 },
            { id: 'hadal-18-intake-dome', x: 1320, y: 220, w: 260, h: 170, when: { deviceId: 'intake-deflector', value: 2 } },
            { id: 'hadal-18-coil-dome', x: 2870, y: 220, w: 260, h: 170, when: { deviceId: 'pressure-coil', value: true } },
            { id: 'hadal-18-engine-dome', x: 4100, y: 220, w: 260, h: 170, when: { deviceId: 'engine-heart', value: true } }
          ]
        })[number],
        settings: { maxExposure: 100, exposurePerSecond: 16, recoveryPerSecond: 32, warningAt: 60, graceMs: 5000, damageIntervalMs: 2500 }
      }
    } : {}),
    start: { x: 80, y: GAME_CONFIG.physics.groundY - 48 },
    exit: { x: levelWidth - 110, y: GAME_CONFIG.physics.groundY - 90, w: 70, h: 90 },
    puzzle,
    bioluminescence: worldIndex === 2 ? {
      enabled: true, ambientAlpha: 0.72, playerRadius: 184, sporeRadius: 96,
      sources: ({
        7: [
          { id: 'trench-glowfish-west', x: 520, y: 300, radius: 138, kind: 'glowfish' },
          { id: 'trench-glowfish-east', x: 2360, y: 270, radius: 152, kind: 'glowfish' },
          { id: 'trench-glow-sponge', x: 4210, y: 250, radius: 116, kind: 'sponge' }
        ],
        8: [
          { id: 'abyss-glowfish-west', x: 960, y: 315, radius: 142, kind: 'glowfish' },
          { id: 'abyss-glow-crystal', x: 2300, y: 300, radius: 126, kind: 'crystal' },
          { id: 'abyss-glow-sponge', x: 4200, y: 250, radius: 118, kind: 'sponge' }
        ],
        9: [
          { id: 'rift-glowfish-west', x: 1250, y: 315, radius: 144, kind: 'glowfish' },
          { id: 'rift-glow-crystal', x: 2460, y: 280, radius: 132, kind: 'crystal' },
          { id: 'rift-glowfish-east', x: 3830, y: 300, radius: 148, kind: 'glowfish' }
        ]
      })[number]
    } : null,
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
  const source = createLevel(n * 3);
  const bossId = BONUS_BOSS_IDS[n - 1];
  const bonusBackdrop = BONUS_BACKDROPS[n - 1];
  return {
    ...source,
    id: 'bonus-' + String(n).padStart(2,'0'),
    bonus: true,
    bonusIndex: n,
    name: source.world.name + ' — Echo ' + n,
    puzzle: structuredClone(BONUS_PUZZLE_LEVELS[n]),
    breathZone: null, // W-5 is authored for the main Arctic campaign route only.
    pressureZone: null, // W-6 is authored for the main Hadal campaign route only.
    collectibles: source.collectibles.filter(item => item.type !== 'badge').map(item => ({...item,id:'bonus-' + n + '-' + item.id})),
    hazards: source.hazards.map((item,i) => ({...item,id:'bonus-' + n + '-' + item.id,x:item.x+(i%2===0?180:0)})),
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
  const bossFloor = source.platforms.filter(platform => !platform.oneWay).at(-1);
  return { ...source, id:'final-convergence', bonus:false, finalStage:true,
    name:'The Convergence — Heart of All Realms',
    puzzle: structuredClone(FINAL_CONVERGENCE_PUZZLE),
    collectibles:source.collectibles.map(item=>({...item,id:'final-'+item.id})),
    hazards:source.hazards.map((item,i)=>({...item,id:'final-'+item.id,x:item.x+(i%2?140:260)})),
    boss:{world:8,id:'primordial-convergence',arena:{x:bossFloor.x,y:GAME_CONFIG.physics.groundY,w:bossFloor.w,h:250}},
    background:['#090d2c','#38285e'],
    theme:{terrain:'#25284e',trim:'#8ce9e4',accent:'#f5bd72',detail:'#fff2cf',style:'convergence'},
    bonusBackdrop:{style:'convergence',palette:['#090d2c','#38285e'],theme:{terrain:'#25284e',trim:'#8ce9e4',accent:'#f5bd72',detail:'#fff2cf'},glow:'#b8fff0',motif:'seven realm fragments orbiting a luminous central rift'}
  };
}
