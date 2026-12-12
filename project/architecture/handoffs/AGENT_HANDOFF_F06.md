# F-06 Ecosystem Puzzles Handoff

- Agent number and module: F-06 first-slice implementation; environmental puzzle runtime and Anemone Gardens level data
- Source files created/modified: `src/worlds/puzzle-data.js`, `tests/worlds/PuzzleSystem.test.mjs`, `docs/FEATURE_BACKLOG.md`, `docs/level-design/PUZZLE_RUNTIME.md`, `project/architecture/INTEGRATION_STATUS.md`
- Public API (exports, args, return values, events): No public API changes. Reuses `PuzzleSystem` school whistle attraction, creature-aware pressure plates, existing gate conditions and existing `puzzle.schoolCalled` / `puzzle.plateActivated` events.
- Dependencies and expected interfaces: Existing Orca Voice whistle input; data-authored glowfish school route; plate `acceptCreatures` and `latch`; level gate condition evaluation.
- State fields read: Existing school runtime position/call-follow state; puzzle device states; plate occupancy and hold timers.
- State fields this module may mutate: No new runtime fields. Existing school position and temporary call-follow fields; existing plate state/hold-time fields.
- Setup and usage instructions: In Anemone Gardens (Level 2), complete the authored garden route, whistle near the glowfish school, then allow its temporary caller-follow window to expire. It resumes its route and latches the optional creature-only plate, opening the upper grotto gate. Sonar can reveal the optional cache beyond the gate.
- Test command: `node --experimental-default-type=module --test tests/worlds/PuzzleSystem.test.mjs`
- Tests actually executed: None, per instruction to finish implementation except verification.
- Passed / failed / not run: Focused test, full `npm test`, `npm run check`, `npm run build` and browser acceptance are not run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): First F-06 slice implemented, regression test added but untested. Full F-06 remains partial; additional attractor/repeller and predator/prey behaviours are not implemented.
- Known issues and limitations: School navigation follows its existing authored waypoint route; obstacle-aware navigation and richer species behaviours remain outside this slice. Browser playtesting must confirm route readability, recovery and solo/co-op behaviour.
- Integration notes and initialization order: No initialization-order or save-schema changes. The creature plate uses existing puzzle snapshot handling. Gate and cache are optional and do not enter the required-device list.

## F-06 continuation: deterministic prey recovery

- Added matching pure `stepPreyRecovery` / `step_prey_recovery` transitions for `respawn_at_origin`, `return_to_school`, and `remain_absent`.
- Recovery waits two seconds, restores to the authored origin or school/home point, then applies a 1.5-second hunt-immunity grace period. This prevents immediate recapture while retaining eventual eligibility.
- JavaScript puzzle snapshots and Pygame LevelTwoPuzzle's scoped predator-prey snapshot both include recovery timers and authored origin/home state; restore validates recovery policy/timer consistency. Neither API claims to serialize the complete campaign/level state.
- Added mirrored helper and integration tests for recovery, cooldown expiry and anti-repeat behavior.
- Local test execution remains unverified; check PR CI before merging.
