# Boss sprite sheets

Boss art uses the shared character-sprite manifest system. The first converted boss is **Coral Warden** (world 1); bosses without registered art continue to use the procedural renderer.

## Sheet format

- Canvas: 2048 × 3072 pixels, transparent SVG compressed as `sheet.svgz`
- Grid: 4 columns × 6 rows; 512 × 512 square frames
- Every frame faces right; the renderer mirrors it for left-facing bosses
- Body centre aligns with the frame centre
- Draw scale defaults to 1.6 times the boss's longer hitbox side

Rows: idle, move, telegraph, attack, hurt, defeat. Only idle is required by the shared state-fallback rules. Missing sprite data or a sheet that is still loading returns `false`, leaving the existing procedural art in place.

## Integration

`src/enemies/bossManifests.js` registers a sprite sheet under the same ID used in `BOSS_DEFS`. `src/enemies/BossSprites.js` maps combat timing to the sprite rows. The sheet is gzip-compressed to keep the repository small; the browser decompresses it before creating an image. If decompression or image loading fails, the procedural renderer remains active.

The original SVG artwork is stored as `sheet.svgz` to keep the repository small. Run `node src/assets/bosses/coral-warden/prepare-sheet.mjs` to restore `sheet.svg` for editing, then run the same command with `--pack` to rebuild the compressed runtime asset. The SVG guides in `src/assets/templates/boss-template-blank.svg` and `boss-template-guides.svg` show the 4 × 6 grid and safe-area guidance.

## Adding another boss

1. Create a transparent 4 × 6 sheet with 512 × 512 frames and the six rows above.
2. Place it in `src/assets/bosses/<boss-id>/sheet.svgz`.
3. Register the boss in `bossManifests.js` using its exact `BOSS_DEFS` ID.
4. Add its ID to `SPRITE_BOSSES` in `tests/enemies/BossSprites.test.mjs`.
5. Run `node src/run-tests.mjs` and inspect the boss in the game.

Sprites are presentation-only. Health, hitboxes, attack patterns, projectiles, phases, and save data remain unchanged.
