# Orca Adventure audio module

All audio is original, synthesized at runtime with the Web Audio API. No copyrighted music, copied effects, external audio files, or third-party dependencies are used.

## Files

- `src/audio/AudioManager.js` — synthesizer, music scheduler, sound effects, settings, and lifecycle.
- `src/audio/index.js` — module exports.
- `tests/audio/AudioManager.test.mjs` — automated API and behavior tests.

## Quick integration

```js
import { AudioManager } from './audio/AudioManager.js';

export const audio = new AudioManager({ musicEnabled: true, soundEnabled: true });

// Call once from a real user gesture (Start button / first pointer or key action).
startButton.addEventListener('click', async () => {
  await audio.unlockAudio();
  audio.playMusic();
});

// Event bus wiring (adapt event names to the runtime event contract).
events.on('player.jump', () => audio.playSound('jump'));
events.on('player.shoot', () => audio.playSound('shoot'));
events.on('player.call', ({ call, pan, pitch }) => audio.playCall(call, { pan, pitch }));
events.on('puzzle.callResponse', () => audio.playSound('callResponse'));
events.on('enemy.defeated', () => audio.playSound('enemyDefeat'));
events.on('powerup.collected', () => audio.playSound('powerUp'));
events.on('bonusLife.collected', () => audio.playSound('bonusLife'));
events.on('player.damaged', () => audio.playSound('playerDamage'));
events.on('checkpoint.activated', () => audio.playSound('checkpoint'));
events.on('boss.started', ({ bossId }) => audio.playBossMusic(bossId));
events.on('boss.damaged', () => audio.playSound('bossDamage'));
events.on('boss.defeated', () => {
  audio.stopMusic();
  audio.playSound('bossDefeat');
  audio.playVictoryFanfare();
});
events.on('level.completed', () => {
  audio.playSound('levelComplete');
  audio.playVictoryFanfare();
  // The level-complete event should be emitted once per level completion.
});

// Settings and lifecycle.
audio.setMusicEnabled(gameState.settings.musicEnabled);
audio.setSoundEnabled(gameState.settings.soundEnabled);
// On pause: await audio.pauseAudio(); On unpause: await audio.resumeAudio();
// On application teardown: await audio.dispose();
```

## Public API

| Method | Behavior |
|---|---|
| `playMusic()` | Starts/restarts looping gameplay music. |
| `setLevelMotif(levelOrEchoId, solvedDeviceIds, { completed? })` | Rebuilds a campaign or Echo motif from solved puzzle device IDs; Echo IDs use `echo-1` through `echo-7`. Restoring `completed: true` restores the resolved HUD state without replaying the cadence. Unsupported IDs clear the motif. |
| `completeLevelMotif()` | Schedules the motif's one-shot completion cadence. If audio is locked, paused or muted, the cadence waits until music can resume. |
| `stopMusic()` | Stops the active music scheduler and clears pending music. |
| `playBossMusic(bossId)` | Replaces normal music with the looping theme mapped to a boss id: the seven campaign guardians (`coral-warden` … `frost-jotunn`), the seven echo-boss ids and `primordial-convergence`. Throws `RangeError` for any other id (including bare track names such as `boss-3`). |
| `playBonusMusic(index)` | Plays the remixed Echo track `echo-1` … `echo-7`; throws `RangeError` outside 1–7. |
| `playConvergenceMusic()` | Plays the final-stage `convergence` track. |
| `playSound(soundId)` | Plays a named synthesized effect; returns `false` if disabled, locked, paused, or unknown. |
| `playCall(callId, { pan?, pitch? })` | Synthesizes an original `pulse`, `whistle` or `contact` call. Pan is clamped to −1…1; pitch is clamped to 0.75…1.35. Returns `false` if sound is disabled, locked, paused or the call ID is unknown. 
| `playSonarPing({ pan?, intensity?, delay? })` | Plays one short, synthesized positional sonar return when Sound Radar is enabled. Pan is clamped to −1…1, intensity to 0.12…1 and delay to 0…600ms. Returns `false` if sound is disabled, locked or paused. |
| `playVictoryFanfare()` | Plays a short original completion fanfare. |
| `setMusicEnabled(enabled)` | Toggles music independently from effects. |
| `setSoundEnabled(enabled)` | Toggles effects independently from music. |
| `pauseAudio()` / `resumeAudio()` | Suspends and resumes audio; active music resumes from the beginning of its loop. |
| `unlockAudio()` | Must be called from a user gesture to satisfy browser activation restrictions. |
| `setMasterVolume(0…1)` | Sets overall output level. |
| `dispose()` | Stops scheduling and closes the audio context. |

### Sound IDs

`jump`, `shoot`, `enemyDefeat`, `powerUp`, `bonusLife`, `playerDamage`, `checkpoint`, `currentSurf`, `seedshotGrow`, `seedshotRetract`, `callResponse`, `bossDamage`, `bossDefeat`, `levelComplete`, `victory`.

Orca Voice integrates `playCall('whistle')`, `playCall('pulse')` and `playCall('contact')`. Low pulse uses V / Numpad + and briefly nudges nearby flyer, clownfish, angelfish and lanternfish away from the call origin; it causes no damage and does not affect larger enemies or bosses. Whistle calls use C / Numpad * and the WHISTLE touch control; in Anemone Gardens, the nearest authored glowfish school within its configured radius follows the caller for a short, transient interval, then resumes its route. A responding school emits `puzzle.schoolCalled`, a synthesized response chime and a distinct SCHOOL RESPONDS ring/caption. Contact calls use B / Numpad − and the CONTACT CALL touch control. A contact call rallies companions within 900 world units to follow the caller and, in co-op, sends a synthesized response plus a dotted POD RESPONSE cue to a partner within range. The `player.callHeard` event is emitted only for the receiving partner; it does not recursively trigger another call. Data-authored harmony gates combine two different call types from two distinct players inside a bounded time window; they emit `puzzle.harmonyGateOpened` and a visible HARMONY ring/caption. When only one player is active, an optional authored fallback device can open the same gate.

### Boss music

Tracks `boss-1` … `boss-7`, `echo-1` … `echo-7` and `convergence` are defined (see `src/audio/AGENTS.md`). Calling `playBossMusic` stops the previous scheduler before starting the new theme. A boss theme loops until `stopMusic`, another track request, or audio pause. On boss defeat, the integration layer should stop the boss theme and play the boss-defeat/fanfare sequence, then call `playMusic()` when regular gameplay resumes.

## Sound Radar and captions

The Settings screen exposes independent **Sound Radar** and **Sonar captions** toggles. Sound Radar is enabled by default and controls positional sonar-return audio and off-screen edge indicators. Sonar captions are enabled by default and announce each revealed device with a concise direction and distance cue (for example, “Echo: right, close”) in an accessible live region. Captions remain available when Sound Radar is disabled or sound effects are muted. Both preferences are included in portable saves; older saves default both options to enabled. The integrated event path uses each `puzzle.sonarTarget` event's world-space origin to calculate stereo pan, clamps direction to the stereo field and staggers returns by horizontal offset. Sound Radar controls positional ticks and off-screen markers; captions are independently controlled and remain usable when effects are muted. The composition-root regression test is `tests/integration/sound-radar.test.mjs`.

## Browser constraints

Browsers may block audio until a user gesture. The module does not try to bypass that policy: call `unlockAudio()` from Start or another direct interaction. Music requests made before unlock are retained as a single pending request. Repeated track requests replace the old scheduler, avoiding duplicate music loops. Music and SFX have separate gain nodes and settings.

## Integration note

The shared event names are defined in `project/architecture/INTERFACES.md`. Bonus Life is a separate `bonusLife.collected` event, not a `powerup.collected` subtype. The integrated runtime is the authoritative example of event wiring.


## Adaptive level song (F-02)

`src/audio/level-motifs.js` defines adaptive motifs for all 21 campaign levels and seven Echo Trials. Coral Coast levels 1–3 use hand-authored phrases; later levels derive bounded note sequences from each puzzle's authored required-device order and the scale assigned to its realm. Each required puzzle device maps to one synthesized note. The composition root listens to `puzzle.deviceChanged` and adds a note only when its device becomes active; the active notes repeat as bounded layers over the existing gameplay or Echo track, using the single active scheduler. Motifs longer than eight notes use the full base-track phrase so every required-device note can be heard. `puzzle.completed` schedules a short completion cadence.

Motif progress is transient and derived from existing puzzle device states. On save restore, the composition root rebuilds the active campaign or Echo notes from the restored `puzzle.states`; completed-puzzle state is restored without replaying its cadence. No portable-save schema change is needed. The gameplay HUD displays non-colour progress pips and a completion label, so the progression remains visible with music muted. All 21 main-campaign levels and all seven Echo Trials have distinct data-authored motifs. Echo notes are derived from each bonus puzzle's required-device order and a realm-specific remix scale, and are layered over that Echo's existing bonus music track. The final Convergence remains separate.

Regression coverage: `tests/audio/AudioManager.test.mjs` and `tests/integration/adaptive-level-song.test.mjs`. Automated tests/build and browser audio acceptance must still be run before F-02 is marked Done.
