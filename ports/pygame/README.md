# Orca Adventure — Python/Pygame port

The Python implementation in this directory is a separate port. The JavaScript game at the repository root remains the reference implementation; this port is not yet a feature-complete replacement.

See the [main README](../../README.md) for the player guide, campaign and level descriptions, enemies, controls, co-op instructions and gameplay walkthroughs. This file is limited to setup and run instructions. Implementation status, parity gaps, open acceptance work and the contribution rules are in [AGENTS.md](AGENTS.md).

## Status
The port is **not yet a feature-complete replacement** for the JavaScript game. The Surface (F-05) is an intentional Pygame-only Arctic traversal extension, not a pending JavaScript parity item. PP-1 score-based extra lives, PP-2 Orcalord progression, PP-8 `GTA6` cheat unlock, PP-9 next-life HUD meter and PP-10 per-level best-time records and PP-11 breath/pressure validation parity, PP-12 Deep Sea Trench darkness/lantern lighting and PP-13 enemy/guardian rendering parity regression guards are implemented on merged feature branches; PP-14 presentation regression guards are implemented in merged PR #461. PP-15 adds a repeatable desktop/browser runtime acceptance runbook; it does not claim that manual acceptance has been performed. Automated execution and desktop/browser visual acceptance remain pending.

The latest uploaded full-suite report was generated on **2026-12-18 11:35:56 UTC** against merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05` (PR #249) and records **1,645 passed / 1,653 tests, zero failures, zero errors and 8 skipped**. The report confirms that the three Player 2 regressions from the preceding report are resolved. PRs #247 and #249 are merged; the report-upload commit `9fa07c00e090859334a7537c9e1a16836c23e5e4` only updates report artifacts. No separate GitHub Actions run or desktop/browser acceptance result is recorded here.

PR #242 added regular-enemy and enemy-owned-projectile restore for Echo 1–7 and Convergence, persisted in validated `echo_walkers` checkpoints. It also added a shared route/follow runtime for the source-authored schools on campaign Levels 1 and 3 and Echo 1 and 4, including rendering, live-save import and checkpoint persistence. Existing Level 2 and Level 11 school adapters remain in place. PR #243 fixes the report regressions: JSON-stable projectile colours, per-stage Echo source-level expectations, matching restore difficulty, and bounded large-delta school updates. The source currently authors no per-school member/scatter rosters, no campaign predator/prey roster and only one timed Seedshot device; those are not missing authored features.

PP-5's expanded automated source-data parity guard is implemented on the current branch; CI refreshes the JavaScript fixture and checks all 21 campaign layouts, campaign/Echo/Convergence puzzle data, school and companion contracts, light-network device bindings, guardian tuning and phase records. PP-7's static subsystem-by-subsystem source-vs-Python audit is recorded in [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md). [PR #247](https://github.com/testuserforme123777-byte/orcagame/pull/247) is merged and ports the source-authored gameplay/boss/Echo/Convergence tracks and half-beat scheduler, campaign/Echo adaptive motifs, complete multi-note SFX/victory fanfare, positional sonar ping, multi-note Orca-call phrases, missing source note constants, Player 2 defaults and Norn's Shade shortcuts (including migration of existing default bindings). [PR #249](https://github.com/testuserforme123777-byte/orcagame/pull/249) is also merged; it aligns Player 2 defaults with the save schema while retaining built-in legacy interaction aliases. The latest uploaded report passes with 1,645/1,653 tests and 8 skips. Desktop campaign/guardian playthroughs, input/audio acceptance, Pygbag build/browser testing and visual/accessibility acceptance remain open; the port is not yet a feature-complete replacement. Previously reported coral-layering, Level 4 mirror-interaction, Journal icon-overlap and badge-count issues are listed for current-build retest in [AGENTS.md](AGENTS.md).

## Requirements and setup

- Python 3.10 or newer
- pygame-ce 2.5.8 or newer
- pytest for tests
- pygbag for browser packaging

Install the port and its test/browser dependencies from this directory:

```powershell
py -m pip install -e ".[test,web]"
```

Node.js and npm are not required for the Python test suite.

## Run and verify

Run the desktop game:

```powershell
py main.py
```

Run the tests:

```powershell
py -m pytest
```

Package for the browser:

```powershell
py -m pygbag .
```

Pygbag serves the local build at the address it reports (normally `http://localhost:8000`). The app uses an asynchronous `main()` loop and yields with `await asyncio.sleep(0)` each frame. Source sprite sheets are stored under `assets/`; the runtime does not request remote game assets.

## Developer shortcuts

These are development shortcuts for selecting content directly; the normal title and stage selectors remain available.

| Shortcut | Starts |
|---|---|
| F1–F21 | Campaign Levels 1–21, respectively |
| Ctrl+B, Ctrl+N, Ctrl+M, Ctrl+G, Ctrl+H, Ctrl+J, Ctrl+K | Echo 1–7, respectively |

For gameplay controls and in-game menu instructions, use the [main README](../../README.md).

## Technical references

- [Port agent file](AGENTS.md) — module parity map, gaps, open acceptance work, porting workflow, rules and checklists.
- [Pygbag quick start and asset requirements](https://pygame-web.github.io/wiki/pygbag/)
- [pygame-ce image loading and SVG rasterization](https://pyga.me/docs/ref/image.html)
- [pygame-ce project](https://github.com/pygame-community/pygame-ce)
