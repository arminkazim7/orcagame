# AGENTS.md — authored and generated assets

Follow root `AGENTS.md` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`.

- Every shipped asset must be required by an authored feature or an explicitly identified UI/audio/rendering contract. Decorative assets must not imply unsupported mechanics.
- The owning requirement must specify asset identity, consumer, atlas/manifest path, dimensions, frame count/grid, row/state mapping, facing, alpha, expected fallback and packaging path where applicable.
- Never assume a shared sprite grid, frame size or pixel dimensions. Runtime metadata and each atlas must agree.
- Preserve authored source files. A generated artifact may replace only an explicitly generated target; a generation workflow must prove source authority for that variant first.
- Validate file identity, dimensions, alpha and frame slicing. Binary decoding and visual acceptance are separate evidence gates.
- Update `REQUIREMENTS.md`, the consuming runtime manifest and relevant tests together when an asset is added or changed.

- Consolidate shared asset-family contracts once in `REQUIREMENTS.md`; per-file rows are stable locators and must state only artifact-specific roles or exceptions. Never infer that adjacent files share source authority or generation behavior.
