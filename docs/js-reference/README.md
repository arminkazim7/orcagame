# JavaScript reference (archived)

The original JavaScript implementation of Orca Adventure was removed from `main` when the Python/Pygame port became the
whole repository.

- **Last commit that contains it:** `1306e2fe8e000fe29eb590bc9ad8152f595253a5` — tag **`javascript-final`**.
- **Browse it:** `git show javascript-final:src/worlds/puzzle-data.js`, or check it out next to this repository:
  `git worktree add ../orca-js javascript-final`.
- **Paths in these documents** such as `src/worlds/puzzle-data.js` refer to that tag.

## What is archived here
- `AGENTS.md` and `<module>/AGENTS.md` — the per-module requirement files of the JavaScript game (the behavioural reference).
- `assets/` — the art template guides and notes; `tests/manual/README.md` — notes for the old manual browser checks.
- Other documents moved from the old root: `../PLAYER_GUIDE.md`, `../legacy/`, `../project/` (the deployment files there
  describe the JavaScript site and are historical; `PROJECT_STRUCTURE.txt` describes the old layout), `../level-design/`.

## Regenerating the puzzle-data parity fixture
`tests/fixtures/puzzle-data-parity.json` was produced by `tools/export-puzzle-data-parity.mjs` from the JavaScript source.
It is now a frozen contract. To refresh it deliberately:

```bash
git worktree add ../orca-js javascript-final
cd ../orca-js
node --experimental-default-type=module tools/export-puzzle-data-parity.mjs > ../<this repo>/tests/fixtures/puzzle-data-parity.json
```

Removed together with the JavaScript: the Node test suite, the browser build, `index.html` and the `node-tests.yml` workflow.
