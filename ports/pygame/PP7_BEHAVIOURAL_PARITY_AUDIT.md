# PP-7 — JavaScript/Pygame behavioural parity audit

Reviewed: 2026-12-18  
Reference branch: `main` at `ad1415e41138117ca58c8281594f763748e903dd`  
Scope: the active JavaScript runtime and authored source contracts versus the Pygame runtime. This is a static source/code audit; it is not desktop, browser, assistive-technology or full-playthrough acceptance.

## Outcome

The subsystem inventory is complete enough to separate confirmed parity, intentional platform differences and concrete unresolved deltas. **PP-7 audit bookkeeping is complete; source parity itself is not.** The concrete deltas below remain implementation work and must not be hidden by marking the port feature-complete.

## Subsystem findings

| Subsystem | JavaScript reference | Pygame implementation reviewed | Audit result |
|---|---|---|---|
| Runtime and simulation | `src/main.js`, `src/game-config.js`, `src/player/OrcaPhysics.js` | `ports/pygame/orca_game/app.py`, `game.py`, `physics.py`, `config.py` | Core 60 Hz fixed-step intent, 1/30 s player-step clamp, buoyant swim controls, acceleration/drag, facing, current-surf alignment and swept solid/one-way collision are represented. Pygame adds rotated one-way support. No further numeric movement delta was established by this static pass; real play comparison remains open. |
| Input and co-op | `src/input/controls.js`, `src/main.js` | `ports/pygame/orca_game/controls.py`, `save_data.py`, `presentation.py` | **Confirmed default-layout delta:** source Player 2 uses arrows, Enter/NumpadEnter/Slash, Numpad0/Decimal/Multiply/Add/Subtract/Divide/5. Pygame defaults use arrows for movement but Right Ctrl/Right Shift/Right Alt and 1/2/3 for actions. Pygame's configurable independent bindings are a deliberate extension, but the defaults are not source-equivalent. |
| Player and character behaviour | `src/player/Orca.js`, `OrcaPhysics.js`, `OrcaAnimation.js`, `Projectiles.js`, `characterManifests.js` | `ports/pygame/orca_game/models.py`, `physics.py`, `sprites.py`, `sprite_manifest.py`, `game.py` | The main swim/size/jump/power-up model and four character selection are present. This pass did not establish a further source-code delta for ordinary movement. Sprite-row timing, attack/hurt pose selection, shield visuals and projectile feel still require side-by-side visual/gameplay acceptance; sprite-sheet presence alone is not proof. |
| UI and accessibility | `src/ui/UIManager.js`, `src/ui/ui.css`, `src/ui/bindWorldEvents.js` | `ports/pygame/orca_game/presentation.py`, `hud.py`, `journal.py`, `narration.py`, `world_map.py` | DOM screens are reimplemented as native Pygame screens, so pixel/layout identity is not expected. Pygame narration/Braille and native control calibration are intentional additions. Keyboard navigation, focus/order, high contrast, reduced motion, spoken Journal output and badge/Journal rendering still need desktop and supported assistive-technology acceptance. |
| Audio | `src/audio/AudioManager.js`, `src/audio/level-motifs.js` | `ports/pygame/orca_game/audio.py` | **Confirmed behavioural delta:** JavaScript uses authored melody/bass arrays for gameplay and boss tracks and derives Echo remixes from those tracks. Pygame builds realm, Echo, boss and Convergence tracks from generated scales and formulaic tempos. The music is original in both ports, but it is not the same composition/timing contract. **Confirmed effects delta:** JavaScript `playCall` schedules a two-note pulse, a three-note contact phrase and a three-slot whistle phrase with offsets. The source's final whistle slot currently references undefined `NOTE.D6`, so that note is skipped; Pygame `play_call` instead plays one 180 ms frequency sweep per call. Sonar and adaptive motif behavior exist, but do not erase these differences. |
| Puzzle and environment | `src/worlds/WorldSystem.js`, `PuzzleSystem.js`, `LightBeamSystem.js`, `BreathSystem.js`, `PressureDomeSystem.js`, `level-data.js`, `puzzle-data.js` | `ports/pygame/orca_game/game.py`, `puzzle.py`, `level_*.py`, `light_beams.py`, `environment.py`, `movable_objects.py`, `ecosystem_fields.py`, `school_runtime.py` | PP-5 now guards authored data contracts (geometry, device IDs/states/sequences, school/companion contracts, light-network bindings and guardian tuning/phase records). This does not prove runtime equivalence. Pygame documents bounded purpose-built movable-object solvers rather than a general rigid-body solver, and The Surface is an intentional Pygame-only extension. Per-level interaction order, blocked paths, timers, recovery and exit gating still require source-linked runtime tests/playthroughs. |
| Progression | `src/progression/ProgressionManager.js`, `LifeManager.js`, `ScoreManager.js`, `CheckpointManager.js` | `ports/pygame/orca_game/game.py`, `save_data.py`, `presentation.py` | Campaign clears, hard clears, lives, score, badges, Echo unlock and Convergence unlock are represented. This static pass found no new concrete progression mismatch to add beyond the persistence cases below. Unlock/clear/save round trips still need end-to-end acceptance. |
| Persistence and live import | `src/save/SaveManager.js`, `src/main.js` gameplay snapshot contract | `ports/pygame/orca_game/save_data.py`, `resume_data.py`, `javascript_live_import.py`, `import_transaction.py` | Pygame has separate versioned progress and resume formats and maps a validated subset of JS SaveManager v1–v3 active-run state. The remaining unsupported/ambiguous cases are listed in `AGENTS.md`: unmatched school anchors and Echo phase IDs, predator/prey state outside its Level 2 adapter, and legacy hostile projectiles without source ownership when both guardian and enemy fire. These must remain explicit fallbacks, not be described as full save parity. The JS standard snapshot omits Player 2 and RNG state; Pygame's partner reconstruction and deterministic derived RNG are documented compatibility choices. |
| Enemies and guardians | `src/enemies/index.js`, `entities.js`, `bosses.js`, `bonusBosses.js` | `ports/pygame/orca_game/enemies.py`, `bosses.py`, `bonus_runtime.py`, `bonus/` | The 15 regular enemy types, seven campaign guardians, seven Echo rules and Convergence cycle have corresponding Pygame systems. This pass did not prove identical attack timing, collision windows, projectile trajectories, phase transitions or visual animation. Guardian and campaign playthroughs remain separate acceptance gates. |

## Confirmed differences requiring implementation decisions

1. **Port the source-authored music contract.** Replace or explicitly approve the generated Pygame track arrangements against the fixed JavaScript gameplay/boss tracks and Echo remix derivation. Compare BPM, melody, bass and motif transitions. Do not label the current generated tracks source-parity.
2. **Port the source Orca-call phrases.** Match the JavaScript pulse/whistle/contact note sequences, offsets, durations, pitch scaling and stereo pan, while separately fixing or preserving the source's missing `D6` note deliberately. The current single-sweep implementation is observably different.
3. **Resolve Player 2 default controls.** Either make the default Pygame layout match `COOP_KEYS[1]` or record a deliberate, user-facing platform-specific control decision. Keep the Pygame remapping extension and ensure the in-game control guide matches the actual defaults.

## Intentional differences — not parity defects

- Pygame-native menus and input APIs replace browser DOM and Web Audio APIs.
- Pygame screen-reader/Braille backends, key remapping and independently calibrated touch layouts extend the source feature set.
- The Surface is the documented Pygame-only Arctic traversal extension.
- Pygame's validated resume format is not a byte-for-byte copy of the JavaScript save format; its supported conversion boundary and fallbacks are documented in the port agent file.

## Verification and remaining acceptance

This review used source and Pygame code/documentation on GitHub. No repository checkout or executable desktop/browser session was available in this audit environment, so no tests, compile check, desktop run, Pygbag build, visual comparison or assistive-technology session was executed here.

The following remain release gates, even after this static audit is recorded complete:

- Implement or explicitly accept the three confirmed differences above, with deterministic regression tests.
- Run `python -m compileall -q main.py orca_game tests` and `python -m pytest` on the same candidate commit; attach a fresh report.
- Play through Levels 1–21, all seven campaign guardians, Echo 1–7 and The Convergence.
- Verify desktop controls, co-op, audio, visual parity, accessibility and save/restore.
- Build and run Pygbag in a real browser; verify input, audio, layout, save/restore and accessibility there.
- Record exact commit, commands, results and any remaining differences in the port agent file and README.

**Completion rule:** PP-7's static audit is complete only as an inventory. The Pygame port must not be called behaviourally equivalent or feature-complete until the confirmed deltas are resolved or explicitly accepted and the separate runtime acceptance gates have evidence.
