#!/usr/bin/env python3
"""Record the code review of orca_game/world.py.

Run from the repository root (or pass --root):

    python review_001_orca_game_world.py              # write the findings
    python review_001_orca_game_world.py --dry-run    # show what would change
    python review_001_orca_game_world.py --no-ledger-link

It writes (or updates), using only the standard library:

  docs/project/review-findings/01-foundation.md   findings for this module, as a checklist for agents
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

REVIEWED_FILE = "orca_game/world.py"
REVIEWED_AT = "main@dad98a6, blob eb11f98"
TESTS_READ = ["tests/test_campaign.py"]
AREA_FILE = "01-foundation.md"
AREA_TITLE = "Section 1: Foundation"
LEDGER_REL = "docs/project/SOURCE_REVIEW_LEDGER.md"
FINDINGS_DIR_REL = "docs/project/review-findings"

STRENGTHS = [
    "Layout builders are pure functions that return fresh immutable objects on every call, so levels cannot share mutable state.",
    "`TrenchLightSource.__post_init__` validates its fields (finite numbers, positive radius, non-empty strings) and fails fast.",
    "`create_campaign_level` rejects bool and non-integer level numbers with an explicit type check.",
    "`tests/test_campaign.py` checks invariants over all 21 levels (support under every spawn and pickup, no pickup inside a hazard) and has edge-case tests for `_nearest_floor_support`.",
    "The hazard check uses the candidate platform's own height (the bug fixed in PR #563 is gone).",
]

# severity: High | Medium | Low | Info.   confidence: confirmed | needs-verification
FINDINGS = [
    {
        "id": "WLD-001", "severity": "Medium", "confidence": "confirmed",
        "title": "Level 1 is the implicit fall-through default of the level dispatch",
        "evidence": "`_create_campaign_level_without_flora` has `if number == 2` through `if number == 21` branches that return, and Level 1's layout is the code that follows them. The module docstring promises that unsupported levels fail explicitly instead of showing another stage's geometry, and a test docstring records a past regression where Level 7 had no dispatch entry and silently returned Level 1.",
        "impact": "Removing or mistyping any branch (or adding a level to the range check without a builder) silently serves Level 1 geometry under another level's name. The regression test only covers numbers 1 to 21 as they exist today.",
        "fix": "Replace the if-chain with an explicit table `_LEVEL_BUILDERS = {1: _create_coral_level_one, 2: ..., 21: ...}`, move the Level 1 literal into its own function, and look the builder up with a clear error for missing keys. Derive the valid range from the table.",
        "done": "There is no code path that returns a level whose `number` differs from the request. A test asserts that the table keys are exactly 1 to 21 and that each builder returns its own number.",
        "verify": "grep -n \"if number ==\" orca_game/world.py | head -30",
        "related": ["tests/test_campaign.py"],
    },
    {
        "id": "WLD-002", "severity": "Low", "confidence": "confirmed",
        "title": "Invalid level numbers raise `NotImplementedError` with a stale message",
        "evidence": "Out-of-range and non-integer inputs raise `NotImplementedError(\"Campaign level N has not been migrated to Python yet\")`, although all 21 levels are ported. Three tests assert this exact type and message (`test_campaign_layout_import_supports_all_twenty_one_levels`, `test_campaign_layout_rejects_non_integer_and_out_of_range_numbers`).",
        "impact": "Callers cannot tell a bad argument from missing work, and the message tells maintainers a migration is pending when it is not. Code that catches `NotImplementedError` to mean \"not ported yet\" would swallow real input errors.",
        "fix": "Raise `ValueError` (or `LookupError`) with a message such as \"Campaign level must be an integer from 1 to 21, got ...\" and update the three tests in the same change.",
        "done": "The exception type and message describe invalid input, and no test or caller depends on `NotImplementedError` or \"not been migrated\".",
        "verify": "grep -rn \"has not been migrated\\|NotImplementedError\" orca_game tests",
        "related": ["tests/test_campaign.py", "orca_game/game.py", "orca_game/world_map.py"],
    },
    {
        "id": "WLD-003", "severity": "Medium", "confidence": "confirmed",
        "title": "21 hand-copied builders repeat shared constants; `WORLD_WIDTH` is imported but unused",
        "evidence": "Every builder repeats `width=4_800`, `start=(80, GROUND_Y - 48)`, `exit_bounds=(4_690, GROUND_Y - 90, 70, 90)` and a per-world `background`/`theme`. `WORLD_WIDTH` is imported from `config` and never used. Many levels in a realm repeat identical decoration lists.",
        "impact": "A change to the level width, start or exit needs 21 edits and drifts silently. The unused import fails a linter. Per-world identity (background, theme) can differ between sibling levels by typo.",
        "fix": "Define per-world presets once (background, theme, flora) and per-level data tables, use `WORLD_WIDTH` and shared start/exit helpers, and keep exact-record parity tests so the refactor is provably behaviour-neutral. Make the Level 6 width an explicit field.",
        "done": "No literal `4_800` or `4_690` remains in the builders, the unused import is gone, and the parity tests pass unchanged.",
        "verify": "grep -c \"4_800\" orca_game/world.py && grep -n \"WORLD_WIDTH\" orca_game/world.py orca_game/config.py",
        "related": ["orca_game/config.py", "tests/test_campaign.py"],
    },
    {
        "id": "WLD-004", "severity": "Medium", "confidence": "needs-verification",
        "title": "Level 6 is 8,200 px wide while every other level is 4,800 px",
        "evidence": "`_create_sunken_ruins_level_six` is documented as an \"Expanded\" layout: five floors, width 8,200, exit at x=8,090. All other builders use width 4,800. The repository instructions and level-design briefs describe individually authored 4,800 px levels.",
        "impact": "Code or documents that assume 4,800 px (camera limits, world-map or save validation, the parity record, ports) can be wrong for Level 6. If the expansion is intentional it needs to be recorded; if it is a leftover it breaks parity with the source.",
        "fix": "Confirm against the archived source and `docs/PARITY_AND_ACCEPTANCE.md`. If intentional, record it in the parity document and add a test that fixes Level 6's width. If not, restore the source layout. Either way, express the width through the shared constant or an explicit field (see WLD-003).",
        "done": "The parity document states Level 6's width and a test asserts it.",
        "verify": "grep -rn \"8_200\\|8200\\|8_090\" orca_game tests docs; git show javascript-final:src/worlds/levels.js | grep -n \"width\\|8200\"",
        "related": ["docs/PARITY_AND_ACCEPTANCE.md", "orca_game/camera.py", "orca_game/level_six.py"],
    },
    {
        "id": "WLD-005", "severity": "Medium", "confidence": "confirmed",
        "title": "Floor detection is a size heuristic that the tests duplicate",
        "evidence": "`_campaign_floor_platforms` treats any platform with `not one_way and height >= 60 and width >= 100` as bottom terrain. Level 2's solid `garden-flee-light-baffle` (20 x 26) is excluded only because it is small, and `test_campaign_layouts_use_only_bottom_terrain_and_supported_pickups` re-implements the same rule.",
        "impact": "A future solid baffle or step of 100 x 60 or more is silently treated as floor, so pickups and enemy spawns snap onto it. Because the tests copy the rule, they would not catch it.",
        "fix": "Mark terrain explicitly (a platform role or an authored list of floor IDs) and make production code expose one `campaign_floors(level)` helper that the tests import instead of re-implementing.",
        "done": "Floor identity does not depend on width or height, and tests call the production helper.",
        "verify": "grep -rn \"height >= 60\" orca_game tests",
        "related": ["orca_game/models.py", "tests/test_campaign.py"],
    },
    {
        "id": "WLD-006", "severity": "Low", "confidence": "confirmed",
        "title": "Badge and Double Shot placement ignore hazard clearance",
        "evidence": "Badges go to the centre of `floors[len(floors) // 2]` without calling `_nearest_floor_support`, and Double Shot uses `avoid_hazards=not double_shot`. In Level 1 the badge spans x 2480 to 2510 and the `urchins-2` spikes start at x 2510, so the clearance is exactly 0; the test stays green only because it compares with strict inequalities.",
        "impact": "Any hazard edit that shifts a few pixels puts a pickup inside spikes. A player collecting the pickup beside zero clearance is exposed to the hazard.",
        "fix": "Route badges through `_nearest_floor_support(..., avoid_hazards=True)` and add a named minimum clearance constant that the tests assert (for example at least 12 px). Decide and document why Double Shot is exempt, or remove the exemption.",
        "done": "A test asserts a minimum horizontal clearance between every non-pearl pickup and every hazard in all 21 levels.",
        "verify": "python -c \"from orca_game.world import create_campaign_level as c; l=c(1); b=next(i for i in l.collectibles if i.kind=='badge'); h=next(h for h in l.hazards if h.id=='urchins-2'); print(h.x-(b.x+30))\"",
        "related": ["tests/test_campaign.py"],
    },
    {
        "id": "WLD-007", "severity": "Low", "confidence": "confirmed",
        "title": "Only `TrenchLightSource` validates its data; levels and pickups are unchecked",
        "evidence": "`CampaignLevel`, `Collectible`, `Hazard`, `EnemySpawnPoint` and `Decoration` have no `__post_init__` checks. Kinds are free strings (`\"spikes\"`, `\"vent\"`, `\"powerup\"`, `\"checkpoint\"`, `\"badge\"`, `\"pearl\"`) and `power_up` is a free string that must be set only for power-ups.",
        "impact": "A typo in a kind, a duplicate ID, a `platform_index` out of range or an exit outside the level shows up only later, in a renderer or at runtime.",
        "fix": "Use `Literal` or `Enum` types for kinds, add validation (unique IDs, valid indices, start and exit inside the level, `power_up` present exactly when kind is `powerup`) in `__post_init__` or a `validate_campaign_level()` that tests run over all 21 levels.",
        "done": "A single test calls the validator for every level and for a set of deliberately broken fixtures.",
        "verify": "grep -n \"__post_init__\" orca_game/world.py",
        "related": ["orca_game/models.py", "orca_game/renderer.py"],
    },
    {
        "id": "WLD-008", "severity": "Low", "confidence": "needs-verification",
        "title": "Frozen dataclasses hold mutable dicts",
        "evidence": "`CampaignLevel` is `frozen=True, slots=True` but has dict-typed fields (`light_network`, `breath_profile`, `pressure_profile`, `predator_prey`) and tuples of dicts (`puzzle_devices`, `movable_objects`, `current_zones`, ...).",
        "impact": "Frozen suggests deep immutability, but the nested dicts can be edited by any consumer, and once populated the generated `__hash__` raises `TypeError`. Shared dicts could leak state between a level and its restored copy.",
        "fix": "Check how other modules populate and read these fields. Either deep-freeze them (tuples and `MappingProxyType`), or document them as mutable and stop using the level as a hash key.",
        "done": "A test shows that a populated level cannot be mutated through its nested fields, or the fields are documented as mutable.",
        "verify": "grep -rn \"puzzle_devices=\\|light_network=\\|replace(.*world\" orca_game | head -20",
        "related": ["orca_game/game.py", "orca_game/custom_level.py"],
    },
    {
        "id": "WLD-009", "severity": "Low", "confidence": "confirmed",
        "title": "Docstrings and comments point to the removed JavaScript source",
        "evidence": "The module docstring says \"translated from src/worlds/level-data.js\". Builders cite `AUTHORED_LEVELS[n]` and comments mention `createLevel()` and `levels.js`. The JavaScript source is removed from `main` and kept only at tag `javascript-final`.",
        "impact": "Maintainers cannot find the referenced files, and the references suggest a live source of truth that no longer exists.",
        "fix": "Reference the tag explicitly (for example \"javascript-final:src/worlds/level-data.js\") or drop the pointer, and state that the Python data is now authoritative.",
        "done": "No comment refers to a path that does not exist on `main` without naming the tag.",
        "verify": "grep -n \"level-data.js\\|levels.js\\|createLevel\\|AUTHORED_LEVELS\" orca_game/world.py | head -40",
        "related": ["docs/README.md"],
    },
    {
        "id": "WLD-010", "severity": "Low", "confidence": "needs-verification",
        "title": "Exact layout parity is asserted for only some levels in `tests/test_campaign.py`",
        "evidence": "Exact platform, hazard, spawn and collectible values are asserted for Levels 1, 2, 3, 8, 9, 10 and 11. For the others the file checks only generic invariants. The ledger says layout parity compares exact records, which may live in another test file.",
        "impact": "A coordinate typo in Levels 4 to 7 or 12 to 21 would pass the invariant checks. Some placements (such as the unmapped pearl clams) are not covered at all.",
        "fix": "Find where the exact-record comparison lives. If it does not cover all 21 levels, add a data-driven parity test against a snapshot exported from the `javascript-final` tag.",
        "done": "A test compares exact platform, hazard, spawn, decoration and collectible records for every level.",
        "verify": "grep -rln \"create_campaign_level\" tests; grep -rn \"parity\" tests/test_campaign_current_echo_parity.py | head",
        "related": ["tests/test_campaign_current_echo_parity.py", "tests/test_puzzle_data_parity.py", "docs/PARITY_AND_ACCEPTANCE.md"],
    },
    {
        "id": "WLD-011", "severity": "Low", "confidence": "confirmed",
        "title": "Unnamed placement constants and a doubled hazard filter",
        "evidence": "Insets 12/42 (pickup) and 20/50 (spawn), the 20 px search step, the 30 px pickup size, vertical offsets 15/36/38, the badge offsets -15/-38 and the Double Shot x of 2400.0 are inline literals. The hazard-clearance expression evaluates the same vertical-overlap filter twice (once for `min`, once for `any`).",
        "impact": "The numbers encode the pickup size and source margins implicitly, so changing the pickup size breaks placement silently, and the duplicated expression is easy to edit in only one place.",
        "fix": "Name the constants (for example `PICKUP_SIZE`, `PICKUP_INSET`, `SPAWN_INSET`, `CHECKPOINT_OFFSET`), compute the overlapping hazards once, and take the Double Shot x from data.",
        "done": "No magic placement numbers remain in the placement helpers, and the hazard filter is computed once.",
        "verify": "grep -n \"pickup_vertical_offset\\|trailing_inset\\|2400.0\" orca_game/world.py",
        "related": [],
    },
    {
        "id": "WLD-012", "severity": "Info", "confidence": "confirmed",
        "title": "Flora placement assumes three levels per world",
        "evidence": "`create_campaign_level` derives the species with `(number - 1) % len(primary_kinds)` and `_WORLD_FLORA[level.world_id]`, with fixed x fractions (0.28, 0.73) and y values (190 + i*18, 235 - i*14).",
        "impact": "It works only while each world has exactly three consecutive levels starting at 1 mod 3. A new world or a different level count gives the wrong species, and an unknown world raises a bare `KeyError`.",
        "fix": "Compute the index from the level's position within its world (or store the species in the level data) and raise a clear error for an unknown world.",
        "done": "Flora selection is independent of global level numbering, and a test covers an unknown world ID.",
        "verify": "grep -n \"_WORLD_FLORA\\|species_index\" orca_game/world.py",
        "related": ["orca_game/config.py"],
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
           + ", ".join(f"`{t}`" for t in TESTS_READ) + f". Findings: {len(FINDINGS)}.", "",
           "**Strengths**"]
    out += [f"- {s}" for s in STRENGTHS]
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
