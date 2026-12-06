import test from 'node:test';
import assert from 'node:assert/strict';
import { BOSS_DEFS, createBoss, runBossPattern } from '../../src/enemies/bosses.js';
import { BONUS_RULES, resolveBonusHit, renderBonusBoss, validateBonusState } from '../../src/enemies/bonusBosses.js';

const BONUS_IDS = ['coral-warden-ascendant', 'ruin-colossus-echo', 'abyss-emperor-void', 'kelp-guardian-thorn', 'ice-leviathan-whiteout', 'hadal-sovereign-pressure', 'frost-jotunn-ragnarok'];
const ARENA = { x: 0, y: 480, w: 1500, h: 210 };

function seeded(seed = 7) { let s = seed; return () => (s = (s * 1664525 + 1013904223) % 4294967296) / 4294967296; }
function rig(id, { difficulty = 'easy', player = { x: 700, y: 300, w: 60, h: 40 }, window = false } = {}) {
  const boss = createBoss(id, difficulty, ARENA);
  const shots = [];
  const api = {
    arena: ARENA, rng: seeded(), playerBounds: player, playerProjectiles: [], windowOpen: window,
    fireProjectile: (x, y, vx, vy, opts) => shots.push({ x, y, vx, vy, ...opts }),
    spawnMinion() {}
  };
  // Mirrors the movement half of EncounterSystem.updateBoss so dash-driven rules see realistic state.
  const step = dt => {
    if (boss.dashState?.phase === 'dashing') {
      boss.dashState.timer -= dt; boss.x = Math.max(8, Math.min(boss.x + boss.vx * dt, ARENA.w - boss.w - 8));
      if (boss.dashState.timer <= 0) { boss.vx = 0; boss.dashState = null; }
    } else if (boss.dashState?.phase === 'telegraph') boss.dashState.timer -= dt;
    runBossPattern(boss, dt, api);
  };
  const run = (seconds, dt = 1 / 30) => { for (let t = 0; t < seconds; t += dt) step(dt); };
  const shoot = (x, y, extra = {}) => ({ x, y, vx: 400, vy: 0, radius: 5, damage: 2, consumed: false, ...extra });
  return { boss, api, shots, step, run, shoot };
}

test('the seven echo guardians each own a different rule, and none replays its campaign pattern', () => {
  const rules = BONUS_IDS.map(id => BOSS_DEFS[id].bonusRule);
  assert.equal(new Set(rules).size, 7);
  assert.deepEqual([...rules].sort(), [...BONUS_RULES].sort());
  for (const id of BONUS_IDS) {
    const boss = createBoss(id, 'easy', ARENA);
    assert.ok(boss.bonus, `${id} carries rule state`);
    assert.equal(validateBonusState(boss, JSON.parse(JSON.stringify(boss.bonus))), true, `${id} state survives a JSON round trip`);
    const hard = createBoss(id, 'hard', ARENA);
    assert.equal(hard.maxHealth, boss.maxHealth * 2, 'hard health stays exactly double');
  }
});

test('the save guard rejects malformed or oversized rule state', () => {
  const boss = createBoss('ruin-colossus-echo', 'easy', ARENA);
  assert.equal(validateBonusState(boss, { mode: 'nonsense' }), false);
  assert.equal(validateBonusState(boss, { mode: 'guard', history: new Array(200).fill({ x: 1, y: 1 }) }), false);
  assert.equal(validateBonusState(boss, { mode: 'guard', timer: Infinity }), false);
  assert.equal(validateBonusState(boss, [1, 2]), false);
});

test('Crown of Tides: flood seals the shell and sends walls with one gap; ebb opens it', () => {
  const r = rig('coral-warden-ascendant');
  assert.equal(r.boss.bonus.mode, 'flood');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 0, 'sealed during flood');
  r.run(1.3);
  const wall = r.shots.filter(s => s.vx === 260 || s.vx === -260);
  assert.ok(wall.length >= 6 && wall.length <= 10, 'a tidal wall was launched');
  const ys = wall.map(s => s.y).sort((a, b) => a - b);
  const gaps = ys.slice(1).map((y, i) => y - ys[i]).filter(d => d > 34);
  assert.equal(gaps.length, 1, 'exactly one gap in the wall');
  assert.ok(gaps[0] >= 100, 'the gap fits the orca');
  r.run(5);
  assert.equal(r.boss.bonus.mode, 'ebb');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 3, 'ebb takes 1.5x damage');
});

test('Crown of Tides phase two adds chorus pearls; popping one extends the ebb', () => {
  const r = rig('coral-warden-ascendant');
  r.boss.phase = 2; r.run(5.6);
  const s = r.boss.bonus;
  assert.equal(s.mode, 'ebb'); assert.equal(s.targets.length, 2);
  const before = s.timer, pearl = s.targets[0];
  r.api.playerProjectiles = [r.shoot(pearl.x, pearl.y)];
  r.step(1 / 30);
  assert.ok(s.timer > before + 1.2, 'ebb extended');
  assert.equal(s.targets.length, 1);
});

test('Echo Titan aims at where you were, and is only vulnerable while ringing', () => {
  const r = rig('ruin-colossus-echo');
  // Walk the player along a line so old positions differ clearly from the present.
  for (let i = 0; i < 60; i++) { r.api.playerBounds = { x: 100 + i * 10, y: 300, w: 60, h: 40 }; r.step(0.1); if (r.boss.bonus.markers.length) break; }
  const s = r.boss.bonus;
  assert.equal(s.mode, 'recall');
  const now = r.api.playerBounds.x + 30;
  assert.ok(s.markers.every(m => Math.abs(m.x - now) > 60), 'markers sit on past positions, not the present one');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 0, 'guarded while recalling');
  r.run(3);
  assert.equal(s.mode, 'ring');
  assert.ok(r.shots.length >= 3 * 5, 'each marker fired a cross and an aimed echo');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 2, 'vulnerable while ringing');
  assert.equal(s.hold, true, 'it stands still while ringing');
});

test('Void Crown is a hunter: nearly invisible until sonar opens the window, then stunned', () => {
  const r = rig('abyss-emperor-void');
  r.run(1.5);
  assert.ok(r.boss.bonus.alpha < 0.2, 'veiled');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 0);
  r.run(2.5);
  assert.ok(r.shots.length >= 12, 'it fires void rings from the dark');
  const x0 = r.boss.x; r.shots.length = 0;
  r.api.windowOpen = true; r.run(1);
  assert.ok(r.boss.bonus.alpha > 0.9, 'revealed');
  assert.equal(r.shots.length, 0, 'a revealed Crown cannot attack');
  assert.equal(r.boss.x, x0, 'and does not move');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 2);
  r.api.windowOpen = false; r.run(0.1);
  assert.notEqual(r.boss.x, x0, 'it relocates the moment the window closes');
  r.boss.phase = 2; r.run(3);
  assert.ok(r.boss.bonus.decoy, 'phase two adds a void echo decoy');
  r.api.windowOpen = true; r.run(0.1);
  assert.equal(r.boss.bonus.decoy, null, 'sonar exposes the decoy');
});

test('Thorn Sovereign: seedpods shield and heal it until they are severed', () => {
  const r = rig('kelp-guardian-thorn');
  r.run(2);
  const s = r.boss.bonus;
  assert.equal(s.pods.length, 3); assert.equal(s.mode, 'guarded');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 0);
  r.boss.health -= 10; const hurt = r.boss.health;
  r.run(7);
  assert.ok(r.boss.health > hurt, 'unsevered pods bloom and heal the boss');
  r.run(5);
  for (const pod of [...s.pods]) { r.api.playerProjectiles = [r.shoot(pod.x, pod.y, { damage: 2 })]; r.step(1 / 30); }
  assert.equal(s.pods.length, 0); assert.equal(s.mode, 'exposed');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 2);
  r.run(4.6);
  assert.equal(s.pods.length, 3, 'new pods take root after the exposed window');
});

test('Whiteout: shots into the mirror ward are reflected, flank shots land for bonus damage', () => {
  const r = rig('ice-leviathan-whiteout');
  const s = r.boss.bonus, c = { x: r.boss.x + r.boss.w / 2, y: r.boss.y + r.boss.h / 2 };
  s.angle = s.target = 0; // ward faces east
  const front = resolveBonusHit(r.boss, { x: c.x + 40, y: c.y, vx: -400, vy: 0, damage: 2 }, r.api);
  assert.deepEqual([front.damage, front.reflected], [0, true]);
  assert.equal(r.shots.at(-1).owner, 'enemy', 'the shot comes back at the player');
  const flank = resolveBonusHit(r.boss, { x: c.x - 40, y: c.y, vx: 400, vy: 0, damage: 2 }, r.api);
  assert.equal(flank.damage, 2.5);
  r.boss.phase = 2; r.api.playerBounds = { x: c.x - 400, y: c.y - 20, w: 60, h: 40 };
  r.run(1);
  assert.ok(Math.abs(Math.abs(s.angle) - 1.1) < 0.2, 'in phase two the ward turns toward the player at a limited rate (about 1.1 rad/s)');
  r.run(3);
  assert.ok(Math.abs(Math.abs(s.angle) - Math.PI) < 0.3, 'and eventually faces them, so a stationary player is reflected');
});

test('Pressure King: its dash lays mines that detonate as vertical columns, then it is exhausted', () => {
  const r = rig('hadal-sovereign-pressure');
  r.run(2.5);
  assert.equal(r.boss.bonus.mode, 'telegraph');
  r.run(0.8);
  assert.equal(r.boss.bonus.mode, 'dash');
  r.shots.length = 0;
  r.run(3.6);
  assert.ok(['wake', 'spent'].includes(r.boss.bonus.mode));
  const columns = r.shots.filter(s => s.vx === 0 && (s.vy === 260 || s.vy === -260));
  assert.ok(columns.length >= 10, 'pairs of up/down projectiles per mine');
  const xs = [...new Set(columns.map(c => c.x))];
  assert.ok(xs.length >= 5 && xs.every((x, i) => i === 0 || Math.abs(x - xs[i - 1]) >= 90), 'columns leave gaps wider than the orca');
  assert.equal(r.boss.bonus.mode, 'spent');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 2.8);
});

test('Ragnarok Jotunn: shoot the runes in the lit order to expose the heart; a mistake restarts the seal', () => {
  const r = rig('frost-jotunn-ragnarok');
  r.run(0.2);
  const s = r.boss.bonus;
  assert.equal(s.mode, 'show'); assert.equal(s.seq.length, 3);
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 0);
  r.run(3);
  assert.equal(s.mode, 'input');
  const wrong = [0, 1, 2].find(i => i !== s.seq[0]);
  r.api.playerProjectiles = [r.shoot(s.runes[wrong].x, s.runes[wrong].y)];
  r.shots.length = 0; r.step(1 / 30);
  assert.equal(s.mode, 'broken');
  assert.ok(r.shots.some(x => x.owner === 'enemy'), 'a mistake is punished with a ring');
  r.run(1.6);
  assert.equal(s.mode, 'show');
  r.run(3);
  for (const index of s.seq) { r.api.playerProjectiles = [r.shoot(s.runes[index].x, s.runes[index].y)]; r.step(1 / 30); }
  assert.equal(s.mode, 'open');
  assert.equal(resolveBonusHit(r.boss, { damage: 2 }, r.api).damage, 4, 'heart takes double damage');
  r.boss.phase = 2; r.run(5);
  assert.equal(s.seq.length, 4, 'phase two asks for a four-rune sequence');
});

test('every rule stays finite and renders on a recording canvas for a full minute of play', () => {
  for (const id of BONUS_IDS) {
    for (const phase of [1, 2]) {
      const r = rig(id); r.boss.phase = phase;
      const calls = [];
      const g = new Proxy({ canvas: { width: 960, height: 540 } }, { get: (t, k) => k in t ? t[k] : (...a) => { calls.push(k); }, set: (t, k, v) => (t[k] = v, true) });
      for (let t = 0; t < 60; t += 1 / 30) {
        r.api.playerBounds = { x: 300 + 400 * Math.sin(t * 0.7), y: 260 + 90 * Math.sin(t * 1.3), w: 60, h: 40 };
        r.api.windowOpen = Math.floor(t / 4) % 2 === 0 && t % 4 < 1.7;
        r.step(1 / 30);
        if (t % 2 < 1 / 30) renderBonusBoss(g, r.boss);
        for (const v of [r.boss.x, r.boss.y, r.boss.health]) assert.ok(Number.isFinite(v), `${id} phase ${phase} t=${t.toFixed(1)}`);
      }
      assert.ok(r.shots.length > 20, `${id} fires`);
      assert.ok(r.shots.every(s => [s.x, s.y, s.vx, s.vy].every(Number.isFinite)), `${id} shots finite`);
      assert.equal(validateBonusState(r.boss, JSON.parse(JSON.stringify(r.boss.bonus))), true, `${id} phase ${phase} state valid after play`);
      assert.ok(calls.includes('fillText'), `${id} draws its caption`);
    }
  }
});
