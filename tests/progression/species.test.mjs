import test from 'node:test';
import assert from 'node:assert/strict';
import { SPECIES_CATALOG, sanitizeSpeciesIds, resolveSpeciesScan } from '../../src/progression/species.js';

test('species catalogue covers all 15 enemy types and seven campaign guardians', () => {
  const enemies = SPECIES_CATALOG.filter(item => item.kind === 'enemy');
  const guardians = SPECIES_CATALOG.filter(item => item.kind === 'guardian');
  assert.equal(enemies.length, 15);
  assert.equal(guardians.length, 7);
  assert.equal(SPECIES_CATALOG.length, 22);
  assert.equal(new Set(SPECIES_CATALOG.map(item => item.id)).size, SPECIES_CATALOG.length);
  assert.equal(new Set(enemies.map(item => item.sourceType)).size, 15);
  assert.equal(new Set(guardians.map(item => item.sourceBossId)).size, 7);
  for (const item of enemies) assert.ok(item.name && item.realm && item.fact && item.source?.startsWith('https://'));
  for (const item of guardians) assert.ok(item.name && item.realm && item.fact && item.sourceBossId);
});

test('sonar scan selects the nearest living unlogged catalog creature in range', () => {
  const enemies = [
    { type: 'walker', x: 90, y: 90, w: 20, h: 20 },
    { type: 'flyer', x: 20, y: 20, w: 20, h: 20 },
    { type: 'clownfish', x: 10, y: 10, w: 20, h: 20, dead: true },
    { type: 'unknown', x: 0, y: 0, w: 20, h: 20 }
  ];
  const result = resolveSpeciesScan(enemies, { x: 0, y: 0 }, 200);
  assert.equal(result.species.id, 'reef-fish'); assert.equal(result.x, 30);
  assert.equal(resolveSpeciesScan(enemies, { x: 0, y: 0 }, 200, ['reef-fish']).species.id, 'reef-crab');
  assert.equal(resolveSpeciesScan(enemies, { x: 0, y: 0 }, 200, ['reef-fish', 'reef-crab']), null);
});

test('sonar scan rejects out-of-range, invalid and already logged targets', () => {
  assert.equal(resolveSpeciesScan([{ type: 'walker', x: 200, y: 0, w: 10, h: 10 }], { x: 0, y: 0 }, 100), null);
  assert.equal(resolveSpeciesScan([{ type: 'walker', x: 0, y: 0, w: 10, h: 10 }], { x: 0, y: 0 }, 100, ['reef-crab']), null);
  assert.equal(resolveSpeciesScan([], { x: 0, y: 0 }, 100), null);
  assert.equal(resolveSpeciesScan([{ type: 'walker', x: 0, y: 0 }], { x: NaN, y: 0 }, 100), null);
});

test('species scan can discover a live guardian as well as regular enemies', () => {
  const guardian = { id: 'coral-warden', x: 200, y: 0, w: 80, h: 90, health: 20, defeated: false };
  const result = resolveSpeciesScan([], { x: 0, y: 0 }, 400, [], [guardian]);
  assert.equal(result.species.id, 'coral-warden');
  assert.equal(resolveSpeciesScan([], { x: 0, y: 0 }, 400, ['coral-warden'], [guardian]), null);
  assert.equal(resolveSpeciesScan([], { x: 0, y: 0 }, 400, [], [{ ...guardian, health: 0 }]), null);
  assert.equal(resolveSpeciesScan([], { x: 0, y: 0 }, 400, [], [{ ...guardian, defeated: true }]), null);
});

test('every regular enemy source type resolves to one distinct Journal entry', () => {
  const enemyTypes = ['walker','flyer','shooter','razorfin','electricRay','undertowEel','bubbleMine','frostWisp','angelfish','clownfish','piranha','swordfish','lionfish','lanternfish','barracuda'];
  for (const type of enemyTypes) {
    const result = resolveSpeciesScan([{ type, x: 0, y: 0, w: 10, h: 10 }], { x: 0, y: 0 }, 100);
    assert.ok(result, `missing scan mapping for ${type}`);
    assert.equal(result.species.sourceType, type);
  }
});

test('species IDs are sanitized to unique catalog entries', () => {
  assert.deepEqual(sanitizeSpeciesIds(['reef-crab', 'unknown', 'reef-crab', 7, 'clownfish']), ['reef-crab', 'clownfish']);
});


test('realm completion progress unlocks each pod marking only after every realm entry is logged', async () => {
  const { getJournalRealmProgress, SPECIES_CATALOG } = await import('../../src/progression/species.js');
  const empty = getJournalRealmProgress([]);
  assert.equal(empty.length, 7);
  assert.ok(empty.every(realm => realm.found === 0 && realm.percent === 0 && !realm.complete));
  const coralIds = SPECIES_CATALOG.filter(entry => entry.realm === 'Coral Coast').map(entry => entry.id);
  const partial = getJournalRealmProgress(coralIds.slice(0, -1));
  assert.equal(partial[0].complete, false);
  assert.equal(partial[0].found, coralIds.length - 1);
  const complete = getJournalRealmProgress([...coralIds, 'unknown-id', coralIds[0]]);
  assert.equal(complete[0].complete, true);
  assert.equal(complete[0].percent, 100);
  assert.equal(complete[0].name, 'Coral Bloom');
  assert.ok(complete.slice(1).every(realm => !realm.complete));
});


test('all real-creature Journal entries have a named source and stable enemy mapping', () => {
  const creatures = SPECIES_CATALOG.filter(entry => entry.kind === 'enemy');
  assert.equal(creatures.length, 15);
  assert.ok(creatures.every(entry => typeof entry.source === 'string' && entry.source.startsWith('https://')));
  assert.ok(creatures.every(entry => typeof entry.sourceType === 'string' && entry.sourceType.length > 0));
  assert.equal(SPECIES_CATALOG.find(entry => entry.id === 'reef-snapper').name, 'Gray snapper');
});
