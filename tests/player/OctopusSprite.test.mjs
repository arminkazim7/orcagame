import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { OCTOPUS_SPRITE_LAYOUT, drawOctopusSprite } from '../../src/player/OctopusSprite.js';

const { columns, rows, frameWidth, frameHeight, states } = OCTOPUS_SPRITE_LAYOUT;

test('every octopus palette sheet matches the sprite layout', () => {
  for (const palette of ['classic', 'midnight', 'teal', 'rose', 'gold']) {
    const svg = readFileSync(new URL(`../../src/assets/characters/octopus/sheet-${palette}.svg`, import.meta.url), 'utf8');
    assert.match(svg, new RegExp(`width="${columns * frameWidth}" height="${rows * frameHeight}"`), `${palette} sheet size`);
    assert.equal((svg.match(/<svg x="/g) ?? []).length, columns * rows, `${palette} has one cell per frame`);
  }
  assert.deepEqual(Object.keys(states), ['idle', 'swim', 'jump', 'fall', 'attack', 'hurt']);
  assert.equal(Object.keys(states).length, rows);
});

test('the sprite reports "not drawn" outside a browser so the caller can fall back', () => {
  const ctx = new Proxy({}, { get: () => () => { throw new Error('must not draw'); } });
  assert.equal(drawOctopusSprite(ctx, 0, 0, 66, 43, { state: 'swim', frame: 1 }), false);
});
