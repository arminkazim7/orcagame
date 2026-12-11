# AGENTS.md coverage checklist (JavaScript sources)

Goal: every JavaScript source file has its implemented requirements written into the `AGENTS.md` of its directory.
A file is ticked only after its requirements were read from the code and written down. Tests are summarised per directory, not per file.

Format of each `AGENTS.md` entry: file, what it implements (requirements), invariants other code relies on, save/co-op implications, and the tests that guard it.

## src/ (root) -> src/AGENTS.md
- [x] src/main.js
- [x] src/game-config.js
- [x] src/game-state.js
- [x] src/event-bus.js
- [x] src/browser-entry.js
- [x] src/build.mjs
- [x] src/check-all.mjs
- [x] src/run-tests.mjs

## src/audio -> src/audio/AGENTS.md
- [x] src/audio/AudioManager.js
- [x] src/audio/level-motifs.js
- [x] src/audio/index.js

## src/engine -> src/engine/AGENTS.md
- [x] src/engine/GameEngine.js
- [x] src/engine/Camera.js
- [x] src/engine/Collision.js
- [x] src/engine/FixedStepper.js
- [x] src/engine/InputManager.js
- [x] src/engine/Renderer.js
- [x] src/engine/index.js

## src/input -> src/input/AGENTS.md
- [x] src/input/controls.js

## src/player -> src/player/AGENTS.md
- [x] src/player/Orca.js
- [x] src/player/OrcaPhysics.js
- [x] src/player/OrcaAnimation.js
- [x] src/player/Projectiles.js
- [x] src/player/CoopPlayer.js
- [x] src/player/CharacterSprites.js
- [x] src/player/characterManifests.js
- [x] src/player/index.js

## src/progression -> src/progression/AGENTS.md
- [x] src/progression/ProgressionManager.js
- [x] src/progression/LifeManager.js
- [x] src/progression/ScoreManager.js
- [x] src/progression/CheckpointManager.js
- [x] src/progression/PowerUpManager.js
- [x] src/progression/species.js
- [x] src/progression/index.js

## src/save -> src/save/AGENTS.md
- [x] src/save/SaveManager.js
- [x] src/save/index.js

## src/ui -> src/ui/AGENTS.md
- [ ] src/ui/UIManager.js
- [ ] src/ui/bindWorldEvents.js
- [ ] src/ui/index.js

## src/enemies -> src/enemies/AGENTS.md
- [ ] src/enemies/index.js
- [ ] src/enemies/bosses.js
- [ ] src/enemies/bonusBosses.js
- [ ] src/enemies/entities.js
- [ ] src/enemies/difficulty.js
- [ ] src/enemies/EnemySprites.js
- [ ] src/enemies/BossSprites.js
- [ ] src/enemies/enemyManifests.js
- [ ] src/enemies/bossManifests.js

## src/worlds -> src/worlds/AGENTS.md
- [ ] src/worlds/WorldSystem.js
- [ ] src/worlds/levels.js
- [ ] src/worlds/level-data.js
- [ ] src/worlds/level-introductions.js
- [ ] src/worlds/PuzzleSystem.js
- [ ] src/worlds/puzzle-data.js
- [ ] src/worlds/PuzzleSolver.js
- [ ] src/worlds/LightBeamSystem.js
- [ ] src/worlds/PressureDomeSystem.js
- [ ] src/worlds/BreathSystem.js
- [ ] src/worlds/BioluminescenceSystem.js
- [ ] src/worlds/NornsShadeSystem.js
- [ ] src/worlds/TideTrials.js
- [ ] src/worlds/CombatResolver.js
- [ ] src/worlds/SurvivalZoneGeometry.js
- [ ] src/worlds/LevelRenderer.js

## Asset generators and tooling -> src/assets/AGENTS.md and project/tools/AGENTS.md
- [ ] src/assets/characters/orca/generate-sheets.mjs
- [ ] src/assets/characters/octopus/generate-sheets.mjs
- [ ] src/assets/characters/raccoon/generate-sheets.mjs
- [ ] src/assets/enemies/generate-sheets.mjs
- [ ] src/assets/bosses/generate-sheets.mjs
- [ ] src/assets/bosses/coral-warden/generate-sheet.mjs
- [ ] project/tools/apply-bonus-bosses.mjs
