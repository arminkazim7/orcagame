# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 3 — original character/enemy sprites and Level 1 walker combat  
**Reference implementation:** `src/` JavaScript browser game  
**Migration branch:** `feature/pygame-port`

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls.
- [x] Player, platform, projectile and walker data models.
- [x] Original buoyant swimming acceleration, drag, directional current bonus and facing.
- [x] Solid and one-way platform collision.
- [x] Lead camera and world-edge clamping.
- [x] Fixed 1/60-second simulation substeps matching the current JavaScript runtime.
- [x] Authored static geometry for Coral Coast — Dive 1: platforms, hazards, decorations, enemy spawn coordinates, pickups and exit.
- [x] Original Orca classic SVG sprite sheet copied into the Python app and wired to idle/swim/up/down/attack/hurt/victory rows.
- [x] Original Raccoon, Octopus and Fox classic SVG sprite sheets copied into the Python app with their authored idle/swim/jump/fall/attack/hurt rows.
- [x] Shared lazy-loading character sprite renderer, frame scaling cache, facing flip, hurt blink and one-hit shield overlay.
- [x] Keyboard character selection (1 Orca, 2 Raccoon, 3 Octopus, 4 Fox); all four use their actual authored artwork rather than a procedural body fallback.
- [x] Original reef-walker SVG sprite sheet copied into the Python app and wired to move/hurt animation rows.
- [x] Explicit asset-load failure feedback; no generic procedural Orca or walker replacement.
- [x] Four Level 1 reef walkers spawn at the source-authored points and use the source's easy-mode speed and patrol bounds.
- [x] Walker gravity, platform landing, contact damage grace period, stomp defeat and two-hit seedshot defeat.
- [x] Walker defeats and stomps award 250 points.
- [x] Six required Level 1 coral devices and their prerequisite rules.
- [x] Bubble-vent seal and the four authored Level 1 current fields.
- [x] Optional shootable seedshot bud and temporary one-way shelf.
- [x] Seedshot projectiles and Double Shot projectile pair.
- [x] Power-up size/jump effects, one-hit protection and protection consumption.
- [x] Size changes preserve the player's feet position.
- [x] Level 1 pickup handling for power-ups, bonus life, checkpoint and badge.
- [x] Spike/vent contact damage, lives, void recovery and checkpoint support-surface respawn.
- [x] Exit remains locked until the six required Level 1 devices are activated.
- [x] Pytest coverage added for simulation, authored geometry, sprite sheet structure, walkers, puzzle sequence, pickups, hazards, recovery and exit gating.

## Not yet ported

- [ ] Remaining 20 authored campaign level layouts and their level-specific interactions.
- [ ] Other 14 regular enemy types and their special movement/attack state machines.
- [ ] Seven campaign bosses, seven empowered Echo bosses and final Convergence.
- [ ] Remaining advanced puzzle and environmental runtimes (light beams, pressure domes, bioluminescence, breath survival, gravity, companions, shades, tide trials and other systems).
- [ ] Character-specific physics/stats, full character-selection menu and all five colour palette variants.
- [ ] Local co-op with two players.
- [ ] Full score/progression/unlock manager and campaign completion persistence.
- [ ] Validated save/load and migration of the existing save format.
- [ ] Full menus, character selection, atlas, profiles, recovery/victory screens and touch/accessibility interface.
- [ ] Synthesized music, adaptive motifs and complete sound-effect system.
- [ ] Full campaign tests, desktop gameplay acceptance and Pygbag/browser acceptance.

## Verification record

- Tests have been added to `pygame_port/tests/`, including sheet-structure checks for each playable character and tests for character selection / animation-row selection.
- **The current committed pytest suite has not been run directly from this branch.**
- The earlier 20-check temporary harness result covered the first migration slice only; it is not evidence that the new sprite, puzzle, walker and gameplay code has passed.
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
