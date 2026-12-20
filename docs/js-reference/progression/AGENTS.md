# src/progression/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. The API reference is the last section of this file. All managers take an injected `events` bus and a `state` for restoring; every manager has `serialize()` and a tolerant `deserialize()`/`restore()` (old or malformed data defaults safely). The code wins over this file.

## ProgressionManager.js — campaign progress
Requirements implemented:
- **Levels.** 21 levels (`totalLevels`), level 1 unlocked at start; `completeLevel({level, difficulty, score, time, bossId})` validates the level (`RangeError`) and difficulty (`easy|hard`), marks the mode complete, keeps a per-mode record (`completions`, `bestScore`, `bestTime`), unlocks `level+1`, and emits `level.completed` with the unlocked levels, gold flag and boss list. `setCurrentLevel` throws for out-of-range (`RangeError`) or locked (`Error`) levels. `unlockAllLevels()` (cheat) emits `levels.unlockedAll`.
- **Difficulty.** `setDifficulty(value, { reason })` is allowed only for reason `level-complete`, `all-lives-lost` or `initialization` (otherwise throws); value must be `easy` or `hard`. Emits `difficulty.changed`.
- **Hard gold.** Completing a level on hard permanently adds it to `goldLevels` (`level.goldEarned`).
- **Boss gates.** `bossUnlocks` (from `BOSS_UNLOCKS`: levels 3, 6, 9, 12, 15, 18, 21) unlocks a boss when its level is completed (`boss.unlocked`); `unlockBoss` and `defeatBoss` (throws if still locked; `boss.defeated`).
- **Orcalord.** Unlocked once every level has a hard completion (`orcalordRequiresAllHard`, otherwise a hard completion of the last level); emits `orcalord.unlocked`; permanent.
- **Bonus campaign (World 8).** `unlockBonusCampaign()` (`bonus.unlocked`), `completeBonusLevel(1..7)` (throws while locked or out of range; `bonus.level.completed`), `isFinalStageUnlocked()` once all seven echoes are complete (`final-stage.unlocked`), `completeFinalStage()` (throws until unlocked; `final-stage.completed`). Regular level completion, bonus completion and final-stage completion are tracked separately.
- **Persistence.** `serialize()`/`deserialize()` round-trip everything above; deserialize clamps ranges, de-duplicates and sorts id lists and defaults missing fields.
Tests: `tests/progression/progression.test.mjs`, `tests/save/save.test.mjs`.

## LifeManager.js — lives and recovery
- Start with 3 lives, maximum 99, `grantLife(amount, source)` (`life.gained`), `collectBonusLife(item)` (one-shot per item, `bonusLife.collected`), `loseLife({amount, reason, levelStart})` (`life.lost`). Losing the last life triggers `recoverPlayer`: death count +1, clear power-ups, respawn at the active checkpoint or the level start, reset the player's motion/size/jump, restore the starting lives and emit `player.recovered` (the level is **not** restarted by this manager). Persists `lives`, `deathCount`, `levelStart`.

## ScoreManager.js — score and bonus lives
- `addScore(points)` (throws `RangeError` for negative/non-finite), floors to integers, awards **exactly one** life per crossed 10 000-point threshold (`life.scoreMilestone`), tracks `awardedThresholds`, `nextThreshold`, progress to next; emits `score.changed`. Restore rebuilds a consistent `nextThreshold` from the score.

## CheckpointManager.js — respawn anchors
- World-space checkpoints only (never camera-relative). `activateCheckpoint({id,x,y,level})` throws `TypeError` unless x/y are finite and emits `checkpoint.activated`; `getRespawnPosition(levelStart)` falls back to the level start; `clear()`; serialize/deserialize.

## PowerUpManager.js — power-up slot and shield
- Definitions (`POWER_UPS`): `sea-berry` (size 1.4), `golden-krill` (size 1.8, jump 1.35), `bubble-shell`, `double-shot`; aliases like `berry`, `krill`, `bubble`, `double shot`; unknown throws `RangeError`.
- Rules: size tiers are mutually exclusive and a weaker size never replaces a stronger one; Bubble Shell overlays the current size upgrade; every pickup refreshes the independent one-hit shield (`protectionHits` 0/1). The shield is consumed on `player.protectionConsumed` (or `consumeProtection()`), removing only the shield (and the Bubble Shell slot); size/jump stay until `clearPowerUp(reason)` (level change, all lives lost). Events: `powerup.collected`, `powerup.applied`, `powerup.consumed`, `powerup.cleared`. State persists across level transitions via `serialize()`/`restore()`.

## species.js — Expedition Journal catalogue
- `SPECIES_CATALOG` (frozen): 15 enemy entries (keyed by enemy `sourceType`) and 7 guardian entries (keyed by boss id) across the seven realms, each with a short paraphrased fact and, for enemies, an authoritative reference URL.
- `SPECIES_IDS`, `sanitizeSpeciesIds(values)` (drops non-strings/unknown ids, de-duplicates), `JOURNAL_REALM_REWARDS` (one crest per realm), `getJournalRealmProgress(discovered)` (found/total/percent/complete per realm), `resolveSpeciesScan(enemies, origin, range=680, discovered, guardians)` returns the nearest living, not-yet-logged enemy or active guardian within range (null for invalid input).
- Invariant: species ids and `sourceType`/boss ids must match the enemy and boss definitions in `src/enemies/`; new enemy types need a catalogue entry. Facts must stay original paraphrases.
Tests: `tests/progression/species.test.mjs`.

## index.js
- Re-exports `PowerUpManager`, `POWER_UPS`, `LifeManager`, `ScoreManager`, `CheckpointManager`, `ProgressionManager`.

## API reference — Progression API

The integrated game composes the progression managers from `src/progression/` in `src/main.js`. They own their respective domains and share the runtime's single player and event bus. They do not create a game loop or use timers.

### Integrated campaign configuration

The canonical configuration is `src/game-config.js`:

- 21 regular levels across seven worlds (three levels per world).
- Seven guardian unlock milestones at regular levels 3, 6, 9, 12, 15, 18 and 21.
- Seven bonus echo stages, unlocked by collecting all 21 campaign badges.
- The separate final stage unlocks after all seven echo stages are complete.
- Difficulty IDs: `easy` and `hard`.
- 15 regular enemies with level-gated fish additions; see `docs/ENEMIES.md` for introduction gates and behavior.
- `npm run check` syntax-checks all JavaScript files under `src/` and `tests/`.

The composition root passes `GAME_CONFIG.progression.totalLevels`, `bonusStages`, `BOSS_UNLOCKS` and `orcalordRequiresAllHard` to `ProgressionManager`. Avoid copying campaign counts or boss milestone mappings into callers; use the canonical configuration.

### Initialization

```js
import { GAME_CONFIG, BOSS_UNLOCKS } from './src/game-config.js';
import {
  PowerUpManager, LifeManager, ScoreManager,
  CheckpointManager, ProgressionManager
} from './src/progression/index.js';

const checkpoints = new CheckpointManager({ events });
const powerUps = new PowerUpManager({ player, events });
const lives = new LifeManager({
  player, powerUps, checkpoints, events,
  levelStart: { ...GAME_CONFIG.gameplay.levelStart }
});
const score = new ScoreManager({ lives, events });
const progression = new ProgressionManager({
  events,
  totalLevels: GAME_CONFIG.progression.totalLevels,
  bonusStages: GAME_CONFIG.progression.bonusStages,
  bossUnlocks: BOSS_UNLOCKS,
  orcalordRequiresAllHard: GAME_CONFIG.progression.orcalordRequiresAllHard
});
```

Pass the same player instance and event bus to all relevant managers. In the integrated runtime, prefer `createGameRuntime()` in `src/main.js`, which constructs these dependencies in the required order.

### Power-ups

- `collectPowerUp(type)` — accepts `sea-berry`, `golden-krill`, `bubble-shell` and `double-shot` (plus supported short/space aliases); size pickups replace the current size/jump tier, while Bubble Shell overlays the current tier and refreshes the one-hit shield.
- `applyPowerUp()` — reapplies the saved active item to the player after load/reinitialization.
- `consumeProtection()` — consumes only the one-hit shield and returns `false` when no protection is available. If Sea Berry or Golden Krill is active, its size/jump effects and active slot remain.
- `getActivePowerUp()` — returns the active serializable definition or `null`.
- `clearPowerUp(reason)` — explicitly clears the active effect, including on all-lives-lost recovery.
- `serialize()` / `deserialize(state)` — preserve the active item and protection count.

Sea Berry applies size 1.4/jump 1; Golden Krill size 1.8/jump 1.35; Double Shot fires two normal-damage projectiles with a slight vertical spread per shot. These two size tiers replace one another. Bubble Shell does not change size or jump and overlays the active upgrade, including Double Shot. Every pickup grants or refreshes one shield hit. Taking that hit removes protection only; `clearPowerUp(reason)` explicitly clears the active effect and shield. Double Shot remains active after its shield is consumed. `serialize()` / `deserialize(state)` retain the current tier and remaining shield count using the existing `{ active, protectionHits }` shape.

### Lives and Bonus Life

- `getLives()` — current count; a new game starts with three lives.
- `grantLife(amount, source)` — grants lives; a Bonus Life pickup grants exactly one.
- `collectBonusLife(item)` — marks a collectible object and grants one life; collecting the same object again returns `{ collected: false }`.
- `loseLife(options)` — subtracts one life and invokes recovery at zero.
- `recoverPlayer({ levelStart })` — increments death count, clears the active power-up, restores normal player size/jump, respawns at the active checkpoint or level start, clears transient movement/projectile state, restores three lives and emits `player.recovered`. Score and campaign progression are retained.
- `serialize()` / `deserialize(state)` — preserve lives, death count and recovery level-start coordinates.

### Score and checkpoints

- `ScoreManager.addScore(points)` — adds a finite non-negative amount. Every crossed 10,000-point threshold grants one life, including multiple thresholds crossed by a single award. Awarded thresholds are persisted to prevent duplicate grants after load.
- `getScore()` — current score.
- `getMilestoneProgress()` — `{ score, nextThreshold, remaining, progress, threshold }` for the HUD.
- `CheckpointManager.activateCheckpoint({ id, x, y, level })` — records a world-space respawn point and emits `checkpoint.activated`.
- `getRespawnPosition(levelStart)` — returns the active checkpoint or supplied level start.
- Both managers expose `serialize()` / `deserialize(state)`.

### Campaign progression

- `completeLevel({ level, difficulty, score, time, bossId })` — records Easy/Hard completion and records, unlocks the next level, awards permanent Gold for Hard completion, applies configured boss unlocks and emits `level.completed`.
- `setDifficulty(value, { reason })` — accepts `easy` or `hard`; permitted reasons are `level-complete`, `all-lives-lost` and `initialization`. Difficulty cannot be changed during active play.
- `setCurrentLevel(level)` — selects only an unlocked regular campaign level.
- `unlockAllLevels()` — unlocks all configured regular levels and returns newly unlocked IDs.
- `unlockBoss(bossId)` / `defeatBoss(bossId)` — explicitly records guardian unlock and defeat state.
- `unlockBonusCampaign({ source, stages })` — idempotently unlocks the echo campaign.
- `completeBonusLevel(index)` — records a cleared echo stage and reports whether the final stage is unlocked.
- `isFinalStageUnlocked()` — true only when the bonus campaign is unlocked and every configured echo stage is complete.
- `completeFinalStage()` — records final completion; throws if the echo prerequisite is not met.
- `getProgressionState()`, `serialize()` and `deserialize(state)` — expose and restore the complete campaign progression, including bonus and final-stage state.

Boss unlock milestones are supplied as configuration, not hard-coded assumptions. The integrated game uses `BOSS_UNLOCKS` from `src/game-config.js`. Orcalord unlocks permanently after Hard completion of every configured regular level by default; `orcalordRequiresAllHard: false` uses final-level Hard completion as the gate.

### Expedition Journal

The Journal catalogue in `src/progression/species.js` contains 15 regular enemy mappings and seven campaign guardian IDs across the seven realms. `sanitizeSpeciesIds(values)` keeps unique known catalogue IDs; `resolveSpeciesScan(enemies, origin, range, discovered, guardians)` selects the nearest living, unlogged creature or active guardian. The world listens for `player.sonarPulse` and emits `journal.speciesLogged` on discovery. Guardian scans are available during their active campaign encounter. The profile adapter exposes the shared `journalSpecies` ID list. `getJournalRealmProgress(discovered)` derives per-realm counts, percentages and completion from those IDs; each fully discovered realm earns its configured visual pod-marking crest. Realm labels are thematic adventure groupings and do not assert that every real species naturally inhabits that environment. Because reward state is derived, it is retained by existing portable saves without additional schema fields.

### Event contract

The Journal emits `player.sonarPulse` for each rising-edge sonar activation and `journal.speciesLogged` once per newly discovered species or active campaign guardian. Progression and related managers emit dotted events including `powerup.collected`, `powerup.applied`, `powerup.consumed`, `powerup.cleared`, `bonusLife.collected`, `life.gained`, `life.lost`, `life.scoreMilestone`, `score.changed`, `checkpoint.activated`, `player.recovered`, `difficulty.changed`, `level.goldEarned`, `boss.unlocked`, `boss.defeated`, `orcalord.unlocked`, `levels.unlockedAll`, `level.completed`, `bonus.unlocked`, `bonus.level.completed`, `final-stage.unlocked` and `final-stage.completed`.

### Save integration

The integrated `SaveManager` serializes each manager through the live instances passed at construction. Portable save schema version is `SAVE_VERSION = 3`; this is distinct from the in-memory runtime state version. See the API reference in `docs/js-reference/save/AGENTS.md` for the validated JSON shape, migration rules and restoration sequence.
