# Agent handoff — requirements moved to owning module documentation

- **Agent / module:** Repository requirements documentation; editor, Echo/Convergence and persistence/import contracts.
- **Source files created or modified:** orca_game/PERSISTENCE_REQUIREMENTS.md, orca_game/editor/AGENTS.md, orca_game/bonus/AGENTS.md, and this handoff.
- **Public API:** No Python API or runtime behavior changes.
- **Dependencies:** GitHub repository contents API only; no dependencies added.
- **State fields read or mutated:** None.
- **Setup and usage:** Read persistence requirements beside persistence modules; editor requirements in orca_game/editor/AGENTS.md; Echo requirements in orca_game/bonus/AGENTS.md.
- **Test command:** python -m compileall -q main.py orca_game tests; python -m pytest.
- **Tests actually executed:** None; no local checkout/runtime was available through this GitHub-only edit path.
- **Passed / failed / not run:** No tests, compile check, Pygbag build, desktop session, browser session or visual acceptance run.
- **Requirement status:** Focused requirements from the assertion-level audit were moved into owning package/module documentation. The repository-wide inventory remains a traceability index, not proof every tracked file has a dedicated local requirements document.
- **Known issues and limitations:** This does not move every requirement for every tracked file. Other modules continue to use their module sections in docs/project/MODULE_REQUIREMENTS.md, local AGENTS.md files where present, and the per-file audit register. Review and acceptance gaps are unchanged.
- **Integration notes / initialization order:** Documentation only; no integration changes.