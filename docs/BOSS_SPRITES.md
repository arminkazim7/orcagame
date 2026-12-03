# Boss sprite sheets

Boss artwork uses the shared character loader in `src/player/CharacterSprites.js`. A boss with a registered, loaded sheet is rendered as a sprite; missing or loading art falls back to the existing procedural renderer in `src/enemies/index.js`. Sprite rendering is presentation-only and does not change hitboxes, health, attacks, phases, saves or projectiles.

**Converted:** every boss, including all hard-mode variants and the finale. Sheets are generated, so regenerate rather than hand-edit:

- `node src/assets/bosses/generate-sheets.mjs [ids...]` draws the shared shapes (`crystal`, `serpent`, `warden`, `sovereign`). The `DESIGNS` table in that file maps each boss id to a shape plus feature flags (`ice`, `runes`, `crown`, `lantern`, `void`, `thorns`, `blossom`, `halo`); colours come from `BOSS_DEFS`. A test fails if a committed sheet differs from the generator output.
- `node src/assets/bosses/coral-warden/generate-sheet.mjs [ascendant]` draws the Coral Warden and its Crown of Tides variant.

To replace any boss with hand-made art, overwrite its `sheet.svg` (or use PNG/WebP) on the same grid and drop its `DESIGNS` entry; the generated-sheet test only checks ids listed there.

## Template layout

Vector templates are provided at `src/assets/templates/boss-template-blank.svg` and `src/assets/templates/boss-template-guides.svg`.

- Canvas: 2048 × 3072 px (or an exact multiple).
- Grid: 4 columns × 6 rows; 512 × 512 px square frames.
- Frame centre: (256, 256). Keep the body centred and leave a 16 px edge margin.
- Background: transparent.
- Facing: right in every frame; the game mirrors the sprite when the boss faces left.
- Body: fill the centre 5/8 of the frame to match the boss hitbox. Decorative horns, claws, tails and effects may extend beyond it.

| Row | State | Purpose |
|---:|---|---|
| 0 | idle | breathing / standing |
| 1 | move | patrol or swim cycle |
| 2 | telegraph | gathering energy before an attack |
| 3 | attack | release, lunge and recovery |
| 4 | hurt | quick hit reaction |
| 5 | defeat | cracks, collapse and fade |

Only `idle` is required. Missing states fall back to another suitable row and ultimately idle. The game continues to draw the health bar, charge telegraphs, phase-two aura, rupture effects and particles over the sprite.

## Add another boss

1. Add `src/assets/bosses/<boss-id>/sheet.svg` (or PNG/WebP) using the same grid.
2. Register its ID in `src/enemies/bossManifests.js` with `registerBossSprites('<boss-id>')`.
3. Ensure the ID exists in `BOSS_DEFS` in `src/enemies/bosses.js`.
4. Run `node src/run-tests.mjs` and inspect the boss in the browser.

The boss IDs are: `coral-warden`, `ruin-colossus`, `abyss-emperor`, `kelp-guardian`, `ice-leviathan`, `hadal-sovereign`, `frost-jotunn`, their hard-mode variants, and `primordial-convergence`.

## What remains code-drawn

Health bars, phase-two aura and orbiting motes, charge telegraph rings, attack sparks, rupture rings and particles stay in the renderer. Do not bake these UI or gameplay effects into a sheet. A boss without a manifest or ready image remains visible through the procedural renderer.
