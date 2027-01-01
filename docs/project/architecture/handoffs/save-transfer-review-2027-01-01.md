# Specialist Agent Handoff

- Agent number and module: Portable save desktop/Pygbag file transfer — OG-CORE-MOD-065, OG-PERSIST-003 and OG-PERSIST-006.
- Source files created/modified: `orca_game/save_transfer.py`, `tests/test_save_transfer.py`, `orca_game/PERSISTENCE_REQUIREMENTS.md`, `orca_game/REQUIREMENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/SOURCE_REVIEW_LEDGER.md`, this handoff.
- Public API (exports, args, return values, events): `is_browser()`, `open_import_picker()`, `add_browser_upload_listener(callback)`, `download_browser_text(text, filename)`, `write_desktop_export(path, text)`, `pick_desktop_import_text()`, `pick_desktop_export_path()`.
- Dependencies and expected interfaces: Emscripten `platform.window`, `platform.EventTarget`, Pygbag `window.MM.download`, Tk file dialogs, pathlib, tempfile and atomic `os.replace`.
- State fields read: Platform identity, user-selected import/export paths, UTF-8 transfer content and upload callback.
- State fields this module may mutate: Temporary/export files and browser virtual file used by Pygbag download; it does not mutate save stores or progression.
- Setup and usage instructions: Use browser upload listener and browser download hook only on Emscripten; use Tk pickers and same-directory atomic export on desktop. Transfer text is capped at 1,000,000 UTF-8 bytes. Caller remains responsible for JSON/schema validation and transactional store commit.
- Test command: `python -m pytest tests/test_save_transfer.py`.
- Tests actually executed: None; GitHub-only editing session.
- Passed / failed / not run: No pytest or compile check run. No native Tk dialog or actual Pygbag/browser upload/download acceptance performed.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): OG-PERSIST-003/006 and OG-CORE-MOD-065 source-reviewed and implemented; execution unverified.
- Known issues and limitations: Browser and desktop host dialogs are only mocked in tests; no real user gesture, browser download prompt, Pygbag upload event or native Tk window was exercised. The transfer module deliberately does not validate save schema or perform import transactions.
- Integration notes and initialization order: Added strict text/size and filename validation, callable upload listener guard, bounded UTF-8 desktop import, picker cancellation and cleanup behavior. Desktop export retains same-directory temp write, flush/fsync, atomic replace and cleanup on failure. Added tests for browser hooks, unsafe names, oversized/non-text export, oversized desktop import, cancellation and UTF-8 import. Tests not executed.
