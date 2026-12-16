#!/usr/bin/env python3
"""State-review patch for the Pygame level editor (verified against main at 5f8bd3a8, 2026-12-14).

Usage:
  python patch_editor_state.py [path/to/ports/pygame] [--dry-run] [--code-only | --docs-only]

CODE (strict: every edit must match exactly once, or already be applied; otherwise nothing is written)
  R-09  orca_game/custom_level.py   Level 2 could not be imported/played: the importer activated ecosystem fields
                                    whose target (the glowfish school) is not imported yet, and the validator rejects
                                    such inert fields as errors. Only fields with a compatible movable target are
                                    activated now; the rest stay preserved verbatim in authored_puzzle.
  T-08  tests/test_wp7_engine_hardening.py   branch audit: custom_level.py has 44 level-number sites, all inside
                                    _campaign_puzzle_snapshot (import time, on the AUTHORED level number).
  T-09  tests/test_import_all_levels_playable.py (new)   guards the invariant that all 21 campaign levels import,
                                    validate with 0 errors and run in the custom runtime.

DOCS (tolerant: an anchor that moved is reported and skipped, so concurrent doc edits are not clobbered)
  LEVEL_EDITOR_AGENT_BRIEF.md   new section A0 (verified red state, bisect, failing-test register), corrected A1 rows,
                                status override above C4, defect rows D-11..D-15
  LEVEL_EDITOR.md               adds the mechanic sections missing from the format table

No .bak files are written. Safe to run twice. Run `python -m pytest` afterwards and record the real counts.
"""
import sys
from pathlib import Path

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
DRY = "--dry-run" in sys.argv[1:]
DO_CODE = "--docs-only" not in sys.argv[1:]
DO_DOCS = "--code-only" not in sys.argv[1:]

# ----------------------------------------------------------------------------------------------------------------
# CODE
# ----------------------------------------------------------------------------------------------------------------
CODE_EDITS = {
    "orca_game/custom_level.py": [
        ("R-09 importer activates only fields with a target",
         '            document["ecosystem_fields"] = list(authored_puzzle.get("ecosystem_fields", []))\n',
         '            document["ecosystem_fields"] = _fields_with_a_target(\n'
         '                authored_puzzle.get("ecosystem_fields", []), document["movable_objects"],\n'
         '            )\n'),
        ("R-09 helper _fields_with_a_target",
         'def from_campaign_level(level: CampaignLevel) -> dict[str, Any]:',
         '_FIELD_REQUIRED_TAG = {"attract": "attractible", "repel": "repellible", "flee_light": "flee_light", "lure": "lureable"}\n\n\n'
         'def _fields_with_a_target(fields: Any, movable_objects: Any) -> list[Any]:\n'
         '    """Activate only ecosystem fields that have a compatible movable target.\n\n'
         '    Fields that act on actors the importer cannot yet bring over (for example the Level 2 glowfish school) would be\n'
         '    inert and are rejected by the validator, which made the whole level unplayable. They stay preserved verbatim in\n'
         '    ``authored_puzzle["ecosystem_fields"]`` and become active once the matching actor import exists.\n'
         '    """\n'
         '    objects = [item for item in (movable_objects or []) if isinstance(item, Mapping)]\n'
         '    active: list[Any] = []\n'
         '    for field in fields or []:\n'
         '        required = _FIELD_REQUIRED_TAG.get(field.get("type")) if isinstance(field, Mapping) else None\n'
         '        if required is None:  # unknown shape: keep it so the validator reports it\n'
         '            active.append(field)\n'
         '            continue\n'
         '        targets = set(field.get("targets", []))\n'
         '        if any(required in item.get("field_response_tags", []) and targets & set(item.get("field_response_tags", []))\n'
         '               for item in objects):\n'
         '            active.append(field)\n'
         '    return active\n\n\n'
         'def from_campaign_level(level: CampaignLevel) -> dict[str, Any]:'),
    ],
    "tests/test_wp7_engine_hardening.py": [
        ("T-08 branch-audit count",
         '"resume_data.py": 1, "custom_level.py": 10,',
         '"resume_data.py": 1, "custom_level.py": 44,'),
        ("T-08 branch-audit comment",
         '#   custom_level.py (10): importer-time branches on the AUTHORED level number, never evaluated at runtime.',
         '#   custom_level.py (44): all inside _campaign_puzzle_snapshot, which runs at import time on the AUTHORED level number.'),
    ],
}

NEW_FILES = {
    "tests/test_import_all_levels_playable.py": '''"""Every authored campaign level must import, validate and run in the custom runtime (review item R-09)."""
from __future__ import annotations

import pytest

from orca_game.custom_level import from_campaign_level, to_campaign_level, validate_level
from orca_game.game import Game
from orca_game.world import create_campaign_level


@pytest.mark.parametrize("number", range(1, 22))
def test_campaign_level_imports_validates_and_runs_in_custom_runtime(number: int) -> None:
    document = from_campaign_level(create_campaign_level(number))
    errors = [issue.message for issue in validate_level(document) if issue.severity == "error"]
    assert not errors, (number, errors)
    game = Game(custom_level=to_campaign_level(document), custom_objective=document["objective"])
    for _ in range(30):
        game.update(1 / 60)
''',
}

# ----------------------------------------------------------------------------------------------------------------
# DOCS
# ----------------------------------------------------------------------------------------------------------------
MARK = "<!-- state-review-2026-12-14 -->"

A0 = MARK + '''
## A0. Verified state of `main` (2026-12-14, head `5f8bd3a8`) — read this first

A fresh full run (`python -m pytest`, SDL dummy drivers) on this head gives **1,317 tests, 44 failing**. The committed `test-reports/junit.xml` ("1,162 tests, 0 failures") is stale and must not be quoted (D-12). Applying `patch_editor_state.py` (R-09, T-08, T-09) brings this to **38 failing** and re-enables Level 2.

**When it broke.** Running the suite at spaced merge commits shows the suite was green at `c6b5021f` (10:00, 1,166 tests) and has been red ever since, while PRs kept merging:

| Merge | Time | Failing |
|---|---|---|
| `c6b5021f` (before #166) | 10:00 | 0 |
| #166, #167 | 11:15, 11:24 | 1 (`rw4_imported_environment_profiles…[13]`) |
| #168 (RW-5 parity) | 12:09 | 12 (Level 2 import became invalid, Level 3 hearts, …) |
| #172 | 12:47 | 12 |
| #175 | 14:01 | 20 |
| #181 | 15:11 | 24 |
| #184, #185 | 15:58, 16:05 | 38 |
| #187, #378 | 16:28, 17:27 | 42 |
| head | 20:53 | 44 |

**What is still failing after R-09/T-08 (38 tests).** These are mostly tests committed ahead of, or alongside, features that do not yet behave as the tests require:

| Group | Tests | Observed cause |
|---|---|---|
| Companion / duet import | 10 | `KeyError: 'companion'`: `objective.companion` is not produced by the import for L10–L12; L21 duet roles and the recovery policy are not preserved. |
| Level 14 floes | 10 | Custom floe push/ride motion differs from the campaign by a constant ratio of about 1.1275 (for example 9.97 vs 11.24 for a left push, 18.93 vs 21.34 for rider carry). |
| Level 2 glowfish school | 2 | The school is not imported; its fields are therefore held back (R-09). |
| Current-zone gating / overlap | 2 | L11 `mooncap-crosswind-current` produces flow 0 instead of 125; overlap exclusions and gates differ. |
| Boss station / acoustic memory | 5 | L18 and L21 guardian vulnerability, L1 sonar profile, and the boss-station / acoustic-memory inspector round trips. |
| Predator-prey custom runtime | 3 | `lifecycle_state` missing from the runtime state; `predator_prey_refuge` palette tool does not add an item. |
| Editor UI tests | 4 | gravity/moving-platform placement, kelp growth/gate fields, numeric scrub + enum popup, recovery copy; plus one label-text mismatch in the school/companion inspector test. |
| Other import/profile parity | 2 | Level 3 "all four hearts" import and the Level 13 environment profile. |

**Rules until the suite is green again:**
1. Do not merge a PR with failing tests. Make `.github/workflows/pygame-port.yml` a **required** status check; the workflow already runs the full suite on every PR and push, so the red runs were visible and ignored.
2. A test for an unfinished feature must be marked `@pytest.mark.xfail(strict=True, reason="RW-n …")`, not merged red. When the feature lands, the strict xfail forces its removal.
3. Do not write "parity covered", "implementation complete" or quote a test count unless the same PR shows a green full run. Several rows in C4 and A2 below currently say so while their parity tests fail; treat those rows as **unverified** (see the status override above C4).
4. `tests/test_import_all_levels_playable.py` guards the invariant that all 21 campaign levels import, validate with 0 errors and run in the custom runtime. Do not weaken it.

'''

C4_OVERRIDE = MARK + '''
> **Status override (verified 2026-12-14, `5f8bd3a8`).** The rows below that rely on a currently failing parity test are **not verified**: *Companion / co-op* (10 failing tests), *School / entity group* (Level 2 import; school plate/cache), *Moving ice floes* (10), *Boss station* (L18, L21, L1 sonar profile, inspector round trips), *Current zones* (L11 flow 0 instead of 125; overlap/gates), *Predator–prey* (3), the kelp growth/gate and gravity/moving-platform *editor* tests, and the Level 3 / Level 13 import checks. See A0 for the register and for what the interim fix R-09 does to Level 2.

'''

D1A = MARK + '''
## D1a. Defects found in the 2026-12-14 review

| ID | Defect | Resolution |
|---|---|---|
| D-11 | Level 2 could not be imported or played: the importer activated the garden ecosystem fields (`garden-cache-school-attractor`, `garden-flee-lamp-field`) although their target, the glowfish school, is not imported; the validator correctly rejects inert fields, so `to_campaign_level` raised. | R-09 (interim): only fields with a compatible movable target are activated; the others stay preserved in `authored_puzzle["ecosystem_fields"]`. Remove the filter once the school import lands and its tests pass. |
| D-12 | `ports/pygame/test-reports/{junit.xml,report.json,REPORT.md}` are tracked although `AGENTS.md` says the directory is git-ignored. Every local run rewrites them, and the committed copy went stale (claimed 1,162 tests / 0 failures while the real result was 1,317 / 44). | Untrack `junit.xml` and `report.json` (`git rm --cached`) and ignore them; quote CI results instead. `REPORT.md` may stay only if it is explicitly labelled historical. |
| D-13 | At least 25 PRs merged while the suite was red (first red: #166, 11:15; 44 failures at head). | Required status check and the xfail rule in A0. |
| D-14 | `test_game_level_number_branches_are_fully_audited` expected 10 sites in `custom_level.py`; there are 44, all inside `_campaign_puzzle_snapshot` (import time, authored level number). | T-08. |
| D-15 | This brief overclaimed ("implementation complete", "scripted parity covers …") for families whose parity tests fail. | A0 and the C4 status override; keep claims tied to a green run. |

'''

BRIEF_ROWS = [
    ("A1 Tests row", r"(?m)^\| Tests \| .*$",
     "| Tests | Fresh run on `5f8bd3a8`: **1,317 tests, 44 failing** (38 after `patch_editor_state.py`). The committed `test-reports/junit.xml` is stale and must not be quoted (D-12). See A0. |"),
    ("A1 Campaign import row", r"(?m)^\| Campaign import \| .*$",
     "| Campaign import | 20 of 21 levels import and run in the custom runtime; **Level 2 is blocked** (2 validation errors, `to_campaign_level` raises) until R-09 is applied. All 21 import with objective `complete_devices`. |"),
]
BRIEF_REPLACE = [
    ("header verified-on line",
     r"State verified on `main` at \*\*`[0-9a-f]+`\*\* \(2026-12-13\)",
     "Section A0 holds the latest verified state (`5f8bd3a8`, 2026-12-14); other parts were last verified on `e8c6c568` (2026-12-13)"),
    ("A1 app.py size", r"\*\*`editor/app\.py` is under 1,000 lines\*\*",
     "**`editor/app.py` is 1,007 lines** (largest modules: `editing.py` 1,311, `inspector.py` 1,059)"),
]
GUIDE_ROWS = (
    "| `kelp_fields` | Growing kelp with linked devices, current response, a thresholded gate platform and entanglement (Level 10) | palette tool, linked-device inspector, canvas overlay/resize, native gate controls |\n"
    "| `gravity_fields` | Gated attract/repel fields acting on the player (Levels 19–21) | gravity tool, inspector, overlay |\n"
    "| `moving_platforms` | Moving ice floes with buoyancy, basin water, valve currents and mooring (Level 14) | moving-platform/floe tool, inspector |\n"
    "| `sonar_range` | Distance at which sonar reveals echo surfaces and hidden devices | level inspector |\n"
)


# ----------------------------------------------------------------------------------------------------------------
def find_root() -> Path:
    start = Path(ARGS[0]) if ARGS else Path(".")
    here = Path(__file__).resolve().parent
    for c in (start, start / "ports" / "pygame", here, here / "ports" / "pygame"):
        if (c / "orca_game" / "custom_level.py").exists():
            return c
    sys.exit("Could not find ports/pygame (a folder containing orca_game/custom_level.py). Run from ports/pygame "
             "or the repo root, or pass the path.")


def read(path: Path):
    raw = path.read_bytes().decode("utf-8")
    return raw, ("\r\n" if "\r\n" in raw else "\n"), raw.replace("\r\n", "\n")


def main() -> None:
    import re
    root = find_root()
    print(f"Using {root.resolve()}" + ("  (dry run)" if DRY else ""))
    writes: dict[Path, str] = {}
    problems: list[str] = []
    notes: list[str] = []

    if DO_CODE:
        for rel, edits in CODE_EDITS.items():
            path = root / rel
            if not path.exists():
                problems.append(f"missing file: {rel}")
                continue
            _, nl, src = read(path)
            changed = False
            for label, old, new in edits:
                if new in src:
                    print(f"[skip] {label}: already applied")
                elif src.count(old) == 1:
                    src = src.replace(old, new)
                    changed = True
                    print(f"[ok]   {label}")
                else:
                    problems.append(f"{label}: expected 1 match in {rel}, found {src.count(old)} "
                                    "(file differs from the version this patch targets)")
            if changed:
                writes[path] = src.replace("\n", nl)
        for rel, text in NEW_FILES.items():
            path = root / rel
            if path.exists():
                print(f"[skip] {rel}: already exists")
            else:
                writes[path] = text
                print(f"[ok]   create {rel}")

    if DO_DOCS:
        brief = root / "LEVEL_EDITOR_AGENT_BRIEF.md"
        if brief.exists():
            _, nl, src = read(brief)
            changed = False
            if MARK in src:
                print("[skip] brief: review sections already present")
            else:
                for label, pattern, repl in BRIEF_ROWS:
                    new_src, n = re.subn(pattern, lambda _m, r=repl: r, src, count=1)
                    if n:
                        src, changed = new_src, True
                        print(f"[ok]   brief: {label}")
                    else:
                        notes.append(f"brief: anchor for '{label}' not found (text was edited); skipped")
                for label, pattern, repl in BRIEF_REPLACE:
                    new_src, n = re.subn(pattern, lambda _m, r=repl: r, src, count=1)
                    if n:
                        src, changed = new_src, True
                        print(f"[ok]   brief: {label}")
                    else:
                        notes.append(f"brief: anchor for '{label}' not found; skipped")
                anchors = [
                    ("A0 section", "\n## A1. Snapshot\n", A0, "before"),
                    ("C4 status override", "\n## C4. Coverage today, by mechanic family\n", C4_OVERRIDE, "after"),
                    ("D1a defect table", "\n## D2. Rules for every agent\n", D1A, "before"),
                ]
                for label, anchor, block, where in anchors:
                    if src.count(anchor) == 1:
                        src = src.replace(anchor, ("\n" + block + anchor.lstrip("\n")) if where == "before"
                                          else (anchor + "\n" + block), 1)
                        changed = True
                        print(f"[ok]   brief: {label}")
                    else:
                        notes.append(f"brief: anchor for '{label}' not found ({src.count(anchor)} matches); skipped")
            if changed:
                writes[brief] = src.replace("\n", nl)
        else:
            notes.append("LEVEL_EDITOR_AGENT_BRIEF.md not found; skipped")

        guide = root / "LEVEL_EDITOR.md"
        if guide.exists():
            _, nl, src = read(guide)
            if "| `kelp_fields` |" in src:
                print("[skip] guide: mechanic rows already present")
            else:
                anchor = "| `authored_puzzle`, `campaign_mechanics` |"
                if src.count(anchor) == 1:
                    writes[guide] = src.replace(anchor, GUIDE_ROWS + anchor, 1).replace("\n", nl)
                    print("[ok]   guide: added kelp_fields, gravity_fields, moving_platforms, sonar_range")
                else:
                    notes.append("guide: format-table anchor not found; skipped")
        else:
            notes.append("LEVEL_EDITOR.md not found; skipped")

    if problems:
        print("\nNothing was written. Problems:")
        for p in problems:
            print("  -", p)
        sys.exit(1)
    for n in notes:
        print("[note]", n)
    if DRY:
        print(f"\nDry run OK: would write {len(writes)} file(s).")
        return
    for path, text in writes.items():
        path.write_bytes(text.encode("utf-8"))
        print(f"Wrote {path.relative_to(root)}")
    print("Done." if writes else "Nothing to do.")
    if writes:
        print("Next: python -m pytest   (record the real counts; do not copy numbers from the docs).")


if __name__ == "__main__":
    main()
