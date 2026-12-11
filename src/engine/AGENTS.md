# src/engine/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. Contract doc: `docs/ENGINE_API.md`. The code wins over this file.

**Important:** the shipped game (`src/main.js`) imports only `FixedStepper` from this folder. `GameEngine`, `Scene`, `Entity`, `Camera`, `CollisionSystem`, `InputManager` and `Renderer` are a generic, tested engine layer that the campaign runtime does not currently use (the world runtime draws and steps itself, and uses `input/controls.js` for input). Do not assume a change here affects gameplay, and do not add a second loop (rule: one owner of the game loop per runtime).

## FixedStepper.js — used by the game
- Accumulates real frame time and advances the simulation in constant `step` slices (default 1/60 s) so physics and combat behave identically at 30, 60 or 144 fps.
- Frame time is clamped to `maxFrameTime`; at most `maxSubSteps` slices run per frame and leftover time past that is dropped (no spiral of death). A `1e-9` epsilon stops floating-point drift losing a step.
- `advance(frameDt, update, canContinue)` returns `{ steps, alpha }`; `canContinue` is checked before each slice (pause). `step <= 0` selects variable-step mode (one update with the clamped dt). `reset()` forgets accumulated time (call on resume/start/restart).
Tests: `tests/fixed-stepper.test.js`.

## GameEngine.js — loop, scenes, entities
- **Single loop owner.** `GameEngine` runs `requestAnimationFrame` through `FixedStepper` (options `fixedTimeStep`, `maxFrameTime` 0.25, `maxSubSteps` 5). `start`, `pause`, `resume`, `togglePause`, `restart`, `stop`, `tick(timestamp)`, `update(dt)`, `render(alpha)`. A throwing scene cannot kill the loop (the next frame is scheduled first). Environment hooks (`window`, `document`, `requestAnimationFrame`) are injectable so it runs in Node tests. `start()` throws when no `requestAnimationFrame` exists.
- **Visibility.** `pauseOnHidden` (default true) releases all input when the tab is hidden, auto-pauses, and on return resets the clock (first frame dt 0) and resumes only if it was the engine that paused.
- **Step order.** transition → `scene.update` → `camera.update` → clear step input edges → run deferred jobs. During a fade-out the scene is frozen.
- **Scenes.** `Scene` owns entities; `add`/`remove` during an update are deferred to the end of the step. Hooks: `onEnter(engine, data)`, `onExit`, `onPause`, `onResume`, `renderBackground`, `renderWorld`, `renderUI`; `getByTag`. `setScene(scene, { transition, data })` swaps scenes with a fade (`{type:'fade', duration:0.4, color:'#000'}`, `'none'` or duration ≤ 0 swaps immediately). A new `setScene` during fade-out replaces the pending target. Swapping tears down the old scene, clears colliders, resets the camera, ends input edges, then calls `onEnter`.
- **Entities.** `Entity` has lifecycle `init(scene)` → `update(dt, scene)` → `destroy()`, `kill()` (safe in `update`), `layer`/`zIndex`/`tag`; world position is never touched by the camera.
- **Events.** `on/off` for `scenechange`, `restart` and other engine events; `getStats`, `getState`, `isTransitioning`, `getInput/Camera/CollisionSystem/Renderer/Scene` accessors.
Tests: `tests/engine.test.js`, `tests/engine/DemoScene.test.js`, `tests/demo.test.js`.

## Camera.js — read-only view onto world space
- World/screen model: `x`,`y` is the world position of the top-left corner, `zoom` scales world→screen. The camera only reads target positions; no API writes to an entity.
- `follow(target, { offsetX, offsetY, smoothing, deadzone, snap })` (frame-rate-independent smoothing time constant, deadzone box), `unfollow`, `snapTo`, `centerOn`, `setViewport`, `setZoom` (throws `RangeError` unless > 0; keeps the view centre), `setBounds`/`clearBounds` (view never leaves the world rectangle; a world smaller than the view is centred on that axis), `reset` (keeps viewport size).
- Shake (`shake(intensity, duration)`) affects only the render offset (`getRenderX/Y`), never `x`/`y`; the random source is injectable for deterministic tests. `worldToScreen`, `screenToWorld` (ignore shake), `isVisible(rect, margin)`.
Tests: `tests/camera.test.js`.

## Collision.js — AABB utilities and movement resolution
- Pure helpers: `rectsOverlap` (touching does not overlap), `pointInRect` (inclusive), `getPenetration` (minimum translation vector, one non-zero axis), `circlesOverlap`, `circleRectOverlap`.
- `CollisionSystem` stores rect colliders **by reference** (live positions, so moving platforms work). Kinds: solid (blocks all directions) and one-way (blocks only a body moving down whose bottom was at or above the platform top; can be ignored to drop through). `addSolid`, `addOneWay`, `add`, `remove`, `clear`, `queryRect`, `isGrounded(rect, { distance, ignoreOneWay, ignore })`, `move(rect, dx, dy, { ignoreOneWay, ignore, maxStep })` (swept in sub-steps of at most half the smaller side, returns position, moved amounts, hit flags, ground and colliders) and `moveBody`. An `EPS` tolerance keeps a resting body from counting as inside a surface.
Tests: `tests/collision.test.js`.

## InputManager.js — keyboard, touch, mouse to named actions
- Keyboard and touch are OR-ed per action. `DEFAULT_BINDINGS`: left/right/up/down (arrows + WASD), jump (Space, Z), action (X, J), confirm (Enter), pause (Escape, P). `bind`, `unbind`, `getBindings`.
- Edges at two granularities: step-level `wasPressed`/`wasReleased` (cleared by `endStep`) and frame-level `wasPressedThisFrame`/`wasReleasedThisFrame` (cleared by `endFrame`), so an edge is seen by exactly one update at 0, 1 or several steps per frame. `isDown`, `getAxis`, `isKeyDown`.
- Touch buttons (`addTouchButton(action, rect, label)`, `removeTouchButton`, `clearTouchButtons`, `getTouchButtons`, `getTouches`), multi-touch, mouse position/buttons via an injectable `toLogical` converter. Events on editable targets (input/textarea/select/contenteditable) are ignored; blur and `releaseAll()` clear everything so keys cannot stick. `attach`/`detach`/`isAttached` manage listeners.
Tests: `tests/input.test.js`.

## Renderer.js — canvas, scaling, draw pipeline
- Fixed logical resolution (default 960×540) fitted into the available area with aspect preserved (`resize(availW, availH, pixelRatio)`); optional `integerScaling` (whole-number scales when ≥ 1), `pixelArt` (no smoothing), `maxPixelRatio` (default 2), `pixelSnapCamera`. `clientToLogical` converts pointer coordinates.
- Pipeline in `render(scene, camera, alpha, extras)`: clear → `renderBackground` → `renderWorld` (camera transform) → `renderUI` → touch buttons → transition overlay. Helpers: `fillRect`, `strokeRect`, `circle`, `text`, `image`, `drawOverlay`, `drawTouchButtons`.
Tests: `tests/renderer.test.js`.

## index.js
- Re-exports `GameEngine`, `Scene`, `Entity`, `Renderer`, `FixedStepper`, `Camera`, the collision helpers/system and `InputManager`/`DEFAULT_BINDINGS`.
