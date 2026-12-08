# Progression module

The integrated progression systems live in `src/progression/` and are composed by `src/main.js`. They manage checkpoints, lives, score, power-ups and campaign progression.

## Power-up behavior

- Sea Berry and Golden Krill are mutually exclusive size/jump upgrade tiers.
- Bubble Shell supplies one-hit protection and can coexist with either size upgrade.
- Collecting any power-up refreshes protection to one hit.
- Consuming protection removes only the shield; an active size/jump upgrade remains.
- `clearPowerUp()` and all-lives-lost recovery clear all power-up effects.
- Power-up state is serializable and persists across level transitions.

See [`../../docs/PROGRESSION_API.md`](../../docs/PROGRESSION_API.md) for manager APIs, event payloads, integration order and serialization.

## Verification

Run from this directory:

```sh
npm test
npm run check
npm run build
```

The test runner executes the repository-level `tests/` suite. The integrated browser demonstration is `../../tests/manual/progression/index.html`; serve the repository over HTTP rather than opening ES modules with `file://`.

Passing automated checks does not replace browser acceptance. See [`../../project/architecture/INTEGRATION_STATUS.md`](../../project/architecture/INTEGRATION_STATUS.md) for current integration status and remaining release gates.
