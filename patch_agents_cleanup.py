#!/usr/bin/env python3
"""Clean up ports/pygame/AGENTS.md (reviewed against main at 5bb2da25, 2026-12-19). Documentation only.

Usage:
  python patch_agents_cleanup.py [path/to/ports/pygame] [--dry-run] [--force]

What it fixes
  * The package table was corrupted: PP-12..PP-15 sat on ONE line joined by literal "\\n" characters. Rows are repaired,
    PP-16 (Pygbag packaging job in CI) is added, and rows of packages with failing tests say so.
  * Test status was repeated in six places (and called "green"); a fresh run on 5bb2da25 has 14 failing of 1,705 tests.
    It is now stated once, in "Verification record"; every other place links there. PP-0 lists the real failures.
  * PP-12's 28-line pre-implementation specification (the work merged in PR #459) is moved verbatim into
    PP12_DARKNESS_LIGHTING_SPEC.md and replaced by a short status entry.
  * PP-13 was stranded after "Other documents"; PP-13..PP-16 now have short entries next to PP-12 and link to their side
    documents. "Other documents" is last again and lists every side document.
  * The acceptance checklist ("User trying out") had lost its parent heading and sat inside the implementation section;
    it now has "## Open acceptance work".
  * Stale phrases ("on this branch", "CI is pending", "not yet been executed in this environment") are corrected.
  * README.md repeated the same stale report paragraph; it now points to the Verification record.

Safety: each region that is replaced wholesale is fingerprinted (SHA-256). If an agent edited it since this script was
generated, that step is skipped with a note (or applied with --force). Small phrase fixes are skipped when their text
has moved. Nothing is written when --dry-run is given. No .bak files. Safe to run twice (an HTML marker is added).
"""
import hashlib
import re
import sys
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY, FORCE = "--dry-run" in sys.argv[1:], "--force" in sys.argv[1:]
MARK = "<!-- agents-cleanup-2026-12-19 -->"
SHA = {"pp0": "0ceced36bac0efe47f51fd2fe71fe95caff88f79317bbbd96c08e4ad1e9c39f9", "pp12": "729e4e5eb13fbe3ae47f2096bf335fa09aa95c34bf6b00e691a599fcd3bce3c1", "verif": "44717f6fa09d2f2d9e9f13656f3dd7f7983af48f40f2ccc314b838a9f7547f66", "tail": "b557629a972ffa862a163712374121711505bd2b732d662ea20b146dace9ea96"}

PP0 = """### PP-0 — Green-suite gate — open
Fresh run on `5bb2da25` (2026-12-19): **14 failing of 1,705 tests** (see *Verification record*). All come from packages that were merged without their tests being executed:
- **PP-11 fallout (11).** Level 16's authored pressure profile has fields but **no domes**, and PP-11's "1–12 domes" lower bound rejects it: importing Level 16 raises `LevelFileError: pressure_profile.domes must contain 1 to 12 entries`. This breaks the four `[16]` import/inventory/playable/parity tests, the breath/pressure import test, `test_custom_pressure_profile_executes_gated_fields_and_emitter_relay`, two editor smoke tests and the keyboard-only walkthrough (an editor-created pressure profile also starts without domes). Two `test_environment.py` tests also fail against the new strict rules (`Breath system requires between 1 and 32 pockets`; pressure recovery default 16.0 where the test expects 8). Decide per test whether the code or the expectation is wrong; the JavaScript source's validation rules are the reference.
- **PP-13 (1).** `test_world_tint_boundaries_and_hard_filter_match_three_level_world_bands` gets `(-35.0, 0.9, 1.0)` where it expects `(-35.0, 1.0, 1.0)`.
- **PP-14 (1).** `test_journal_discovery_count_and_realm_progress_stay_consistent` does not find "22 of 22 discoveries" in the Journal summary.
- **PP-10 (1).** `test_javascript_best_time_import_uses_fastest_finite_mode_time` returns `None` where it expects `90.0`.

**Acceptance.** The full suite has 0 failures on CI and in a freshly uploaded report; this package's status line and the *Verification record* are regenerated from that report; no `xfail` without a package ID in its reason. Do not mark a package "implemented" until its own tests have run green.
"""

PP12_SHORT = """### PP-12 — Deep Sea Trench darkness and lantern lighting — implemented (PR #459)
Visual-only darkness with player lanterns, authored glowfish/crystal/sponge lights and spore light for levels 7–9, drawn after the world and before the HUD (`renderer.py`, `environment.py`). The full specification derived from the JavaScript source (light list order and caps, visibility polygon, drawing steps, test plan) is kept in [PP12_DARKNESS_LIGHTING_SPEC.md](PP12_DARKNESS_LIGHTING_SPEC.md). Open: automated execution of its tests on the current head is not recorded, and desktop/browser visual acceptance is pending.

### PP-13 — Enemy and guardian rendering parity regression guards — implemented, one test failing
`tests/test_rendering_parity.py` guards enemy attack/hurt/defeat state rows, the seven world tint bands with the hard-mode filter, guardian phase timing and Echo/Convergence sprite identities. Details and run commands: [PP13_RENDERING_PARITY.md](PP13_RENDERING_PARITY.md). The failing test is listed in PP-0.

### PP-14 — Badge Collection and Journal presentation regression guards — implemented (PR #461), one test failing
Details: [PP14_PRESENTATION_PARITY.md](PP14_PRESENTATION_PARITY.md). The failing test is listed in PP-0.

### PP-15 — Runtime acceptance evidence and repeatable runbook — documented
[PP15_RUNTIME_ACCEPTANCE.md](PP15_RUNTIME_ACCEPTANCE.md) records the desktop, browser and accessibility gates and how to run them; none has been performed yet.

### PP-16 — Pygbag packaging smoke build in CI — implemented (PR #463)
The `pygbag-build` job in `.github/workflows/pygame-port.yml` runs `python -m pygbag --build .` and uploads the artifact. It proves that the game packages, not that it runs in a browser; browser runtime acceptance stays open (PP-15).

## Open acceptance work
The implementation packages are above. The checks below need a person at a desktop or in a browser; PP-15 is the runbook.

"""

VERIF = """## Verification record
This is the only section of this file that states test results; other sections link here.
- **Fresh run, 2026-12-19, head `5bb2da25`** (Python 3.12, pygame-ce 2.5.8, `SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy`, `python -m pytest`): **1,705 tests: 1,683 passed, 14 failed, 0 errors, 8 skipped.** The failures are listed and grouped in PP-0.
- **The uploaded report is stale.** `test-reports/REPORT.md` (2026-12-18 11:35:56 UTC, commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05`, 1,653 tests, 0 failed, 8 skipped) predates PP-10 to PP-16. Upload a fresh report once PP-0 is fixed.
- CI: `pygame-port.yml` runs pytest and a separate `pygbag-build` packaging job. No Actions result is recorded here; check the current run before reporting either as passed. Packaging is not browser runtime acceptance.
- No desktop playthrough, browser run or visual/accessibility source-parity acceptance is recorded (see *Open acceptance work* and `PP15_RUNTIME_ACCEPTANCE.md`).
"""

OTHER = """## Other documents
- `README.md` — setup, run commands and shortcuts.
- `orca_game/editor/AGENTS.md` — the level editor (requirements, packages EP-n, user guide); `orca_game/bonus/AGENTS.md` — the Echo/Convergence package.
- Package side documents: [PP7_BEHAVIOURAL_PARITY_AUDIT.md](PP7_BEHAVIOURAL_PARITY_AUDIT.md), [PP12_DARKNESS_LIGHTING_SPEC.md](PP12_DARKNESS_LIGHTING_SPEC.md), [PP13_RENDERING_PARITY.md](PP13_RENDERING_PARITY.md), [PP14_PRESENTATION_PARITY.md](PP14_PRESENTATION_PARITY.md), [PP15_RUNTIME_ACCEPTANCE.md](PP15_RUNTIME_ACCEPTANCE.md).
- The former `PORTING_GUIDE.md`, `MIGRATION_STATUS.md`, `JAVASCRIPT_LIVE_SAVE_IMPORT.md` and `ENCOUNTER_VISUAL_ACCEPTANCE.md` were merged into this file. If any document contradicts this file or the code, fix the document.
"""

SPEC_HEAD = """# PP-12 — Deep Sea Trench darkness and lantern lighting: specification

Moved verbatim from `AGENTS.md` on 2026-12-19. The work was implemented in PR #459 (see `renderer.py` and `environment.py`);
the text below was the work order, so "Port changes" is written in the future tense. Status and open acceptance are tracked
in `AGENTS.md` (package PP-12).

"""

ROW_NEW = {
    "PP-0": "| PP-0 | Green-suite gate | S | **open**: 14 failing on `5bb2da25` (PP-11 fallout 11; PP-10, PP-13 and PP-14 one each); the uploaded report is stale |",
    "PP-16": "| PP-16 | Pygbag packaging smoke build in CI | S | implemented in PR #463: `pygbag-build` job (packaging only); browser runtime acceptance remains open |",
}
ROW_APPEND = {
    "PP-10": "; one test failing (PP-0)",
    "PP-11": "; **failing on head** (PP-0)",
    "PP-13": "; one test failing (PP-0)",
    "PP-14": "; one test failing (PP-0)",
}
PHRASES = [
    ("header: review line", "Reviewed 2026-12-18 against `main`:",
     "Reviewed 2026-12-18 against `main` (structure cleaned and test status re-verified on 2026-12-19 at `5bb2da25`):"),
    ("remaining-work intro",
     "Reviewed 2026-12-18: PP-7 fixes are merged in PR #247 and the Player 2 interaction follow-up is merged in PR #249. The latest uploaded full-suite report is green; no separate GitHub Actions result is recorded. The report baseline and verification limits are in *Verification record*.",
     "Reviewed 2026-12-19. Test status is stated once, in *Verification record*: the suite is currently **red** (PP-0)."),
    ("known gap 3", " The latest uploaded full-suite report, generated against PR #249's merge commit, records 1,645 passed, zero failures/errors and 8 skipped out of 1,653 tests.", ""),
    ("known gap 5", "The latest uploaded full-suite report passes (1,645/1,653; 8 skipped); no separate GitHub Actions run is recorded. ", "Test status: see *Verification record*. "),
    ("PP-3a wording", "Implemented on this branch for campaign Levels 1 and 3", "Implemented for campaign Levels 1 and 3"),
    ("PP-3d wording", "Implemented on this branch: the existing walker runtime", "Implemented (PR #242): the existing walker runtime"),
    ("PP-3d CI", "All eight stages have parametrized regression coverage; CI is pending.", "All eight stages have parametrized regression coverage."),
    ("PP-9 execution note", "The tests and renderer change were authored but have not yet been executed in this environment.", "No failures in the 2026-12-19 run (see *Verification record*)."),
    ("PP-10 heading", "### PP-10 — Per-level best-time records — implemented\n", "### PP-10 — Per-level best-time records — implemented, one test failing (PP-0)\n"),
    ("PP-11 heading", "### PP-11 — Breath/pressure validation-bound parity — implemented\n", "### PP-11 — Breath/pressure validation-bound parity — implemented, failing on head (PP-0)\n"),
    ("PP-11 execution note", "Automated execution and all-21-level runtime loading remain unverified in this environment.",
     "**Status on head: failing.** Level 16's authored pressure profile has no domes, so the 1–12 dome bound rejects the level, and two environment tests fail against the new strict rules (see PP-0)."),
]
ALL_PHRASES = [
    ("PP-1/PP-2 table rows", "implemented (included in the latest 1,653-test report)", "implemented"),
]
PHRASES += [
    ("migration checklist: report bullet",
     "- [x] Uploaded full-suite pytest report for merge commit `040ee8222b5dcf4832ff6233e9d52aafb4186e05`: 1,645 passed, zero failures/errors and 8 skipped (1,653 total; report generated 2026-12-18 11:35:56 UTC).",
     "- [ ] Green full-suite run on the current head: **not met** — 14 failing on `5bb2da25` (see *Verification record* and PP-0). The uploaded 2026-12-18 report (`040ee822`, 1,653 tests, 0 failed) is stale."),
    ("live-import checklist wording", "are persisted in `echo_walkers` on this branch.", "are persisted in `echo_walkers` (PR #242)."),
]
REGEX = [
    ("header: package/test status paragraph", r"PP-9 through PP-12 implementation work is complete.*?remain separate gates\.",
     "Package status lives in *Remaining implementation work*; test status lives only in *Verification record*; the runtime acceptance runbook is [PP15_RUNTIME_ACCEPTANCE.md](PP15_RUNTIME_ACCEPTANCE.md). Automated tests, desktop play, Pygbag/browser and accessibility acceptance remain separate gates."),
]
README_REGEX = [
    ("README: stale report paragraph", r"The latest uploaded full-suite report was generated on \*\*2026-12-18 11:35:56 UTC\*\*.*?No separate GitHub Actions run or desktop/browser acceptance result is recorded here\.",
     "Test status is recorded once, in the *Verification record* of [AGENTS.md](AGENTS.md): a fresh run on 2026-12-19 (`5bb2da25`) has **14 failing of 1,705 tests**, and the uploaded 2026-12-18 report (1,653 tests, 0 failed) is stale. No desktop/browser acceptance result is recorded."),
    ("README: branch wording", r"is implemented on the current branch;", "is implemented on `main`;"),
]


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def find_root() -> Path:
    start = Path(ARGS[0]) if ARGS else Path(".")
    here = Path(__file__).resolve().parent
    for c in (start, start / "ports" / "pygame", here, here / "ports" / "pygame"):
        if (c / "AGENTS.md").exists() and (c / "orca_game").is_dir():
            return c
    sys.exit("Could not find ports/pygame (a folder with AGENTS.md and orca_game/). Run from ports/pygame or the repo root, or pass the path.")


def main() -> None:
    root = find_root()
    print(f"Using {root.resolve()}" + ("  (dry run)" if DRY else ""))
    path = root / "AGENTS.md"
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    s = raw.replace("\r\n", "\n")
    notes, new_files = [], {}
    if MARK in s:
        print("[skip] AGENTS.md: already cleaned up")
        return

    def region(start_a, end_b):
        a = s.find(start_a)
        b = s.find(end_b, a + 1) if a >= 0 else -1
        return (a, b) if a >= 0 and b >= 0 else (-1, -1)

    def guarded(key, a, b, label):
        if a < 0:
            notes.append(f"{label}: anchors not found (file restructured); skipped")
            return False
        if sha(s[a:b]) != SHA[key] and not FORCE:
            notes.append(f"{label}: region was edited after this script was generated; skipped (use --force to replace)")
            return False
        return True

    # 1. verification record
    a, b = region("## Verification record\n", "\n## Porting workflow")
    if guarded("verif", a, b, "Verification record"):
        s = s[:a] + VERIF + s[b:]
        print("[ok]   Verification record rewritten (single source of test status)")

    # 2. PP-0
    a, b = region("### PP-0 — Green-suite gate\n", "\n### PP-1 / PP-2")
    if guarded("pp0", a, b, "PP-0"):
        s = s[:a] + PP0 + s[b:]
        print("[ok]   PP-0 rewritten with the real failures")

    # 3. PP-12 spec -> side document, short entries PP-12..PP-16, acceptance heading
    a, b = region("### PP-12 — Deep Sea Trench darkness and lantern lighting", "\n### User trying out")
    if guarded("pp12", a, b, "PP-12"):
        old = s[a:b]
        body = old.split("\n", 1)[1].strip("\n")
        if not (root / "PP12_DARKNESS_LIGHTING_SPEC.md").exists():
            new_files[root / "PP12_DARKNESS_LIGHTING_SPEC.md"] = SPEC_HEAD + body + "\n"
        s = s[:a] + PP12_SHORT + s[b:].lstrip("\n")
        print("[ok]   PP-12 specification moved to PP12_DARKNESS_LIGHTING_SPEC.md; PP-12..PP-16 entries and 'Open acceptance work' heading added")

    # 4. stranded PP-13 tail + Other documents
    a = s.find("## Other documents\n")
    t = s.find("\n\n### PP-13 — Enemy and guardian rendering parity regression guards\n")
    if a >= 0 and t > a:
        if sha(s[t:]) == SHA["tail"] or FORCE:
            ph = (root / "PP13_RENDERING_PARITY.md")
            if ph.exists() and "tests/test_rendering_parity.py" in ph.read_text(encoding="utf-8"):
                s = s[:a] + OTHER
                print("[ok]   stranded PP-13 text removed (the run commands already live in PP13_RENDERING_PARITY.md); 'Other documents' rewritten")
            else:
                notes.append("PP-13 tail: PP13_RENDERING_PARITY.md lacks the run commands; tail kept")
        else:
            notes.append("PP-13 tail: edited after this script was generated; skipped (use --force)")
    else:
        notes.append("PP-13 tail / Other documents anchors not found; skipped")

    # 5. table repair
    lines = s.split("\n")
    out = []
    for line in lines:
        if line.startswith("| PP-") and "\\n| PP-" in line:
            out.extend(line.split("\\n"))
            print("[ok]   package table: split the line joined by literal \\n characters")
        else:
            out.append(line)
    s = "\n".join(out)
    for pid, row in ROW_NEW.items():
        pat = re.compile(rf"(?m)^\| {re.escape(pid)} \|.*$")
        if pat.search(s):
            s = pat.sub(lambda _m, r=row: r, s, count=1)
            print(f"[ok]   package table: {pid} row")
        elif pid == "PP-16":
            anchor = re.search(r"(?m)^\| PP-15 \|.*$", s)
            if anchor:
                s = s[:anchor.end()] + "\n" + row + s[anchor.end():]
                print("[ok]   package table: PP-16 row added")
            else:
                notes.append("package table: PP-15 row not found; PP-16 row not added")
    for pid, suffix in ROW_APPEND.items():
        pat = re.compile(rf"(?m)^(\| {re.escape(pid)} \|.*?)\s*\|$")
        m = pat.search(s)
        if m and suffix not in m.group(0):
            s = s[:m.start()] + m.group(1) + suffix + " |" + s[m.end():]
            print(f"[ok]   package table: {pid} status note")

    # 6. phrases
    for label, old, new in PHRASES:
        if old in s:
            s = s.replace(old, new, 1)
            print(f"[ok]   {label}")
        else:
            notes.append(f"{label}: text not found (already changed); skipped")
    for label, old, new in ALL_PHRASES:
        if old in s:
            s = s.replace(old, new)
            print(f"[ok]   {label}")
        else:
            notes.append(f"{label}: text not found (already changed); skipped")
    for label, pattern, repl in REGEX:
        m = re.search(pattern, s, re.S)
        if m and len(m.group(0)) < 3000:
            s = s[:m.start()] + repl + s[m.end():]
            print(f"[ok]   {label}")
        else:
            notes.append(f"{label}: not found; skipped")

    s = s.replace("## Remaining implementation work\n", "## Remaining implementation work\n" + MARK + "\n", 1)
    writes = {path: s.replace("\n", nl)}

    readme = root / "README.md"
    if readme.exists():
        rraw = readme.read_bytes().decode("utf-8")
        rnl = "\r\n" if "\r\n" in rraw else "\n"
        r = rraw.replace("\r\n", "\n")
        changed = False
        for label, pattern, repl in README_REGEX:
            m = re.search(pattern, r, re.S)
            if m and len(m.group(0)) < 3000:
                r, changed = r[:m.start()] + repl + r[m.end():], True
                print(f"[ok]   {label}")
            else:
                notes.append(f"{label}: not found; skipped")
        if changed:
            writes[readme] = r.replace("\n", rnl)

    for n in notes:
        print("[note]", n)
    if DRY:
        print(f"\nDry run OK: {len(writes)} file(s) to write, {len(new_files)} to create.")
        return
    for p, text in writes.items():
        p.write_bytes(text.encode("utf-8"))
        print(f"Wrote {p.relative_to(root)}")
    for p, text in new_files.items():
        p.write_text(text, encoding="utf-8", newline="\n")
        print(f"Created {p.relative_to(root)}")
    print("Done. Review with 'git diff', then commit.")


if __name__ == "__main__":
    main()
