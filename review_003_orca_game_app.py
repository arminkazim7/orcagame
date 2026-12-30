#!/usr/bin/env python3
"""Record the code review of orca_game/app.py.

Run from the repository root (or pass --root):

    python review_003_orca_game_app.py              # write the findings
    python review_003_orca_game_app.py --dry-run    # show what would change
    python review_003_orca_game_app.py --no-ledger-link

It writes (or updates), using only the standard library:

  docs/project/review-findings/02-game-core.md   findings for this module, as a checklist for agents
  docs/project/review-findings/README.md          index of every reviewed module
  docs/project/SOURCE_REVIEW_LEDGER.md            one pointer line to the findings (skip with --no-ledger-link)

The ledger table itself is NOT edited: its rows follow the ledger's own resume rule.
The script is safe to re-run. This module's section is replaced between its marker comments,
and any finding an agent has already ticked ([x]) stays ticked.
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

REVIEWED_FILE = "orca_game/app.py"
REVIEWED_AT = "main, blob 430f336"
TESTS_READ = ["tests/test_app_controls.py", "tests/test_app_resume.py", "tests/test_dev_shortcuts.py", "main.py (entry point)"]
AREA_FILE = "02-game-core.md"
AREA_TITLE = "Section 2: Game core"
LEDGER_REL = "docs/project/SOURCE_REVIEW_LEDGER.md"
FINDINGS_DIR_REL = "docs/project/review-findings"

STRENGTHS = [
    "Development stage shortcuts are opt-in through `ORCAGAME_ENABLE_DEV_SHORTCUTS`, disabled in the browser and in custom runs, and covered by four tests.",
    "A key press that starts a game from a menu cannot leak into that game (`_routes_gameplay_keydown`), with a regression test.",
    "Portable-save import builds and validates the whole restored game before either store is written, and custom runs are kept away from the campaign stores by small, testable helpers.",
    "Custom-level resume is bound to a SHA-256 of the file bytes, so editing the level invalidates old run state.",
    "Focus loss releases every held key, display scaling maps events to the logical canvas, and the loop yields with `await asyncio.sleep(0)` so it works in the browser.",
    "Missing mixer, speech and file-picker support degrade to a visible notice instead of a crash.",
]
STRENGTHS_NOTE = "`tests/test_import_transaction.py` and `tests/test_custom_level_presentation.py` were not read; the import and custom-level findings below may be partly covered there."

FINDINGS = [
    {
        "id": "APP-001", "severity": "Medium", "confidence": "confirmed",
        "title": "`main()` is a 420-line closure with `nonlocal` state, and its orchestration is untested",
        "evidence": "The loop, the import and export closures, custom-level switching, autosave, audio wiring and narration all live in one function that rebinds `game`, `resume_snapshot`, `custom_mode` and `custom_resume_store`. The three app test files cover only extracted helpers (`LEVEL_KEYS`, `_routes_gameplay_keydown`, `_restore_campaign_resume`, `_apply_presentation_profile`, `_build_campaign_game`, the dev-shortcut helpers).",
        "impact": "The riskiest flows (entering and leaving a custom run, applying an import over an active game, autosave timing, shortcut routing order) can regress without any test failing, and each new feature adds more `nonlocal` state.",
        "fix": "Extract an `AppController` (or a state object) with `handle_event`, `update` and `draw`, injectable stores, audio, clock and file pickers, and keep `main()` as a thin bootstrap. Then add tests with the dummy SDL drivers and fake stores.",
        "done": "Tests start and leave a custom run, apply a valid and a failing import (stores untouched on failure), assert the autosave interval, and drive the shade and character shortcuts through the controller.",
        "verify": "grep -c \"nonlocal\" orca_game/app.py; awk '/^async def main/,/^if __name__/' orca_game/app.py | wc -l",
        "related": ["orca_game/presentation.py", "tests/test_import_transaction.py"],
    },
    {
        "id": "APP-002", "severity": "Medium", "confidence": "confirmed",
        "title": "Campaign progress is checked for saving after every pygame event",
        "evidence": "`_save_campaign_progress(save_store, presentation, custom_mode)` runs at the end of the body of `for event in pygame.event.get()` and then again every frame while playing. It calls `presentation.export_progress()` and `save_if_changed`, which build and compare the progress document each time.",
        "impact": "Mouse-motion and touch events can arrive hundreds of times per second, so the app rebuilds and compares the progress document that often, wasting CPU on the main thread (and in the browser build).",
        "fix": "Check once per frame, or only when the presentation reports a change (a dirty flag set by profile, options, badges and level completion), and keep the existing change comparison as the final guard.",
        "done": "A test counts `export_progress` calls for 500 mouse-motion events and expects at most one per frame.",
        "verify": "grep -n \"_save_campaign_progress\" orca_game/app.py",
        "related": ["orca_game/save_data.py", "orca_game/presentation.py"],
    },
    {
        "id": "APP-003", "severity": "Medium", "confidence": "needs-verification",
        "title": "Ctrl+I replaces progress and the active run without confirmation",
        "evidence": "Ctrl+I is handled in every mode. `apply_import` commits both stores, stops the current game and replaces it with the imported run. The stores are written by `commit_import_stores`; the app asks no question and makes no backup.",
        "impact": "An accidental Ctrl+I followed by a file choice overwrites the profile, badges, options and the run in progress. The previous resume slot is overwritten by the import.",
        "fix": "Ask for confirmation when a run is active or progress exists, and keep a one-step backup of both stores before the commit (unless the stores already do).",
        "done": "A test shows that an import over existing progress needs a confirmation step and that a backup exists after a commit.",
        "verify": "grep -n \"backup\\|\\.bak\" orca_game/save_data.py orca_game/resume_data.py orca_game/import_transaction.py",
        "related": ["orca_game/import_transaction.py", "orca_game/save_data.py", "orca_game/resume_data.py"],
    },
    {
        "id": "APP-004", "severity": "Medium", "confidence": "confirmed",
        "title": "Two separate shade-key paths, both bypassing control remapping",
        "evidence": "A pre-handler reacts to raw keycodes `K_r`, `K_t`, `K_KP1` and `K_KP2` before the presentation sees the event. The routed branch later calls `game.handle_shade_key(key_name)` with key names. Both exist for the same actions.",
        "impact": "The record and play keys cannot be remapped, `R` and `T` are swallowed for Player 1 whenever a shade exists even if the player has bound them to something else, and the keys differ if the two paths accept different sets. Documentation can only describe one of them.",
        "fix": "Add shade record and play to the controls table (so they are remappable and conflict-checked) and route them only through `Game.handle_shade_key`. Delete the raw keycode block.",
        "done": "Changing the shade keys in the controls screen changes what the game listens for, and no raw `K_r`, `K_t` or keypad shade code remains in `app.py`.",
        "verify": "grep -n \"def handle_shade_key\" -A 25 orca_game/game.py; grep -n \"K_KP1\\|K_KP2\\|toggle_shade_recording\" orca_game/app.py",
        "related": ["orca_game/game.py", "orca_game/controls.py"],
    },
    {
        "id": "APP-005", "severity": "Low", "confidence": "confirmed",
        "title": "Hard-coded character hotkeys 1 to 4 during solo play",
        "evidence": "With no partner, `K_1` to `K_4` call `game.select_character((\"orca\", \"raccoon\", \"octopus\", \"fox\")[event.key - pygame.K_1])` and `continue` before bindings are consulted.",
        "impact": "Players who bind a digit key cannot use it in solo play, a stray key switches the character mid-run, the tuple duplicates the character catalogue and ignores the unfinished-Fox question (see CFG-005 in the Lead Architect findings, if present).",
        "fix": "Derive the list from the character catalogue, skip the shortcut when the key is bound, or move character switching to a menu.",
        "done": "A test shows that a bound digit key reaches the game and that adding a character to the catalogue extends the shortcut automatically.",
        "verify": "grep -n \"select_character\" orca_game/app.py orca_game/game.py",
        "related": ["orca_game/controls.py", "orca_game/models.py"],
    },
    {
        "id": "APP-006", "severity": "Low", "confidence": "confirmed",
        "title": "`--level` argument parsing is duplicated in `main.py` and `app.py`",
        "evidence": "Both `main.py` and the `__main__` block of `app.py` search `sys.argv` for `--level`, with the same usage message. The block in `app.py` runs only for `python -m orca_game.app`.",
        "impact": "A change to the command line (for example a second option) must be made in two places, and nothing tests either parser.",
        "fix": "Put one `parse_arguments(argv)` helper in `app.py`, call it from both entry points, and test the missing-path case.",
        "done": "A test checks that `--level` with no path raises `SystemExit` with the usage text, and both entry points use the same helper.",
        "verify": "grep -n \"\\-\\-level\" main.py orca_game/app.py",
        "related": ["main.py"],
    },
    {
        "id": "APP-007", "severity": "Medium", "confidence": "needs-verification",
        "title": "Startup exception handling may miss `LevelFileError`",
        "evidence": "`main()` catches `(OSError, ValueError, TypeError, KeyError)` around `create_custom_level_game`, which raises `LevelFileError`. Whether `LevelFileError` derives from one of these is not visible in this file.",
        "impact": "If it does not, an invalid level passed with `--level` ends in a raw traceback instead of \"Could not start custom level\", and the same applies to the in-app launch path.",
        "fix": "Catch `LevelFileError` explicitly (or make it derive from `ValueError`), and test the error path for the command line and the menu.",
        "done": "A test passes a malformed level file and expects a clean `SystemExit` message and a notice in the menu path.",
        "verify": "grep -n \"class LevelFileError\" orca_game/custom_level.py",
        "related": ["orca_game/custom_level.py"],
    },
    {
        "id": "APP-008", "severity": "Low", "confidence": "confirmed",
        "title": "The level file is read twice, so the resume ID can describe different bytes",
        "evidence": "`create_custom_level_game` calls `load_level(path)` and then `hashlib.sha256(Path(path).read_bytes())`.",
        "impact": "If the file changes between the two reads (an editor saving), the game runs the old content under the new content's resume ID, which defeats the stale-state protection.",
        "fix": "Read the bytes once, hash those bytes and parse the document from the same bytes.",
        "done": "`load_level` accepts bytes (or the hash is returned with the document), and a test shows the ID matches the parsed content.",
        "verify": "grep -n \"read_bytes\\|def load_level\" orca_game/app.py orca_game/custom_level.py",
        "related": ["orca_game/custom_level.py", "orca_game/resume_data.py"],
    },
    {
        "id": "APP-009", "severity": "Low", "confidence": "confirmed",
        "title": "Desktop export writes the chosen file directly",
        "evidence": "`export_save` calls `path.write_text(serialized, encoding=\"utf-8\", newline=\"\\n\")` on the user-chosen path. The picker dialog also blocks the loop while it is open.",
        "impact": "An interrupted write (crash, full disk) leaves a truncated save at the path the player chose, possibly replacing a good older export.",
        "fix": "Write to a temporary file in the same folder and `os.replace` it into place.",
        "done": "A test simulates a failure during the write and confirms the original file is unchanged.",
        "verify": "grep -n \"write_text\" orca_game/app.py orca_game/save_transfer.py",
        "related": ["orca_game/save_transfer.py"],
    },
    {
        "id": "APP-010", "severity": "Low", "confidence": "confirmed",
        "title": "Timing and message literals are scattered through the loop",
        "evidence": "The 1.0 s autosave interval appears in two branches, the frame clamp `1.0 / 15.0` duplicates the clamp in `Game.update`, and notice strings are inline.",
        "impact": "Tuning or translating requires edits in several places, and the two clamps can drift apart.",
        "fix": "Name the constants in `config.py` (`AUTOSAVE_INTERVAL`, `MAX_FRAME_DELTA`) and share one clamp helper.",
        "done": "No literal timing numbers remain in the loop, and the clamp is defined once.",
        "verify": "grep -n \"1.0 / 15\\|>= 1.0\" orca_game/app.py orca_game/game.py",
        "related": ["orca_game/config.py", "orca_game/game.py"],
    },
    {
        "id": "APP-011", "severity": "Low", "confidence": "confirmed",
        "title": "Control bindings are reapplied to both inputs for every event, twice",
        "evidence": "`game.input.configure_bindings(...)` and `game.partner_input.configure_bindings(...)` run at the start of each event iteration and again right after `presentation.handle_event`.",
        "impact": "Pure repeated work for every event, and it hides the real signal of when bindings change.",
        "fix": "Apply bindings once per frame or when the presentation reports that bindings changed.",
        "done": "A test shows that `configure_bindings` is called when bindings change and not per event.",
        "verify": "grep -n \"configure_bindings\" orca_game/app.py",
        "related": ["orca_game/controls.py"],
    },
    {
        "id": "APP-012", "severity": "Low", "confidence": "confirmed",
        "title": "Narration text is rebuilt every frame while the screen reader is on",
        "evidence": "`presentation.narration_text(game)` is called each frame and compared with the last string.",
        "impact": "Wasted work every frame for a value that rarely changes, plus allocations on the browser build.",
        "fix": "Compare a cheap state signature (mode, selection, message id) first and build the text only when it changes.",
        "done": "A test shows that `narration_text` is not called again while the signature is unchanged.",
        "verify": "grep -n \"narration_text\" orca_game/app.py orca_game/presentation.py",
        "related": ["orca_game/narration.py"],
    },
    {
        "id": "APP-013", "severity": "Info", "confidence": "confirmed",
        "title": "Thin coverage in the app tests that were read",
        "evidence": "`test_function_keys_select_first_seven_playable_levels` checks only F1 to F7 although `LEVEL_KEYS` maps up to 21 (with `hasattr` guards for F16 to F21). The Echo shortcut is tested only for `K_b`, and the pre-handler shortcuts (shade, character, Ctrl+E, Ctrl+I) are not tested.",
        "impact": "A wrong entry in `LEVEL_KEYS` or `ECHO_KEYS` for any other stage would pass.",
        "fix": "Parametrize the tests over every entry of both tables and over the guarded F-keys.",
        "done": "Each key in `LEVEL_KEYS` and `ECHO_KEYS` has an assertion.",
        "verify": "grep -n \"LEVEL_KEYS\\|ECHO_KEYS\" tests/*.py",
        "related": ["tests/test_app_controls.py", "tests/test_dev_shortcuts.py"],
    },
    {
        "id": "APP-014", "severity": "Low", "confidence": "needs-verification",
        "title": "A key bound for both players only reaches Player 2",
        "evidence": "In the routed branch the partner input is tested first (`game.partner_input.accepts_key`), and Player 1 only gets the key if the partner does not accept it.",
        "impact": "If the controls table allows the same key for both players, Player 1 silently loses that action in co-op.",
        "fix": "Confirm that the controls reject duplicate keys across players, or deliver the key to both inputs.",
        "done": "A test binds a key for both players and the expected behaviour (rejection, or both receive it) holds.",
        "verify": "grep -n \"duplicate\\|conflict\" orca_game/controls.py",
        "related": ["orca_game/controls.py"],
    },
    {
        "id": "APP-015", "severity": "Low", "confidence": "confirmed",
        "title": "`apply_import` builds a full game before checking custom mode, and swallows all exceptions",
        "evidence": "`_build_campaign_game` runs before `_commit_campaign_import_stores` reports that imports are unavailable during a custom run. Both `apply_import` and `export_save` catch `Exception` and show only the message.",
        "impact": "Wasted work in the custom-run case, and programming errors (for example `AttributeError`) become a one-line notice with no traceback in any log.",
        "fix": "Test `custom_mode` first, catch the specific expected errors for the notice and log unexpected ones with `logging.exception`.",
        "done": "A custom run rejects an import before building anything, and an unexpected exception is logged.",
        "verify": "grep -n \"except Exception\" orca_game/app.py",
        "related": [],
    },
    {
        "id": "APP-016", "severity": "Low", "confidence": "needs-verification",
        "title": "The campaign stage shortcut ignores the return value of `request_campaign_level`",
        "evidence": "For `(\"echo\", n)` the code assigns `game = presentation.begin(bonus=stage)`, but for `(\"campaign\", n)` it calls `presentation.request_campaign_level(stage)` and discards the result, then continues.",
        "impact": "If the call returns a new `Game` (as `begin` does), the campaign shortcut starts nothing; if it only queues a briefing, that behaviour is undocumented in this file.",
        "fix": "Check `request_campaign_level`; assign or document the result, and test that F-key shortcuts start the requested level.",
        "done": "A test presses a stage shortcut and observes the requested level (or its briefing).",
        "verify": "grep -n \"def request_campaign_level\" -A 20 orca_game/presentation.py",
        "related": ["orca_game/presentation.py"],
    },
    {
        "id": "APP-017", "severity": "Info", "confidence": "confirmed",
        "title": "Switching to a custom level discards the campaign game without a final save",
        "evidence": "On a pending custom level, `game.stop()` runs and `game` is replaced. The campaign resume snapshot is saved only by the one-second autosave and at exit.",
        "impact": "Up to one second of campaign progress can be lost when moving from a campaign run to a custom level.",
        "fix": "Call `_save_campaign_resume(resume_store, game, custom_mode)` before replacing the game.",
        "done": "A test shows the resume slot matches the game at the moment of the switch.",
        "verify": "grep -n \"pending_custom_level_path\" orca_game/app.py",
        "related": ["orca_game/resume_data.py"],
    },
]

BEGIN = f"<!-- review:{REVIEWED_FILE}:begin -->"
END = f"<!-- review:{REVIEWED_FILE}:end -->"
INDEX_BEGIN, INDEX_END = "<!-- index:begin -->", "<!-- index:end -->"
LEDGER_MARK = "<!-- review-findings-link -->"
SEVERITY_ORDER = ["High", "Medium", "Low", "Info"]


def ticked_ids(section_text):
    """IDs that an agent already ticked in a previous version of this section."""
    return set(re.findall(r"^- \[x\] \*\*([A-Z]+-\d+)\*\*", section_text, flags=re.M))


def render_section(done_ids, today):
    out = [BEGIN, f"## `{REVIEWED_FILE}`", "",
           f"Reviewed {today} against `{REVIEWED_AT}`. Tests read: "
           + (", ".join(f"`{t}`" for t in TESTS_READ) if TESTS_READ else "none") + f". Findings: {len(FINDINGS)}.", "",
           "**Strengths**"]
    out += [f"- {s}" for s in STRENGTHS]
    if STRENGTHS_NOTE:
        out += ["", STRENGTHS_NOTE]
    out += ["", "**Findings** (tick the box in the same pull request that fixes it)", ""]
    for f in FINDINGS:
        box = "x" if f["id"] in done_ids else " "
        conf = "Confirmed in the code read" if f["confidence"] == "confirmed" else "Needs verification"
        out += [f"- [{box}] **{f['id']}** · {f['severity']} · {conf}: {f['title']}",
                f"  - Evidence: {f['evidence']}",
                f"  - Impact: {f['impact']}",
                f"  - Fix: {f['fix']}",
                f"  - Done when: {f['done']}",
                f"  - Verify: `{f['verify']}`"]
        if f["related"]:
            out.append("  - Related: " + ", ".join(f"`{r}`" for r in f["related"]))
        out.append("")
    out.append(END)
    return "\n".join(out) + "\n"


def area_header():
    return (f"# Review findings: {AREA_TITLE}\n\n"
            "Findings from the file-by-file source review. The review plan and module status live in "
            "[`SOURCE_REVIEW_LEDGER.md`](../SOURCE_REVIEW_LEDGER.md); module requirements go to "
            "[`MODULE_REQUIREMENTS.md`](../MODULE_REQUIREMENTS.md). The index is in [`README.md`](README.md).\n\n"
            "## How agents use this file\n\n"
            "1. Pick an open finding (`- [ ]`). Check open pull requests first so nobody duplicates it.\n"
            "2. Findings marked *Needs verification* start with the **Verify** command. If the problem is not real, "
            "tick the box and explain why in the pull request instead of changing code.\n"
            "3. Fix it following `AGENTS.md` and the test rules there, make the **Done when** condition true, and tick the box in the same pull request.\n"
            "4. Only change the checkboxes between the `<!-- review:... -->` markers. The review scripts replace those sections "
            "and keep ticked boxes, but they discard any other edit. Put notes in the pull request or below the end marker.\n"
            "5. Finding IDs are stable. Do not renumber them.\n\n")


def update_index(index_text, section_text, today):
    open_by_sev = {s: 0 for s in SEVERITY_ORDER}
    total = 0
    for m in re.finditer(r"^- \[( |x)\] \*\*[A-Z]+-\d+\*\* · (\w+) ·", section_text, flags=re.M):
        total += 1
        if m.group(1) == " ":
            open_by_sev[m.group(2)] = open_by_sev.get(m.group(2), 0) + 1
    open_text = " ".join(f"{s[0]}{n}" for s, n in open_by_sev.items() if n) or "none"
    row = f"| `{REVIEWED_FILE}` | [{AREA_FILE}]({AREA_FILE}) | {today} | {total} | {open_text} |"
    header = ("# Review findings index\n\nOne row per reviewed module. Findings live in the area file; "
              "\"Open\" counts unticked findings (H high, M medium, L low, I info). "
              "The review order and module status are in [`../SOURCE_REVIEW_LEDGER.md`](../SOURCE_REVIEW_LEDGER.md).\n\n"
              "| Module | Findings file | Reviewed | Findings | Open |\n|---|---|---|---|---|\n")
    rows = {}
    if INDEX_BEGIN in index_text and INDEX_END in index_text:
        body = index_text.split(INDEX_BEGIN, 1)[1].split(INDEX_END, 1)[0]
        for line in body.strip().splitlines():
            m = re.match(r"\| `([^`]+)`", line)
            if m:
                rows[m.group(1)] = line
    rows[REVIEWED_FILE] = row
    body = "\n".join(rows[k] for k in sorted(rows))
    if INDEX_BEGIN in index_text and INDEX_END in index_text:
        pre = index_text.split(INDEX_BEGIN, 1)[0]
        post = index_text.split(INDEX_END, 1)[1]
        return f"{pre}{INDEX_BEGIN}\n{body}\n{INDEX_END}{post}"
    return f"{header}{INDEX_BEGIN}\n{body}\n{INDEX_END}\n"


def add_ledger_link(ledger_text):
    """Insert one pointer line after the ledger's 'Resume rule' paragraph (idempotent)."""
    if LEDGER_MARK in ledger_text:
        return ledger_text, False
    line = (f"{LEDGER_MARK}\nOpen findings for fixing agents are in "
            "[review-findings/README.md](review-findings/README.md).\n")
    lines = ledger_text.split("\n")
    for i, text in enumerate(lines):
        if text.startswith("Resume rule:"):
            lines[i + 1:i + 1] = ["", *line.rstrip("\n").split("\n")]
            return "\n".join(lines), True
    return ledger_text.rstrip("\n") + "\n\n" + line, True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="repository root (default: current directory)")
    ap.add_argument("--dry-run", action="store_true", help="show the planned changes without writing")
    ap.add_argument("--no-ledger-link", action="store_true", help="do not add the pointer line to the ledger")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    if not (root / "orca_game").is_dir() or not (root / "docs" / "project").is_dir():
        sys.exit(f"error: {root} does not look like the repository root (expected orca_game/ and docs/project/)")
    today = datetime.date.today().isoformat()

    findings_dir = root / FINDINGS_DIR_REL
    area_path = findings_dir / AREA_FILE
    index_path = findings_dir / "README.md"
    ledger_path = root / LEDGER_REL
    area_text = area_path.read_text(encoding="utf-8") if area_path.exists() else area_header()
    index_text = index_path.read_text(encoding="utf-8") if index_path.exists() else ""

    done = set()
    if BEGIN in area_text and END in area_text:
        old = area_text.split(BEGIN, 1)[1].split(END, 1)[0]
        done = ticked_ids(old)
        before, after = area_text.split(BEGIN, 1)[0], area_text.split(END, 1)[1]
        section = render_section(done, today)
        new_area = before + section.rstrip("\n") + after
        action = "updated"
    else:
        section = render_section(done, today)
        new_area = area_text.rstrip("\n") + "\n\n" + section
        action = "added"
    new_index = update_index(index_text, section, today)

    new_ledger, ledger_changed = None, False
    if not args.no_ledger_link and ledger_path.exists():
        new_ledger, ledger_changed = add_ledger_link(ledger_path.read_text(encoding="utf-8"))

    print(f"{action} section for {REVIEWED_FILE} in {area_path.relative_to(root)} "
          f"({len(FINDINGS)} findings, {len(done)} already ticked)")
    print(f"index row updated in {index_path.relative_to(root)}")
    print(f"ledger pointer line: {'added' if ledger_changed else 'not needed'}")
    if args.dry_run:
        print("dry run: nothing written")
        return
    findings_dir.mkdir(parents=True, exist_ok=True)
    area_path.write_text(new_area, encoding="utf-8")
    index_path.write_text(new_index, encoding="utf-8")
    if ledger_changed:
        ledger_path.write_text(new_ledger, encoding="utf-8")
    print("done")


if __name__ == "__main__":
    main()
