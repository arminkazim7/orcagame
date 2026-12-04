# Enemy sprites

All 15 normal enemy types draw from sprite sheets. If a sheet is missing, still loading or fails to load, the
original procedural drawing in `src/enemies/index.js` is used, so an enemy is never invisible.

## Template

| | |
|---|---|
| Sheet | `src/assets/enemies/<type>/sheet.svg` (PNG/WebP also work if you change the manifest's `sheet`) |
| Grid | 4 columns x 5 rows of 256 x 256 px frames (1024 x 1280) |
| Rows | `idle`, `move`, `telegraph`, `attack`, `hurt` |
| Facing | right; the game mirrors the sprite when the enemy faces left |
| Size | the enemy hitbox is centred and scaled so its long side is 5/8 of the frame; drawn at `max(w, h) * 1.6` |

Defeated enemies disappear, so there is no defeat row.

## Which row plays

`chooseEnemyState(enemy)` in `src/enemies/EnemySprites.js`: `hurt` while `hitFlash > 0`; `telegraph`/`attack`
follow each type's own state machine (swordfish charge, barracuda dash, piranha bite, eel lunge, frost wisp
blink, razorfin dash) or its fire timer (shooter, electric ray, lionfish, lanternfish); everything else is
`move` or `idle`. Missing rows fall back toward `idle`.

## Regenerating

The shipped sheets are generated:

    node src/assets/enemies/generate-sheets.mjs            # all types
    node src/assets/enemies/generate-sheets.mjs piranha    # one type

Sizes and base colours come from `createEnemy()`. A test fails if a committed sheet differs from the generator.

## Replacing one with your own art

1. Draw a sheet on the grid above and overwrite `src/assets/enemies/<type>/sheet.svg`.
2. Remove the type from `DESIGNS` in `generate-sheets.mjs` (otherwise the generated-sheet test will ask you to regenerate it).

## Adding a new enemy type

1. Add the enemy as usual in `src/enemies/entities.js`.
2. Add `registerEnemySprites('<type>')` to `src/enemies/enemyManifests.js` and put a sheet at
   `src/assets/enemies/<type>/sheet.svg`. Until then it uses the procedural drawing.
3. If it has an attack, teach `chooseEnemyState` its state field so telegraph/attack rows play.
