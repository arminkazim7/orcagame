#!/usr/bin/env python3
"""Requirements: OG-DOC-003."""

"""Record the code review of orca_game/world_map.py.

Run from the repository root (or pass --root):

    python review_004_orca_game_world_map.py              # write the findings
    python review_004_orca_game_world_map.py --dry-run    # show what would change
    python review_004_orca_game_world_map.py --no-ledger-link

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

REVIEWED_FILE = "orca_game/world_map.py"
REVIEWED_AT = "main@6cdcbbf, blob 9915e75"
TESTS_READ = ["tests/test_world_map.py"]
AREA_FILE = "02-game-core.md"
AREA_TITLE = "Section 2: Game core"
LEDGER_REL = "docs/project/SOURCE_REVIEW_LEDGER.md"
FINDINGS_DIR_REL = "docs/project/review-findings"

STRENGTHS = [
    "Level availability is a pure, tested function (`unlocked_campaign_levels`) that ignores invalid, boolean and out-of-range entries.",
    "Status is shown with text labels (CLEAR, READY, LOCK and the difficulty names) as well as colour, and a legend is drawn.",
    "The draw and hit-test geometry is deterministic and scales with the window size; all eight map tests pass on the latest head.",
    "Checked against the real default font with `font.metrics`: the realm glyphs, the legend dot and the footer arrows are all present, so no missing-glyph boxes appear.",
    "The caller keeps completion sets consistent: every difficulty clear is also added to `completed_levels`.",
]
STRENGTHS_NOTE = ("Verified by running the real code with `pygame-ce` 2.5.9 on the latest head (full suite: 1993 passed, 4 failed, 9 skipped; none of the four is in the world map). "
                  "Measurements were taken on the dummy video driver, so absolute times will differ on real hardware.")

FINDINGS = [
    {
        "id": "WMP-001", "severity": "Medium", "confidence": "confirmed",
        "title": "Hit-testing returns the first matching level, not the nearest, and the hit circles overlap",
        "evidence": "`hit_test_world_map` loops over levels 1 to 21 and returns the first whose circle (radius `max(18, min(27, round(min(size) * 0.031))) + 9`) contains the point. Adjacent realms are only `0.139 * map height` apart, which is 40 px at 640 x 480 and 45 px at 960 x 540, so the 27 px circles overlap. Measured with the real function: at 640 x 480, 18 pixels inside drawn nodes select the wrong level and 13% of the selection ring (13 of 100 sample pixels) selects the wrong level; at 960 x 540 the ring is wrong 1.5% of the time; at 1280 x 720 it is exact. The existing tests only click exact node centres.",
        "impact": "At the default and small window sizes (including phones), a click just above a node can select the realm above it. The ring around the selected node is the area players naturally click.",
        "fix": "Collect every candidate within the hit radius and return the one with the smallest distance to its centre (ties by level number).",
        "done": "A test samples off-centre points around every node at 640 x 480, 960 x 540 and 1280 x 720 and expects the nearest node's level, and the centre-click tests still pass.",
        "verify": "python - <<'EOF'\nimport os; os.environ['SDL_VIDEODRIVER']='dummy'\nimport pygame\nfrom orca_game.world_map import hit_test_world_map, level_position, MAP_RECT\nsize=(640,480); r=pygame.Rect(*[round(v*s) for v,s in zip(MAP_RECT,(size[0],size[1],size[0],size[1]))])\nx,y=level_position(4,r); print(hit_test_world_map((x,y-15),size,set(),all_unlocked=True), '(expected 4)')\nEOF",
        "related": ["tests/test_world_map.py", "orca_game/presentation.py"],
    },
    {
        "id": "WMP-002", "severity": "Medium", "confidence": "confirmed",
        "title": "The whole atlas is redrawn from scratch every frame (about 9.7 ms)",
        "evidence": "`draw_world_map` takes 9.66 ms per call at 960 x 540 (100-call average, pygame-ce 2.5.9, software surface), which is 58% of a 60 FPS frame budget. A profile of 60 calls shows 72 `Font.render` calls and about 1,170 `pygame.draw.line` calls per frame, spent on the static background gradient, grid, band tints, tags, legend and labels. Creating the five fonts costs only 0.26 ms of that, so caching fonts alone is not the fix.",
        "impact": "The atlas runs near the frame budget on slow CPUs and the browser build, and it competes with audio and narration.",
        "fix": "Render the static layers (gradient, grid, bands, tags, legend, realm art) once per (size, high-contrast, completion state) into a cached surface and blit it each frame. Cache text surfaces keyed by (text, font size, colour). Redraw only the selection ring and anything that changes.",
        "done": "A benchmark test or script shows a steady-state draw below 3 ms at 960 x 540, with identical pixels to the uncached output in a golden-image comparison.",
        "verify": "python - <<'EOF'\nimport os, time; os.environ['SDL_VIDEODRIVER']='dummy'\nimport pygame; pygame.init(); pygame.display.set_mode((960,540))\nfrom orca_game.world_map import draw_world_map\ns=pygame.Surface((960,540)); t=time.perf_counter()\nfor _ in range(100): draw_world_map(s,set(range(1,10)),selected=4)\nprint(round((time.perf_counter()-t)*10,2),'ms/frame')\nEOF",
        "related": ["orca_game/presentation.py"],
    },
    {
        "id": "WMP-003", "severity": "Low", "confidence": "confirmed",
        "title": "`reduced_motion` is accepted and never used",
        "evidence": "`draw_world_map(..., reduced_motion=False, ...)` has no reference to the parameter in its body, and `presentation.py` passes `self.options[\"reduced_motion\"]` to it. The test `test_atlas_renders_accessible_modes_without_relying_on_motion` passes the flag but asserts nothing about motion.",
        "impact": "The option appears to do something on this screen but cannot. The next person who adds an animation may assume the flag is already honoured.",
        "fix": "Remove the parameter (and update the caller and test), or implement the contract: any future animation reads it, with a test that two frames differ only when it is false.",
        "done": "No unused parameter remains and the test name matches what it checks.",
        "verify": "grep -n \"reduced_motion\" orca_game/world_map.py orca_game/presentation.py",
        "related": ["tests/test_world_map.py"],
    },
    {
        "id": "WMP-004", "severity": "Low", "confidence": "confirmed",
        "title": "Node geometry is computed separately for drawing and for hit-testing",
        "evidence": "Drawing uses `node_radius = max(13, min(21, round(scale * 0.024)))`, and `hit_test_world_map` uses `0.031`, `18`, `27` and `+ 9` independently. `presentation.py` calls the hit test with the constants `(WINDOW_WIDTH, WINDOW_HEIGHT)` while drawing uses `screen.get_size()`.",
        "impact": "Changing a node size in one place silently moves the click target away from what is drawn, and the two sizes can diverge if the logical canvas ever differs from the window constants. Only exact-centre clicks are tested.",
        "fix": "Add one `node_metrics(size)` helper returning the node radius, hit radius and positions, use it in both functions, and have the presentation pass the surface size that was drawn.",
        "done": "Draw and hit-test read the same helper, and a test checks that every drawn node's visible radius is inside its hit radius at several sizes.",
        "verify": "grep -n \"0.024\\|0.031\\|WINDOW_WIDTH\" orca_game/world_map.py orca_game/presentation.py | head",
        "related": ["orca_game/presentation.py", "orca_game/display_scale.py"],
    },
    {
        "id": "WMP-005", "severity": "Low", "confidence": "confirmed",
        "title": "The campaign shape (21 levels, 3 per realm) is repeated as literals",
        "evidence": "`world_map.py` has a `WORLDS` table with level ranges, names and colours, plus `range(1, 22)`, `min(21, ...)`, `(level - 1) // 3` and `/ 21`. `presentation.py` repeats `range(1, 22)` for the Orcalord unlock and the level state text.",
        "impact": "Adding a level or a realm needs edits in several files, and the map would silently draw the wrong grid.",
        "fix": "Define the campaign structure once (the config or a small `campaign.py`) and derive the map table, the unlock rules and the Orcalord condition from it.",
        "done": "No literal 21 or `// 3` remains in the map, and a test proves the map tracks the campaign definition.",
        "verify": "grep -n \"21\\|// 3\\|range(1, 22)\" orca_game/world_map.py orca_game/presentation.py | head -20",
        "related": ["orca_game/config.py", "orca_game/world.py"],
    },
    {
        "id": "WMP-006", "severity": "Info", "confidence": "confirmed",
        "title": "Clicking a locked level gives no feedback",
        "evidence": "`hit_test_world_map` returns `None` for locked levels. `presentation.py` then falls through to the footer-button check, which also does nothing for a point on a node.",
        "impact": "A player who taps a locked level sees no response and cannot tell whether the click registered. The keyboard path shows \"locked\" through narration text.",
        "fix": "Return the locked level (or a result object with a `locked` flag) so the presentation can show a short \"Locked: clear the previous realm\" notice and announce it to screen readers.",
        "done": "A test clicks a locked node and expects the notice.",
        "verify": "sed -n 814,822p orca_game/presentation.py",
        "related": ["orca_game/presentation.py"],
    },
    {
        "id": "WMP-007", "severity": "Low", "confidence": "confirmed",
        "title": "Map labels use very small text, and high contrast changes only a few colours",
        "evidence": "At 540 px height `micro_font` is 10 px (`max(10, min(13, round(height * 0.018)))`) and `tiny_font` is 12 px; node status labels, realm tags and the legend use these. The high-contrast option only swaps a handful of colours.",
        "impact": "Status labels and tags are hard to read for low-vision players, and the option does not enlarge them.",
        "fix": "Raise the minimum sizes (for example 12 and 14 px), scale labels with the accessibility text-size option if one exists, and make high contrast also raise stroke widths and text contrast.",
        "done": "No label renders below 12 px at the default size, and a contrast check covers the lock, ready and clear states in high-contrast mode.",
        "verify": "grep -n \"micro_font =\\|tiny_font =\" orca_game/world_map.py",
        "related": ["orca_game/accessibility.py"],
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
