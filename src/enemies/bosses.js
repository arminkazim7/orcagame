import { bossHealthFor } from './difficulty.js';
import { createProjectile, createParticle } from './entities.js';
import { createBonusState, updateBonusBoss } from './bonusBosses.js';

/** Canonical boss registry: stable IDs own names, world association and combat behavior. */
export const BOSS_DEFS = {
  'coral-warden': { id:'coral-warden', world:1, name:'Coral Warden', shape:'brute', color:'#b03a2e', accent:'#e67e22', eyeColor:'#ffd166', w:96, h:92, easyHealth:32, walkSpeed:40, attackInterval:2.2, pattern:'fire-lob', projectile:{kind:'lob',color:'#ff7043',damage:2,gravity:900,speed:260} },
  'ruin-colossus': { id:'ruin-colossus', world:2, name:'Ruin Colossus', shape:'crystal', color:'#2874a6', accent:'#aed6f1', eyeColor:'#eaf6ff', w:84, h:100, easyHealth:42, walkSpeed:30, attackInterval:2.6, pattern:'ice-spread', projectile:{kind:'straight',color:'#9fd8ff',damage:1,gravity:0,speed:320} },
  'abyss-emperor': { id:'abyss-emperor', world:3, name:'Abyss Emperor', shape:'serpent', color:'#117864', accent:'#f7dc6f', eyeColor:'#fff176', w:110, h:54, easyHealth:52, walkSpeed:55, attackInterval:3.0, pattern:'dash-charge', projectile:{kind:'straight',color:'#fff59d',damage:1,gravity:300,speed:340} },
  'kelp-guardian': { id:'kelp-guardian', world:4, name:'Kelp Guardian', shape:'warden', color:'#5b2c6f', accent:'#d2b4de', eyeColor:'#ebdef0', w:90, h:104, easyHealth:62, walkSpeed:35, attackInterval:2.4, pattern:'radial-summon', projectile:{kind:'radial',color:'#bb8fce',damage:1,gravity:0,speed:240} },
  'ice-leviathan': { id:'ice-leviathan', world:5, name:'Ice Leviathan', shape:'sovereign', color:'#1c2833', accent:'#a569bd', eyeColor:'#d7bde2', w:100, h:110, easyHealth:76, walkSpeed:45, attackInterval:2.0, pattern:'teleport-barrage', projectile:{kind:'radial',color:'#c39bd3',damage:2,gravity:0,speed:280} },
  'hadal-sovereign': { id:'hadal-sovereign', pressureInterruptible:true, world:6, name:'Hadal Sovereign', shape:'serpent', color:'#092f52', accent:'#36d7d0', eyeColor:'#b9fff4', w:116, h:62, easyHealth:88, walkSpeed:52, attackInterval:1.9, pattern:'dash-charge', projectile:{kind:'straight',color:'#65f0df',damage:2,gravity:150,speed:360} },
  'frost-jotunn': { id:'frost-jotunn', world:7, name:'Frost Jötunn', shape:'crystal', color:'#547f9b', accent:'#f1f8ff', eyeColor:'#fff2bf', w:108, h:116, easyHealth:96, walkSpeed:28, attackInterval:2.1, pattern:'ice-spread', projectile:{kind:'straight',color:'#c7f1ff',damage:2,gravity:0,speed:350} },

  // Echo guardians: each runs its own rule from bonusBosses.js (see src/enemies/AGENTS.md).
  // Health is lower than the old inflated values because most of each fight is spent on the rule, not on damage uptime.
  'coral-warden-ascendant': {id:'coral-warden-ascendant',world:1,name:'Coral Warden — Crown of Tides',shape:'brute',color:'#672c62',accent:'#ffb86b',eyeColor:'#fff2a6',w:108,h:102,easyHealth:40,walkSpeed:32,attackInterval:1.9,pattern:'tide-cycle',bonusRule:'tide-cycle',projectile:{kind:'straight',color:'#ff9d73',damage:1,gravity:0,speed:300}},
  'ruin-colossus-echo': {id:'ruin-colossus-echo',world:2,name:'Ruin Colossus — Echo Titan',shape:'crystal',color:'#31506f',accent:'#f5d68a',eyeColor:'#fff4c4',w:100,h:116,easyHealth:48,walkSpeed:24,attackInterval:2.2,pattern:'echo-recall',bonusRule:'echo-recall',projectile:{kind:'straight',color:'#f4d58d',damage:1,gravity:0,speed:340}},
  'abyss-emperor-void': {id:'abyss-emperor-void',world:3,name:'Abyss Emperor — Void Crown',shape:'serpent',color:'#101c43',accent:'#d36bff',eyeColor:'#f6c6ff',w:126,h:66,easyHealth:46,walkSpeed:60,attackInterval:2.2,pattern:'void-veil',bonusRule:'void-veil',projectile:{kind:'radial',color:'#cf8aff',damage:1,gravity:0,speed:320}},
  'kelp-guardian-thorn': {id:'kelp-guardian-thorn',world:4,name:'Kelp Guardian — Thorn Sovereign',shape:'warden',color:'#164c3e',accent:'#a8f07b',eyeColor:'#f4ffb2',w:108,h:118,easyHealth:56,walkSpeed:30,attackInterval:2.0,pattern:'thorn-regrowth',bonusRule:'thorn-regrowth',projectile:{kind:'radial',color:'#a9ef83',damage:1,gravity:0,speed:280}},
  'ice-leviathan-whiteout': {id:'ice-leviathan-whiteout',world:5,name:'Ice Leviathan — Whiteout',shape:'sovereign',color:'#244d72',accent:'#f2fbff',eyeColor:'#fff',w:118,h:126,easyHealth:64,walkSpeed:40,attackInterval:2.2,pattern:'mirror-ward',bonusRule:'mirror-ward',projectile:{kind:'straight',color:'#d8f6ff',damage:1,gravity:0,speed:340}},
  'hadal-sovereign-pressure': {id:'hadal-sovereign-pressure',world:6,name:'Hadal Sovereign — Pressure King',shape:'serpent',color:'#041a35',accent:'#4ef6e6',eyeColor:'#d0fff8',w:136,h:72,easyHealth:70,walkSpeed:45,attackInterval:2.0,pattern:'pressure-wake',bonusRule:'pressure-wake',projectile:{kind:'straight',color:'#4ef6e6',damage:1,gravity:0,speed:360}},
  'frost-jotunn-ragnarok': {id:'frost-jotunn-ragnarok',world:7,name:'Frost Jötunn — Ragnarök',shape:'crystal',color:'#354b69',accent:'#f4c8ff',eyeColor:'#fff5ff',w:126,h:134,easyHealth:80,walkSpeed:20,attackInterval:2.4,pattern:'rune-sequence',bonusRule:'rune-sequence',projectile:{kind:'straight',color:'#f2caff',damage:1,gravity:0,speed:340}},
  'primordial-convergence': {id:'primordial-convergence',world:8,name:'The Primordial Convergence',shape:'sovereign',color:'#26345c',accent:'#f5bd72',eyeColor:'#ffffff',w:174,h:150,easyHealth:260,walkSpeed:24,attackInterval:1.7,pattern:'convergence',projectile:{kind:'radial',color:'#9df5e7',damage:2,gravity:0,speed:330}},
};

export const DEFEAT_ANIMATION_DURATION = 1.4;

export function createBoss(bossId, difficultyKey, arena) {
  const def = BOSS_DEFS[bossId];
  if (!def) throw new Error(`No boss defined for ID ${bossId}.`);
  const maxHealth = bossHealthFor(def.easyHealth, difficultyKey);
  return {
    id: def.id, def, world: def.world, arena,
    x: arena.x + arena.w / 2 - def.w / 2,
    y: arena.y - def.h,
    vx: 0, vy: 0, dir: -1, w: def.w, h: def.h,
    health: maxHealth, maxHealth,
    attackTimer: def.attackInterval * 0.6,
    dashState: null, teleportCooldown: 0, minionsSpawned: 0,
    phase: 1, defeated: false, defeatTimer: 0, hitFlash: 0, difficultyKey,
    bonus: def.bonusRule ? createBonusState(def.bonusRule, arena) : null,
  };
}

/** Runs the boss's unique attack pattern. `api` provides fire/spawn/rng/player access. */
export function runBossPattern(boss, dt, api) {
  const { def } = boss;
  // Echo guardians run their own rule (bonusBosses.js) instead of a timed projectile pattern.
  if (boss.bonus) { updateBonusBoss(boss, dt, api); return; }
  const { fireProjectile, spawnMinion, rng } = api;
  const speedScale = boss.phase === 2 ? 0.65 : 1;   // phase 2 attacks more often
  const px = api.playerBounds.x + api.playerBounds.w / 2;
  const py = api.playerBounds.y + api.playerBounds.h / 2;
  const cx = boss.x + boss.w / 2;
  const cy = boss.y + boss.h / 2;

  boss.attackTimer -= dt;
  if (boss.attackTimer > 0) return;
  boss.attackTimer = def.attackInterval * speedScale;

  const p = def.projectile;
  switch (def.pattern) {
    case 'fire-lob': {
      // Two arcing fireballs aimed at the player's position.
      for (let i = 0; i < (boss.phase === 2 ? 3 : 2); i++) {
        const dx = px - cx + (i - 1) * 40;
        const dy = py - cy;
        fireProjectile(cx, boss.y, dx * 0.6, -Math.abs(dy) * 0.5 - 140,
          { owner: 'enemy', damage: p.damage, gravity: p.gravity, color: p.color, radius: 7, ttl: 6 });
      }
      break;
    }
    case 'ice-spread': {
      // 5-way fan of ice shards toward the player.
      const baseAngle = Math.atan2(py - cy, px - cx);
      for (let i = -2; i <= 2; i++) {
        const a = baseAngle + i * 0.22;
        fireProjectile(cx, cy, Math.cos(a) * p.speed, Math.sin(a) * p.speed,
          { owner: 'enemy', damage: p.damage, color: p.color, gravity: 0, ttl: 5 });
      }
      break;
    }
    case 'dash-charge': {
      // Alternate: bolt volley, then a fast horizontal dash across the arena.
      if (!boss.dashState) {
        fireProjectile(cx, cy, Math.sign(px - cx) * p.speed, 0,
          { owner: 'enemy', damage: p.damage, color: p.color, gravity: p.gravity, ttl: 5 });
        boss.dashState = { phase: 'telegraph', timer: 0.5 };
      } else if (boss.dashState.phase === 'telegraph') {
        boss.vx = Math.sign(px - cx || 1) * 420;
        boss.dashState = { phase: 'dashing', timer: 0.7 };
        fireProjectile(boss.x + boss.w / 2, boss.y + boss.h, 0, p.speed * 0.5,
          { owner: 'enemy', damage: 1, color: p.color, gravity: p.gravity, ttl: 4 });
      } else {
        boss.vx = 0;
        boss.dashState = null;
      }
      break;
    }
    case 'radial-summon': {
      // Radial burst; every third attack summons a minion instead.
      if (boss.minionsSpawned < 3 && (boss.attackCount = (boss.attackCount || 0) + 1) % 3 === 0) {
        spawnMinion('walker', boss.x + (rng() < 0.5 ? -60 : boss.w + 34), boss.y - 24);
        boss.minionsSpawned++;
      } else {
        const n = boss.phase === 2 ? 10 : 8;
        for (let i = 0; i < n; i++) {
          const a = (Math.PI * 2 * i) / n + rng() * 0.2;
          fireProjectile(cx, cy, Math.cos(a) * p.speed, Math.sin(a) * p.speed,
            { owner: 'enemy', damage: p.damage, color: p.color, gravity: 0, ttl: 5 });
        }
      }
      break;
    }
    case 'teleport-barrage': {
      // Teleport near the player, then fire a ring; twice in phase 2.
      const hops = boss.phase === 2 ? 2 : 1;
      for (let h = 0; h < hops; h++) {
        const tx = Math.min(Math.max(px - boss.w / 2, boss.arena.x + 10), boss.arena.x + boss.arena.w - boss.w - 10);
        boss.x = tx;
        const n = 12;
        for (let i = 0; i < n; i++) {
          const a = (Math.PI * 2 * i) / n + h * 0.26;
          fireProjectile(boss.x + boss.w / 2, boss.y + boss.h / 2, Math.cos(a) * p.speed, Math.sin(a) * p.speed,
            { owner: 'enemy', damage: p.damage, color: p.color, gravity: 0, ttl: 5 });
        }
      }
      break;
    }

    case 'convergence': {
      // Seven-motif cycle: arcing volleys, aimed shards, a telegraphed charge,
      // thorn and pressure rings, a short reposition, then mixed crossfire.
      const cycle=(boss.attackCount=(boss.attackCount||0)+1)%7, colors=['#ff9d73','#f4d58d','#cf8aff','#a9ef83','#d8f6ff','#4ef6e6','#f2caff'];
      const speed=p.speed*(boss.phase===2?1.12:1);
      if(cycle===0){for(let i=-1;i<=1;i++)fireProjectile(cx,cy,Math.sign(px-cx||1)*speed,i*95,{owner:'enemy',damage:1,color:colors[0],gravity:180,ttl:5});}
      else if(cycle===1){const a=Math.atan2(py-cy,px-cx);for(let i=-2;i<=2;i++){const t=a+i*.22;fireProjectile(cx,cy,Math.cos(t)*speed,Math.sin(t)*speed,{owner:'enemy',damage:1,color:colors[1],gravity:0,ttl:5});}}
      else if(cycle===2){boss.dashState={phase:'telegraph',timer:.55,auto:true};boss.vx=Math.sign(px-cx||1)*360;fireProjectile(cx,cy,Math.sign(px-cx||1)*speed,0,{owner:'enemy',damage:1,color:colors[2],gravity:0,ttl:4});}
      else if(cycle===3||cycle===5){const count=cycle===3?10:14;for(let i=0;i<count;i++){const a=2*Math.PI*i/count+(cycle===5?Math.PI/count:0);fireProjectile(cx,cy,Math.cos(a)*speed,Math.sin(a)*speed,{owner:'enemy',damage:1,color:colors[cycle],gravity:0,ttl:5});}}
      else if(cycle===4){boss.x=Math.min(Math.max(px-boss.w/2,boss.arena.x+10),boss.arena.x+boss.arena.w-boss.w-10);const bx=boss.x+boss.w/2;for(let i=0;i<8;i++){const a=2*Math.PI*i/8;fireProjectile(bx,cy,Math.cos(a)*speed,Math.sin(a)*speed,{owner:'enemy',damage:1,color:colors[4],gravity:0,ttl:4});}}
      else {const a=Math.atan2(py-cy,px-cx);for(let i=-2;i<=2;i++){const t=a+i*.32;fireProjectile(cx,cy,Math.cos(t)*speed,Math.sin(t)*speed,{owner:'enemy',damage:1,color:colors[6],gravity:0,ttl:5});}for(let i=0;i<8;i++){const t=2*Math.PI*i/8;fireProjectile(cx,cy,Math.cos(t)*speed*.72,Math.sin(t)*speed*.72,{owner:'enemy',damage:1,color:colors[5],gravity:0,ttl:4});}}
      break;
    }
    case 'tidal-surge':
    case 'rune-barrage':
    case 'whiteout':
    case 'ragnarok-volley': {
      const count = def.pattern === 'tidal-surge' ? 7 : def.pattern === 'rune-barrage' ? 9 : def.pattern === 'whiteout' ? 11 : 13;
      const base = Math.atan2(py-cy,px-cx), spread = def.pattern === 'ragnarok-volley' ? 0.78 : 0.5;
      for (let i=0;i<count;i++) { const angle=base+(i-(count-1)/2)*spread/(count-1); fireProjectile(cx,cy,Math.cos(angle)*p.speed,Math.sin(angle)*p.speed,{owner:'enemy',damage:p.damage,color:p.color,gravity:p.gravity,ttl:5}); }
      break;
    }
    case 'void-pulse':
    case 'thorn-ring':
    case 'pressure-wave': {
      const count = def.pattern === 'void-pulse' ? 16 : def.pattern === 'thorn-ring' ? 12 : 20;
      const offset = def.pattern === 'pressure-wave' ? Math.PI/count : 0;
      for (let i=0;i<count;i++) { const angle=2*Math.PI*i/count+offset; fireProjectile(cx,cy,Math.cos(angle)*p.speed,Math.sin(angle)*p.speed,{owner:'enemy',damage:p.damage,color:p.color,gravity:0,ttl:5}); }
      if (def.pattern === 'thorn-ring' && boss.minionsSpawned < 2) { spawnMinion('razorfin',boss.x-50,boss.y-20); boss.minionsSpawned++; }
      break;
    }
    default:
      throw new Error(`Unknown boss pattern "${def.pattern}"`);
  }
}

