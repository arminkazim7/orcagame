// One entry per playable character. To add a character:
//   1. drop assets/characters/<id>/sheet-classic.svg (and optionally sheet-<palette>.svg),
//   2. add its row layout here,
//   3. add it to GAME_CONFIG.playableCharacters.
// Until the sheet exists/loads, Orca draws its procedural fallback, so nothing breaks.
import { registerCharacterSprites } from './CharacterSprites.js';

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

registerCharacterSprites('raccoon', {
  layout: { ...GRID, rows: 6 },
  states: { idle: 0, swim: 1, jump: 2, fall: 3, attack: 4, hurt: 5 },
  fps: { default: 7, attack: 10 }
});

// Fox uses the same upload-ready 4x6 sheet format. Its artwork is intentionally
// not bundled yet; the player renderer shows an explicit placeholder until you add it.
registerCharacterSprites('fox', {
  layout: { ...GRID, rows: 6 },
  states: { idle: 0, swim: 1, jump: 2, fall: 3, attack: 4, hurt: 5 },
  fps: { default: 7, attack: 10 }
});
