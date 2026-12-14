# src/assets/ — sprite sheet generators: implemented requirements

Read the repository `AGENTS.md` (§7 Art, sprites and levels) first. Sheets are SVG files drawn from fixed templates; the generators below are **development tools, not runtime code** (the standalone HTML does not run them and does not inline the sheets). Generated sheets must stay reproducible: change the script and regenerate, never hand-edit a generated SVG. Templates and grid guides live in `templates/`; the sheet-layout reference is further down this file.

All generators: write transparent SVG, draw the subject **facing right and centred in its frame** (the game mirrors it), are deterministic, and use only original art.

## characters/orca/generate-sheets.mjs
- `node src/assets/characters/orca/generate-sheets.mjs` writes one `sheet-<palette>.svg` per palette (`classic`, `midnight`, `teal`, `rose`, `gold`; colours match `Orca.js` `PALETTES`).
- Layout must match `src/player/characterManifests.js`: 4 columns × 7 rows of 384×256 frames; rows `idle, swim, swimUp, swimDown, attack, hurt, victory`.

## characters/octopus/generate-sheets.mjs
- Same output scheme per palette; 4 columns × 6 rows of 384×256; rows `idle, swim, jump, fall, attack, hurt`.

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

## Sprite-sheet layout (reference)

The orca palette sheets in `characters/orca/` are transparent 4-column × 7-row SVG sprite sheets (28 frames each, 384 × 256 per frame). Rows are, in order: idle, swim, swim up, swim down, attack, hurt, and victory. The five palette variants are classic, midnight, teal, rose, and gold. The orca, octopus and raccoon sheets have local generators next to their artwork. The fox sheets are original transparent SVG artwork in the same 4 × 6 format, with five palette variants.

All characters share one loader, `src/player/CharacterSprites.js`, driven by the manifests in `src/player/characterManifests.js`. The sheet is presentation-only: physics, collision dimensions, projectiles, power-ups and save data stay independent of sprite frames.

### Adding a character

1. Put a sheet at `src/assets/characters/<id>/sheet-classic.svg`: a uniform grid, one row per animation state, frames 384 × 256. Add `sheet-<palette>.svg` for the other palettes if you want per-palette art; any palette without a sheet uses `classic`.
2. Add a manifest entry (grid size and row numbers) in `characterManifests.js`, and the character to `GAME_CONFIG.playableCharacters` (also `DEFAULT_CHARACTER_TYPES` in `SaveManager.js`; a test checks they match).
3. Missing rows fall back automatically (for example `swimUp` uses `jump`, then `swim`, then `idle`), so a sheet may start with just `idle`. Only `idle` is required.

If a sheet is missing, still loading or fails to load, `drawCharacterSprite` returns false and Orca draws its procedural fallback (a built-in octopus, otherwise the shared body), so a character without art never disappears. Art that is not a uniform grid can register a custom `draw` function instead.

The template images in `templates/` are source-art guides and are not loaded by the game at runtime.

The octopus sheets in `characters/octopus/` are transparent 4-column × 6-row SVG sheets (24 frames each, 384 × 256 per frame, same five palettes). Rows are idle, swim, jump, fall, attack and hurt. They are generated: edit `characters/octopus/generate-sheets.mjs` and run `node src/assets/characters/octopus/generate-sheets.mjs` rather than editing the SVGs by hand. `src/player/CharacterSprites.js` loads the selected palette sheet and Orca falls back to its procedural octopus until the sheet has loaded.

The raccoon sheets in `characters/raccoon/` follow the octopus layout (4 columns × 6 rows: idle, swim, jump, fall, attack, hurt; five palettes) and are generated the same way with `node src/assets/characters/raccoon/generate-sheets.mjs`. The fox sheets in `characters/fox/` use the same 4 × 6 layout and five palettes, with a pointed-eared fox, cream muzzle and chest, and a large pale-tipped brush tail.

### Boss sprites

Bosses share the character sprite loader and use square 512 × 512 frames in a 4-column × 6-row sheet (2048 × 3072 px). The rows are idle, move, telegraph, attack, hurt and defeat. Sheets live at `src/assets/bosses/<boss-id>/sheet.svg` and are registered in `src/enemies/bossManifests.js`. Coral Warden is the first converted boss; its editable sheet is generated by `src/assets/bosses/coral-warden/generate-sheet.mjs`. If its sheet is unavailable, the existing procedural renderer remains active. Health bars, attack telegraphs, phase effects and particles remain code-drawn. See `this file's boss-sprite section` for the layout and integration workflow.

## Boss sprite sheets

Boss artwork uses the shared character loader in `src/player/CharacterSprites.js`. A boss with a registered, loaded sheet is rendered as a sprite; missing or loading art falls back to the existing procedural renderer in `src/enemies/index.js`. Sprite rendering is presentation-only and does not change hitboxes, health, attacks, phases, saves or projectiles.

**Converted:** every boss, including all hard-mode variants and the finale. Sheets are generated, so regenerate rather than hand-edit:

- `node src/assets/bosses/generate-sheets.mjs [ids...]` draws the shared shapes (`crystal`, `serpent`, `warden`, `sovereign`). The `DESIGNS` table in that file maps each boss id to a shape plus feature flags (`ice`, `runes`, `crown`, `lantern`, `void`, `thorns`, `blossom`, `halo`); colours come from `BOSS_DEFS`. A test fails if a committed sheet differs from the generator output.
- `node src/assets/bosses/coral-warden/generate-sheet.mjs [ascendant]` draws the Coral Warden and its Crown of Tides variant.

To replace any boss with hand-made art, overwrite its `sheet.svg` (or use PNG/WebP) on the same grid and drop its `DESIGNS` entry; the generated-sheet test only checks ids listed there.

### Template layout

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

### Add another boss

1. Add `src/assets/bosses/<boss-id>/sheet.svg` (or PNG/WebP) using the same grid.
2. Register its ID in `src/enemies/bossManifests.js` with `registerBossSprites('<boss-id>')`.
3. Ensure the ID exists in `BOSS_DEFS` in `src/enemies/bosses.js`.
4. Run `node src/run-tests.mjs` and inspect the boss in the browser.

The boss IDs are: `coral-warden`, `ruin-colossus`, `abyss-emperor`, `kelp-guardian`, `ice-leviathan`, `hadal-sovereign`, `frost-jotunn`, their hard-mode variants, and `primordial-convergence`.

### What remains code-drawn

Health bars, phase-two aura and orbiting motes, charge telegraph rings, attack sparks, rupture rings and particles stay in the renderer. Do not bake these UI or gameplay effects into a sheet. A boss without a manifest or ready image remains visible through the procedural renderer.

## Enemy sprites

All 15 normal enemy types draw from sprite sheets. If a sheet is missing, still loading or fails to load, the
original procedural drawing in `src/enemies/index.js` is used, so an enemy is never invisible.

### Template

| | |
|---|---|
| Sheet | `src/assets/enemies/<type>/sheet.svg` (PNG/WebP also work if you change the manifest's `sheet`) |
| Grid | 4 columns x 5 rows of 256 x 256 px frames (1024 x 1280) |
| Rows | `idle`, `move`, `telegraph`, `attack`, `hurt` |
| Facing | right; the game mirrors the sprite when the enemy faces left |
| Size | the enemy hitbox is centred and scaled so its long side is 5/8 of the frame; drawn at `max(w, h) * 1.6` |

Defeated enemies disappear, so there is no defeat row.

### Which row plays

`chooseEnemyState(enemy)` in `src/enemies/EnemySprites.js`: `hurt` while `hitFlash > 0`; `telegraph`/`attack`
follow each type's own state machine (swordfish charge, barracuda dash, piranha bite, eel lunge, frost wisp
blink, razorfin dash) or its fire timer (shooter, electric ray, lionfish, lanternfish); everything else is
`move` or `idle`. Missing rows fall back toward `idle`.

### Regenerating

The shipped sheets are generated:

    node src/assets/enemies/generate-sheets.mjs            # all types
    node src/assets/enemies/generate-sheets.mjs piranha    # one type

Sizes and base colours come from `createEnemy()`. A test fails if a committed sheet differs from the generator.

### Replacing one with your own art

1. Draw a sheet on the grid above and overwrite `src/assets/enemies/<type>/sheet.svg`.
2. Remove the type from `DESIGNS` in `generate-sheets.mjs` (otherwise the generated-sheet test will ask you to regenerate it).

### Adding a new enemy type

1. Add the enemy as usual in `src/enemies/entities.js`.
2. Add `registerEnemySprites('<type>')` to `src/enemies/enemyManifests.js` and put a sheet at
   `src/assets/enemies/<type>/sheet.svg`. Until then it uses the procedural drawing.
3. If it has an attack, teach `chooseEnemyState` its state field so telegraph/attack rows play.
