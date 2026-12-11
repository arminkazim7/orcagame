# src/enemies/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Contract docs: `docs/ENEMY_API.md` (if present), `docs/BOSS_SPRITES.md`, `docs/ENEMY_SPRITES.md`, `docs/BONUS_BOSSES.md`. The code wins over this file.

## index.js — `EncounterSystem` (one instance per runtime)
Requirements implemented:
- **Instance-scoped state** (enemies, projectiles, particles, bosses map, active boss id, id counter). The constructor requires a bus (`on`/`emit`) or throws `TypeError`. Public API: `configure({stompEnabled, rng, contactGrace})`, `spawnEnemies`, `updateEnemies`, `applyPressureBurst`, `applyCallPulse`, `damageEnemy`, `spawnBoss`, `damageBoss`, `updateBoss`, `isBossDefeated`, `getBoss`, `getBossCombatState`, `renderEnemies`, `clearEnemies`, `serializeEncounter`, `validateEncounterSnapshot`, `restoreEncounter`, `getEnemiesForCollision`. Use `rng` injection for determinism.
- **Spawning.** Count from `enemyCountFor(level, difficulty)` (hard always more), distributed over level `spawnPoints` (or platforms); type is chosen by level band and a roll (walker→flyer from level 2, clownfish 2, shooter/piranha 4, razorfin/angelfish 6, electric ray 7, undertow eel 8, swordfish 9, bubble mine 10, lionfish 12, lanternfish 14, frost wisp 16, barracuda 19; walker is the fallback). Aerial types are spawned above their platform.
- **Movement and attacks** per type (patrol bounds, hover sine, razorfin dashes, electric ray bolts, eel lunges, bubble-mine bursts, frost-wisp blinks, piranha bites, swordfish/barracuda telegraphed charges/dashes, lionfish spines, lanternfish lures, shooter projectiles).
- **Contact and stomp.** Any player can touch an enemy. A falling player hitting the upper half stomps it (`enemy.stomped`, optional via `stompEnabled`); otherwise contact damage from the difficulty applies unless the player is invulnerable, then `touchCooldown` (0.6 s). Damage is reported only when the player's `onDamaged` returns true (`player.damaged` with `applied:true`, and `playerIndex` in co-op). Enemies target the **nearest** player.
- **Call pulse.** `player.call` with `call:'pulse'` nudges small reactive fish within 260 px (`enemy.callNudged`, 200 ms, non-damaging). **Pressure bursts** (`applyPressureBurst`, used by pressure emitters and relays) stun and push enemies inside a cone for 550 ms (`enemy.pressureInterrupted`) and cancel a *telegraphing* dash of bosses flagged `pressureInterruptible` (`boss.pressureInterrupted`, recovery 900–1800 ms).
- **Defeat.** `damageEnemy` flashes and emits `enemy.damaged`; at 0 hp `enemy.defeated` with particles.
- **Bosses.** `spawnBoss({bossId, difficulty, arena})` (throws on unknown id), patrol inside the arena, dash/telegraph state machine, pattern firing through `runBossPattern`, damage from player projectiles only while `world.bossVulnerable !== false` (otherwise `boss.shielded`; echo bosses decide their own hit result and may reflect). `damageBoss` sets phase 2 at ≤ 50 % health (`boss.phaseChanged`), emits `boss.damaged`, then `boss.defeating`; the defeat animation lasts 1.4 s and `boss.defeated` fires once. `boss.combatStateChanged` reports `windup | recovery | telegraph | dashing | defeated` (recovery is the safe state used by boss stations in `worlds/`).
- **Projectiles/particles.** Gravity, ttl and bounds culling; enemy projectiles hit the first non-invulnerable player.
- **Rendering.** `renderEnemies(g, camera)` draws sprites when the sheet is ready and otherwise a procedural per-type fallback, boss bodies/bars and echo-boss overlays. It must work with the recording-canvas Proxy in tests and without `Image`.
- **Save.** `serializeEncounter()` emits `schemaVersion: 3` with whitelisted per-field JSON for enemies, projectiles, particles, bosses (+ `activeBossId`); `validateEncounterSnapshot` rejects wrong schema, caps (250 / 500 / 1000 / 1 boss), non-finite numbers and invalid bonus state before anything is mutated; `restoreEncounter` rebuilds bosses from `BOSS_DEFS`.
Tests: `tests/enemies/enemies.test.js`, `fish-enemies.test.mjs`, `coop-targets.test.mjs`, `tests/worlds/Pressure*.test.mjs`, `tests/save/save.test.mjs`.

## entities.js — factories
- `createEnemy(type, x, y, {level, difficulty, platform, rng, idFactory})`: size, hp, speed and per-type timers for 15 types (walker, flyer, shooter, razorfin, electricRay, undertowEel, bubbleMine, frostWisp, angelfish, clownfish, piranha, swordfish, lionfish, lanternfish, barracuda); unknown types become shooters. Speeds derive from the difficulty preset. `createProjectile` (owner enemy/player, damage, radius, gravity, ttl, colour) and `createParticle` (seeded burst). Add new enemy types here, in `index.js` (spawn/move/render), `EnemySprites.js` (state machine), `enemyManifests.js`, `progression/species.js` and the save field list.

## difficulty.js — presets
- `DIFFICULTIES.easy|hard`: hard has 1.5× enemies, faster enemies/projectiles, 0.7× cooldowns and contact damage 2. `getDifficulty` throws on unknown keys; `enemyCountFor(level, key)` = `4 + floor(level/3)` scaled (hard strictly greater); `bossHealthFor(easy, key)` doubles health for hard **exactly** (a test asserts it).

## bosses.js — guardians
- `BOSS_DEFS`: the seven campaign guardians (coral-warden w1 … frost-jotunn w7, health 32/42/52/62/76/88/96, distinct patterns: fire-lob, ice-spread, dash-charge, radial-summon, teleport-barrage), seven echo guardians (`bonusRule`) and `primordial-convergence` (world 8, health 260, seven-motif cycle). `hadal-sovereign` is `pressureInterruptible`.
- `createBoss(id, difficulty, arena)` (throws for unknown id), `runBossPattern(boss, dt, api)` (phase 2 shortens the attack interval to 0.65×; echo guardians delegate to `bonusBosses.js`), `DEFEAT_ANIMATION_DURATION = 1.4`.

## bonusBosses.js — echo-guardian rules (World 8)
- Seven rules, each with `init/update/hit/render/modes`: `tide-cycle` (sealed in flood, open in ebb), `echo-recall` (replays old player positions; vulnerable while ringing), `void-veil` (invisible; sonar reveals and stuns), `thorn-regrowth` (pods shield and heal until cut), `mirror-ward` (reflects shots; flank open), `pressure-wake` (dash lays mines that become pressure columns), `rune-sequence` (memorise and shoot runes in order to expose the heart).
- Exports `BONUS_RULES`, `isBonusRule`, `createBonusState`, `updateBonusBoss`, `resolveBonusHit` (`{damage, reflected?}`), `renderBonusBoss`, `validateBonusState` (plain JSON only, ≤ 64-item arrays, ≤ 24 keys, depth ≤ 3, strings ≤ 40, known mode). State lives in `boss.bonus` so it saves and restores. Rules never touch the event bus.
Tests: `tests/enemies/BonusBosses.test.mjs`, `BonusBossIntegration.test.mjs`.

## EnemySprites.js, enemyManifests.js — enemy sheets
- Shared template: 4 columns × 5 rows of 256 px frames (idle, move, telegraph, attack, hurt), draw scale 1.6, registered under `enemy:<type>`. `chooseEnemyState(e)` maps each type's attack state machine to a row; `resolveEnemyState` applies fallbacks; `enemyFilter(e)` tints by world (hue per three levels) and fiercer saturation on hard; `drawEnemySprite` returns false when no sheet is ready so the procedural art is used. `enemyManifests.js` registers the 15 types.

## BossSprites.js, bossManifests.js — boss sheets
- Template: 4 columns × 6 rows of 512 px frames (idle, move, telegraph, attack, hurt, defeat), scale 1.6. `bossManifests.js` registers all 15 bosses (7 campaign, 7 echo, convergence). `chooseBossState` picks defeat/hurt/attack/telegraph/move from timers; `drawBossSprite` draws at the boss centre or returns false.
Tests: `tests/enemies/EnemySprites.test.mjs`, `BossSprites.test.mjs`.
