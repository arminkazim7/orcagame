# CI workflow requirements

Per-workflow execution contract. Keep triggers, checkout depth, SDL environment, dependencies and artifacts aligned with the checks described here. A workflow definition is not evidence that a run passed.

## Per-file requirements

| File | Requirement | Existing status note |
|---|---|---|
| `.github/workflows/bonus-port.yml` | Run bonus package compile and focused bonus tests when bonus files change. | Text content inspected in this pass. |
| `.github/workflows/editor-acceptance.yml` | Run cross-platform headless editor regression tests and produce a Pygbag build artifact on PR/manual dispatch. | Text content inspected in this pass. |
| `.github/workflows/pygame-port.yml` | Run parity fixture refresh, package compile/import, full pytest suite, and browser build for Pygame changes. | Text content inspected in this pass. |
| `.github/workflows/python-port.yml` | Run package/test compile, full pytest and world-map benchmark on main/feature pushes and PRs. | Text content inspected in this pass. |
| `.github/workflows/render-alternative-boss-pngs.yml` | Render only variants whose SVG is the authoritative atlas for the matching runtime grid; never overwrite a separately authored 6×6 PNG with a 4×6 SVG raster. Verify per-boss dimensions, grid metadata and alpha before committing. | Text inspected; currently shares a fixed-size 4×6 renderer, creating a conflict risk for the six-column Coral Warden Ascendant and Ruin Colossus Echo PNGs. |

## Shared CI invariants

- Use full Git history when regression fixtures require a pinned historical commit.
- Run compile/import checks and pytest with dummy SDL drivers where required; run Pygbag builds as a separate build gate.
- Keep browser build artifacts distinct from actual interactive browser acceptance.
- Asset-generation workflows must enforce per-variant atlas authority and grid metadata before committing generated files.
- Report the exact workflow run/commit when claiming CI evidence.
