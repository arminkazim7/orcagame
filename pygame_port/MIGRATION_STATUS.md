# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 7 — original character/enemy sprites, interactive Coral Coast dives 1–3 and Coral Warden guardian  
**Reference implementation:** src/ JavaScript browser game  
**Migration branch:** feature/pygame-coral-warden

## Implemented

- [x] Separate Python package and project metadata.
- [x] Pygbag-compatible asynchronous application loop.
- [x] Keyboard action mapping for the primary player controls; F1/F2/F3 stage shortcuts.
- [x] Player, platform, projectile, walker, flyer, boss and boss-projectile data models.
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
- [x] Level 3 triggers the Coral Warden when the player reaches the authored boss arena.
- [x] Coral Warden easy/hard health (32 / 64), patrol, two health phases, source-tuned fire-lob volley, two projectiles in phase one and three in phase two, player collision and defeat animation.
- [x] Seedshots damage the Coral Warden and the Level 3 exit stays sealed until its defeat animation completes.
- [x] Original Coral Warden four-column × six-row SVG sprite sheet wired to idle/move/telegraph/attack/hurt/defeat animation rows, facing flip and a health/phase HUD.
- [x] F3 starts Coral Coast — Dive 3; F1 and F2 continue to start Dives 1 and 2.
- [x] Original Orca, Raccoon, Octopus, Fox, Walker, Flyer and Coral Warden art is wired to the Pygame renderer; no procedural blob replacement is drawn for these characters, enemies or this guardian.
- [x] Pytest coverage added for simulation, authored geometry, character/enemy/boss sprite structure, selection, walkers, flyers, puzzle sequences, pickups, hazards, recovery, boss phases/attacks/defeat and exit gating.

## Not yet ported

- [ ] Remaining 18 authored campaign level layouts and interactions.
- [ ] Other 13 regular enemy types' movement, attack, collision and encounter state machines; their original art and sprite-row selection are packaged.
- [ ] The other six campaign guardians, all seven empowered Echo guardians and final Convergence.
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
- A temporary headless validation copy of `bosses.py`, the shared player model and its focused tests passed: `python -m pytest -q tests/test_boss.py` — **8 passed**. This verifies the isolated Coral Warden simulation only; it is not a run of the committed full project suite.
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
