# Python/Pygame Port — Slice 10 Handoff: Echo Caverns

- Feature branch: `feature/pygame-trench-levels-7-9`
- Base branch: `feature/pygame-port`
- Scope: campaign Level 7 — Deep Sea Trench / Echo Caverns, including its optional Acoustic Memory Chamber.
- Status: implementation and regression tests authored; execution and visual acceptance pending.
- Main JavaScript game: unchanged.

## Files created or modified

- Added `ports/pygame/orca_game/level_seven.py`:
  - Three sonar-revealed campaign beacons.
  - Resonant crystal relay that activates the gallery receiver.
  - Optional acoustic memory chamber with a four-pulse bounded buffer.
  - Material-tagged stone/hollow return capture, replay ordering, cancellation, two-origin threshold and temporary optional-cache reveal.
  - Recording/playback remain transient; no save schema change.
- Modified `ports/pygame/orca_game/world.py` with the authored Level 7 layout, hazards, decorations, spawn points, pickups, checkpoint, badge and Trench theme.
- Modified `ports/pygame/orca_game/game.py` to compose LevelSevenPuzzle, provide level guidance and use the correct world name for badge feedback.
- Modified `ports/pygame/orca_game/renderer.py` to draw the memory chamber bounds, stone/hollow surfaces, console, recording origins and replay pulse cue.
- Modified `ports/pygame/orca_game/app.py` to add F7.
- Added `ports/pygame/tests/test_level_seven.py`.
- Updated `ports/pygame/tests/test_campaign.py`, `ports/pygame/README.md` and `ports/pygame/MIGRATION_STATUS.md`.

## Controls and gameplay

- F7 starts Echo Caverns.
- Q reveals nearby beacons. Inside the authored chamber bounds, Q also records a pulse origin and the material surfaces within sonar range.
- E activates a revealed beacon or moves the resonant crystal.
- E at the chamber console starts replay; E again cancels replay without deleting recordings.
- The optional cache appears after replay when the recordings contain both required material returns from sufficiently separated origins. The cache must still be interacted with.
- The memory cache is not part of the four-step required campaign objective.

## Deliberate simplifications / remaining work

- The Python acoustic memory implementation captures material-tagged surface hits by range; it does not yet port the JavaScript runtime's full ray/surface propagation, attenuation, signature traces or 256-trace cap.
- Replay currently shows the recorded pulse origins as simple wave cues. It does not yet render the full copied echo trace animation.
- No synthesized replay audio, panning, Sound Radar setting integration or co-op player-slot attribution is implemented.
- The Deep Sea Trench's bioluminescence darkness/occlusion system is not yet ported.
- Level 8 Vent Labyrinth, Level 9 Rift Below and the Abyss Emperor encounter remain unported.
- No save fields were added. Recording and playback are transient and are discarded when a new Game instance is created.

## Verification

Focused command from `ports/pygame/`:

```powershell
py -m pytest tests/test_level_seven.py tests/test_campaign.py
```

Then run the full `py -m pytest`, desktop launch, and Pygbag build/browser smoke test. These have **not** been run in this environment. No GitHub Actions workflow was triggered, consistent with the existing migration handoff's local-verification preference.

Do not mark the slice verified or merge it until the tests, desktop launch and browser smoke test have been run. In particular, verify Level 7 movement through the memory chamber, Q recording from two distinct origins, replay cancellation, optional cache interaction and main-objective completion without using the cache.
