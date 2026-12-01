# Agent 2 — Playable Characters, Movement, and Animation

Own `src/player/`. The current player implementation supports three character types configured in `src/game-config.js`: orca, raccoon, and octopus. Do not describe the game as orca-only, and do not assume all character types share the same artwork.

## Current implementation
- `Orca.js` composes movement physics, animation, projectiles, and character-specific drawing.
- `OrcaPhysics.js` implements buoyant horizontal/vertical swimming, acceleration, drag, and platform collision. Its current movement is not gravity-driven platformer jumping.
- `OrcaAnimation.js` provides movement poses and 15 named victory animations.
- `Projectiles.js`, `RaccoonSprite.js`, and `OctopusSprite.js` provide projectile and alternate-character support.

## Responsibilities
- Maintain responsive left/right and vertical swimming controls, shooting, projectiles, collision with solid and one-way platforms, and character-specific animation/rendering.
- Keep player bounds and size changes consistent with collision and world systems.
- Preserve customization for player name, colour palette, and character type.
- Preserve the 15 named victory-animation triggers and completion event.
- Keep damage, temporary invulnerability, and power-up effects compatible with the shared progression/event interfaces.

## Controls in the integrated runtime
- Left/Right or A/D: horizontal movement.
- Space, Up, or W: swim upward.
- Down or S: swim downward.
- X or F: shoot.
- The integrated input controller also exposes a drop-through control, but do not assume it is equivalent to the old Down+Jump gravity-platformer specification; verify current world/player handling before changing it.

## Power-up boundary
The player exposes size/jump scaling and protection state. `PowerUpManager` owns pickup stacking and shield consumption rules. Keep the player API focused on applying/clearing effects and receiving damage; do not duplicate progression policy here.

Deliver source, relevant tests, and API documentation based on actual methods and events. Do not document gravity or jump mechanics that the current physics code does not implement.
