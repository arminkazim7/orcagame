# Fox sprite-sheet upload

Fox is playable now and uses the same sprite-sheet loader as the other characters.

## Temporary artwork

All five fox palette sheets currently contain a copy of the raccoon artwork so the character renders immediately. Replace these files with your fox artwork when it is ready:

- `sheet-classic.svg`
- `sheet-midnight.svg`
- `sheet-teal.svg`
- `sheet-rose.svg`
- `sheet-gold.svg`

You can replace only `sheet-classic.svg` initially; if another palette is selected and its file is missing, the loader falls back to the classic sheet. Replacing all five gives each palette its own fox colors.

## Required sprite-sheet format

- Folder: `src/assets/characters/fox/`
- Canvas: **1536 × 1536 px**
- Grid: **4 columns × 6 rows**
- Frame size: **384 × 256 px**
- Face right; the game mirrors the sprite for left-facing movement.
- Keep the character centered consistently in each frame with transparent padding.

## Animation rows

| Row | State | Frames |
|---:|---|---:|
| 1 | Idle | 4 |
| 2 | Swim | 4 |
| 3 | Jump | 4 |
| 4 | Fall | 4 |
| 5 | Attack | 4 |
| 6 | Hurt | 4 |

The blank guide is `src/assets/templates/fox-sprite-sheet-template.svg`. It contains grid guides and row labels only; remove the guides and labels from the finished artwork.

## Replacing the temporary artwork

Export the finished sheet as SVG using the same dimensions and grid, then overwrite the matching `sheet-*.svg` files above. Keep the filenames and folder unchanged. No code changes are needed for a correctly formatted replacement sheet; the existing loader reads the new artwork automatically after the game reloads.

Fox uses the existing player physics, controls, projectiles, and animation states. Its movement state selects the matching sprite row (idle/swim/jump/fall); attack and hurt use their corresponding rows.
