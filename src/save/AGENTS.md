# src/save/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Contract doc: `docs/SAVE_API.md` (schema and API); keep it in step with this module (repository rule 5). The code wins over this file.

## SaveManager.js — portable, versioned, validated save
Requirements implemented:
- **Format.** Plain JSON, `SAVE_VERSION = 3`. Top level: `version`, `savedAt` (ISO date), `settings` (`soundRadarEnabled`, `sonarCaptionsEnabled`), `player` (name 1–32 chars, six-digit hex colour, `characterType`, `badges`, `journalSpecies`), `difficulty`, `cheatUnlocked`, `progression`, `score`, `lives`, `deathCount`, `levelStart`, `activePowerUp`, `powerUpProtectionHits`, `checkpoint`, `nextBonusLifeThreshold`, `awardedBonusLifeThresholds`, `gameplayState`. Pause is transient and never saved.
- **Dependency injection.** The constructor takes the managers (`player`, `progression`, `lives`, `score`, `powerUps`, `checkpoints`, `profile`, `settings`) and three gameplay callbacks (`getGameplayState`, `validateGameplayState`, `setGameplayState`), plus `totalLevels`, `bonusStages`, `characterTypes` and overridable `limits` (`DEFAULT_SAVE_LIMITS`: 99 lives, 2 000 000 000 score/deaths, 1000 levels, 1 MB gameplay JSON).
- **`createSave(overrides)`** captures all domains, then **validates its own output** and throws `TypeError` if invalid.
- **`validateSave(input)`** returns `{ valid, errors[] }` and never throws. It checks: version; types and ranges; unique, in-range level ids and badges; unlocked-level consistency (level 1 and the current level unlocked, every completed level unlocked); records must have a matching completion; gold levels need a hard completion; defeated bosses must be unlocked; bonus-stage and final-stage consistency (a bonus-stage world requires `level == bonusIndex*3` and an unlocked bonus campaign; the final stage requires all seven echoes complete); the bonus-life thresholds must match the score exactly; power-up and protection state consistency (Bubble Shell ⇒ 1 hit, none ⇒ 0); checkpoint coordinates and that its level matches the active level; the world snapshot (elapsed ≥ 0, `cameraX` ≥ 0, `completed` boolean, ≤ 100 collectibles with id and `collected`, encounter caps: 250 enemies, 500 projectiles, 1000 particles, ≤ 1 boss) and the world's own `validateGameplayState`; `gameplayState.playerCount` 1 or 2; player kinematics finite and |value| ≤ 1e7; gameplay JSON ≤ the size limit.
- **`migrateSave(input)`** accepts versions 1–3, clones, expands older `totalLevels`/`bonusStages` to the current campaign without unlocking new content, maps legacy boss ids `boss-w1..w5` to the current ids, and upgrades old encounter snapshots to schema 3 by whitelisting fields (`ENCOUNTER_FIELDS`). Unknown versions are left alone and fail validation.
- **`applySave(input)`** migrates, validates **before touching any live state**, captures a rollback snapshot, then restores progression, lives, score, checkpoint, power-ups, player, settings, profile and finally the world through `setGameplayState`. Any exception restores the snapshot and returns `{ applied:false, errors }`; success returns `{ applied:true, version }`.
- **Browser helpers.** `loadSave(text | File-like)` (malformed JSON → `{ loaded:false, errors }`), `downloadSave(save, filename)` (refuses invalid saves, throws outside a browser, revokes the object URL after a 1 s delay so the download is not cut off), `pickAndLoadSave()` (hidden file input, handles cancel).
Invariants and rules for contributors:
- Any new runtime state needs serialize + validate + restore + tests (repository `AGENTS.md` §5). New enemy/boss fields must be added to `ENCOUNTER_FIELDS` only if they exist in old saves; current saves are not field-whitelisted.
- Puzzle device ids and boss ids are persisted; renaming them breaks existing saves.
- Co-op: only player 1 is saved; `playerCount` is stored and player 2 is realigned on restore.
Tests: `tests/save/save.test.mjs`, `tests/save/SaveRollback.test.mjs`, `tests/worlds/active-save.test.mjs`, `tests/integration/runtime.test.mjs`.

## index.js
- Re-exports `SaveManager`, `SAVE_VERSION`, `DEFAULT_SAVE_LIMITS`.
