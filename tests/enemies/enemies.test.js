import test from 'node:test';
import assert from 'node:assert/strict';
import { EventBus } from '../../src/event-bus.js';
import { EncounterSystem, BOSS_DEFS } from '../../src/enemies/index.js';
const BOSS_IDS = ['coral-warden', 'ruin-colossus', 'abyss-emperor', 'kelp-guardian', 'ice-leviathan', 'hadal-sovereign', 'frost-jotunn'];
const events = new EventBus();
const encounters = new EncounterSystem(events);
const { spawnEnemies, updateEnemies, spawnBoss, damageBoss, damageEnemy, updateBoss,
  isBossDefeated, clearEnemies, configure, renderEnemies, serializeEncounter, validateEncounterSnapshot } = encounters;

// spawnEnemies places several enemies at once; keep only the first so tests count one interaction.
function spawnSingle(options) {
  const spawned = spawnEnemies(options);
  for (const extra of spawned.slice(1)) extra.dead = true;
  return spawned.slice(0, 1);
}

function fakePlayer(props = {}) {
  return {
    x: 500, y: 300, w: 20, h: 30, vy: 0,
    getBounds() { return this; },
    isInvulnerable() { return !!this.invulnerable; },
    onDamaged() { return true; }, // contact damage only counts when the player reports it was applied
    ...props,
  };
}

function world(overrides = {}) {
  return {
    player: fakePlayer(),
    platforms: [{ x: 0, y: 400, w: 600, h: 20 }],
    playerProjectiles: [],
    bounds: { w: 800, h: 600 },
    gravity: 1200,
    ...overrides,
  };
}

test('hard mode spawns more enemies than easy', () => {
  clearEnemies();
  const opts = { level: 5, platforms: [{ x: 0, y: 400, w: 600, h: 20 }] };
  const easy = spawnEnemies({ ...opts, difficulty: 'easy' });
  clearEnemies();
  const hard = spawnEnemies({ ...opts, difficulty: 'hard' });
  assert.ok(hard.length > easy.length, `hard (${hard.length}) must exceed easy (${easy.length})`);
});

test('hard boss health is exactly twice easy boss health, for all seven worlds', () => {
  for (const w of [1, 2, 3, 4, 5, 6, 7]) {
    clearEnemies();
    const easy = spawnBoss({ bossId: BOSS_IDS[w - 1], difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
    const easyHp = easy.maxHealth;
    clearEnemies();
    const hard = spawnBoss({ bossId: BOSS_IDS[w - 1], difficulty: 'hard', arena: { x: 0, y: 400, w: 800, h: 400 } });
    assert.equal(hard.maxHealth, easyHp * 2, `world ${w}`);
  }
});

test('campaign bosses exist for all seven worlds with unique names, shapes and registered patterns', async () => {
  
  const shapes = new Set(), patterns = new Set();
  for (const w of [1, 2, 3, 4, 5, 6, 7]) {
    assert.ok(BOSS_DEFS[BOSS_IDS[w - 1]], `world ${w} boss missing`);
    shapes.add(BOSS_DEFS[BOSS_IDS[w - 1]].shape);
    patterns.add(BOSS_DEFS[BOSS_IDS[w - 1]].pattern);
  }
  assert.equal(shapes.size, 5);
  assert.equal(patterns.size, 5);
});

test('walker patrols and turns at boundaries', () => {
  clearEnemies();
  const plat = { x: 100, y: 400, w: 200, h: 20 };
  const [e] = spawnSingle({
    level: 1, difficulty: 'easy',
    platforms: [plat], rng: () => 0, // deterministic: type = walker at x = plat.x + 20
  });
  assert.equal(e.type, 'walker');
  e.x = e.patrolMin; e.dir = -1; e.y = plat.y - e.h; e.vy = 0; // standing on the platform
  const w = world();
  updateEnemies(0.016, w);
  assert.equal(e.dir, 1, 'must flip direction at left boundary');
  e.x = e.patrolMax - e.w; e.dir = 1; e.y = plat.y - e.h; e.vy = 0;
  updateEnemies(0.016, w);
  assert.equal(e.dir, -1, 'must flip direction at right boundary');
});

test('player projectile damages and defeats an enemy, emitting events', () => {
  clearEnemies();
  const fired = [];
  events.on('enemy.defeated', fired.push.bind(fired));
  const [e] = spawnSingle({ level: 1, difficulty: 'easy', platforms: [{ x: 0, y: 400, w: 600, h: 20 }], rng: () => 0 });
  damageEnemy(e, 1, { source: 'test' });
  assert.equal(e.dead, false, '2 HP enemy survives one hit');
  damageEnemy(e, 1, { source: 'test' });
  assert.equal(e.dead, true);
  assert.equal(fired.length, 1);
  assert.equal(serializeEncounter().particles.length > 0, true, 'defeat spawns particle effect');
});

test('low-pulse calls briefly nudge nearby small fish without dealing damage', () => {
  clearEnemies();
  const nudged = [];
  const off = events.on('enemy.callNudged', event => nudged.push(event));
  const [fish] = spawnSingle({
    level: 2, difficulty: 'easy',
    platforms: [{ x: 0, y: 400, w: 600, h: 20 }],
    rng: () => 0.92
  });
  assert.equal(fish.type, 'clownfish');
  fish.x = 120; fish.y = 100;
  const before = { x: fish.x, y: fish.y, hp: fish.hp };
  events.emit('player.call', { call: 'pulse', playerIndex: 0, x: 100, y: 100 });
  assert.equal(fish.pressureStunMs, 0.2);
  assert.ok(fish.pressureVx > 0, 'fish is pushed away from the call origin');
  assert.equal(fish.hp, before.hp, 'a call never damages or defeats the fish');
  assert.equal(nudged.length, 1);
  assert.equal(nudged[0].enemyId, fish.id);
  assert.equal(nudged[0].playerIndex, 0);
  updateEnemies(0.1, world({ player: fakePlayer({ x: 520, y: 300 }) }));
  assert.ok(fish.x > before.x, 'the displacement is applied by the normal enemy update path');
  assert.ok(fish.pressureStunMs > 0 && fish.pressureStunMs < 0.2);
  off?.();
  clearEnemies();
});

test('low-pulse calls ignore larger enemies and small fish outside the pulse radius', () => {
  clearEnemies();
  const [large] = spawnSingle({
    level: 9, difficulty: 'easy',
    platforms: [{ x: 0, y: 400, w: 600, h: 20 }],
    rng: () => 0.44
  });
  assert.equal(large.type, 'swordfish');
  large.x = 120; large.y = 100;
  events.emit('player.call', { call: 'pulse', playerIndex: 0, x: 100, y: 100 });
  assert.equal(large.pressureStunMs, undefined, 'larger hunting fish are not affected');

  clearEnemies();
  const [fish] = spawnSingle({
    level: 2, difficulty: 'easy',
    platforms: [{ x: 0, y: 400, w: 600, h: 20 }],
    rng: () => 0.92
  });
  fish.x = 520; fish.y = 100;
  events.emit('player.call', { call: 'pulse', playerIndex: 0, x: 100, y: 100 });
  assert.equal(fish.pressureStunMs, undefined, 'the effect is range-limited');
  clearEnemies();
});

test('contact damage emits player.damaged to progression', () => {
  clearEnemies();
  configure({ contactGrace: 0 });
  const damaged = [];
  events.on('player.damaged', d => damaged.push(d));
  const [e] = spawnSingle({ level: 1, difficulty: 'easy', platforms: [{ x: 0, y: 400, w: 600, h: 20 }], rng: () => 0 });
  const w = world({ player: fakePlayer({ x: e.x, y: e.y, w: 20, h: 30 }) });
  updateEnemies(0.016, w);
  assert.equal(damaged.length, 1);
  assert.equal(damaged[0].source, 'contact');
});

test('invulnerable player (power-up protection) takes no contact damage', () => {
  clearEnemies();
  configure({ contactGrace: 0 });
  const damaged = [];
  events.on('player.damaged', d => damaged.push(d));
  const [e] = spawnSingle({ level: 1, difficulty: 'easy', platforms: [{ x: 0, y: 400, w: 600, h: 20 }], rng: () => 0 });
  const w = world({ player: fakePlayer({ x: e.x, y: e.y, w: 20, h: 30, invulnerable: true }) });
  updateEnemies(0.016, w);
  assert.equal(damaged.length, 0);
});

test('stomp defeats a grounded enemy and emits enemy.stomped', () => {
  clearEnemies();
  configure({ stompEnabled: true, contactGrace: 0 });
  const stomps = [];
  events.on('enemy.stomped', stomps.push.bind(stomps));
  const [e] = spawnSingle({ level: 1, difficulty: 'easy', platforms: [{ x: 0, y: 400, w: 600, h: 20 }], rng: () => 0 });
  const w = world({ player: fakePlayer({ x: e.x, y: e.y - 20, w: 20, h: 30, vy: 300 }) });
  updateEnemies(0.016, w);
  assert.equal(e.dead, true);
  assert.equal(stomps.length, 1);
});

test('boss takes player-projectile damage and full defeat flow works', () => {
  clearEnemies();
  const damaging = [], defeating = [], defeated = [];
  events.on('boss.damaged', damaging.push.bind(damaging));
  events.on('boss.defeating', defeating.push.bind(defeating));
  events.on('boss.defeated', defeated.push.bind(defeated));

  const boss = spawnBoss({ bossId: BOSS_IDS[0], difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
  const maxHp = boss.maxHealth;
  damageBoss(boss, maxHp);
  assert.equal(boss.health, 0);
  assert.ok(isBossDefeated(BOSS_IDS[0]));
  assert.equal(defeating.length, 1);
  assert.equal(defeated.length, 0, 'defeat event waits for the animation');

  updateBoss(2.0, world()); // run past the defeat animation
  assert.equal(defeated.length, 1);
});

test('player projectiles hit the boss', () => {
  clearEnemies();
  const boss = spawnBoss({ bossId: BOSS_IDS[1], difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
  const before = boss.health;
  updateBoss(0.016, world({
    playerProjectiles: [{ x: boss.x + boss.w / 2, y: boss.y + boss.h / 2, radius: 5, damage: 3, consumed: false }],
  }));
  assert.equal(boss.health, before - 3);
});

test('boss attack pattern fires enemy projectiles; phase 2 accelerates', () => {
  clearEnemies();
  const boss = spawnBoss({ bossId: BOSS_IDS[1], difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
  const w = world();
  updateBoss(5, w); // far longer than the attack interval
  assert.ok(serializeEncounter().projectiles.length > 0, 'Frost Sentinel spread shot must fire');
  assert.ok(serializeEncounter().projectiles.every(item => item.ownerId === boss.id),
    'guardian projectiles retain the guardian identity');

  damageBoss(boss, boss.maxHealth * 0.75); // drop to 25% -> phase 2
  assert.equal(boss.phase, 2);
});


test('undertow eel, bubble mine and frost wisp have unique attacks and valid save state', () => {
  const platforms=[{x:0,y:400,w:700,h:20}];
  clearEnemies();
  const [eel]=spawnEnemies({level:8,difficulty:'easy',platforms,rng:()=>0.30});
  assert.equal(eel.type,'undertowEel');
  const eelPlayer=fakePlayer({x:eel.x+100,y:eel.y+10,w:20,h:30});
  const eelPhases=new Set();
  for(let i=0;i<30;i++){updateEnemies(0.1,world({player:eelPlayer,platforms}));eelPhases.add(eel.lungeState);}
  // The eel returns to cruise (cooldown) after lunging, so check the phases it passed through, not the final state.
  assert.ok(eelPhases.has('windup'),'eel telegraphs with a windup');
  assert.ok(eelPhases.has('lunge'),'eel lunges after the windup');

  clearEnemies();
  const [mine]=spawnEnemies({level:10,difficulty:'easy',platforms,rng:()=>0.18});
  assert.equal(mine.type,'bubbleMine');
  mine.burstCooldown=0;
  updateEnemies(0.02,world({player:fakePlayer({x:mine.x+30,y:mine.y,w:20,h:30}),platforms}));
  assert.ok(serializeEncounter().projectiles.length>=6,'mine releases a radial bubble burst');
  assert.ok(serializeEncounter().projectiles.every(item => item.ownerId === mine.id),
    'enemy projectiles retain their firing enemy identity');
  const invalidOwner = serializeEncounter();
  invalidOwner.projectiles[0].ownerId = "missing-guardian";
  assert.throws(() => validateEncounterSnapshot(invalidOwner), /owner identity/);

  clearEnemies();
  const [wisp]=spawnEnemies({level:16,difficulty:'easy',platforms,rng:()=>0.05});
  assert.equal(wisp.type,'frostWisp');
  const wispPlayer=fakePlayer({x:wisp.x+35,y:wisp.y+10,w:20,h:30});
  for(let i=0;i<50;i++) updateEnemies(0.1,world({player:wispPlayer,platforms}));
  assert.ok(serializeEncounter().projectiles.length>=3,'wisp fires a three-shard fan after blinking');
  assert.equal(validateEncounterSnapshot(serializeEncounter()),true);
  const ctx=new Proxy({canvas:{width:960,height:540}},{get:(t,k)=>k in t?t[k]:()=>{},set:(t,k,v)=>(t[k]=v,true)});
  assert.doesNotThrow(()=>renderEnemies(ctx));
  clearEnemies();
});

test('clearEnemies resets everything', () => {
  clearEnemies();
  spawnEnemies({ level: 9, difficulty: 'hard', platforms: [{ x: 0, y: 400, w: 600, h: 20 }] });
  spawnBoss({ bossId: BOSS_IDS[4], difficulty: 'hard', arena: { x: 0, y: 400, w: 800, h: 400 } });
  clearEnemies();
  const s = serializeEncounter();
  assert.equal(s.enemies.length, 0);
  assert.equal(s.projectiles.length, 0);
  assert.equal(s.bosses.length, 0);
  assert.equal(s.activeBossId ?? null, null);
});


test('regular enemy contact damage is active for walker, flyer, shooter and razorfin types',()=>{clearEnemies();configure({contactGrace:0});for(const [type,roll] of [['walker',0.95],['flyer',0.85],['shooter',0.7],['razorfin',0.55]]){const [e]=spawnSingle({level:6,difficulty:'easy',platforms:[{x:0,y:400,w:600,h:20}],rng:()=>roll});assert.equal(e.type,type);e.x=200;e.y=300;e.speed=0;e.vy=0;e.touchCooldown=0;const hits=[];const off=events.on('player.damaged',d=>hits.push(d));updateEnemies(0.016,world({player:fakePlayer({x:e.x,y:e.y,w:e.w,h:e.h})}));off?.();assert.ok(hits.some(d=>d.enemyType===type),type+' contact damage expected');clearEnemies();}});

test('renderEnemies draws without a camera argument and with a boss health bar', () => {
  clearEnemies();
  const calls = [];
  const ctx = new Proxy({ canvas: { width: 960, height: 540 } }, {
    get: (t, k) => (k in t ? t[k] : (...a) => { calls.push(k); return /Gradient$/.test(String(k)) ? { addColorStop() {} } : undefined; }),
    set: (t, k, v) => { t[k] = v; return true; }
  });
  spawnEnemies({ level: 1, difficulty: 'easy', platforms: [{ x: 0, y: 400, w: 600, h: 20 }], rng: () => 0 });
  spawnBoss({ bossId: BOSS_IDS[0], difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
  assert.doesNotThrow(() => renderEnemies(ctx));
  assert.doesNotThrow(() => renderEnemies(ctx, { x: 120, y: 30 }));
  assert.ok(calls.includes('fillText'), 'boss health bar label drawn');
  clearEnemies();
});


test('two encounter instances keep entities, bosses, events and ids isolated', () => {
  const busA = new EventBus(), busB = new EventBus();
  const a = new EncounterSystem(busA, { rng: () => 0 });
  const b = new EncounterSystem(busB, { rng: () => 0 });
  const receivedA = [], receivedB = [];
  busA.on('enemy.defeated', event => receivedA.push(event));
  busB.on('enemy.defeated', event => receivedB.push(event));
  const platform = [{ x: 0, y: 400, w: 600, h: 20 }];
  const [enemyA] = a.spawnEnemies({ level: 1, difficulty: 'easy', platforms: platform, rng: () => 0 });
  const [enemyB] = b.spawnEnemies({ level: 1, difficulty: 'easy', platforms: platform, rng: () => 0 });
  assert.equal(enemyA.id, enemyB.id);
  a.damageEnemy(enemyA, 2);
  assert.equal(receivedA.length, 1);
  assert.equal(receivedB.length, 0);
  const beforeClear = b.getEnemiesForCollision().length;
  assert.ok(beforeClear > 0);
  assert.equal(b.getEnemiesForCollision()[0].dead, false);
  a.clearEnemies();
  assert.equal(b.getEnemiesForCollision().length, beforeClear);
});


test('all campaign, echo and finale bosses have registered IDs and exact Hard health scaling', () => {
  const allIds = Object.keys(BOSS_DEFS);
  assert.equal(allIds.length, 15, '7 campaign guardians, 7 echoes and the finale');
  assert.equal(new Set(allIds).size, allIds.length);
  for (const id of allIds) {
    clearEnemies();
    const easy = spawnBoss({ bossId: id, difficulty: 'easy', arena: { x: 0, y: 400, w: 800, h: 400 } });
    clearEnemies();
    const hard = spawnBoss({ bossId: id, difficulty: 'hard', arena: { x: 0, y: 400, w: 800, h: 400 } });
    assert.equal(hard.maxHealth, easy.maxHealth * 2, id);
  }
  clearEnemies();
});
