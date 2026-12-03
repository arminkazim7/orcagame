# Character sprite assets

The orca palette sheets in `characters/orca/` are transparent 4-column × 7-row SVG sprite sheets (28 frames each, 384 × 256 per frame). Rows are, in order: idle, swim, swim up, swim down, attack, hurt, and victory. The five palette variants are classic, midnight, teal, rose, and gold. The orca, octopus and raccoon sheets have local generators next to their artwork. The fox sheets are original transparent SVG artwork in the same 4 × 6 format, with five palette variants.

All characters share one loader, `src/player/CharacterSprites.js`, driven by the manifests in `src/player/characterManifests.js`. The sheet is presentation-only: physics, collision dimensions, projectiles, power-ups and save data stay independent of sprite frames.

## Adding a character

1. Put a sheet at `src/assets/characters/<id>/sheet-classic.svg`: a uniform grid, one row per animation state, frames 384 × 256. Add `sheet-<palette>.svg` for the other palettes if you want per-palette art; any palette without a sheet uses `classic`.
2. Add a manifest entry (grid size and row numbers) in `characterManifests.js`, and the character to `GAME_CONFIG.playableCharacters` (also `DEFAULT_CHARACTER_TYPES` in `SaveManager.js`; a test checks they match).
3. Missing rows fall back automatically (for example `swimUp` uses `jump`, then `swim`, then `idle`), so a sheet may start with just `idle`. Only `idle` is required.

If a sheet is missing, still loading or fails to load, `drawCharacterSprite` returns false and Orca draws its procedural fallback (a built-in octopus, otherwise the shared body), so a character without art never disappears. Art that is not a uniform grid can register a custom `draw` function instead.

The template images in `templates/` are source-art guides and are not loaded by the game at runtime.

The octopus sheets in `characters/octopus/` are transparent 4-column × 6-row SVG sheets (24 frames each, 384 × 256 per frame, same five palettes). Rows are idle, swim, jump, fall, attack and hurt. They are generated: edit `characters/octopus/generate-sheets.mjs` and run `node src/assets/characters/octopus/generate-sheets.mjs` rather than editing the SVGs by hand. `src/player/OctopusSprite.js` loads the selected palette sheet and Orca falls back to its procedural octopus until the sheet has loaded.

The raccoon sheets in `characters/raccoon/` follow the octopus layout (4 columns × 6 rows: idle, swim, jump, fall, attack, hurt; five palettes) and are generated the same way with `node src/assets/characters/raccoon/generate-sheets.mjs`. The fox sheets in `characters/fox/` use the same 4 × 6 layout and five palettes, with a pointed-eared fox, cream muzzle and chest, and a large pale-tipped brush tail.


## Boss sprites

Bosses use the shared character sprite loader with square 4-column × 6-row sheets (512 × 512 px per frame). The rows are idle, move, telegraph, attack, hurt, and defeat. Sheets live in `src/assets/bosses/<boss-id>/sheet.svg` and are registered in `src/enemies/bossManifests.js`. If a sheet is missing or still loading, the original procedural boss renderer remains active.

The Coral Warden is the first integrated boss sprite. Its sheet can be regenerated with `node src/assets/bosses/coral-warden/generate-sheet.mjs`. Template guides are available at `templates/boss-template-blank.svg` and `templates/boss-template-guides.svg`; full workflow details are in `docs/BOSS_SPRITES.md`.
