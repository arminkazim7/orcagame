# Specialist Agent Handoff

- Agent number and module: Authored predator/prey runtime adapter — OG-CORE-MOD-048 and OG-ECOLOGY-001..007.
- Source files modified: `orca_game/predator_prey_runtime.py`, `tests/test_predator_prey.py`, `orca_game/REQUIREMENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API: `PredatorPreyRuntime(definition)`, `update(delta_time, states, ecosystem_fields=(), occluders=())`, `snapshot_state()`, `restore_state(snapshot)`, `reset()`.
- Update boundary: exact finite non-negative numeric delta; state mapping; at most 64 ecosystem fields and 32 external occluders; every external rectangle is validated with the same finite geometry validator as authored rectangles.
- Checkpoint boundary: exact schema-v1 top-level fields; actor lifecycle and motion validation; recognized hunt states and finite non-negative timers; all validation precedes the atomic state commit.
- Test command: `python -m pytest tests/test_predator_prey.py`.
- Tests actually executed: None in this GitHub-only editing session. No pytest, compile, Pygbag, desktop/browser, visual or manual gameplay acceptance is claimed.
- Known limitation: Runtime remains opt-in and does not synthesize a default campaign predator/prey population. Full source review and execution evidence remain pending.
