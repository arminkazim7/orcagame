# Acoustic Memory Chambers — Progress Handoff

- Feature branch: `feature/acoustic-memory-chambers`
- Base: `main`
- Feature status: First optional Level 7 implementation slice authored; verification pending.
- Required campaign status: Unchanged. The memory cache is optional and is not included in Level 7 required devices.
- Pull request: [Draft PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86) — open, unmerged, mergeable. Repository review checkpoint: PR head `3dfc2ee6d81867ab0e9caf16cc052f016aa5cc4c` (2026-12-08; documentation checkpoint). Refresh the PR head before any further edits. Do not merge until local automated and browser verification gates pass. Per user preference, do not use GitHub Actions; record local command results instead.

## Completed steps

| Step | Scope | Status |
|---|---|---|
| 1 | Extend PuzzleSystem with bounded in-chamber sonar recording, multi-origin pulse metadata, ordered visual replay, memory-only solution check, cancellation and one-per-update replay timing | Implemented; regression coverage authored for large-dt timing; execution pending |
| 2 | Author optional Level 7 Echo Caverns memory chamber, required material surfaces and locked cache | Implemented; level-authoring regression test authored |
| 2a | Keep the revealed cache interactable after the main three-beacon objective is complete | Implemented; post-completion interaction regression authored |
| 3 | Integrate replay audio through existing AudioManager sonar pings/call-response and Sound Radar setting | Implemented; audio integration test authored |
| 4 | Update mechanic brief, puzzle runtime contract, World 3 / Level 7 design, mechanic backlog, event contract and verification plan | Documented |

## Source files created/modified

- Modified `src/worlds/PuzzleSystem.js`
- Modified `src/worlds/puzzle-data.js`
- Modified `src/main.js`
- Created `tests/worlds/AcousticMemoryChambers.test.mjs`
- Created `tests/integration/acoustic-memory-audio.test.mjs`
- Created `docs/level-design/ACOUSTIC_MEMORY_CHAMBERS.md`
- Modified `docs/level-design/PUZZLE_RUNTIME.md`
- Modified `docs/level-design/FIRST_THREE_STAGES.md`
- Modified `docs/level-design/MECHANIC_BACKLOG.md`
- Modified `docs/project/architecture/INTERFACES.md`
- Modified `docs/project/architecture/INTEGRATION_STATUS.md`
- Modified `docs/project/VERIFICATION_PLAN.md`
- Modified `README.md` (Deep Sea Trench world description)
- `docs/project/architecture/handoffs/ACOUSTIC_MEMORY_CHAMBERS_HANDOFF.md` — current resumption point.

## Review checkpoint (2026-12-08)

- Inspected the current PR head `f81b83b` across `PuzzleSystem`, Level 7 puzzle data, composition-root audio handlers, renderer, tests and authored documentation.
- Confirmed the console/chamber boundary and replay waves/traces are rendered by `PuzzleSystem.render`; replay uses copied records and emits distinct acoustic-memory events rather than calling live sonar propagation.
- Confirmed the memory cache is not in the Level 7 required-device list and its post-completion interaction has a regression test.
- No code blocker was established by static review. This is not a substitute for executing the test suite or playing the level.
- Attempted to obtain a local checkout for test execution; the clone failed because this environment could not resolve `github.com`. No tests, checks, build or browser acceptance are claimed.
- Updated the feature brief and verification plan to use local test/check/build only. GitHub Actions are intentionally excluded per user preference.

## Public API and events

No exported API was added. Puzzle data may include an `acousticMemory` object.

Events:
- `puzzle.acousticMemoryRecorded`: `puzzleId`, `memoryId`, `playerIndex`, current `pulseCount`, `echoCount`.
- `puzzle.acousticMemoryPlaybackStarted`: `puzzleId`, `memoryId`, `actorIndex`, `pulseCount`.
- `puzzle.acousticMemoryPulseReplayed`: `puzzleId`, `memoryId`, `pulseIndex`, original `playerIndex`, `originX`, `originY`, `range`, `echoCount`.
- `puzzle.acousticMemoryPlaybackCompleted`: `puzzleId`, `memoryId`, `solved`, `pulseCount`.
- `puzzle.acousticMemoryPlaybackCancelled`: `puzzleId`, `memoryId`, `actorIndex`.
- `puzzle.acousticMemorySolved`: `puzzleId`, `memoryId`, `deviceId`, `pulseCount`, `distinctOrigins`.

## State and invariants

- Per-PuzzleSystem shared memory buffer, bounded by authored `maxPulses` (2–5).
- Each pulse stores origin, player slot, range, timestamp and bounded copies of in-bounds acoustic surface echoes.
- Only pulses originating within the configured chamber bounds are recorded.
- Playback copies the recorded sequence and runs in deterministic order at the authored interval.
- Replay never reruns sonar propagation, never emits `player.sonarPulse` and never activates puzzle devices.
- Interact at the console toggles replay; cancellation clears only replay effects and preserves the recording buffer.
- Memory-locked hidden target cannot be revealed by normal sonar while its reveal timer is zero.
- Recording/playback/waves are transient and clear on start/restore; they do not alter the portable save schema.
- Level 7's memory cache is optional and not part of `required`.

## Tests and verification

Focused commands authored in the plan:

```sh
node --experimental-default-type=module --test tests/worlds/AcousticMemoryChambers.test.mjs tests/integration/acoustic-memory-audio.test.mjs tests/worlds/PuzzleSystem.test.mjs tests/worlds/PuzzleLevels.test.mjs
```

- Tests actually executed: None. The current environment has no local checkout; an attempted shallow clone failed because `github.com` could not be resolved. GitHub Actions are intentionally not used, per user preference.
- Passed / failed / not run: Not run. No claim of passing.
- Full test/check/build: Not run; execute locally from `src/` when the branch is checked out.
- Browser acceptance: Not run.
- Audio: The existing synthesized call-response and sonar ping path is wired, but timing, pan and mix have not been listened to in a browser.

## Known limits / next work

1. Check out the latest PR branch and run the focused tests; fix any failures before broader work.
2. Run `cd src && npm test`, `npm run check`, and `npm run build` locally. Do not use GitHub Actions.
3. Browser-test Level 7 reachability and chamber prompt; record from two distinct positions; confirm correct/failing solution cases; test playback order and E cancellation.
4. Test co-op recording from both players, audio panning and Sound Radar mute; verify that no replay creates live sonar/device side effects.
5. Regressions also cover large-update playback spacing and interacting with the revealed optional cache after main puzzle completion.
6. Test save/restore during recording/playback and activate the revealed cache; finish the main three-beacon objective without using the optional chamber.
7. Only after verification should the backlog concept be promoted to an implemented/verified status. Do not mark the feature Done or make it mandatory yet.

## Resume instructions

Fetch the latest `feature/acoustic-memory-chambers` branch and [PR #86](https://github.com/testuserforme123777-byte/orcagame/pull/86) first, then read this handoff and `docs/level-design/ACOUSTIC_MEMORY_CHAMBERS.md`. Begin with the focused test command above. Run verification locally only; do not invoke GitHub Actions. Preserve the transient recording/save policy and optional Level 7 scope unless the user changes those requirements.
