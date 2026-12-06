# Specialist Agent Handoff

- Agent number and module: Work checkpoint — next mechanic after magnetic-field prerequisite coverage
- Source files created/modified: `architecture/AGENT_HANDOFF_NEXT_MECHANICS.md` only; no runtime source or tests changed in this checkpoint.
- Public API (exports, args, return values, events): None.
- Dependencies and expected interfaces: Existing `PuzzleSystem`, data-authored acoustic surfaces and echo relays, sonar input, bounded trace buffer, and save/restore compatibility.
- State fields read: Current backlog status and existing `EchoNavigation.test.mjs` coverage.
- State fields this module may mutate: None in this checkpoint.
- Setup and usage instructions: Continue on branch `work/next-mechanics`, based on main commit `169b36194cd946f31db40f1b081e259cd1bcb43a`. Make one focused commit per self-contained task. Do not mark any in-progress mechanic done without the documented acceptance gates.
- Test command: From `src/`, run `npm test`, `npm run check`, and `npm run build`. Focused echo test: `node --experimental-default-type=module --test tests/worlds/EchoNavigation.test.mjs`.
- Tests actually executed: None; this checkpoint is documentation-only.
- Passed / failed / not run: Not run. The prior local clone attempt failed because the environment could not resolve `github.com`; no local checkout is available.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Advanced echo navigation is implemented with acoustic surface signatures, absorbing-rock occlusion, bounded resonant relays, temporary traces, hidden receiver reveals, data validation and legacy-save coverage. Full suite/build and browser/co-op acceptance remain outstanding.
- Known issues and limitations: No GitHub Actions run or status check was reported for the latest main commit when checked. Existing tests cover material signatures, relay occlusion/repositioning, definition validation, authored Levels 7–9, legacy save compatibility and trace-buffer bounds. Browser visual/audio/accessibility feedback, performance and co-op play remain unverified. Current surfing and magnetic fields also remain in progress pending their own full verification and browser acceptance.
- Integration notes and initialization order: Preserve data-driven puzzle definitions and existing event-bus/runtime paths. Before changing runtime behaviour, inspect `AGENTS.md` if present, `architecture/INTERFACES.md`, `src/worlds/PuzzleSystem.js`, and the relevant tests. Next focused task: inspect the echo relay/sonar update path for multi-player correctness and add a regression test only if a concrete uncovered behaviour is found; avoid duplicating existing coverage.
