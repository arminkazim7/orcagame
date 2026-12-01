# Agent 8 — Save and Load

Own `src/save/`. `SaveManager.js` is composed by `createGameRuntime()` and receives the player, progression, lives, score, power-up, checkpoint, and profile managers, plus callbacks for gameplay-state capture/validation/restoration.

## Current save boundary
Save data must remain compatible with the current configured campaign (21 regular levels, seven bonus stages, final-stage progress), three playable character types, difficulty records, permanent achievements, boss progression, score/lives/death count, power-up state, checkpoints, and relevant active gameplay/world state. The exact schema and version in `SaveManager.js` are authoritative.

## Responsibilities
- Maintain portable JSON save creation, download, file selection/load, validation, and safe application.
- Validate version, required fields, finite numeric values, configured IDs, and progression consistency before mutating runtime state.
- Preserve power-up serialization as `{ active, protectionHits }` and retain the independent shield/size-upgrade semantics.
- Preserve world snapshot validation/restoration through callbacks supplied by `main.js`.
- Reject malformed or incompatible data safely without leaving partially applied state.

## Integration rules
- Do not invent save fields based only on an older brief; inspect the current serializer and validator.
- Keep manual JSON export/import as the supported portable path; treat browser storage as optional only if the implementation explicitly supports it.
- Deliver round-trip, malformed-input, incompatible-version, and runtime restoration tests. Document the real schema/version and public methods.
