import test from 'node:test';
import assert from 'node:assert/strict';
import { SaveManager, SAVE_VERSION } from '../../src/save/index.js';

function makeHarness() {
  const profile = { name: 'Nori', colour: '#12ABEF', cheatUnlocked: false };
  const player = { x: 120, y: 240, vx: 2, vy: -4, grounded: false, facing: 'left' };
  const state = {
    progression: { totalLevels: 5, currentLevel: 2, difficulty: 'hard', unlockedLevels: [1,2], completedLevels: { '1': { easy: true, hard: true } }, records: { easy: { '1': { completions: 1, bestScore: 800, bestTime: 40 } }, hard: { '1': { completions: 1, bestScore: 1200, bestTime: 35 } } }, goldLevels: [1], unlockedBosses: ['reef-king'], defeatedBosses: ['reef-king'], orcalordUnlocked: false },
    lives: { lives: 4, deathCount: 2, levelStart: { x: 80, y: 300 } }, score: { score: 12500, nextThreshold: 20000, awardedThresholds: [10000], threshold: 10000 }, powerUps: { active: 'golden-krill', protectionHits: 1 }, checkpoints: { id: 'cp-2', x: 300, y: 190, level: 2 }
  };
  const manager = key => ({ serialize: () => structuredClone(state[key]), deserialize: value => { state[key] = structuredClone(value); } });
  const progression = manager('progression');
  const lives = manager('lives');
  const score = manager('score');
  const powerUps = manager('powerUps');
  const checkpoints = manager('checkpoints');
  const settings = { soundRadarEnabled: true, sonarCaptionsEnabled: true };
  const save = new SaveManager({ profile, player, progression, lives, score, powerUps, checkpoints, settings, totalLevels: 5 });
  return { save, state, profile, player, settings };
}

test('createSave captures complete portable state and validates', () => {
  const h = makeHarness(); const data = h.save.createSave();
  assert.equal(data.version, SAVE_VERSION); assert.equal(data.player.name, 'Nori');
  assert.equal(data.difficulty, 'hard'); assert.equal(data.score, 12500);
  assert.equal(data.activePowerUp, 'golden-krill'); assert.equal(data.checkpoint.id, 'cp-2'); assert.deepEqual(data.levelStart, { x: 80, y: 300 });
  assert.equal(data.nextBonusLifeThreshold, 20000); assert.deepEqual(data.settings, { soundRadarEnabled: true, sonarCaptionsEnabled: true }); assert.deepEqual(h.save.validateSave(data), { valid: true, errors: [] });
});

test('round-trip JSON load restores managers, profile, player and gameplay state', async () => {
  const source = makeHarness(); const data = source.save.createSave(); const json = JSON.stringify(data);
  const target = makeHarness(); target.profile.name = 'Changed'; target.player.x = 0;
  target.state.lives.lives = 1; target.state.score.score = 0; target.settings.soundRadarEnabled = false; target.settings.sonarCaptionsEnabled = false;
  const result = await target.save.loadSave(json);
  assert.equal(result.loaded, true); assert.equal(target.profile.name, 'Nori');
  assert.equal(target.player.x, 120); assert.equal(target.state.lives.lives, 4);
  assert.equal(target.state.score.score, 12500); assert.equal(target.state.powerUps.active, 'golden-krill'); assert.deepEqual(target.settings, { soundRadarEnabled: true, sonarCaptionsEnabled: true });
});

test('loadSave accepts File-like objects', async () => {
  const h = makeHarness(); const json = JSON.stringify(h.save.createSave());
  assert.equal((await h.save.loadSave({ text: async () => json })).loaded, true);
});

test('malformed JSON is rejected without mutation', async () => {
  const h = makeHarness(); const before = structuredClone(h.state);
  const result = await h.save.loadSave('{ broken');
  assert.equal(result.loaded, false); assert.match(result.errors[0], /Malformed JSON/);
  assert.deepEqual(h.state, before);
});

test('incompatible versions are rejected', async () => {
  const h = makeHarness(); const data = h.save.createSave(); data.version = 999;
  const result = await h.save.loadSave(JSON.stringify(data));
  assert.equal(result.loaded, false); assert.match(result.errors.join(' '), /Unsupported save version/);
});

test('unknown power-up IDs and invalid level IDs are rejected', () => {
  const h = makeHarness(); const a = h.save.createSave(); a.activePowerUp = 'super-orca';
  assert.equal(h.save.validateSave(a).valid, false);
  const b = h.save.createSave(); b.progression.unlockedLevels = [1, 99];
  assert.equal(h.save.validateSave(b).valid, false);
});

test('score milestone and protection state inconsistencies are rejected', () => {
  const h = makeHarness(); const a = h.save.createSave(); a.nextBonusLifeThreshold = 10000;
  assert.equal(h.save.validateSave(a).valid, false);
  const b = h.save.createSave(); b.activePowerUp = 'bubble-shell'; b.powerUpProtectionHits = 0;
  assert.equal(h.save.validateSave(b).valid, false);
  const doubleShot = h.save.createSave(); doubleShot.activePowerUp = 'double-shot'; doubleShot.powerUpProtectionHits = 0;
  assert.equal(h.save.validateSave(doubleShot).valid, true, 'Double Shot remains active after its one-hit shield is consumed');
});

test('completed levels, Gold and boss progression must be consistent', () => {
  const h = makeHarness(); const a = h.save.createSave(); a.progression.goldLevels = [2];
  assert.equal(h.save.validateSave(a).valid, false);
  const b = h.save.createSave(); b.progression.defeatedBosses = ['locked-boss'];
  assert.equal(h.save.validateSave(b).valid, false);
});

test('applySave rejects before mutating live state', () => {
  const h = makeHarness(); const before = structuredClone(h.state); const data = h.save.createSave();
  data.lives = -4; const result = h.save.applySave(data);
  assert.equal(result.applied, false); assert.deepEqual(h.state, before);
});

test('invalid player position in gameplay state rolls back manager changes', () => {
  const h = makeHarness(); const before = structuredClone(h.state); const data = h.save.createSave();
  data.lives = 8; data.gameplayState.player.x = 'teleport';
  const result = h.save.applySave(data);
  assert.equal(result.applied, false); assert.deepEqual(h.state, before);
});

test('older saves default sonar preferences to enabled', () => {
  const h = makeHarness(); const data = h.save.createSave(); delete data.settings;
  h.settings.soundRadarEnabled = false; h.settings.sonarCaptionsEnabled = false;
  const result = h.save.applySave(data); assert.equal(result.applied, true);
  assert.deepEqual(h.settings, { soundRadarEnabled: true, sonarCaptionsEnabled: true });
});
test('settings must contain both boolean sonar preferences', () => {
  const h = makeHarness(); const data = h.save.createSave(); data.settings.sonarCaptionsEnabled = 'yes';
  assert.equal(h.save.validateSave(data).valid, false);
});
test('rollback restores sonar preferences after a failed apply', () => {
  const h = makeHarness(); const data = h.save.createSave(); data.settings.soundRadarEnabled = false;
  h.save.setGameplayState = () => { throw new Error('restore failed'); };
  const result = h.save.applySave(data); assert.equal(result.applied, false);
  assert.deepEqual(h.settings, { soundRadarEnabled: true, sonarCaptionsEnabled: true });
});
test('getSaveVersion returns current schema version', () => {
  assert.equal(makeHarness().save.getSaveVersion(), 3);
});

test('downloadSave keeps the object URL alive until after the browser handles the click', () => {
  const h = makeHarness(); const originalDocument = globalThis.document;
  const originalCreate = URL.createObjectURL, originalRevoke = URL.revokeObjectURL;
  const originalSetTimeout = globalThis.setTimeout;
  let clicked = false, revoked = false, scheduled = null;
  const link = { style: {}, click(){ clicked = true; }, remove(){}, set href(value){ this._href=value; }, get href(){return this._href;} };
  globalThis.document = { body: { appendChild(){} }, createElement(){ return link; } };
  URL.createObjectURL = () => 'blob:test-save';
  URL.revokeObjectURL = value => { assert.equal(value, 'blob:test-save'); revoked = true; };
  globalThis.setTimeout = (fn, delay) => { scheduled = { fn, delay }; return 1; };
  try {
    const result = h.save.downloadSave();
    assert.equal(result.downloaded, true);
    assert.equal(clicked, true);
    assert.equal(revoked, false, 'object URL must not be revoked in the click task');
    assert.equal(scheduled.delay, 1000);
    scheduled.fn();
    assert.equal(revoked, true);
  } finally {
    globalThis.document = originalDocument;
    URL.createObjectURL = originalCreate; URL.revokeObjectURL = originalRevoke;
    globalThis.setTimeout = originalSetTimeout;
  }
});

test('Expedition Journal discoveries persist through portable save/load and validate known IDs', async () => {
  const src = makeHarness(); src.profile.journalSpecies = ['reef-crab', 'clownfish'];
  const save = src.save.createSave(); assert.deepEqual(save.player.journalSpecies, ['reef-crab', 'clownfish']);
  const dest = makeHarness(); assert.equal((await dest.save.loadSave(JSON.stringify(save))).loaded, true);
  assert.deepEqual(dest.profile.journalSpecies, ['reef-crab', 'clownfish']);
  const invalid = dest.save.createSave(); invalid.player.journalSpecies = ['unknown-creature'];
  assert.equal(dest.save.validateSave(invalid).valid, false);
  const duplicate = dest.save.createSave(); duplicate.player.journalSpecies = ['reef-crab', 'reef-crab'];
  assert.equal(dest.save.validateSave(duplicate).valid, false);
});

test('legacy Coral Coast species IDs remain valid after catalogue expansion', () => {
  const h = makeHarness(); h.profile.journalSpecies = ['reef-fish'];
  const save = h.save.createSave();
  assert.deepEqual(save.player.journalSpecies, ['reef-fish']);
  assert.equal(h.save.validateSave(save).valid, true);
});

test('older saves without journal data default to an empty Expedition Journal', () => {
  const h = makeHarness(); const data = h.save.createSave(); delete data.player.journalSpecies;
  h.profile.journalSpecies = ['reef-fish']; assert.equal(h.save.applySave(data).applied, true);
  assert.deepEqual(h.profile.journalSpecies, []);
});

test('badge collection persists through portable save/load and validates',async()=>{const src=makeHarness();src.profile.badges=[2,3,5];const save=src.save.createSave();assert.deepEqual(save.player.badges,[2,3,5]);const dest=makeHarness();const result=await dest.save.loadSave(JSON.stringify(save));assert.equal(result.loaded,true);assert.deepEqual(dest.profile.badges,[2,3,5]);const invalid=dest.save.createSave();invalid.player.badges=[1,1];assert.equal(dest.save.validateSave(invalid).valid,false);});


test('restorePlayer ignores unlisted properties and cannot replace the player prototype', () => {
  const h = makeHarness();
  const originalPrototype = Object.getPrototypeOf(h.player);
  const data = h.save.createSave();
  data.gameplayState.player.sizeScale = 50;
  data.gameplayState.player.invulnerabilityMs = 999999;
  data.gameplayState.player.__proto__ = { injected: true };
  // JSON round-tripping creates an own "__proto__" data property, as an imported save does.
  const imported = JSON.parse(JSON.stringify(data));
  const result = h.save.applySave(imported);
  assert.equal(result.applied, true);
  assert.equal(h.player.sizeScale, undefined);
  assert.equal(h.player.invulnerabilityMs, undefined);
  assert.equal(h.player.injected, undefined);
  assert.equal(Object.getPrototypeOf(h.player), originalPrototype);
  assert.equal(Object.hasOwn(h.player, '__proto__'), false);
  assert.equal(h.player.x, 120);
});


test('version 1 saves migrate to the current version and never restore paused state', async () => {
  const h = makeHarness();
  const legacy = h.save.createSave();
  legacy.version = 1;
  legacy.gameplayState.paused = true;
  const result = await h.save.loadSave(JSON.stringify(legacy));
  assert.equal(result.loaded, true);
  assert.equal(result.version, 3);
});


test('save v2 migrates world-number boss keys to semantic IDs', () => {
  const { save } = makeHarness();
  const migrated = save.migrateSave({
    version: 2,
    progression: { unlockedBosses: ['boss-w1', 'boss-w4'], defeatedBosses: ['boss-w1'] },
    gameplayState: { world: { encounter: {
      schemaVersion: 2, enemies: [], projectiles: [], particles: [],
      bosses: [{ id: 'boss-w1', world: 1 }], activeBossId: 'boss-w1'
    } } }
  });
  assert.equal(migrated.version, 3);
  assert.deepEqual(migrated.progression.unlockedBosses, ['coral-warden', 'kelp-guardian']);
  assert.deepEqual(migrated.progression.defeatedBosses, ['coral-warden']);
  const encounter = migrated.gameplayState.world.encounter;
  assert.equal(encounter.schemaVersion, 3);
  assert.equal(encounter.activeBossId, 'coral-warden');
  assert.equal(encounter.bosses[0].id, 'coral-warden');
  assert.equal('activeBossWorld' in encounter, false);
});

test('save rejects campaign sizes that do not match the configured game', () => {
  const h = makeHarness();
  const oversized = h.save.createSave();
  oversized.progression.totalLevels = 1000;
  oversized.progression.currentLevel = 99;
  oversized.progression.unlockedLevels = [1, 99];
  assert.equal(h.save.validateSave(oversized).valid, false);
  assert.match(h.save.validateSave(oversized).errors.join(' '), /totalLevels must match this campaign/);

  const wrongBonusCount = h.save.createSave();
  wrongBonusCount.progression.bonusStages = 99;
  assert.equal(h.save.validateSave(wrongBonusCount).valid, false);
  assert.match(h.save.validateSave(wrongBonusCount).errors.join(' '), /bonusStages must match this campaign/);
});

test('legacy saves without an explicit bonus-stage count remain compatible', () => {
  const h = makeHarness();
  const legacy = h.save.createSave();
  delete legacy.progression.bonusStages;
  assert.equal(h.save.validateSave(legacy).valid, true);
});

test('older smaller campaign saves expand to the current campaign without unlocking new levels', () => {
  const h = makeHarness();
  const older = h.save.createSave();
  older.version = 2;
  older.progression.totalLevels = 3;
  older.progression.unlockedLevels = [1, 2, 3];
  delete older.progression.bonusStages;
  const migrated = h.save.migrateSave(older);
  assert.equal(migrated.progression.totalLevels, 5);
  assert.equal(migrated.progression.bonusStages, 7);
  assert.deepEqual(migrated.progression.unlockedLevels, [1, 2, 3]);
  assert.equal(h.save.validateSave(migrated).valid, true);
});


test('gameplay saves preserve and validate the active local player count', () => {
  const h = makeHarness();
  const data = h.save.createSave({ gameplayState: { playerCount: 2 } });
  assert.equal(data.gameplayState.playerCount, 2);
  assert.equal(h.save.validateSave(data).valid, true);

  data.gameplayState.playerCount = 3;
  assert.equal(h.save.validateSave(data).valid, false);
});
