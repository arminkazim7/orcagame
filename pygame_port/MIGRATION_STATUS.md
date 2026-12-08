# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 5 — four-character sprites, Level 1 combat and static Coral Coast levels 1–3  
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
- [x] Authored static geometry for Coral Coast — Dive 1, Dive 2 and Dive 3: platforms, hazards, decorations, enemy spawn coordinates, pickups, derived checkpoint/badge positions and the Dive 3 Coral Warden arena ID.
- [x] Four original playable-character SVG sheets (Orca, Raccoon, Octopus and Fox), with shared row/state mapping, lazy loading, frame scaling/caching and facing flips.
- [x] Keyboard character selection (1–4) and selected-character HUD label.
- [x] All 15 original enemy SVG sprite sheets copied into the Python app using the shared 4 × 5 sprite template.
- [x] Generic enemy sprite loader with idle/move/telegraph/attack/hurt state mapping, frame caching, facing flips and per-type attack-state selection.
- [x] Walker gameplay uses the shared enemy sprite loader; the remaining 14 enemy AI state machines are not yet ported.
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
- [x] Pytest coverage added for simulation, authored geometry, all four character sheets and all 15 enemy sheets, selection, walkers, puzzle sequence, pickups, hazards, recovery and exit gating.

## Not yet ported

- [ ] Remaining 18 authored campaign level layouts and all level-specific interactions. Coral Coast levels 2 and 3 are imported as static data only; the runtime still starts in and only plays level 1.
- [ ] Other 14 regular enemy types' movement, attack, collision and encounter state machines; their original art and sprite-row selection are now packaged.
- [ ] Seven campaign bosses, seven empowered Echo bosses and final Convergence. Level 3's `coral-warden` boss ID and arena metadata are present, but the boss encounter is not ported.
- [ ] Remaining advanced puzzle and environmental runtimes (light beams, pressure domes, bioluminescence, breath survival, gravity, companions, shades, tide trials and other systems).
- [ ] Full character selection/profile customization, palettes and character-specific victory effects.
- [ ] Local co-op with two players.
- [ ] Full score/progression/unlock manager and campaign completion persistence.
- [ ] Validated save/load and migration of the existing save format.
- [ ] Full menus, character selection, atlas, profiles, recovery/victory screens and touch/accessibility interface.
- [ ] Synthesized music, adaptive motifs and complete sound-effect system.
- [ ] Full campaign tests, desktop gameplay acceptance and Pygbag/browser acceptance.

## Verification record

- Tests have been added to `pygame_port/tests/`.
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
