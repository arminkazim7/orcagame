# Specialist Agent Handoff

- Agent number and module: Source review continuation — `orca_game/app.py` (OG-APP-001..008)
- Source files created/modified: `orca_game/app.py`; `orca_game/REQUIREMENTS.md`; `tests/test_app_controller.py`; `tests/test_app_controls.py`; `tests/REQUIREMENTS.md`; `docs/project/SOURCE_REVIEW_LEDGER.md`; this handoff.
- Public API (exports, args, return values, events): Reviewed `main`, custom-level factory/CLI parser, AppController custom-run/import/export/update/draw/event paths, campaign/custom save helpers, resume reconstruction, shortcuts and narration routing.
- Dependencies and expected interfaces: Pygame/Pygbag, Presentation, Game, save/resume stores, portable save parser/converter, import transaction, file pickers/browser upload, AudioManager, Narrator, Renderer and display scaling.
- State fields read: Active Game, campaign/custom mode, custom resume store, campaign resume snapshot, pending import source/upload flag, autosave elapsed time, audio game identity and narration de-duplication state.
- State fields this module may mutate: Application/controller/presentation state and the appropriate save stores; custom gameplay remains isolated from campaign progression and resume storage.
- Setup and usage instructions: Use `main.py`/Pygbag bootstrap; `--level <path>` enters a validated content-hash-bound custom run. Controller owns per-frame event/update/draw/persistence operations while SDL lifecycle stays in bootstrap.
- Test command: `pytest tests/test_app_controller.py tests/test_app_controls.py tests/test_app_resume.py tests/test_custom_level_catalog.py tests/test_save_data.py tests/test_save_transfer.py tests/test_narration.py tests/test_presentation.py`.
- Tests actually executed: None; source and assertion review only.
- Passed / failed / not run: No tests or compile checks run. No Pygbag build, desktop app session, real browser session, window resize or manual acceptance run.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-APP-001..008 source reviewed; implemented, execution unverified.
- Known issues and limitations: No direct test covers AppController.draw narration de-duplication in a live frame; no automated end-to-end test covers the full async main loop, browser file delivery or real native file dialogs/screen reader. Fixed export eligibility mismatch for standalone boss mode.
- Integration notes and initialization order: Added OG-APP-008 for controller lifecycle, persistence eligibility, event routing and async bootstrap. Portable export now excludes standalone boss-mode snapshots and preserves the previous campaign checkpoint, matching campaign autosave eligibility and restore constructor contract. Ledger promoted app.py from partial to reviewed; next first outstanding ledger row in table order is `orca_game/bonus_runtime.py` (verify the current ledger order before selecting).
