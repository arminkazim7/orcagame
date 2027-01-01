# Documentation index

This directory contains the maintained technical, design and acceptance documentation for Orca Adventure. The player-facing guide and quick-start instructions remain in the repository [README](../README.md).

## Primary acceptance and parity record

- [Parity audits, specifications and acceptance runbook](PARITY_AND_ACCEPTANCE.md) — source-parity findings, known gaps, implementation evidence and desktop/browser acceptance boundaries.
- [Repository instructions](../AGENTS.md) — source-of-truth rules, implementation constraints, testing requirements and contribution workflow.

## Level design

- [Campaign stage designs](level-design/CAMPAIGN_STAGES.md) — authored campaign and bonus-stage design.
- [Design principles](level-design/DESIGN_PRINCIPLES.md) — level-authoring and review principles.
- [Mechanic designs](level-design/MECHANICS.md) — shared mechanics, level composition and explicit non-goals.
- [Puzzle systems](level-design/PUZZLE_SYSTEMS.md) — puzzle runtime, solver and Tide Trials.

## Project and runtime references

- [Architecture](project/ARCHITECTURE.md) — integration status, interfaces and terrain handoff.
- [Module requirements](project/MODULE_REQUIREMENTS.md) — module-level runtime contracts and validation rules.
- [Source review ledger](project/SOURCE_REVIEW_LEDGER.md) — reviewed, partially reviewed and pending source modules.
- [F-06 ecosystem puzzles](project/F06_ECOSYSTEM.md) — ecosystem handoff and specifications.
- [Agent handoff archive](project/HANDOFF_ARCHIVE.md) — historical implementation handoffs.
- [Agent handoff template](project/architecture/handoffs/AGENT_HANDOFF_TEMPLATE.md) — template for new handoff records.

## Historical records

- [Historical Pygame port test report](archive/root-test-reports/REPORT.md) — retained historical report; it is not current test evidence.
- The archived JavaScript source is available from the repository's [`javascript-final` tag](https://github.com/arminkazim7/orcagame/tree/javascript-final).

## Maintenance notes

- Keep current player instructions in the root README, not in a second player-guide document.
- Record implementation contracts and actual verification evidence separately. Automated tests, desktop playtesting and Pygbag/browser acceptance are independent gates.
- Treat old handoffs and archived reports as historical records; do not present them as current acceptance evidence.


- [File-level implementation requirements audit](project/FILE_REQUIREMENTS_AUDIT.md) — per-file contracts for Python runtime, editor, persistence, rendering, campaign and tool modules.
