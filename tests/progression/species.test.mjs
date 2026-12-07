import test from 'node:test';
import assert from 'node:assert/strict';
import { SPECIES_CATALOG, sanitizeSpeciesIds, resolveSpeciesScan } from '../../src/progression/species.js';

test('species catalog contains stable, unique Coral Coast source mappings', () => {
  assert.equal(SPECIES_CATALOG.length, 3);
  assert.equal(new Set(SPECIES_CATALOG.map(item => item.id)).size, SPECIES_CATALOG.length);
  assert.deepEqual(SPECIES_CATALOG.map(item => item.sourceType), ['walker', 'flyer', 'clownfish']);
  for (const item of SPECIES_CATALOG) assert.ok(item.name && item.realm === 'Coral Coast' && item.fact && item.source.startsWith('https://'));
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

test('species IDs are sanitized to unique catalog entries', () => {
  assert.deepEqual(sanitizeSpeciesIds(['reef-crab', 'unknown', 'reef-crab', 7, 'clownfish']), ['reef-crab', 'clownfish']);
});
