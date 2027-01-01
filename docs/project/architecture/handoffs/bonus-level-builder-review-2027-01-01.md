# Specialist Agent Handoff

- Agent number and module: Echo/Convergence level builders — OG-BONUS-001..004, OG-BONUS-115 and OG-BONUS-MOD-004.
- Source files created/modified: `orca_game/bonus/levels.py`, `tests/test_bonus.py`, `orca_game/bonus/AGENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API (exports, args, return values, events): `create_level(number)`, `create_bonus_level(index)`, `create_final_level()`, `BONUS_LEVELS`, source world and layout constants.
- Dependencies and expected interfaces: Static records in `bonus/data.py`, typed `CampaignLevel` adapter in `bonus_runtime.py`, campaign source layouts and device maps.
- State fields read: Source level geometry, platforms/hazards/decorations/pickups/enemy spawn points, world/palette/theme, campaign devices, bonus puzzle/backdrop/boss records.
- State fields this module may mutate: None in static templates. Each builder returns fresh mutable level data and must not mutate source records.
- Setup and usage instructions: `create_level` accepts exact source levels 3, 6, 9, 12, 15, 18 and 21. `create_bonus_level` accepts exact integer 1–7. `create_final_level` builds the Convergence finale from Echo 7. Returned themes/palettes/backdrops are detached from module-level templates.
- Test command: `python -m pytest tests/test_bonus.py tests/test_puzzle_data_parity.py`.
- Tests actually executed: None; GitHub-only editing session.
- Passed / failed / not run: No pytest or compile check run. No Pygbag build, desktop/browser, visual or manual acceptance run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-BONUS-001..004 and OG-BONUS-115 source-reviewed and implemented; execution unverified.
- Known issues and limitations: Campaign source builders intentionally retain solid platforms only; one-way source platforms are omitted. Echo stage platform records preserve solid platform geometry without applying a one-way offset. Nearest-floor placement prefers device-clear/hazard-clear candidates but falls back to all valid platform candidates if no safe candidate exists, matching the source algorithm.
- Integration notes and initialization order: Fixed shared WORLD_THEMES mutation by deep-copying the returned theme; enforced exact integer source/bonus indices; removed unreachable one-way platform transformation; reject source levels with no solid or sufficiently wide platform. Added regressions for float/bool indices, theme isolation, all seven Echo solid-platform parity, missing solid platform and narrow platform handling. Tests not executed.
