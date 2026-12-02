// One entry per playable character. To add a character:
//   1. drop assets/characters/<id>/sheet-classic.svg (and optionally sheet-<palette>.svg),
//   2. add its row layout here,
//   3. add it to GAME_CONFIG.playableCharacters.
// Until the sheet exists/loads, Orca draws its procedural fallback, so nothing breaks.
import { registerCharacterSprites } from './CharacterSprites.js';
import { drawRaccoonSprite } from './RaccoonSprite.js';

const GRID = { columns: 4, frameWidth: 384, frameHeight: 256 };

registerCharacterSprites('orca', {
  layout: { ...GRID, rows: 7 },
  states: { idle: 0, swim: 1, swimUp: 2, swimDown: 3, attack: 4, hurt: 5, victory: 6 },
  fps: 8
});

registerCharacterSprites('octopus', {
  layout: { ...GRID, rows: 6 },
  states: { idle: 0, swim: 1, jump: 2, fall: 3, attack: 4, hurt: 5 },
  fps: { default: 7, attack: 12 }
});

// The raccoon's art is an irregular pixel-art sheet (not a uniform grid), so it keeps a custom drawer.
registerCharacterSprites('raccoon', {
  draw: (ctx, x, y, w, h, o) => drawRaccoonSprite(ctx, x, y, w, h, o.pose, o.facing, o.time, o.shielded, o.palette)
});
