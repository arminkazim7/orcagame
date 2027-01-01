# Specialist Agent Handoff

- Agent number and module: Echo and Convergence Pygame runtime adapters — OG-CORE-MOD-057, OG-BONUS-112..114.
- Source files changed: `orca_game/bonus_runtime.py`, `tests/test_bonus_runtime.py`, `orca_game/REQUIREMENTS.md`, `orca_game/bonus/AGENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API: `create_echo_world(index)`, `EchoPuzzle(index)`, puzzle `update`/seedshot APIs, `EchoEncounter(stage, arena, difficulty)`, encounter `update`, `resume_state`, `validate_resume_state`, `restore_resume_state`, `validate_stage_snapshot`, `hud`.
- New input contract: stage IDs are exact integers 1–8; difficulty is exactly `easy`, `hard` or `explorer`; arena coordinates/dimensions must be finite with positive width/height. Puzzle and encounter deltas must be finite and non-negative and are capped at 0.25 seconds. Puzzle update accepts at most two Player actors and a sequence of finite solid geometries with exact boolean one-way state. Encounter update accepts at most two Player actors, Projectile records, positive finite world bounds and an exact boolean vulnerability window. Seedshot coordinates must be finite.
- Resume contract: exact stage/guardian/world/health identity; impossible defeat/health/phase/timer combinations rejected; at most 256 hostile projectiles with bounded finite geometry/velocity/gravity/radius/TTL, exact integer damage, exact alive=True and RGB colour channels. Validation precedes live boss/projectile/RNG mutation.
- Dependencies: authored Echo/Convergence builders and guardian rules, Pygame Player/Projectile/Platform records, light-network tracing, movable-object/magnetic-field runtime and optional authored school runtime.
- Test command: `python -m pytest -q tests/test_bonus_runtime.py tests/test_resume_data.py`.
- Tests actually executed: None in this GitHub-only editing session. No compile check, Pygbag build, native desktop, real browser, visual or manual Echo/Convergence acceptance is claimed.
- Requirement status: OG-BONUS-112..114 are documented; the new OG-BONUS-114 boundary behavior is implemented but execution remains unverified.
- Known limitation: This adapter remains separate from campaign progression/unlock ownership. Full source review and gameplay/visual parity acceptance remain pending.
