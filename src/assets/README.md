# Character sprite assets

The orca palette sheets in `characters/orca/` are transparent 4-column × 7-row SVG sprite sheets (28 frames each). Each frame is 384 × 256 pixels. Rows are, in order: idle, swim, swim up, swim down, attack, hurt, and victory. The five palette variants are classic, midnight, teal, rose, and gold.

`src/player/OrcaSprite.js` loads the selected palette sheet and draws the current animation frame. The sheet is presentation-only: the existing buoyant physics, collision dimensions, projectile behavior, power-ups, and save data remain independent of sprite frames.

The template images in `templates/` are source-art guides and are not loaded by the game at runtime.

The octopus sheets in `characters/octopus/` are transparent 4-column × 6-row SVG sheets (24 frames each, 384 × 256 per frame, same five palettes). Rows are idle, swim, jump, fall, attack and hurt. They are generated: edit `characters/octopus/generate-sheets.mjs` and run `node src/assets/characters/octopus/generate-sheets.mjs` rather than editing the SVGs by hand. `src/player/OctopusSprite.js` loads the selected palette sheet and Orca falls back to its procedural octopus until the sheet has loaded.

The raccoon renderer remains separate and unchanged.
