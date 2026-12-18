#!/usr/bin/env python3
"""Restate the remaining Pygame-port work as dedicated packages (reviewed on main at d1b00ed0, 2026-12-16).

Usage:
  python patch_port_packages.py [path/to/ports/pygame] [--dry-run] [--force] [--clean]

Edits (documentation only; no code or tests are touched):
  ports/pygame/AGENTS.md            "## Remaining implementation work" becomes packages PP-0..PP-7, each with evidence
                                    verified in code, scope, steps, acceptance and dependencies; known-gap items point at
                                    their package; stale test-status sentences are replaced by the 2026-12-16 report.
  ports/pygame/README.md            status paragraph: current report (1,518 tests, 15 failing) and EP-6 status.
  ports/pygame/orca_game/editor/AGENTS.md   EP-6 / EP-7 status lines (merged, with failing tests tracked by PP-0).
  --clean                           also deletes the stray one-off script orca_game/editor/handoffs/patch_editor_state.py

Safety: the old remaining-work section is only replaced if it is byte-identical (SHA-256) to the one reviewed. If someone
edited it since, the script stops and says so (re-generate, or --force to replace it anyway). Every other edit is an
exact/anchored replacement that is skipped with a note when its anchor has moved. No .bak files. Safe to run twice.
"""
import hashlib
import re
import sys
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY, FORCE, CLEAN = ("--dry-run" in sys.argv[1:], "--force" in sys.argv[1:], "--clean" in sys.argv[1:])
MARK = "<!-- port-packages-2026-12-16 -->"
OLD_SECTION_SHA256 = "6afb0bcc2c4e80cf4eda13bc70aa832f05424a9fcbd4b84dab05b13d598b05bf"

NEW_SECTION = '''## Remaining implementation work
''' + MARK + '''
Implementation only: acceptance gates (full playthroughs, guardian visuals, desktop input/audio, Pygbag) stay in the sections below and are not packages. Re-reviewed on 2026-12-16 against `d1b00ed0`: every "Evidence" line below was checked in code or by running the suite (pygame-ce 2.5.8, SDL dummy drivers: **1,518 tests, 15 failing**, identical to the owner's uploaded report for `cc265425`). Anything marked *not verified* was not checked.

**How to use a package.** One package = one branch/PR that an agent can finish alone. Start with PP-0 (the gate); the others are independent unless a package lists a dependency. Change the package's status line in the same PR, and remove a package only when its acceptance holds on a **green full run** (CI plus a fresh uploaded report). Sizes are rough estimates (S ≈ a day, M ≈ several days, L ≈ a week or more).

| ID | Package | Size | Depends on | Status |
|---|---|---|---|---|
| PP-0 | Restore a green suite (gate) | M | — | open: 15 failing tests |
| PP-1 | Score-based extra life | S | PP-0 | open: missing in code |
| PP-2 | Orcalord unlock, persistence and banner | M | PP-0 | open: missing in code |
| PP-3 | Active-run JavaScript import: remaining categories | L | PP-0 (group A) | open: partial, tests red |
| PP-4 | F-06 ecosystem completion (audit first) | L | — | open: partial |
| PP-5 | Puzzle-data parity guard (decision + test) | M | — | open: decision pending |
| PP-6 | The Surface: record the contract | S | — | open: decision pending |
| PP-7 | Source-vs-Python feature audit | M | — | open: not started |

If PP-1 and PP-2 both change a save format, land them one after the other and bump `SAVE_VERSION`/`RESUME_VERSION` once per PR with a migration test, as the data rules require.

### PP-0 — Restore a green suite (gate)
**Evidence.** The owner's uploaded report (`cc265425`, 15:00 UTC) and a local run on `d1b00ed0` both show **15 failures**; in the same three test files there were 23 failures at the "close EP-7" commit (`fcc55082`), falling to 15 after `c640cdba`/`2df1dd11`, so the branch merged red.
- **A. JavaScript live import (13)**, `tests/test_javascript_live_import.py`: the adapter returns `(False, "Unsupported … snapshot.")` where the tests expect `(True, "")` for the regular guardian snapshot, the two legacy-encounter/boss-ID cases and the eight Echo/Convergence guardian cases; two further assertions fail on message text (`"validated encounter entities"` is missing from the success message; the unmapped-object message says "object" where the test expects "objects"). The EP-6 contract in `orca_game/editor/AGENTS.md` says these snapshots are supported, so the likely defect is over-strict validation, but decide test-versus-code per test.
- **B. Kelp gate (1)**, `test_editor_places_and_inspects_kelp_growth_and_gate_fields`: the typed gate width/height control **stores `-3.0` instead of rejecting a non-positive value** with a "positive" message. This is a real editor defect (invalid data reaches the document).
- **C. Typed collection inspector (1)**, `test_puzzle_device_transitions_and_light_network_nodes_use_typed_controls`: adding a transition to an imported authored device adds nothing (`len([]) == 0`). The test seeds `objective["authored_puzzle"]`; check whether the test or the editor reads the wrong location.

**Steps.** Fix groups A–C (each failing test either gets a code fix or a justified expectation change recorded in the PR); re-run the full suite locally and on CI; upload the new report. **Acceptance.** 0 failures in the full suite on CI and in the uploaded report; README/AGENTS status text regenerated from that report; no `xfail` without a package ID in its reason.

### PP-1 — Score-based extra life
**Evidence.** JS: `scoreLifeThreshold: 10000` (`src/game-config.js`) and `ScoreManager.addScore` grant one life for every crossed 10,000-point threshold, including several in one call (`src/progression/AGENTS.md`). Port: `Game.score` is set at `game.py:350` and only incremented by two fixed awards (`:1149`, `:1580`); no threshold exists anywhere in `orca_game/`.
**Scope.** One scoring entry point (`Game.add_score`) used by every award; next-threshold tracking derived from the score; grant lives per crossed threshold; keep the 99-life cap; HUD/narration feedback as in JS. Not verified: whether co-op score is shared or per player in JS, and whether the score is already persisted in resume data. Check both first.
**Steps.** (1) Read JS `ScoreManager`/HUD behaviour for the exact feedback and co-op rule. (2) Implement. (3) Persist only if the score is persisted; derive the next threshold from the restored score so old saves never double-grant; bump versions only if a new field is stored.
**Acceptance (tests).** 9,999 → none; crossing 10,000 → +1; one award crossing two thresholds → +2; cap at 99; resume round-trip and a pre-change resume file give the same lives; easy and hard behave the same.

### PP-2 — Orcalord unlock, persistence and banner
**Evidence.** JS `ProgressionManager.js:51` unlocks Orcalord permanently once every level (21) has a hard completion (`orcalordRequiresAllHard`), emits `orcalord.unlocked`, stores `orcalordUnlocked` in `SaveManager`, shows "ORCALORD ACCESS UNLOCKED" (`UIManager.js:198`) and an Orcalord indicator on the world map (`src/ui/AGENTS.md`). Port: only the platform id `orcalord-arena` (`world.py:856`, `bonus/data.py:1223`); `save_data.py` has no such flag.
**Scope.** `orcalord_unlocked` in progress data with `SAVE_VERSION` migration that derives it from existing hard completions; unlock rule and one-time notice; banner on the title/menu; indicator on the atlas/map and Journal state; portable JSON export/import (`save_transfer.py`); the JavaScript profile import must carry `orcalordUnlocked` (check `javascript_live_import.py`); narration text.
**Out of scope.** Any playable Orcalord fight: the JS source has none, only the flag, the banner and the platform id.
**Acceptance (tests).** Unlock only with hard completions of all 21 levels (easy-only does not); permanent once set; migration of a save with all hard completions; export/import and JavaScript-profile-import round trips; banner and indicator render; narration emits the notice once.

### PP-3 — Active-run JavaScript import: remaining categories
**Evidence.** The EP-6 adapter (`javascript_live_import.py`) maps puzzle progress by ID, regular enemies, campaign guardians, projectiles and Echo/Convergence guardians, and co-op by the JS restore rule; breath/pressure runtime, active Shade traces and non-empty school/companion/predator-prey/phase state still fall back to profile-only (see `orca_game/editor/AGENTS.md`, EP-6). **Depends on PP-0 group A**: the existing categories must be green first.
**Scope.** One validated adapter per remaining category, each translating by stable ID, rejecting unknown IDs, bounding collection sizes and failing closed (no partial write): (a) breath/pressure state, (b) Norn's Shade traces, (c) school/companion state, (d) predator-prey/phase state. Add JSON fixtures produced by the JavaScript `SaveManager` (record how they were produced; Python tests must not need Node).
**Acceptance (tests).** Per category: a supported snapshot restores exactly; an unknown ID, an out-of-range value and an ambiguous snapshot each fall back without touching existing resume data. Update the conversion contract in this file. A real browser-save hand test is recorded separately as acceptance.

### PP-4 — F-06 ecosystem completion (audit first)
**Evidence.** Present: shared evaluators with `occlusion` modes `none`/`solid_geometry` (`ecosystem_fields.py`), predator/prey runtime wired into `Game` (`game.py:143, :1037`), custom-level ecosystem checkpoint/resume (`resume_data.py`, `ecosystem_state`). The JavaScript campaign data authors **no** predator/prey roster (0 references in `level-data.js`/`puzzle-data.js`; `PredatorPrey.js` is used only by `PuzzleSystem.js`). Not verified: which of the four sub-items below are already complete, because the earlier list predates several merges.
**Steps.** (1) **Audit:** a table of the four items marked done/partial/missing with the test that proves each. (2) Competing and simultaneous tagged fields with solid-geometry occlusion for movable objects. (3) Combined lure and flee-light with response-tag filtering, then move the legacy whistle-lure path (`game.py` whistle handling) onto the shared evaluator, only after (2) passes. (4) Campaign (non-custom) save/resume of field controls, puzzle latches and encounter state with ID validation, recomputing transient acceleration after restore. (5) Record that predator/prey stays port-only (custom levels) until the source authors a roster.
**Acceptance (tests).** One deterministic test per item including blocked paths (occluded field, invalid controller/creature/object IDs on restore); the audit table committed in this file.

### PP-5 — Puzzle-data parity guard (decision + test)
**Evidence.** Each level module transcribes `src/worlds/puzzle-data.js` by hand (docstrings in `level_eight.py`, `level_eleven.py`, `level_fifteen.py`), so a JS puzzle change silently drifts.
**Decision to record here.** Option A (recommended): keep the Python modules and add a drift test that compares device IDs, required states and the key constants of each level module with a JSON fixture exported once from the JavaScript data (the export script lives in `tools/`; Python tests do not need Node). Option B: load the shared record shape from data at runtime (larger change; only if the owner wants it).
**Acceptance (Option A).** The fixture and its export script are committed; a test fails when a level module disagrees with the fixture; the list of constants checked, and any deliberately excluded, is documented.

### PP-6 — The Surface: record the contract
**Evidence.** `waterline` appears nowhere in `src/`; `surface.py` (Levels 13–15) is port-only.
**Scope.** Mark it permanently port-only (owner decision), document the single contract (waterline, openings, ballistic breach, spyhop, `surface_profile` `schema_version: 1`), and remove the wording that says it "cannot be called at parity". If the owner instead wants JavaScript parity, open a separate JavaScript package; this one then closes as "superseded".
**Acceptance.** Documentation only: the contract paragraph exists once; Known gaps and the F-05 checklist entry no longer imply a pending parity.

### PP-7 — Source-vs-Python feature audit
**Evidence.** The checklist item "Source-vs-Python feature audit" is unchecked; the module map is explicitly not a substitute for it.
**Scope.** For each `src/<module>/AGENTS.md` (player/physics, input, UI, audio, puzzle/environment, progression, persistence, encounters) review the JavaScript requirement list against the port and record each difference as a row with JavaScript file and port file references, the review date and the commit.
**Acceptance.** Every JS module has a reviewed row; each new difference becomes a Known-gaps entry and a package stub (or an accepted-difference note). Output is documentation, not code.

'''

STATUS_AGENTS = (
    "The latest uploaded full-suite report was generated 2026-12-16 at 15:00 UTC against merge commit "
    "`cc26542599ffa84e607df208356a7434687ed934` (PR #235): **1,518 tests executed, 1,503 passed, 15 failed, 0 errors "
    "and 0 skipped** (13 in `test_javascript_live_import.py`, one kelp-gate editor test and one typed-inspector test; "
    "package PP-0). A local run on `d1b00ed0` reproduced exactly these 15. The report verifies the automated suite only; "
    "it does not establish desktop, Pygbag/browser, assistive-technology or full source-parity acceptance. See "
    "`test-reports/REPORT.md` for details. “No related failure reported” does not establish complete gameplay or "
    "platform acceptance.\n"
)

AGENTS_REGEX = [
    ("status paragraph (report)", r"The latest uploaded full-suite report was generated 2026-12-16 at 10:08:44 UTC.*?platform acceptance\.\n", STATUS_AGENTS, re.S),
    ("header review line", r"Reviewed against `main` at `1ae3fe57` \(2026-12-16\):",
     "Reviewed against `main` at `1ae3fe57` (2026-12-16); remaining implementation work re-reviewed against `d1b00ed0` with a full local test run (see *Remaining implementation work*):", 0),
    ("verification record bullet",
     r"- pygame-ce is not installed in the authoring sandbox, so the full suite \(1,070 `def test_` functions in 90 files under `tests/`\) has not been run in this review\.",
     "- 2026-12-16: full suite run locally on `d1b00ed0` with pygame-ce 2.5.8 and SDL dummy drivers: **1,518 tests, 15 failing** (listed in package PP-0), matching the uploaded report for `cc265425`.", 0),
    ("known gap 1", r"(?m)^(1\. No score-based extra life \(10,000-point rule\) — JS `src/progression/AGENTS\.md`\.)$", r"\1 Package PP-1.", 0),
    ("known gap 2", r"(?m)^(2\. No Orcalord unlock or banner \(JS `orcalordUnlocked`\)\.)$", r"\1 Package PP-2.", 0),
    ("known gap 4", r"(\(see save row\)\.)(\n5\. F-06)", r"\1 Package PP-3.\2", 0),
    ("known gap 5", r"the F-06 list under \*Open acceptance work\* and \*Remaining implementation work\* are the to-do\.",
     "package PP-4 under *Remaining implementation work* is the to-do.", 0),
]
README_REGEX = [
    ("report sentence", r"The latest uploaded full-suite report was generated on 2026-12-16 at 12:33 UTC against commit `2b28f20` and records \*\*1,496 passed / 1,496 tests\*\*, with no failures, errors or skips\.",
     "The latest uploaded full-suite report was generated on 2026-12-16 at 15:00 UTC against commit `cc265425` and records **1,503 passed / 1,518 tests** with **15 failures** (package PP-0 in [AGENTS.md](AGENTS.md))."),
    ("report scope sentence", r"This report includes the EP-3 typed-inspector and EP-5 state-machine/optical-effect changes\.",
     "This report includes the EP-3 to EP-7 editor changes."),
    ("EP-6 status", r"EP-6 active-run import adapters are now implemented on branch `feature/pygame-editor-ep6-live-state-import`; its new focused tests still require PR CI verification\.",
     "EP-6 active-run import adapters are merged (#233); 13 of their tests currently fail (PP-0)."),
]
EDITOR_EXACT = [
    ("EP-6 status line",
     "**Status: implementation in branch `feature/pygame-editor-ep6-live-state-import`; focused regressions added; PR CI verification pending.**",
     "**Status: merged in #233. The adapter is implemented, but 13 of its tests fail on `main` at `d1b00ed0` (package PP-0 in the port `AGENTS.md`). Desktop acceptance with real JavaScript saves is pending.**"),
    ("EP-7 status line",
     "**Status: implementation complete in this branch; focused regression coverage added. PR CI and interactive desktop acceptance remain to be recorded.**",
     "**Status: merged in #234. Two tests fail on `main` at `d1b00ed0` (kelp gate width accepts a negative value; one typed-inspector transition test; package PP-0). Interactive desktop acceptance remains to be recorded.**"),
]
STRAY = "orca_game/editor/handoffs/patch_editor_state.py"


def find_root() -> Path:
    start = Path(ARGS[0]) if ARGS else Path(".")
    here = Path(__file__).resolve().parent
    for c in (start, start / "ports" / "pygame", here, here / "ports" / "pygame"):
        if (c / "AGENTS.md").exists() and (c / "orca_game").is_dir():
            return c
    sys.exit("Could not find ports/pygame (a folder with AGENTS.md and orca_game/). Run from ports/pygame or the repo "
             "root, or pass the path.")


def read(path: Path):
    raw = path.read_bytes().decode("utf-8")
    return ("\r\n" if "\r\n" in raw else "\n"), raw.replace("\r\n", "\n")


def main() -> None:
    root = find_root()
    print(f"Using {root.resolve()}" + ("  (dry run)" if DRY else ""))
    writes, notes, deletes = {}, [], []

    agents = root / "AGENTS.md"
    nl, src = read(agents)
    changed = False
    if MARK in src:
        print("[skip] AGENTS.md: packages already present")
    else:
        a = src.find("## Remaining implementation work\n")
        b = src.find("\n## Open acceptance work and port status table")
        if a < 0 or b < 0:
            sys.exit("AGENTS.md: section anchors not found (the file was restructured). Nothing was written.")
        old = src[a:b + 1]
        if hashlib.sha256(old.encode("utf-8")).hexdigest() != OLD_SECTION_SHA256 and not FORCE:
            sys.exit("AGENTS.md: the 'Remaining implementation work' section was edited after this patch was generated.\n"
                     "Replacing it would lose those edits. Re-generate the patch, or re-run with --force. Nothing was written.")
        src = src[:a] + NEW_SECTION + src[b + 1:]
        changed = True
        print("[ok]   AGENTS.md: remaining work rewritten as packages PP-0..PP-7")
        for label, pattern, repl, flags in AGENTS_REGEX:
            new, n = re.subn(pattern, (lambda _m, r=repl: r) if r"\1" not in repl else repl, src, count=1, flags=flags)
            if n:
                src = new
                print(f"[ok]   AGENTS.md: {label}")
            else:
                notes.append(f"AGENTS.md: anchor for '{label}' not found (text changed); skipped")
    if changed:
        writes[agents] = src.replace("\n", nl)

    readme = root / "README.md"
    if readme.exists():
        nl, src = read(readme)
        changed = False
        for label, pattern, repl in README_REGEX:
            if repl in src:
                print(f"[skip] README.md: {label} already applied")
                continue
            new, n = re.subn(pattern, lambda _m, r=repl: r, src, count=1)
            if n:
                src, changed = new, True
                print(f"[ok]   README.md: {label}")
            else:
                notes.append(f"README.md: anchor for '{label}' not found; skipped")
        if changed:
            writes[readme] = src.replace("\n", nl)

    editor = root / "orca_game" / "editor" / "AGENTS.md"
    if editor.exists():
        nl, src = read(editor)
        changed = False
        for label, old, new in EDITOR_EXACT:
            if new in src:
                print(f"[skip] editor/AGENTS.md: {label} already applied")
            elif src.count(old) == 1:
                src, changed = src.replace(old, new), True
                print(f"[ok]   editor/AGENTS.md: {label}")
            else:
                notes.append(f"editor/AGENTS.md: '{label}' anchor not found (text changed); skipped")
        if changed:
            writes[editor] = src.replace("\n", nl)

    if CLEAN and (root / STRAY).is_file():
        deletes.append(root / STRAY)
        print(f"[ok]   delete stray script {STRAY}")

    for n in notes:
        print("[note]", n)
    if DRY:
        print(f"\nDry run OK: {len(writes)} file(s) to write, {len(deletes)} to delete.")
        return
    for path, text in writes.items():
        path.write_bytes(text.encode("utf-8"))
        print(f"Wrote {path.relative_to(root)}")
    for path in deletes:
        path.unlink()
        print(f"Deleted {path.relative_to(root)}")
    print("Done." if (writes or deletes) else "Nothing to do.")


if __name__ == "__main__":
    main()
