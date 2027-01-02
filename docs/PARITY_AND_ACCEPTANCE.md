# Parity audits, specifications and acceptance runbook

> Consolidated on 2026-12-20 from 5 documents. Every section keeps its original text (headings are one level deeper); the first line of each section names the file it came from. Earlier commits still contain the separate files.

> **Source of truth:** this is the single maintained record for Pygame parity findings, known implementation gaps, verification evidence and desktop/browser release acceptance. The superseded porting backlog and JavaScript-era acceptance checklist have been retired. Current mechanic specifications remain in `docs/level-design/MECHANICS.md`; this runbook records whether the integrated Pygame implementation has been verified and accepted.

## Consolidated behavioral reference boundary

The archived JavaScript implementation is not stored in this repository's current documentation tree. Direct comparison can be made from tag `javascript-final` (`1306e2fe8e000fe29eb590bc9ad8152f595253a5`). Pygame-facing implementation requirements belong in `AGENTS.md`, the relevant module and level docs, and this acceptance document.

Automated tests, desktop play and Pygbag/browser runtime acceptance are separate gates. Passing a unit or integration test never establishes visual parity, input feel, audio balance or browser compatibility.

## Contents

- [PP-7 — JavaScript/Pygame behavioural parity audit](#pp-7--javascriptpygame-behavioural-parity-audit) — `PP7_BEHAVIOURAL_PARITY_AUDIT.md`
- [PP-12 — Deep Sea Trench darkness and lantern lighting: specification](#pp-12--deep-sea-trench-darkness-and-lantern-lighting-specification) — `PP12_DARKNESS_LIGHTING_SPEC.md`
- [PP-13 — enemy and guardian rendering parity guards](#pp-13--enemy-and-guardian-rendering-parity-guards) — `PP13_RENDERING_PARITY.md`
- [PP-14 — presentation regression guards](#pp-14--presentation-regression-guards) — `PP14_PRESENTATION_PARITY.md`
- [PP-15 — Pygame runtime acceptance runbook](#pp-15--pygame-runtime-acceptance-runbook) — `PP15_RUNTIME_ACCEPTANCE.md`
- [Native level editor — implementation findings and acceptance](#native-level-editor--implementation-findings-and-acceptance)
- [Enemy runtime and development reference](#enemy-runtime-and-development-reference)
- [Proposed gameplay mechanics — design backlog](#proposed-gameplay-mechanics--design-backlog)

---

## PP-7 — JavaScript/Pygame behavioural parity audit

*Source: `PP7_BEHAVIOURAL_PARITY_AUDIT.md`*

Reviewed: 2026-12-18  
Reference branch: `main` at `ad1415e41138117ca58c8281594f763748e903dd`  
Scope: the active JavaScript runtime and authored source contracts versus the Pygame runtime. This is a static source/code audit; it is not desktop, browser, assistive-technology or full-playthrough acceptance.

### Outcome

The subsystem inventory separates confirmed parity, intentional platform differences and implementation deltas. The confirmed implementation deltas from the initial audit are addressed in merged PR #247, with the Player 2 interaction follow-up in merged PR #249. The latest uploaded full-suite report is green; desktop, browser and assistive-technology acceptance are still pending. This report distinguishes code changes from evidence of execution.

### Subsystem findings

| Subsystem | JavaScript reference | Pygame implementation reviewed | Audit result |
|---|---|---|---|
| Runtime and simulation | `src/main.js`, `src/game-config.js`, `src/player/OrcaPhysics.js` | `orca_game/app.py`, `game.py`, `physics.py`, `config.py` | Core 60 Hz fixed-step intent, 1/30 s player-step clamp, buoyant swim controls, acceleration/drag, facing, current-surf alignment and swept solid/one-way collision are represented. Pygame adds rotated one-way support. No further numeric movement delta was established by this static pass; real play comparison remains open. |
| Input and co-op | `src/input/controls.js`, `src/main.js` | `orca_game/controls.py`, `save_data.py`, `presentation.py` | **Resolved in PR #247:** Pygame defaults now use arrows, Enter (with keypad-enter and Slash aliases), keypad 0/decimal/multiply/add/subtract for the supported movement/combat/call actions. Existing v11 saves with untouched old Player 2 defaults migrate to the source-compatible layout; custom bindings are preserved. The source's Player 1 R/T and Player 2 keypad-divide/keypad-5 Norn's Shade controls are now dispatched by the game event loop. Pygame-only configurable independent bindings remain an extension; the two Shade controls are fixed source-compatible shortcuts rather than remappable InputState actions. |
| Player and character behaviour | `src/player/Orca.js`, `OrcaPhysics.js`, `OrcaAnimation.js`, `Projectiles.js`, `characterManifests.js` | `orca_game/models.py`, `physics.py`, `sprites.py`, `sprite_manifest.py`, `game.py` | The main swim/size/jump/power-up model and four character selection are present. This pass did not establish a further source-code delta for ordinary movement. Sprite-row timing, attack/hurt pose selection, shield visuals and projectile feel still require side-by-side visual/gameplay acceptance; sprite-sheet presence alone is not proof. |
| UI and accessibility | `src/ui/UIManager.js`, `src/ui/ui.css`, `src/ui/bindWorldEvents.js` | `orca_game/presentation.py`, `hud.py`, `journal.py`, `narration.py`, `world_map.py` | DOM screens are reimplemented as native Pygame screens, so pixel/layout identity is not expected. Pygame narration/Braille and native control calibration are intentional additions. Keyboard navigation, focus/order, high contrast, reduced motion, spoken Journal output and badge/Journal rendering still need desktop and supported assistive-technology acceptance. |
| Audio | `src/audio/AudioManager.js`, `src/audio/level-motifs.js` | `orca_game/audio.py` | **Resolved in PR #247:** Pygame now uses the exact JavaScript `gameplay`, seven campaign boss and Convergence 16-step note arrays, derives all seven Echo tracks with the source reorder/transposition rules, and schedules melody/bass on source half-beat timing with square/triangle voices and overlapping note channels. Campaign and Echo adaptive motifs now use the source required-device order, expected values, scale/rotation, BPM, solved-device overlay timing and completion cadence. The full authored SFX note sequences, six-note victory fanfare and positional sonar ping are ported with source offsets, durations, waveforms, intensity scaling, pan and music/effects gain staging. Orca pulse/whistle/contact calls now schedule the same note phrases, offsets, durations, pitch scaling and pan. The call controls and their audio are dispatched globally; puzzle-specific listener effects are capability-based and only run for puzzle runtimes exposing `emit_call` (currently Level 2 and custom levels). The JavaScript note table was corrected to define `B3`, `B5` and `D6`, which are referenced by the authored convergence and whistle patterns. |
| Puzzle and environment | `src/worlds/WorldSystem.js`, `PuzzleSystem.js`, `LightBeamSystem.js`, `BreathSystem.js`, `PressureDomeSystem.js`, `level-data.js`, `puzzle-data.js` | `orca_game/game.py`, `puzzle.py`, `level_*.py`, `light_beams.py`, `environment.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py` | PP-5 now guards authored data contracts (geometry, device IDs/states/sequences, school/companion contracts, light-network bindings and guardian tuning/phase records). This does not prove runtime equivalence. Pygame documents bounded purpose-built movable-object solvers rather than a general rigid-body solver, and The Surface is an intentional Pygame-only extension. Per-level interaction order, blocked paths, timers, recovery and exit gating still require source-linked runtime tests/playthroughs. |
| Progression | `src/progression/ProgressionManager.js`, `LifeManager.js`, `ScoreManager.js`, `CheckpointManager.js` | `orca_game/game.py`, `save_data.py`, `presentation.py` | Campaign clears, hard clears, lives, score, badges, Echo unlock and Convergence unlock are represented. This static pass found no new concrete progression mismatch to add beyond the persistence cases below. Unlock/clear/save round trips still need end-to-end acceptance. |
| Persistence and live import | `src/save/SaveManager.js`, `src/main.js` gameplay snapshot contract | `orca_game/save_data.py`, `resume_data.py`, `javascript_live_import.py`, `import_transaction.py` | Pygame has separate versioned progress and resume formats and maps a validated subset of JS SaveManager v1–v3 active-run state. The remaining unsupported/ambiguous cases are listed in `AGENTS.md`: unmatched school anchors and Echo phase IDs, predator/prey state outside its authored Level 2 adapter, and legacy hostile projectiles without source ownership when both guardian and enemy fire. These must remain explicit fallbacks, not be described as full save parity. Native Level 2 resume validation checks the complete predator/prey checkpoint against a fresh authored runtime before restoring any live game fields; invalid nested actor, relationship and hunt references are rejected before mutation. The JS standard snapshot omits Player 2 and RNG state; Pygame's partner reconstruction and deterministic derived RNG are documented compatibility choices. |
| Enemies and guardians | `src/enemies/index.js`, `entities.js`, `bosses.js`, `bonusBosses.js` | `orca_game/enemies.py`, `bosses.py`, `bonus_runtime.py`, `bonus/` | The 15 regular enemy types, seven campaign guardians, seven Echo rules and Convergence cycle have corresponding Pygame systems. This pass did not prove identical attack timing, collision windows, projectile trajectories, phase transitions or visual animation. Guardian and campaign playthroughs remain separate acceptance gates. |

### Resolved differences in PR #247

1. Source-authored base, boss, Echo-remix and Convergence music data and the half-beat scheduler are ported (merged PR #247).
2. Authored campaign/Echo adaptive motif data, device-value gating, overlay timing and completion cadences are ported (merged PR #247).
3. Multi-note Orca calls, note timing, pitch scaling and pan are ported; missing `B3`, `B5` and `D6` source constants are now defined (merged PR #247).
4. Player 2 defaults and key aliases match the JavaScript co-op actions; Player 1 R/T and Player 2 keypad-divide/keypad-5 shade controls are wired. The v11-to-v12 save migration updates only untouched old defaults and preserves user-customized bindings (merged PR #247).
5. Player 2's runtime default map now also matches the current save-schema keypad layout while retaining built-in `E`/right-Shift interaction and right-Ctrl shooting aliases. This resolved the custom-level interaction, companion ownership and Level 19 sigil-recording regressions (merged PR #249).

### Intentional differences — not parity defects

- Pygame-native menus and input APIs replace browser DOM and Web Audio APIs.
- Pygame screen-reader/Braille backends, key remapping and independently calibrated touch layouts extend the source feature set.
- The Surface is the documented Pygame-only Arctic traversal extension.
- Pygame's validated resume format is not a byte-for-byte copy of the JavaScript save format; its supported conversion boundary and fallbacks are documented in the port agent file.

### Verification and remaining acceptance

This review and follow-up implementation used source and Pygame code/documentation on GitHub. The latest uploaded full-suite report (`test-reports/REPORT.md`) was generated at **2026-12-18 11:35:56 UTC** against merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05` (PR #249) and records **1,645 passed, zero failures, zero errors and 8 skipped out of 1,653 tests**. This verifies the automated regression suite represented by that report; no separate GitHub Actions workflow result is recorded. No executable desktop/browser session or assistive-technology session has been executed as part of this review.

The following remain release gates, even after this static audit and green uploaded test report:

- Run `python -m compileall -q main.py orca_game tests` on the release-candidate commit and record its result.
- Play through Levels 1–21, all seven campaign guardians, Echo 1–7 and The Convergence.
- Verify desktop controls, co-op, audio, visual parity, accessibility and save/restore.
- Build and run Pygbag in a real browser; verify input, audio, layout, save/restore and accessibility there.
- Record exact commit, commands, results and any remaining differences in the port agent file and README.

**Completion rule:** the implementation changes in PR #247 and PR #249 are merged and the latest uploaded report is green, but this does not establish runtime equivalence. The Pygame port must not be called behaviourally equivalent or feature-complete until compile, desktop, browser and accessibility acceptance also have recorded evidence.

### Second pass — constants and data review (2026-12-18, `main` after PR #250)
Method: JavaScript values were extracted from `src/` (regex or by running the real module under Node 22) and compared with the Pygame values by script. Static comparison; no desktop playthrough.

| Area | Compared | Result |
|---|---|---|
| Game config and respawn | `game-config.js`: camera lead 0.36, world height 840, ground 480, fall margin 120, defeat score 250, level-start invulnerability 0.9 s, respawn 1.5 s/0.75 s freeze, void fall 1.1 s/0.6 s freeze, score-life threshold 10,000 | All match (`config.py`, `game.py`). Port `WORLD_WIDTH` (4,800) differs from the JS `worldWidth` (24,000) by design: each port level defines its own width. |
| Player physics | `OrcaPhysics.js`: move 250, accel 1,800, swim 230, swim accel 1,400, drag 8, step clamp 1/30, surf alignment ≥ 0.5 and clamp 1–1.4, exponential drag | All match (`physics.py`, `config.py`). |
| Damage and power-ups | `Orca.js`: hit invulnerability 1,100 ms, shield hit 650 ms, knockback (−230, −facing×110), Sea Berry size 1.4, Golden Krill size 1.8 and jump 1.35, Bubble Shell absorb | All match (`game.py`). |
| Difficulty presets | `difficulty.js`: speeds 55/45 and 80/65, projectile 230/300, fire-rate 1.0/0.7, count ×1.0/×1.5, contact damage 1/2 | All match (`enemies.py` `DIFFICULTY`). |
| Regular enemies | `entities.js`: size, hit points and speed multiplier of all 15 types, plus hover, patrol and cooldown constants for the aerial types and the shooter | All 15 match (`enemies.py`). |
| Campaign guardians | `bosses.js` `BOSS_DEFS`: world, size, easy health, walk speed, attack interval, pattern for all 7 | All match (`bosses.py`). |
| Echo guardians and Convergence | `bosses.js` bonus entries: world, size, health, walk speed, attack interval, pattern, rule | All 8 match (`bonus/data.py`, `bonus/bosses.py`); the port names the Convergence rule `convergence-cycle` internally. |
| Daily Tide Trials | Ran `generateDailyTideTrials` in Node for 2026-12-18, 2027-01-01 and 2026-02-28 (9 trials) | Seed, share code, realm and device IDs match for all 9 (`tide_trials.py`). |
| Menu/HUD/UI features | Pygame presentation and HUD requirements in `AGENTS.md` and `docs/PLAYER_GUIDE.md` | Differences below. |
| Progression records | `ProgressionManager.js` records | Difference below. |

#### Confirmed implementation differences (new)
1. **`GTA6` cheat name — resolved in PP-8.** Pygame now grants all campaign badges and access to every campaign node, the Echo campaign and The Convergence, persists `cheat_unlocked` in save v13 and imports JavaScript `cheatUnlocked`. Access does not fabricate campaign or Echo clears; Orcalord still requires genuine Hard clears.
2. **HUD next-life meter — resolved (PP-9).** `hud.py` computes points remaining and fractional progress to the next 10,000-point life; the score chip exposes the remaining-points text in its semantic label, and `renderer.py` draws the progress bar beneath the score. The bar resets after each awarded extra life. `tests/test_hud.py` covers the rendered bar at zero, partial, near-complete and post-award scores.
3. **Per-level best time — resolved in PP-10.** Pygame now stores the fastest finite non-negative completion time in seconds per campaign level, preserves older records without a time, round-trips the field in portable saves, and imports the minimum available JavaScript `bestTime` across Easy/Hard records.

#### Not re-derived in this pass
Attack timing, projectile trajectories and collision windows beyond the constants above, light and breath numerics, per-level authored geometry (covered by the PP-5 fixture where it exists) and all visual or audio output beyond the first pass remain a desktop comparison, not a static one.

### Third pass — attack logic, hazards and light (2026-12-19, `main` after PR #253)
Method as in the second pass (regex extraction, real JS modules under Node 22, script comparison). Static only; no desktop playthrough.

| Area | Compared | Result |
|---|---|---|
| Enemy attacks | `src/enemies/index.js`: electric ray, lionfish/lanternfish, bubble mine, frost wisp, shooter, piranha bite, swordfish/barracuda windups; projectile speed multipliers, radii and lifetimes; stomp bounce (-300), contact grace 0.6 s, stomp-from-above test | All 15 types match `enemies.py`. |
| Guardian patterns | `bosses.js` pattern code against `bosses.py` and `bonus/bosses.py` | Every pattern used by a definition matches; Convergence cycle constants match. JS patterns `tidal-surge`, `rune-barrage`, `whiteout`, `ragnarok-volley`, `void-pulse`, `thorn-ring` and `pressure-wave` are not used by any definition, so there is nothing to port. |
| Breath, pressure, shade | `BreathSystem`, pressure and shade constants: grace 5 s, damage interval 2.5 s, shade 8 s, sample 0.05 s, 1.5 s recovery invulnerability | Values match (JS milliseconds, port seconds). |
| Daily Tide Trials | Real `generateDailyTideTrials` run for 3 dates (9 trials) | Seed, share code, realm and device IDs match. |
| Rendering literals | Numeric-literal diff of enemy, boss and world-system modules | Only draw-code literals (alphas, sizes) are absent from the port. |

#### Confirmed implementation differences (new)
4. **Resolved in PP-11:** breath and pressure constructors and custom-level profile validation now enforce the source's minimum 1-second grace/damage intervals, positive refill/exposure/recovery rates, warning thresholds below capacity, and 32-pocket/12-dome caps. Geometry/identity checks and the JavaScript pressure recovery default are aligned; see `AGENTS.md`.
5. **Trench darkness and lantern mechanic — implemented (PP-12).** Pygame now applies the 0.72 ambient darkness layer on Levels 7–9, reserves two 184px player lanterns, adds 96px live seedshot-spore lights and the three source-authored level-specific scenery lights, caps the combined roster at 12, and cuts visibility windows using bounded rays occluded by active platforms. Deterministic headless tests cover all three source sets, co-op light reservation, the total cap, non-trench/dead-projectile behavior and platform occlusion. Desktop/browser visual acceptance and intensity tuning remain pending.

#### Not re-derived in this pass
`PuzzleSolver.js` wait limit (`maxWaitMs` 8000) and plate-width default, UI screen layouts, input handling details and all visual/audio comparison; these remain with the desktop/browser comparison in PP-7.

---

## PP-12 — Deep Sea Trench darkness and lantern lighting: specification

*Source: `PP12_DARKNESS_LIGHTING_SPEC.md`*

Moved verbatim from `AGENTS.md` on 2026-12-19. The work was implemented in PR #459 (see `renderer.py` and `environment.py`);
the text below was the work order, so "Port changes" is written in the future tense. Status and open acceptance are tracked
in `AGENTS.md` (package PP-12).

Self-contained specification (derived from `BioluminescenceSystem.js`, `levels.js` and `LevelRenderer.js`; the JavaScript source is not needed). Visual only: no gameplay, save or scoring effect. Applies to levels 7, 8 and 9 (Deep Sea Trench); every other level has no darkness.

**Level configuration (per level 7–9):** `enabled` true, `ambient_alpha` 0.72, `player_radius` 184, `spore_radius` 96, plus these authored sources (world coordinates; `x`, `y` = light centre, kind is a label only):

| Level | id | x | y | radius | kind |
|---|---|---|---|---|---|
| 7 | trench-glowfish-west | 520 | 300 | 138 | glowfish |
| 7 | trench-glowfish-east | 2360 | 270 | 152 | glowfish |
| 7 | trench-glow-sponge | 4210 | 250 | 116 | sponge |
| 8 | abyss-glowfish-west | 960 | 315 | 142 | glowfish |
| 8 | abyss-glow-crystal | 2300 | 300 | 126 | crystal |
| 8 | abyss-glow-sponge | 4200 | 250 | 118 | sponge |
| 9 | rift-glowfish-west | 1250 | 315 | 144 | glowfish |
| 9 | rift-glow-crystal | 2460 | 280 | 132 | crystal |
| 9 | rift-glowfish-east | 3830 | 300 | 148 | glowfish |

**Per-frame light list (order matters, hard caps):** `MAX_LIGHTS` 12, `MAX_PLAYER_LIGHTS` 2, `MAX_AUTHORED_LIGHTS` 8, `MAX_RADIUS` 280.
1. Up to two player lanterns: for each living player in order, centre = player centre (`x + w/2`, `y + h/2`), radius = `clamp(player_radius, 1, 280)` (fallback 176 when not finite), id `player-lantern-{n}`. Dead players give no light.
2. Authored sources in order, only finite `x`, `y`, `radius > 0`, at most 8, radius capped at 280.
3. Then spores: each live player seedshot projectile (kind `seedshot`, not consumed, alive) while the list is under 12; centre = projectile position, radius = `clamp(spore_radius, 1, 112)` (fallback 92).
Ambient alpha = `clamp(ambient_alpha, 0, 0.82)` (fallback 0.66 when not finite); if it is 0 or there are no lights, draw nothing. Light obstacles are the level platforms, keeping only those with finite `x, y, w, h`, `w > 0`, `h > 0` and `blocksLight != false`.

**Visibility polygon per light (`traceLightVisibility`):** radius `r = min(280, radius)`. Start with 32 evenly spaced angles `i/32 × 2π`. For every obstacle corner add three angles: the corner angle from the light, −0.0001 and +0.0001. Sort angles ascending. For each angle cast a ray from the light centre; its distance is `r`, reduced to the nearest hit among all obstacles (slab ray-rectangle test, epsilon 1e-6; a ray starting inside a rectangle, or hitting only at distance ≤ epsilon, counts as no hit). The polygon vertex is `centre + direction × distance`. Fewer than three vertices means the light is skipped.

**Drawing (after the world and entities, before the HUD):** a viewport-sized layer filled with `rgba(1, 7, 24, ambient_alpha)`. For each light that overlaps the screen (centre ± radius intersecting the viewport): clip to its visibility polygon (camera-offset), then erase a circular radial gradient from the centre to `radius` with alpha stops 1.0 at 0, 0.88 at 0.72 and 0.0 at 1.0 (erase, i.e. destination-out). Blit the layer over the frame. Finally outline every level hazard rectangle in `rgba(235, 246, 255, 0.24)` with a 2 px line so hazards stay faintly visible in the dark (shape, not colour, carries the cue). In Pygame, build the darkness layer as an `SRCALPHA` surface and erase with a per-light alpha mask (precompute the radial alpha table per radius; apply the polygon clip as a polygon mask), and keep the per-frame cost bounded by the 12-light cap.

**Port changes:** add a `bioluminescence` block (with the sources above) to the level data for levels 7–9 and to the PP-5 fixture; add the light list, visibility polygon and darkness draw as a visual-only module with unit tests for the light caps and ordering, radius and ambient clamps, ray/rectangle visibility (a platform blocks light behind it; `blocksLight: false` does not) and an unchanged game state hash with darkness on or off. The existing decoration glows in `environment.py` remain for decoration kinds only and must not replace the darkness mask.

---

## PP-13 — enemy and guardian rendering parity guards

*Source: `PP13_RENDERING_PARITY.md`*

### Scope

PP-13 hardens the Pygame rendering contract against the JavaScript reference
without changing authored artwork or gameplay. The reference state machines are
`src/enemies/EnemySprites.js`, `src/enemies/BossSprites.js`, and
`src/enemies/bossManifests.js`.

### Covered contracts

- All regular-enemy special attack state mappings: telegraph, attack, hurt,
  shooter wind-up and bubble-mine burst rows.
- World hue tint boundaries for all seven three-level campaign worlds and the
  hard-mode saturation/contrast composition.
- Guardian attack animation's state-local timer, phase-two interval, hurt
  priority and defeat animation timing.
- Stable sprite identities for all seven Echo guardians and the Convergence
  guardian.

The implementation already contains the corresponding sprite loaders and
state-selection logic; this change adds focused regression tests for the
source-equivalent rendering contracts rather than duplicating that logic.

### Acceptance

Run from the repository root:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_rendering_parity.py tests/test_enemy_sprites.py tests/test_boss_sprites.py
python -m compileall -q main.py orca_game tests
```

These checks have not yet been executed in the GitHub-only editing environment.
Desktop play and Pygbag/browser visual acceptance remain separate gates.

---

## PP-14 — presentation regression guards

*Source: `PP14_PRESENTATION_PARITY.md`*

### Scope

PP-14 adds focused automated guards for two existing presentation risk areas:
the 21-item campaign Badge Collection and the 22-entry Expedition Journal.
It checks that displayed discovery/earned counts are derived from valid stable
IDs and that both screens render at common desktop and browser canvas sizes.

This package does not claim that visual acceptance has passed. Pixel-level
appearance, text legibility and accessibility still require desktop and browser
review.

### Acceptance

Run from the repository root:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_presentation_parity.py tests/test_badges_collection.py tests/test_journal.py
python -m compileall -q main.py orca_game tests
```

The GitHub-only editing environment cannot execute these commands.

---

## PP-15 — Pygame runtime acceptance runbook

*Source: `PP15_RUNTIME_ACCEPTANCE.md`*

### Purpose

PP-15 does not claim another gameplay feature. It makes the remaining release
acceptance work repeatable and records evidence against one exact commit.
Automated pytest coverage, Pygbag packaging, desktop play, browser behavior,
visual parity and assistive-technology checks are separate gates.

### 1. Automated baseline

From the repository root, on the candidate commit:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q -rA
python -m compileall -q main.py orca_game tests
```

For source-data parity, run the repository workflow's fixture export before
pytest:

```bash
node --experimental-default-type=module tools/export-puzzle-data-parity.mjs > tests/fixtures/puzzle-data-parity.json
```

Record the commit SHA, Python/pygame-ce versions, test totals, skips and any
failure details. A historical report is not evidence for a newer commit.

### 2. Pygbag packaging smoke build

The Pygame GitHub Actions workflow builds the browser package on every matching
push and pull request:

```bash
python -m pip install -e ".[web]"
python -m pygbag --build .
```

The `pygame-pygbag-build` artifact contains `build/web/`. A successful package
build checks packaging only; it does not replace opening the game in a real
browser and exercising its controls, audio, persistence and rendering.

### 3. Desktop acceptance

Run `python main.py` from this directory. Record OS, display resolution,
windowed/fullscreen mode and input devices. At minimum:

- [ ] Title, profile, options, controls and accessibility settings.
- [ ] Start, pause, resume, restart and return-to-title flows.
- [ ] Campaign Levels 1–21, including puzzle completion and guardian defeat.
- [ ] Echo 1–7 and The Convergence, including unlock and victory flows.
- [ ] Local co-op: both players' movement, interactions, damage, recovery and
      shared progression.
- [ ] Audio, captions, Sound Radar and mute/volume settings.
- [ ] Save/restore, portable import/export and interrupted-run resume.
- [ ] Journal and Badge Collection at supported window sizes.
- [ ] Deep Sea Trench darkness and lantern visibility; check platform occlusion.
- [ ] Previously reported coral layering, Level 4 mirror interaction,
      Journal icon overlap and badge-count behavior.

For each failure, capture the level/screen, reproduction steps, expected source
behavior, actual Pygame behavior and a screenshot or short recording.

### 4. Pygbag/browser acceptance

From this directory:

```bash
python -m pygbag .
```

The normal browser URL launches the game. Open the same URL with
`?editor=1` (for example, `http://localhost:8000/?editor=1`) to launch the
standalone level editor. The editor uses a cooperative asynchronous frame loop;
a synchronous desktop loop would block browser rendering and input dispatch.

Record browser name/version, OS, viewport size and the exact candidate SHA.
For the editor route, verify:

- [ ] The editor opens from `?editor=1`; the normal URL still opens the game.
- [ ] Palette selection, canvas placement, pointer drag/resize and keyboard
      shortcuts respond without a frozen page.
- [ ] Browser resize keeps the canvas, palette and inspector usable.
- [ ] Create, validate, save, reload and play-test a custom level; Esc returns
      to the editor with its document and view intact.
- [ ] Browser console has no uncaught runtime errors.

Then repeat the desktop gameplay flows above in the browser, with particular
attention to keyboard focus, pointer/touch input, audio activation policies,
resize behavior, save persistence and loading/reload behavior. Confirm the
browser console has no uncaught runtime errors. Automated query-routing and
cooperative-loop tests do not replace this manual browser session.

### 5. Visual and accessibility review

Compare the same scenes and states in the JavaScript reference and Pygame port.
Review player/enemy/guardian animation, attack telegraphs, damage/defeat states,
world palettes, HUD, Journal, badges, darkness and light occlusion.

Check keyboard-only navigation, focus/selection feedback, narration/captions,
large text, high contrast and reduced motion. Record the assistive technology
and platform used; do not mark a check complete solely because a setting exists.

### 6. Evidence record

Copy this template into the PR or release report:

| Field | Result |
|---|---|
| Candidate commit SHA | |
| Date and tester | |
| Python / pygame-ce | |
| OS / desktop resolution | |
| Browser / version / viewport | |
| Automated pytest totals and skips | |
| Compile check | |
| Pygbag packaging build | |
| Desktop campaign / Echo / Convergence | |
| Desktop co-op / audio / save-restore | |
| Pygbag build and browser flows | |
| Visual parity findings | |
| Accessibility findings | |
| Defects / follow-up issue links | |

Use **pass**, **fail**, or **not run** for each gate. Keep unknown or
unexecuted items explicitly pending; do not infer acceptance from unit tests.


---

## Native level editor — implementation findings and acceptance

*Consolidated from the 2026-12-20 native editor gap audit. This section is the maintained status record; it is not a claim that the editor has passed manual acceptance.*

### Scope and implementation status

The native Pygame custom-level editor is assessed against the custom-level runtime schema and its documented authoring requirements. The findings below distinguish implemented authoring behavior from evidence still required on real desktop and browser builds.

**Closed implementation findings (retain regression coverage):**

- **Native light-obstacle authoring:** standalone rectangles in `light_network.obstacles` are represented as native canvas objects. The Mechanics palette exposes the Light obstacle tool; standalone obstacles participate in canvas rendering, bounds/hit-testing, selection, layer listing, keyboard traversal, drag/nudge, resize, copy/paste, deletion and per-object inspection. Object-linked blockers retain their `object_id` relationship and must not be duplicated as standalone rectangles.
- **Light-prism pointer dragging:** the focused regression path dispatches pointer down, pointer motion and release, then checks the expected world-coordinate change and document validity. Keep this distinct from keyboard nudge, inspector and deletion coverage.
- **Editor object and interaction coverage:** preserve regression tests for companion occupancy plates, predator/prey hunt occluders, keyboard selection order, start/exit anchor selection, context-menu invocation, layer listing/scrolling, Select All, light-prism editing and light-network effect handling.
- **Pygame lifecycle ownership:** closing a headless editor must not shut down shared Pygame state; only an editor instance that created/owns the window may perform global shutdown.

These are implementation findings from the audit, not a fresh execution result. Confirm the focused tests on the candidate commit before treating them as currently passing.

### Open implementation verification and release gates

| ID | Status | Required evidence |
|---|---|---|
| E-01 | **Open — automated verification** | Run the focused native editor tests and the complete pytest suite on the exact candidate SHA. Publish the command, Python/pygame-ce versions, totals, skips, failures and report timestamp. |
| E-02 | **Open — desktop acceptance** | Exercise the editor interactively on supported Windows, macOS and Linux environments. Record OS, display, input devices, date, tester and result. |
| E-03 | **Open — browser acceptance** | Open the Pygbag editor route with `?editor=1`; verify palette selection, placement, pointer drag/resize, keyboard shortcuts, resize, create/validate/save/reload/play-test and return-to-editor behavior. Record browser/version, viewport, candidate SHA and console errors. |
| E-04 | **Open — HiDPI and resizing** | Verify coordinate mapping, canvas hit targets, palette and inspector usability at HiDPI/display scaling settings and after real window resizing. |
| E-05 | **Open — accessibility** | Perform keyboard-only authoring and test screen-reader/Braille output with actual assistive technology. Record the platform and assistive-technology versions; configuration presence alone is not acceptance. |
| E-06 | **Open — governance** | Verify whether main branch protection or repository rulesets require the full-suite and editor-acceptance checks. Record the actual policy; workflow triggers alone do not prove required merge gates. |

The editor audit cited a historical uploaded report of 1,778 tests (1,753 passed, 16 failed, 9 skipped) from before the subsequent editor fixes. That report is stale and must not be used as evidence for the current branch. No fresh full-suite result, live desktop/browser session, HiDPI review or assistive-technology acceptance is established by the audit itself.

### Focused verification commands

Run from the repository root:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_editor_native_profile_authoring.py
python -m compileall -q main.py orca_game tests
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q -rA
python -m pygbag --build .
```

Record actual results against the exact commit. The headless suite and package build do not replace the manual desktop, browser, visual or accessibility gates. For the browser editor, also follow the editor-specific checklist in [Pygame runtime acceptance](#pp-15--pygame-runtime-acceptance-runbook).

### Evidence record

For each completed editor gate, record:

| Field | Result |
|---|---|
| Candidate commit SHA | |
| Date and tester | |
| OS / display / scaling | |
| Python / pygame-ce | |
| Focused editor tests | |
| Full pytest totals and skips | |
| Pygbag build | |
| Browser / version / viewport | |
| Pointer, keyboard and resize behavior | |
| Keyboard-only / assistive technology | |
| Defects / follow-up links | |

Use **pass**, **fail** or **not run**. Leave unobserved checks pending. Do not infer desktop/browser acceptance from headless tests or packaging success.


---

## Proposed gameplay mechanics — design backlog

*Design backlog. Tide-memory pools now have an initial reusable implementation in PR #546; the other six remain proposals. Implementation does not equal acceptance: focused tests, playtesting and save/resume verification remain required.*

The campaign's strongest identity comes from readable underwater cause-and-effect: observe a natural or mechanical signal, change the environment, then use the resulting route or opening. New mechanics should extend that language rather than introduce unrelated combat verbs, opaque timing or inventory-heavy crafting. Each proposal has a distinct player-facing verb and a natural home in an existing realm.

### 1. Tide-memory pools — initial implementation in PR #546

**Home:** Coral Coast and Sunken Ruins; later combinations in Echo Trials.

Shallow basins slowly fill and drain between two clearly marked waterlines. The player redirects a nearby sluice or activates a tide bell to pause the basin at its current level for a short interval. Water height changes which low tunnels are swim-through, which floating relics reach a ledge, and whether a shell switch is submerged or exposed. A pair of basins can be coupled so changing one causes the other to move in the opposite direction.

- **Puzzle rhythm:** observe the tide marks, route water into the correct basin, then cross while the level is held. Later stages combine two basins with a current gate.
- **Why it fits:** makes water itself a puzzle object and gives the coast/ruins a distinct identity without turning swimming into a platforming penalty.
- **Fairness rules:** water changes must be slow and previewed; never drown or damage the Orca, trap the player behind an irreversible waterline, or silently move a required object out of reach. A reset valve restores authored starting levels.
- **Initial implementation:** the native editor now places tide-pool volumes using the existing bounded water-volume runtime. A shared sluice moves alternating pools in opposite directions; a shared tide-memory bell pauses the current waterlines. The water surface is rendered and applies bounded buoyancy/drag. Pool and device data round-trip through the custom-level format.
- **Remaining design work:** add an authored reset control, explicit min/max/initial level inspector controls, visual connection lines and a timed hold option. The current bell is a toggle hold; the sluice-off state returns pools to their authored closed waterlines.
- **State and tests:** puzzle-device states are part of the existing validated puzzle snapshot; pool surface positions currently ease back to their authored state after resume rather than serializing mid-transition. Tests cover coupled exchange, hold behavior, bounds validation, editor placement and custom-level round-trip. Add explicit mid-transition resume and reset acceptance before treating the mechanic as complete.

### 2. Sonar call-and-response — tune an echo, not just reveal it

**Home:** Deep Sea Trench and Echo Caverns.

Certain hollow structures return a distinct rhythm when pinged. The player listens to a short, fixed sequence of echo pulses and answers by pinging marked resonators in the same rhythm, with a different resonator representing each pitch band. A correct phrase opens a passage or briefly quiets a hostile environmental pulse; an incorrect phrase gives soft, non-damaging feedback and resets the phrase.

- **Puzzle rhythm:** scan the chamber, identify the resonator order from the returning echo, then reproduce it while navigating the arena. Later puzzles layer a moving echo source or a second phrase.
- **Why it fits:** extends the existing sonar/echo vocabulary into an active skill and rewards listening and observation rather than adding another key-heavy interaction.
- **Fairness rules:** show the phrase visually as expanding rings and provide optional narration/Braille or replay; no pitch-only or audio-only solution. Use a fixed tempo with a generous input window and no failure damage.
- **Editor needs:** echo source plus ordered resonator IDs, phrase pattern, tempo and reset behavior; provide a test-play button that previews the sequence.
- **State and tests:** persist solved state and current phrase index only when the level supports mid-puzzle resume; test correct/incorrect order, replay, timeout, muted-audio visual equivalence and deterministic timing.

### 3. Cleaner-fish partnerships — recruit a living helper

**Home:** Kelp Forest and Coral Coast.

A small cleaner-fish school gathers near marked reef stations. The player guides the school through a safe route by opening plant curtains or redirecting a gentle current. When the school reaches a large creature or algae-covered device, it clears the obstruction, revealing a switch, opening a passage or exposing a clue. The school is an environmental helper, not a collectible or combat pet.

- **Puzzle rhythm:** discover the school, make a safe corridor, then lead it to one of two possible stations. The chosen station determines which branch of the level opens.
- **Why it fits:** brings the campaign's ecosystem theme to life and creates a calm alternative to object pushing and beam alignment.
- **Fairness rules:** helpers never take damage, become enemy targets or block the player; they wait safely if separated and return to a visible home point. The mechanic must not depend on precise escort positioning.
- **Editor needs:** cleaner-school spawn/roster, home point, route nodes, target station IDs, corridor/current requirements and completion effect; show route direction and target links.
- **State and tests:** save school position/state and selected target with bounded validation; test interruption, respawn, route blockage, recovery-to-home and resume round-trip.

### 4. Living reef growth — cultivate a temporary route

**Home:** Coral Coast and Kelp Forest.

Seedshot can already grow temporary shelves. This proposal develops that readable action into a small set of authored growth forms: a fan coral that catches a current, a bridge coral that spans two marked anchors, or a filter bloom that clears silt from a beam. Each seed has a visible compatible anchor and grows only when the local current/light condition is right. Growth is temporary but lasts long enough to complete the intended route.

- **Puzzle rhythm:** find the seed and its matching anchor, prepare the current or light condition, then plant and use the resulting structure. Later stages ask the player to choose which of two anchors to grow.
- **Why it fits:** turns the game's botanical identity into environmental problem-solving and connects directly to the existing seedshot and flora art.
- **Fairness rules:** only authored anchors accept growth; the preview silhouette shows the final shape; growth never seals the only exit or damages actors. A seed can be replanted after a short cooldown.
- **Editor needs:** growth anchor with accepted growth type, prerequisite tags, lifetime, collision profile and optional current/beam binding; show the projected growth footprint and overlap warnings.
- **State and tests:** serialize active growth type, anchor ID and remaining lifetime; test invalid anchors, obstruction, expiry, replant, checkpoint reset and save/load.

### 5. Thermal lift columns — ride a predictable updraft

**Home:** Hadal Depths, with a late-game Arctic contrast.

Black-smoker vents emit a repeating warm updraft that gently lifts the Orca and lightweight puzzle objects. A nearby baffle rotates the plume between two marked lanes, while a regulator switches between a broad weak lift and a narrow strong lift. The vent cycle is telegraphed by chimney glow and bubbles; it should feel like reading a current, not dodging a hazard.

- **Puzzle rhythm:** observe the vent's pulse, route the updraft to raise a buoyant weight or reach a high shelf, then lock the baffle before the plume shifts. Later levels combine two vents with offset cycles.
- **Why it fits:** gives the hadal realm a signature traversal texture and makes its machinery and thermal scenery mechanically meaningful.
- **Fairness rules:** lift is gradual, capped and never launches the player into unavoidable hazards. A safe resting pocket is always available; cycle timing is indicated visually and sonically.
- **Editor needs:** thermal vent with lane vectors, force cap, cycle durations/phase, affected actor tags and baffle link; display force direction and affected area.
- **State and tests:** persist phase and baffle orientation if they affect a checkpointed puzzle; test force bounds, actor filtering, pause/resume determinism and safe exits.

### 6. Pressure harmonics — balance a chamber by listening and observing

**Home:** Hadal Depths and Sunken Ruins.

A sealed chamber has two or three pressure diaphragms that pulse at different rates. Activating valves changes each diaphragm's phase or strength. When their pulses align within a visible tolerance window, the chamber equalizes and releases a lock or moves a heavy door. The player solves the rhythm by watching pressure rings and matching the beat, not by surviving damaging pressure spikes.

- **Puzzle rhythm:** inspect the pulse indicators, adjust one valve at a time, and find a stable overlap. Later variants introduce a movable baffle that delays one pulse.
- **Why it fits:** builds on existing pressure stations and vent rhythms, but changes the task from finding a valve sequence to understanding interacting cycles.
- **Fairness rules:** no crushing damage or invisible timing; show phase markers, allow pausing the mechanism, and make the stable solution reproducible rather than frame-perfect.
- **Editor needs:** pressure-harmonic group with member IDs, target phase tolerance, valve effects, optional baffle delay and solved output; draw a compact phase preview in the inspector.
- **State and tests:** persist valve settings and phase only if phase is gameplay-relevant after resume; test phase wraparound, tolerance boundaries, pause, reset and deterministic solve conditions.

### 7. World-root resonance — connect living anchors across a space

**Home:** Nordic Realms, especially Roots of Yggdrasil and Ragnarok Sanctum.

Root anchors carry a faint pulse through visible root strands. The player activates a source anchor, then routes its pulse through branch nodes by rotating root forks or changing rune polarity. A pulse reaching the correct cradle awakens a dormant platform, mirror or gravity anchor. Unlike a conventional wire puzzle, the root network can have a limited number of simultaneous pulses, so the player chooses which branch to energize first.

- **Puzzle rhythm:** reveal the network with sonar, trace the visible pulse path, rotate one or more forks, then send the pulse to the target. Later stages combine a root network with attract/repel routing.
- **Why it fits:** gives the Nordic realm's World Tree a coherent capstone mechanic and ties existing runes, root weights, mirrors and sonar into one readable system.
- **Fairness rules:** every valid route is visible when scanned; pulses travel slowly enough to follow; wrong branches simply fade and reset without damage. Do not require memorizing hidden node order.
- **Editor needs:** root-network graph with stable node/edge IDs, source, target, fork orientation, pulse budget, sonar reveal flag and completion effect; visualize the graph and reject dangling or duplicate links.
- **State and tests:** save fork orientations and activated nodes with strict graph validation; test disconnected graphs, cycles, pulse-budget limits, reset, co-op simultaneous input and save/load.

### Prototype and acceptance order

These concepts should be prototyped one at a time, each in a small optional or low-risk test chamber before being used in a required campaign route. A useful first slice is **Thermal lift columns** or **Tide-memory pools** because each can reuse an existing environmental system and be evaluated with a compact deterministic test.

For every prototype:

1. Confirm the mechanic does not duplicate an existing device under a new name; compare against the level-design mechanic specifications and archived source where parity is relevant.
2. Define stable IDs, editor authoring, validation, reset/checkpoint behavior, save/resume impact and co-op ownership before campaign integration.
3. Add headless tests for the successful route, blocked route, invalid authoring, reset and resume cases.
4. Verify that every required clue has visual and non-audio equivalents, with narration/Braille support where applicable.
5. Playtest on desktop and Pygbag/browser; record accessibility, visual clarity, tuning and performance evidence separately.
6. Only move a proposal out of this backlog after implementation and acceptance evidence exist. Do not count a design note as a shipped feature.

## Enemy runtime and development reference

*Consolidated from `docs/ENEMIES.md`. The player-facing enemy names, descriptions and first-eligible campaign levels remain in the root [README enemy guide](../README.md#enemies-and-guardians). This section is the maintained developer and acceptance reference; avoid recreating a separate enemy roster.*

### Encounter selection and runtime contract

The game has 15 regular enemy types and 15 registered boss encounters: seven campaign guardians, seven Echo variants and the finale. Regular enemies share contact damage, stomp defeat, projectile-hit handling and difficulty scaling; fish add species-specific movement or attacks.

Enemy selection is probability-weighted and level-gated. A type's first-eligible level means it may enter the spawn pool from that level onward; it does not guarantee every encounter will include it. Hard difficulty increases enemy count and speed and uses the configured faster attack-rate scale.

Pygame enemies and guardians use `orca_game/enemies.py`, `orca_game/bosses.py`, `orca_game/bonus/` and the shared sprite manifests/loaders. Regular encounters must support nearest-diver targeting in co-op, stomp/contact/projectile damage, easy/hard tuning and validated resume snapshots. Campaign guardian implementations must preserve source IDs, health scaling, phase timing, weakness windows and defeat lifecycle. Echo and Convergence encounters use their dedicated bonus rule engines and must keep rule-specific timers, markers and private state separate from source campaign boss state.

### Save/load contract

Enemy snapshots are plain data and must retain the type-specific AI state needed to resume behavior:

- **Clownfish:** zigzag timer.
- **Piranha:** bite cooldown/state/timer and bite velocity.
- **Swordfish:** charge cooldown/state/timer, velocity, range and target coordinates.
- **Lionfish:** spine cooldown/timer/range.
- **Lanternfish:** lure cooldown/timer/range.
- **Barracuda:** chase cooldown/state/timer, velocity, range and target coordinates.

When adding an enemy type, update the complete implementation and verification path together:

1. `orca_game/enemies.py` — entity factory, dimensions, health, movement, attack state and palette.
2. `orca_game/enemy_sprites.py` — state-to-row mapping and sprite loading.
3. `orca_game/save_data.py` and `orca_game/resume_data.py` — migration and resume validation for any new runtime state.
4. `tests/test_enemies.py`, `tests/test_enemy_encounters.py` and relevant sprite tests — spawn eligibility, behavior, save/restore validation and rendering coverage.
5. The player-facing roster and first-eligible-level table in the root `README.md`.

### Focused verification

Run focused headless tests from the repository root:

```sh
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest tests/test_enemies.py tests/test_enemy_encounters.py tests/test_enemy_sprites.py tests/test_enemy_sprite_loading.py
python -m compileall -q main.py orca_game tests
```

These tests verify Pygame enemy behavior and sprite contracts. Visual balancing and desktop/Pygbag browser playtesting remain separate acceptance checks. Record results against the exact candidate commit; a passing headless test run does not establish visual parity or browser acceptance.


## Fourth pass — merged runtime lifecycle and validation fixes (2026-12-21)

Scope: merged PRs #548–#556 and #558–#560. PR #557 was closed without merge; its intended moving-platform reset was reapplied and merged through replacement PR #558. This is a source-contract/documentation update, not a claim of test execution or desktop/browser acceptance.

| Area | Merged contract |
|---|---|
| Typed custom puzzle gates | Movable-object locks, custom water-volume gates/hold conditions and pressure emitters compare expected state by both value and type. Boolean `True` is not interchangeable with integer `1`. Pressure emitters may consume optical receiver state directly. |
| Co-op and input lifecycle | Entering gameplay options releases both divers' controls and clears touch/mouse-held actions. Menu-origin keydown events are not forwarded into a game started by that same event. Partner anchor interactions maintain their own held-edge state. |
| Checkpoint recovery | Custom smoker hazard phase/pulse/thermal state resets; custom walker enemies return to authored initial snapshots and projectiles are cleared; custom moving platforms return to authored positions with zero motion and associated water surfaces return to authored levels. |
| Campaign pickup placement | Hazard clearance is based on actual vertical overlap with the pickup, preventing unrelated overhead hazards from forcing horizontal relocation while preserving clearance for intersecting hazards. |
| Tide Trial persistence | Tide Trial record keys are checked as real calendar dates, not only regex-shaped strings. Invalid dates are rejected and valid leap days are accepted. |

### Regression coverage added with these changes

- Strict typed matching for custom movable-object gates, water volumes and pressure emitters, including optical receiver state references.
- Co-op option-screen input release, menu-to-game key routing and partner anchor interaction edge tracking.
- Smoker reset, custom enemy encounter reset, and moving-platform/water checkpoint reset.
- Campaign pickup placement around overhead and floor-overlapping hazards.
- Tide record invalid-date and leap-day validation.

The PRs added or updated automated regression tests, but tests were not run as part of this implementation/documentation sequence. The existing release gates remain: execute the relevant tests on the candidate commit, then separately perform desktop, browser, co-op and accessibility acceptance.


## Fifth pass — seasonal audio, pickup safety and renderer allocation (2026-12-28)

Scope: merged PRs #562–#564. This records the implementation contracts and verification boundary; it does not claim that tests, Windows profiling or desktop/browser acceptance were performed.

| Area | Merged contract |
|---|---|
| Seasonal soundtrack | An original synthesized, bell-forward Christmas track is selected automatically from December 24 through December 31 inclusive, using the local calendar date. The seasonal selection remains active across campaign and boss music changes; normal soundtrack selection resumes outside the date window. |
| Pickup hazard clearance | The candidate-platform hazard-height checks in `_nearest_floor_support()` now use the current `platform` candidate rather than `support`, which is assigned only after candidate selection. This removes a possible unbound-name failure while evaluating hazards. |
| Renderer allocation | Pygame font instances are cached by pixel size and reused by the renderer's HUD and Level 6 boss-status paths. Font sizes and intended visual output are unchanged. This is a targeted reduction in repeated object construction, not a measured frame-time improvement. |

### Verification boundary

- PR #562 added date-window and seasonal-override regression coverage; tests were not run during implementation.
- PR #563 relies on existing campaign pickup tests for hazards outside and inside the pickup vertical band; tests were not run during implementation.
- PR #564 changed renderer font reuse only; tests and Windows runtime profiling were not run.
- Run focused tests and the full suite on the exact candidate commit. Separately profile representative busy scenes on Windows and complete desktop/browser visual acceptance before claiming a performance improvement.


### Foundation review follow-up — Level Six width and pickup clearance (2026-12-29)

- **WLD-004:** The archived JavaScript base catalogue uses the regular 4,800 px world extent, but the current Pygame Level Six sanctuary implementation deliberately authors five separated floor sections through x=8,200 and puzzle devices in that expanded arena. The expansion is retained as a Pygame implementation choice rather than misrepresented as archived layout parity. `tests/test_campaign.py` fixes the 8,200 px extent and exit bounds as an explicit runtime contract. The archived base geometry remains the source reference; Level Six's expanded runtime geometry is a documented divergence.
- **WLD-006:** Badge placement now uses the same hazard-aware floor-support search as other pickups. All non-pearl pickups, including Double Shot, require at least 12 px of horizontal clearance from hazards that overlap their vertical band. Pearl clam placement remains authored by the source runtime and is excluded from this floor-placement rule.


## Sixth pass — full two-week merged implementation reconciliation (2026-12-18–2027-01-01)

Scope: merged PRs #455–#659. This pass broadens the previous December 30–January 1 synchronization to include live-save import, HUD/environment parity, editor/browser behavior, campaign and custom-level contracts, co-op, standalone Boss Mode, game-core decomposition and boss assets. It is a requirements inventory, not an assertion that all automated or manual acceptance gates passed.

| Area | Merged contract to preserve |
|---|---|
| Live-save and resume | Echo 3/6 phase timers restore only after phase/cursor/period validation. Hostile projectiles retain validated enemy/guardian owner identity; legacy ambiguous ownership must not be guessed. Level 2 ecosystem checkpoints validate against the authored runtime before restore. |
| Campaign and difficulty | The canonical catalogue owns seven regular worlds/21 levels. Explorer is peaceful but retains puzzle/guardian progression. Easy/Hard/Explorer clears are distinguished in presentation and persistence. Level 6's expanded 8,200 px sanctuary is a documented Pygame divergence. |
| Custom levels and editor | Typed device states compare both type and value; pressure emitter state is per-emitter and cooldown bursts are queued/cancelled deterministically. Tide-memory pools are editable, bounded and save/load validated. Editor placement, dragging, keyboard traversal and browser async-loop contracts are regression guarded. |
| Game core and mode boundaries | Tide Trials must not instantiate campaign systems from reused realm numbers. Campaign puzzle update/objective/completion dispatch uses explicit runtime registries/capabilities. Extracted simulation phases retain call order and environment transitions validate before commit. |
| Co-op and accessibility | Input release covers both divers and touch/mouse states; menu key events do not leak into gameplay; both divers receive sonar feedback and HUD air from the shared breath system. Screen-reader narration is rebuilt only when its relevant state signature changes. |
| Boss Mode | Standard guardians, alternate variants and Primordial Convergence are independently selectable. Defeat state is persisted by validated roster ID but does not award campaign clears, badges or campaign resume progress. |
| Presentation/audio | Next-life progress uses the shared score threshold; trench lighting uses authored bounded profiles and occlusion; seasonal music runs December 24–31 local time. Font caching is an allocation optimization only until measured profiling demonstrates a frame-time gain. |
| Boss assets | Atlas grid is per asset; proportional slicing preserves all pixels; previews/drawing preserve source aspect ratio; ambiguous PNG discovery fails rather than selecting arbitrarily. SVG fallback remains available when no PNG exists. |

### Merged PR coverage index

- #455–#456: Echo phase-timer and hostile-projectile ownership live-import adapters.
- #457–#464: next-life HUD, trench lighting, rendering/presentation guards, acceptance runbook, Pygbag packaging CI and browser editor support.
- #465–#547: report-driven fixes and authored campaign/editor/content work, including all-campaign editor smoke coverage, Explorer, Tide-memory pools and difficulty-specific world-map clears.
- #548–#560: strict typed puzzle gates, co-op/input lifecycle, checkpoint resets, Tide Trial date validation and pickup hazard clearance.
- #561–#565: requirements consolidation, seasonal audio, pickup correction, font cache and docs index.
- #566–#579: guardian PNG coverage, test-report fixes, editor interaction corrections and campaign catalogue/floor/pickup validation.
- #580–#611: game-core correctness and puzzle capability dispatch; GAM-001 closed in #611.
- #612–#623: game initialization/simulation/environment-transition decomposition; GAM-014 closed in #623.
- #624–#629: standalone Boss Mode and alternate guardian rasterization workflow.
- #630–#644: app/save/control/narration fixes and completed AppController extraction.
- #645–#648: regression corrections and Level 13 shared-breath restoration.
- #649–#653: canonical campaign atlas and benchmark gate.
- #654–#658: boss atlas metadata, aspect ratio and deterministic discovery.
- #659: initial recent-fix requirements synchronization, expanded by this pass.

### Verification status and remaining gates

- This reconciliation reviewed merged PR metadata and descriptions plus the current module requirements, source review ledger, agent guidance and parity runbook. It is not a full line-by-line re-review of every changed source file in every PR.
- Do not infer test success from merged status. The PR records include multiple changes whose tests were authored but not executed; PR #648 explicitly records a passing compile check and full pytest run for that change only.
- WMP-002 remains open until the cached atlas benchmark has actually run and recorded a result below 3 ms/frame.
- Desktop play, real Pygbag/browser interaction, visual parity, co-op, assistive-technology and platform performance checks remain independent acceptance gates unless evidence is attached to the exact candidate commit.
- The module review ledger retains its existing `pending` and `partial` statuses. This pass reconciles requirements from merged changes; it does not mark unreviewed modules as reviewed.
