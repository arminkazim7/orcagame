# Requirements-first development contract

This document is the repository-wide authority for how agents derive source code from requirements. It is normative: implementation, tests, and generated artifacts must conform to it. The owning package documents define the actual product and runtime behavior; this document defines the traceability and change-control method.

## Objective

Every shipped, externally observable or behaviorally meaningful source-code feature must have an explicit, approved requirement in the document owned by the relevant subsystem. Agents implement requirements; they do not use source-code convenience, test fixtures, adjacent features, or personal preference as permission to add behavior.

The desired direction is:

`approved requirement → acceptance criteria → tests → implementation → verified evidence`

The reverse direction must also hold:

`implementation behavior → requirement ID → owning requirement document`

A file inventory or a one-line file responsibility is only a traceability locator. It does not by itself specify all behavior in a feature.

## Consolidating overlapping requirements

- Before adding a requirement, search the owning document and linked domain documents for an existing contract with the same observable behavior and acceptance criteria.
- If multiple files implement the same contract, define the shared behavior once in the nearest normative owner. Keep stable per-file IDs as locators that point to the shared contract; record only file-specific differences in each locator row.
- If two requirements have similar wording but different inputs, state transitions, failure semantics, consumers or acceptance evidence, keep them separate and make the distinction explicit.
- Do not delete or repurpose stable IDs. When a feature-level requirement is genuinely superseded, preserve an explicit supersession link and update source/test references atomically.
- Avoid using generic copy such as “regression requirements for X” as a product contract. Test-module rows are coverage locators; concrete assertions must reference the feature requirement they enforce.

## What counts as a feature

A requirement is needed for any behavior that changes what a player, author, operator, another module, or saved document can observe or rely on. This includes:

- gameplay rules, interactions, progression, puzzle prerequisites, enemy/boss behavior, collision and simulation order;
- UI screens, controls, navigation, narration, accessibility, feedback and error handling;
- public functions/classes, event contracts, adapters, plugin/host integrations and cross-module state ownership;
- serialized fields, schemas, identifiers, migrations, save/resume behavior and import/export effects;
- configurable values, gameplay tuning, timing, limits, randomization, deterministic seeds and platform differences;
- rendering states, animation rows, atlas grids, manifests, audio cues and other authored assets;
- startup, shutdown, filesystem/storage writes, networking, browser APIs, build/deployment behavior and maintenance tools.

Purely internal helpers that have no independent contract and do not alter observable behavior do not need a separate feature requirement. They must still implement an existing requirement and must not introduce new side effects.

## Requirement record

Each feature requirement must have a stable ID and state the contract precisely enough that a different agent can implement it without inventing behavior. New behavior may be implemented only against a requirement in `approved` status. `implemented-unverified` records an existing implementation whose verification is incomplete; it authorizes only preservation or a conformance fix that makes the code match that documented baseline, never a new capability or expansion. `verified` records completed checks on an identified commit. Neither status allows an agent to add unrelated behavior. Use this compact record in the owning document:

| Field | Required content |
|---|---|
| ID / status | Stable ID, and one of `approved`, `implemented-unverified`, `verified`, `proposal`, `deprecated`, or `unsupported`. Only `approved`, `implemented-unverified`, and `verified` authorize shipped implementation. |
| Owner | Owning module/document and source files in scope. |
| Trigger / preconditions | When the feature runs and what must already be true. |
| Inputs / outputs | Accepted inputs, events, visible result, return value or external effect. |
| State and invariants | State changed, ownership, ordering, identity, bounds, types, determinism and cross-player behavior. |
| Failure behavior | Invalid, unavailable, interrupted, ambiguous and recovery cases; fail-closed behavior where appropriate. |
| Persistence / compatibility | Whether state survives checkpoint, save, reload, import, migration or version change; explicit non-persistence otherwise. |
| Acceptance | Observable examples and named test/acceptance targets. Separate automated tests from desktop, browser, visual and accessibility acceptance. |

Numeric values, IDs, accepted enums, timing, geometry, schema fields, and source/port divergences must be explicit or point to one canonical authored-data document. Do not copy the same detailed value into multiple documents; link to its single source of truth.

## Stable IDs and ownership

Use IDs local to the requirement domain but globally unambiguous. Preferred prefixes:

- `OG-APP`, `OG-GAME`, `OG-INPUT`, `OG-UI`, `OG-RENDER`, `OG-AUDIO`
- `OG-WORLD`, `OG-L01` … `OG-L21`, `OG-PUZZLE`, `OG-ENV`, `OG-ENEMY`, `OG-BOSS`, `OG-ECOLOGY`
- `OG-CUSTOM`, `OG-PERSIST`, `OG-EDITOR`, `OG-BONUS`, `OG-TIDE`
- `OG-ASSET`, `OG-TOOL`, `OG-CI`, `OG-DOC`

File-level ownership locators use separate namespaces and are not feature-level authorization: `OG-CORE-MOD-NNN`, `OG-EDITOR-MOD-NNN`, `OG-BONUS-MOD-NNN`, and `OG-TEST-MOD-NNN`. Tool, asset, CI and documentation maps likewise use `OG-TOOL-NNN`, `OG-ASSET-NNN`, `OG-CI-NNN`, and `OG-DOC-NNN`. A feature still needs an appropriate behavior contract (for example OG-GAME-NNN or OG-EDITOR-NNN); a module locator cannot authorize unlisted behavior.

Allocate monotonically within each prefix; never reuse an ID for a different meaning. Requirements live in the nearest owning document:

- repository-wide product/architecture and change policy: root `AGENTS.md` and this document;
- core runtime and levels: `orca_game/AGENTS.md` plus `orca_game/REQUIREMENTS.md`;
- profile/resume/import: `orca_game/PERSISTENCE_REQUIREMENTS.md`;
- editor: `orca_game/editor/AGENTS.md`;
- Echo/Convergence: `orca_game/bonus/AGENTS.md`;
- tests, tools, assets, CI, docs: their respective local `AGENTS.md` and `REQUIREMENTS.md` documents;
- campaign intent, puzzle behavior and authored level content: `docs/level-design/`.

The central module requirements and file audit are indexes and review history. They must link to the owning documents, not silently replace them.

## Requirements-first implementation workflow

1. **Find the owning contract.** Read root and nearest `AGENTS.md`, the owning requirements document, the source module, its consumers, tests and relevant authored design/source reference.
2. **Map the change.** List requirement IDs affected and the exact behavior/state/API/assets/tests touched. Identify dependencies and incompatible or unsupported cases.
3. **Resolve gaps before coding.** If the desired behavior has no requirement, add an approved requirement first. Define acceptance and failure behavior. A proposal/backlog item does not authorize implementation. If existing code already performs an undocumented behavior, reverse-engineer it from source, tests and archived reference, then record it as an explicit legacy requirement or mark it for removal; do not silently infer new product intent.
4. **Derive tests from acceptance.** Add/adjust tests that cite requirement IDs in the module docstring, test name, parameter ID or a nearby comment. Tests are executable checks of requirements, not their sole source.
5. **Implement only the authorized contract.** Do not add bonus behavior, hidden defaults, extra configuration, extra UI, fallback magic, or "helpful" side effects without a requirement. Keep unrelated behavior out of scope.
6. **Update traceability.** Link requirement IDs to source modules, test modules and any manual acceptance procedure. Update the local file map and central audit if paths or ownership change.
7. **Review both directions.** For every changed behavior ask "which requirement authorizes this line/branch/state field?" For every changed requirement ask "where is it implemented and tested?" Unmapped behavior is a blocker until documented or removed.
8. **Record evidence honestly.** Mark requirements `verified` only after the required automated checks run on the candidate commit. Desktop, real browser, visual parity, co-op and assistive-technology acceptance are separate evidence gates.

## Scope of requirements vs implementation details

- Do not require a requirement ID for every local variable or helper. Require IDs for user-observable behavior, stable APIs, state, configuration, authored data, persistence, platform effects and externally consumed contracts.
- Internal refactors may change implementation without adding product behavior; they still cite the requirements they preserve and prove parity with tests.
- A feature flag, optional path, fallback or error state is a feature if callers/users can observe it.
- A test-only fixture is governed by test requirements, but must not accidentally become a production default.
- A code comment, type annotation, test name, README sentence or existing implementation does not independently authorize a new feature.
- Intentional divergence from the archived JavaScript source must be stated as a requirement with rationale and acceptance coverage.

## Agent pull-request gate

A PR that changes behavior is incomplete unless its description contains:

- requirement IDs added/changed and links to their owning documents;
- changed source modules, externally observable behaviors and affected persisted/schema state;
- test modules mapped to each changed requirement;
- requirements intentionally not implemented or deferred;
- exact executed commands/results and acceptance still pending.

Reviewers must reject or request a requirement change for any new behavior with no approved ID. Preservation/conformance fixes must cite a documented implemented-unverified or verified baseline. Reviewers must also reject requirement changes that have no implementation/test mapping unless explicitly marked proposal. Do not report "all requirements satisfied" from file inventory counts alone.

## Current repository boundary

The current source review ledger has pending and partial entries. A per-file requirement row means the file has an owning contract locator; it does not certify complete feature-level requirements or source review. Keep those statuses visible until each module's behavior has been inspected against its requirements and tests. The requirement-authoring pass may add contracts without falsely advancing source-review status.


## Executable enforcement

The Python port pull-request workflow runs `tools/validate_requirement_traceability.py` against the exact PR head and base. It rejects changed production Python files without a feature-level header reference defined in the owning normative document, and changed test files without a local per-file ownership row and a resolvable feature-level reference. It intentionally does not attempt to infer semantic completeness from arbitrary source; reviewers must still inspect that the requirement actually describes the behavior being changed. The guard's behavior is covered by `tests/test_requirement_traceability.py`.
