# src/ui/ — implemented requirements

Read `../AGENTS.md` and the repository `AGENTS.md` first. The API reference is the last section of this file. The code wins over this file.

## UIManager.js — DOM menus, HUD, profile, atlas, touch controls
Requirements implemented:
- **Construction.** `new UIManager({ root, runtime, onStartLevel, onStartBonusLevel, onStartFinalLevel, onStartTideTrial, onMainMenu, onInput })` throws `TypeError` without a DOM root or the composed runtime. One delegated `click`/`change`/`pointer*` listener set on the root; `dispose()` releases every held control, cancels previews and the caption timer and removes listeners. Styles are injected from `ui.css`. All dynamic text is HTML-escaped (`esc`).
- **Screens.** Main menu (start, Tide Trials, player count 1/2, atlas, load, save, settings, controls), character setup, Expedition Atlas (world map), Expedition Journal, Seven Echoes (bonus campaign), bonus/boss/level/final/Tide-Trial victory, pause, controls reference, settings, profile (badges), recovery, load-save, level introduction. Each screen is built by `#shell(title, body, subtitle)`, which focuses the heading for screen readers.
- **Character setup.** Name, palette (five) and character (all `GAME_CONFIG.playableCharacters`) with an animated preview (an `Orca` drawn on a canvas), description and backstory; difficulty choice. Entering the cheat name `GTA6` unlocks all levels, the bonus campaign and all badges and sets `cheatUnlocked`. Setup changes difficulty only with reason `initialization`.
- **Expedition Atlas.** Seven world bands with three level nodes each (`locked` / `available` / `green` (easy clear) / `gold` (hard clear)), a guardian marker per world (locked / awakened / fallen), discovery/gold/guardian counts, legend, Orcalord banner, journal link and the secret Seven Echoes entry, which opens only when all 21 badges are owned.
- **Journal.** Per realm: found/total/percent bar, one card per catalogue entry (unknown until logged; field-note link only after discovery) and the realm's pod-marking reward. `showSpeciesLogged` writes the "Species logged" notice.
- **Bonus campaign.** Seven echo cards (enter/replay) gated by all 21 badges; the Convergence entry appears only when `isFinalStageUnlocked()`; bonus victory offers Next Echo (stages 1–6) or return to the atlas (stage 7).
- **Tide Trials.** Daily puzzles generated offline per UTC day (`generateDailyTideTrials`), three tiers with share code, and a share-code form (`generateTideTrialFromShareCode`) that shows an inline error for bad codes. Generation failure shows a safe "Unavailable" screen with retry.
- **HUD.** `updateHUD({level, world, difficulty, bossHealth, playerName})` renders one thin strip of icon chips (player, world glyph + level, mode, lives, score with next-life meter, deaths, power-up, boss health). Full wording lives in `title`/`aria-label`. Without a `document` it returns a plain object (Node tests).
- **Gameplay overlay.** `showGameplay` adds status regions (`aria-live`) for sonar captions, level-motif progress and journal notices, the profile and pause buttons and the mobile controls. `showMotifProgress({label, solved, total, completed})` shows ●/○ progress and hides when there is no motif. `formatSonarCaption(event, player)` produces `Echo: <above|below>, <left|right|ahead>, <close|far>`; `showSonarCaption` queues at most 6 captions, 1.2 s each.
- **Level introductions.** `showLevelIntroduction(n)` shows the authored story (throws `RangeError` without one) and `pendingLevel`; introductions can be disabled in settings (`showLevelIntroductions`), in which case levels start immediately.
- **Pause and settings.** Pause sets `state.gameplay.paused` and pauses audio; Resume reverses both. Settings toggles: music, sound effects, Sound Radar, sonar captions, level introductions. Save is hidden for Tide Trials. Controls page documents solo and co-op keys (keep in step with `input/controls.js`).
- **Touch controls.** Mobile buttons (move, swim up/down, shoot, three calls) use pointer events with capture and a per-pointer map so multi-touch and shared keys stay correct; keyboard/assistive clicks (`detail===0`) synthesise a short press.
- **Co-op toggle.** The main-menu player button calls `runtime.setPlayerCount`.
- **Profile.** Badge artwork for all 21 levels (earned/locked) and a return-to-dive path that unpauses.
Rules: UI never reaches into world internals; world code talks to it through the bus via `bindWorldEvents.js`. New screens need keyboard focus handling and escaped text.
Tests: `tests/ui/ui.test.mjs` and the related files under `tests/ui/`, `tests/integration/sound-radar.test.mjs`.

## ui.css
- Single stylesheet bundled by `build.mjs`: panels, buttons, atlas, journal, HUD chips, gameplay overlay (transparent, pointer-events none except controls), responsive rules for narrow screens and the mobile control bar.

## bindWorldEvents.js — simulation → UI wiring
- `bindWorldEvents(bus, ui)` returns an unsubscribe function (no-op without a UI). Mapping: `world.entered` → `showGameplay` + `updateHUD`; `hud.updated` → `updateHUD`; `level.completionScreen` by kind (`final-ending`, `bonus-victory`, `tide-trial-victory`, `boss-victory`, `victory`) → the matching screen; `recovery.required` → `showRecoveryScreen`. The world never holds a UI reference. Missing UI methods are tolerated.

## index.js
- Re-exports `UIManager`, `createUIManager`.

## API reference — UI API

The UI layer is a DOM presentation adapter. It does not own physics, combat, collision, level state, progression rules, audio synthesis, or save validation. It consumes the integrated runtime and forwards user intent through callbacks / manager APIs.

### Setup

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

### Public API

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

### Integration callbacks

- `onStartLevel(level)` is called after selecting an unlocked map node or Continue. The UI does not instantiate a level.
- `onInput(action)` receives `{type:'profile'|'startLevel'|'resume'|'recover'|'control', ...}`. Mobile controls report press and release separately.
- `onMainMenu()` is called when returning to the main menu.

The settings screen calls `AudioManager.setMusicEnabled` and `setSoundEnabled`. Save / Load uses the `SaveManager.downloadSave()` and `loadSave(File)`; load applies only after `SaveManager` validation. `showVictory` uses the player's real animation API, not a substitute text animation.

### Limitations

The mobile control strip emits input actions but does not implement movement or shooting. Browser visual acceptance and touch-device testing are tracked in `docs/project/ACCEPTANCE_AND_VERIFICATION.md`. Screen-level requirements and guarding tests are in `docs/js-reference/ui/AGENTS.md`.
