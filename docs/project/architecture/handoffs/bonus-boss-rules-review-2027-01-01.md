# Specialist Agent Handoff

- Agent number and module: Echo guardian and Convergence rule engines — OG-BONUS-101..111 and OG-BONUS-116.
- Source files created/modified: `orca_game/bonus/bosses.py`, `tests/test_bonus.py`, `orca_game/bonus/AGENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API (exports, args, return values, events): `create_bonus_state`, `resolve_bonus_hit`, `bonus_hud`, `validate_bonus_state`, `create_boss`, `damage_boss`, `update_boss`, `BossApi`, `Boss`, `RULES`.
- Dependencies and expected interfaces: Authored `BONUS_BOSS_DEFS`, Pygame adapter's BossApi, player bounds and player-shot dictionaries, projectile callback, injected RNG and resume-state caller.
- State fields read: Boss definition/arena/position/health/phase/dash/defeat state, registered rule bonus state, API player bounds/window/RNG/player projectiles.
- State fields this module may mutate: Boss health/phase/hit flash/defeat timer/patrol/dash, registered rule state and projectile callback side effects. It does not own campaign progression or Echo unlock records.
- Setup and usage instructions: Create a boss using a registered Echo guardian ID or `primordial-convergence`, finite arena and exact easy/hard/explorer difficulty. Pass a validated BossApi to update. Rule state is JSON-safe and schema-versioned by the owning registered rule; resume validation must reject unknown/missing fields and malformed nested records.
- Test command: `python -m pytest tests/test_bonus.py tests/test_bonus_runtime.py tests/test_resume_data.py`.
- Tests actually executed: None; GitHub-only editing session.
- Passed / failed / not run: No pytest or compile check run. No Pygbag build, native desktop, real browser, visual or manual gameplay acceptance run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-BONUS-101..111 and OG-BONUS-116 source-reviewed and implemented; execution unverified.
- Known issues and limitations: The seven guardian rule engines retain their authored independent mechanics and Convergence remains a distinct eighth rule. The current broad boss-loop tests exercise every engine but do not individually assert every attack timing, blocked/damage/reflection condition; the owning document continues to mark those behaviors implemented-unverified.
- Integration notes and initialization order: Added exact per-rule top-level schemas and nested record validation, required registered modes, numeric-vs-boolean checks, bounded pressure/rune cursors, strict create/update/damage inputs, 0.25 s step cap and BossApi/player-shot validation. Fixed pressure wake state cursor handling across spent→cruise→dash and added tests for missing/unknown rule fields, nested malformed records, invalid arenas/damage/delta, pressure cursor state and impossible rune/Convergence cursors. Tests not executed.
