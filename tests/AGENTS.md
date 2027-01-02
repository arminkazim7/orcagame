# AGENTS.md — automated acceptance tests

Follow root `AGENTS.md` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`. This folder contains executable acceptance criteria, not the product source of truth. The repository-root `conftest.py` is also part of this test scope and is normatively specified in `tests/REQUIREMENTS.md`.

- Read the owning feature requirements before writing or changing a test. A test must assert a stated requirement; do not use test setup or a test name to invent product behavior.
- Link every feature-focused test/module to the requirement IDs it verifies. Prefer a module docstring line such as `Requirements: OG-GAME-001, OG-INPUT-002`; use specific IDs, not only a subsystem name.
- Tests should exercise public behavior. Private implementation assertions are acceptable only for explicit architectural invariants or otherwise unobservable safety boundaries and must name the requirement.
- Cover normal path, preconditions, invalid input, blocked/prerequisite path, boundary values, state round-trip and rollback/failure behavior as applicable to the requirement.
- Test deterministic time/randomness, both divers and both desktop/browser paths where the requirement calls for them. Tests must not depend on execution order or mutate production defaults.
- Every new production feature needs tests; every test must map back to an approved or explicitly proposal-only requirement. Remove orphan tests or document the maintenance/tooling contract that justifies them.
- Do not loosen/remove a failing assertion to make implementation pass unless the owning requirement is deliberately changed first.
- Record exact pytest/compile results. Test definitions, test count, CI workflow configuration and old reports are not execution evidence.

- Shared coverage dimensions are defined once in `REQUIREMENTS.md`; a per-file row narrows module scope and does not imply every listed dimension is asserted by every test file.
- Keep manual desktop, browser, visual, accessibility and playthrough acceptance distinct from automated test success.

Root `test-reports/` generated outputs are test artifacts and are owned by `REQUIREMENTS.md`; historical reports under `docs/archive/` remain documentation records.

Owning details: `REQUIREMENTS.md`. Repository traceability index: `../docs/project/FILE_REQUIREMENTS_AUDIT.md`.
