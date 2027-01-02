# Specialist Agent Handoff

- Agent number and module: Echo/Convergence authored static data — OG-BONUS-001..012 and OG-BONUS-MOD-003.
- Source files created/modified: orca_game/bonus/AGENTS.md, tests/REQUIREMENTS.md, docs/project/SOURCE_REVIEW_LEDGER.md, this handoff.
- Public API: BONUS_BACKDROPS, BONUS_BOSS_IDS, BONUS_BOSS_DEFS, BONUS_PUZZLE_LEVELS, FINAL_CONVERGENCE_PUZZLE, SOURCE_LEVELS, WORLD_THEMES, CAMPAIGN_DEVICES.
- Dependencies: bonus/levels.py builders, bonus/bosses.py guardian definitions, tests/fixtures/puzzle-data-parity.json, campaign puzzle/world modules and runtime adapter.
- State fields read: authored world/backdrop/palette/theme records, boss IDs/definitions, device IDs/types/positions, prerequisites, sequence and required state, sonar/phase/weakness values, light/magnetic/current geometry, source campaign layouts and device maps.
- State fields this module may mutate: None; static templates are read-only by convention. Builders must deep-copy mutable records before returning them.
- Setup and usage: builders consume these records to construct fresh Echo stages 1–7 and Convergence stage 8. Keep JS-compatible field spelling where intentionally retained for parity. Any authored value change must update this owning requirement document and the pinned parity fixture/tests together.
- Test command: python -m pytest tests/test_bonus.py tests/test_puzzle_data_parity.py tests/test_bonus_runtime.py.
- Tests actually executed: None; GitHub-only review session.
- Validation: no pytest or compile check run. No Pygbag build, native desktop, real browser, visual or manual gameplay acceptance run.
- Requirement status: OG-BONUS-001..012 and OG-BONUS-MOD-003 source-reviewed and documented; execution unverified.
- Known limitations: static module also contains retained campaign source-layout and device records used by parity/build tooling; these are not an alternate campaign runtime. The parity fixture is generated from archived JavaScript source and must be refreshed intentionally when authored data changes.
- Integration notes: added stage-by-stage puzzle contract tables with exact stable IDs, device types, ordered sequences, required states, sonar/phase/weakness values and key dependencies/light/field behavior. Full source inventory includes seven Echo boss/backdrop records, seven Echo puzzle records, the Convergence puzzle, retained campaign source layouts, world themes and campaign device maps. Reviewed full static module and seven builder/guardian tests plus 13 source-parity assertions; tests not executed.