import test from 'node:test';
import assert from 'node:assert/strict';
import { EventBus } from '../../src/event-bus.js';
import { EncounterSystem, BOSS_DEFS } from '../../src/enemies/index.js';

const BONUS_IDS = ['coral-warden-ascendant', 'ruin-colossus-echo', 'abyss-emperor-void', 'kelp-guardian-thorn', 'ice-leviathan-whiteout', 'hadal-sovereign-pressure', 'frost-jotunn-ragnarok'];
const ARENA = { x: 0, y: 480, w: 1500, h: 210 };
const player = (x = 300, y = 300) => ({ x, y, w: 60, h: 40, vy: 0, getBounds() { return this; }, isInvulnerable: () => false, onDamaged: () => true });
const world = (extra = {}) => ({ player: player(), platforms: [{ x: 0, y: 480, w: 1500, h: 80 }], playerProjectiles: [], bounds: { w: 4800, h: 840 }, gravity: 0, ...extra });
const recordingCanvas = () => new Proxy({ canvas: { width: 960, height: 540 } }, {
  get: (t, k) => k in t ? t[k] : (...a) => (/Gradient$/.test(String(k)) ? { addColorStop() {} } : undefined),
  set: (t, k, v) => (t[k] = v, true)
});
function setup() { const bus = new EventBus(); const enc = new EncounterSystem(bus, { rng: () => 0.5 }); return { bus, enc }; }

test('shots are shielded or boosted according to each echo rule', () => {
  const { bus, enc } = setup();
  const shielded = [];
  bus.on('boss.shielded', e => shielded.push(e));
  const boss = enc.spawnBoss({ bossId: 'coral-warden-ascendant', difficulty: 'easy', arena: ARENA });
  const shot = () => ({ x: boss.x + boss.w / 2, y: boss.y + boss.h / 2, radius: 5, damage: 2, consumed: false });
  const before = boss.health;
  enc.updateBoss(0.016, world({ playerProjectiles: [shot()] }));
  assert.equal(boss.health, before, 'flood seals the shell');
  assert.equal(shielded.length, 1);
  boss.bonus.mode = 'ebb'; boss.bonus.timer = 5;
  enc.updateBoss(0.016, world({ playerProjectiles: [shot()] }));
  assert.equal(boss.health, before - 3, 'ebb takes 1.5x damage');
});

test('the Whiteout ward reflects shots and the flank takes extra damage', () => {
  const { bus, enc } = setup();
  const events = [];
  bus.on('boss.shielded', e => events.push(e));
  const boss = enc.spawnBoss({ bossId: 'ice-leviathan-whiteout', difficulty: 'easy', arena: ARENA });
  boss.bonus.angle = boss.bonus.target = 0; boss.bonus.step = 99;
  const c = { x: boss.x + boss.w / 2, y: boss.y + boss.h / 2 };
  const before = boss.health, projectilesBefore = enc.serializeEncounter().projectiles.length;
  enc.updateBoss(0.016, world({ playerProjectiles: [{ x: c.x + 30, y: c.y, vx: -400, vy: 0, radius: 5, damage: 2, consumed: false }] }));
  assert.equal(boss.health, before);
  assert.equal(events.at(-1).reflected, true);
  assert.ok(enc.serializeEncounter().projectiles.length > projectilesBefore, 'the reflected shot is now hostile');
  enc.updateBoss(0.016, world({ playerProjectiles: [{ x: c.x - 30, y: c.y, vx: 400, vy: 0, radius: 5, damage: 2, consumed: false }] }));
  assert.equal(boss.health, before - 2.5);
});

test('echo guardians save, validate and restore their rule state', () => {
  for (const id of BONUS_IDS) {
    const { enc } = setup();
    enc.spawnBoss({ bossId: id, difficulty: 'easy', arena: ARENA });
    for (let i = 0; i < 120; i++) enc.updateBoss(1 / 30, world());
    const snapshot = JSON.parse(JSON.stringify(enc.serializeEncounter()));
    assert.ok(snapshot.bosses[0].bonus, `${id} saved its rule state`);
    assert.equal(enc.validateEncounterSnapshot(snapshot), true);
    const other = setup().enc;
    assert.equal(other.restoreEncounter(snapshot), true);
    assert.deepEqual(other.getBoss().bonus, snapshot.bosses[0].bonus);
    other.updateBoss(1 / 30, world());
  }
});

test('an old save without rule state restores into a working echo fight', () => {
  const { enc } = setup();
  enc.spawnBoss({ bossId: 'abyss-emperor-void', difficulty: 'easy', arena: ARENA });
  const snapshot = JSON.parse(JSON.stringify(enc.serializeEncounter()));
  delete snapshot.bosses[0].bonus;
  const other = setup().enc;
  other.restoreEncounter(snapshot);
  assert.ok(other.getBoss().bonus, 'a fresh rule state was created');
  assert.doesNotThrow(() => other.updateBoss(0.1, world()));
});

test('corrupt rule state is rejected by snapshot validation', () => {
  const { enc } = setup();
  enc.spawnBoss({ bossId: 'ruin-colossus-echo', difficulty: 'easy', arena: ARENA });
  const snapshot = JSON.parse(JSON.stringify(enc.serializeEncounter()));
  snapshot.bosses[0].bonus.mode = 'not-a-mode';
  assert.throws(() => enc.validateEncounterSnapshot(snapshot), /invalid boss state/);
});

test('every echo guardian plays and draws for twenty seconds in both phases', () => {
  for (const id of BONUS_IDS) for (const phase of [1, 2]) {
    const { enc } = setup();
    const boss = enc.spawnBoss({ bossId: id, difficulty: 'easy', arena: ARENA });
    boss.phase = phase;
    const g = recordingCanvas();
    for (let t = 0; t < 20; t += 1 / 30) {
      assert.doesNotThrow(() => enc.updateBoss(1 / 30, world({ player: player(300 + 300 * Math.sin(t), 260 + 80 * Math.sin(t * 1.7)), bossVulnerable: Math.floor(t) % 3 === 0 })), `${id} phase ${phase} t=${t.toFixed(1)}`);
      if (Math.round(t * 30) % 15 === 0) assert.doesNotThrow(() => enc.renderEnemies(g), `${id} render`);
    }
    assert.ok(Number.isFinite(boss.x) && Number.isFinite(boss.y), id);
  }
});

test('campaign bosses keep their original behaviour and have no rule state', () => {
  for (const id of ['coral-warden', 'ruin-colossus', 'abyss-emperor', 'kelp-guardian', 'ice-leviathan', 'hadal-sovereign', 'frost-jotunn', 'primordial-convergence']) {
    const { enc } = setup();
    const boss = enc.spawnBoss({ bossId: id, difficulty: 'easy', arena: ARENA });
    assert.ok(!boss.bonus, id);
    enc.updateBoss(5, world());
    assert.ok(enc.serializeEncounter().projectiles.length > 0, `${id} still fires its pattern`);
  }
  for (const id of BONUS_IDS) assert.ok(BOSS_DEFS[id].bonusRule, id);
});

test('rune sequences terminate and never repeat a rune back to back for any fixed rng', () => {
  for (const rng of [0, 0.3, 0.5, 0.99, 1]) {
    const enc = new EncounterSystem(new EventBus(), { rng: () => rng });
    const boss = enc.spawnBoss({ bossId: 'frost-jotunn-ragnarok', difficulty: 'easy', arena: ARENA });
    boss.phase = 2;
    enc.updateBoss(1 / 30, world({}));
    const seq = boss.bonus.seq;
    assert.equal(seq.length, 4, `rng ${rng}`);
    seq.forEach((rune, i) => { assert.ok([0, 1, 2].includes(rune)); if (i) assert.notEqual(rune, seq[i - 1], `rng ${rng}`); });
  }
});
