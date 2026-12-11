# src/assets/ — sprite sheet generators: implemented requirements

Read the repository `AGENTS.md` (§7 Art, sprites and levels) first. Sheets are SVG files drawn from fixed templates; the generators below are **development tools, not runtime code** (the standalone HTML does not run them and does not inline the sheets). Generated sheets must stay reproducible: change the script and regenerate, never hand-edit a generated SVG. Templates and grid guides live in `templates/`; see `README.md`, `docs/BOSS_SPRITES.md`, `docs/ENEMY_SPRITES.md`.

All generators: write transparent SVG, draw the subject **facing right and centred in its frame** (the game mirrors it), are deterministic, and use only original art.

## characters/orca/generate-sheets.mjs
- `node src/assets/characters/orca/generate-sheets.mjs` writes one `sheet-<palette>.svg` per palette (`classic`, `midnight`, `teal`, `rose`, `gold`; colours match `Orca.js` `PALETTES`).
- Layout must match `src/player/characterManifests.js`: 4 columns × 7 rows of 384×256 frames; rows `idle, swim, swimUp, swimDown, attack, hurt, victory`.

## characters/octopus/generate-sheets.mjs
- Same output scheme per palette; 4 columns × 6 rows of 384×256; rows `idle, swim, jump, fall, attack, hurt`. Its header still points to a non-existent `src/player/OctopusSprite.js`; the real grid is in `characterManifests.js`.

## characters/raccoon/generate-sheets.mjs
- Same scheme, same grid and rows as the octopus (4 × 6 of 384×256), raccoon palettes (fur, light, dark, belly, ear, nose).

## characters (fox)
- The fox has **no generator**: its `sheet-<palette>.svg` files are checked-in art on `templates/fox-sprite-sheet-template.svg`. Treat them as hand-maintained; if a generator is added, list it here.

## enemies/generate-sheets.mjs
- `node src/assets/enemies/generate-sheets.mjs [type…]` writes `src/assets/enemies/<type>/sheet.svg` for each drawn enemy in `DESIGNS` (walker, flyer, shooter, razorfin, electricRay, undertowEel, bubbleMine, frostWisp, angelfish, clownfish, piranha, swordfish, lionfish, lanternfish, barracuda). Throws for a type without a design.
- Template: 4 columns × 5 rows of 256×256 frames (1024×1280); rows `idle, move, telegraph, attack, hurt` (no defeat row). Hitbox size and base colour come from `createEnemy()` so sheet and hitbox always agree; exports `sheetFor(type)`. Must match `EnemySprites.js` (`ENEMY_GRID`, `ENEMY_STATES`).

## bosses/generate-sheets.mjs
- `node src/assets/bosses/generate-sheets.mjs [boss-id…]` writes `src/assets/bosses/<boss-id>/sheet.svg` from `DESIGNS`: one drawing routine per shape (`crystal`, `serpent`, `warden`, `sovereign`, `brute`) plus feature flags (`ice`, `runes`, `crown`, `lantern`, `void`, `thorns`, `blossom`, `halo`). Covers the campaign bosses, the seven echo bosses and `primordial-convergence`.
- Template: 4 columns × 6 rows of 512×512 frames (2048×3072); rows `idle, move, telegraph, attack, hurt, defeat`. Colours and size come from `BOSS_DEFS`. Must match `BossSprites.js`/`bossManifests.js`.

## bosses/coral-warden/generate-sheet.mjs
- `node src/assets/bosses/coral-warden/generate-sheet.mjs` writes the Coral Warden sheet on the boss template (the former procedural "brute" art baked into frames). Separate script because the Coral Warden keeps its own artwork; it is a placeholder that may be replaced with hand-made art on the same grid.

When adding or changing a sprite: keep the grid, facing and anchor rules; keep the procedural fallback working (a missing sheet must never throw); register the sprite in `src/player/characterManifests.js`, `src/enemies/enemyManifests.js` or `src/enemies/bossManifests.js`; re-run the sprite tests.
