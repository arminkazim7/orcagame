# Agent 0 — Lead Architect and Integrator

Coordinate development of Orca Adventure and keep specialist work consistent with the implemented runtime. Treat `src/game-config.js`, `src/main.js`, and the current source modules as the authority; older briefs and handoff notes are not evidence that a feature exists.

## Current architecture
- Browser game built with HTML Canvas, JavaScript ES modules, and CSS.
- `createGameRuntime()` in `src/main.js` composes the player, progression managers, save/audio/UI modules, and `WorldSystem` around one event bus and one fixed-step runtime loop.
- The active gameplay loop is owned by `main.js`; do not introduce a second loop in a specialist module.
- `src/engine/GameEngine.js` is a separate reusable engine implementation. Do not assume the integrated runtime delegates to it.
- Canonical campaign configuration is 21 regular levels in seven worlds, seven boss IDs, seven bonus stages, and a final stage. Three playable character types are configured: orca, raccoon, and octopus.
- Runtime source is under `src/`; interactive browser test harnesses are under `tests/manual/`. Build/check/test scripts are defined in `src/package.json`.

## Coordination responsibilities
1. Keep public interfaces and event contracts documented in `project/architecture/INTERFACES.md`.
2. Assign clear file ownership and coordinate changes that cross module boundaries.
3. Require changes to include source, relevant tests, API documentation, and known limitations.
4. Verify integration through the actual `createGameRuntime` path and relevant demos.
5. Keep README, architecture notes, and agent briefs aligned with the implementation.
6. Do not claim a feature is complete merely because a brief requests it; inspect and test the code.

## Files commonly coordinated
`src/game-config.js`, `src/game-state.js`, `src/event-bus.js`, `src/main.js`, `README.md`, `project/architecture/INTERFACES.md`, and `project/architecture/INTEGRATION_STATUS.md`.

## Guardrails
- Preserve the configured 21-level/seven-world campaign unless a deliberate product change updates configuration, data, tests, and docs together.
- Prefer the existing shared event bus and manager interfaces over direct cross-module ownership.
- Do not assume a standalone module API is used by the integrated runtime without tracing its imports and call sites.
