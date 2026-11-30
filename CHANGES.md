# Uploaded design-review fixes

These changes were supplied in `orcagame-fixes.zip` and ported into the `fixes/uploaded-design-review` branch.

## Files updated

- `src/game-config.js` — central gameplay tuning, fixed-step physics and bonus-stage configuration.
- `src/game-state.js` — player start position sourced from canonical configuration.
- `src/event-bus.js` — notify all listeners before rethrowing one error or an `AggregateError`.
- `src/main.js` — live input accessors, menu-safe keyboard handling, state label consistency and bounded simulation sub-steps.
- `src/worlds/WorldSystem.js` — shared safe respawn handling, one-time bonus unlock and completion events, reusable collision bounds.
- `src/progression/ProgressionManager.js` — idempotent bonus campaign unlock announcements.
- `src/save/SaveManager.js` — 21-level defaults, configurable bonus stages and character types, shared legacy boss-ID migration, and explicit rollback failure reporting.
- `README.md` — documentation for the longer campaign and runtime reliability changes.
- `tests/worlds/fixes.test.mjs` — regression tests for the fixes above.

## Validation

Automated tests have been added but have not yet been executed in this environment. Run from `src/`:

```bash
npm test
npm run check
npm run build
```

Browser playtesting remains a separate acceptance step.
