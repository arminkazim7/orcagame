# CI workflow requirements

Per-workflow execution contract. Keep triggers, checkout depth, SDL environment, dependencies and artifacts aligned with the checks described here. A workflow definition is not evidence that a run passed.

## Per-file requirements

Each row has a stable requirement ID. New workflow requirements use OG-CI; migrated deployment records retain their original OG-DOC IDs so traceability remains stable after ownership moves. Feature-specific behavior and acceptance remain defined by the linked owning design/implementation requirements.

| Requirement ID | File | Requirement | Existing status note |
|---|---|---|---|
| OG-CI-001 | `.github/workflows/bonus-port.yml` | Run bonus package compile and focused bonus tests when bonus files change. | Text content inspected in this pass. |
| OG-CI-002 | `.github/workflows/editor-acceptance.yml` | Run cross-platform headless editor regression tests and produce a Pygbag build artifact on PR/manual dispatch. | Text content inspected in this pass. |
| OG-CI-003 | `.github/workflows/pygame-port.yml` | Run parity fixture refresh, package compile/import, full pytest suite, and browser build for Pygame changes. | Text content inspected in this pass. |
| OG-CI-004 | `.github/workflows/python-port.yml` | Run package/test compile, full pytest and world-map benchmark on main/feature pushes and PRs. | Text content inspected in this pass. |
| OG-CI-005 | `.github/workflows/render-alternative-boss-pngs.yml` | Invoke the per-variant generator; it must preserve the custom six-column PNGs and rasterize only the five SVG-authoritative four-column variants. Commit generated PNGs only after dimensions and alpha validation. | Workflow continues to call the guarded generator; generated artifacts must still be checked in CI. |
| OG-CI-006 | `.github/PULL_REQUEST_TEMPLATE.md` | Require requirement IDs, source behavior, tests, deferred scope, exact validation results and distinct manual acceptance evidence for every pull request. | Added with OG-CI-006; reviewer enforcement is a required process gate. |

| OG-CI-007 | `.github/AGENTS.md` | Govern workflow generation: triggers, jobs, permissions, branch effects, artifacts and failure behavior require approved CI requirements; green build is not manual acceptance. | Local CI-agent rules added. |
| OG-CI-008 | `.github/workflows/python-port.yml` | On every pull request, fetch full history and run the requirement traceability guard against the PR base/head before compile and pytest. Unmapped or unresolved requirement IDs must fail the workflow; direct push jobs do not substitute for the PR gate. | Guard wired into PR workflow; execution pending a PR run. |
| OG-DOC-027 | `docs/project/deployment/Dockerfile` | Build a reproducible deployable application image with required runtime dependencies and entry point; align the container command and exposed port with the Fly and nginx service configuration. | Moved from the documentation index; image build and runtime verification remain pending. |
| OG-DOC-028 | `docs/project/deployment/fly.toml` | Declare Fly deployment app, region, build and service configuration consistent with the container image and runtime ports. | Moved from the documentation index; deployment validation remains pending. |
| OG-DOC-029 | `docs/project/deployment/nginx.conf` | Serve the built browser application with correct static asset routing, MIME types and SPA fallback/cache behavior. | Moved from the documentation index; deployment/browser validation remains pending. |

## Shared CI invariants

- Use full Git history when regression fixtures require a pinned historical commit.
- Run compile/import checks and pytest with dummy SDL drivers where required; run Pygbag builds as a separate build gate.
- Keep browser build artifacts distinct from actual interactive browser acceptance.
- Asset-generation workflows must enforce per-variant atlas authority and grid metadata before committing generated files.
- Report the exact workflow run/commit when claiming CI evidence.


## Pull-request traceability template requirement

**OG-CI-006 — Requirement-linked pull request review** *(approved)*

Every source/behavior/asset/workflow change must use the repository pull-request template. It requires stable requirement IDs, source-to-requirement and requirement-to-test mappings, deferred/unsupported scope, exact validation results and separate manual acceptance evidence. A reviewer must be able to identify the requirement authorizing every behavior change. A PR that has an unmapped feature or only a generic module inventory row is incomplete.
