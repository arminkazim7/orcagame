# AGENTS.md — repository tools

Follow root `AGENTS.md` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`. Root-level maintenance scripts such as `review_004_orca_game_world_map.py` are owned by this tooling requirements document even though they are not stored under `tools/`.

- Each tool's inputs, outputs, side effects, scope, determinism, dry-run behavior, error handling and overwrite policy must have an approved `OG-TOOL-…` requirement in `REQUIREMENTS.md`.
- Tools must fail closed on ambiguous or malformed inputs. Generated files may be written only after validating their source authority and output contract.
- Destructive operations must have explicit target boundaries and safe behavior when the target exists, is absent or cannot be written.
- Never let a maintenance script silently rewrite authored assets or user data. Preserve unrelated files.
- Tests must cover dry-run/no-write behavior, wrong input, partial failure and repeatability where applicable.
- Update the tool requirement and `docs/project/FILE_REQUIREMENTS_AUDIT.md` when adding, moving or changing a tool.


- The CI requirement traceability guard validates changed Python source and test headers against their owning normative requirement document. Run it locally against the intended base commit with `python tools/validate_requirement_traceability.py --base <base-sha> --head HEAD` before opening a PR.


- The CI guard checks the first 60 lines of every changed Python file in a PR. Production modules need feature-level IDs present in their owning requirement document; test modules need a file row in tests/REQUIREMENTS.md plus at least one feature-level reference. The guard also checks that all referenced IDs resolve. Do not satisfy the check with a module locator alone.
