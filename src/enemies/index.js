/**
 * Instance-scoped enemy/boss encounter simulation using the shared app event bus.
 */
import { getDifficulty, enemyCountFor, DIFFICULTIES } from './difficulty.js';
import { createEnemy, createProjectile, createParticle } from './entities.js';
import { BOSS_DEFS, createBoss, runBossPattern, DEFEAT_ANIMATION_DURATION } from './bosses.js';
import { drawBossSprite } from './BossSprites.js';
import { createBonusState, resolveBonusHit, renderBonusBoss, validateBonusState } from './bonusBosses.js';
import { drawEnemySprite } from './EnemySprites.js';
import './enemyManifests.js';

export { DIFFICULTIES, BOSS_DEFS };

export class EncounterSystem {
  constructor(bus, options = {}) {
    if (!bus || typeof bus.on !== 'function' || typeof bus.emit !== 'function') throw new TypeError('EncounterSystem requires a shared EventBus');
    const nextId = () => state.nextId++;
// Instance state (isolated per EncounterSystem)
// ---------------------------------------------------------------------------
const state = {
  events: bus,
  enemies: [],
  projectiles: [],
  particles: [],
  bosses: new Map(),        // boss ID -> boss
  activeBossId: null,
  stompEnabled: true,       // "optional stomp defeat"
  rng: options.rng ?? Math.random,
  contactGrace: options.contactGrace ?? 0.6,
  nextId: 1,
};


/** Configure this encounter instance. */
function configure({ stompEnabled, rng, contactGrace } = {}) {
  if (stompEnabled !== undefined) state.stompEnabled = !!stompEnabled;
  if (rng) state.rng = rng;
  if (contactGrace !== undefined) state.contactGrace = contactGrace;
}

// ---------------------------------------------------------------------------
// Enemies
// ---------------------------------------------------------------------------

/**
 * Spawn enemies for a level. Hard mode always spawns more than Easy.
 * @param {{level:number, difficulty:'easy'|'hard', platforms:Array<{x,y,w,h}>, rng?:Function}} opts
 * @returns {Array} the spawned enemies
 */
function spawnEnemies({ level, difficulty = 'easy', platforms = [], spawnPoints = [], rng = state.rng }) {
  if (!platforms.length) return [];
  // Legacy extended courses carry four spawn points per section; authored puzzle levels stay at the base density.
  const sectionMultiplier = spawnPoints.length ? Math.max(1, Math.floor(spawnPoints.length / 4)) : 1;
  const count = enemyCountFor(level, difficulty) * sectionMultiplier;
  const spawned = [];
  for (let i = 0; i < count; i++) {
    const point = spawnPoints.length ? spawnPoints[i % spawnPoints.length] : null;
    const plat = point ? (platforms[point.platform] ?? platforms[0]) : platforms[i % platforms.length];
    const roll = rng();
    let type = 'walker';
    // Keep legacy enemy bands while adding fish in dedicated probability windows.
    // The fallback remains walker, preserving the original level-1 enemy.
    if (level >= 19 && roll < 0.10) type = 'barracuda';
    else if (level >= 16 && roll < 0.12) type = 'frostWisp';
    else if (level >= 14 && roll >= 0.18 && roll < 0.28) type = 'lanternfish';
    else if (level >= 12 && roll >= 0.28 && roll < 0.38) type = 'lionfish';
    else if (level >= 10 && roll < 0.24) type = 'bubbleMine';
    else if (level >= 9 && roll >= 0.40 && roll < 0.48) type = 'swordfish';
    else if (level >= 8 && roll >= 0.24 && roll < 0.36) type = 'undertowEel';
    else if (level >= 7 && roll < 0.48) type = 'electricRay';
    else if (level >= 6 && roll >= 0.60 && roll < 0.68) type = 'angelfish';
    else if (level >= 6 && roll < 0.60) type = 'razorfin';
    else if (level >= 4 && roll >= 0.78 && roll < 0.84) type = 'piranha';
    else if (level >= 4 && roll < 0.78) type = 'shooter';
    else if (level >= 2 && roll >= 0.91 && roll < 0.95) type = 'clownfish';
    else if (level >= 2 && roll < 0.90) type = 'flyer';
    const margin = 20;
    const spanW = Math.max(plat.w - margin * 2, 10);
    const sectionVisit = spawnPoints.length ? Math.floor(i / spawnPoints.length) : 0;
    const spread = sectionVisit ? (sectionVisit * 43) % Math.max(1, spanW - 30) : 0;
    const x = point
      ? Math.max(plat.x + margin, Math.min(plat.x + plat.w - margin - 30, point.x + spread))
      : plat.x + margin + rng() * spanW;
    const y = point ? point.y : (['flyer', 'razorfin', 'electricRay', 'angelfish', 'clownfish', 'piranha', 'swordfish', 'lionfish', 'lanternfish', 'barracuda'].includes(type) ? plat.y - (type === 'electricRay' ? 150 : 120) : plat.y - 28);
    spawned.push(createEnemy(type, x, y, { level, difficulty, platform: plat, rng, idFactory: nextId }));
  }
  state.enemies.push(...spawned);
  return spawned;
}

/** Patrol + boundary turn + gravity/platform collision for one enemy. */
function updateEnemyMovement(e, dt, world) {
  const aerial = ['flyer','razorfin','electricRay','undertowEel','bubbleMine','frostWisp','angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'];
  if (aerial.includes(e.type)) {
    e.t += dt;
    if (e.type === 'razorfin') {
      e.dashTimer -= dt;
      if (e.dashTimer <= 0) { e.dashTimer = 1.15 + state.rng() * 0.9; e.dir *= -1; e.dashing = true; e.dashDuration = 0.32; }
      if (e.dashing) { e.dashDuration -= dt; if (e.dashDuration <= 0) e.dashing = false; }
      e.x += e.dir * e.speed * (e.dashing ? 2.35 : 0.58) * dt;
      e.y += Math.sin(e.t * e.hoverFreq) * e.hoverAmp * dt * 8;
    } else if (e.type === 'clownfish') {
      e.zigzagTimer -= dt; if(e.zigzagTimer<=0){e.zigzagTimer=.35+state.rng()*.45;e.dir*=-1;}
      e.x += e.dir*e.speed*dt; e.y += Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*9;
    } else if (e.type === 'piranha') {
      e.biteCooldown-=dt;
      if(e.biteState==='patrol'){e.x+=e.dir*e.speed*.5*dt;e.y+=Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;}
      else {e.x+=e.biteVx*dt;e.y+=e.biteVy*dt;e.biteTimer-=dt;if(e.biteTimer<=0){e.biteState='patrol';e.biteCooldown=1.7;}}
    } else if (e.type === 'swordfish') {
      e.chargeCooldown-=dt;
      if(e.chargeState==='cruise'){e.x+=e.dir*e.speed*.45*dt;e.y+=Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;}
      else if(e.chargeState==='windup'){e.chargeTimer-=dt;if(e.chargeTimer<=0){const dx=e.chargeTargetX-(e.x+e.w/2),dy=e.chargeTargetY-(e.y+e.h/2),len=Math.hypot(dx,dy)||1;e.chargeVx=dx/len*e.speed*4.8;e.chargeVy=dy/len*e.speed*4.8;e.chargeState='charge';e.chargeTimer=.34;}}
      else {e.x+=e.chargeVx*dt;e.y+=e.chargeVy*dt;e.chargeTimer-=dt;if(e.chargeTimer<=0){e.chargeState='cruise';e.chargeCooldown=2.8;}}
    } else if (e.type === 'barracuda') {
      e.chaseCooldown-=dt;
      if(e.chaseState==='patrol'){e.x+=e.dir*e.speed*.48*dt;e.y+=Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;}
      else if(e.chaseState==='windup'){e.chaseTimer-=dt;if(e.chaseTimer<=0){const dx=e.chaseTargetX-(e.x+e.w/2),dy=e.chaseTargetY-(e.y+e.h/2),len=Math.hypot(dx,dy)||1;e.chaseVx=dx/len*e.speed*4.4;e.chaseVy=dy/len*e.speed*4.4;e.chaseState='dash';e.chaseTimer=.48;}}
      else {e.x+=e.chaseVx*dt;e.y+=e.chaseVy*dt;e.chaseTimer-=dt;if(e.chaseTimer<=0){e.chaseState='patrol';e.chaseCooldown=3.0;}}
    } else if (e.type === 'undertowEel') {
      const player = nearestBounds(world, e);
      if (e.lungeState === 'cruise') {
        e.lungeCooldown -= dt;
        e.x += e.dir * e.speed * 0.55 * dt;
        e.y += Math.sin(e.t * e.hoverFreq) * e.hoverAmp * dt * 8;
        const dx = player.x + player.w/2 - (e.x + e.w/2), dy = player.y + player.h/2 - (e.y + e.h/2);
        if (e.lungeCooldown <= 0 && Math.hypot(dx,dy) < e.lungeRange) {
          e.lungeState = 'windup'; e.lungeTimer = 0.42;
          e.lungeTargetX = player.x + player.w/2; e.lungeTargetY = player.y + player.h/2;
        }
      } else if (e.lungeState === 'windup') {
        e.lungeTimer -= dt;
        if (e.lungeTimer <= 0) {
          const dx=e.lungeTargetX-(e.x+e.w/2), dy=e.lungeTargetY-(e.y+e.h/2), len=Math.hypot(dx,dy)||1;
          e.lungeVx=dx/len*e.speed*4.2; e.lungeVy=dy/len*e.speed*4.2;
          e.lungeState='lunge'; e.lungeTimer=0.38;
        }
      } else {
        e.x += e.lungeVx*dt; e.y += e.lungeVy*dt; e.lungeTimer -= dt;
        if (e.lungeTimer <= 0) { e.lungeState='cruise'; e.lungeCooldown=2.4; e.lungeVx=e.lungeVy=0; }
      }
    } else if (e.type === 'bubbleMine') {
      e.y += Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;
      e.x += Math.sin(e.t*0.55)*e.speed*dt;
    } else if (e.type === 'frostWisp') {
      e.blinkCooldown -= dt;
      if (e.blinkState === 'drift') {
        e.x += e.dir*e.speed*dt; e.y += Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;
        if (e.blinkCooldown <= 0) {
          const player=nearestBounds(world, e);
          const dx=player.x+player.w/2-(e.x+e.w/2), dy=player.y+player.h/2-(e.y+e.h/2);
          if (Math.hypot(dx,dy)<e.blinkRange) { e.blinkState='vanish'; e.blinkTimer=0.28; }
        }
      } else {
        e.blinkTimer -= dt;
        if (e.blinkTimer <= 0) {
          const player=nearestBounds(world, e), side=e.dir>=0?-1:1;
          e.x=Math.max(e.patrolMin,Math.min(e.patrolMax-e.w,player.x+side*115));
          e.y=Math.max(70,player.y-75); e.blinkState='drift'; e.blinkCooldown=3.2; e.shardTimer=0.16;
        }
      }
    } else {
      e.x += e.dir*e.speed*dt; e.y += Math.sin(e.t*e.hoverFreq)*e.hoverAmp*dt*8;
    }
    if (e.type !== 'undertowEel' || e.lungeState === 'cruise') {
      if(e.x<=e.patrolMin){e.x=e.patrolMin;e.dir=1;}
      if(e.x+e.w>=e.patrolMax){e.x=e.patrolMax-e.w;e.dir=-1;}
    }
    return;
  }
  e.vy += (world.gravity ?? 1200) * dt;
  e.y += e.vy * dt;
  for (const p of world.platforms) {
    const overlapping=e.x+e.w>p.x&&e.x<p.x+p.w;
    const crossingTop=e.vy>=0&&e.y+e.h>=p.y&&e.y+e.h-e.vy*dt<=p.y+4;
    if(overlapping&&crossingTop){
      e.y=p.y-e.h;e.vy=0;
      if(e.x<=e.patrolMin){e.x=e.patrolMin;e.dir=1;}
      if(e.x+e.w>=e.patrolMax){e.x=e.patrolMax-e.w;e.dir=-1;}
      break;
    }
  }
  e.x += e.dir*e.speed*dt;
}
function overlaps(a, b) {
  return a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;
}

// Co-op support: `world.players` may list several combatants (otherwise just `world.player`).
// Enemy AI aims at the nearest player; contact and projectile damage can hit any of them.
const boundsOf = player => (typeof player.getBounds === 'function' ? player.getBounds() : player);
const playersOf = world => (world.players?.length ? world.players : [world.player]);
function nearestPlayer(players, from) {
  if (players.length === 1) return players[0];
  const cx = from.x + from.w / 2, cy = from.y + from.h / 2;
  let best = players[0], bestDistance = Infinity;
  for (const player of players) {
    const box = boundsOf(player), distance = Math.hypot(box.x + box.w / 2 - cx, box.y + box.h / 2 - cy);
    if (distance < bestDistance) { best = player; bestDistance = distance; }
  }
  return best;
}
const nearestBounds = (world, from) => boundsOf(nearestPlayer(playersOf(world), from));

/**
 * Advance enemies: movement, contact damage (with power-up protection via the
 * shared interface), stomp defeat, and player-projectile hit detection.
 * @param {number} dt seconds
 * @param {object} world { player, platforms, playerProjectiles?, gravity?, bounds? }
 */
function updateEnemies(dt, world) {
  const players = playersOf(world);

  for (const e of state.enemies) {
    if (e.dead) continue;
    if ((e.pressureStunMs ?? 0) > 0) {
      e.pressureStunMs = Math.max(0, e.pressureStunMs - dt);
      e.x += (e.pressureVx ?? 0) * dt;
      e.y += (e.pressureVy ?? 0) * dt;
      const damping = Math.exp(-5 * dt);
      e.pressureVx = (e.pressureVx ?? 0) * damping;
      e.pressureVy = (e.pressureVy ?? 0) * damping;
      e.hitFlash = Math.max(0, e.hitFlash - dt);
      e.touchCooldown = Math.max(0, e.touchCooldown - dt);
      continue;
    }
    updateEnemyMovement(e, dt, world);
    e.hitFlash = Math.max(0, e.hitFlash - dt);
    e.touchCooldown = Math.max(0, e.touchCooldown - dt);
    const playerBounds = boundsOf(nearestPlayer(players, e)); // AI target

    // --- Contact damage & stomp (any player can touch an enemy) ---
    for (const player of players) {
      if (e.dead || e.touchCooldown > 0) break;
      const touching = boundsOf(player);
      if (!overlaps(e, touching)) continue;
      const falling = typeof player.vy === 'number' && player.vy > 0;
      if (state.stompEnabled && falling && touching.y + touching.h - e.y < e.h * 0.5) {
        stompEnemy(e, player); // optional stomp defeat; does not own player bounce physics
      } else if (!(typeof player.isInvulnerable === 'function' && player.isInvulnerable())) {
        // Power-up protection honored through the shared interface.
        e.touchCooldown = state.contactGrace;
        emitPlayerDamage(world, getDifficulty(e.difficultyKey || 'easy').contactDamage, { source: 'contact', enemyType: e.type }, player);
      }
    }

    // --- Electric ray attack: aim a slow electric bolt toward the player ---
    if (e.type === 'electricRay') {
      e.fireTimer -= dt;
      const pcx = playerBounds.x + playerBounds.w / 2, pcy = playerBounds.y + playerBounds.h / 2;
      const dx = pcx - (e.x + e.w / 2), dy = pcy - (e.y + e.h / 2);
      if (e.fireTimer <= 0 && Math.hypot(dx, dy) < e.range) {
        e.fireTimer = e.fireCooldown;
        const length = Math.hypot(dx, dy) || 1, speed = getDifficulty(e.difficultyKey || 'easy').projectileSpeed * 0.78;
        state.projectiles.push(createProjectile(e.x + e.w / 2, e.y + e.h / 2, dx / length * speed, dy / length * speed,
          { owner: 'enemy', ownerId: e.id, damage: 1, radius: 6, color: '#67f5ff', ttl: 3, idFactory: nextId }));
      }
    }

    // Fish special behaviors: piranha bite and swordfish/barracuda targeted dashes.
    if(e.type==='piranha'&&e.biteState==='patrol'&&e.biteCooldown<=0){
      const dx=playerBounds.x+playerBounds.w/2-(e.x+e.w/2),dy=playerBounds.y+playerBounds.h/2-(e.y+e.h/2);
      if(Math.hypot(dx,dy)<220){const len=Math.hypot(dx,dy)||1;e.biteVx=dx/len*e.speed*3.2;e.biteVy=dy/len*e.speed*3.2;e.biteState='bite';e.biteTimer=.24;e.biteCooldown=2.2;}
    }
    if(['swordfish','barracuda'].includes(e.type)){
      const cooldown=e.type==='swordfish'?e.chargeCooldown:e.chaseCooldown;
      const mode=e.type==='swordfish'?e.chargeState:e.chaseState;
      if(mode==='cruise'||mode==='patrol'){
        const dx=playerBounds.x+playerBounds.w/2-(e.x+e.w/2),dy=playerBounds.y+playerBounds.h/2-(e.y+e.h/2);
        const range=e.type==='swordfish'?e.chargeRange:e.chaseRange;
        if(cooldown<=0&&Math.hypot(dx,dy)<range){
          if(e.type==='swordfish'){e.chargeState='windup';e.chargeTimer=.42;e.chargeTargetX=playerBounds.x+playerBounds.w/2;e.chargeTargetY=playerBounds.y+playerBounds.h/2;}
          else {e.chaseState='windup';e.chaseTimer=.5;e.chaseTargetX=playerBounds.x+playerBounds.w/2;e.chaseTargetY=playerBounds.y+playerBounds.h/2;}
        }
      }
    }
    // Lionfish launches a fan of venom spines; lanternfish sends a glowing lure-bolt.
    if(['lionfish','lanternfish'].includes(e.type)){
      const isLion=e.type==='lionfish';const timerKey=isLion?'spineTimer':'lureTimer',cooldownKey=isLion?'spineCooldown':'lureCooldown',range=isLion?e.spineRange:e.lureRange;
      e[timerKey]-=dt;const dx=playerBounds.x+playerBounds.w/2-(e.x+e.w/2),dy=playerBounds.y+playerBounds.h/2-(e.y+e.h/2);
      if(e[timerKey]<=0&&Math.hypot(dx,dy)<range){
        e[timerKey]=e[cooldownKey];const angle=Math.atan2(dy,dx),speed=getDifficulty(e.difficultyKey||'easy').projectileSpeed*(isLion?.58:.72);
        const offsets=isLion?[-.36,0,.36]:[0];
        for(const offset of offsets)state.projectiles.push(createProjectile(e.x+e.w/2,e.y+e.h/2,Math.cos(angle+offset)*speed,Math.sin(angle+offset)*speed,{owner:'enemy',ownerId:e.id,damage:1,radius:isLion?4:6,color:isLion?'#f3a5ff':'#8cffff',ttl:3,idFactory:nextId}));
      }
    }
    // Bubble mine telegraphs with its pulsing core, then releases a six-way bubble burst.
    if (e.type === 'bubbleMine') {
      e.burstCooldown -= dt;
      const dx=playerBounds.x+playerBounds.w/2-(e.x+e.w/2), dy=playerBounds.y+playerBounds.h/2-(e.y+e.h/2);
      if(e.burstCooldown<=0&&Math.hypot(dx,dy)<e.burstRange){
        e.burstCooldown=2.8;
        for(let i=0;i<6;i++){
          const angle=Math.PI*2*i/6, speed=getDifficulty(e.difficultyKey||'easy').projectileSpeed*0.42;
          state.projectiles.push(createProjectile(e.x+e.w/2,e.y+e.h/2,Math.cos(angle)*speed,Math.sin(angle)*speed,
            {owner:'enemy',ownerId:e.id,damage:1,radius:5,color:'#f7b7e5',ttl:3.2,idFactory:nextId}));
        }
      }
    }
    // A frost wisp blinks beside the player and fans out three aimed ice shards.
    if(e.type==='frostWisp'&&e.shardTimer!==undefined){
      e.shardTimer-=dt;
      if(e.shardTimer<=0){
        e.shardTimer=undefined;
        const dx=playerBounds.x+playerBounds.w/2-(e.x+e.w/2),dy=playerBounds.y+playerBounds.h/2-(e.y+e.h/2);
        const angle=Math.atan2(dy,dx),speed=getDifficulty(e.difficultyKey||'easy').projectileSpeed*0.82;
        for(const offset of [-0.28,0,0.28]){
          state.projectiles.push(createProjectile(e.x+e.w/2,e.y+e.h/2,Math.cos(angle+offset)*speed,Math.sin(angle+offset)*speed,
            {owner:'enemy',ownerId:e.id,damage:1,radius:5,color:'#b8f1ff',ttl:2.8,idFactory:nextId}));
        }
      }
    }

    // --- Shooter attack: fire an enemy projectile at the player ---
    if (e.type === 'shooter') {
      e.fireTimer -= dt;
      const pcx = playerBounds.x + playerBounds.w / 2;
      const dist = Math.abs(pcx - (e.x + e.w / 2));
      if (e.fireTimer <= 0 && dist < e.range) {
        e.fireTimer = e.fireCooldown;
        const dir = Math.sign(pcx - e.x) || 1;
        const d = getDifficulty(e.difficultyKey || 'easy');
        state.projectiles.push(createProjectile(e.x + e.w / 2, e.y + 8, dir * d.projectileSpeed, -40,
          { owner: 'enemy', ownerId: e.id, damage: 1, color: '#8ef08e', idFactory: nextId }));
      }
    }
  }

  // --- Player projectiles vs enemies ---
  const playerProjectiles = world.playerProjectiles || [];
  for (const proj of playerProjectiles) {
    if (proj.consumed) continue;
    for (const e of state.enemies) {
      if (e.dead) continue;
      const box = { x: e.x, y: e.y, w: e.w, h: e.h };
      const pb = { x: proj.x - proj.radius, y: proj.y - proj.radius, w: proj.radius * 2, h: proj.radius * 2 };
      if (overlaps(box, pb)) {
        proj.consumed = true;
        damageEnemy(e, proj.damage, { source: 'player-projectile' });
        break;
      }
    }
  }

  updateProjectiles(dt, world);
  updateParticles(dt);
}

/** Defeat by stomp. Emits 'enemy.stomped' so the player controller can bounce. */
function stompEnemy(e, player) {
  e.hp = 0;
  defeatEnemy(e, { cause: 'stomp' });
  state.events.emit('enemy.stomped', { enemyId: e.id, enemyType: e.type, ...(player?.index !== undefined ? { playerIndex: player.index } : {}) });
}

/** Apply a brief, non-damaging radial nudge to nearby small fish. */
function applyCallPulse(event = {}) {
  if (!Number.isFinite(event.x) || !Number.isFinite(event.y)) return 0;
  const radius = 260;
  const reactiveTypes = new Set(['flyer', 'clownfish', 'angelfish', 'lanternfish']);
  let nudged = 0;
  for (const enemy of state.enemies) {
    if (enemy.dead || !reactiveTypes.has(enemy.type) || (enemy.pressureStunMs ?? 0) > 0) continue;
    const dx = enemy.x + enemy.w / 2 - event.x;
    const dy = enemy.y + enemy.h / 2 - event.y;
    const distance = Math.hypot(dx, dy);
    if (distance > radius) continue;
    const directionX = distance > 1 ? dx / distance : (enemy.id % 2 === 0 ? 1 : -1);
    const directionY = distance > 1 ? dy / distance : 0;
    // A brief, non-damaging displacement gives the low pulse a readable effect
    // without interrupting larger threats or overriding a stronger pressure burst.
    enemy.pressureStunMs = 0.2;
    enemy.pressureVx = Math.max(-180, Math.min(180, directionX * 180));
    enemy.pressureVy = Math.max(-90, Math.min(70, directionY * 90 - 24));
    state.events.emit('enemy.callNudged', {
      enemyId: enemy.id, enemyType: enemy.type,
      playerIndex: Number.isInteger(event.playerIndex) ? event.playerIndex : null,
      durationMs: 200
    });
    nudged += 1;
  }
  return nudged;
}

/** Apply a directional pressure burst to enemies and eligible boss telegraphs. */
function applyPressureBurst(event = {}) {
  if (!Number.isFinite(event.x) || !Number.isFinite(event.y) ||
      !Number.isFinite(event.range) || !event.direction ||
      !Number.isFinite(event.direction.x) || !Number.isFinite(event.direction.y)) return 0;
  const halfAngle = Number.isFinite(event.halfAngle) ? event.halfAngle : 0.55;
  const strength = (Number.isFinite(event.strength) ? Math.max(0, Math.min(360, event.strength)) : 0) *
    (Number.isFinite(event.interruptStrength) ? Math.max(0, Math.min(1, event.interruptStrength)) : 1);
  if (strength <= 0) return 0;
  let interrupted = 0;
  for (const enemy of state.enemies) {
    if (enemy.dead) continue;
    const dx = enemy.x + enemy.w / 2 - event.x;
    const dy = enemy.y + enemy.h / 2 - event.y;
    const distance = Math.hypot(dx, dy);
    if (distance > event.range) continue;
    if (distance > 1 && (dx * event.direction.x + dy * event.direction.y) / distance < Math.cos(halfAngle)) continue;
    enemy.pressureStunMs = Math.max(enemy.pressureStunMs ?? 0, 0.55);
    enemy.pressureVx = Math.max(-420, Math.min(420, event.direction.x * strength * 1.15));
    enemy.pressureVy = Math.max(-360, Math.min(360, event.direction.y * strength * 1.15));
    state.events.emit('enemy.pressureInterrupted', {
      enemyId: enemy.id, enemyType: enemy.type, emitterId: event.emitterId,
      relayId: event.relayId ?? null, durationMs: 550
    });
    interrupted += 1;
  }
  const boss = state.activeBossId != null ? state.bosses.get(state.activeBossId) : null;
  if (boss && !boss.defeated && boss.def.pressureInterruptible &&
      boss.dashState?.phase === 'telegraph') {
    const dx = boss.x + boss.w / 2 - event.x;
    const dy = boss.y + boss.h / 2 - event.y;
    const distance = Math.hypot(dx, dy);
    const inRange = distance <= event.range;
    const inCone = distance <= 1 ||
      (dx * event.direction.x + dy * event.direction.y) / distance >= Math.cos(halfAngle);
    if (inRange && inCone) {
      // Cancel the charge and force a readable recovery pause before another attack.
      const recoveryMs = Math.max(900, Math.min(1800, event.bossRecoveryMs ?? 1250));
      boss.dashState = null;
      boss.vx = 0;
      boss.attackTimer = Math.max(boss.attackTimer, recoveryMs / 1000);
      state.events.emit('boss.pressureInterrupted', {
        bossId: boss.id, emitterId: event.emitterId ?? null,
        relayId: event.relayId ?? null, recoveryMs
      });
    }
  }
  return interrupted;
}

function damageEnemy(enemy, amount, meta = {}) {
  if (!enemy || enemy.dead) return false;
  enemy.hp -= amount;
  enemy.hitFlash = 0.12;
  if (enemy.hp <= 0) {
    defeatEnemy(enemy, meta);
    return true;
  }
  state.events.emit('enemy.damaged', { enemyId: enemy.id, amount, ...meta });
  return false;
}

function defeatEnemy(e, meta = {}) {
  if (e.dead) return;
  e.dead = true;
  for (let i = 0; i < 10; i++) {
    state.particles.push(createParticle(e.x + e.w / 2, e.y + e.h / 2, e.palette, state.rng));
  }
  state.events.emit('enemy.defeated', { enemyId: e.id, enemyType: e.type, x: e.x, y: e.y, ...meta });
}

function emitPlayerDamage(world, amount, meta, player = world.player) {
  const applied = typeof player.onDamaged === 'function'
    ? player.onDamaged(amount, meta.source) === true
    : false;
  // Report only successful damage; invulnerability and protection must not cost lives.
  if (applied) state.events.emit('player.damaged', { amount, ...meta, ...(player.index !== undefined ? { playerIndex: player.index } : {}), applied: true });
}

// ---------------------------------------------------------------------------
// Bosses
// ---------------------------------------------------------------------------

/**
 * Spawn the boss for a world (bosses belong to worlds 1-7, met after levels 3, 6, 9, 12, 15, 18, 21).
 * Hard boss health is exactly twice Easy boss health (guaranteed).
 * @param {{world:number, difficulty:'easy'|'hard', arena:{x,y,w,h}}} opts
 */
function spawnBoss({ bossId, difficulty = 'easy', arena }) {
  if (!BOSS_DEFS[bossId]) throw new Error(`spawnBoss: unknown boss ID ${bossId}.`);
  const boss = createBoss(bossId, difficulty, arena);
  state.bosses.set(bossId, boss);
  state.activeBossId = bossId;
  return boss;
}

function resolveBoss(target) {
  if (typeof target === 'string') return state.bosses.get(target) || null;
  if (typeof target === 'number') return null; // world-number aliases are deliberately unsupported
  if (target && typeof target === 'object' && target.def) return state.bosses.get(target.id) || target;
  if (state.activeBossId != null) return state.bosses.get(state.activeBossId) || null;
  return null;
}

function describeBossCombatState(boss) {
  if (!boss) return null;
  let combatState = 'windup';
  if (boss.defeated) combatState = 'defeated';
  else if (boss.dashState?.phase === 'telegraph') combatState = 'telegraph';
  else if (boss.dashState?.phase === 'dashing') combatState = 'dashing';
  else {
    const interval = boss.def.attackInterval * (boss.phase === 2 ? 0.65 : 1);
    if (boss.attackTimer > interval * 0.55) combatState = 'recovery';
  }
  return {
    bossId: boss.id, world: boss.world, state: combatState,
    remainingMs: combatState === 'recovery' ? Math.max(0, boss.attackTimer * 1000) : 0,
    phase: boss.phase ?? 1
  };
}

function emitBossCombatState(boss) {
  const snapshot = describeBossCombatState(boss);
  if (!snapshot || boss.combatState === snapshot.state) return;
  const previousState = boss.combatState ?? null;
  boss.combatState = snapshot.state;
  state.events.emit('boss.combatStateChanged', { ...snapshot, previousState });
}

/** Apply damage to a boss. Accepts a boss object, a world number, or nothing (active boss). */
function damageBoss(target, amount, meta = {}) {
  const boss = resolveBoss(target);
  if (!boss || boss.defeated) return false;
  boss.health = Math.max(0, boss.health - amount);
  boss.hitFlash = 0.12;
  const previousPhase = boss.phase ?? 1;
  if (boss.health <= boss.maxHealth / 2) boss.phase = 2;
  if (boss.phase !== previousPhase) {
    state.events.emit('boss.phaseChanged', {
      bossId: boss.id, world: boss.world, previousPhase,
      phase: boss.phase, health: boss.health, maxHealth: boss.maxHealth
    });
  }
  state.events.emit('boss.damaged', { bossId: boss.id, world: boss.world, health: boss.health, maxHealth: boss.maxHealth, phase: boss.phase ?? 1, ...meta });

  if (boss.health <= 0) {
    boss.defeated = true;
    boss.defeatTimer = DEFEAT_ANIMATION_DURATION;
    boss.vx = 0;
    // 'boss.defeating' = animation starts; 'boss.defeated' fires when the animation finishes.
    state.events.emit('boss.defeating', { bossId: boss.id, world: boss.world });
    for (let i = 0; i < 24; i++) {
      state.particles.push(createParticle(boss.x + boss.w / 2, boss.y + boss.h / 2, boss.def.accent, state.rng));
    }
    return true;
  }
  return false;
}

/**
 * Advance the active/specified boss: movement, attack pattern, defeat animation.
 * @param {number} dt
 * @param {object} world { player, platforms, gravity?, bounds }
 */
function updateBoss(dt, world) {
  const boss = state.activeBossId != null ? state.bosses.get(state.activeBossId) : null;
  if (!boss) return;
  boss.animationTime = (boss.animationTime ?? 0) + dt;
  boss.hitFlash = Math.max(0, boss.hitFlash - dt);

  if (boss.defeated) {
    emitBossCombatState(boss);
    // Defeat animation: shake, sink and fade out; then emit the final event.
    boss.defeatTimer -= dt;
    boss.y += 30 * dt;
    boss.x += Math.sin(boss.defeatTimer * 40) * 2;
    if (boss.defeatTimer <= 0 && !boss.defeatEventSent) {
      boss.defeatEventSent = true;
      state.events.emit('boss.defeated', { bossId: boss.id, world: boss.world });
    }
    return;
  }

  // Patrol back and forth across the arena; dash overrides patrol velocity.
  const { arena } = boss;
  const patrolling = !boss.dashState && !boss.bonus?.hold; // echo guardians can stand still (stunned, ringing, exhausted)
  if (patrolling) {
    boss.x += boss.def.walkSpeed * boss.dir * dt;
    if (boss.x <= arena.x + 8) boss.dir = 1;
    if (boss.x + boss.w >= arena.x + arena.w - 8) boss.dir = -1;
  } else if (boss.dashState?.phase === 'dashing') {
    boss.dashState.timer -= dt;
    boss.x += boss.vx * dt;
    boss.x = Math.max(arena.x + 8, Math.min(boss.x, arena.x + arena.w - boss.w - 8));
    if (boss.dashState.timer <= 0) { boss.vx = 0; boss.dashState = null; }
  } else if (boss.dashState?.phase === 'telegraph') {
    boss.dashState.timer -= dt;
    if (boss.dashState.auto && boss.dashState.timer <= 0) boss.dashState = { phase: 'dashing', timer: 0.45 };
  }

  runBossPattern(boss, dt, {
    fireProjectile: (x, y, vx, vy, opts) => state.projectiles.push(createProjectile(x, y, vx, vy, { ...opts, ownerId: boss.id, idFactory: nextId })),
    spawnMinion: (type, x, y) => {
      const e = createEnemy(type, x, y, { difficulty: boss.difficultyKey, platform: null, rng: state.rng, idFactory: nextId });
      e.patrolMin = arena.x; e.patrolMax = arena.x + arena.w - e.w;
      state.enemies.push(e);
    },
    playerBounds: nearestBounds(world, boss),
    arena, playerProjectiles: world.playerProjectiles || [], windowOpen: world.bossVulnerable !== false,
    rng: state.rng,
  });

  // Boss is damaged by player projectiles.
  const playerProjectiles = world.playerProjectiles || [];
  for (const proj of playerProjectiles) {
    if (proj.consumed) continue;
    const pb = { x: proj.x - proj.radius, y: proj.y - proj.radius, w: proj.radius * 2, h: proj.radius * 2 };
    if (overlaps(boss, pb)) {
      proj.consumed = true;
      // Echo guardians decide how much of a shot lands (their own shield, ward or weak point); others take it as is.
      const hit = boss.bonus
        ? resolveBonusHit(boss, proj, {
          windowOpen: world.bossVulnerable !== false, playerBounds: nearestBounds(world, boss),
          fireProjectile: (x, y, vx, vy, opts) => state.projectiles.push(createProjectile(x, y, vx, vy, { ...opts, ownerId: boss.id, idFactory: nextId }))
        })
        : { damage: proj.damage };
      if (world.bossVulnerable !== false && hit.damage > 0) {
        damageBoss(boss, hit.damage, { source: 'player-projectile' });
      } else {
        state.events.emit('boss.shielded', { bossId: boss.id, source: 'player-projectile', ...(hit.reflected ? { reflected: true } : {}) });
      }
    }
  }
  emitBossCombatState(boss);
}

/** True once the boss for the given world (or the active boss) has 0 HP. */
function isBossDefeated(bossId = state.activeBossId) {
  const boss = state.bosses.get(bossId);
  return !!boss && boss.health <= 0;
}

/** Get the boss object (for rendering the health bar or custom logic). */
function getBoss(bossId = state.activeBossId) {
  return state.bosses.get(bossId) || null;
}

// ---------------------------------------------------------------------------
// Projectiles & particles
// ---------------------------------------------------------------------------

function updateProjectiles(dt, world) {
  const players = playersOf(world);
  const bounds = world.bounds || { w: Infinity, h: Infinity };

  for (const p of state.projectiles) {
    if (p.consumed) continue;
    p.vy += (p.gravity || 0) * dt;
    p.x += p.vx * dt;
    p.y += p.vy * dt;
    p.ttl -= dt;
    if (p.ttl <= 0 || p.x < -50 || p.x > bounds.w + 50 || p.y > bounds.h + 50) p.consumed = true;

    // Enemy projectiles hit the player (respecting power-up protection).
    if (p.owner === 'enemy' && !p.consumed) {
      const pb = { x: p.x - p.radius, y: p.y - p.radius, w: p.radius * 2, h: p.radius * 2 };
      const victim = players.find(player => overlaps(boundsOf(player), pb) && !(typeof player.isInvulnerable === 'function' && player.isInvulnerable()));
      if (victim) {
        p.consumed = true;
        emitPlayerDamage(world, p.damage, { source: 'enemy-projectile' }, victim);
      }
    }
  }
  state.projectiles = state.projectiles.filter(p => !p.consumed);
}

function updateParticles(dt) {
  for (const pt of state.particles) {
    pt.vy += 500 * dt;
    pt.x += pt.vx * dt;
    pt.y += pt.vy * dt;
    pt.life -= dt;
  }
  state.particles = state.particles.filter(p => p.life > 0);
}

// ---------------------------------------------------------------------------
// Rendering (canvas 2d)
// ---------------------------------------------------------------------------

/** Render enemies, projectiles, particles, and the boss + its health bar. */
function renderEnemies(g, camera = { x: 0, y: 0 }) {
  if (!g) return;

  // Particles
  for (const pt of state.particles) {
    g.globalAlpha = Math.max(0, pt.life / pt.maxLife);
    g.fillStyle = pt.color;
    g.fillRect(pt.x - pt.size / 2, pt.y - pt.size / 2, pt.size, pt.size);
  }
  g.globalAlpha = 1;

  // Projectiles
  for (const p of state.projectiles) {
    g.fillStyle = p.color;
    g.beginPath();
    g.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
    g.fill();
  }

  // Enemies: three distinct underwater creature silhouettes.
  for (const e of state.enemies) {
    if (e.dead) continue;
    const cx = e.x + e.w / 2, cy = e.y + e.h / 2;
    const facing = e.dir >= 0 ? 1 : -1;
    const body = e.hitFlash > 0 ? '#ffffff' : e.palette;
    g.save();
    g.translate(cx, cy);
    g.scale(facing, 1);
    g.lineWidth = 2;
    g.lineJoin = 'round';
    g.lineCap = 'round';
    g.strokeStyle = '#243448';
    g.fillStyle = body;

    if (drawEnemySprite(g, e)) {
      // enemy-sprites: art from the sheet replaces the procedural drawing below.
    } else if (e.type === 'walker') {
      // Reef crawler: crab shell, pincers and articulated legs.
      g.strokeStyle = '#243448';
      for (const side of [-1, 1]) {
        g.beginPath(); g.moveTo(side * 5, 4); g.lineTo(side * 9, 9); g.lineTo(side * 12, 7); g.stroke();
        g.beginPath(); g.moveTo(side * 3, 6); g.lineTo(side * 4, 10); g.stroke();
        g.beginPath(); g.moveTo(side * 8, 1); g.lineTo(side * 12, -3); g.lineTo(side * 13, 1); g.stroke();
      }
      g.fillStyle = body;
      g.beginPath(); g.ellipse(0, 0, e.w * .43, e.h * .43, 0, Math.PI, Math.PI * 2); g.lineTo(e.w * .43, 5); g.quadraticCurveTo(0, e.h * .62, -e.w * .43, 5); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#f6c76b';
      g.beginPath(); g.ellipse(0, 3, e.w * .25, e.h * .2, 0, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#243448';
      g.beginPath(); g.moveTo(-4, -5); g.lineTo(-2, -8); g.moveTo(4, -5); g.lineTo(6, -8); g.stroke();
      g.fillStyle = '#fff';
      g.beginPath(); g.arc(3, -5, 3, 0, Math.PI * 2); g.fill(); g.stroke();
      g.beginPath(); g.arc(9, -4, 2.7, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = '#17212b';
      g.beginPath(); g.arc(4, -5, 1.2, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(10, -4, 1.1, 0, Math.PI * 2); g.fill();
    } else if (e.type === 'flyer') {
      // Glow jellyfish: domed bell, flowing tentacles and bright core.
      g.fillStyle = body;
      g.beginPath(); g.moveTo(-e.w * .48, 0); g.quadraticCurveTo(-e.w * .42, -e.h * .62, 0, -e.h * .55); g.quadraticCurveTo(e.w * .42, -e.h * .62, e.w * .48, 0); g.quadraticCurveTo(0, e.h * .2, -e.w * .48, 0); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = 'rgba(255,255,255,0.28)';
      g.beginPath(); g.ellipse(-2, -e.h * .28, e.w * .2, e.h * .12, -.2, 0, Math.PI * 2); g.fill();
      g.strokeStyle = body; g.lineWidth = 2.5;
      for (const offset of [-7, -2, 4, 9]) {
        g.beginPath(); g.moveTo(offset, 1); g.bezierCurveTo(offset - 3, 6, offset + 3, 9, offset, e.h * .55); g.stroke();
      }
      g.fillStyle = '#fff';
      g.beginPath(); g.arc(2, -1, 2.6, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(8, -1, 2.6, 0, Math.PI * 2); g.fill();
      g.fillStyle = '#17212b';
      g.beginPath(); g.arc(3, -1, 1.1, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(9, -1, 1.1, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#243448'; g.lineWidth = 1.5;
      g.beginPath(); g.arc(5, 3, 2.5, .15, Math.PI - .15); g.stroke();
    } else if (['angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'].includes(e.type)) {
      // Fish family: readable species silhouettes, with distinct fins, stripes, spines and lure.
      g.fillStyle=body;
      if(e.type==='angelfish'){
        g.beginPath();g.ellipse(0,0,e.w*.34,e.h*.38,0,0,Math.PI*2);g.fill();g.stroke();
        g.fillStyle='#ffe9a8';g.beginPath();g.moveTo(-e.w*.12,-e.h*.38);g.lineTo(-e.w*.05,-e.h*.9);g.lineTo(e.w*.1,-e.h*.35);g.closePath();g.fill();g.stroke();
        for(let band=-1;band<=1;band++){g.strokeStyle='#fff0ce';g.lineWidth=3;g.beginPath();g.moveTo(band*7,-e.h*.22);g.lineTo(band*7,e.h*.24);g.stroke();}
        g.fillStyle=body;g.beginPath();g.moveTo(-e.w*.25,0);g.lineTo(-e.w*.52,-e.h*.3);g.lineTo(-e.w*.48,e.h*.3);g.closePath();g.fill();g.stroke();
      }else if(e.type==='clownfish'){
        g.beginPath();g.ellipse(0,0,e.w*.36,e.h*.38,0,0,Math.PI*2);g.fill();g.stroke();
        g.fillStyle='#fff5e8';for(const stripeX of [-e.w*.12,e.w*.12]){g.beginPath();g.ellipse(stripeX,0,3,e.h*.3,0,0,Math.PI*2);g.fill();g.stroke();}
        g.fillStyle=body;g.beginPath();g.moveTo(-e.w*.3,0);g.lineTo(-e.w*.55,-e.h*.3);g.lineTo(-e.w*.52,e.h*.3);g.closePath();g.fill();g.stroke();
      }else if(e.type==='piranha'){
        g.beginPath();g.ellipse(0,0,e.w*.36,e.h*.4,0,0,Math.PI*2);g.fill();g.stroke();
        g.fillStyle='#fff';for(let tooth=0;tooth<4;tooth++){g.beginPath();g.moveTo(e.w*.18+tooth*3,2);g.lineTo(e.w*.2+tooth*3,7);g.lineTo(e.w*.23+tooth*3,2);g.fill();}
        g.fillStyle=body;g.beginPath();g.moveTo(-e.w*.25,0);g.lineTo(-e.w*.52,-e.h*.35);g.lineTo(-e.w*.48,e.h*.35);g.closePath();g.fill();g.stroke();
      }else if(e.type==='swordfish'){
        g.beginPath();g.ellipse(-e.w*.08,0,e.w*.32,e.h*.34,0,0,Math.PI*2);g.fill();g.stroke();
        g.fillStyle=body;g.beginPath();g.moveTo(e.w*.18,-2);g.lineTo(e.w*.58,-e.h*.05);g.lineTo(e.w*.18,3);g.closePath();g.fill();g.stroke();
        g.beginPath();g.moveTo(-e.w*.25,0);g.lineTo(-e.w*.52,-e.h*.3);g.lineTo(-e.w*.48,e.h*.3);g.closePath();g.fill();g.stroke();
      }else if(e.type==='lionfish'){
        g.beginPath();g.ellipse(0,0,e.w*.32,e.h*.34,0,0,Math.PI*2);g.fill();g.stroke();
        for(let spine=0;spine<9;spine++){const a=-Math.PI*.82+spine*Math.PI*.205;g.strokeStyle='#ffe1a0';g.beginPath();g.moveTo(Math.cos(a)*e.w*.25,Math.sin(a)*e.h*.25);g.lineTo(Math.cos(a)*e.w*.6,Math.sin(a)*e.h*.6);g.stroke();}
      }else if(e.type==='lanternfish'){
        g.beginPath();g.ellipse(0,0,e.w*.34,e.h*.34,0,0,Math.PI*2);g.fill();g.stroke();
        g.strokeStyle='#9effff';g.beginPath();g.moveTo(e.w*.08,-e.h*.25);g.lineTo(e.w*.25,-e.h*.5);g.lineTo(e.w*.34,-e.h*.48);g.stroke();
        g.fillStyle='#d5ffff';g.shadowColor='#69ffff';g.shadowBlur=14;g.beginPath();g.arc(e.w*.34,-e.h*.48,4,0,Math.PI*2);g.fill();g.shadowBlur=0;
      }else{
        g.beginPath();g.ellipse(0,0,e.w*.36,e.h*.34,0,0,Math.PI*2);g.fill();g.stroke();
        g.fillStyle=body;g.beginPath();g.moveTo(-e.w*.25,0);g.lineTo(-e.w*.55,-e.h*.3);g.lineTo(-e.w*.48,e.h*.3);g.closePath();g.fill();g.stroke();
        g.beginPath();g.moveTo(e.w*.1,-e.h*.28);g.lineTo(e.w*.2,-e.h*.5);g.lineTo(e.w*.3,-e.h*.25);g.closePath();g.fill();g.stroke();
      }
      g.fillStyle='#fff';g.beginPath();g.arc(e.w*.2,-e.h*.1,3,0,Math.PI*2);g.fill();g.stroke();
      g.fillStyle='#17212b';g.beginPath();g.arc(e.w*.21,-e.h*.1,1.3,0,Math.PI*2);g.fill();
    } else if (e.type === 'razorfin') {
      // Razorfin: streamlined predator with forked tail, dorsal fin and sharp teeth.
      g.fillStyle = body;
      g.beginPath(); g.moveTo(-e.w*.28,0); g.lineTo(-e.w*.53,-e.h*.38); g.lineTo(-e.w*.48,e.h*.38); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-e.w*.12,-e.h*.22); g.lineTo(e.w*.02,-e.h*.58); g.lineTo(e.w*.2,-e.h*.2); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.ellipse(1,0,e.w*.38,e.h*.34,0,0,Math.PI*2); g.fill(); g.stroke();
      g.fillStyle = '#ffd18a'; g.beginPath(); g.moveTo(e.w*.18,1); g.lineTo(e.w*.48,0); g.lineTo(e.w*.18,7); g.closePath(); g.fill();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(e.w*.22,-e.h*.12,3,0,Math.PI*2); g.fill(); g.stroke();
      g.fillStyle = '#17212b'; g.beginPath(); g.arc(e.w*.25,-e.h*.12,1.3,0,Math.PI*2); g.fill();
      g.fillStyle = '#fff';
      for(let tooth=0;tooth<3;tooth++){g.beginPath();g.moveTo(e.w*.28+tooth*2,2);g.lineTo(e.w*.31+tooth*2,6);g.lineTo(e.w*.34+tooth*2,2);g.fill();}
    } else if (e.type === 'electricRay') {
      // Electric ray: broad diamond wings, tail and luminous electrical markings.
      g.fillStyle = body;
      g.beginPath(); g.moveTo(-e.w*.48,0); g.quadraticCurveTo(-e.w*.28,-e.h*.22,0,-e.h*.38); g.quadraticCurveTo(e.w*.28,-e.h*.22,e.w*.48,0); g.lineTo(e.w*.18,e.h*.35); g.quadraticCurveTo(0,e.h*.5,-e.w*.18,e.h*.35); g.closePath(); g.fill(); g.stroke();
      g.strokeStyle = '#b9fbff'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(0,e.h*.28); g.lineTo(-2,e.h*.48); g.lineTo(1,e.h*.62); g.stroke();
      g.beginPath(); g.moveTo(-e.w*.22,-2); g.lineTo(-e.w*.08,-e.h*.16); g.lineTo(0,-2); g.lineTo(e.w*.1,-e.h*.16); g.lineTo(e.w*.22,-2); g.stroke();
      g.fillStyle = '#fff'; g.beginPath(); g.arc(-5,-1,2.4,0,Math.PI*2); g.fill(); g.beginPath(); g.arc(5,-1,2.4,0,Math.PI*2); g.fill();
      g.fillStyle = '#17364a'; g.beginPath(); g.arc(-5,-1,1,0,Math.PI*2); g.fill(); g.beginPath(); g.arc(5,-1,1,0,Math.PI*2); g.fill();
    } else if (e.type === 'undertowEel') {
      // Violet ribbon eel with swept fins and a glowing lure.
      g.fillStyle=body;g.beginPath();g.moveTo(-e.w*.48,0);g.quadraticCurveTo(-e.w*.12,-e.h*.72,e.w*.38,-e.h*.18);
      g.quadraticCurveTo(e.w*.55,0,e.w*.34,e.h*.22);g.quadraticCurveTo(-e.w*.12,e.h*.5,-e.w*.48,0);g.closePath();g.fill();g.stroke();
      g.fillStyle='#d7c8ff';g.beginPath();g.moveTo(-e.w*.22,-e.h*.18);g.lineTo(-e.w*.48,-e.h*.58);g.lineTo(-e.w*.05,-e.h*.28);g.closePath();g.fill();g.stroke();
      g.strokeStyle='#e9dcff';g.beginPath();g.moveTo(e.w*.24,-e.h*.08);g.lineTo(e.w*.43,-e.h*.58);g.stroke();
      g.fillStyle='#fff';g.beginPath();g.arc(e.w*.28,-e.h*.1,2.7,0,Math.PI*2);g.fill();
      g.fillStyle='#292044';g.beginPath();g.arc(e.w*.3,-e.h*.1,1.2,0,Math.PI*2);g.fill();
    } else if (e.type === 'bubbleMine') {
      // Pink floating orb with scalloped shell spikes and a bright inner core.
      g.fillStyle='rgba(255,255,255,0.22)';g.beginPath();g.arc(0,0,e.w*.48,0,Math.PI*2);g.fill();
      g.fillStyle=body;g.beginPath();g.arc(0,0,e.w*.39,0,Math.PI*2);g.fill();g.stroke();
      g.strokeStyle='#fff0fb';for(let i=0;i<8;i++){const a=i*Math.PI/4;g.beginPath();g.moveTo(Math.cos(a)*e.w*.35,Math.sin(a)*e.h*.35);g.lineTo(Math.cos(a)*e.w*.52,Math.sin(a)*e.h*.52);g.stroke();}
      g.fillStyle='#fff';g.beginPath();g.arc(-5,-5,4,0,Math.PI*2);g.fill();g.fillStyle='#8d4778';g.beginPath();g.arc(-4,-5,1.6,0,Math.PI*2);g.fill();
      g.fillStyle='#ffe8f7';g.beginPath();g.arc(5,5,4,0,Math.PI*2);g.fill();
    } else if (e.type === 'frostWisp') {
      // Spectral frost spirit with an icy crown and luminous eye.
      g.fillStyle=body;g.beginPath();g.moveTo(0,-e.h*.52);g.quadraticCurveTo(e.w*.55,-e.h*.18,e.w*.34,e.h*.24);
      g.lineTo(0,e.h*.52);g.lineTo(-e.w*.34,e.h*.24);g.quadraticCurveTo(-e.w*.55,-e.h*.18,0,-e.h*.52);g.closePath();g.fill();g.stroke();
      g.fillStyle='#e9fbff';g.beginPath();g.moveTo(-e.w*.3,-e.h*.28);g.lineTo(-e.w*.38,-e.h*.62);g.lineTo(-e.w*.08,-e.h*.38);
      g.lineTo(e.w*.08,-e.h*.38);g.lineTo(e.w*.38,-e.h*.62);g.lineTo(e.w*.3,-e.h*.28);g.closePath();g.fill();g.stroke();
      g.fillStyle='#fff';g.beginPath();g.arc(0,-2,4,0,Math.PI*2);g.fill();g.fillStyle='#3c647e';g.beginPath();g.arc(1,-2,1.6,0,Math.PI*2);g.fill();
    } else {
      // Spined puffer turret: round armored fish, fins and a cannon muzzle.
      g.strokeStyle = '#243448';
      for (let angle = 0; angle < Math.PI * 2; angle += Math.PI / 4) {
        g.beginPath();
        g.moveTo(Math.cos(angle) * e.w * .32, Math.sin(angle) * e.h * .34);
        g.lineTo(Math.cos(angle) * e.w * .53, Math.sin(angle) * e.h * .58);
        g.stroke();
      }
      g.fillStyle = body;
      g.beginPath(); g.ellipse(-1, 1, e.w * .39, e.h * .43, 0, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = '#f6d58a';
      g.beginPath(); g.ellipse(-1, 5, e.w * .22, e.h * .19, 0, 0, Math.PI * 2); g.fill();
      g.fillStyle = body;
      g.beginPath(); g.moveTo(-e.w * .25, -2); g.lineTo(-e.w * .52, -8); g.lineTo(-e.w * .45, 5); g.closePath(); g.fill(); g.stroke();
      g.beginPath(); g.moveTo(-e.w * .2, 4); g.lineTo(-e.w * .48, 10); g.lineTo(0, 8); g.closePath(); g.fill(); g.stroke();
      g.fillStyle = '#33485d';
      g.beginPath(); g.roundRect(e.w * .18, -5, e.w * .38, 8, 3); g.fill(); g.stroke();
      g.fillStyle = '#fff';
      g.beginPath(); g.arc(2, -7, 2.8, 0, Math.PI * 2); g.fill(); g.stroke();
      g.beginPath(); g.arc(8, -6, 2.8, 0, Math.PI * 2); g.fill(); g.stroke();
      g.fillStyle = '#17212b';
      g.beginPath(); g.arc(3, -7, 1.1, 0, Math.PI * 2); g.fill();
      g.beginPath(); g.arc(9, -6, 1.1, 0, Math.PI * 2); g.fill();
    }
    g.restore();
  }

  // Boss
  const boss = getBoss();
  if (boss) {
    const alpha = boss.defeated ? Math.max(0, boss.defeatTimer / DEFEAT_ANIMATION_DURATION) : (boss.bonus?.alpha ?? 1);
    g.globalAlpha = alpha;
    g.save();
    const anim = boss.animationTime ?? 0;
    const swim = Math.sin(anim * 3.2);
    const flutter = Math.sin(anim * 8.5);
    const windup = boss.dashState?.phase === 'telegraph' ? 1 : 0;
    g.translate(boss.x + boss.w / 2, boss.y + boss.h / 2 + Math.sin(anim * 2.4) * 2.2);
    g.rotate(Math.sin(anim * 1.6) * .025 - windup * boss.dir * .045);
    g.scale(1 + Math.sin(anim * 2.4) * .012 + windup * .035, 1 - Math.sin(anim * 2.4) * .012 - windup * .07);
    g.fillStyle = boss.hitFlash > 0 ? '#fff' : boss.def.color;
    g.strokeStyle = boss.def.accent;
    g.lineWidth = 4;
    const hw = boss.w / 2, hh = boss.h / 2;
    const body = boss.hitFlash > 0 ? '#fff' : boss.def.color;
    const detail = boss.def.accent;
    const phasePulse = 0.5 + 0.5 * Math.sin(anim * (boss.phase === 2 ? 7.2 : 3.8)); // boss-sprites: pulse (shared)
    const stroke = (width = 3) => { g.lineWidth = width; g.lineJoin = 'round'; g.lineCap = 'round'; };
    const path = (points, close = true) => {
      g.beginPath();
      points.forEach(([x, y], i) => i ? g.lineTo(x, y) : g.moveTo(x, y));
      if (close) g.closePath();
      g.fill(); g.stroke();
    };
    g.fillStyle = body;
    g.strokeStyle = detail;
    stroke(3);

    // boss-sprites: sprite art replaces the procedural body below when its sheet is ready.
    const spriteDrawn = drawBossSprite(g, boss, anim);
    if (!spriteDrawn) {
    // Living appendages are drawn behind the body so their joints feel attached.
    // Every motion is deterministic from the boss animation clock (no frame-rate dependence).
    if (boss.def.shape === 'serpent' || boss.def.shape === 'sovereign') {
      // A flexible two-joint tail and forked caudal fin, continuously swaying.
      g.save();
      g.translate(-hw * .68, hh * .05);
      g.rotate(swim * .18);
      g.strokeStyle = detail; g.lineWidth = Math.max(5, boss.h * .13);
      g.beginPath(); g.moveTo(0,0); g.quadraticCurveTo(-hw*.42,hh*.2,-hw*.82,Math.sin(anim*3.2+.8)*hh*.34); g.stroke();
      g.translate(-hw*.82,Math.sin(anim*3.2+.8)*hh*.34);
      g.rotate(Math.sin(anim*3.2+.8)*.28);
      g.fillStyle = detail;
      path([[-2,0],[-hw*.36,-hh*.44],[-hw*.27,-hh*.05],[-hw*.4,hh*.42],[3,4]]);
      g.restore();
      // Paired pectoral fins flap in opposite phase, like a swimming shark.
      for (const side of [-1,1]) {
        g.save(); g.translate(side*hw*.28,hh*.18); g.rotate(side*(.24+flutter*.2));
        g.fillStyle = detail;
        path([[0,0],[side*hw*.52,hh*.16],[side*hw*.34,hh*.55],[-side*hw*.05,hh*.24]]);
        g.restore();
      }
      if (boss.def.shape === 'sovereign') {
        // Small dorsal fins flex along the back of the leviathan.
        for (let fin=0;fin<3;fin++) {
          const fx=-hw*.28+fin*hw*.34;
          g.save(); g.translate(fx,-hh*.65); g.rotate(Math.sin(anim*5+fin*.8)*.09);
          g.fillStyle=detail; path([[-7,8],[0,-hh*(.28+fin%2*.08)],[12,8]]);
          g.restore();
        }
      } else {
        // Serpent whiskers/tendrils ripple independently beneath the jaw.
        for (let tentacle=0;tentacle<3;tentacle++) {
          const tx=hw*.18+tentacle*hw*.17;
          g.save(); g.translate(tx,hh*.32); g.strokeStyle=detail; g.lineWidth=3;
          const wave=Math.sin(anim*5.2+tentacle*1.1)*7;
          g.beginPath(); g.moveTo(0,0); g.bezierCurveTo(8,wave, -5+wave,hh*.42, 4+wave,hh*.68); g.stroke();
          g.restore();
        }
      }
    } else if (boss.def.shape === 'warden') {
      // Kelp/root antlers and shoulder leaves ripple like fronds in a current.
      for (const side of [-1,1]) {
        g.save(); g.translate(side*hw*.55,-hh*.58); g.rotate(side*(.12+Math.sin(anim*3.8+side)*.16));
        g.strokeStyle=detail; g.lineWidth=4;
        g.beginPath(); g.moveTo(0,0); g.quadraticCurveTo(side*hw*.22,-hh*.5,side*hw*.42,-hh*.72); g.stroke();
        g.fillStyle=detail; path([[side*hw*.25,-hh*.38],[side*hw*.55,-hh*.55],[side*hw*.42,-hh*.25]]);
        g.restore();
      }
    } else if (boss.def.shape === 'brute') {
      // Coral pincers open and close on alternating beats.
      for (const side of [-1,1]) {
        g.save(); g.translate(side*hw*.72,hh*.05); g.rotate(side*(.08+Math.max(0,flutter)*.16));
        g.strokeStyle=detail; g.lineWidth=5; g.beginPath(); g.moveTo(0,0); g.lineTo(side*hw*.28,hh*.22); g.stroke();
        g.fillStyle=detail; path([[side*hw*.2,hh*.12],[side*hw*.48,hh*.02],[side*hw*.42,hh*.34]]);
        g.restore();
      }
    } else if (boss.def.shape === 'crystal') {
      // Shoulder crystals hover and counter-rotate, giving the golem a subtle magical pulse.
      for (const side of [-1,1]) {
        g.save(); g.translate(side*hw*.55,-hh*.3+Math.sin(anim*2.7+side)*3); g.rotate(side*(.08+Math.sin(anim*2.2)*.08));
        g.fillStyle=detail; path([[-7,8],[0,-hh*.32],[12,6],[3,hh*.18]]);
        g.restore();
      }
    }

    switch (boss.def.shape) {
      case 'brute': { // Coral Warden: broad crab-knight with a shell and pincers.
        g.fillStyle = detail;
        path([[-hw*.72,-hh*.08],[-hw-12,-hh*.55],[-hw-18,-hh*.25],[-hw*.78,hh*.18]]);
        path([[hw*.72,-hh*.08],[hw+12,-hh*.55],[hw+18,-hh*.25],[hw*.78,hh*.18]]);
        g.fillStyle = body;
        path([[-hw*.72,-hh*.42],[-hw*.48,-hh*.82],[0,-hh*.96],[hw*.48,-hh*.82],[hw*.72,-hh*.42],[hw*.65,hh*.52],[0,hh*.78],[-hw*.65,hh*.52]]);
        g.fillStyle = detail;
        path([[-hw*.52,-hh*.65],[-hw*.22,-hh*.94],[0,-hh*.68],[hw*.22,-hh*.94],[hw*.52,-hh*.65],[0,-hh*.48]]);
        g.fillStyle = body;
        for (const side of [-1,1]) {
          g.beginPath(); g.moveTo(side*hw*.55,hh*.2); g.lineTo(side*hw*.92,hh*.48); g.lineTo(side*hw*.7,hh*.64); g.lineTo(side*hw*.42,hh*.48); g.closePath(); g.fill(); g.stroke();
        }
        break;
      }
      case 'crystal': { // Ruin Colossus: faceted golem with shoulder shards.
        g.fillStyle = detail;
        path([[-hw*.72,-hh*.42],[-hw-7,-hh*.78],[-hw*.42,-hh*.62],[-hw*.2,-hh*.92],[0,-hh*.7],[hw*.2,-hh*.92],[hw*.42,-hh*.62],[hw+7,-hh*.78],[hw*.72,-hh*.42]]);
        g.fillStyle = body;
        path([[-hw*.56,-hh*.62],[-hw*.28,-hh],[hw*.18,-hh*.94],[hw*.58,-hh*.54],[hw*.48,hh*.62],[0,hh],[ -hw*.5,hh*.58]]);
        g.fillStyle = detail;
        path([[-hw*.28,-hh*.78],[0,-hh*.42],[hw*.22,-hh*.78],[hw*.08,-hh*.2],[0,hh*.22],[-hw*.12,-hh*.18]]);
        g.fillStyle = body;
        path([[-hw*.45,hh*.35],[-hw*.72,hh*.78],[-hw*.2,hh*.7]]);
        path([[hw*.45,hh*.35],[hw*.72,hh*.78],[hw*.2,hh*.7]]);
        break;
      }
      case 'serpent': { // Abyss Emperor: long sea-dragon head, horns and fins.
        g.fillStyle = detail;
        path([[-hw*.58,-hh*.28],[-hw*.92,-hh*.95],[-hw*.18,-hh*.62],[-hw*.05,-hh*.95],[hw*.2,-hh*.58],[hw*.78,-hh*.82],[hw*.52,-hh*.12]]);
        g.fillStyle = body;
        g.beginPath(); g.ellipse(0,0,hw*.86,hh*.62,0,0,Math.PI*2); g.fill(); g.stroke();
        g.fillStyle = detail;
        path([[hw*.35,-hh*.18],[hw*.98,0],[hw*.36,hh*.34],[hw*.62,hh*.08]]);
        path([[-hw*.48,hh*.12],[-hw*.88,hh*.68],[-hw*.2,hh*.42]]);
        // layered neck scales
        for(let i=0;i<4;i++){ g.beginPath(); g.arc(-hw*.42+i*13,hh*.18,5,0,Math.PI); g.stroke(); }
        break;
      }
      case 'warden': { // Kelp Guardian: armored plant sentinel with branching antlers.
        g.fillStyle = detail;
        path([[-hw*.48,-hh*.55],[-hw*.95,-hh*.98],[-hw*.78,-hh*.38],[-hw*.38,-hh*.2]]);
        path([[hw*.48,-hh*.55],[hw*.95,-hh*.98],[hw*.78,-hh*.38],[hw*.38,-hh*.2]]);
        g.fillStyle = body;
        path([[-hw*.56,-hh*.48],[-hw*.4,-hh*.9],[hw*.4,-hh*.9],[hw*.56,-hh*.48],[hw*.48,hh*.62],[0,hh*.9],[-hw*.48,hh*.62]]);
        g.fillStyle = detail;
        path([[-hw*.3,-hh*.72],[0,-hh*.96],[hw*.3,-hh*.72],[hw*.18,-hh*.34],[0,-hh*.48],[-hw*.18,-hh*.34]]);
        // leafy shoulder plates and root legs
        path([[-hw*.52,-hh*.12],[-hw*.98,hh*.12],[-hw*.72,hh*.48],[-hw*.38,hh*.28]]);
        path([[hw*.52,-hh*.12],[hw*.98,hh*.12],[hw*.72,hh*.48],[hw*.38,hh*.28]]);
        g.fillStyle = body;
        path([[-hw*.42,hh*.52],[-hw*.55,hh*.94],[-hw*.08,hh*.78]]);
        path([[hw*.42,hh*.52],[hw*.55,hh*.94],[hw*.08,hh*.78]]);
        break;
      }
      case 'sovereign': { // Ice Leviathan: crowned armored sea-beast with dorsal spikes.
        g.fillStyle = detail;
        path([[-hw*.68,-hh*.48],[-hw*.92,-hh*.98],[-hw*.42,-hh*.72],[-hw*.18,-hh],[0,-hh*.68],[hw*.18,-hh],[hw*.42,-hh*.72],[hw*.92,-hh*.98],[hw*.68,-hh*.48]]);
        g.fillStyle = body;
        path([[-hw*.68,-hh*.48],[-hw*.42,-hh*.82],[hw*.42,-hh*.82],[hw*.68,-hh*.48],[hw*.82,hh*.38],[hw*.38,hh*.88],[-hw*.38,hh*.88],[-hw*.82,hh*.38]]);
        g.fillStyle = detail;
        path([[-hw*.55,-hh*.4],[0,-hh*.66],[hw*.55,-hh*.4],[hw*.35,hh*.48],[0,hh*.68],[-hw*.35,hh*.48]]);
        // icy cheek fins
        path([[-hw*.62,-hh*.04],[-hw-8,hh*.28],[-hw*.58,hh*.48]]);
        path([[hw*.62,-hh*.04],[hw+8,hh*.28],[hw*.58,hh*.48]]);
        break;
      }
    }
    // boss-sprites: pulse defined above
    // Signature silhouette pieces: each named guardian gets a readable identity,
    // not just a recolored member of its archetype family.
    g.save();
    g.shadowColor = detail; g.shadowBlur = boss.phase === 2 ? 18 : 8;
    g.lineJoin = 'round'; g.lineCap = 'round';
    const crest = (points, color = detail) => { g.fillStyle = color; path(points); };
    if (boss.id.startsWith('coral-warden')) {
      // Crown of branching coral and a central pearl.
      crest([[-hw*.36,-hh*.7],[-hw*.53,-hh*1.22],[-hw*.25,-hh*.98],[-hw*.1,-hh*1.3],[0,-hh*.88],[hw*.16,-hh*1.27],[hw*.28,-hh*.96],[hw*.52,-hh*1.18],[hw*.36,-hh*.68]]);
      g.fillStyle = '#fff0c2'; g.beginPath(); g.arc(0,-hh*.78,5+phasePulse*1.5,0,Math.PI*2); g.fill();
    } else if (boss.id.startsWith('ruin-colossus')) {
      // Floating keystone halo and three orbiting shards.
      g.strokeStyle = detail; g.lineWidth = 3; g.beginPath(); g.ellipse(0,-hh*.72,hw*.48,hh*.17,0,Math.PI,Math.PI*2); g.stroke();
      for(let shard=0;shard<3;shard++){const a=anim*1.15+shard*Math.PI*2/3;g.save();g.translate(Math.cos(a)*hw*.62,-hh*.72+Math.sin(a)*hh*.16);g.rotate(a);crest([[0,-8],[6,0],[0,9],[-6,0]],'#e9fbff');g.restore();}
    } else if (boss.id.startsWith('abyss-emperor')) {
      // A split abyssal crown with a glowing third eye.
      crest([[-hw*.48,-hh*.42],[-hw*.72,-hh*1.02],[-hw*.18,-hh*.7],[0,-hh*1.18],[hw*.2,-hh*.7],[hw*.72,-hh*1.02],[hw*.48,-hh*.42]]);
      g.fillStyle = '#fff4a8'; g.shadowBlur = 20; g.beginPath(); g.arc(0,-hh*.53,5+phasePulse*2,0,Math.PI*2); g.fill();
    } else if (boss.id.startsWith('kelp-guardian')) {
      // Antler canopy with animated leaf tips.
      for(const side of [-1,1]){g.strokeStyle=detail;g.lineWidth=5;g.beginPath();g.moveTo(side*hw*.18,-hh*.62);g.bezierCurveTo(side*hw*.4,-hh*1.08,side*hw*.62,-hh*.95,side*hw*.68,-hh*1.24);g.stroke();crest([[side*hw*.57,-hh*1.08],[side*hw*.86,-hh*1.28],[side*hw*.78,-hh*.96]],'#d5ff9b');}
    } else if (boss.id.startsWith('ice-leviathan')) {
      // Six-point glacial diadem and a suspended ice crystal.
      crest([[-hw*.58,-hh*.68],[-hw*.64,-hh*1.12],[-hw*.34,-hh*.86],[-hw*.18,-hh*1.28],[0,-hh*.9],[hw*.18,-hh*1.28],[hw*.34,-hh*.86],[hw*.64,-hh*1.12],[hw*.58,-hh*.68]]);
      g.save();g.translate(0,-hh*1.12+Math.sin(anim*2.8)*3);g.rotate(anim*.35);crest([[0,-11],[8,0],[0,11],[-8,0]],'#efffff');g.restore();
    } else if (boss.id.startsWith('hadal-sovereign')) {
      // Pressure-ring crown and bioluminescent side gills.
      g.strokeStyle=detail;g.lineWidth=4;g.beginPath();g.arc(0,-hh*.42,hw*.5,Math.PI*1.08,Math.PI*1.92);g.stroke();
      for(const side of [-1,1])for(let gill=0;gill<3;gill++){g.globalAlpha=.55+phasePulse*.4;g.beginPath();g.moveTo(side*hw*.48,hh*(gill*.13-.05));g.quadraticCurveTo(side*hw*.78,hh*(gill*.13),side*hw*.58,hh*(gill*.13+.16));g.stroke();}
    } else if (boss.id.startsWith('frost-jotunn')) {
      // Heavy horned ice helm, with a bright brow gem.
      crest([[-hw*.48,-hh*.58],[-hw*.82,-hh*1.08],[-hw*.3,-hh*.9],[0,-hh*1.02],[hw*.3,-hh*.9],[hw*.82,-hh*1.08],[hw*.48,-hh*.58]]);
      g.fillStyle='#fff';g.shadowBlur=22;g.beginPath();g.arc(0,-hh*.73,6+phasePulse*2,0,Math.PI*2);g.fill();
    } else if (boss.id === 'primordial-convergence') {
      // Seven orbiting world-shards make the final encounter visually distinct.
      const colors=['#ff9d73','#f4d58d','#cf8aff','#a9ef83','#d8f6ff','#4ef6e6','#f2caff'];
      g.strokeStyle='rgba(255,255,255,.55)';g.lineWidth=2;g.beginPath();g.ellipse(0,0,hw*1.22,hh*1.12,-anim*.12,0,Math.PI*2);g.stroke();
      for(let shard=0;shard<7;shard++){const a=-anim*.72+shard*Math.PI*2/7;g.save();g.translate(Math.cos(a)*hw*1.18,Math.sin(a)*hh*1.1);g.rotate(a+anim*.3);crest([[0,-9],[7,0],[0,9],[-7,0]],colors[shard]);g.restore();}
    }
    g.restore();

    // Premium material pass: layered light, engraved motifs and a living energy core.
    // These details are shared by every registry entry, while the motif follows its archetype.
    g.save();
    const aura = g.createRadialGradient(0, 0, Math.min(hw, hh) * .18, 0, 0, Math.max(hw, hh) * 1.18);
    aura.addColorStop(0, boss.phase === 2 ? `${detail}55` : `${detail}22`);
    aura.addColorStop(1, `${detail}00`);
    g.fillStyle = aura;
    g.beginPath(); g.ellipse(0, 0, hw * 1.22, hh * 1.2, 0, 0, Math.PI * 2); g.fill();

    // A soft top-lit enamel gradient makes the body read as dimensional instead of flat.
    g.save();
    g.beginPath(); g.ellipse(0, 0, hw * .78, hh * .78, 0, 0, Math.PI * 2); g.clip();
    const enamel = g.createLinearGradient(-hw * .3, -hh, hw * .35, hh);
    enamel.addColorStop(0, 'rgba(255,255,255,0.34)');
    enamel.addColorStop(.34, 'rgba(255,255,255,0.08)');
    enamel.addColorStop(.72, 'rgba(4,16,34,0.04)');
    enamel.addColorStop(1, 'rgba(3,12,28,0.36)');
    g.fillStyle = enamel; g.fillRect(-hw, -hh, boss.w, boss.h * 2);
    const core = g.createRadialGradient(0, -hh * .1, 1, 0, -hh * .1, Math.min(hw, hh) * .62);
    core.addColorStop(0, `${detail}${boss.phase === 2 ? '66' : '35'}`);
    core.addColorStop(1, `${detail}00`);
    g.fillStyle = core; g.fillRect(-hw, -hh, boss.w, boss.h * 2);
    g.restore();

    // Fine etched details are deliberately different for each silhouette family.
    g.lineWidth = 1.6;
    g.strokeStyle = boss.phase === 2 ? 'rgba(255,255,255,0.72)' : 'rgba(255,255,255,0.34)';
    if (boss.def.shape === 'crystal' || boss.def.shape === 'sovereign') {
      for (let facet = -1; facet <= 1; facet++) {
        const fx = facet * hw * .28;
        g.beginPath(); g.moveTo(fx - 5, -hh * .42); g.lineTo(fx + 2, -hh * .08); g.lineTo(fx - 3, hh * .34); g.stroke();
      }
      g.strokeStyle = detail; g.globalAlpha = .75;
      for (let rune = 0; rune < 3; rune++) {
        const ry = -hh * .18 + rune * hh * .22;
        g.beginPath(); g.moveTo(-hw * .18, ry); g.lineTo(0, ry - 5); g.lineTo(hw * .18, ry); g.stroke();
      }
    } else if (boss.def.shape === 'serpent') {
      for (let row = 0; row < 3; row++) {
        for (let scale = 0; scale < 7; scale++) {
          const sx = -hw * .42 + scale * hw * .14 + (row % 2) * 4;
          const sy = -hh * .02 + row * hh * .17;
          g.beginPath(); g.arc(sx, sy, Math.max(2, hw * .045), .12, Math.PI - .12); g.stroke();
        }
      }
      g.strokeStyle = detail; g.beginPath(); g.arc(hw * .16, -hh * .12, Math.min(hw, hh) * .24, .2, 2.8); g.stroke();
    } else if (boss.def.shape === 'warden') {
      for (const side of [-1, 1]) {
        g.beginPath(); g.moveTo(side * hw * .16, hh * .52); g.quadraticCurveTo(side * hw * .3, hh * .12, side * hw * .48, -hh * .28); g.stroke();
        for (let leaf = 0; leaf < 3; leaf++) {
          const ly = hh * .12 - leaf * hh * .18;
          g.beginPath(); g.moveTo(side * hw * .3, ly); g.lineTo(side * hw * .48, ly - 8); g.stroke();
        }
      }
    } else {
      // Coral armour pores and shell growth rings.
      for (let pore = 0; pore < 12; pore++) {
        const angle = pore * Math.PI * 2 / 12;
        const px = Math.cos(angle) * hw * .43, py = Math.sin(angle) * hh * .43;
        g.fillStyle = 'rgba(255,238,205,0.5)';
        g.beginPath(); g.arc(px, py, 1.7 + (pore % 3) * .45, 0, Math.PI * 2); g.fill();
      }
      g.strokeStyle = 'rgba(255,240,210,0.32)';
      g.beginPath(); g.ellipse(0, -hh * .04, hw * .36, hh * .34, 0, Math.PI * 1.08, Math.PI * 1.92); g.stroke();
    }
    g.restore();

    } // end procedural body (boss-sprites)

    // Ascendant forms carry orbiting motes; their phase-two aura intensifies.
    if (boss.phase === 2) {
      g.save(); g.globalAlpha = .55 + phasePulse * .35; g.strokeStyle = detail; g.lineWidth = 2;
      g.setLineDash([5, 8]); g.beginPath();
      g.ellipse(0, 0, hw * (1.04 + phasePulse * .06), hh * (1.08 + phasePulse * .06), anim * .28, 0, Math.PI * 2);
      g.stroke(); g.setLineDash([]);
      for (let mote = 0; mote < 5; mote++) {
        const angle = anim * (1.1 + mote * .08) + mote * Math.PI * 2 / 5;
        const mx = Math.cos(angle) * hw * 1.02, my = Math.sin(angle) * hh * 1.08;
        g.fillStyle = '#fff'; g.shadowColor = detail; g.shadowBlur = 12;
        g.beginPath(); g.arc(mx, my, 2.2 + phasePulse, 0, Math.PI * 2); g.fill();
      }
      g.restore();
    }

    // Telegraphs visibly gather energy before a charge, giving attacks readable anticipation.
    if (boss.dashState?.phase === 'telegraph') {
      g.save(); g.globalAlpha = .38 + phasePulse * .34; g.strokeStyle = '#fff2a6'; g.lineWidth = 4;
      g.shadowColor = detail; g.shadowBlur = 18;
      g.beginPath(); g.ellipse(0, 0, hw * (1.12 + phasePulse * .12), hh * (1.12 + phasePulse * .12), 0, 0, Math.PI * 2); g.stroke();
      g.restore();
    }

    // Defeat choreography: an expanding energy rupture and fracture lines precede the fade.
    if (boss.defeated) {
      const progress = Math.max(0, Math.min(1, 1 - boss.defeatTimer / DEFEAT_ANIMATION_DURATION));
      g.save();
      g.globalAlpha = Math.max(0, 1 - progress) * .85;
      g.strokeStyle = '#ffffff'; g.lineWidth = 3 + progress * 5;
      g.shadowColor = detail; g.shadowBlur = 24;
      g.beginPath(); g.ellipse(0, 0, hw * (.35 + progress * 1.65), hh * (.35 + progress * 1.65), 0, 0, Math.PI * 2); g.stroke();
      g.globalAlpha = Math.max(0, 1 - progress * 1.35);
      g.strokeStyle = detail; g.lineWidth = 2;
      for(let crack=0;crack<8;crack++){
        const a=crack*Math.PI/4+anim*.15, r=Math.min(hw,hh)*.18;
        g.beginPath();g.moveTo(Math.cos(a)*r,Math.sin(a)*r);g.lineTo(Math.cos(a+.12)*(r+progress*hw*.9),Math.sin(a+.12)*(r+progress*hh*.9));g.stroke();
      }
      g.restore();
    }

    if (!spriteDrawn) { // procedural face (boss-sprites)
    // Face: expressive eyes, brow ridges and a visible jaw/mouth on every boss.
    g.fillStyle = boss.def.eyeColor;
    g.beginPath(); g.ellipse(-boss.w*.18,-hh*.2,7,10,-.18,0,Math.PI*2); g.fill();
    g.beginPath(); g.ellipse(boss.w*.12,-hh*.2,7,10,.18,0,Math.PI*2); g.fill();
    g.fillStyle = '#17212b';
    g.beginPath(); g.arc(-boss.w*.17,-hh*.2,3,0,Math.PI*2); g.fill();
    g.beginPath(); g.arc(boss.w*.13,-hh*.2,3,0,Math.PI*2); g.fill();
    g.strokeStyle = '#17212b'; stroke(3);
    g.beginPath(); g.moveTo(-hw*.28,hh*.22); g.quadraticCurveTo(0,hh*.43,hw*.28,hh*.22); g.stroke();
    g.fillStyle = '#f7f2dc';
    g.beginPath(); g.moveTo(-hw*.12,hh*.25); g.lineTo(-hw*.06,hh*.38); g.lineTo(0,hh*.26); g.lineTo(hw*.06,hh*.38); g.lineTo(hw*.12,hh*.25); g.closePath(); g.fill();
    } // end procedural face (boss-sprites)
    g.restore();

    // Attack rhythm telegraph: the core and orbiting sparks tighten as the next move approaches.
    if (!boss.defeated) {
      const interval = Math.max(.25, boss.def.attackInterval * (boss.phase === 2 ? .65 : 1));
      const urgency = Math.max(0, Math.min(1, 1 - boss.attackTimer / interval));
      if (urgency > .58) {
        const charge = (urgency - .58) / .42;
        g.save();
        g.globalAlpha = .18 + charge * .48;
        g.strokeStyle = boss.def.eyeColor;
        g.lineWidth = 2 + charge * 2;
        g.shadowColor = detail; g.shadowBlur = 10 + charge * 14;
        const radius = Math.min(hw, hh) * (.28 + charge * .12);
        g.beginPath(); g.arc(0, -hh * .08, radius, anim * 2, anim * 2 + Math.PI * (1.1 + charge * .8)); g.stroke();
        for (let spark = 0; spark < 4; spark++) {
          const a = anim * 2.4 + spark * Math.PI / 2;
          const sx = Math.cos(a) * (hw * (.48 + charge * .1));
          const sy = -hh * .08 + Math.sin(a) * (hh * (.48 + charge * .1));
          g.fillStyle = '#fff'; g.beginPath(); g.arc(sx, sy, 1.5 + charge * 2, 0, Math.PI * 2); g.fill();
        }
        g.restore();
      }
    }

    // Defeat finish: the body breaks into luminous fragments instead of simply fading.
    if (boss.defeated) {
      const progress = 1 - Math.max(0, boss.defeatTimer) / DEFEAT_ANIMATION_DURATION;
      g.save();
      g.globalAlpha = Math.min(1, progress * 1.8);
      g.strokeStyle = detail; g.lineWidth = 2; g.shadowColor = detail; g.shadowBlur = 14;
      for (let shard = 0; shard < 9; shard++) {
        const angle = shard * Math.PI * 2 / 9 + anim * .7;
        const travel = progress * (18 + shard % 3 * 9);
        const sx = Math.cos(angle) * (hw * .35 + travel);
        const sy = Math.sin(angle) * (hh * .35 + travel) - progress * 14;
        g.save(); g.translate(sx, sy); g.rotate(angle + progress * 2);
        g.beginPath(); g.moveTo(0, -4 - progress * 3); g.lineTo(3 + progress * 2, 0); g.lineTo(0, 5 + progress * 3); g.lineTo(-3 - progress * 2, 0); g.closePath(); g.stroke();
        g.restore();
      }
      g.restore();
    }

    renderBonusBoss(g, boss); // echo guardian rule overlay (shield, markers, pods, runes...)

    // Health bar (top of screen, centered)
    const bw = 320, bh = 18;
    const bx = (g.canvas?.width ?? 800) / 2 - bw / 2;
    const by = 24;
    g.globalAlpha = 1;
    const hudX = bx + (camera?.x ?? 0), hudY = by + (camera?.y ?? 0);
    const healthRatio = Math.max(0, Math.min(1, boss.health / boss.maxHealth));
    g.save();
    g.shadowColor = boss.def.accent; g.shadowBlur = 12;
    g.fillStyle = 'rgba(2,12,25,0.9)';
    g.beginPath(); g.roundRect(hudX - 7, hudY - 5, bw + 14, bh + 30, 8); g.fill();
    g.shadowBlur = 0;
    g.strokeStyle = boss.def.accent; g.lineWidth = 1.5;
    g.beginPath(); g.roundRect(hudX - 7, hudY - 5, bw + 14, bh + 30, 8); g.stroke();
    g.fillStyle = '#172638'; g.beginPath(); g.roundRect(hudX, hudY, bw, bh, 4); g.fill();
    const healthGradient = g.createLinearGradient(hudX, hudY, hudX, hudY + bh);
    healthGradient.addColorStop(0, boss.def.eyeColor);
    healthGradient.addColorStop(.38, boss.def.accent);
    healthGradient.addColorStop(1, boss.def.color);
    g.fillStyle = healthGradient;
    if (healthRatio > 0) {
      g.beginPath(); g.roundRect(hudX, hudY, bw * healthRatio, bh, 4); g.fill();
    }
    // Fine divisions communicate the boss's remaining health at a glance.
    g.strokeStyle = 'rgba(4,15,28,0.45)'; g.lineWidth = 1;
    for (let tick = 1; tick < 10; tick++) {
      const tx = hudX + bw * tick / 10;
      g.beginPath(); g.moveTo(tx, hudY + 2); g.lineTo(tx, hudY + bh - 2); g.stroke();
    }
    g.fillStyle = '#f5fbff'; g.font = 'bold 12px sans-serif'; g.textAlign = 'center';
    g.shadowColor = '#000'; g.shadowBlur = 4;
    g.fillText(boss.def.name, hudX + bw / 2, hudY + bh + 16);
    if (boss.phase === 2 && !boss.defeated) {
      g.fillStyle = boss.def.accent; g.font = 'bold 9px sans-serif';
      g.fillText('ENRAGED', hudX + bw - 30, hudY - 8);
    }
    g.restore();
  }
}

// ---------------------------------------------------------------------------
// Lifecycle
// ---------------------------------------------------------------------------

/** Remove all enemies, projectiles, particles, and bosses (e.g. on level restart). */
function clearEnemies() {
  state.enemies = [];
  state.projectiles = [];
  state.particles = [];
  state.bosses.clear();
  state.activeBossId = null;
}

/**
 * Capture the active encounter as plain JSON data for portable saves.
 * Static boss definitions are referenced by world number and reattached on restore.
 */
function serializeEncounter() {
  const fields = {
    enemy: ['id','type','x','y','vx','vy','pressureStunMs','pressureVx','pressureVy','dead','hitFlash','touchCooldown','t','difficultyKey','palette','w','h','hp','speed','dir','patrolMin','patrolMax','hoverAmp','hoverFreq','fireCooldown','fireTimer','range','dashTimer','dashing','dashDuration','lungeCooldown','lungeTimer','lungeState','lungeVx','lungeVy','lungeRange','lungeTargetX','lungeTargetY','burstCooldown','burstTimer','burstRange','blinkCooldown','blinkTimer','blinkState','blinkRange','shardTimer','zigzagTimer','biteCooldown','biteState','biteTimer','biteVx','biteVy','chargeCooldown','chargeState','chargeTimer','chargeVx','chargeVy','chargeRange','chargeTargetX','chargeTargetY','spineCooldown','spineTimer','spineRange','lureCooldown','lureTimer','lureRange','chaseCooldown','chaseState','chaseTimer','chaseVx','chaseVy','chaseRange','chaseTargetX','chaseTargetY'],
    projectile: ['id','x','y','vx','vy','owner','ownerId','damage','radius','gravity','color','ttl'],
    particle: ['x','y','vx','vy','life','maxLife','size','color'],
    boss: ['id','world','arena','x','y','vx','vy','dir','w','h','health','maxHealth','attackTimer','dashState','teleportCooldown','minionsSpawned','phase','defeated','defeatTimer','hitFlash','difficultyKey','defeatEventSent','attackCount','bonus']
  };
  const pick = (value, keys) => Object.fromEntries(keys.filter(key => value[key] !== undefined).map(key => [key, value[key]]));
  return {
    schemaVersion: 3,
    enemies: state.enemies.map(value => pick(value, fields.enemy)),
    projectiles: state.projectiles.map(value => pick(value, fields.projectile)),
    particles: state.particles.map(value => pick(value, fields.particle)),
    bosses: [...state.bosses.values()].map(value => pick(value, fields.boss)),
    activeBossId: state.activeBossId
  };
}

/** Restore a previously validated encounter snapshot after the target level is spawned. */
function validateEncounterSnapshot(snapshot) {
  if (!snapshot || snapshot.schemaVersion !== 3 || !Array.isArray(snapshot.enemies) ||
      !Array.isArray(snapshot.projectiles) || !Array.isArray(snapshot.particles) ||
      !Array.isArray(snapshot.bosses)) throw new TypeError('Invalid encounter snapshot');
  if (snapshot.enemies.length > 250 || snapshot.projectiles.length > 500 ||
      snapshot.particles.length > 1000 || snapshot.bosses.length > 1) {
    throw new RangeError('Encounter snapshot exceeds entity limits');
  }
  const finite = value => typeof value === 'number' && Number.isFinite(value);
  const ids = [];
  for (const enemy of snapshot.enemies) {
    if (!enemy || !Number.isSafeInteger(enemy.id) || enemy.id < 0 ||
        !['walker','flyer','shooter','razorfin','electricRay','undertowEel','bubbleMine','frostWisp','angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'].includes(enemy.type) ||
        !['x','y','vx','vy','w','h','hp','speed','dir'].every(key => finite(enemy[key])) ||
        typeof enemy.dead !== 'boolean' ||
        (enemy.pressureStunMs !== undefined && (!finite(enemy.pressureStunMs) || enemy.pressureStunMs < 0 || enemy.pressureStunMs > 2)) ||
        (enemy.pressureVx !== undefined && (!finite(enemy.pressureVx) || Math.abs(enemy.pressureVx) > 420)) ||
        (enemy.pressureVy !== undefined && (!finite(enemy.pressureVy) || Math.abs(enemy.pressureVy) > 360)) ||
        !['easy','hard'].includes(enemy.difficultyKey) ||
        typeof enemy.palette !== 'string' ||
        !['patrolMin','patrolMax'].every(key => finite(enemy[key])) ||
        (['flyer','razorfin','electricRay','undertowEel','bubbleMine','frostWisp','angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'].includes(enemy.type) && !['hoverAmp','hoverFreq'].every(key => finite(enemy[key]))) ||
        (['shooter','electricRay'].includes(enemy.type) && !['fireCooldown','fireTimer','range'].every(key => finite(enemy[key]))) ||
        (enemy.type === 'razorfin' && !finite(enemy.dashTimer)) ||
        (enemy.type === 'undertowEel' && (!['lungeCooldown','lungeTimer','lungeVx','lungeVy','lungeRange'].every(key => finite(enemy[key])) || !['cruise','windup','lunge'].includes(enemy.lungeState))) ||
        (enemy.type === 'bubbleMine' && !['burstCooldown','burstRange'].every(key => finite(enemy[key]))) ||
        (enemy.type === 'frostWisp' && (!['blinkCooldown','blinkRange'].every(key => finite(enemy[key])) || !['drift','vanish'].includes(enemy.blinkState))) ||
        (enemy.type === 'clownfish' && !finite(enemy.zigzagTimer)) ||
        (enemy.type === 'piranha' && (!['biteCooldown','biteTimer','biteVx','biteVy'].every(key => finite(enemy[key])) || !['patrol','bite'].includes(enemy.biteState))) ||
        (enemy.type === 'swordfish' && (!['chargeCooldown','chargeTimer','chargeVx','chargeVy','chargeRange'].every(key => finite(enemy[key])) || !['cruise','windup','charge'].includes(enemy.chargeState))) ||
        (enemy.type === 'lionfish' && !['spineCooldown','spineTimer','spineRange'].every(key => finite(enemy[key]))) ||
        (enemy.type === 'lanternfish' && !['lureCooldown','lureTimer','lureRange'].every(key => finite(enemy[key]))) ||
        (enemy.type === 'barracuda' && (!['chaseCooldown','chaseTimer','chaseVx','chaseVy','chaseRange'].every(key => finite(enemy[key])) || !['patrol','windup','dash'].includes(enemy.chaseState)))) {
      throw new TypeError('Encounter contains an invalid enemy');
    }
    ids.push(enemy.id);
  }
  for (const projectile of snapshot.projectiles) {
    if (!projectile || !Number.isSafeInteger(projectile.id) || projectile.id < 0 ||
        !['x','y','vx','vy','radius','ttl','damage','gravity'].every(key => finite(projectile[key])) ||
        !['player','enemy'].includes(projectile.owner) || typeof projectile.color !== 'string') {
      throw new TypeError('Encounter contains an invalid projectile');
    }
    if (projectile.ownerId !== undefined &&
        (projectile.owner !== 'enemy' ||
          !(Number.isSafeInteger(projectile.ownerId) && projectile.ownerId >= 0) &&
          !(typeof projectile.ownerId === 'string' && projectile.ownerId.length > 0 && projectile.ownerId.length <= 128))) {
      throw new TypeError('Encounter contains an invalid projectile owner identity');
    }
    ids.push(projectile.id);
  }
  if (new Set(ids).size !== ids.length) throw new TypeError('Encounter entity IDs must be unique');
  for (const particle of snapshot.particles) {
    if (!particle || !['x','y','vx','vy','life','maxLife','size'].every(key => finite(particle[key])) ||
        typeof particle.color !== 'string') throw new TypeError('Encounter contains an invalid particle');
  }
  for (const boss of snapshot.bosses) {
    if (!boss || typeof boss.id !== 'string' || !BOSS_DEFS[boss.id] || BOSS_DEFS[boss.id].world !== boss.world || !boss.arena ||
        !['x','y','w','h'].every(key => finite(boss.arena[key])) ||
        !['x','y','vx','vy','health','maxHealth','attackTimer','defeatTimer','dir','w','h','teleportCooldown','minionsSpawned','hitFlash'].every(key => finite(boss[key])) ||
        !['easy','hard'].includes(boss.difficultyKey) || ![1,2].includes(boss.phase) ||
        typeof boss.defeated !== 'boolean' ||
        (boss.defeatEventSent !== undefined && typeof boss.defeatEventSent !== 'boolean') ||
        (boss.dashState !== null && boss.dashState !== undefined &&
          (!['telegraph','dashing'].includes(boss.dashState.phase) || !finite(boss.dashState.timer)))) {
      throw new TypeError('Encounter contains an invalid boss');
    }
    if (boss.bonus != null && !validateBonusState(boss, boss.bonus)) {
      throw new TypeError('Encounter contains an invalid boss state');
    }
  }
  const bossIds = new Set(snapshot.bosses.map(boss => boss.id));
  for (const projectile of snapshot.projectiles) {
    if (projectile.ownerId === undefined) continue; // Legacy schema-3 snapshots remain readable.
    // Enemy shots may outlive their source actor; the numeric ID still identifies
    // the enemy runtime. Guardian IDs remain strings and must match this encounter.
    if (typeof projectile.ownerId === 'string' && !bossIds.has(projectile.ownerId)) {
      throw new TypeError('Encounter projectile owner identity does not match an active guardian');
    }
  }
  if (snapshot.activeBossId !== null && snapshot.activeBossId !== undefined &&
      (typeof snapshot.activeBossId !== 'string' || !snapshot.bosses.some(boss => boss.id === snapshot.activeBossId))) {
    throw new TypeError('Encounter active boss reference is invalid');
  }
  return true;
}

function restoreEncounter(snapshot) {
  validateEncounterSnapshot(snapshot);
  state.enemies = JSON.parse(JSON.stringify(snapshot.enemies));
  state.projectiles = JSON.parse(JSON.stringify(snapshot.projectiles));
  state.particles = JSON.parse(JSON.stringify(snapshot.particles));
  state.bosses = new Map(snapshot.bosses.map(snapshotBoss => [
    snapshotBoss.id,
    {
      ...JSON.parse(JSON.stringify(snapshotBoss)), def: BOSS_DEFS[snapshotBoss.id],
      // Saves made before the echo rules existed get a fresh rule state instead of an unknown pattern.
      ...(BOSS_DEFS[snapshotBoss.id].bonusRule && !snapshotBoss.bonus ? { bonus: createBonusState(BOSS_DEFS[snapshotBoss.id].bonusRule, snapshotBoss.arena) } : {})
    }
  ]));
  state.activeBossId = snapshot.activeBossId ?? null;
  const ids = [...state.enemies, ...state.projectiles].map(entity => entity.id).filter(Number.isInteger);
  state.nextId = Math.max(state.nextId, 1, ...ids.map(id => id + 1));
  return true;
}

/** Current authored-combat window for a boss; recovery is the only safe station state. */
function getBossCombatState(target = state.activeBossId) {
  return describeBossCombatState(resolveBoss(target));
}

/** Read-only enemy list used by world collision resolution. */
function getEnemiesForCollision() { return state.enemies; }


    bus.on('player.call', event => {
      if (event?.call === 'pulse') applyCallPulse(event);
    });

    Object.assign(this, { configure, spawnEnemies, updateEnemies, applyPressureBurst, applyCallPulse, damageEnemy, spawnBoss, damageBoss, updateBoss, isBossDefeated, getBoss, getBossCombatState, renderEnemies, clearEnemies, serializeEncounter, validateEncounterSnapshot, restoreEncounter, getEnemiesForCollision });
  }
}
