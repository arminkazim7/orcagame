# Module requirements index

This file is an **index only**. It is not a second specification and must not duplicate the detailed contracts maintained by the owning packages. The purpose of moving requirements beside their code is to let coding agents generate and change source directly from the correct, current contract.

## Normative source of truth

| Area | Normative document | ID namespace | Scope |
|---|---|---|---|
| Root application bootstrap | [Root AGENTS.md](../../AGENTS.md) | OG-DOC-001 | Desktop/browser entry-point selection and deterministic game/editor routing in `main.py` |
| Repository-wide product and source-generation policy | [Root AGENTS.md](../../AGENTS.md) and [requirements-first development contract](REQUIREMENTS_FIRST_DEVELOPMENT.md) | OG-DOC / governance | Approval rules, requirement record fields, no-unrequired-feature gate, bidirectional traceability, PR checklist |
| Core runtime | [orca_game/AGENTS.md](../../orca_game/AGENTS.md) and [orca_game/REQUIREMENTS.md](../../orca_game/REQUIREMENTS.md) | OG-CORE-MOD / OG-GAME / OG-APP / OG-INPUT / OG-UI / OG-RENDER / OG-AUDIO / OG-WORLD / OG-Lxx / etc. | Models, simulation, gameplay, campaign, UI, audio, rendering, environment, enemies, bosses, custom levels and campaign puzzle runtimes |
| Persistence and import/export | [orca_game/PERSISTENCE_REQUIREMENTS.md](../../orca_game/PERSISTENCE_REQUIREMENTS.md) | OG-PERSIST | Profile/save schema, resume snapshots, migrations, transfer adapters, live-save conversion and multi-store transactions |
| Native editor | [orca_game/editor/AGENTS.md](../../orca_game/editor/AGENTS.md) | OG-EDITOR-MOD / OG-EDITOR-REQ | Editor schema, tools, authoring, references, keyboard/focus behavior, validation, undo/redo, save/recovery, browser lifecycle |
| Echo and Convergence | [orca_game/bonus/AGENTS.md](../../orca_game/bonus/AGENTS.md) | OG-BONUS-MOD / OG-BONUS | Seven Echo stages, eight guardian rule identities including Convergence, phase/rule mechanics, projectile ownership and bonus progression |
| Automated acceptance tests, shared fixtures and generated reports | [tests/AGENTS.md](../../tests/AGENTS.md) and [tests/REQUIREMENTS.md](../../tests/REQUIREMENTS.md) | OG-TEST-MOD / OG-DOC-002 / OG-DOC-041..043 | Test ownership, root and package fixture setup, generated report artifacts, feature-ID links, assertion design and execution-evidence boundaries |
| Maintenance and generation tools | [tools/AGENTS.md](../../tools/AGENTS.md) and [tools/REQUIREMENTS.md](../../tools/REQUIREMENTS.md) | OG-TOOL / OG-DOC-003 | Inputs, outputs, validation, determinism, dry-run, destructive effects, generated artifacts, root review scripts and Python requirement traceability guard |
| Authored assets | [assets/AGENTS.md](../../assets/AGENTS.md) and [assets/REQUIREMENTS.md](../../assets/REQUIREMENTS.md) | OG-ASSET | Asset identity, source authority, manifest, atlas geometry, animation mapping, alpha, packaging and visual validation |
| CI and deployment | [.github/AGENTS.md](../../.github/AGENTS.md) and [.github/REQUIREMENTS.md](../../.github/REQUIREMENTS.md) | OG-CI / OG-DOC-027..029 | Workflow triggers/jobs/permissions plus container, Fly and nginx deployment configuration, build/test commands, artifacts, branch effects and failure behavior |
| Product, architecture and project documentation | [docs/AGENTS.md](../AGENTS.md) and [docs/REQUIREMENTS.md](../REQUIREMENTS.md) | OG-DOC | Product/design intent, architecture, parity, examples, reports, project metadata and source-review artifacts |
| Campaign level intent and puzzle design | [docs/level-design/](../level-design/) | OG-L01…OG-L21 / mechanic domain IDs | Canonical authored geometry, stable IDs, puzzle order, prerequisites, interactions, hazards, collectibles, progression and acceptance |

## How to use this index

1. Read the root AGENTS.md and requirements-first policy.
2. Read the nearest package AGENTS document before generating or modifying code.
3. Read the linked normative requirement document and the relevant feature-level requirement IDs. A module locator row is not authorization for new behavior.
4. For authored level changes, also read the canonical level-design documents and archived source/parity evidence specified by the package guide.
5. Update the owning requirement first when a behavior is missing or underspecified, then derive tests and source from its acceptance criteria.
6. In the PR, map every behavior-changing source file to approved feature IDs, and map each changed requirement to implementation and tests.
7. Keep this index, the file audit and source review ledger synchronized when ownership moves. Do not copy detailed requirements here.

## Review and verification status

Requirement existence, source review, automated execution and manual acceptance are separate dimensions:

- **Requirement exists:** the behavior has a normative feature-level contract and an owning ID.
- **Source reviewed:** the complete scoped source behavior was inspected against the requirement.
- **Automated checks executed:** exact commands ran on the candidate commit and results are recorded.
- **Manual acceptance:** desktop, real browser, visual, accessibility, gameplay and co-op checks were actually performed.

The current source review ledger remains the authority for source-review progress: [SOURCE_REVIEW_LEDGER.md](SOURCE_REVIEW_LEDGER.md). Pending and partial entries must not be marked reviewed merely because their module has a requirement row. The [file requirements audit](FILE_REQUIREMENTS_AUDIT.md) is a path ownership index, not proof of semantic completeness or correctness.

## Requirement ID rules

- IDs are stable and never reused for a different behavior.
- OG-*-MOD-NNN IDs are file/package ownership locators only.
- Feature IDs (for example OG-GAME-NNN, OG-EDITOR-REQ-NNN, OG-BONUS-NNN, OG-PERSIST-NNN, OG-Lxx-NNN) authorize concrete observable behavior.
- A feature without an approved requirement must not be added. If existing code already provides undocumented behavior, document its verified baseline as implemented-unverified or propose its removal; do not extend it silently.
- Internal helpers do not need independent feature IDs unless they expose a contract or cause an observable side effect.

## Historical provenance

Detailed module contracts were originally collected in this central document during the source-vs-runtime audits. They have been moved to orca_game/REQUIREMENTS.md, orca_game/PERSISTENCE_REQUIREMENTS.md, orca_game/editor/AGENTS.md and orca_game/bonus/AGENTS.md. Keep this page as a pointer only so future agents cannot mistake duplicated prose for multiple sources of truth.


## Consolidation rule

Use one normative statement for each shared behavior. Keep per-file OG-*-MOD and OG-DOC/OG-ASSET locator IDs stable for path traceability, but make them point to the shared contract instead of repeating it. Preserve genuinely distinct file-specific constraints in the locator row or a dedicated feature requirement. Do not merge requirements merely because two files have similar names or share an implementation helper; merge only when their observable contract and acceptance criteria are actually the same.
