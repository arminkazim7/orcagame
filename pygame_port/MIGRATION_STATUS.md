# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 6 — original character/enemy sprites, interactive Coral Coast dives 1–2 and static dive 3 data  
**Reference implementation:** src/ JavaScript browser game  
**Migration branch:** feature/pygame-port

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls; F1/F2 stage shortcuts.
- [x] Player, platform, projectile, walker and flyer data models.
- [x] Original buoyant swimming acceleration, drag, directional current bonus and facing.
- [x] Solid and one-way platform collision.
- [x] Lead camera and world-edge clamping.
- [x] Fixed 1/60-second simulation substeps matching the current JavaScript runtime.
- [x] Authored static geometry for Coral Coast — Dive 1, Dive 2 and Dive 3: platforms, hazards, decorations, enemy spawn coordinates, pickups, derived checkpoint/badge positions and the Dive 3 Coral Warden arena ID.
- [x] Four original playable-character SVG sheets (Orca, Raccoon, Octopus and Fox), with shared row/state mapping, lazy loading, frame scaling/caching and facing flips.
- [x] Keyboard character selection (1–4) and selected-character HUD label.
- [x] All 15 original enemy SVG sprite sheets copied into the Python app using the shared 4 × 5 sprite template.
- [x] Generic enemy sprite loader with idle/move/telegraph/attack/hurt state mapping, frame caching, facing flips and per-type attack-state selection.
- [x] Four Level 1 reef walkers spawn at source-authored points and use the source's easy-mode speed and patrol bounds.
- [x] Walker gravity, platform landing, contact damage grace period, stomp defeat and two-hit seedshot defeat; stomps/defeats award 250 points.
- [x] Level 1 six-device coral puzzle, prerequisite order, bubble-vent seal, four current fields and optional temporary seedshot shelf.
- [x] Level 1 seedshots, Double Shot, pickups, power-up size/jump effects, one-hit protection, hazard damage, lives and checkpoint support-surface recovery.
- [x] Four Level 2 flyers spawn at authored points with source dimensions, easy/hard speeds and hover/patrol behaviour.
- [x] Level 2 flyer contact, stomp, two-hit seedshot defeat and 250-point defeat reward.
- [x] Level 2 required blue/crosscurrent/hollow anemone sequence.
- [x] Level 2 pearl-shell two-stop route, crosscurrent prerequisite, linked pressure plate, garden-lantern gate and authored current field.
- [x] Level 2 exits remain locked until its six required puzzle conditions are satisfied.
- [x] Original Orca, Raccoon, Octopus, Fox, Walker and Flyer art is wired to the Pygame renderer; no procedural blob replacement is drawn for these characters/enemies.
- [x] Pytest coverage added for simulation, authored geometry, character/enemy sprite structure, selection, walkers, flyers, puzzle sequences, pickups, hazards, recovery and exit gating.

## Not yet ported

- [ ] Remaining 18 authored campaign level layouts and interactions. Level 3 currently has static layout data only; the Level 3 Coral Warden boss encounter is not playable.
- [ ] Other 13 regular enemy types' movement, attack, collision and encounter state machines; their original art and sprite-row selection are packaged.
- [ ] Seven campaign bosses, seven empowered Echo bosses and final Convergence.
- [ ] Level 2 optional features: whistle-resonance garden crystal, glowfish-school cooperation/creature plate/cache and harmony duet/cache.
- [ ] Full pushable-object physics for the Level 2 pearl shell; current Pygame version moves it between the authored stops using E.
- [ ] Remaining advanced puzzle and environmental runtimes (light beams, pressure domes, bioluminescence, breath survival, gravity, companions, shades, tide trials and other systems).
- [ ] Full character profile customization, colour palettes and character-specific victory effects.
- [ ] Local co-op with two players.
- [ ] Full score/progression/unlock manager and campaign completion persistence.
- [ ] Validated save/load and migration of the existing save format.
- [ ] Full menus, character selection, atlas, profiles, recovery/victory screens and touch/accessibility interface.
- [ ] Synthesized music, adaptive motifs and complete sound-effect system.
- [ ] Full campaign tests, desktop gameplay acceptance and Pygbag/browser acceptance.

## Verification record

- Tests have been added to pygame_port/tests/.
- **The current committed pytest suite has not been run directly from this branch.**
- The earlier 20-check temporary harness result covered the first migration slice only; it is not evidence that the later sprite, Level 1/2 puzzle, flyer or gameplay code has passed.
- Desktop Pygame startup, SVG rasterization, visual playtesting, Pygbag build and browser execution remain unverified. The available execution environment did not have pygame-ce installed and could not clone the branch directly from GitHub.
- Do not mark browser or gameplay acceptance complete until the installed build has been run and checked.

## Run locally

From this directory:

~~~powershell
py -m pip install -e ".[test,web]"
py -m pytest
py main.py
~~~

Browser package:

~~~powershell
py -m pygbag .
~~~
