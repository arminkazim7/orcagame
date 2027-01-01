# Specialist Agent Handoff — per-variant boss atlas generation

- Agent number and module: Repository maintenance; alternate boss atlas generation.
- Source files created/modified: `tools/render_alternative_boss_pngs.py`, `tests/test_render_alternative_boss_pngs.py`, `tools/REQUIREMENTS.md`, `assets/REQUIREMENTS.md`, `.github/REQUIREMENTS.md`, `tests/REQUIREMENTS.md`, `docs/project/FILE_REQUIREMENTS_AUDIT.md`.
- Public API (exports, args, return values, events): The script exposes `VARIANTS`, `verify_png`, `render_variant`, and `main`; no game runtime API changes.
- Dependencies and expected interfaces: CairoSVG is imported only by the command-line entry path; tests inject a renderer and do not require CairoSVG.
- State fields read: Per-variant width, height, columns, row count, SVG authority flag; PNG IHDR dimensions, bit depth and alpha color type.
- State fields this module may mutate: Writes `sheet.png` only for variants explicitly marked SVG-authoritative.
- Setup and usage instructions: Run `python tools/render_alternative_boss_pngs.py` from the repository root with CairoSVG installed.
- Test command: `python -m pytest tests/test_render_alternative_boss_pngs.py tests/test_boss_sprite_loading.py`.
- Tests actually executed: Not run in this GitHub-only editing session; CI must execute the focused tests.
- Passed / failed / not run: Not run locally. No claim of passing.
- Requirement status (implemented and tested / implemented untested / partial / not implemented): Per-variant atlas authority and dimensions implemented; regression tests added but not executed here.
- Known issues and limitations: PNG verification checks the PNG signature/IHDR, dimensions, alpha channel and minimum grid usability; regression assertions also keep generator columns/rows aligned with runtime slicing. It does not decode pixels or visually certify frame contents. Browser/desktop visual acceptance remains separate.
- Integration notes and initialization order: The workflow still invokes the same script; custom six-column PNGs are verified and preserved, while only the five declared SVG-authoritative 4×6 variants are rasterized.
- Documentation updated: Tool, asset, CI, test and central file-audit requirements updated.
