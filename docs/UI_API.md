# UI API

The UI layer is a DOM presentation adapter. It does not own physics, combat, collision, level state, progression rules, audio synthesis, or save validation. It consumes the integrated runtime and forwards user intent through callbacks / manager APIs.

## Setup

```js
import { createGameRuntime } from './src/main.js';
const runtime = createGameRuntime({
  canvas: document.querySelector('#game'),
  uiRoot: document.querySelector('#game-ui'),
  onStartLevel: level => startLevelWorld(level),
  onInput: action => inputRouter(action)
});
runtime.ui.showMainMenu();
```

Include `src/ui/ui.css` in a bundled build or let `UIManager` install its stylesheet link relative to the ES module. No third-party runtime dependencies are used.

## Public API

- `showMainMenu()` — Start Adventure, Tide Trials, player count, World Map, Load Save, Save Game, Settings and Controls (the Controls page is reachable from the pause menu too).
- `showCharacterSetup({name, colour, difficulty, characterType})` — player profile, palette and mode selection with a preview of the selected playable character.
- `showWorldMap()` — 21 level nodes on one connected route, seven boss markers, permanent Hard Gold / Easy-only / available / locked status, and Orcalord indicator.
- `showJournal()` — locked silhouettes and discovered field notes grouped across all seven realms, with per-realm progress bars and pod-marking crests earned on complete discovery. The Journal clarifies that realm labels are thematic groupings, not biological habitat claims.
- `showSpeciesLogged({species})` — announces a newly discovered creature in the gameplay status region.
- `updateHUD(data)` — player, world, level, difficulty, lives, score, next score-life progress, deaths, power-up and optional boss health.
- `showVictory({level, animation, playerName})` — invokes `player.triggerVictoryAnimation()` on the live runtime player and displays the animation in a dedicated canvas preview.
- `showBossVictory({bossId, level, playerName, animation})` — invokes the player victory animation.
- `showFinalEnding({playerName})` — invokes `grand victory leap`.
- `showRecoveryScreen({difficulty})` — offers Easy/Hard selection using the permitted `all-lives-lost` difficulty boundary.
- `showPauseMenu()`, `showSettings()`, `showLoadSave()`, `showMobileControls()`, `mountMobileControls()`, `dispose()`.

`showJournal()` reads the shared `runtime.profile.journalSpecies` list; it does not own discovery or persistence. `updateHUD` inserts/replaces a HUD in the UI root's `.orca-ui` shell. Call it when the runtime state changes. `bossHealth` is a percentage (0–100).

## Integration callbacks

- `onStartLevel(level)` is called after selecting an unlocked map node or Continue. The UI does not instantiate a level.
- `onInput(action)` receives `{type:'profile'|'startLevel'|'resume'|'recover'|'control', ...}`. Mobile controls report press and release separately.
- `onMainMenu()` is called when returning to the main menu.

The settings screen calls `AudioManager.setMusicEnabled` and `setSoundEnabled`. Save / Load uses the `SaveManager.downloadSave()` and `loadSave(File)`; load applies only after `SaveManager` validation. `showVictory` uses the player's real animation API, not a substitute text animation.

## Limitations

The mobile control strip emits input actions but does not implement movement or shooting. Browser visual acceptance and touch-device testing are tracked in `project/ACCEPTANCE_CHECKLIST.md`. Screen-level requirements and guarding tests are in `src/ui/AGENTS.md`.
