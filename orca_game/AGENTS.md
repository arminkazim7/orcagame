# AGENTS.md — core OrcaGame runtime

This file governs source generation and modification under `orca_game/` except the `editor/` and `bonus/` subpackages, which have their own local agent instructions. Root rules still apply.

## Read before generating source

1. Repository `AGENTS.md` — product identity, parity boundary and repository workflow.
2. `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md` — mandatory requirement-first process and no-unrequired-feature gate.
3. `orca_game/REQUIREMENTS.md` — core runtime requirements and per-file ownership map.
4. `orca_game/PERSISTENCE_REQUIREMENTS.md` for saves, resume, import/export or stateful runtime changes.
5. `docs/level-design/CAMPAIGN_STAGES.md`, `DESIGN_PRINCIPLES.md`, `MECHANICS.md`, `PUZZLE_SYSTEMS.md` for authored game behavior.
6. `docs/project/SOURCE_REVIEW_LEDGER.md` and `FILE_REQUIREMENTS_AUDIT.md` for review status and traceability. These indexes are not substitutes for the owning contract.

## Hard rule: requirements authorize features

- Every shipped behavior, mechanic, UI-facing API, persisted field, event, configuration value, authored record, renderer/audio effect and external side effect must be authorized by one or more approved requirement IDs in `REQUIREMENTS.md` or the linked canonical design document.
- Do not create a feature because a helper, adjacent level or data shape makes it convenient. If no requirement exists, add the requirement and its acceptance criteria first; then add tests; then implement.
- Do not silently add defaults, fallback paths, extra capabilities, new state fields, new UI controls or compatibility behavior. Specify them.
- For existing behavior with no sufficiently precise requirement, inspect the implementation, tests and archived JavaScript reference and record the actual supported contract before changing it. Preserve it only as an explicit legacy requirement, or propose removal. Do not invent intent.
- Every behavior-changing source diff must cite requirement IDs in the PR and update the appropriate module requirement section. Use a short `Requirements: OG-…` reference in a module/class docstring or code comment when it helps future maintainers; do not clutter every helper.
- A file-level row is a minimum locator, not enough authority for a new feature. Feature-level acceptance criteria are mandatory.

## Requirement ID usage

The 67 core file-baseline IDs use the OG-CORE-MOD-NNN namespace in REQUIREMENTS.md. Feature contracts use domain IDs such as OG-GAME-NNN, OG-AUDIO-NNN, OG-ENEMY-NNN, OG-BOSS-NNN, OG-ECOLOGY-NNN, OG-TIDE-NNN, OG-UI-NNN, OG-RENDER-NNN, OG-SPRITE-NNN, OG-CUSTOM-NNN and OG-L05-NNN through OG-L21-NNN. Persistence uses OG-PERSIST-NNN in PERSISTENCE_REQUIREMENTS.md. The baseline ID identifies the owning module; feature IDs identify the behavior being implemented and tested.

## Package ownership

| Source area | Normative requirements |
|---|---|
| Application/bootstrap, input, menus, UI, rendering, audio | `REQUIREMENTS.md` — APP/GAME/INPUT/UI/RENDER/AUDIO sections |
| Campaign catalogue, world map and level runtimes | `REQUIREMENTS.md` plus canonical authored detail in `docs/level-design/` |
| Puzzle, device state, currents, optics, environment, fields, ecology | `REQUIREMENTS.md` plus `MECHANICS.md` and `PUZZLE_SYSTEMS.md` |
| Enemies and campaign guardians | `REQUIREMENTS.md` — ENEMY/BOSS sections; stable authored IDs remain canonical |
| Custom-level schema, validator, conversion and runtime adapter | `REQUIREMENTS.md` — CUSTOM section; editor authoring rules in `orca_game/editor/AGENTS.md` |
| Profile saves, live resume, transfer, import transaction | `PERSISTENCE_REQUIREMENTS.md` |
| Echo and Convergence runtime adapters | `orca_game/bonus/AGENTS.md` |
| Native editor | `orca_game/editor/AGENTS.md` |

## Implementation invariants

- Preserve campaign identity: seven regular worlds, 21 regular levels; Echo 1–7 and Convergence are a separate bonus grouping. Do not infer identity from coincident numbers.
- Fixed-step deterministic simulation remains 1/60 s; preserve ordered phases and bounded work. Do not move simulation side effects into rendering.
- Keep immutable authored definitions separate from mutable per-run state. Preserve stable IDs.
- Input edges, per-diver state, targeting, collision feedback, sonar/audio/narration and recovery must be correct for solo and co-op as required by the owning feature contract.
- Every persistent state field has explicit schema/version/default/validation/restore semantics and round-trip plus malformed-state tests.
- Do not let Tide Trials, custom-level playtests, standalone Boss Mode, Echo/Convergence or campaign progression leak rewards/state across modes.
- Use explicit capabilities/types, not realm-number or incidental-name checks, to dispatch behavior.
- Reject invalid/non-finite/ambiguous inputs before mutating live state; preserve old valid state on failure.
- Keep source-to-Pygame divergences explicit. Never claim parity for a documented simplification or unverified behavior.

## Required change sequence

1. Identify approved requirement IDs and write acceptance scenarios.
2. If a requirement is missing, update `REQUIREMENTS.md` or its canonical design owner first.
3. Add/update tests whose assertions directly encode the acceptance scenarios and cite requirement IDs.
4. Implement exactly the approved behavior; no unrequested feature additions.
5. Run focused tests, full pytest and compile check on the candidate commit; record actual results.
6. Update requirement status and source review ledger separately. Passing tests do not imply desktop/browser or visual acceptance.
7. Use the root handoff template and open a focused PR; do not merge your own PR.

## Definition of done

A behavior-changing PR is not complete unless every changed feature maps to an approved requirement, every changed requirement maps to source and tests, failure/persistence/co-op/platform cases are defined where relevant, and verification evidence is accurately recorded. Unmapped code behavior is either documented before merge or removed.
