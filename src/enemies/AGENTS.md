# src/enemies/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Sprite-sheet layouts are in `src/assets/AGENTS.md`; echo-guardian rules are the last section here. The code wins over this file.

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

## Echo guardians (bonus bosses)

The seven Echo guardians used to be their campaign boss with more health, faster attacks and a bigger fan of shots. Each one now owns a **fight rule** that changes what the player has to do, and the rule is explained on screen by a caption above the boss. The rules live in `src/enemies/bonusBosses.js`; campaign bosses and the Convergence are untouched.

All Echo levels already gate boss damage behind the sonar weak-point window. That still applies: a shot only hurts when the window is open **and** the guardian's own rule lets it through.

| # | Guardian | Rule | What the player does | Telegraph | Phase 2 (half health) |
|---|---|---|---|---|---|
| 1 | Coral Warden: Crown of Tides | `tide-cycle` | **FLOOD** (5.5 s): shell sealed, a tidal wall with one gap sweeps in from alternating sides, swim through the gap. **EBB** (6 s): shell open, 1.5x damage, only slow lobs. | Cyan ring while sealed, wall visible as it travels | Two chorus pearls appear each ebb; popping one extends the ebb 1.5 s |
| 2 | Ruin Colossus: Echo Titan | `echo-recall` | It records your path. After a guard period it marks 3 of your **old** positions, then fires a cross burst there and an aimed shot at each. Keep moving. It is only vulnerable while **ringing** (2.6 s), standing still. | Ghost rings with a filling countdown arc | Five marks, reaching back 5 s |
| 3 | Abyss Emperor: Void Crown | `void-veil` | A hunter. Nearly invisible and teleporting, it fires void rings from the dark. **Sonar reveals it and stuns it** (no attacks, no moves) for the window. It relocates the moment the window ends. | The veil trembles with a contracting ring just before each pulse | A **void echo** decoy fires too; sonar exposes it |
| 4 | Kelp Guardian: Thorn Sovereign | `thorn-regrowth` | Seedpods take root and shield it. Unsevered pods **bloom** after 7 s into a thorn ring and heal the boss 3%. Sever all pods to expose it for about 4.5 s. | Growth arc around each pod | 4 pods, bloom in 5.5 s, pods fire aimed thorns |
| 5 | Ice Leviathan: Whiteout | `mirror-ward` | A rotating **mirror ward** reflects shots back at you. Hit the flank for 1.25x damage. | Bright arc showing the ward | The ward turns to follow you (limited to about 1.1 rad/s), so you have to circle faster than it turns |
| 6 | Hadal Sovereign: Pressure King | `pressure-wake` | It telegraphs, dashes across and drops **mines**, then they detonate in order as vertical **pressure columns**. Read the gaps (wider than the orca). It is **exhausted** (1.4x damage) for 2.8 s afterwards. | Dashed vertical lines under every mine | Detonations run in from both ends toward the middle |
| 7 | Frost Jötunn: Ragnarok | `rune-sequence` | Three runes light in a sequence. **Shoot them in that order** to expose the heart for 4.5 s (2x damage). A mistake or timeout fires a ring and restarts the seal. | Runes light one by one, progress counter | Four-rune sequence, shorter input window |

### What changed in code
- `bonusBosses.js` (new): the seven rules. Each rule has `init`, `update`, `hit` and `render`, all state is plain JSON in `boss.bonus`.
- `bosses.js`: the seven definitions get a `bonusRule` and lower health, and `createBoss` creates the rule state. `runBossPattern` hands bonus bosses to their rule.
- `index.js`: player shots go through `resolveBonusHit`, the patrol pauses when a rule says `hold`, the rule overlay is drawn before the health bar, the Void Crown's veil sets the boss alpha, and `boss.bonus` is saved, validated and restored (old saves without it get a fresh state).

### Tuning notes (not yet playtested)
Health is now 40, 48, 46, 56, 64, 70 and 80 on Easy (Hard stays exactly double). They were 68 to 128 because those fights relied on damage uptime. With rule gating, the real uptime is roughly 30 to 50%, so these numbers are a starting point. Useful knobs, all at the top of each rule:
- Flood/ebb lengths, wave spacing and gap size (Tides)
- `ages` and ring time (Titan)
- Teleport and pulse intervals (Void Crown)
- Pod count, bloom time and heal amount (Thorn Sovereign)
- Ward turn rate (Whiteout)
- Dash speed, mine spacing and detonation delay (Pressure King)
- Sequence length and input time (Ragnarok)

### Adding a rule
Add an entry to `RULES` with `modes`, `init(arena)`, `update(boss, dt, api)`, `hit(boss, proj, api)` returning `{ damage, reflected? }`, and optional `render(g, boss, state)`. Give a boss definition `bonusRule: '<name>'` and the validator, save and render paths pick it up.

### Follow-up ideas
- Let each Convergence phase borrow one rule from its Echo, so the finale cycles through the seven fights instead of only shooting their patterns.
- Echo-specific boss sprites using the boss template.
