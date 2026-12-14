# Save/Load API

`src/save/SaveManager.js` exports `SaveManager`, `SAVE_VERSION`, `DEFAULT_TOTAL_LEVELS`, `DEFAULT_BONUS_STAGES`, `DEFAULT_CHARACTER_TYPES` and `DEFAULT_SAVE_LIMITS`.

## Current versions

- Portable JSON save schema: **version 3** (`SAVE_VERSION`).
- In-memory runtime state schema: **version 1** (`GAME_CONFIG.stateVersion`).
- Campaign defaults: **21 regular levels** and **7 bonus stages**.
- These version numbers describe different formats and must not be interchanged.

## Construction

```js
import { SaveManager } from './src/save/index.js';

const saves = new SaveManager({
  player,
  progression,
  lives,
  score,
  powerUps,
  checkpoints,
  profile, // live profile adapter
  getGameplayState: () => ({
    world: worldSystem.serializeState(),
    player: capturePlayerState()
  }),
  validateGameplayState: snapshot => worldSystem.validateSnapshot(snapshot),
  setGameplayState: snapshot => worldSystem.restore(snapshot.world),
  totalLevels: 21,
  bonusStages: 7,
  characterTypes: ['orca', 'raccoon', 'octopus', 'fox']
});
```

Manager dependencies are optional. In the integrated runtime, pass the same live manager instances used by `createGameRuntime()`; do not construct duplicate managers for save operations. The profile adapter exposes `name`, `colour`, `characterType`, `badges` and `cheatUnlocked`.

## Public methods

- `getSaveVersion()` — returns the current portable schema version (3).
- `createSave(overrides?)` — returns a JSON-compatible save; `overrides.profile` can override profile fields and `overrides.gameplayState` can supply the gameplay snapshot.
- `validateSave(data)` — returns `{ valid, errors }` without mutating runtime state.
- `migrateSave(data)` — clones input and migrates supported legacy versions 1 and 2 to version 3; unknown versions are left for validation to reject.
- `applySave(data)` — migrates and validates before mutation; returns `{ applied, version }` or `{ applied: false, errors }`. If application throws, it attempts to restore the previous runtime snapshot.
- `loadSave(jsonTextOrFile)` — parses JSON text or a File-like object, then migrates, validates and applies it. Returns `{ loaded, version }` or `{ loaded: false, errors }`.
- `pickAndLoadSave({ accept? })` — browser only: opens a file picker, then calls `loadSave`; resolves `{ loaded: false, cancelled: true }` when dismissed and throws outside a browser.
- `downloadSave(save?, filename?)` — downloads a validated JSON file; defaults to a new save and `orca-adventure-save.json`.

Download requires a browser DOM, `Blob` and `URL`. Parsing, validation, migration, creation and application can be exercised in Node.

## Version 3 data

The portable JSON includes:

- `version` and `savedAt`
- `settings`: `soundRadarEnabled` and `sonarCaptionsEnabled` (both default true)
- Player name, hex colour, character type, owned campaign badge IDs and bounded `journalSpecies` catalogue IDs (older saves default to an empty list)
- Top-level difficulty and cheat-unlock flag
- Progression: configured level count, current/unlocked/completed levels, Easy/Hard records, permanent Gold levels, boss unlock/defeat records, Orcalord unlock, bonus-campaign unlock, completed echo stages and final-stage completion
- Score, lives, death count and recovery level-start coordinates
- Active power-up and protection-hit count (including Double Shot firing mode; Double Shot remains active after its shield is consumed)
- Active checkpoint
- Next bonus-life threshold and already-awarded thresholds
- Gameplay snapshot: active world/encounter state and player position/physics/animation fields. Puzzle snapshots retain movable-object positions and authored ice-floe orientation; floe linear and angular velocities are transient and reset on load.

Pause state is transient and removed from portable saves. Loaded games resume unpaused. Active-world state is serialized by `WorldSystem.serializeState()`, validated through the supplied `validateGameplayState` callback, and restored through the side-effect-free `WorldSystem.restore()` path. Encounter data uses an explicit allow-listed DTO rather than copying arbitrary runtime objects.

## Migration and validation

- Version 1 and 2 saves are migrated to version 3, including legacy guardian IDs and encounter snapshots.
- Unknown or future versions are rejected.
- Player names, colour, character type, badge IDs, known unique Journal species IDs, progression consistency, boss records, score/life/death bounds, power-up state, score milestones, checkpoint state, world snapshot, encounter entity counts/fields and gameplay snapshot size are validated.
- Validation completes before any live manager is mutated.
- A failed application attempts to restore the previously captured manager/profile/gameplay state.
- Runtime-only state (including pause) is not serialized. Do not silently add unvalidated fields to the save DTO.

## Integration notes

1. Construct the player and event bus first, then checkpoint/power-up/life/score/progression managers.
2. Construct `SaveManager` with those same live instances and the live profile adapter.
3. Supply `getGameplayState`, `validateGameplayState` and `setGameplayState` for world/player data not owned by the managers.
4. Restore the world through `WorldSystem.restore(snapshot)`, not by replaying `startLevel()`; loading must not re-fire start events or reset checkpoints.
5. On load failure, show returned `errors`; do not reset or partially initialize the game.
6. Keep this document synchronized with `SAVE_VERSION` and the validation/migration implementation.
