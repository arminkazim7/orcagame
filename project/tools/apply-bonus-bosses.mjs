#!/usr/bin/env node
/**
 * Gives the seven Echo bosses their own fight rules (src/enemies/bonusBosses.js).
 *
 *   node project/tools/apply-bonus-bosses.mjs [repo-root] [--check]
 *
 * Edits src/enemies/bosses.js and src/enemies/index.js. Safe to re-run (every edit has a marker).
 * If expected text is missing, nothing is written and the failing edit is named.
 */
import { readFile, writeFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const args = process.argv.slice(2);
const check = args.includes('--check');
const root = resolve(args.find(a => !a.startsWith('--')) ?? '.');
const BOSSES = 'src/enemies/bosses.js', INDEX = 'src/enemies/index.js';

const NEW_DEFS = `  // Echo guardians: each runs its own rule from bonusBosses.js (see docs/BONUS_BOSSES.md).
  // Health is lower than the old inflated values because most of each fight is spent on the rule, not on damage uptime.
  'coral-warden-ascendant': {id:'coral-warden-ascendant',world:1,name:'Coral Warden — Crown of Tides',shape:'brute',color:'#672c62',accent:'#ffb86b',eyeColor:'#fff2a6',w:108,h:102,easyHealth:40,walkSpeed:32,attackInterval:1.9,pattern:'tide-cycle',bonusRule:'tide-cycle',projectile:{kind:'straight',color:'#ff9d73',damage:1,gravity:0,speed:300}},
  'ruin-colossus-echo': {id:'ruin-colossus-echo',world:2,name:'Ruin Colossus — Echo Titan',shape:'crystal',color:'#31506f',accent:'#f5d68a',eyeColor:'#fff4c4',w:100,h:116,easyHealth:48,walkSpeed:24,attackInterval:2.2,pattern:'echo-recall',bonusRule:'echo-recall',projectile:{kind:'straight',color:'#f4d58d',damage:1,gravity:0,speed:340}},
  'abyss-emperor-void': {id:'abyss-emperor-void',world:3,name:'Abyss Emperor — Void Crown',shape:'serpent',color:'#101c43',accent:'#d36bff',eyeColor:'#f6c6ff',w:126,h:66,easyHealth:46,walkSpeed:60,attackInterval:2.2,pattern:'void-veil',bonusRule:'void-veil',projectile:{kind:'radial',color:'#cf8aff',damage:1,gravity:0,speed:320}},
  'kelp-guardian-thorn': {id:'kelp-guardian-thorn',world:4,name:'Kelp Guardian — Thorn Sovereign',shape:'warden',color:'#164c3e',accent:'#a8f07b',eyeColor:'#f4ffb2',w:108,h:118,easyHealth:56,walkSpeed:30,attackInterval:2.0,pattern:'thorn-regrowth',bonusRule:'thorn-regrowth',projectile:{kind:'radial',color:'#a9ef83',damage:1,gravity:0,speed:280}},
  'ice-leviathan-whiteout': {id:'ice-leviathan-whiteout',world:5,name:'Ice Leviathan — Whiteout',shape:'sovereign',color:'#244d72',accent:'#f2fbff',eyeColor:'#fff',w:118,h:126,easyHealth:64,walkSpeed:40,attackInterval:2.2,pattern:'mirror-ward',bonusRule:'mirror-ward',projectile:{kind:'straight',color:'#d8f6ff',damage:1,gravity:0,speed:340}},
  'hadal-sovereign-pressure': {id:'hadal-sovereign-pressure',world:6,name:'Hadal Sovereign — Pressure King',shape:'serpent',color:'#041a35',accent:'#4ef6e6',eyeColor:'#d0fff8',w:136,h:72,easyHealth:70,walkSpeed:45,attackInterval:2.0,pattern:'pressure-wake',bonusRule:'pressure-wake',projectile:{kind:'straight',color:'#4ef6e6',damage:1,gravity:0,speed:360}},
  'frost-jotunn-ragnarok': {id:'frost-jotunn-ragnarok',world:7,name:'Frost Jötunn — Ragnarök',shape:'crystal',color:'#354b69',accent:'#f4c8ff',eyeColor:'#fff5ff',w:126,h:134,easyHealth:80,walkSpeed:20,attackInterval:2.4,pattern:'rune-sequence',bonusRule:'rune-sequence',projectile:{kind:'straight',color:'#f2caff',damage:1,gravity:0,speed:340}},
`;

const edits = [
  { file: BOSSES, marker: "from './bonusBosses.js'",
    find: "import { createProjectile, createParticle } from './entities.js';",
    replace: "import { createProjectile, createParticle } from './entities.js';\nimport { createBonusState, updateBonusBoss } from './bonusBosses.js';" },
  { file: BOSSES, marker: "bonusRule:'tide-cycle'",
    regex: /  'coral-warden-ascendant': \{id:[^\n]*\n(?:  '[a-z-]+': \{id:[^\n]*\n){6}(?=  'primordial-convergence')/,
    replace: NEW_DEFS },
  { file: BOSSES, marker: 'bonus: def.bonusRule',
    find: "    phase: 1, defeated: false, defeatTimer: 0, hitFlash: 0, difficultyKey,\n  };",
    replace: "    phase: 1, defeated: false, defeatTimer: 0, hitFlash: 0, difficultyKey,\n    bonus: def.bonusRule ? createBonusState(def.bonusRule, arena) : null,\n  };" },
  { file: BOSSES, marker: 'updateBonusBoss(boss, dt, api)',
    find: "  const { def } = boss;\n  const { fireProjectile, spawnMinion, rng } = api;",
    replace: "  const { def } = boss;\n  // Echo guardians run their own rule (bonusBosses.js) instead of a timed projectile pattern.\n  if (boss.bonus) { updateBonusBoss(boss, dt, api); return; }\n  const { fireProjectile, spawnMinion, rng } = api;" },

  { file: INDEX, marker: "from './bonusBosses.js'",
    find: "import { drawBossSprite } from './BossSprites.js';",
    replace: "import { drawBossSprite } from './BossSprites.js';\nimport { createBonusState, resolveBonusHit, renderBonusBoss, validateBonusState } from './bonusBosses.js';" },
  { file: INDEX, marker: 'boss.bonus?.hold',
    find: "  const patrolling = !boss.dashState;",
    replace: "  const patrolling = !boss.dashState && !boss.bonus?.hold; // echo guardians can stand still (stunned, ringing, exhausted)" },
  { file: INDEX, marker: 'windowOpen: world.bossVulnerable',
    find: "    playerBounds: nearestBounds(world, boss),\n    rng: state.rng,\n  });",
    replace: "    playerBounds: nearestBounds(world, boss),\n    arena, playerProjectiles: world.playerProjectiles || [], windowOpen: world.bossVulnerable !== false,\n    rng: state.rng,\n  });" },
  { file: INDEX, marker: 'resolveBonusHit(boss, proj',
    find: "      proj.consumed = true;\n      if (world.bossVulnerable !== false) {\n        damageBoss(boss, proj.damage, { source: 'player-projectile' });\n      } else {\n        state.events.emit('boss.shielded', { bossId: boss.id, source: 'player-projectile' });\n      }",
    replace: "      proj.consumed = true;\n      // Echo guardians decide how much of a shot lands (their own shield, ward or weak point); others take it as is.\n      const hit = boss.bonus\n        ? resolveBonusHit(boss, proj, {\n          windowOpen: world.bossVulnerable !== false, playerBounds: nearestBounds(world, boss),\n          fireProjectile: (x, y, vx, vy, opts) => state.projectiles.push(createProjectile(x, y, vx, vy, { ...opts, idFactory: nextId }))\n        })\n        : { damage: proj.damage };\n      if (world.bossVulnerable !== false && hit.damage > 0) {\n        damageBoss(boss, hit.damage, { source: 'player-projectile' });\n      } else {\n        state.events.emit('boss.shielded', { bossId: boss.id, source: 'player-projectile', ...(hit.reflected ? { reflected: true } : {}) });\n      }" },
  { file: INDEX, marker: 'boss.bonus?.alpha',
    find: "const alpha = boss.defeated ? Math.max(0, boss.defeatTimer / DEFEAT_ANIMATION_DURATION) : 1;",
    replace: "const alpha = boss.defeated ? Math.max(0, boss.defeatTimer / DEFEAT_ANIMATION_DURATION) : (boss.bonus?.alpha ?? 1);" },
  { file: INDEX, marker: 'renderBonusBoss(g, boss);',
    find: "    // Health bar (top of screen, centered)\n",
    replace: "    renderBonusBoss(g, boss); // echo guardian rule overlay (shield, markers, pods, runes...)\n\n    // Health bar (top of screen, centered)\n" },
  { file: INDEX, marker: "'attackCount','bonus'",
    find: "'difficultyKey','defeatEventSent','attackCount']",
    replace: "'difficultyKey','defeatEventSent','attackCount','bonus']" },
  { file: INDEX, marker: 'invalid boss state',
    find: "      throw new TypeError('Encounter contains an invalid boss');\n    }\n",
    replace: "      throw new TypeError('Encounter contains an invalid boss');\n    }\n    if (boss.bonus != null && !validateBonusState(boss, boss.bonus)) {\n      throw new TypeError('Encounter contains an invalid boss state');\n    }\n" },
  { file: INDEX, marker: 'createBonusState(BOSS_DEFS[snapshotBoss.id].bonusRule',
    find: "    { ...JSON.parse(JSON.stringify(snapshotBoss)), def: BOSS_DEFS[snapshotBoss.id] }",
    replace: "    {\n      ...JSON.parse(JSON.stringify(snapshotBoss)), def: BOSS_DEFS[snapshotBoss.id],\n      // Saves made before the echo rules existed get a fresh rule state instead of an unknown pattern.\n      ...(BOSS_DEFS[snapshotBoss.id].bonusRule && !snapshotBoss.bonus ? { bonus: createBonusState(BOSS_DEFS[snapshotBoss.id].bonusRule, snapshotBoss.arena) } : {})\n    }" }
];

const files = new Map();
const load = async f => files.get(f) ?? (files.set(f, await readFile(resolve(root, f), 'utf8')), files.get(f));
let failed = false, changes = 0;
for (const [i, e] of edits.entries()) {
  let text;
  try { text = await load(e.file); } catch { console.error(`✗ cannot read ${e.file}`); failed = true; break; }
  if (text.includes(e.marker)) { console.log(`✓ edit ${i + 1}: already applied`); continue; }
  let next;
  if (e.regex) { const m = text.match(e.regex); if (!m) { console.error(`✗ edit ${i + 1}: the seven bonus boss definitions were not found in ${e.file}. Nothing was written.`); failed = true; continue; } next = text.replace(e.regex, () => e.replace); }
  else { const count = text.split(e.find).length - 1; if (count !== 1) { console.error(`✗ edit ${i + 1}: expected exactly one match in ${e.file}, found ${count}. Nothing was written.`); failed = true; continue; } next = text.replace(e.find, () => e.replace); }
  files.set(e.file, next); changes++;
  console.log(`• edit ${i + 1}: ${check ? 'would apply' : 'applied'}`);
}
if (failed) process.exit(1);
if (!check) for (const [f, t] of files) await writeFile(resolve(root, f), t, 'utf8');
console.log(check ? 'Check only: nothing written.' : `Done (${changes} change(s)).`);
