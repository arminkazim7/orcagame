import test from 'node:test';
import assert from 'node:assert/strict';
import { createGameRuntime } from '../../src/main.js';
import { getJournalRealmProgress } from '../../src/progression/species.js';

test('sonar pulse logs a nearby creature to the live Journal and preserves it through save/load', async () => {
  const runtime = createGameRuntime({ audioEnabled: false });
  try {
    runtime.startLevel(1);
    const enemies = runtime.world.encounters.getEnemiesForCollision();
    assert.ok(enemies.length > 0, 'level start spawns scan targets');
    for (const enemy of enemies) enemy.dead = true;
    const target = enemies[0];
    target.type = 'walker';
    target.dead = false;
    target.x = runtime.player.x + 4;
    target.y = runtime.player.y + 4;

    const notices = [];
    runtime.events.on('journal.speciesLogged', event => notices.push(event));
    runtime.events.emit('player.sonarPulse', {
      originX: runtime.player.x + runtime.player.width / 2,
      originY: runtime.player.y + runtime.player.height / 2,
      range: 680,
      playerIndex: 0
    });

    assert.deepEqual(runtime.profile.journalSpecies, ['reef-crab']);
    assert.equal(notices.length, 1);
    assert.equal(notices[0].species.id, 'reef-crab');
    assert.equal(getJournalRealmProgress(runtime.profile.journalSpecies)[0].found, 1);

    // A second pulse must not duplicate an entry or announce it again.
    runtime.events.emit('player.sonarPulse', {
      originX: runtime.player.x + runtime.player.width / 2,
      originY: runtime.player.y + runtime.player.height / 2,
      range: 680,
      playerIndex: 0
    });
    assert.deepEqual(runtime.profile.journalSpecies, ['reef-crab']);
    assert.equal(notices.length, 1);

    const save = runtime.saves.createSave();
    assert.deepEqual(save.player.journalSpecies, ['reef-crab']);
    runtime.profile.journalSpecies = [];
    const loaded = await runtime.saves.loadSave(JSON.stringify(save));
    assert.equal(loaded.loaded, true);
    assert.deepEqual(runtime.profile.journalSpecies, ['reef-crab']);
  } finally {
    runtime.dispose();
  }
});

test('sonar pulse logs an active campaign guardian into the Journal', () => {
  const runtime = createGameRuntime({ audioEnabled: false });
  try {
    runtime.startLevel(3);
    for (const enemy of runtime.world.encounters.getEnemiesForCollision()) enemy.dead = true;
    runtime.world.bossEncounterStarted = true;
    const boss = runtime.world.encounters.spawnBoss({
      bossId: 'coral-warden',
      arena: runtime.world.level.boss.arena
    });
    boss.x = runtime.player.x + 8;
    boss.y = runtime.player.y + 8;

    runtime.events.emit('player.sonarPulse', {
      originX: runtime.player.x + runtime.player.width / 2,
      originY: runtime.player.y + runtime.player.height / 2,
      range: 680,
      playerIndex: 0
    });

    assert.deepEqual(runtime.profile.journalSpecies, ['coral-warden']);
  } finally {
    runtime.dispose();
  }
});
