# Fox sprite-sheet upload template

The fox is registered as a playable character, but its artwork is intentionally not included yet.

## Required sprite-sheet format

- Runtime asset folder: `src/assets/characters/fox/`
- Runtime filenames: `sheet-classic.svg`, `sheet-midnight.svg`, `sheet-teal.svg`, `sheet-rose.svg`, `sheet-gold.svg`
- Canvas: **1536 × 1536 px**
- Grid: **4 columns × 6 rows**
- Frame size: **384 × 256 px**
- Character faces right; the game mirrors it for left-facing movement.
- Keep the character centered consistently in each frame and leave transparent padding around the silhouette.

## Animation rows

| Row | State | Frames |
|---:|---|---:|
| 1 | Idle | 4 |
| 2 | Swim | 4 |
| 3 | Jump | 4 |
| 4 | Fall | 4 |
| 5 | Attack | 4 |
| 6 | Hurt | 4 |

The guide file is `fox-sprite-sheet-template.svg` in `src/assets/templates/`. It contains only grid guides and row labels, not character artwork. Use it as a layout reference; remove the guides and labels from the finished export.

When your artwork is ready, add the palette sheet files to `src/assets/characters/fox/`. If you only supply `sheet-classic.svg`, the sprite loader can fall back to that sheet when another palette is selected. Until a sheet is present, the game displays a small **FOX ART PENDING** placeholder rather than drawing the orca as a fox.

No movement physics, hitboxes, or controls are changed by this character addition.
