# AGENTS.md coverage checklist (JavaScript sources)

Goal: every JavaScript source file has its implemented requirements written into the `AGENTS.md` of its directory.
A file is ticked only after its requirements were read from the code and written down. Tests are summarised per directory, not per file.

Format of each `AGENTS.md` entry: file, what it implements (requirements), invariants other code relies on, save/co-op implications, and the tests that guard it.

## src/ (root) -> docs/js-reference/AGENTS.md
- [x] src/main.js
- [x] src/game-config.js
- [x] src/game-state.js
- [x] src/event-bus.js
- [x] src/browser-entry.js
- [x] src/build.mjs
- [x] src/check-all.mjs
- [x] src/run-tests.mjs

## src/audio -> docs/js-reference/audio/AGENTS.md
- [x] src/audio/AudioManager.js
- [x] src/audio/level-motifs.js
- [x] src/audio/index.js

## src/engine -> docs/js-reference/engine/AGENTS.md
- [x] src/engine/GameEngine.js
- [x] src/engine/Camera.js
- [x] src/engine/Collision.js
- [x] src/engine/FixedStepper.js
- [x] src/engine/InputManager.js
- [x] src/engine/Renderer.js
- [x] src/engine/index.js

## src/input -> docs/js-reference/input/AGENTS.md
- [x] src/input/controls.js

## src/player -> docs/js-reference/player/AGENTS.md
- [x] src/player/Orca.js
- [x] src/player/OrcaPhysics.js
- [x] src/player/OrcaAnimation.js
- [x] src/player/Projectiles.js
- [x] src/player/CoopPlayer.js
- [x] src/player/CharacterSprites.js
- [x] src/player/characterManifests.js
- [x] src/player/index.js

## src/progression -> docs/js-reference/progression/AGENTS.md
- [x] src/progression/ProgressionManager.js
- [x] src/progression/LifeManager.js
- [x] src/progression/ScoreManager.js
- [x] src/progression/CheckpointManager.js
- [x] src/progression/PowerUpManager.js
- [x] src/progression/species.js
- [x] src/progression/index.js

## src/save -> docs/js-reference/save/AGENTS.md
- [x] src/save/SaveManager.js
- [x] src/save/index.js

## src/ui -> docs/js-reference/ui/AGENTS.md
- [x] src/ui/UIManager.js
- [x] src/ui/bindWorldEvents.js
- [x] src/ui/index.js

## src/enemies -> docs/js-reference/enemies/AGENTS.md
- [x] src/enemies/index.js
- [x] src/enemies/bosses.js
- [x] src/enemies/bonusBosses.js
- [x] src/enemies/entities.js
- [x] src/enemies/difficulty.js
- [x] src/enemies/EnemySprites.js
- [x] src/enemies/BossSprites.js
- [x] src/enemies/enemyManifests.js
- [x] src/enemies/bossManifests.js

## src/worlds -> docs/js-reference/worlds/AGENTS.md
- [x] src/worlds/WorldSystem.js
- [x] src/worlds/levels.js
- [x] src/worlds/level-data.js
- [x] src/worlds/level-introductions.js
- [x] src/worlds/PuzzleSystem.js
- [x] src/worlds/EcosystemFields.js
- [x] src/worlds/PredatorPrey.js
- [x] src/worlds/puzzle-data.js
- [x] src/worlds/PuzzleSolver.js
- [x] src/worlds/LightBeamSystem.js
- [x] src/worlds/PressureDomeSystem.js
- [x] src/worlds/BreathSystem.js
- [x] src/worlds/BioluminescenceSystem.js
- [x] src/worlds/NornsShadeSystem.js
- [x] src/worlds/TideTrials.js
- [x] src/worlds/CombatResolver.js
- [x] src/worlds/SurvivalZoneGeometry.js
- [x] src/worlds/LevelRenderer.js

## Asset generators -> docs/js-reference/assets/AGENTS.md
- [x] src/assets/characters/orca/generate-sheets.mjs
- [x] src/assets/characters/octopus/generate-sheets.mjs
- [x] src/assets/characters/raccoon/generate-sheets.mjs
- [x] src/assets/enemies/generate-sheets.mjs
- [x] src/assets/bosses/generate-sheets.mjs
- [x] src/assets/bosses/coral-warden/generate-sheet.mjs

## Python port -> AGENTS.md
- [x] . (module map, parity gaps, verification record)
- [x] orca_game/bonus -> orca_game/bonus/AGENTS.md
