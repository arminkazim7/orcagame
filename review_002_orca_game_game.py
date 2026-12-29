#!/usr/bin/env python3
"""Record the code review of orca_game/game.py.

Run from the repository root (or pass --root):

    python review_002_orca_game_game.py              # write the findings
    python review_002_orca_game_game.py --dry-run    # show what would change
    python review_002_orca_game_game.py --no-ledger-link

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

REVIEWED_FILE = "orca_game/game.py"
REVIEWED_AT = "main, blob 85b1ed6 (head was dad98a6 when the review started)"
TESTS_READ = []
AREA_FILE = "02-game-core.md"
AREA_TITLE = "Section 2: Game core"
LEDGER_REL = "docs/project/SOURCE_REVIEW_LEDGER.md"
FINDINGS_DIR_REL = "docs/project/review-findings"

STRENGTHS = [
    "Fixed-step simulation: the frame delta is clamped (NaN and infinity become safe values) and split into at most four 1/60 s steps.",
    "`transition_environment` validates every requested geometry change before committing any of it, and per-diver air and exposure state survives the move.",
    "Typed state matching (`_same_typed_state`) is used consistently for custom gates, fields, water volumes and pressure devices.",
    "Co-op is handled symmetrically for shooting, interaction edges, breath, pressure depth and void falls.",
    "`add_score` rejects non-finite and negative input and derives life milestones from the score, so old snapshots cannot replay a milestone.",
]
STRENGTHS_NOTE = "No test file was read for this module, so none of the findings below depends on test coverage. Findings marked *Needs verification* include the command that settles them."

FINDINGS = [
    {
        "id": "GAM-001", "severity": "Medium", "confidence": "confirmed",
        "title": "Level-number special cases and level geometry live inside the generic `Game`",
        "evidence": "`__init__`, `_step`, `_sync_puzzle_geometry` and `_try_interact` branch on `level_number` / `world.number` for 1, 10, 11, 12, 14, 18 and 19. Level-specific platforms are hard-coded in the constructor (`upper-reef-seal`, `seedshot-reef-shelf`, `norns-shade-cache-gate`).",
        "impact": "Every new level mechanic needs an edit in `Game`, and these branches run for any mode that reuses a campaign level number (see GAM-002). The class cannot be reasoned about without knowing every level.",
        "fix": "Give each puzzle runtime a small protocol (for example `geometry(game)`, `update_for_game(game, dt)`, `completion_message`) and move the three hard-coded platforms next to their puzzles. `Game` should call the protocol, not test level numbers.",
        "done": "`game.py` contains no `world.number == N` or `level_number == N` comparisons except in tests, and the level modules own their geometry.",
        "verify": "grep -n \"world.number ==\\|level_number ==\" orca_game/game.py | wc -l",
        "related": ["orca_game/puzzle.py", "orca_game/level_ten.py", "orca_game/level_fourteen.py", "orca_game/level_nineteen.py"],
    },
    {
        "id": "GAM-002", "severity": "Medium", "confidence": "needs-verification",
        "title": "Tide Trials keep the realm's level number, so level-specific branches may act on `TideTrialPuzzle`",
        "evidence": "For a trial, `level_number` and `world.number` stay equal to the realm's level (the world is only resized with `replace`). `_sync_puzzle_geometry` then runs the number-keyed code, for example `self.puzzle.states[\"bubble-vent\"]` for 1, `gate_blocked` for 10, `floe_transform` for 14 and `interact_from_shade` for 19, while the active puzzle is `TideTrialPuzzle`. Level 18 also creates `PressureDepthSystem`.",
        "impact": "If `TideTrialPuzzle` does not provide those attributes, a trial for the affected realm raises `KeyError` or `AttributeError` at construction or on the first step. If it does, the trial silently inherits behaviour from the campaign level.",
        "fix": "Check each realm level the trial catalogue can produce. Skip every number-keyed branch for trials (see GAM-001) and add a test that constructs and steps a `Game` for every realm level.",
        "done": "A test builds `Game(tide_trial=...)` for every catalogue realm and steps it for at least 120 frames without error.",
        "verify": "grep -rn \"tide_trial=\" tests orca_game | head -20   # then construct and step a Game per realm level",
        "related": ["orca_game/tide_trials.py", "tests/test_tide_trials.py"],
    },
    {
        "id": "GAM-003", "severity": "Medium", "confidence": "confirmed",
        "title": "The initial status text has no Level 7 entry; Level 7 and custom levels get Level 14's text",
        "evidence": "The conditional chain that sets `status_message` covers levels 1 to 6, then 8 to 13 and 15 to 21, and its final `else` is the text \"Moor the western, middle and eastern ice floes in sequence...\". Level 7 (and custom levels, whose `level_number` is 0) fall into that `else`. `status_remaining` starts at 0.0, so whether the player sees it depends on the HUD.",
        "impact": "Level 7 (Echo Caverns) can show the objective of Level 14, and custom levels start with an unrelated ice-floe instruction.",
        "fix": "Replace the chain with a table keyed by level number with an explicit entry for all 21 levels, a custom-level default taken from the custom objective, and an error for a missing entry. Add a test that checks the initial text of each level.",
        "done": "A test shows that every level's initial message mentions its own objective, and Level 14 is no longer the default.",
        "verify": "python -c \"from orca_game.game import Game; print(Game(7).status_message)\"",
        "related": ["orca_game/hud.py", "orca_game/level_seven.py"],
    },
    {
        "id": "GAM-004", "severity": "Medium", "confidence": "confirmed",
        "title": "Player 2's sonar skips the sound-radar ticks, edge markers and captions",
        "evidence": "`_try_sonar` calls `_capture_sonar_returns` (positional audio events, `sonar_markers`, captions). `_try_partner_sonar` only emits a generic sonar event, calls `puzzle.sonar` and records a journal scan.",
        "impact": "In co-op, the second diver gets no spatial audio ticks, markers or captions from their pulse, which breaks the accessibility feature (Sound Radar, F-03) that expects each pulse to produce its own returns.",
        "fix": "Call `_capture_sonar_returns(self.partner)` and the same caption logic in `_try_partner_sonar`. Share one `_pulse_sonar(actor, index)` helper for both divers.",
        "done": "A co-op test shows that a partner pulse produces `sonarReturn` events, markers and captions positioned from the partner.",
        "verify": "sed -n '/def _try_partner_sonar/,/def _fire/p' orca_game/game.py | grep -c \"_capture_sonar_returns\"",
        "related": ["orca_game/sonar_radar.py", "docs/FEATURE_BACKLOG.md"],
    },
    {
        "id": "GAM-005", "severity": "Medium", "confidence": "needs-verification",
        "title": "Calls (whistle, low pulse, contact) only work in Level 2 and custom levels",
        "evidence": "`_try_calls` returns immediately unless `self.world.number == 2` or the level is custom (and always for Tide Trials).",
        "impact": "If calls are meant to work elsewhere (low pulse against small fish, contact calls to companions in Levels 10 to 12, harmony gates), they do nothing there, which would be a parity gap with the JavaScript game.",
        "fix": "Compare with `docs/PARITY_AND_ACCEPTANCE.md` and the archived source. If calls are intended everywhere, dispatch by a puzzle capability (`emit_call`) instead of a level number. If not, document the restriction.",
        "done": "The parity document states where calls work and a test covers a call in each level that has a listener.",
        "verify": "grep -n \"emit_call\" orca_game/*.py | head; git show javascript-final:src/worlds/PuzzleSystem.js | grep -n \"hearCall\\|player.call\"",
        "related": ["docs/PARITY_AND_ACCEPTANCE.md", "orca_game/level_ten.py", "orca_game/level_eleven.py"],
    },
    {
        "id": "GAM-006", "severity": "Medium", "confidence": "confirmed",
        "title": "Pressure-emitter edge and warning state is keyed by device ID only",
        "evidence": "`custom_pressure_network_active` and `custom_pressure_network_warnings` are dictionaries keyed by `device_id`. Two emitters controlled by the same device (for example different `device_value` states) read and write the same entries.",
        "impact": "One emitter's \"inactive\" update pops the other emitter's pending warning, and `was_active` is overwritten between the two, so edge detection can fire early, late or never.",
        "fix": "Key the state by emitter ID (or by the tuple of emitter and device), and store the active flag and warning timer on a small per-emitter object instead of two parallel dictionaries.",
        "done": "A test with two emitters sharing one device, one active at value 1 and one at value 2, fires each exactly once per activation.",
        "verify": "grep -n \"custom_pressure_network_active\\|custom_pressure_network_warnings\" orca_game/game.py",
        "related": ["orca_game/custom_level.py", "orca_game/environment.py"],
    },
    {
        "id": "GAM-007", "severity": "Low", "confidence": "confirmed",
        "title": "Emitter activation during cooldown is swallowed; the network tuple shape is inconsistent",
        "evidence": "A warning is armed only when `active and not was_active and cooldown <= 0.0`. If the device switches on during a cooldown there is no retrigger while it stays on. `custom_pressure_networks` is annotated as 3-tuples, but 4-tuples are stored and `_apply_custom_pressure_fields` also accepts the legacy 3-tuples.",
        "impact": "Authors see a device that is on but inert; the annotation misleads readers; two tuple formats double the tests needed.",
        "fix": "Decide the intended behaviour (queue the burst until the cooldown ends, or document the swallow), replace the tuples with a small dataclass, and drop the legacy format once fixtures are updated.",
        "done": "Behaviour is documented and tested for activation during cooldown, and only one network record format exists.",
        "verify": "grep -n \"custom_pressure_networks\" orca_game/game.py tests/*.py | head",
        "related": [],
    },
    {
        "id": "GAM-008", "severity": "Medium", "confidence": "confirmed",
        "title": "Harmful beam damage uses the segment's bounding box, not the beam",
        "evidence": "`_apply_light_hazards` builds `left/top/width/height` from the min and max of the two endpoints (plus padding) and tests the diver against that rectangle.",
        "impact": "For a diagonal beam the bounding box is large, so a diver can be damaged while far from the visible beam, inside the empty corner of the rectangle.",
        "fix": "Test the player rectangle against the segment itself (slab or Liang-Barsky segment-versus-rectangle test, expanded by the beam half-width).",
        "done": "A test places a diver in the corner of a diagonal beam's bounding box, away from the beam, and expects no damage; a diver on the beam is damaged.",
        "verify": "grep -n \"harmful\" orca_game/*.py | head",
        "related": ["orca_game/light_beams.py"],
    },
    {
        "id": "GAM-009", "severity": "Medium", "confidence": "needs-verification",
        "title": "Any shootable device triggers the Level 1 seedshot activation",
        "evidence": "`_update_projectiles` finds the first device with `item.shootable` within 32 px and calls `self.puzzle.activate_seedshot_bud()` without passing the device. Level 1's gate and shelf platforms are also hard-coded in `Game`.",
        "impact": "A custom or later-level puzzle with a shootable device either lacks that method (an `AttributeError` on the first shot) or activates the wrong device.",
        "fix": "Pass the hit device to a generic `puzzle.activate_shootable(device_id)`, with the Level 1 bud implementing it, and move the Level 1 shelf and gate into `LevelOnePuzzle` (see GAM-001).",
        "done": "A test shoots a shootable device in a custom level and in Level 1 and each activates its own device.",
        "verify": "grep -n \"activate_seedshot_bud\\|shootable\" orca_game/*.py | head -20",
        "related": ["orca_game/puzzle.py", "orca_game/custom_puzzle.py"],
    },
    {
        "id": "GAM-010", "severity": "Low", "confidence": "confirmed",
        "title": "`_check_exit` rewrites the status message on every simulation step",
        "evidence": "While one diver is in the exit, or while the puzzle is incomplete or the boss alive, `_check_exit` calls `_set_message(...)` each `_step`, resetting the message timer.",
        "impact": "Hints, sonar captions and interaction messages are overwritten within one frame whenever a diver stands in the exit area, so they cannot be read.",
        "fix": "Show each exit hint only when its condition changes or after a short cooldown, and do not override a message that is still active.",
        "done": "A test shows that a sonar caption set while one diver stands in the exit is still the status message on the next frame.",
        "verify": "sed -n '/def _check_exit/,/def stop/p' orca_game/game.py | grep -c \"_set_message\"",
        "related": ["orca_game/hud.py"],
    },
    {
        "id": "GAM-011", "severity": "Low", "confidence": "confirmed",
        "title": "Gameplay constants are scattered as literals in `game.py`",
        "evidence": "Starting and recovery lives (3), the life cap (99), `SCORE_LIFE_THRESHOLD`, the 250 and 500 point awards, shot cooldown 0.22, projectile speed 560 and spread 65, invulnerability times (0.9, 1.1, 1.5, 0.65), freeze times, the 30 px pickup box, the fall margin `GROUND_Y + 120`, the journal radius 680 and the contact-call range 900.",
        "impact": "The values cannot be tuned or tested in one place, and ports and tools must copy them.",
        "fix": "Move them into `config.py` (or a `balance.py`) with units and comments, and import them in `game.py` and the tests.",
        "done": "No tuning literals remain in `game.py`.",
        "verify": "grep -n \"0\\.22\\|560\\|SCORE_LIFE_THRESHOLD\\|GROUND_Y + 120\\|min(99\" orca_game/game.py",
        "related": ["orca_game/config.py"],
    },
    {
        "id": "GAM-012", "severity": "Low", "confidence": "confirmed",
        "title": "Invalid constructor arguments raise `NotImplementedError`, and `difficulty` is never validated",
        "evidence": "An unknown Echo stage or campaign level raises `NotImplementedError` (\"currently plays campaign levels 1-21 only\") and the allowed values are hard-coded tuples. `difficulty` is stored as given; only `\"explorer\"` is ever compared here.",
        "impact": "A typo such as `\"hrad\"` is accepted at construction and may fail later, at boss spawn time, deep in a play session.",
        "fix": "Raise `ValueError` for bad arguments, derive the allowed ranges and difficulties from one source, and validate `difficulty` in the constructor.",
        "done": "`Game(1, difficulty=\"hrad\")` fails immediately with a clear message, and tests cover each bad argument.",
        "verify": "grep -rn \"difficulty\" orca_game/enemies.py orca_game/bosses.py | head",
        "related": ["orca_game/enemies.py", "orca_game/bosses.py", "orca_game/world.py"],
    },
    {
        "id": "GAM-013", "severity": "Low", "confidence": "confirmed",
        "title": "`Any` is used in an annotation but never imported",
        "evidence": "`self.custom_water_volumes: list[dict[str, Any]] = []` uses `Any`, and `typing.Any` is not imported. It works at runtime only because of `from __future__ import annotations`.",
        "impact": "A linter (F821) or type checker reports an undefined name, and any code that evaluates the annotation raises `NameError`.",
        "fix": "Add `from typing import Any`, and run a linter in CI.",
        "done": "`python -m pyflakes orca_game/game.py` reports no undefined names.",
        "verify": "python -m pyflakes orca_game/game.py",
        "related": [],
    },
    {
        "id": "GAM-014", "severity": "Low", "confidence": "confirmed",
        "title": "`__init__` and `_step` are very large",
        "evidence": "The constructor is roughly 340 lines (pressure, breath, shade, boss and platform setup plus a 22-way conditional-expression message). `_step` is roughly 250 lines with 25 responsibilities. Breath and pressure setup each have duplicated profile-versus-campaign branches.",
        "impact": "Hard to read and test, and a likely place for the next level-number regression (compare GAM-003).",
        "fix": "Extract factory helpers (`_build_pressure_systems`, `_build_breath_system`, `_initial_status_message`) and split `_step` into named phases (puzzle, environment, movement, combat, boss, collection).",
        "done": "No method is longer than about 80 lines, and the extracted helpers have unit tests.",
        "verify": "awk '/def __init__/,/def transition_environment/' orca_game/game.py | wc -l",
        "related": [],
    },
    {
        "id": "GAM-015", "severity": "Low", "confidence": "confirmed",
        "title": "Puzzle update dispatch is an exact-type lookup with a silent default",
        "evidence": "`_PUZZLE_UPDATE_ADAPTERS.get(type(self.puzzle), _update_default_puzzle)` ignores subclasses, and many puzzle types (Levels 7, 8, 10 to 15, 19, 20 and the custom puzzle) are not registered and fall to `puzzle.update(dt)` without divers.",
        "impact": "A subclass or a new puzzle type silently gets the default signature, which may be the wrong one, and the failure shows up as a `TypeError` or missing behaviour at runtime.",
        "fix": "Give puzzles a common update protocol, or use an ordered `isinstance` registry plus a test that every class returned by the factories is either registered or explicitly marked as default.",
        "done": "A test enumerates the puzzle classes from `_CAMPAIGN_PUZZLE_FACTORIES` and checks each has a deliberate adapter.",
        "verify": "grep -n \"_PUZZLE_UPDATE_ADAPTERS\" orca_game/game.py",
        "related": ["orca_game/puzzle.py", "orca_game/custom_puzzle.py"],
    },
    {
        "id": "GAM-016", "severity": "Low", "confidence": "needs-verification",
        "title": "`audio_events` and `journal_events` are append-only inside `Game`",
        "evidence": "`_emit_audio_event` appends to `self.audio_events`, and journal scans append to `journal_events`. Nothing in `game.py` removes entries.",
        "impact": "If the application does not drain them every frame (audio unavailable, headless runs, tests, long sessions), the lists grow without bound.",
        "fix": "Confirm that `app.py` drains both lists each frame, add a bounded deque with a drop policy, and test the no-audio path.",
        "done": "The event lists cannot grow past a fixed size.",
        "verify": "grep -rn \"audio_events\\|journal_events\" orca_game | grep -v \"append\"",
        "related": ["orca_game/app.py", "orca_game/audio.py"],
    },
    {
        "id": "GAM-017", "severity": "Low", "confidence": "confirmed",
        "title": "The HUD air contract is injected into the active puzzle for Player 1 only",
        "evidence": "`_step` writes `self.puzzle.air`, `air_grace_remaining`, `air_damage_remaining` and `air_warning_shown` from diver 0's breath state, with a comment about keeping the existing HUD contract.",
        "impact": "A reusable breath system is exposed through mutable attributes on unrelated puzzle objects, Player 2's air cannot be shown, and a puzzle using `__slots__` would break.",
        "fix": "Let the HUD read `game.breath_system.state_for(index)` for each diver and remove the attribute injection.",
        "done": "The HUD shows both divers' air and no code assigns `puzzle.air`.",
        "verify": "grep -rn \"puzzle.air\\|\\.air_grace\" orca_game | head",
        "related": ["orca_game/hud.py", "orca_game/environment.py"],
    },
    {
        "id": "GAM-018", "severity": "Info", "confidence": "confirmed",
        "title": "`add_score` accepts numeric strings and loops once per milestone",
        "evidence": "The amount is converted with `float(points)` before the bool check, so `\"250\"` is accepted. Milestones are awarded in a `while` loop, one iteration per 10,000 points.",
        "impact": "Harmless for current callers. A very large amount (for example from a bad import) would loop for a long time.",
        "fix": "Reject non-numeric types before converting, compute the number of milestones arithmetically, and cap the amount.",
        "done": "`add_score(\"250\")` and `add_score(1e18)` are rejected or handled in constant time.",
        "verify": "python -c \"from orca_game.game import Game; g=Game(1); g.add_score('250'); print(g.score)\"",
        "related": [],
    },
    {
        "id": "GAM-019", "severity": "Low", "confidence": "confirmed",
        "title": "Boss-arena setup uses `next()` with no default",
        "evidence": "`boss_floor = next(platform for platform in reversed(self.world.platforms) if not platform.one_way)` runs for any world with a `boss_id` or any bonus stage.",
        "impact": "A custom or bonus world without a solid platform raises a bare `StopIteration` with no explanation.",
        "fix": "Validate in the level model, or give `next()` a default and raise a `ValueError` naming the level.",
        "done": "A test shows a clear error for a boss world without a solid platform.",
        "verify": "grep -n \"boss_floor\" orca_game/game.py",
        "related": ["orca_game/custom_level.py"],
    },
    {
        "id": "GAM-020", "severity": "Info", "confidence": "confirmed",
        "title": "Co-op asymmetries: boss start uses Player 1 only, and the partner is always a raccoon",
        "evidence": "`_start_boss_if_ready` compares only `self.player.x` with the arena edge, and the partner is always created with `character_type=\"raccoon\"`.",
        "impact": "If Player 2 enters the arena first nothing starts; Player 1 choosing the raccoon gives two identical-looking divers.",
        "fix": "Start the encounter when any active diver crosses the arena edge, and let the second diver's character come from the profile or a different default.",
        "done": "A co-op test starts the boss when only Player 2 crosses the arena edge.",
        "verify": "grep -n \"character_type=\\\"raccoon\\\"\\|def _start_boss_if_ready\" orca_game/game.py",
        "related": ["orca_game/app.py"],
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
