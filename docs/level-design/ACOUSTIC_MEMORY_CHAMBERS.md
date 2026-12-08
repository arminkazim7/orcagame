# Acoustic Memory Chambers

**Status:** First optional runtime slice implemented in [draft PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86); automated execution, CI and browser acceptance pending.
**Scope:** Optional Deep Sea Trench secret, first authored in Level 7 — Echo Caverns. This is not a required campaign mechanic.

## Player experience

An acoustic memory chamber stores a small number of sonar pulses made from inside its marked bounds. The player moves to another position, pulses again, then returns to the chamber console and replays the sequence. Wavefronts expand from the original pulse positions, while recorded surface echoes reappear with their material signatures. Comparing the stone and hollow returns from sufficiently separated positions reveals a hidden memory cache.

Controls reuse the existing bindings:
- **Q:** Record a sonar pulse while the player is inside the chamber bounds.
- **E near the memory console:** Replay the last recorded sequence. Press E again at the console to cancel playback.
- The console prompt shows the current recording count and whether enough pulses have been recorded to replay.

## Runtime design

The feature extends `PuzzleSystem`; it does not create a second acoustic propagation engine.

An authored `acousticMemory` definition contains:
- Stable chamber ID, world-space rectangular bounds and console position/radius.
- A bounded recording count (2–5 pulses), per-pulse echo cap and replay interval.
- Required acoustic surface IDs, minimum pulse count, minimum number of distinct origins and minimum origin separation.
- One authored hidden reveal device and its reveal duration.

Each recording keeps the original player slot, origin, sonar range, record time and an immutable copy of the in-bounds surface echo traces. The shared co-op buffer preserves the slot and origin of every contributing player. Oldest recordings are removed when the buffer is full.

Playback copies the recording list before running. It creates expanding origin wavefronts and reuses the existing echo-trace renderer with a replay treatment. The playback path does not call live sonar propagation and cannot activate receivers, damage actors or emit a new live sonar pulse. Replayed pulses emit their own acoustic-memory events. The composition root uses the existing synthesized call-response cue and panned sonar pings; pings respect the Sound Radar setting and normal sound-effects mute state.

When playback finishes, the solution checks that all required surface IDs were captured, the minimum number of pulses exists, and the number of sufficiently separated origins meets the authored threshold. Success briefly reveals the authored cache. The player must still interact with the cache; replay itself never activates it. The revealed optional memory-locked cache remains interactable even after the required three-beacon puzzle is complete.

## Level 7 authoring

Level 7 adds the optional `echo-cavern-memory` chamber near the crystal arch:
- Bounds: x=2050–2710, y=200–430.
- Console: x=2380, y=370.
- Four most recent pulses; at most 12 recorded surface echoes per pulse; 650ms between replay pulses.
- Required returns: `memory-west-stone` and `memory-east-hollow`.
- Solution: at least two pulses from at least two origins separated by 220 world units.
- Reward: `memory-cache`, a hidden, memory-locked optional activate device revealed for 9 seconds.

The cache is excluded from Level 7's required-device list and does not change the three-beacon completion objective.

## State and save policy

Recording buffers, active playback and replay waves are transient. They reset when a puzzle starts or a saved puzzle snapshot is restored. They are intentionally absent from `PuzzleSystem.serialize()`, so no portable save schema migration is required. The optional cache is an ordinary puzzle device; its activated state uses the existing puzzle snapshot and `optionalOnRestore` supports saves created before the device existed.

## Validation and bounds

The authored definition is rejected unless:
- Chamber bounds and console coordinates are finite and bounded.
- The console is inside the chamber.
- Pulse count, replay interval and per-pulse echo limits fall within supported ranges.
- The reveal target exists, is hidden, memory-locked, non-external and interactable.
- Every required surface ID exists and its centre lies inside the chamber.
- Solution pulse/origin thresholds and reveal duration are valid.

Live echo traces retain the existing global 256-trace cap. Playback copies at most the authored number of pulses and echoes per pulse.

## Events

- `puzzle.acousticMemoryRecorded`
- `puzzle.acousticMemoryPlaybackStarted`
- `puzzle.acousticMemoryPulseReplayed`
- `puzzle.acousticMemoryPlaybackCompleted`
- `puzzle.acousticMemoryPlaybackCancelled`
- `puzzle.acousticMemorySolved`

The replay events are not live sonar events and do not imply puzzle-device state changes.

## Verification

Focused regression coverage is authored in:
- `tests/worlds/AcousticMemoryChambers.test.mjs`
- `tests/integration/acoustic-memory-audio.test.mjs`

Run from the repository root:

```sh
node --experimental-default-type=module --test tests/worlds/AcousticMemoryChambers.test.mjs tests/integration/acoustic-memory-audio.test.mjs tests/worlds/PuzzleSystem.test.mjs tests/worlds/PuzzleLevels.test.mjs
```

Then run the full project test, check and build gates locally, and complete the browser cases in `VERIFICATION_PLAN.md`. GitHub Actions are intentionally not part of this workflow. These checks have not yet been executed for this branch. In particular, reachability, visual readability, audio timing/mix, co-op replay, cancellation and save/restore still require browser acceptance.
