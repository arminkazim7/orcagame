# Octopus animation sprite sheet

`octopus-spirit-companions.svg` is a transparent 4-column × 4-row sprite sheet (16 frames total). Rows are, in order: idle, swim, jump/fall, and attack. Each frame is 256 × 256 pixels.

`src/player/OctopusSprite.js` loads the SVG as an image and draws a cropped frame with Canvas `drawImage`. `src/player/Orca.js` selects the row from the current player animation state and advances through the four frames. Character artwork is image-based rather than procedurally drawn with Canvas paths or polygons.

The existing movement physics and the orca/raccoon renderers are unchanged.