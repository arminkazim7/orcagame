#!/usr/bin/env python3
"""Consolidate the repository's markdown files (77 -> about 38) without losing any text.

    python consolidate_markdown.py              # dry run: prints the plan, changes nothing
    python consolidate_markdown.py --apply      # does it on a NEW branch, in one commit

Options:  --branch NAME (default docs/consolidate-markdown)   --yes (no prompt)   --drop-stale-reports

What happens
  * Related documents are merged into one file each. A merged file has a table of contents and one section per
    original document ("## <original title>", then "Source: <old path>"); the original text is kept verbatim with its
    headings demoted by one level. The separate files are removed (git history still has them).
  * Every link that pointed at a merged or moved file is rewritten (links between merged files become in-page anchors,
    and fragment links such as #acceptance are mapped to the right section). Plain-text mentions of the old file names
    are rewritten too. AGENTS.md, README.md and the other untouched documents are updated this way.
  * docs/README.md is generated as an index of the documentation.
  * restructure_to_port_root.py (a one-off script whose job is done) is removed.
  * With --drop-stale-reports the stale test reports stored under docs/archive/root-test-reports/ are removed too.

Checks it runs afterwards (and reports):
  * lossless merge: every non-heading line of every source document is present in the merged file
  * no link or #anchor that worked before is broken now
  * the number of markdown files before and after

Nothing is pushed. The working tree must be clean. Python tests are not affected (they do not read these files; only
test-reports/REPORT.md, which is generated, is left alone).
"""
from __future__ import annotations

import argparse
import datetime
import os
import posixpath
import re
import subprocess
import sys
from pathlib import Path

HANDOFFS = "docs/project/architecture/handoffs"
LD = "docs/level-design"
PRJ = "docs/project"

NOTE = ("Consolidated on {date} from {n} documents. Every section keeps its original text (headings are one level deeper); "
        "the first line of each section names the file it came from. Earlier commits still contain the separate files.")

GROUPS = [
    {"target": "docs/PARITY_AND_ACCEPTANCE.md", "title": "Parity audits, specifications and acceptance runbook",
     "sources": ["PP7_BEHAVIOURAL_PARITY_AUDIT.md", "PP12_DARKNESS_LIGHTING_SPEC.md", "PP13_RENDERING_PARITY.md",
                 "PP14_PRESENTATION_PARITY.md", "PP15_RUNTIME_ACCEPTANCE.md"]},
    {"target": "docs/BACKLOG.md", "title": "Backlogs (features, mechanics and remaining gameplay work)",
     "sources": ["docs/FEATURE_BACKLOG.md", f"{LD}/MECHANIC_BACKLOG.md", f"{PRJ}/REMAINING_GAMEPLAY_WORK.md"]},
    {"target": f"{PRJ}/ACCEPTANCE_AND_VERIFICATION.md", "title": "Acceptance checklist and verification plan",
     "sources": [f"{PRJ}/ACCEPTANCE_CHECKLIST.md", f"{PRJ}/VERIFICATION_PLAN.md"]},
    {"target": f"{PRJ}/ARCHITECTURE.md", "title": "Architecture: integration status, interfaces and terrain handoff",
     "sources": [f"{PRJ}/architecture/INTEGRATION_STATUS.md", f"{PRJ}/architecture/INTERFACES.md",
                 f"{PRJ}/architecture/CAMPAIGN_TERRAIN_SWIM_THROUGH_HANDOFF.md"]},
    {"target": f"{PRJ}/F06_ECOSYSTEM.md", "title": "F-06 ecosystem puzzles: handoff and specifications",
     "sources": [f"{HANDOFFS}/AGENT_HANDOFF_F06.md", f"{HANDOFFS}/F06_ECOSYSTEM_FIELDS_SPEC.md",
                 f"{HANDOFFS}/F06_PREDATOR_PREY_SPEC.md", f"{HANDOFFS}/F06_PYTHON_FIELD_DESIGN.md"]},
    {"target": f"{PRJ}/HANDOFF_ARCHIVE.md", "title": "Archive of agent handoffs",
     "glob": HANDOFFS, "exclude": ["AGENT_HANDOFF_TEMPLATE.md", "AGENT_HANDOFF_F06.md", "F06_ECOSYSTEM_FIELDS_SPEC.md",
                                   "F06_PREDATOR_PREY_SPEC.md", "F06_PYTHON_FIELD_DESIGN.md"]},
    {"target": f"{LD}/MECHANICS.md", "title": "Mechanic designs",
     "sources": [f"{LD}/BIOLUMINESCENCE.md", f"{LD}/BREATH_SURVIVAL.md", f"{LD}/PRESSURE_DOMES.md", f"{LD}/NORNS_SHADE.md",
                 f"{LD}/ACOUSTIC_MEMORY_CHAMBERS.md", f"{LD}/ZONE_4_CREATURE_COOPERATION.md",
                 f"{LD}/ZONE_5_LIGHT_REFRACTION.md", f"{LD}/ZONE_6_PRESSURE_MANIPULATION.md", f"{LD}/ZONE_7_GRAVITY_WELLS.md"]},
    {"target": f"{LD}/CAMPAIGN_STAGES.md", "title": "Campaign stage designs",
     "sources": [f"{LD}/FIRST_THREE_STAGES.md", f"{LD}/REMAINING_WORLDS.md"]},
    {"target": f"{LD}/PUZZLE_SYSTEMS.md", "title": "Puzzle runtime, solver and Tide Trials",
     "sources": [f"{LD}/PUZZLE_RUNTIME.md", f"{LD}/PUZZLE_SOLVER.md", f"{LD}/TIDE_TRIALS_API.md"]},
]
MOVES = {"docs/AGENTS_COVERAGE_CHECKLIST.md": "docs/js-reference/COVERAGE_CHECKLIST.md"}
DELETE = ["restructure_to_port_root.py"]
STALE_REPORTS = ["docs/archive/root-test-reports/REPORT.md", "docs/archive/root-test-reports/junit.xml",
                 "docs/archive/root-test-reports/report.json"]

LINK = re.compile(r'\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)((?:\s+"[^"]*")?)\)')
FENCE = re.compile(r"^\s*(```|~~~)")


# --------------------------------------------------------------------------------------------------------------
def git(root: Path, *args: str, check: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, encoding="utf-8")
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(args)} failed:\n{r.stdout}{r.stderr}")
    return r.stdout


def tracked(root: Path) -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def fs(root: Path, rel: str) -> Path:
    return root.joinpath(*rel.split("/"))


def read(root: Path, rel: str) -> str:
    return fs(root, rel).read_bytes().decode("utf-8").replace("\r\n", "\n")


def slug(text: str) -> str:
    text = re.sub(r"`", "", text.strip().lower())
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def natural_key(name: str):
    return [int(p) if p.isdigit() else p.lower() for p in re.split(r"(\d+)", name)]


def headings(text: str):
    """(line_index, level, title) for headings outside code fences."""
    out, fenced = [], False
    for i, line in enumerate(text.split("\n")):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            m = re.match(r"^(#{1,6})\s+(.*?)\s*#*\s*$", line)
            if m:
                out.append((i, len(m.group(1)), m.group(2)))
    return out


def slugs_for(text: str) -> list[tuple[str, str, str]]:
    """[(title, base_slug, final_slug)] with GitHub-style duplicate numbering."""
    seen: dict[str, int] = {}
    out = []
    for _, _, title in headings(text):
        base = slug(title)
        n = seen.get(base, 0)
        seen[base] = n + 1
        out.append((title, base, base if n == 0 else f"{base}-{n}"))
    return out


def demote(text: str) -> str:
    out, fenced = [], False
    for line in text.split("\n"):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced and re.match(r"^#{1,5}\s", line):
            line = "#" + line
        out.append(line)
    return "\n".join(out)


def first_title(text: str, fallback: str) -> str:
    for _, level, title in headings(text):
        if level == 1:
            return title
    return fallback


# --------------------------------------------------------------------------------------------------------------
class Consolidation:
    def __init__(self, root: Path, files: list[str], drop_stale: bool) -> None:
        self.root = root
        self.files = set(files)
        self.sources: dict[str, str] = {}        # old path -> original text
        self.groups = []                         # resolved groups
        self.problems: list[str] = []
        used: set[str] = set()
        for g in GROUPS:
            srcs = list(g.get("sources", []))
            if "glob" in g:
                names = sorted((p.rsplit("/", 1)[1] for p in files if posixpath.dirname(p) == g["glob"] and p.endswith(".md")),
                               key=natural_key)
                srcs = [f"{g['glob']}/{n}" for n in names if n not in g["exclude"]]
            missing = [s for s in srcs if s not in self.files]
            present = [s for s in srcs if s in self.files]
            if g["target"] in self.files:
                self.problems.append(f"{g['target']} already exists (already consolidated?)")
            if missing and not present:
                continue
            for s in missing:
                self.problems.append(f"source not found, skipped: {s}")
            if len(present) < 2:
                continue
            for s in present:
                if s in used:
                    self.problems.append(f"{s} is listed in two groups")
                used.add(s)
                self.sources[s] = read(root, s)
            self.groups.append({**g, "sources": present})
        self.moves = {s: d for s, d in MOVES.items() if s in self.files}
        self.deletes = [d for d in DELETE if d in self.files] + (
            [s for s in STALE_REPORTS if s in self.files] if drop_stale else [])
        self.file_map: dict[str, tuple[str, str | None]] = {}   # old path -> (new path, anchor of its H1 or None)
        self.part_title: dict[str, str] = {}
        self.merged_text: dict[str, str] = {}
        self.index: dict[str, list[tuple[str, str, str]]] = {}  # old source -> [(title, base_slug, final_slug)]

    # ---- assembly --------------------------------------------------------------------------------------------
    def build(self, date: str) -> None:
        # pass 1: titles and the section order, so that links between sections can be resolved
        for g in self.groups:
            for s in g["sources"]:
                self.part_title[s] = first_title(self.sources[s], posixpath.splitext(posixpath.basename(s))[0].replace("_", " ").title())
        # pass 2: assemble with placeholder text, compute heading slugs, then rewrite links properly
        for g in self.groups:
            parts = []
            for s in g["sources"]:
                body = self.sources[s]
                lines = body.split("\n")
                hs = headings(body)
                h1 = next((h for h in hs if h[1] == 1), None)
                if h1:
                    del lines[h1[0]]
                    while h1[0] < len(lines) and lines[h1[0]].strip() == "":
                        del lines[h1[0]]
                parts.append((s, "\n".join(lines).strip("\n")))
            g["_parts"] = parts
            skeleton = self._assemble(g, parts, date, rewrite=False)
            # slug table per part, derived from the skeleton (links are not part of headings)
            table = slugs_for(skeleton)
            cursor = 0
            for s, _ in parts:
                title = self.part_title[s]
                entries = []
                # heading titles of this part in order: section heading + the demoted body headings
                body_heads = [t for _, _, t in headings(demote("# x\n" + dict(parts)[s]))][1:]
                want = [title] + body_heads
                for w in want:
                    while cursor < len(table) and table[cursor][0] != w:
                        cursor += 1
                    if cursor < len(table):
                        entries.append(table[cursor])
                        cursor += 1
                self.index[s] = entries
                self.file_map[s] = (g["target"], entries[0][2] if entries else slug(title))
        for old, new in self.moves.items():
            self.file_map[old] = (new, None)
        for g in self.groups:
            self.merged_text[g["target"]] = self._assemble(g, g["_parts"], date, rewrite=True)

    def _assemble(self, g, parts, date: str, rewrite: bool) -> str:
        out = [f"# {g['title']}", "", f"> {NOTE.format(date=date, n=len(parts))}", "", "## Contents", ""]
        for s, _ in parts:
            anchor = self.file_map.get(s, ("", None))[1] or slug(self.part_title[s])
            out.append(f"- [{self.part_title[s]}](#{anchor}) — `{s}`")
        out.append("")
        for s, body in parts:
            text = self.rewrite(demote("# x\n" + body).split("\n", 1)[1], s, g["target"]) if rewrite else demote("# x\n" + body).split("\n", 1)[1]
            out += ["---", "", f"## {self.part_title[s]}", "", f"*Source: `{s}`*", "", text.strip("\n"), ""]
        return "\n".join(out).rstrip("\n") + "\n"

    # ---- link and mention rewriting ----------------------------------------------------------------------------
    def new_location(self, old: str) -> str:
        return self.file_map.get(old, (old, None))[0]

    def rewrite(self, text: str, old_path: str, new_path: str) -> str:
        old_dir, new_dir = posixpath.dirname(old_path), posixpath.dirname(new_path)

        def fix(m: re.Match) -> str:
            label, url, title = m.group(1), m.group(2), m.group(3)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) or url.startswith("/"):
                return m.group(0)
            path, _, frag = url.partition("#")
            if not path:  # in-document anchor
                if old_path in self.index and frag:
                    mapped = self._map_fragment(old_path, frag)
                    return f"[{label}](#{mapped}{title})"
                return m.group(0)
            target = posixpath.normpath(posixpath.join(old_dir, path))
            if target not in self.file_map:
                return m.group(0)
            new_target, h1_anchor = self.file_map[target]
            anchor = self._map_fragment(target, frag) if (frag and target in self.index) else (frag or h1_anchor or "")
            if target in self.part_title and label.strip("`") in (posixpath.basename(target), target, path):
                label = self.part_title[target]
            elif target in self.moves and label.strip("`") in (posixpath.basename(target), target, path):
                label = f"`{new_target}`" if label.startswith("`") else new_target
            if new_target == new_path:
                return f"[{label}](#{anchor}{title})" if anchor else m.group(0)
            rel = posixpath.relpath(new_target, new_dir or ".")
            return f"[{label}]({rel}{('#' + anchor) if anchor else ''}{title})"

        text = LINK.sub(fix, text)
        return self.mentions(text)

    def _map_fragment(self, old: str, frag: str) -> str:
        for _, base, final in self.index.get(old, []):
            if base == frag:
                return final
        return frag

    def mentions(self, text: str) -> str:
        pieces = re.split(r"(\]\([^)\s]+(?:\s+\"[^\"]*\")?\))", text)
        for i in range(0, len(pieces), 2):
            seg = pieces[i]
            for old, (new, _) in self.file_map.items():
                base = posixpath.basename(old)
                seg = re.sub(rf"(?<![\w.-])(?:(?:\.\./|\./|[\w.-]+/)*){re.escape(base)}(?![\w-])", new, seg)
            pieces[i] = seg
        return "".join(pieces)


# --------------------------------------------------------------------------------------------------------------
def link_status(root_files: dict[str, str]) -> tuple[set, set]:
    """(broken links, broken anchors) as sets of (label, url) over all markdown files."""
    names = set(root_files)
    dirs = {posixpath.dirname(f) for f in names} | {""}
    tables = {f: {s for _, _, s in slugs_for(t)} for f, t in root_files.items()}
    broken, broken_anchors = set(), set()
    for f, t in root_files.items():
        for m in LINK.finditer(t):
            url = m.group(2)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) or url.startswith("/"):
                continue
            path, _, frag = url.partition("#")
            target = f if not path else posixpath.normpath(posixpath.join(posixpath.dirname(f), path))
            is_dir = any(d == target.rstrip("/") or d.startswith(target.rstrip("/") + "/") for d in dirs)
            if path and target not in names and not is_dir and not os.path.exists(target):
                broken.add((m.group(1)[:40], url))
            elif frag and target in tables and frag not in tables[target]:
                broken_anchors.add((m.group(1)[:40], url))
    return broken, broken_anchors


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--branch", default="docs/consolidate-markdown")
    ap.add_argument("--yes", action="store_true")
    ap.add_argument("--drop-stale-reports", action="store_true")
    args = ap.parse_args()
    here = Path(__file__).resolve().parent
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True)
    if top.returncode:
        raise SystemExit("Not inside a git repository (run it from the repository, or place it inside).")
    root = Path(top.stdout.strip())
    files = tracked(root)
    md_before = [f for f in files if f.endswith(".md")]

    status = [ln for ln in git(root, "status", "--porcelain").split("\n") if ln.strip()
              and ln[3:].strip() not in ("consolidate_markdown.py",)]
    if status:
        print("The working tree has uncommitted changes; commit or stash them first:\n  " + "\n  ".join(status[:10]))
        return 1
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{args.branch}", check=False).strip():
        print(f"Branch {args.branch} already exists (use --branch).")
        return 1

    plan = Consolidation(root, files, args.drop_stale_reports)
    if not plan.groups and not plan.moves:
        print("Nothing to consolidate (already done?).")
        return 0
    hard = [p for p in plan.problems if "already exists" in p or "two groups" in p]
    if hard:
        print("Cannot continue:\n  " + "\n  ".join(hard))
        return 1
    date = datetime.date.today().isoformat()
    plan.build(date)

    print(f"Repository: {root}\n")
    print("MERGES")
    for g in plan.groups:
        print(f"  {g['target']}   <- {len(g['sources'])} files")
        for s in g["sources"]:
            print(f"        {s}")
    print("MOVES")
    for o, n in plan.moves.items():
        print(f"  {o} -> {n}")
    print("REMOVED")
    for d in plan.deletes:
        print(f"  {d}")
    for p in plan.problems:
        print(f"  note: {p}")
    removed = sum(len(g["sources"]) for g in plan.groups)
    print(f"\nMarkdown files: {len(md_before)} -> about {len(md_before) - removed + len(plan.groups) + 1 - sum(1 for d in plan.deletes if d.endswith('.md'))}"
          " (merged files + docs/README.md)")
    if not args.apply:
        print("\nDry run only. Nothing was changed. Re-run with --apply.")
        return 0
    if not args.yes and input(f"Create branch {args.branch} and consolidate? [y/N] ").strip().lower() != "y":
        print("Aborted.")
        return 1

    before_text = {f: read(root, f) for f in md_before}
    broken_before, anchors_before = link_status(before_text)

    git(root, "switch", "-q", "-c", args.branch)
    moved_or_merged = set(plan.file_map)
    final_text: dict[str, str] = {}
    # untouched markdown files: links and mentions pointing at merged/moved files
    for f in md_before:
        if f in moved_or_merged or f in plan.deletes:
            continue
        text = before_text[f]
        new = plan.rewrite(text, f, f)
        final_text[f] = new
        if new != text:
            fs(root, f).write_bytes(new.encode("utf-8"))
    for old, new in plan.moves.items():
        text = plan.rewrite(before_text[old], old, new)
        fs(root, new).parent.mkdir(parents=True, exist_ok=True)
        git(root, "mv", old, new)
        fs(root, new).write_bytes(text.encode("utf-8"))
        final_text[new] = text
    for target, text in plan.merged_text.items():
        fs(root, target).parent.mkdir(parents=True, exist_ok=True)
        fs(root, target).write_bytes(text.encode("utf-8"))
        final_text[target] = text
    doomed = [s for g in plan.groups for s in g["sources"]] + plan.deletes
    for i in range(0, len(doomed), 100):
        git(root, "rm", "-q", "-f", "--", *doomed[i:i + 100])

    # docs index
    index_lines = ["# Documentation index", "",
                   "Generated by `consolidate_markdown.py`. The repository `AGENTS.md` and `README.md` are the entry points; "
                   "everything below is reference material.", ""]
    all_md = sorted(f for f in set(tracked(root)) | set(final_text) if f.endswith(".md") and f.startswith("docs/") and f != "docs/README.md"
                    and fs(root, f).exists())
    current_dir = None
    for f in all_md:
        d = posixpath.dirname(f)
        if d != current_dir:
            index_lines += ["", f"### `{d}/`", ""]
            current_dir = d
        text = final_text.get(f) or read(root, f)
        index_lines.append(f"- [{first_title(text, posixpath.basename(f))}]({posixpath.relpath(f, 'docs')})")
    index_lines.append("")
    fs(root, "docs/README.md").write_bytes("\n".join(index_lines).encode("utf-8"))
    final_text["docs/README.md"] = "\n".join(index_lines)
    agents = fs(root, "AGENTS.md")
    if agents.exists():
        text = agents.read_bytes().decode("utf-8")
        marker = "## Archived JavaScript-era material\n"
        if marker in text and "docs/README.md" not in text:
            text = text.replace(marker, marker + "- `docs/README.md` — index of all documentation.\n", 1)
            agents.write_bytes(text.encode("utf-8"))
    git(root, "add", "-A")
    git(root, "-c", "user.name=consolidate-script", "-c", "user.email=consolidate-script@localhost", "commit", "-q", "-m",
        f"Consolidate markdown documentation ({len(md_before)} files -> fewer)") if not git(
        root, "config", "user.name", check=False).strip() else git(
        root, "commit", "-q", "-m", f"Consolidate markdown documentation ({len(md_before)} files -> fewer)")

    # ----------------------------------------------------------------------------------- checks
    print("\nCHECKS")
    after_files = tracked(root)
    after_text = {f: read(root, f) for f in after_files if f.endswith(".md")}
    print(f"  markdown files: {len(md_before)} -> {len(after_text)}")
    broken_after, anchors_after = link_status(after_text)
    new_broken = sorted(broken_after - broken_before)
    new_anchor = sorted(anchors_after - anchors_before)
    print(f"  links that did not resolve before: {len(broken_before)}; now: {len(broken_after)}; newly broken: {len(new_broken)}")
    for item in new_broken[:15]:
        print("     ", item)
    print(f"  #anchors that did not resolve before: {len(anchors_before)}; now: {len(anchors_after)}; newly broken: {len(new_anchor)}")
    for item in new_anchor[:15]:
        print("     ", item)
    lost = 0
    for g in plan.groups:
        merged = {ln.strip() for ln in after_text[g["target"]].split("\n")}
        for s in g["sources"]:
            expected = plan.rewrite(plan.sources[s], s, g["target"])
            for ln in expected.split("\n"):
                s_ln = ln.strip()
                if s_ln and not s_ln.startswith("#") and s_ln not in merged:
                    lost += 1
                    if lost <= 10:
                        print(f"      missing from {g['target']}: {s_ln[:90]}")
    print(f"  lossless merge: {lost} source lines missing from the merged files" + (" (OK)" if lost == 0 else "  <-- INVESTIGATE"))
    print(f"\nDone on branch {args.branch}. Review: git show --stat HEAD   Then: git push origin {args.branch}")
    return 0 if (not new_broken and not new_anchor and lost == 0) else 2


if __name__ == "__main__":
    sys.exit(main())
