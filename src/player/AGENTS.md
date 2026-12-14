# src/player/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. The API reference is the last section of this file. The code wins over this file.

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

## API reference — Player API

### Module contents

- `Orca.js` — playable orca entity, customization, damage, power-up hooks, shooting, and event emission.
- `OrcaPhysics.js` — buoyant swimming, neutral depth-hold, swim controls and platform collision.
- `OrcaAnimation.js` — character-specific idle/swim/jump/fall motion profiles and 15 named victory moves.
- `Projectiles.js` — world-space projectile lifecycle and rendering.

Import from `src/player/index.js`:

```js
import { Orca, VICTORY_ANIMATIONS } from './src/player/index.js';
const orca = new Orca({ x: 100, y: 300, name: 'Orca', color: 'classic', characterType: 'orca', events });
```

### Engine lifecycle contract

The engine owns the only animation loop. Call `orca.update(deltaTime, input, platforms, options)` once from the engine update phase and `orca.render(ctx, cameraX)` from its render phase. `deltaTime` is seconds. Player coordinates and projectiles are world-space; `cameraX` is used only during rendering and never mutates world positions.

`input` may be the shared input manager (`isDown(key)` or `isKeyDown(key)`) or a plain object whose keys are `ArrowLeft`, `KeyA`, `ArrowRight`, `KeyD`, `Space`, `ArrowUp`, `KeyW`, `ArrowDown`, `KeyS`, `KeyX`, and `KeyF`. If the engine exposes `getInput()`, pass that result directly.

Controls are water-native: Left/Right move horizontally, Space (or Up/W) swims upward, and S (or Down) swims downward. With no vertical input, buoyancy and water drag bring vertical velocity to rest so the character holds depth; gravity is not applied. Holding swim controls produces continuous movement. Platforms use `{ x, y, width, height, oneWay }`. One-way platforms allow upward passage and stop downward swimming; solid platforms block movement in all four directions.

### Public methods

| Method | Purpose |
|---|---|
| `update(dt, input, platforms, options?)` | Advance physics, shooting, projectiles, and animation. |
| `render(ctx, cameraX?)` | Draw the anatomically correct orca and projectiles. |
| `shoot()` | Fire one projectile in the current facing direction. |
| `customize({ name?, color?, characterType? })` | Set display name and palette (`classic`, `midnight`, `teal`, `rose`, `gold`). |
| `setSize(scale)` | Set absolute size multiplier; clamped to 0.65–2.25. |
| `setJumpStrength(multiplier)` | Set jump velocity multiplier; clamped to 0.5–2.5. |
| `applyPowerUp(type)` | Apply a size upgrade or overlay Bubble Shell protection without resetting an existing size/jump upgrade. |
| `clearPowerUp()` | Remove active power-up effects. |
| `takeDamage(options?)` | Consume one protection hit or register damage; returns `true` only when damage was applied. |
| `setInvulnerable(milliseconds)` | Set temporary invulnerability. |
| `triggerVictoryAnimation(name, duration?)` | Start a named victory animation; returns its canonical name. |
| `getVictoryAnimationName()` | Return active victory animation name or `null`. |
| `recover()` | Clear power-up, reset motion/projectiles, and grant brief recovery invulnerability. |

#### Power-up hooks

Progression owns collection, persistence, and consumption decisions. It calls `applyPowerUp` when activation is authorized and handles `player.protectionConsumed` when the one-hit protection is used.

- Sea Berry: size ×1.4, one-hit protection.
- Golden Krill: size ×1.8, jump strength ×1.35, one-hit protection.
- Bubble Shell: unchanged size/jump, one-hit protection.

Size upgrades are mutually exclusive: Sea Berry and Golden Krill replace each other's size/jump tier. Bubble Shell is an independent one-hit shield and can be collected before or after either size upgrade without shrinking the player. Consuming protection removes only the shield; the size/jump tier remains until `clearPowerUp()` or `recover()`. `recover()` clears all effects on all-lives recovery. The player module does not manage score, lives, level persistence, or collection.

#### Events emitted

`player.jump`, `player.dropThrough`, `player.shoot`, `player.customized`, `player.sizeChanged`, `player.jumpStrengthChanged`, `player.powerUpApplied`, `player.powerUpCleared`, `player.protectionConsumed`, `player.damaged`, `player.recovered`, `player.victoryAnimationStarted`, and `player.victoryAnimationComplete`.

Events are sent to `options.events.emit(name, payload)` and/or `options.onEvent(name, payload)`.

### Victory animation catalog

`VICTORY_ANIMATIONS` exports these exact names: tail slap; barrel roll; leap/splash; treasure chest spin; bubble-ring trick; tail flip; spiral swim; somersault; big tail splash; kelp weave; spinning dash; jump through bubbles; ice arch slide; double flip; grand victory leap.

Each move has its own motion profile and visible effect layer. All poses preserve the orca body, dorsal fin, tail flukes, pectoral fins, underside, and eye patches. The `player.victoryAnimationStarted` event includes the name and player display name; completion emits `player.victoryAnimationComplete`.

### Integration notes

- The module does not import or instantiate the engine, renderer, camera, progression, audio, or DOM.
- Pass the engine's collision platform list into `update`; collision is resolved internally as a fallback for the engine's shared platform shape.
- Connect `player.jump` to the audio manager's jump sound. Do not emit it for drop-through.
- Connect `player.victoryAnimationStarted` to the victory UI and completion fanfare; respect audio settings in the audio module.
- Enemy/combat code can inspect `orca.projectiles.items`, mark a hit projectile's `alive = false`, and remove it on the next update.


### Playable characters

- `orca`: streamlined orca with tail fluke and pectoral-fin swim motion.
- `raccoon`: grey-brown raccoon with face mask, ears, ringed bushy tail, and animated paws.
- `octopus`: purple octopus with mantle, expressive eyes, and eight animated tentacles.

- `fox`: selectable; uses the sprite sheets in `src/assets/characters/fox/`.

Character IDs are `orca`, `raccoon`, `octopus` and `fox` (`CHARACTER_TYPES` in `src/game-config.js`). Choose one in the character setup menu; the selection is included in portable saves. Character animations reuse shared buoyant swimming physics and the runtime's single animation loop.
