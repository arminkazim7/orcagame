# project/tools/ — implemented requirements

Read the repository `AGENTS.md` first. Scripts here are one-off development tooling, not part of the game bundle.

## apply-bonus-bosses.mjs — echo-boss patch tool
- `node project/tools/apply-bonus-bosses.mjs [repo-root] [--check]` wires the seven echo-guardian rules (`src/enemies/bonusBosses.js`) into `src/enemies/bosses.js` and `src/enemies/index.js` by applying marker-guarded text edits (import, `bonusRule` definitions, `boss.bonus` state, `updateBonusBoss` dispatch, `boss.bonus?.hold` patrol stop, `windowOpen` API field, `resolveBonusHit` damage resolution).
- Idempotent: every edit has a marker and reports `already applied`; if expected text is missing it writes **nothing** and names the failing edit. `--check` reports without writing.
- Current state: all edits are already applied on `main` (`--check` reports every edit as applied), so running it is a no-op. Behaviour now lives in the enemies source; change that code directly and update `src/enemies/AGENTS.md` and `docs/BONUS_BOSSES.md`, not this script.
