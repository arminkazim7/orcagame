# src/player/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Contract doc: `docs/PLAYER_API.md`. The code wins over this file.

## Orca.js — the playable entity (all four characters)
Requirements implemented:
- **Entity.** `new Orca({ x, y, width=66, height=43, name, color, characterType, physics, animation, projectiles, events, onEvent })`. Unknown `characterType` throws `RangeError` (validated against `CHARACTER_TYPES`). Events are emitted on the injected bus and/or `onEvent`; the entity never creates its own loop.
- **Size.** `width/height` = base × `sizeScale`. `setSize(0.65..2.25)` keeps the feet fixed; `setJumpStrength(0.5..2.5)` scales upward swimming.
- **Update.** dt clamped to 1/30 s; ticks invulnerability; runs `OrcaPhysics`; emits `player.jump`, `player.currentSurfStarted` (on entering a surf state) and `player.dropThrough`; fires on the shoot control; chooses the animation state per character (orca: attack > hurt > swimUp/swimDown (|vy|>12) > swim > idle; octopus and fox: hurt > jump (vy<−18) > fall (vy>18) > swim > idle; raccoon keeps the physics state) and updates projectiles and the victory animation (`player.victoryAnimationComplete`).
- **Rendering.** Order: current-surf wake, animation effects, then `drawCharacterSprite` through the sprite registry; if no sheet is available a per-character fallback is drawn (procedural orca, procedural octopus, a dashed "FOX ART PENDING" box for fox). Invulnerability blinks (75 ms), shield bubble while protected or invulnerable, name label above the player and a "DOUBLE SHOT" tag. Five palettes (`PALETTES`: classic, midnight, teal, rose, gold).
- **Customisation.** `customize({ name, color, characterType })` trims and caps the name at 24 characters, ignores unknown palettes, throws on an unknown character, emits `player.customized`.
- **Power-ups.** `applyPowerUp(type)` accepts `berry|sea-berry|sea berry` (size 1.4), `krill|golden-krill|golden krill` (size 1.8, jump 1.35), `bubble|bubble-shell` (shield only), `double-shot`; unknown throws `RangeError`. Every pickup grants one protection hit; a weaker size pickup never downgrades a stronger boost; Bubble Shell never overwrites size/jump; Double Shot only changes firing. Emits `player.powerUpApplied`. `clearPowerUp()` resets size, jump, protection and double shot (`player.powerUpCleared`).
- **Damage.** `takeDamage({ invulnerabilityMs, emitEvent, knockback, source })` returns false while invulnerable or when a protection hit absorbed it (650 ms invulnerability, `player.protectionConsumed`, shell removed but size/jump boosts kept); otherwise 1100 ms invulnerability, knockback (vy −230, vx −facing×110) and `player.damaged`. `setInvulnerable(ms)`.
- **Victory and recovery.** `triggerVictoryAnimation(name, duration)` (emits `player.victoryAnimationStarted`), `getVictoryAnimationName()`, `recover()` clears power-ups, grants 1500 ms invulnerability, stops motion, clears projectiles, emits `player.recovered`.
- **Shared transient fields** that world systems write and physics reads: `currentFlowX/Y`, `currentSurfMultiplier`, `isSurfingCurrent`, `kelpAnchorId`, `kelpAnchorLaunchImpulse`.
Tests: `tests/player/Orca.test.mjs`, `tests/integration/coop.test.mjs`, `tests/progression/progression.test.mjs`.

## OrcaPhysics.js — buoyant swimming
- No gravity: the player swims in all four directions. Defaults: `moveSpeed` 250, `acceleration` 1800, `swimSpeed` 230, `swimAcceleration` 1400, `waterDrag` 8 (exponential damping when no input). Speed scales with `sizeScale`; upward speed scales with `jumpScale`.
- `inputDown(input, keys, action)` accepts the game controller (`isDown(action)` / boolean properties), the engine `InputManager`, or plain key maps. `PLAYER_CONTROLS` lists the key codes per action.
- **Current surfing.** If the current flow and the input direction are aligned (dot product ≥ 0.5) the speed multiplier `currentSurfMultiplier` (clamped 1..1.4) applies and `isSurfingCurrent` is set; opposing input stays steerable.
- **Kelp anchor.** While `kelpAnchorId` is set, velocity is zeroed and the state is `idle` (the anchor system owns movement).
- **Platforms.** Horizontal and vertical swept resolution against solid rects; one-way platforms (`oneWay`, `isOneWay` or `type:'oneWay'`) block only downward movement. `grounded` means resting on a surface (feet within 0.5 px with |vy| < 0.01), not required for movement. dt capped at 1/30.
- `resetTransientState(orca)` clears flow, surf and anchor state (used on restore and level start). `gravity` is kept at 0 for compatibility.
Tests: `tests/player/OrcaPhysics.test.mjs`, `tests/worlds/CurrentSurfing.test.mjs`, `tests/worlds/KelpAnchorSystem.test.mjs`.

## OrcaAnimation.js — poses and victory animations
- Fifteen named victory animations (`VICTORY_ANIMATIONS`, from "tail slap" to "grand victory leap"). `trigger(name, duration)` (case-insensitive; unknown throws `RangeError`; minimum 0.5 s), `update(dt)` returns the finished animation name once, `getVictoryPose()` returns offset/rotation/scale/tail/fin and effect flags (bubbles, splash, rings, spin).
- `getMotionPose(state, facing)` gives per-character idle/swim motion (raccoon paws/legs/tail, octopus tentacles/curl, orca tail/fin). `renderEffects` draws bubbles, rings, splash, treasure chest, ice arch and kelp.
- Safe for the recording-canvas tests (uses only standard 2D calls).

## Projectiles.js — seedshots
- `shoot(orca)` respects a 220 ms cooldown; speed 560, radius 5 (scaled by size), damage 1, `kind:'seedshot'`, spawned in front of the facing direction. Double shot fires two projectiles with vertical velocities ±65. `update(dt, bounds)` (dt capped at 1/30) moves them and removes dead, consumed and out-of-bounds shots (`bounds.left/right`); `render(ctx)`; `clear()`.

## CoopPlayer.js — second player
- `createCoopPlayer({ events, first })` builds player 2 with its own `Orca` and `PowerUpManager` on a `ScopedEventBus`. The scoped bus forwards everything to the shared bus **except** `player.protectionConsumed` and `player.recovered`, which stay local so they never act on player 1. Player 2 is placed 72 px right of player 1 with a different character and colour (`defaultSecondPlayer`). Lives, score and checkpoints are shared; power-ups belong to the player who collected them.
Tests: `tests/integration/coop.test.mjs`, `tests/enemies/coop-targets.test.mjs`, `tests/worlds/CreatureCooperation.test.mjs`.

## CharacterSprites.js and characterManifests.js — sprite sheets
- A character is drawn from a manifest `{ layout:{columns,rows,frameWidth,frameHeight}, states:{idle,...}, fps, sheet?, draw? }`; `registerCharacterSprites` validates it (non-empty id, positive integer layout, an `idle` row, every row inside the sheet) and throws `TypeError`/`RangeError` otherwise. Default sheet path `assets/characters/<id>/sheet-<colour>.svg`, falling back to `classic`.
- `drawCharacterSprite(ctx, id, x, y, w, h, options)` returns **false** (never throws) when the manifest is missing, `Image` does not exist (Node), or the sheet is loading/failed, so the caller uses its procedural fallback. Frame column = floor(time×fps) mod columns; the sheet's real pixel size is measured so re-exports cannot distort; `facing`, `rotation`, `scale` and the shield ring are applied. `STATE_FALLBACKS` maps missing rows (victory→attack→idle, swimUp→jump→swim, …) via `resolveSpriteState`. Also exports `hasCharacterSprites`, `getCharacterSprites`, `DEFAULT_SPRITE_COLOR`.
- `characterManifests.js` registers the grids (4 columns, 384×256 frames): orca 7 rows (idle, swim, swimUp, swimDown, attack, hurt, victory; 8 fps), octopus 6 rows (idle, swim, jump, fall, attack, hurt; 7 fps, attack 12), raccoon 6 rows (7 fps, attack 10) and fox 6 rows (7 fps, attack 10). To add a character: add the sheet, add its row layout here and add it to `GAME_CONFIG.playableCharacters`.
Tests: `tests/player/CharacterSprites.test.mjs`.

## index.js
- Re-exports `Orca`, `PALETTES`, `OrcaPhysics`, `PLAYER_CONTROLS`, `inputDown`, `OrcaAnimation`, `VICTORY_ANIMATIONS`, `Projectiles`.
