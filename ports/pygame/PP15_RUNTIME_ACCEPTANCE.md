# PP-15 — Pygame runtime acceptance runbook

## Purpose

PP-15 does not claim another gameplay feature. It makes the remaining release
acceptance work repeatable and records evidence against one exact commit.
Automated pytest coverage, Pygbag packaging, desktop play, browser behavior,
visual parity and assistive-technology checks are separate gates.

## 1. Automated baseline

From `ports/pygame/`, on the candidate commit:

```bash
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy python -m pytest -q -rA
python -m compileall -q main.py orca_game tests
```

For source-data parity, run the repository workflow's fixture export before
pytest:

```bash
node --experimental-default-type=module tools/export-puzzle-data-parity.mjs > ports/pygame/tests/fixtures/puzzle-data-parity.json
```

Record the commit SHA, Python/pygame-ce versions, test totals, skips and any
failure details. A historical report is not evidence for a newer commit.

## 2. Pygbag packaging smoke build

The Pygame GitHub Actions workflow builds the browser package on every matching
push and pull request:

```bash
python -m pip install -e ".[web]"
python -m pygbag --build .
```

The `pygame-pygbag-build` artifact contains `build/web/`. A successful package
build checks packaging only; it does not replace opening the game in a real
browser and exercising its controls, audio, persistence and rendering.

## 3. Desktop acceptance

Run `python main.py` from this directory. Record OS, display resolution,
windowed/fullscreen mode and input devices. At minimum:

- [ ] Title, profile, options, controls and accessibility settings.
- [ ] Start, pause, resume, restart and return-to-title flows.
- [ ] Campaign Levels 1–21, including puzzle completion and guardian defeat.
- [ ] Echo 1–7 and The Convergence, including unlock and victory flows.
- [ ] Local co-op: both players' movement, interactions, damage, recovery and
      shared progression.
- [ ] Audio, captions, Sound Radar and mute/volume settings.
- [ ] Save/restore, portable import/export and interrupted-run resume.
- [ ] Journal and Badge Collection at supported window sizes.
- [ ] Deep Sea Trench darkness and lantern visibility; check platform occlusion.
- [ ] Previously reported coral layering, Level 4 mirror interaction,
      Journal icon overlap and badge-count behavior.

For each failure, capture the level/screen, reproduction steps, expected source
behavior, actual Pygame behavior and a screenshot or short recording.

## 4. Pygbag/browser acceptance

From this directory:

```bash
python -m pygbag .
```

The normal browser URL launches the game. Open the same URL with
`?editor=1` (for example, `http://localhost:8000/?editor=1`) to launch the
standalone level editor. The editor uses a cooperative asynchronous frame loop;
a synchronous desktop loop would block browser rendering and input dispatch.

Record browser name/version, OS, viewport size and the exact candidate SHA.
For the editor route, verify:

- [ ] The editor opens from `?editor=1`; the normal URL still opens the game.
- [ ] Palette selection, canvas placement, pointer drag/resize and keyboard
      shortcuts respond without a frozen page.
- [ ] Browser resize keeps the canvas, palette and inspector usable.
- [ ] Create, validate, save, reload and play-test a custom level; Esc returns
      to the editor with its document and view intact.
- [ ] Browser console has no uncaught runtime errors.

Then repeat the desktop gameplay flows above in the browser, with particular
attention to keyboard focus, pointer/touch input, audio activation policies,
resize behavior, save persistence and loading/reload behavior. Confirm the
browser console has no uncaught runtime errors. Automated query-routing and
cooperative-loop tests do not replace this manual browser session.

## 5. Visual and accessibility review

Compare the same scenes and states in the JavaScript reference and Pygame port.
Review player/enemy/guardian animation, attack telegraphs, damage/defeat states,
world palettes, HUD, Journal, badges, darkness and light occlusion.

Check keyboard-only navigation, focus/selection feedback, narration/captions,
large text, high contrast and reduced motion. Record the assistive technology
and platform used; do not mark a check complete solely because a setting exists.

## 6. Evidence record

Copy this template into the PR or release report:

| Field | Result |
|---|---|
| Candidate commit SHA | |
| Date and tester | |
| Python / pygame-ce | |
| OS / desktop resolution | |
| Browser / version / viewport | |
| Automated pytest totals and skips | |
| Compile check | |
| Pygbag packaging build | |
| Desktop campaign / Echo / Convergence | |
| Desktop co-op / audio / save-restore | |
| Pygbag build and browser flows | |
| Visual parity findings | |
| Accessibility findings | |
| Defects / follow-up issue links | |

Use **pass**, **fail**, or **not run** for each gate. Keep unknown or
unexecuted items explicitly pending; do not infer acceptance from unit tests.
