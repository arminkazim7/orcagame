# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 1 — simulation foundation and Coral Coast level-one layout  
**Reference implementation:** `src/` JavaScript browser game

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls.
- [x] Player state and platform data models.
- [x] Swimming acceleration, drag, directional flow bonus and facing.
- [x] Solid and one-way platform collision.
- [x] Camera follow and world-edge clamping.
- [x] Procedural rendering of Coral Coast — Dive 1 terrain, hazards, decorations, collectibles and exit marker.
- [x] Port the authored Level 1 platform, hazard, decoration, spawn and pickup coordinates, including derived checkpoint and badge positions.
- [x] Headless pytest coverage for current simulation primitives.

## Not yet ported

- [ ] Remaining 20 authored campaign level layouts (Level 1 static geometry/data is ported; runtime interactions are still pending).
- [ ] Orca/Raccoon/Octopus/Fox animation sheets and palette selection.
- [ ] Projectiles and combat.
- [ ] Fifteen regular enemy types and encounter lifecycle.
- [ ] Seven campaign bosses, seven empowered Echo bosses and final Convergence.
- [ ] Puzzle runtime and environmental mechanics.
- [ ] Co-op player state, camera framing and input layouts.
- [ ] Checkpoints, score, lives, power-ups, badges and unlock progression.
- [ ] Save/load validation and schema migration.
- [ ] Menus, HUD, atlas, touch controls and accessibility.
- [ ] Synthesized music, adaptive motifs and sound effects.
- [ ] Full campaign tests and browser acceptance.

## Verification record

Verification must be recorded with exact commands and observed results. Browser playtesting is a separate acceptance gate and must not be inferred from unit-test success.
