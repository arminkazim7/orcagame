# Python migration status

**Target:** Pygame Community Edition (pygame-ce) + Pygbag  
**Current slice:** 7 — original character/enemy/guardian artwork, three interactive Coral Coast dives and main-guardian combat foundation  
**Reference implementation:** `src/` JavaScript browser game  
**Migration branch:** `feature/pygame-port`

## Implemented

- [x] Separate Python package and project metadata; original JavaScript browser game remains unchanged.
- [x] Pygame CE desktop entry point and Pygbag-compatible asynchronous browser loop.
- [x] Keyboard action mapping and F1/F2/F3 shortcuts for Coral Coast Dives 1–3.
- [x] Player, platform, projectile, enemy and guardian models.
- [x] Source buoyant swimming acceleration, drag, directional current bonus, facing and fixed 1/60-second simulation steps.
- [x] Solid and one-way platform collision, lead camera and world-edge clamping.
- [x] Authored static geometry and collectible/checkpoint/badge metadata for Coral Coast Dives 1–3.
- [x] Original Orca, Raccoon, Octopus and Fox classic SVG sprite sheets; correct animation-row mapping, lazy loading, frame scaling/caching and facing flips.
- [x] Number-key character selection (1–4); selected character shown in the HUD. The player renderer no longer substitutes a procedural blob when source art fails; it displays an asset error.
- [x] All 15 original regular-enemy SVG sheets copied unchanged; shared 4 × 5 frame loader with per-enemy idle/move/telegraph/attack/hurt state selection.
- [x] Initial movement, attack and projectile implementations for all 15 regular enemy IDs, including patrol/hover, bites, charges, dashes, lunge, blink, ranged volleys and burst attacks.
- [x] Level 1: four authored reef walkers, six-device coral sequence, gate seal, current fields, optional seedshot shelf, seedshots, pickups, power-ups, one-hit protection, hazards, lives, checkpoint recovery and puzzle-gated exit.
- [x] Level 2: four authored reef flyers, ordered anemone puzzle, pearl-shell two-stop route, linked pressure plate, lantern unlock and current field.
- [x] Level 3: four-heart Heart of the Reef sequence, sonar reveal of the hidden echo shell, current field and puzzle-gated Coral Warden arena.
- [x] Original SVG sheets for all seven main campaign guardians, all seven empowered Echo guardians and the Primordial Convergence; shared six-row boss loader and animation state selection.
- [x] Main campaign guardian definitions, easy/hard health tuning, phase-two cadence, projectiles, and five attack families: fire-lob, ice-spread, dash-charge, radial-summon and teleport-barrage.
- [x] Level 3 Coral Warden encounter is wired into the game: source dimensions/health, patrol, fire-lob, health/phase display, damage, defeat animation and exit lock until the defeat animation finishes.
- [x] Source weak-point rule for Coral Warden: after all four hearts are restored, sonar exposes the core for 2,200 ms; shots are consumed but do not damage the boss while its core is shielded.
- [x] Regression tests added for simulation, authored geometry, sprite assets/state mapping, enemy spawning/attacks, puzzle sequencing, boss patterns, Level 3 boss gating and weak-point timing.

## Not yet ported

- [ ] Remaining 18 campaign levels and their authored layout/puzzle/environment interactions.
- [ ] Exact source-parity/tuning review of the 15 regular enemy movement and attack implementations; the first Python implementations exist, but are not yet runtime-verified against the full JavaScript encounter suite.
- [ ] Full integration of the remaining six campaign guardians into their corresponding campaign stages; the shared boss system and definitions exist, but only Coral Warden is currently attached to a playable Python stage.
- [ ] Seven empowered Echo boss rules and their seven distinct encounters.
- [ ] The Primordial Convergence finale and its combined multi-phase rules.
- [ ] Level 2 optional whistle-resonance crystal, glowfish-school cooperation/creature plate/cache and harmony duet/cache.
- [ ] Full pushable-object physics for the Level 2 pearl shell; current Python route moves it between authored stops using E.
- [ ] Remaining advanced puzzle/environment runtimes: light beams, pressure domes, bioluminescence, breath survival, gravity systems, companion systems, acoustic memory, shades, Tide Trials and other systems.
- [ ] Runtime Echo-rule implementations and the Convergence finale; all 15 guardian/finale SVG sheets are now packaged.
- [ ] All non-classic character palette variants, profile customization and character-specific victory effects.
- [ ] Local co-op with two players.
- [ ] Complete score/progression/unlock manager and campaign completion persistence.
- [ ] Validated save/load and migration of the existing save format.
- [ ] Full menus, character selection screen, world atlas, profile, recovery/victory screens, touch controls and accessibility.
- [ ] Synthesized music, adaptive motifs and complete sound-effect system.

## Verification record

- Tests have been added under `pygame_port/tests/` for the Python simulation, all original player/enemy/guardian artwork, Level 1–3 puzzle/runtime integration and boss combat.
- **The current committed pytest suite has not been run directly from this branch.** The new Level 4 tests are committed but unexecuted.
- The earlier 20-check temporary harness result covered the first migration slice only. It is not evidence that the later enemy, sprite, puzzle or boss code has passed.
- Desktop Pygame launch, actual SVG rasterization, visual playtesting, Pygbag packaging and browser execution remain unverified. The available execution environment did not have pygame-ce installed and could not clone the branch directly from GitHub.
- GitHub Actions has not been used for this migration.
- Keep gameplay/browser acceptance pending until the committed tests and both desktop/browser builds have actually been run.

## Run locally

From `pygame_port/`:

~~~powershell
py -m pip install -e ".[test,web]"
py -m pytest
py main.py
~~~

Keyboard shortcuts: `1–4` select character, `F1–F3` start Coral Coast Dives 1–3, `Q` pulses sonar, `E` interacts, `F` or `X` fires seedshots, and `Esc` quits.

Browser package:

~~~powershell
py -m pygbag .
~~~
