# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 1 — simulation foundation and swimming practice area  
**Reference implementation:** `src/` JavaScript browser game

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls.
- [x] Player state and platform data models.
- [x] Swimming acceleration, drag, directional flow bonus and facing.
- [x] Solid and one-way platform collision.
- [x] Camera follow and world-edge clamping.
- [x] Procedural practice-area rendering and orca placeholder artwork.
- [x] Headless pytest coverage for current simulation primitives.

## Not yet ported

- [ ] Authored campaign level catalogue (21 levels, seven worlds).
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
