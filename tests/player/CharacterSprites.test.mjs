import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { CHARACTER_TYPES } from '../../src/game-config.js';
import { DEFAULT_CHARACTER_TYPES } from '../../src/save/SaveManager.js';
import '../../src/player/characterManifests.js';
import {
  registerCharacterSprites, hasCharacterSprites, getCharacterSprites, resolveSpriteState, drawCharacterSprite
} from '../../src/player/CharacterSprites.js';

const PALETTES = ['classic', 'midnight', 'teal', 'rose', 'gold'];
const noDraw = new Proxy({}, { get: () => () => { throw new Error('must not draw'); } });

test('every playable character has a sprite manifest and the save allow-list matches', () => {
  assert.deepEqual([...DEFAULT_CHARACTER_TYPES], [...CHARACTER_TYPES]);
  for (const id of CHARACTER_TYPES) assert.ok(hasCharacterSprites(id), `${id} is registered`);
});

test('grid characters ship a correctly sized sheet for every palette', () => {
  for (const id of CHARACTER_TYPES) {
    const manifest = getCharacterSprites(id);
    if (manifest.draw) continue; // custom drawers (raccoon) have their own art pipeline
    if (id === 'fox') {
      const template = new URL('../../src/assets/templates/fox-sprite-sheet-template.svg', import.meta.url);
      assert.ok(existsSync(template), 'fox upload template exists');
      const svg = readFileSync(template, 'utf8');
      assert.match(svg, /width="1536" height="1536"/, 'fox template uses the standard 4x6 sheet dimensions');
      continue; // fox artwork is intentionally supplied by the user later
    }
    const { columns, rows, frameWidth, frameHeight } = manifest.layout;
    for (const palette of PALETTES) {
      const file = new URL(`../../src/assets/characters/${id}/sheet-${palette}.svg`, import.meta.url);
      assert.ok(existsSync(file), `${id}/${palette} sheet exists`);
      const svg = readFileSync(file, 'utf8');
      assert.match(svg, new RegExp(`width="${columns * frameWidth}" height="${rows * frameHeight}"`), `${id}/${palette} size`);
    }
  }
});

test('missing rows fall back so a sheet may supply only some states', () => {
  const octopus = getCharacterSprites('octopus');
  assert.equal(resolveSpriteState(octopus, 'swimUp'), 'jump');
  assert.equal(resolveSpriteState(octopus, 'swimDown'), 'fall');
  assert.equal(resolveSpriteState(octopus, 'victory'), 'attack');
  assert.equal(resolveSpriteState({ states: { idle: 0 } }, 'attack'), 'idle');
  assert.equal(resolveSpriteState({ states: { idle: 0 } }, 'nonsense'), 'idle');
});

test('a new character is just a manifest: it validates and reports "not drawn" until its sheet loads', () => {
  registerCharacterSprites('test-newt', { layout: { columns: 4, rows: 2, frameWidth: 384, frameHeight: 256 }, states: { idle: 0, swim: 1 } });
  assert.ok(hasCharacterSprites('test-newt'));
  assert.equal(drawCharacterSprite(noDraw, 'test-newt', 0, 0, 66, 43, { state: 'swim' }), false);
  assert.equal(drawCharacterSprite(noDraw, 'unregistered', 0, 0, 66, 43, {}), false, 'unknown characters fall back');
  assert.throws(() => registerCharacterSprites('bad', { layout: { columns: 0, rows: 1, frameWidth: 1, frameHeight: 1 }, states: { idle: 0 } }), TypeError);
  assert.throws(() => registerCharacterSprites('bad', { layout: { columns: 4, rows: 1, frameWidth: 1, frameHeight: 1 }, states: { idle: 0, swim: 3 } }), RangeError);
  assert.throws(() => registerCharacterSprites('bad', { layout: { columns: 4, rows: 1, frameWidth: 1, frameHeight: 1 }, states: { swim: 0 } }), TypeError);
});

test('a custom drawer decides success, and its false triggers the caller fallback', () => {
  registerCharacterSprites('test-custom', { draw: (_ctx, x) => x > 0 });
  assert.equal(drawCharacterSprite(noDraw, 'test-custom', 5, 0, 10, 10, {}), true);
  assert.equal(drawCharacterSprite(noDraw, 'test-custom', 0, 0, 10, 10, {}), false);
});
