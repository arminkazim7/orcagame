import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { BOSS_DEFS, DEFEAT_ANIMATION_DURATION } from '../../src/enemies/bosses.js';
import { BOSS_GRID, BOSS_STATES } from '../../src/enemies/bossManifests.js';
import { chooseBossState, resolveBossState, drawBossSprite } from '../../src/enemies/BossSprites.js';
import { getCharacterSprites } from '../../src/player/CharacterSprites.js';

const SPRITE_BOSSES = ['coral-warden', 'ruin-colossus', 'frost-jotunn', 'abyss-emperor', 'hadal-sovereign', 'kelp-guardian', 'ice-leviathan', 'primordial-convergence', 'coral-warden-ascendant', 'ruin-colossus-echo', 'abyss-emperor-void', 'kelp-guardian-thorn', 'ice-leviathan-whiteout', 'hadal-sovereign-pressure', 'frost-jotunn-ragnarok'];
const makeBoss = (patch = {}) => ({
  id: 'coral-warden', def: BOSS_DEFS['coral-warden'], w: 96, h: 92, dir: -1, phase: 1,
  attackTimer: 1.5, hitFlash: 0, defeated: false, defeatTimer: 0, dashState: null, animationTime: 3, ...patch
});

test('every sprite boss is a real boss and has a boss-template manifest', () => {
  for (const id of SPRITE_BOSSES) {
    assert.ok(BOSS_DEFS[id], `${id} must exist in BOSS_DEFS`);
    const m = getCharacterSprites(id);
    assert.ok(m, `${id} needs a manifest in bossManifests.js`);
    assert.equal(m.layout.frameWidth, m.layout.frameHeight, 'boss frames are square');
    assert.deepEqual({ ...m.states }, { ...BOSS_STATES });
  }
});

test('each boss sheet exists and its size matches the 4 x 6 grid of 512 px frames', () => {
  for (const id of SPRITE_BOSSES) {
    const file = fileURLToPath(new URL(`../../src/assets/bosses/${id}/sheet.svg`, import.meta.url));
    assert.ok(existsSync(file), `missing ${file}`);
    const head = readFileSync(file, 'utf8').slice(0, 600);
    const w = Number(/<svg[^>]*\swidth="(\d+)"/.exec(head)?.[1]), h = Number(/<svg[^>]*\sheight="(\d+)"/.exec(head)?.[1]);
    assert.equal(w, BOSS_GRID.columns * BOSS_GRID.frameWidth);
    assert.equal(h, Object.keys(BOSS_STATES).length * BOSS_GRID.frameHeight);
  }
});

test('state choice follows combat state in priority order', () => {
  assert.equal(chooseBossState(makeBoss()).state, 'move');
  assert.equal(chooseBossState(makeBoss({ attackTimer: 0.2 })).state, 'telegraph');
  assert.equal(chooseBossState(makeBoss({ attackTimer: 2.2 - 0.1 })).state, 'attack', 'just after firing');
  assert.equal(chooseBossState(makeBoss({ dashState: { phase: 'dashing', timer: 1 } })).state, 'attack');
  assert.equal(chooseBossState(makeBoss({ dashState: { phase: 'telegraph', timer: 1 } })).state, 'telegraph');
  assert.equal(chooseBossState(makeBoss({ hitFlash: 0.1, attackTimer: 0.1 })).state, 'hurt');
  const dead = chooseBossState(makeBoss({ defeated: true, hitFlash: 0.1, defeatTimer: DEFEAT_ANIMATION_DURATION }));
  assert.equal(dead.state, 'defeat');
  assert.equal(dead.time, 0, 'defeat animation starts at its first frame');
  assert.ok(chooseBossState(makeBoss({ defeated: true, defeatTimer: 0.2 })).time > 1);
});

test('missing rows fall back instead of breaking', () => {
  const partial = { states: { idle: 0, attack: 1 } };
  assert.equal(resolveBossState(partial, 'telegraph'), 'attack');
  assert.equal(resolveBossState(partial, 'defeat'), 'idle');
  assert.equal(resolveBossState(partial, 'move'), 'idle');
  assert.equal(resolveBossState(getCharacterSprites('coral-warden'), 'defeat'), 'defeat');
});

test('no sprite for a boss, or no Image support, means the caller draws the polygons', () => {
  const g = new Proxy({}, { get: () => { throw new Error('canvas must not be touched'); } });
  assert.equal(drawBossSprite(g, makeBoss({ id: 'ruin-colossus' })), false);
  if (typeof Image === 'undefined') assert.equal(drawBossSprite(g, makeBoss()), false);
});

test('generated boss sheets are exactly what the generator produces', async () => {
  const { DESIGNS, sheetFor } = await import('../../src/assets/bosses/generate-sheets.mjs');
  for (const id of Object.keys(DESIGNS)) {
    const file = fileURLToPath(new URL(`../../src/assets/bosses/${id}/sheet.svg`, import.meta.url));
    assert.equal(readFileSync(file, 'utf8'), sheetFor(id), `${id}/sheet.svg is stale: run node src/assets/bosses/generate-sheets.mjs`);
    assert.ok(getCharacterSprites(id), `${id} is registered`);
  }
});
