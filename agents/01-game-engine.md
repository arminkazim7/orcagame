# Agent 1 — Engine and Runtime Foundation

Own the reusable engine foundation in `src/engine/` and coordinate carefully with the integrated runtime in `src/main.js`.

## Implemented engine modules
- `GameEngine.js`: canvas lifecycle, frame scheduling, fixed-step updates, pause/resume/stop/restart, scene transitions, visibility handling, and engine events.
- `Renderer.js`: canvas rendering support.
- `Camera.js`: camera position and world/screen coordination.
- `Collision.js`: collision utilities.
- `InputManager.js`: keyboard and touch input.
- `FixedStepper.js`: fixed-step accumulator used directly by `main.js`.

The integrated game currently creates its own input controller and fixed-step loop in `main.js`, and composes `WorldSystem`; it does not instantiate `GameEngine`. Keep that distinction explicit when changing or documenting engine behavior.

## Responsibilities
- Maintain frame-rate-independent stepping and guard against large time jumps after tab suspension.
- Preserve world-space entity positions when the camera moves.
- Keep keyboard and touch input compatible and avoid stuck controls on blur/visibility changes.
- Maintain documented scene, input, camera, collision, and lifecycle APIs for consumers of `GameEngine`.
- Coordinate collision/platform semantics with player and world modules.

## Integration rules
- Do not add a second animation loop to `main.js` or another specialist module.
- Before claiming an engine feature is used by the game, verify the integrated runtime imports and calls it.
- Deliver focused tests for the engine module and integration tests when behavior affects `createGameRuntime`.
