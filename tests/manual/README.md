# Manual browser test scenes

These pages are interactive test harnesses for systems that also have automated tests. They are intentionally kept separate from the Node test runner: `npm test` runs only files named `*.test.js` or `*.test.mjs`, while `npm run check` syntax-checks JavaScript under `src/` and `tests/`.

## Run

From the repository root, start a local HTTP server:

```sh
python3 -m http.server 8000
```

Open the relevant page:

| Harness | URL | Purpose |
|---|---|---|
| Engine | `/tests/manual/engine/` | Camera, input, collision, one-way platforms, pause and scene transitions |
| Player | `/tests/manual/player/` | Orca customization, physics, power-ups, damage and victory animations |
| Progression | `/tests/manual/progression/` | Power-ups, score, lives, checkpoints, unlocks and progression serialization |
| Save/load | `/tests/manual/save/` | Browser JSON save export and file-picker import |
| UI | `/tests/manual/ui/` | Main menu, map, HUD, pause, recovery, victory and touch controls |

The former root-level demo scenes are now grouped directly under this directory: `/tests/manual/index.html`, `/tests/manual/orca-adventure.html`, and the `test-scene*/` pages. They are supplemental harnesses, not a second production entry point.\n\nThe production game is launched from the repository root at `/index.html`. The build script bundles that same entry point into `dist/orca-adventure.html`.

## Automated coverage

Automated tests live alongside the corresponding system tests. The engine demonstration regression tests are in `tests/engine/DemoScene.test.js`; the reusable test scene they exercise is in `tests/manual/engine/DemoScene.js`.

Manual browser checks complement automated tests; they are not automatically executed by `npm test`.
