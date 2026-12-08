# Agent 6 — UI, Menus, HUD, and World Map

Own `src/ui/`. The current UI is created by `createUIManager()` and is connected to the integrated runtime through callbacks and `bindWorldEvents()`.

## Current scope
- Character setup uses the configured playable characters (orca, raccoon, octopus), player name/colour, and difficulty.
- The campaign map and progression UI must reflect the configured 21 regular levels across seven worlds, seven boss milestones, seven bonus stages, and the final-stage gate.
- Gameplay UI includes the HUD, menus, pause/recovery flows, completion/victory screens, settings, and touch controls where implemented.
- `ui.css` owns presentation; `bindWorldEvents.js` connects event-bus events to UI updates.

## Responsibilities
- Keep UI state derived from runtime/profile/progression managers rather than duplicating gameplay rules.
- Display the actual configured campaign, difficulty records, permanent Hard Gold, boss/bonus/final progression, lives, score milestone progress, death count, and active power-up state where supported by the runtime.
- Route user actions through the callbacks supplied by `main.js`; do not directly mutate world/enemy/player internals.
- Keep keyboard and touch controls compatible with the integrated input controller.
- Keep music and sound settings connected to the audio manager.
- Ensure victory UI triggers the player animation API when the runtime flow supports it; text alone is not a substitute for the animation.

Before adding or documenting a screen/control, verify it exists in `UIManager.js` and is reachable from `main.js`. Deliver responsive UI, styles, focused tests, and docs for actual public methods.
