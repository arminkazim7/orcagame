# AGENTS.md — CI and deployment workflows

Follow root `AGENTS.md` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`.

- Every workflow, job, trigger, permission and deployment side effect must implement an approved `OG-CI-…` requirement in `REQUIREMENTS.md`.
- A workflow should enforce requirements, not create product behavior or modify authored source/assets without an explicit generation requirement and source-of-truth check.
- Pin or otherwise review action versions, minimize permissions, scope path triggers and preserve reproducible checkout/runtime dependencies.
- Define failure propagation, artifacts, concurrency, secrets/permissions and branch effects explicitly.
- A green build is evidence only for commands actually run. It is not interactive browser, desktop, accessibility or visual acceptance.
- Update the workflow contract and relevant tests/build docs in the same change.


## Pull request traceability

Use PULL_REQUEST_TEMPLATE.md for every PR. Require new capabilities to identify approved requirement IDs and owning documents; preservation/conformance fixes may use implemented-unverified or verified baseline IDs, and tests must map back to those IDs. A PR must not be approved while an implemented behavior has no requirement, even when its source file has a generic per-file row. Mark requirement status, source review, automated test execution and manual acceptance independently.


- The Python port workflow must fetch full history for pull requests and run `tools/validate_requirement_traceability.py` against the PR base/head before compile and pytest. A changed Python module without a feature-level ID in its header, or with an ID absent from its owning normative document, must fail CI.
