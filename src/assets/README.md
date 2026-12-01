# Octopus animation sprite sheet

`octopus-spirit-companions.svg` is a transparent four-frame horizontal sprite sheet for the playable octopus. The game loads it as an image and selects one of its four frames over time; the octopus is not redrawn from canvas polygons.

The renderer lives in `src/player/OctopusSprite.js` and is called by the existing player render lifecycle. Each frame has the same 256 × 256 cell size, so frame selection is a simple source-rectangle crop.

All character artwork uses smooth, rounded curves and soft shading.