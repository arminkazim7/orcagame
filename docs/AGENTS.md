# AGENTS.md — product, architecture and project documentation

Follow root `AGENTS.md` and `docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md`.

- Campaign and mechanic documents define authored intent; architecture and module requirements define runtime contracts; parity docs define source compatibility and explicit divergence.
- Keep each requirement in its nearest owning document. Use links instead of copy-pasting detailed values into multiple sources.

- Where several artifacts share the same lifecycle or acceptance contract, state that contract once and keep per-file requirement IDs as traceability locators. Retain each file's distinct role, constraints and evidence status; do not flatten genuinely different behavior.
- Clearly label normative requirements, approved proposals, deferred ideas, unsupported mechanics, implementation notes, test evidence and manual acceptance status.
- A backlog item or concept is not authorization to ship. Promote it into an approved requirement with acceptance criteria before implementation begins.
- Document intentional simplifications, missing behavior and cross-platform differences. Do not present decorative behavior as interactive or unverified behavior as accepted.
- Update central indexes and source review ledgers when files or requirement ownership change; indexes do not replace the normative local contract.
