# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 2 — Orca sprites and interactive Coral Coast level one  
**Reference implementation:** `src/` JavaScript browser game  
**Migration branch:** `feature/pygame-port`

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls.
- [x] Player, platform and projectile data models.
- [x] Original buoyant swimming acceleration, drag, directional current bonus and facing.
- [x] Solid and one-way platform collision.
- [x] Lead camera and world-edge clamping.
- [x] Fixed 1/60-second simulation substeps matching the current JavaScript runtime.
- [x] Authored static geometry for Coral Coast — Dive 1: platforms, hazards, decorations, enemy spawn coordinates, pickups and exit.
- [x] Original Orca classic SVG sprite sheet copied into the Python app and wired to idle/swim/up/down/attack/hurt rows.
- [x] Explicit asset-load failure feedback; no generic procedural Orca replacement.
- [x] Six required Level 1 coral devices and their prerequisite rules.
- [x] Bubble-vent seal and the four authored Level 1 current fields.
- [x] Optional shootable seedshot bud and temporary one-way shelf.
- [x] Seedshot projectiles and Double Shot projectile pair.
- [x] Power-up size/jump effects, one-hit protection and protection consumption.
- [x] Level 1 pickup handling for power-ups, bonus life, checkpoint and badge.
- [x] Spike/vent contact damage, lives, void recovery and checkpoint support-surface respawn.
- [x] Exit remains locked until the six required Level 1 devices are activated.
- [x] Pytest coverage added for current simulation, authored geometry, puzzle sequence, pickups, hazards, recovery, exit gating and packaged Orca SVG structure.

## Not yet ported

- [ ] Remaining 20 authored campaign level layouts and their level-specific interactions.
- [ ] Regular enemy AI/encounters and all fifteen enemy types.
- [ ] Seven campaign bosses, seven empowered Echo bosses and final Convergence.
- [ ] Remaining advanced puzzle and environmental runtimes (light beams, pressure domes, bioluminescence, breath survival, gravity, companions, shades, tide trials and other systems).
- [ ] Raccoon, Octopus and Fox playable characters, sprite sheets and palette selection.
- [ ] Local co-op with two players.
- [ ] Full score/progression/unlock manager and campaign completion persistence.
- [ ] Validated save/load and migration of the existing save format.
- [ ] Full menus, character selection, atlas, profiles, recovery/victory screens and touch/accessibility interface.
- [ ] Synthesized music, adaptive motifs and complete sound-effect system.
- [ ] Full campaign tests, desktop gameplay acceptance and Pygbag/browser acceptance.

## Verification record

- Tests have been added to `pygame_port/tests/`.
- **The current committed pytest suite has not been run directly from this branch.**
- The earlier 20-check temporary harness result covered the first migration slice only; it is not evidence that the new sprite, puzzle and gameplay code has passed.
- Desktop Pygame startup, SVG rasterization, visual playtesting, Pygbag build and browser execution remain unverified. The available execution environment did not have pygame-ce installed and could not clone the branch directly from GitHub.
- Do not mark browser or gameplay acceptance complete until the installed build has been run and checked.

## Run locally

From this directory:

```powershell
py -m pip install -e ".[test,web]"
py -m pytest
py main.py
```

Browser package:

```powershell
py -m pygbag .
```
