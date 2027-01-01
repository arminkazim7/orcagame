# Specialist Agent Handoff

- Agent number and module: Echo/Convergence bonus package public API — OG-BONUS-MOD-001 and OG-BONUS-117.
- Source files created/modified: `orca_game/bonus/__init__.py` (inspected, unchanged), `tests/test_bonus.py`, `orca_game/bonus/AGENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API (exports, args, return values, events): Exact `__all__` names: BONUS_LEVELS, create_bonus_level, create_final_level, create_level, BONUS_RULES, Boss, BossApi, bonus_hud, create_boss, damage_boss, update_boss, validate_bonus_state, BONUS_BACKDROPS, BONUS_BOSS_IDS, BONUS_PUZZLE_LEVELS, FINAL_CONVERGENCE_PUZZLE.
- Dependencies and expected interfaces: Package-level imports from `bonus.levels`, `bonus.bosses` and `bonus.data`.
- State fields read: Module-level static builder/data definitions only.
- State fields this module may mutate: None beyond constructing detached static `BONUS_LEVELS` at import time.
- Setup and usage instructions: Import documented symbols from `orca_game.bonus`; wildcard imports are constrained by the exact `__all__` set. Package import must not initialize Pygame/audio/windows/persistence/network or award progression.
- Test command: `python -m pytest tests/test_bonus.py`.
- Tests actually executed: None; GitHub-only editing session.
- Passed / failed / not run: No pytest or compile check run. No Pygame, desktop/browser, visual or manual acceptance run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-BONUS-MOD-001 and OG-BONUS-117 source-reviewed; execution unverified.
- Known issues and limitations: Import constructs the static BONUS_LEVELS list from fresh builder output; this is the documented static data export and not a gameplay/progression side effect.
- Integration notes and initialization order: Added exact public export table and a test asserting the set and importability of every exported name. No production source change was necessary.
