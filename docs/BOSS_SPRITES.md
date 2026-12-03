# Boss sprites: template and integration

Bosses use the shared sprite-sheet loader in `src/player/CharacterSprites.js`. The Coral Warden (world 1) is the first converted boss. Other bosses keep their existing procedural renderer until their own sheets are registered.

## Template specification

| Property | Value |
|---|---|
| Grid | 4 columns × 6 rows (24 frames) |
| Frame | 512 × 512 px, square |
| Sheet | 2048 × 3072 px |
| Facing | Face right; the renderer mirrors left-facing movement |
| Anchor | Body centre at frame centre (256, 256) |
| Background | Transparent SVG or PNG |
| Safe area | Keep at least 16 px clear of each frame edge |
| On-screen scale | Longer boss hitbox side × 1.6 by default |

Rows, in order:

| Row | State | Purpose |
|---:|---|---|
| 0 | `idle` | Breathing / standing |
| 1 | `move` | Patrol / swim cycle |
| 2 | `telegraph` | Wind-up before an attack |
| 3 | `attack` | Release and follow-through |
| 4 | `hurt` | Brief damage reaction |
| 5 | `defeat` | One-shot defeat animation |

Only `idle` is required. Missing states fall back to another available row. The health bar, phase-two aura, telegraph effects, projectiles, and defeat particles remain code-drawn on top of the sprite.

The included vector guides are `src/assets/templates/boss-template-blank.svg` and `src/assets/templates/boss-template-guides.svg`. The blank version is the magenta-keyed 4 × 6 canvas; the guide version adds state labels, a centre mark, safe-area boundary, and hitbox reference.

## Current boss sheet

`src/assets/bosses/coral-warden/sheet.svg` is the transparent Coral Warden sheet. Its editable generator is `src/assets/bosses/coral-warden/generate-sheet.mjs`:

```sh
node src/assets/bosses/coral-warden/generate-sheet.mjs
```

The renderer is wired through `src/enemies/BossSprites.js` and `src/enemies/bossManifests.js`. A missing or still-loading sheet returns `false`, so `src/enemies/index.js` keeps drawing the original procedural boss instead.

## Add art for another boss

1. Add `src/assets/bosses/<boss-id>/sheet.svg` on this 4 × 6 grid.
2. Register the exact ID from `BOSS_DEFS` in `src/enemies/bossManifests.js` with `registerBossSprites('<boss-id>')`.
3. Add the ID to `SPRITE_BOSSES` in `tests/enemies/BossSprites.test.mjs`.
4. Run `node src/run-tests.mjs` and inspect the boss in the browser.

Sprites are presentation-only. Collision dimensions, health, phases, attack patterns, and saves are unchanged.
