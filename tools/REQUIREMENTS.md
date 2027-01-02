# Tooling requirements

Requirements for repository-maintenance and asset-generation tools. Tools must be deterministic, scoped to their declared inputs and safe by default; destructive or generated-file operations must validate before writing.

## Per-file requirements

Each row has a stable OG-TOOL requirement ID. It governs the documented purpose of that artifact; feature-specific behavior and acceptance remain defined by the linked owning design/implementation requirements.

| Requirement ID | File | Requirement | Existing status note |
|---|---|---|---|
| OG-DOC-003 | `review_004_orca_game_world_map.py` | Reproducibly generate/update the world-map review findings and ledger link; dry-run must not write, and generated checklists must preserve completed items and unrelated report content. | Existing stable requirement ID relocated here from the documentation index because this is an executable maintenance tool; dry-run/write and repeatability checks remain to be executed. |
| OG-TOOL-001 | `tools/benchmark_world_map.py` | Measure cached world-map steady-state rendering under documented SDL dummy settings and report reproducible timing; benchmark is evidence, not a functional test. | Requirement added here; WMP-002 pending measured run. |
| OG-TOOL-002 | `tools/integrate_boss_sprite.py` | Legacy Coral Warden-only installer: accept the documented 4×6, 2048×3072 atlas and install it as `assets/bosses/coral-warden/sheet.png`; reject other dimensions. It is not a generic installer for the newer 6×6 Echo atlases, which use their own asset registration/rasterization path. | Source inspected; fixed 4×6 scope confirmed. Keep the tool-specific contract separate from runtime per-boss atlas metadata. |
| OG-TOOL-003 | `tools/render_alternative_boss_pngs.py` | Use explicit per-variant dimensions, columns and SVG-authority metadata. Preserve and validate Coral Warden Ascendant (2048×3072, 6×6) and Ruin Colossus Echo (2048×1536, 6×6) custom PNGs; rasterize only the five declared SVG-authoritative 2048×3072, 4×6 variants. Validate SVG dimensions before rendering and PNG dimensions/alpha after rendering. | Implemented in the generator; regression tests added. Runtime visual review and test execution remain separate evidence gates. |
| OG-TOOL-004 | `tools/test_report.py` | Parse test reports defensively, distinguish failures/skips/missing data and never treat stale archived reports as the current test baseline. | Requirement added here; report parser tests. |

| OG-TOOL-005 | `tools/AGENTS.md` | Govern tool generation: declare inputs, outputs, side effects, determinism, dry-run, overwrite, failure and idempotence requirements before writing tooling. | Local tool-agent rules added. |
| OG-TOOL-006 | `tools/validate_requirement_traceability.py` | On a PR, diff changed Python files against the target base commit; require resolvable feature-level requirement IDs in the header, tied to the owning normative document, and require changed tests to have a per-file ownership row and a feature requirement reference in the header. Fail closed on missing/unknown IDs. | New executable guard; validation tests added; CI execution pending. |

## Shared tooling invariants

- Dry-run modes must not write files; normal runs must preserve completed checklist/report state where applicable.
- Asset installers must declare their supported variant and grid rather than acting as universal installers.
- Test-report parsers must distinguish failures, skips, missing data and stale reports; archived reports are never the current baseline.
- Benchmarks report reproducible measurements and are not substitutes for functional tests.
