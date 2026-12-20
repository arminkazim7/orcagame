# Remaining Gameplay Work

This plan turns the canonical mechanic backlog and release checklist into actionable follow-up work. It does not claim that any item is implemented or accepted. Keep `docs/level-design/MECHANIC_BACKLOG.md` as the source of truth for mechanic status.

## Track 1 — Close implemented mechanics

These mechanics have substantial runtime and focused test coverage, but remain in progress until the outstanding verification is complete.

### 1. Current surfing (Levels 1–3)
- Run the focused current-surf and co-op tests, then the full `npm test`, `npm run check`, and `npm run build` commands from `src/`.
- Play all three levels in a real browser, including two-player co-op.
- Tune speed bonus, counter-steering, wake readability and synthesized cue volume.
- Verify surf state clears correctly on current exit, level transition, pause/recovery and save restore.
- Update the mechanic backlog only after recording the actual results.

### Seedshot prototype (Level 1 — optional route)
- Run the focused Seedshot runtime and Living Reef integration tests, followed by the full test/check/build sequence.
- Verify hit radius and swept collision with ordinary and double-shot projectiles; confirm prerequisite feedback is clear.
- Play solo and co-op in a browser. Check the target ring, shelf readability, one-way collision and the 14-second retraction window.
- Verify that active timers survive save/restore, old saves cannot preserve a permanent temporary shelf, and the optional shelf never blocks the required objective.

### 2. Magnetic field control (Levels 4–6)
- Run focused magnetic-field tests and the full test/check/build sequence.
- Verify off/attract/repel controls, prerequisite shutdown, linked cradles and recovery in browser.
- Exercise solo and co-op play, including save migration and restore.
- Confirm objects remain bounded and only authored/allowlisted targets are affected.

### 3. Advanced echo navigation (Levels 7–9)
- Run `node --experimental-default-type=module --test tests/worlds/EchoNavigation.test.mjs`, then the full test/check/build sequence.
- Verify simultaneous co-op sonar pulses, independent origins and release/re-press edge tracking.
- Check material feedback, absorbing-rock occlusion, relay routing, hidden receiver reveals, accessibility and performance in browser.
- Record actual CI and browser results before marking the mechanic done.

### 4. Creature cooperation (Levels 10–12)
- Improve companion navigation around obstacles without compromising safe-distance recovery.
- Verify follow, wait and assist commands in solo and co-op play.
- Run focused and full tests/build, then tune species-specific movement and feedback in browser.

## Track 2 — Complete authored campaign extensions

### 5. Light refraction side challenge (Level 14)
- Add an optional, solo-solvable prism/refraction challenge to Drifting Ice Fields.
- Reuse the bounded shared light tracer; author distinct branch colours/intensities and receiver goals.
- Include clear non-colour-only feedback, a recoverable puzzle route and focused integration tests.
- Verify the challenge does not block the main level objective and behaves consistently in co-op.

### 6. Pressure boss interaction (Levels 16–18)
- Define fair, readable pressure interruption windows for boss telegraphs and recovery.
- Keep pressure effects bounded and deterministic; do not allow permanent boss stun-locks.
- Add tests for interruption timing, cooldowns, recovery and co-op ownership.
- Tune object collision and boss feedback in browser.

### 7. Zone 7 gravity completion (Levels 19–21)
- Finish the remaining player-directed gravity behaviour only where it is required by the authored designs.
- Verify all three Nordic levels' puzzle composition, object collision, prerequisites and recovery.
- Preserve solo solvability and save/restore compatibility.
- Run focused and full verification plus a browser playthrough.

## Track 3 — Shared boss systems

### 8. Reusable boss station and phase controller (P1)
- Specify a data-driven contract for stations, boss phases, telegraph/recovery windows and safe interaction windows.
- Integrate with existing boss health, attack-state hooks, puzzle completion and co-op actor rules.
- Define save/restore policy for active encounters and phase transitions.
- Add unit/integration coverage for all supported transitions and failure/recovery paths.
- Pilot the system in one guardian encounter before migrating additional bosses.

## Verification and release gates

For every implementation task:
1. Add focused regression tests alongside the change.
2. Run `npm test`, `npm run check` and `npm run build` from `src/`.
3. Confirm GitHub Actions for the exact branch head; absence of a run is not a pass.
4. Perform browser acceptance for gameplay, co-op, audio, accessibility and save/restore where relevant.
5. Update the mechanic backlog and `docs/project/architecture/INTEGRATION_STATUS.md` with verified results only.

Browser-only acceptance must remain explicitly outstanding until a real browser playthrough has been performed. Automated tests alone do not establish release readiness.
