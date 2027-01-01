# Specialist Agent Handoff

- Agent number and module: Standard campaign guardian BossSystem — OG-BOSS-001..006
- Source files created/modified: `orca_game/bosses.py`, `tests/test_bosses.py`, `orca_game/REQUIREMENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API (exports, args, return values, events): `BossDefinition`, `BOSS_DEFINITIONS`, `Boss`, `BossProjectile`, `BossEvent`, `BossSystem.spawn`, `damage`, `update`, `resume_state`, `validate_resume_state`, `restore_resume_state`, `clear`.
- Dependencies and expected interfaces: Player and player Projectile records, campaign boss IDs/arenas, Game's boss vulnerability state, WalkerSystem minion spawn callback, injected RNG and resume store.
- State fields read: Boss identity/definition, arena/difficulty, position/velocity/direction, health/phase, attack timer/count, dash state, hit flash/animation, defeat lifecycle, minion count, boss projectiles and RNG state.
- State fields this module may mutate: One active Boss record, its projectiles, attack/phase/defeat state, last defeated ID and RNG. It does not award campaign progression or own player health.
- Setup and usage instructions: Construct BossSystem with an optional RNG, spawn one registered campaign guardian into a finite arena, then update with one or more Player instances and optional player projectiles. Player shots are consumed while shielded; damage requires exact boss_vulnerable=True. Explorer difficulty is peaceful. Minion callback is used only by Kelp Guardian.
- Test command: `python -m pytest tests/test_bosses.py tests/test_gameplay.py tests/test_resume_data.py`.
- Tests actually executed: None; GitHub-only source editing session.
- Passed / failed / not run: No pytest or compile check run. No Pygbag build, desktop/browser, visual or manual boss encounter acceptance run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-BOSS-001..006 source-reviewed and implemented; execution unverified.
- Known issues and limitations: BossProjectile has no source-owner ID; projectiles continue after source boss defeat. BossSystem handles one active guardian at a time. BossSystem.damage source is metadata/compatibility input, not an authorization policy. Boss attack patterns use a shared generic combat model; no separate Echo/Convergence boss registry is owned here.
- Integration notes and initialization order: Added strict spawn arena/difficulty, update delta/world bounds/vulnerability, damage, and resume checks. Projectiles expire beyond all four world edges. A boss-less snapshot cannot retain projectiles or a last-defeated ID. Phase/health/defeat/last-defeated invariants and pattern-specific dash/minion state are validated. RNG getstate/setstate is used when available with deterministic Random(7) fallback. Test module and source ledger updated.
