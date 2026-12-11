# src/progression/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Contract doc: `docs/PROGRESSION_API.md`; module notes in `README.md`. All managers take an injected `events` bus and a `state` for restoring; every manager has `serialize()` and a tolerant `deserialize()`/`restore()` (old or malformed data defaults safely). The code wins over this file.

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
