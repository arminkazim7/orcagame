# Enemy types and encounter progression

Orca Adventure has **15 regular enemy types** and 15 registered boss encounters (seven campaign guardians, seven Echo variants and the finale). Regular enemies share contact damage, stomp defeat, projectile-hit handling and difficulty scaling; fish add species-specific movement or attacks.

## Regular enemy roster

| Type | Introduced | Behavior |
|---|---:|---|
| Walker | Level 1 | Platform patrol; turns at platform boundaries |
| Flyer | Level 1 | Hover patrol |
| Shooter | Level 4 | Ground patrol and aimed projectile shots |
| Razorfin | Level 6 | Fast aerial patrol with burst dash |
| Electric Ray | Level 7 | Hovering patrol and aimed electric bolts |
| Undertow Eel | Level 8 | Telegraphs and lunges toward the player |
| Bubble Mine | Level 10 | Stationary bob and radial bubble burst |
| Frost Wisp | Level 16 | Blink/reposition and three-shard attack |
| Clownfish | Level 2 | Erratic zigzag swimmer |
| Piranha | Level 4 | Close-range bite dash |
| Angelfish | Level 6 | Slow hovering patrol |
| Swordfish | Level 9 | Telegraphs a targeted charge |
| Lionfish | Level 12 | Fires a three-spine spread |
| Lanternfish | Level 14 | Fires a luminous single bolt |
| Barracuda | Level 19 | Hunts and performs a targeted dash |

Enemy selection is probability-weighted and level-gated. The introduction level means the type becomes eligible in the spawn pool; it does not guarantee every encounter will include it. Hard difficulty increases enemy count and speed, and uses the configured faster attack-rate scale.

## Save/load contract

Enemy snapshots are plain data and must retain the type-specific AI state needed to resume behavior:

- Clownfish: zigzag timer
- Piranha: bite cooldown/state/timer and bite velocity
- Swordfish: charge cooldown/state/timer, velocity, range and target coordinates
- Lionfish: spine cooldown/timer/range
- Lanternfish: lure cooldown/timer/range
- Barracuda: chase cooldown/state/timer, velocity, range and target coordinates

When adding an enemy type, update all of the following together:

1. `src/enemies/entities.js` — entity factory, dimensions, health, movement, attack state and palette.
2. `src/enemies/index.js` — spawn selection, movement/attack logic, render branch, snapshot serialization and validation.
3. `src/save/SaveManager.js` — migration DTO allow-list when migrating older saves.
4. `tests/enemies/` — spawn eligibility, behavior, serialization validation, and rendering coverage.
5. `tests/worlds/active-save.test.mjs` — portable save/load round-trip of species-specific state.
6. This document and the README enemy roster.

## Verification

Run from `src/`:

```sh
npm test
npm run check
npm run build
```

The automated suite verifies JavaScript syntax, encounter tests and portable-save regressions. Visual balancing and browser playtesting remain separate checks.