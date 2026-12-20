# F-06 Ecosystem Puzzles Handoff

- Agent number and module: F-06 first-slice implementation; environmental puzzle runtime and Anemone Gardens level data
- Source files created/modified: `src/worlds/puzzle-data.js`, `tests/worlds/PuzzleSystem.test.mjs`, `docs/FEATURE_BACKLOG.md`, `docs/level-design/PUZZLE_RUNTIME.md`, `docs/project/architecture/INTEGRATION_STATUS.md`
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


## 2026-12-15 — Pygame authored custom ecosystem runtime integration

- Wired custom predator-prey profiles through the normal Game simulation caller into a capture-to-school bridge in CustomLevelPuzzle. Only a captured prey actor with an explicit matching group ID can dispatch a scatter event; protected actors and unrelated groups do not trigger it.
- Created a bounded SchoolMemberRuntime for the authored group using the profile's refuge centres as deterministic scatter destinations. Member positions are committed back to the same live predator/prey roster, and a compatible active predator renews the scatter hold while it remains within the prey's perception range. The school reforms toward its saved anchor after the threat clears.
- Added the school runtime to the existing custom ecosystem checkpoint. It stores individual member positions/velocities, destination assignments, scatter/reform timers, processed event IDs and the reform anchor. Restore constructs candidate predator/school runtimes, validates them, then commits the combined state.
- Added test_custom_scatter_capture_moves_school_and_round_trips_live_member_state; extended SchoolMemberRuntime snapshots to preserve the reform anchor.
- No campaign predator/prey roster was invented. The behavior remains optional, and no mandatory objective is gated by predators, school scatter or co-op.
- Verification: the new tests and compile check have not been run in this editing session. The uploaded 1,358-test report predates this branch and is not evidence for these changes. CI, desktop play and Pygbag/browser acceptance remain required.
- Limitation: refuge selection uses directly reachable authored refuge approaches; it is not general multi-waypoint pathfinding around arbitrary level geometry.
