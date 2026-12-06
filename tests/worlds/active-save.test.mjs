import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { createEnemy } from '../../src/enemies/entities.js';
import { solvePuzzles, settlePuzzles } from '../helpers.js';

test('grown kelp gates wait for clear space, then retract without trapping a player', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(10);
    game.world.fallRecoveryMs = 1000;
    const field = game.world.puzzles.kelpFields.find(item => item.id === 'fan-root-gate');
    const gate = field.gate;
    field.growth = 1;
    game.player.x = gate.x + 2;
    game.player.y = gate.y + 12;
    game.player.vx = 0; game.player.vy = 0;
    game.world.update(0, game.state, game.events, game.input);
    assert.equal(game.world.level.platforms.some(platform => platform.kelpGateId === field.id), false,
      'a gate must not become solid while either player overlaps it');

    game.player.x = 900; game.player.y = 250;
    game.world.update(0, game.state, game.events, game.input);
    assert.equal(game.world.level.platforms.some(platform => platform.kelpGateId === field.id), true,
      'a fully grown gate becomes solid once the space is clear');

    game.player.x = gate.x + 2;
    game.player.y = gate.y + 12;
    game.world.puzzles.states.set('kelp-fan', 1);
    game.world.update(0.1, game.state, game.events, game.input);
    assert.equal(game.world.level.platforms.some(platform => platform.kelpGateId === field.id), false,
      'retracting kelp removes its collision gate before it can trap an overlapping player');
  } finally {
    game.dispose();
  }
});

test('portable save restores active level, player position, collectibles and boss encounter', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    const level = game.startLevel(3);
    solvePuzzles(game);
    game.player.x = level.boss.arena.x;
    game.world.update(1 / 60, game.state, game.events, {});
    settlePuzzles(game);
    game.world.collectibleState.add(level.collectibles[0].id);
    game.player.x = 1777;
    game.player.y = 245;
    game.player.vx = 31;
    game.world.encounters.damageBoss('coral-warden', 7);
    const savedBossHealth = game.world.encounters.getBoss('coral-warden').health;
    const save = game.saves.createSave();
    const replayed = [];
    const offLevel = game.events.on('level.started', event => replayed.push(['level.started', event]));
    const offBoss = game.events.on('boss.started', event => replayed.push(['boss.started', event]));

    game.startLevel(1);
    replayed.length = 0;
    game.player.x = 100;
    const result = await game.saves.loadSave(JSON.stringify(save));

    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(game.world.level.number, 3);
    assert.equal(game.player.x, 1777);
    assert.equal(game.player.y, 245);
    assert.equal(game.player.vx, 31);
    assert.equal(game.world.collectibleState.has(game.world.level.collectibles[0].id), true);
    assert.equal(game.world.encounters.getBoss('coral-warden').health, savedBossHealth);
    assert.deepEqual(replayed, [], 'restoration must not replay level or boss start events');
    offLevel(); offBoss();
  } finally {
    game.dispose();
   
  }
});

test('invalid active world snapshots are rejected before changing live state', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(2);
    const save = game.saves.createSave();
    save.gameplayState.world.level = 999;
    const before = game.world.level.number;
    const result = game.saves.applySave(save);
    assert.equal(result.applied, false);
    assert.equal(game.world.level.number, before);
  } finally {
    game.dispose();
   
  }
});

test('portable save discards paused state and clamps restored camera', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(1);
    game.state.gameplay.paused = true;
    const save = game.saves.createSave();
    save.gameplayState.world.cameraX = 999999;
    const result = await game.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(game.state.gameplay.paused, false, 'restored games always resume unpaused');
    assert.ok(game.world.cameraX >= 0);
    assert.ok(game.world.cameraX <= Math.max(0, game.world.level.width - 960));
  } finally {
    game.dispose();
   
  }
});

test('portable save restores the selected character and its animation profile', async () => {
  const game=createGameRuntime({audioEnabled:false});
  try {
    game.player.customize({name:'Tentacle',characterType:'octopus'});
    const save=game.saves.createSave();
    assert.equal(save.player.characterType,'octopus');
    assert.equal(save.gameplayState.player.characterType,'octopus');
    game.player.customize({characterType:'raccoon'});
    const result=await game.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded,true,result.errors?.join('; '));
    assert.equal(game.player.characterType,'octopus');
    assert.equal(game.player.animation.characterType,'octopus');
  } finally { game.dispose(); }
});


test('Hard-mode damage amount removes the matching number of lives', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.difficulty = 'hard';
    game.startLevel(1);
    game.lives.lives = 4;
    game.events.emit('player.damaged', { amount: 2, source: 'contact' });
    assert.equal(game.lives.getLives(), 2);
  } finally { game.dispose(); }
});

test('damage equal to remaining lives triggers one recovery', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.difficulty = 'hard';
    game.startLevel(1);
    game.lives.lives = 2;
    const beforeDeaths = game.lives.deathCount;
    game.events.emit('player.damaged', { amount: 2, source: 'enemy-projectile' });
    assert.equal(game.lives.getLives(), game.lives.startingLives);
    assert.equal(game.lives.deathCount, beforeDeaths + 1);
  } finally { game.dispose(); }
});


test('boss spawns and starts its theme only when the player enters the arena', () => {
  const game = createGameRuntime({ audioEnabled: false });
  const started = [];
  const off = game.events.on('boss.started', event => started.push(event));
  try {
    game.progression.unlockAllLevels();
    const level = game.startLevel(3);
    solvePuzzles(game);
    assert.equal(game.world.encounters.getBoss('coral-warden'), null);
    assert.equal(started.length, 0);
    game.player.x = level.boss.arena.x - game.player.width - 1;
    game.world.update(1 / 60, game.state, game.events, {});
    assert.equal(game.world.encounters.getBoss('coral-warden'), null);
    assert.equal(started.length, 0);
    game.player.x = level.boss.arena.x;
    game.world.update(1 / 60, game.state, game.events, {});
    assert.ok(game.world.encounters.getBoss('coral-warden'));
    assert.equal(started.length, 1);
  } finally { off?.(); game.dispose(); }
});

test('boss-level save before arena entry restores without starting the encounter', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(3);
    const save = game.saves.createSave();
    const result = await game.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(game.world.encounters.getBoss('coral-warden'), null);
  } finally { game.dispose(); }
});


test('loading an active level does not require it to be unlocked in the destination runtime', async () => {
  const source = createGameRuntime({ audioEnabled: false });
  const target = createGameRuntime({ audioEnabled: false });
  try {
    source.progression.unlockAllLevels();
    source.startLevel(3);
    const save = source.saves.createSave();
    assert.deepEqual(target.progression.unlockedLevels, [1]);
    const result = await target.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(target.world.level.number, 3);
  } finally { source.dispose(); target.dispose(); }
});


test('deep encounter validation rejects invalid entities before mutating runtime state', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(1);
    const save = game.saves.createSave();
    save.gameplayState.world.encounter.enemies.push({ type: 'walker', x: NaN });
    const beforeLevel = game.world.level.number;
    const beforeLives = game.lives.getLives();
    const result = game.saves.applySave(save);
    assert.equal(result.applied, false);
    assert.equal(game.world.level.number, beforeLevel);
    assert.equal(game.lives.getLives(), beforeLives);
  } finally { game.dispose(); }
});


test('encounter save DTOs are versioned and legacy version 1 snapshots migrate', async () => {
  const source = createGameRuntime({ audioEnabled: false });
  const target = createGameRuntime({ audioEnabled: false });
  try {
    source.startLevel(1);
    const save = source.saves.createSave();
    const encounter = save.gameplayState.world.encounter;
    assert.equal(encounter.schemaVersion, 3);
    assert.ok(encounter.enemies.length > 0);
    assert.equal(Object.hasOwn(encounter.enemies[0], 'internalScratch'), false);

    save.version = 1;
    delete encounter.schemaVersion;
    encounter.enemies[0].internalScratch = 'legacy-only';
    const result = await target.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(target.world.encounters.getEnemiesForCollision()[0].internalScratch, undefined);
    assert.equal(result.version, 3);
  } finally { source.dispose(); target.dispose(); }
});


test('restarting after an enlarged power-up resets the manager and keeps the orca above the floor', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(1);
    game.powerUps.collectPowerUp('golden-krill');
    assert.ok(game.player.height > 43);
    game.startLevel(1);
    assert.equal(game.powerUps.getActivePowerUp(), null);
    assert.equal(game.player.height, 43);
    assert.ok(game.player.y + game.player.height <= game.config.physics.groundY);
    for (let i = 0; i < 5; i++) game.world.update(1 / 60, game.state, game.events, {});
    assert.ok(game.player.y + game.player.height <= game.config.physics.groundY);
  } finally { game.dispose(); }
});

test('loading releases held controls while preserving the saved player motion', async () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(1);
    game.player.x = 900;
    game.player.y = 220;
    game.player.vx = 37;
    game.player.vy = -12;
    const save = game.saves.createSave();
    game.input.setControl('left', true);
    game.input.setControl('jump', true);
    const result = await game.saves.loadSave(JSON.stringify(save));
    assert.equal(result.loaded, true, result.errors?.join('; '));
    assert.equal(game.input.isDown('left'), false);
    assert.equal(game.input.isDown('jump'), false);
    assert.equal(game.player.x, 900);
    assert.equal(game.player.vx, 37);
    assert.equal(game.player.vy, -12);
  } finally { game.dispose(); }
});


test('save validation rejects bonus and finale worlds without their progression unlocks', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(3);
    const bonus = game.saves.createSave();
    bonus.gameplayState.world.bonusIndex = 1;
    assert.equal(game.saves.validateSave(bonus).valid, false,
      'an echo-stage snapshot requires the bonus campaign unlock');

    const finale = game.saves.createSave();
    finale.gameplayState.world.level = 21;
    finale.gameplayState.world.finalStage = true;
    finale.progression.bonusCampaignUnlocked = true;
    finale.progression.completedBonusLevels = [1, 2, 3, 4, 5, 6];
    assert.equal(game.saves.validateSave(finale).valid, false,
      'the finale requires all seven echo completions');

    const ambiguous = game.saves.createSave();
    ambiguous.gameplayState.world.bonusIndex = 1;
    ambiguous.gameplayState.world.finalStage = true;
    ambiguous.progression.bonusCampaignUnlocked = true;
    ambiguous.progression.completedBonusLevels = [1, 2, 3, 4, 5, 6, 7];
    assert.equal(game.saves.validateSave(ambiguous).valid, false,
      'a world snapshot cannot be both an echo stage and the finale');
  } finally { game.dispose(); }
});



test('world snapshot validation rejects contradictory bonus and finale stage markers', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(21);
    const ambiguous = game.world.serializeState();
    ambiguous.finalStage = true;
    ambiguous.bonusIndex = 1;
    assert.throws(() => game.world.validateSnapshot(ambiguous), /Invalid saved world state/);
    const falseFinale = game.world.serializeState();
    falseFinale.finalStage = false;
    assert.throws(() => game.world.validateSnapshot(falseFinale), /Invalid saved world state/);
  } finally { game.dispose(); }
});


test('malformed primitive world snapshots return validation errors instead of throwing', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.startLevel(1);
    const save = game.saves.createSave();
    save.gameplayState.world = 'not-a-world';
    const result = game.saves.validateSave(save);
    assert.equal(result.valid, false);
    assert.ok(result.errors.length > 0);
  } finally { game.dispose(); }
});


test('malformed finale completion lists are rejected without throwing', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.progression.unlockAllLevels();
    game.startLevel(21);
    // This test targets malformed progression metadata, not random encounter composition.
    game.world.encounters.clearEnemies();
    const save = game.saves.createSave();
    save.gameplayState.world.finalStage = true;
    save.progression.bonusCampaignUnlocked = true;
    save.progression.completedBonusLevels = 7;
    const result = game.saves.validateSave(save);
    assert.equal(result.valid, false);
    assert.ok(result.errors.length > 0);
  } finally { game.dispose(); }
});


test('portable save/load preserves all seven fish-specific AI state fields', async () => {
  const source = createGameRuntime({ audioEnabled: false });
  const target = createGameRuntime({ audioEnabled: false });
  const types = ['angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'];
  try {
    source.startLevel(1);
    source.world.encounters.clearEnemies();
    const level = source.world.level;
    let id = 1000;
    const fish = types.map(type => createEnemy(type, 200 + id, 280, {
      level: 1, difficulty: 'easy', platform: level.platforms[0], rng: () => 0.5, idFactory: () => id++
    }));
    const byType = Object.fromEntries(fish.map(e => [e.type, e]));
    byType.clownfish.zigzagTimer = 0.17;
    byType.piranha.biteState = 'bite'; byType.piranha.biteTimer = 0.22; byType.piranha.biteVx = 71; byType.piranha.biteVy = -12;
    byType.swordfish.chargeState = 'windup'; byType.swordfish.chargeTimer = 0.31; byType.swordfish.chargeTargetX = 701; byType.swordfish.chargeTargetY = 333;
    byType.lionfish.spineTimer = 0.19;
    byType.lanternfish.lureTimer = 0.23;
    byType.barracuda.chaseState = 'windup'; byType.barracuda.chaseTimer = 0.29; byType.barracuda.chaseTargetX = 690; byType.barracuda.chaseTargetY = 310;
    const encounter = source.world.encounters.serializeEncounter();
    encounter.enemies = fish;
    source.world.encounters.restoreEncounter(encounter);
    const save = source.saves.createSave();
    const savedEnemies = save.gameplayState.world.encounter.enemies;
    assert.equal(savedEnemies.length, 7);
    for (const type of types) assert.ok(savedEnemies.some(e => e.type === type), type);
    const loaded = await target.saves.loadSave(JSON.stringify(save));
    assert.equal(loaded.loaded, true, loaded.errors?.join('; '));
    const restored = Object.fromEntries(target.world.encounters.getEnemiesForCollision().map(e => [e.type, e]));
    assert.equal(restored.clownfish.zigzagTimer, 0.17);
    assert.deepEqual([restored.piranha.biteState,restored.piranha.biteTimer,restored.piranha.biteVx,restored.piranha.biteVy],['bite',0.22,71,-12]);
    assert.deepEqual([restored.swordfish.chargeState,restored.swordfish.chargeTimer,restored.swordfish.chargeTargetX,restored.swordfish.chargeTargetY],['windup',0.31,701,333]);
    assert.equal(restored.lionfish.spineTimer,0.19);
    assert.equal(restored.lanternfish.lureTimer,0.23);
    assert.deepEqual([restored.barracuda.chaseState,restored.barracuda.chaseTimer,restored.barracuda.chaseTargetX,restored.barracuda.chaseTargetY],['windup',0.29,690,310]);
  } finally { source.dispose(); target.dispose(); }
});

test('world snapshot validation requires bonus and finale stage IDs to match their canonical level', () => {
  const game = createGameRuntime({ audioEnabled: false });
  try {
    game.profile.badges = Array.from({ length: 21 }, (_, index) => index + 1);
    game.startBonusLevel(1);
    const wrongBonusLevel = game.world.serializeState();
    wrongBonusLevel.level = 21;
    assert.throws(() => game.world.validateSnapshot(wrongBonusLevel), /Invalid saved world state/);

    game.progression.unlockBonusCampaign();
    for (let index = 1; index <= 7; index++) game.progression.completeBonusLevel(index);
    game.progression.unlockAllLevels();
    game.startFinalLevel();
    const wrongFinaleLevel = game.world.serializeState();
    wrongFinaleLevel.level = 18;
    assert.throws(() => game.world.validateSnapshot(wrongFinaleLevel), /Invalid saved world state/);
  } finally { game.dispose(); }
});
