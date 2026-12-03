# Fox sprite sheets

The fox now has original vector artwork in all five palettes. Each sheet follows the fox template exactly: **1536 × 1536 px**, 4 columns × 6 rows, with 384 × 256 px transparent frames. The fox faces right; the shared character sprite renderer mirrors it for left-facing movement.

## Animation rows

| Row | State | Frames |
|---:|---|---:|
| 1 | Idle | 4 |
| 2 | Swim | 4 |
| 3 | Jump | 4 |
| 4 | Fall | 4 |
| 5 | Attack | 4 |
| 6 | Hurt | 4 |

## Palette sheets

- `sheet-classic.svg` — orange coat, cream chest and white-tipped brush.
- `sheet-midnight.svg` — blue-violet coat.
- `sheet-teal.svg` — teal coat.
- `sheet-rose.svg` — rose coat.
- `sheet-gold.svg` — golden coat.

The artwork is self-contained SVG and has a transparent background. The game loads the selected palette through `src/player/CharacterSprites.js`; no gameplay or physics changes are required when replacing a correctly formatted sheet.

The source guide is `src/assets/templates/fox-sprite-sheet-template.svg`. It shows the same 4 × 6 frame grid and state labels; do not include its guide lines or labels in finished artwork.
