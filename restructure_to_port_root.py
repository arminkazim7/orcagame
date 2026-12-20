#!/usr/bin/env python3
"""Make the Python/Pygame port the whole repository.

  1. MOVE      every agent file and information file into the port folder (ports/pygame/docs/...)
  2. REMOVE    the original JavaScript implementation (src/, the Node tests, index.html, the JS-only tool)
  3. PROMOTE   ports/pygame/* to the repository root and delete ports/
  4. FIX       paths, CI workflows, tests and documentation for the new layout

Usage (run from anywhere inside the repository):

    python restructure_to_port_root.py              # dry run: prints the plan, changes nothing
    python restructure_to_port_root.py --apply      # does it, on a NEW branch, in four commits

Options:
    --branch NAME    branch to create               (default: restructure/port-at-root)
    --tag NAME       tag for the last JS commit     (default: javascript-final)
    --no-verify      do not run the test suite before/after
    --yes            do not ask for confirmation

What it guarantees
  * Nothing is lost: the commit that still contains the JavaScript is tagged, and git history is preserved
    (files are moved with `git mv`, so `git log --follow` works).
  * It never touches your current branch: it creates a new one and stops before pushing.
  * It refuses to run with uncommitted changes, with a tag/branch name that already exists, or if the repository
    does not look like the expected layout (e.g. it has already been restructured).
  * If the Python test suite can be run, it is run before and after, and the set of failing tests is compared.
    The restructure must not change which tests fail (the one JavaScript-dependent test becomes a skip).

Read this before applying
  * Do it when no pull requests are open, or tell contributors to rebase: every path under ports/pygame/ changes.
  * Afterwards re-install the package in your environment:  python -m pip install -e ".[test]"
  * Push the tag as well as the branch:  git push origin <branch> <tag>
"""
from __future__ import annotations

import argparse
import hashlib
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

PORT = "ports/pygame"
JSREF = f"{PORT}/docs/js-reference"
STRAY_SCRIPTS = {
    "patch_agents_cleanup.py", "patch_editor_state.py", "patch_port_packages.py", "patch_editor_final.py",
    "patch_editor_review.py", "patch_agent_brief.py", "patch_editor_hotfix.py", "patch_atlas.py",
    "merge_editor_docs.py", "restructure_to_port_root.py",
}
TEXT_EXTS = {".svg", ".md", ".json", ".txt", ".py", ".mjs", ".js", ".yml", ".toml"}
CACHE_DIRS = {"__pycache__", ".pytest_cache", "build", "dist", ".venv", "venv"}

# --------------------------------------------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------------------------------------------


def run(root: Path, *args: str, check: bool = True, cwd: Path | None = None) -> str:
    result = subprocess.run(list(args), cwd=cwd or root, capture_output=True, text=True, encoding="utf-8")
    if check and result.returncode != 0:
        raise SystemExit(f"command failed: {' '.join(args)}\n{result.stdout}{result.stderr}")
    return result.stdout


def git(root: Path, *args: str, check: bool = True) -> str:
    return run(root, "git", *args, check=check)


def tracked(root: Path, *paths: str) -> list[str]:
    out = subprocess.run(["git", "ls-files", "-z", "--", *paths], cwd=root, capture_output=True).stdout
    return [p for p in out.decode("utf-8").split("\0") if p]


def fs(root: Path, rel: str) -> Path:
    return root.joinpath(*rel.split("/"))


def file_hash(path: Path) -> str:
    data = path.read_bytes()
    if path.suffix.lower() in TEXT_EXTS:
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def read_text(path: Path) -> tuple[str, str]:
    raw = path.read_bytes().decode("utf-8")
    return raw.replace("\r\n", "\n"), ("\r\n" if "\r\n" in raw else "\n")


def write_text(path: Path, text: str, newline: str = "\n") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace("\n", newline).encode("utf-8"))


def say(message: str = "") -> None:
    print(message, flush=True)


# --------------------------------------------------------------------------------------------------------------
# the plan
# --------------------------------------------------------------------------------------------------------------


class Plan:
    def __init__(self) -> None:
        self.moves: dict[str, str] = {}      # old path -> path inside ports/pygame (information files)
        self.delete: dict[str, str] = {}     # old path -> reason
        self.keep: list[str] = []            # stay where they are (root level)
        self.promote: list[str] = []         # everything under ports/pygame (stays inside until phase 3)
        self.unclassified: list[str] = []

    def final(self, old: str) -> str | None:
        """Final repository path of an old path (None when the file is deleted)."""
        if old in self.delete:
            return None
        path = self.moves.get(old, old)
        if path.startswith(PORT + "/"):
            path = path[len(PORT) + 1:]
        return path


def classify(root: Path, files: list[str]) -> Plan:
    plan = Plan()
    port_assets = {file_hash(fs(root, f)) for f in files if f.startswith(PORT + "/assets/")}
    for f in files:
        base = f.rsplit("/", 1)[-1]
        if base in STRAY_SCRIPTS:
            plan.delete[f] = "one-off patch script"
        elif f.startswith(PORT + "/"):
            plan.promote.append(f)
        elif f.startswith("docs/"):
            plan.moves[f] = f"{PORT}/{f}"
        elif f.startswith("project/"):
            plan.moves[f] = f"{PORT}/docs/{f}"
        elif f == "AGENTS.md":
            plan.moves[f] = f"{PORT}/docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md"
        elif f == "README.md":
            plan.moves[f] = f"{PORT}/docs/PLAYER_GUIDE.md"
        elif f in ("REPORT.md", "junit.xml", "report.json"):
            plan.moves[f] = f"{PORT}/docs/archive/root-test-reports/{f}"
        elif f.startswith("src/") and base in ("AGENTS.md", "README.md"):
            plan.moves[f] = f"{JSREF}/{f[len('src/'):]}"
        elif f == "tests/manual/README.md":
            plan.moves[f] = f"{JSREF}/tests/manual/README.md"
        elif f.startswith("src/assets/"):
            ext = os.path.splitext(f)[1].lower()
            if file_hash(fs(root, f)) in port_assets:
                plan.delete[f] = "identical copy exists in the port's assets"
            elif f.startswith("src/assets/templates/") and ext in (".svg", ".png"):
                plan.moves[f] = f"{JSREF}/assets/{f[len('src/assets/'):]}"
            else:
                plan.delete[f] = "JavaScript-only or derived asset (recoverable from the tag)"
        elif f.startswith(("src/", "tests/")) or f in ("index.html", "tools/export-puzzle-data-parity.mjs"):
            plan.delete[f] = "JavaScript implementation"
        elif f in ("tools/test_report.py", ".gitignore") or f.startswith(".github/"):
            plan.keep.append(f)
        else:
            plan.unclassified.append(f)
    return plan


# --------------------------------------------------------------------------------------------------------------
# verification helpers
# --------------------------------------------------------------------------------------------------------------


def can_run_tests() -> bool:
    probe = subprocess.run([sys.executable, "-c", "import pygame, pytest"], capture_output=True)
    return probe.returncode == 0


def run_suite(root: Path, cwd_rel: str) -> dict:
    """Run pytest without touching tracked report files; return counts and the set of failing test ids."""
    cwd = fs(root, cwd_rel) if cwd_rel else root
    handle, junit = tempfile.mkstemp(suffix=".xml")
    os.close(handle)
    env = dict(os.environ, SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-o", "addopts=",
           f"--junitxml={junit}", "--tb=no"]
    subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True, timeout=3000)
    try:
        suite = ET.parse(junit).getroot()
        suite = suite if suite.tag == "testsuite" else suite[0]
        failed = set()
        for case in suite.iter("testcase"):
            if case.find("failure") is not None or case.find("error") is not None:
                failed.add(f'{case.get("classname", "").split(".")[-1]}::{case.get("name", "")}')
        result = {"tests": int(suite.get("tests", 0)), "skipped": int(suite.get("skipped", 0)), "failed": failed}
    finally:
        os.unlink(junit)
    # the conftest may have rewritten tracked reports; put them back
    git(root, "checkout", "--", ".", check=False)
    return result


# --------------------------------------------------------------------------------------------------------------
# text edits for phase 4
# --------------------------------------------------------------------------------------------------------------

CODE_EDITS = {
    "conftest.py": [
        ('_REPORT_TOOL = Path(__file__).resolve().parents[2] / "tools" / "test_report.py"',
         '_REPORT_TOOL = Path(__file__).resolve().parent / "tools" / "test_report.py"'),
    ],
    "tests/test_puzzle_data_parity.py": [
        ('ROOT = Path(__file__).resolve().parents[3]\nPORT = ROOT / "ports" / "pygame" / "orca_game"',
         'ROOT = Path(__file__).resolve().parents[1]\nPORT = ROOT / "orca_game"'),
        ('def test_fixture_is_fresh_from_javascript_source() -> None:',
         '@pytest.mark.skipif(\n'
         '    not SOURCE_PATH.exists(),\n'
         '    reason="the JavaScript source was removed (tag javascript-final); "\n'
         '    "tests/fixtures/puzzle-data-parity.json is the frozen source contract",\n'
         ')\n'
         'def test_fixture_is_fresh_from_javascript_source() -> None:'),
    ],
    "tests/test_wp7_engine_hardening.py": [
        ('    root = Path(__file__).resolve().parents[3]\n    env = os.environ.copy()',
         '    root = Path(__file__).resolve().parents[1]\n    env = os.environ.copy()'),
    ],
}

MENTION_RULES = [
    (r"`ports/pygame/?`", "the repository root"),
    (r"(?<![\w./-])ports/pygame/", ""),
    (r"(?<![\w./-])ports/pygame\b", "."),
    (r"(?<![\w./-])project/", "docs/project/"),
    (r"(?<![\w./-])src/AGENTS\.md", "docs/js-reference/AGENTS.md"),
    (r"(?<![\w./-])src/(assets|audio|enemies|engine|input|player|progression|save|ui|worlds)/AGENTS\.md",
     r"docs/js-reference/\1/AGENTS.md"),
]

LINK = re.compile(r'\[((?:[^\[\]]|\[[^\]]*\])*)\]\(([^)\s]+)((?:\s+"[^"]*")?)\)')


def transform_workflow(text: str) -> str:
    t = text.replace("\r\n", "\n")
    # path filters that only existed for the JavaScript fixture export
    t = re.sub(r'(?m)^\s*- "(?:src/[^"]+|tools/export-puzzle-data-parity\.mjs)"\n', "", t)
    t = remove_steps(t, ("actions/setup-node", "export-puzzle-data-parity"))
    t = re.sub(r"(?m)^\s+defaults:\n\s+run:\n\s+working-directory: ports/pygame\n", "", t)
    t = re.sub(r"(?m)^\s+working-directory: ports/pygame\s*\n", "", t)
    t = t.replace('"ports/pygame/**"', '"**"')
    t = re.sub(r"ports/pygame(\[[a-z]+\])", r".\1", t)
    t = t.replace("ports/pygame/", "")
    t = re.sub(r"ports/pygame\b", ".", t)
    return t


def remove_steps(text: str, markers: tuple[str, ...]) -> str:
    lines = text.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        match = re.match(r"^(\s*)- ", lines[i])
        if match:
            indent = len(match.group(1))
            j = i + 1
            while j < len(lines):
                nxt = lines[j]
                if nxt.strip() and (len(nxt) - len(nxt.lstrip())) <= indent:
                    break
                j += 1
            block = "\n".join(lines[i:j])
            if any(m in block for m in markers):
                i = j
                continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


def extract_section(text: str, heading: str) -> str | None:
    match = re.search(rf"(?m)^{re.escape(heading)}.*\n", text)
    if not match:
        return None
    rest = text[match.end():]
    nxt = re.search(r"(?m)^## ", rest)
    return rest[: nxt.start()] if nxt else rest


def add_banner(path: Path, banner: str) -> None:
    text, nl = read_text(path)
    lines = text.split("\n")
    if lines and lines[0].startswith("#"):
        lines[1:1] = ["", banner, ""]
    else:
        lines[0:0] = [banner, ""]
    write_text(path, "\n".join(lines), nl)


# --------------------------------------------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description="Make the Python/Pygame port the whole repository.")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--branch", default="restructure/port-at-root")
    ap.add_argument("--tag", default="javascript-final")
    ap.add_argument("--no-verify", action="store_true")
    ap.add_argument("--yes", action="store_true")
    args = ap.parse_args()

    here = Path(__file__).resolve().parent
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=here, capture_output=True, text=True)
    if top.returncode != 0:
        top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode != 0:
        raise SystemExit("Not inside a git repository.")
    root = Path(top.stdout.strip())

    # ---------------------------------------------------------------- preflight
    problems: list[str] = []
    if not fs(root, f"{PORT}/orca_game").is_dir():
        problems.append(f"{PORT}/orca_game not found: the repository is not in the expected layout "
                        "(already restructured?)")
    if not fs(root, "src").is_dir():
        problems.append("src/ not found: the JavaScript implementation seems to be removed already")
    status = [ln for ln in git(root, "status", "--porcelain").split("\n") if ln.strip()]
    status = [ln for ln in status if ln[3:].strip().split("/")[-1] not in STRAY_SCRIPTS]
    if status:
        problems.append("the working tree has uncommitted changes:\n    " + "\n    ".join(status[:12]))
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/tags/{args.tag}", check=False).strip():
        problems.append(f"tag {args.tag} already exists (use --tag)")
    if git(root, "rev-parse", "--verify", "--quiet", f"refs/heads/{args.branch}", check=False).strip():
        problems.append(f"branch {args.branch} already exists (use --branch)")
    if problems:
        say("Cannot continue:")
        for p in problems:
            say("  - " + p)
        return 1

    files = tracked(root)
    plan = classify(root, files)
    if plan.unclassified:
        say("These tracked files do not fit any rule; refusing to guess:")
        for f in plan.unclassified:
            say("  - " + f)
        say("Add a rule to classify() or move/remove them first.")
        return 1

    # code edits must still match (checked now, applied in phase 4)
    stale: list[str] = []
    for rel, edits in CODE_EDITS.items():
        path = fs(root, f"{PORT}/{rel}")
        text = read_text(path)[0] if path.exists() else ""
        for old, new in edits:
            if text.count(old) != 1 and new not in text:
                stale.append(f"{rel}: expected anchor not found:  {old.splitlines()[0][:80]}")
    if stale:
        say("The code changed since this script was written; these anchors no longer match:")
        for s in stale:
            say("  - " + s)
        return 1

    head = git(root, "rev-parse", "HEAD").strip()
    branch_now = git(root, "rev-parse", "--abbrev-ref", "HEAD").strip()

    say(f"Repository: {root}")
    say(f"Current branch: {branch_now}   HEAD: {head[:10]}")
    say("")
    say("PLAN")
    say(f"  1. MOVE into {PORT}/ ............... {len(plan.moves)} information files")
    groups: dict[str, int] = {}
    for src_path, dst in plan.moves.items():
        key = dst[len(PORT) + 1:].split("/")[0] if dst.startswith(PORT + "/") else dst
        key = "docs/" + dst[len(PORT) + 1:].split("/")[1] if key == "docs" and dst.count("/") > 3 else key
        groups[key] = groups.get(key, 0) + 1
    for key, count in sorted(groups.items()):
        say(f"       {key:<28} {count:>4} files")
    by_reason: dict[str, int] = {}
    for reason in plan.delete.values():
        by_reason[reason] = by_reason.get(reason, 0) + 1
    say(f"  2. REMOVE ........................ {len(plan.delete)} files")
    for reason, count in sorted(by_reason.items(), key=lambda kv: -kv[1]):
        say(f"       {count:>4}  {reason}")
    say(f"  3. PROMOTE {PORT}/* to the root ... {len(plan.promote)} files; ports/ is deleted")
    say("  4. FIX  conftest.py, 2 tests, the CI workflows (node-tests.yml is deleted), all markdown links/paths,")
    say("          merge the useful root AGENTS.md rules into AGENTS.md, add docs/js-reference/README.md")
    say(f"  Tag {args.tag} -> {head[:10]} (the last commit with the JavaScript);  branch {args.branch}")
    say("")

    if not args.apply:
        say("Dry run only. Nothing was changed. Re-run with --apply to perform it.")
        return 0

    if not args.yes:
        answer = input(f"Create branch {args.branch} and restructure the repository? [y/N] ").strip().lower()
        if answer != "y":
            say("Aborted.")
            return 1

    identity = []
    if not git(root, "config", "user.name", check=False).strip():
        identity = ["-c", "user.name=restructure-script", "-c", "user.email=restructure-script@localhost"]

    def commit(message: str) -> None:
        git(root, *identity, "commit", "-q", "-m", message)

    verify = (not args.no_verify) and can_run_tests()
    baseline = None
    if verify:
        say("Running the test suite BEFORE (this takes a while)...")
        baseline = run_suite(root, PORT)
        say(f"  before: {baseline['tests']} tests, {len(baseline['failed'])} failing, {baseline['skipped']} skipped")
    elif not args.no_verify:
        say("pygame/pytest are not importable in this Python: skipping the before/after test comparison.")

    # ------------------------------------------------------------ tag + branch
    git(root, "tag", "-a", args.tag, "-m",
        f"Last commit that contains the original JavaScript implementation ({head[:10]}).", head)
    git(root, "switch", "-q", "-c", args.branch)
    old_files = set(files)

    # ------------------------------------------------------------ phase 1: move information into the port
    say("Phase 1/4: moving agent and information files into the port folder...")
    for src_path, dst in sorted(plan.moves.items()):
        fs(root, dst).parent.mkdir(parents=True, exist_ok=True)
        git(root, "mv", src_path, dst)
    commit("Move agent and information files into the Pygame port folder")

    # ------------------------------------------------------------ phase 2: remove the JavaScript
    say("Phase 2/4: removing the original JavaScript implementation...")
    doomed = sorted(plan.delete)
    for i in range(0, len(doomed), 150):
        git(root, "rm", "-q", "-f", "--", *doomed[i:i + 150])
    for leftover in ("src", "tests", "docs", "project"):
        if fs(root, leftover).is_dir() and not tracked(root, leftover):
            shutil.rmtree(fs(root, leftover), ignore_errors=True)
    commit("Remove the original JavaScript implementation (kept at tag " + args.tag + ")")

    # ------------------------------------------------------------ phase 3: promote the port
    say("Phase 3/4: promoting the port folder to the repository root...")
    entries = sorted({f[len(PORT) + 1:].split("/")[0] for f in tracked(root, PORT)})
    root_ignore = fs(root, ".gitignore")
    merged = []
    for source in (root_ignore, fs(root, f"{PORT}/.gitignore")):
        if source.exists():
            for line in read_text(source)[0].split("\n"):
                if line not in merged or not line.strip():
                    merged.append(line)
    for entry in entries:
        if entry == ".gitignore":
            continue
        if fs(root, entry).exists():
            raise SystemExit(f"cannot promote {entry}: it already exists at the repository root")
        git(root, "mv", f"{PORT}/{entry}", entry)
    if fs(root, f"{PORT}/.gitignore").exists():
        git(root, "rm", "-q", "-f", f"{PORT}/.gitignore")
    write_text(root_ignore, "\n".join(merged).rstrip("\n") + "\n")
    git(root, "add", ".gitignore")
    leftovers = fs(root, PORT)
    if leftovers.is_dir():
        for item in sorted(leftovers.iterdir()):
            if item.name in CACHE_DIRS or item.name.endswith(".egg-info"):
                continue
            target = root / item.name
            if not target.exists():
                shutil.move(str(item), str(target))
                say(f"  moved untracked local item {item.name} to the root")
    if fs(root, "ports").is_dir():
        shutil.rmtree(fs(root, "ports"), ignore_errors=True)
    commit("Promote the Pygame port to the repository root")

    # ------------------------------------------------------------ phase 4: fix up
    say("Phase 4/4: updating code paths, CI and documentation...")
    for rel, edits in CODE_EDITS.items():
        path = fs(root, rel)
        text, nl = read_text(path)
        for old, new in edits:
            if new not in text:
                if text.count(old) != 1:
                    raise SystemExit(f"{rel}: anchor not found while editing; the branch is left for manual repair")
                text = text.replace(old, new)
        write_text(path, text, nl)

    wf_dir = fs(root, ".github/workflows")
    if (wf_dir / "node-tests.yml").exists():
        git(root, "rm", "-q", "-f", ".github/workflows/node-tests.yml")
    try:
        import yaml
    except ImportError:
        yaml = None
    for wf in sorted(wf_dir.glob("*.yml")):
        text = wf.read_bytes().decode("utf-8")
        new_text = transform_workflow(text)
        if yaml is not None:
            yaml.safe_load(new_text)  # must still parse
        wf.write_bytes(new_text.encode("utf-8"))

    # markdown: links first (needs the old layout), then plain mentions
    final_files = tracked(root)
    final_set = set(final_files)
    final2old = {}
    for old in old_files:
        fin = plan.final(old)
        if fin:
            final2old[fin] = old
    old_dirs = {posixpath.dirname(f) for f in old_files}
    rewritten = dead = 0
    regressions: list[str] = []

    def old_exists(path: str) -> bool:
        return path in old_files or any(d == path or d.startswith(path + "/") for d in old_dirs)

    def map_dir(old_dir: str) -> str | None:
        for f in sorted(old_files):
            if f.startswith(old_dir + "/"):
                fin = plan.final(f)
                if fin and fin.endswith(f[len(old_dir):]):
                    return fin[: len(fin) - len(f) + len(old_dir)]
        return None

    md_files = [f for f in final_files if f.endswith(".md")]
    for fin in md_files:
        old = final2old.get(fin)
        if not old:
            continue
        text, nl = read_text(fs(root, fin))
        old_dir = posixpath.dirname(old)
        new_dir = posixpath.dirname(fin)

        def fix(m: re.Match) -> str:
            nonlocal rewritten, dead
            label, url, title = m.group(1), m.group(2), m.group(3)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) or url.startswith(("#", "/")):
                return m.group(0)
            path, _, frag = url.partition("#")
            if not path:
                return m.group(0)
            old_target = posixpath.normpath(posixpath.join(old_dir, path))
            if not old_exists(old_target):
                return m.group(0)  # was already broken
            new_target = plan.final(old_target) if old_target in old_files else map_dir(old_target)
            if new_target is None:
                dead += 1
                shown = f"`{old_target}`" if label.strip("`") in (path, old_target) else f"{label} (`{old_target}`, archived)"
                return shown
            rel = posixpath.relpath(new_target, new_dir or ".")
            if path.endswith("/") and not rel.endswith("/"):
                rel += "/"
            result = f"[{label}]({rel}{('#' + frag) if frag else ''}{title})"
            if result != m.group(0):
                rewritten += 1
            return result

        text = LINK.sub(fix, text)
        write_text(fs(root, fin), text, nl)

    # AGENTS.md: reference note, intro sentences, merged repository-wide rules, archive section
    agents = fs(root, "AGENTS.md")
    legacy = fs(root, "docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md")
    text, nl = read_text(agents)
    for old, new in [
        ("Scope: everything under `ports/pygame/`. The root `AGENTS.md` rules still apply (code wins over docs, never claim an unrun test passed, small commits).",
         "Scope: the whole repository (the Python/Pygame port). The repository-wide rules are in *Repository-wide agent rules* at the end of this file (code wins over docs, never claim an unrun test passed, small commits)."),
        ("The JavaScript game in `src/` is the **behavioural reference**: its requirements live in `src/AGENTS.md` and `src/<module>/AGENTS.md`.",
         f"The original JavaScript game (removed from `main`; tag `{args.tag}`) is the **behavioural reference**: its requirements are archived in `docs/js-reference/AGENTS.md` and `docs/js-reference/<module>/AGENTS.md`."),
        ("When the port and `src/` disagree, `src/` is right", f"When the port and the archived JavaScript source (`src/`, tag `{args.tag}`) disagree, the JavaScript is right"),
        ("CI regenerates the source fixture on every relevant port or JS data change.",
         "The fixture is frozen: the JavaScript source was removed and CI no longer regenerates it (see PP-5)."),
    ]:
        text = text.replace(old, new, 1)
    first_nl = text.find("\n")
    note = (f"> **Repository layout.** The Python/Pygame port is the whole repository. The original JavaScript implementation was "
            f"removed from `main`; the last commit containing it is tagged `{args.tag}` ({head[:10]}). Wherever this file mentions "
            f"`src/...` it means that path at the tag (`git show {args.tag}:src/...`). Archived JavaScript-era material is described in "
            f"[docs/js-reference/README.md](docs/js-reference/README.md).")
    text = text[: first_nl + 1] + "\n" + note + "\n" + text[first_nl + 1:]
    pp5 = re.search(r"(?m)^### PP-5 .*\n", text)
    if pp5:
        text = text[: pp5.end()] + (
            "\n> **After the JavaScript removal.** `tests/fixtures/puzzle-data-parity.json` is the frozen source contract. "
            "`test_fixture_is_fresh_from_javascript_source` is skipped because the source no longer exists, and CI no longer "
            "regenerates the fixture. To refresh it, regenerate from the tag (see `docs/js-reference/README.md`).\n") + text[pp5.end():]

    if legacy.exists():
        old_root_text = read_text(legacy)[0]
        rules = extract_section(old_root_text, "## 3. Non-negotiable rules") or ""
        kept_rules = [ln for ln in rules.split("\n") if re.match(r"^(1|2|3|5|9)\. ", ln)]
        workflow = (extract_section(old_root_text, "## 9. Workflow") or "").strip("\n")
        handoff = (extract_section(old_root_text, "## 10. Handoff report") or "").strip("\n")
        port_wf = (extract_section(old_root_text, "## 12. Python/Pygame port agent workflow") or "").strip("\n")
        port_wf = re.sub(r"^When a task concerns the Python port.*?port agent workflow\.|^When a task concerns the Python port[^\n]*",
                         "The sections above are the detailed implementation contract for the Pygame CE/Pygbag port; this section defines the required incremental agent workflow.",
                         port_wf, count=1, flags=re.S)
        port_wf = re.sub(r"(?m)^### 12\.(\d) ", r"#### \1. ", port_wf)
        block = ["## Repository-wide agent rules",
                 "Carried over from the former root `AGENTS.md`. Its JavaScript-era sections (commands, code map, event bus, build) are archived in "
                 "[docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md](docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md).", "",
                 "### Non-negotiable rules", *kept_rules, "", "### Workflow", workflow, "",
                 "### Handoff report (end of every task)", handoff, "", "### Port agent workflow (small, verifiable steps)", port_wf, ""]
        marker = re.search(r"(?m)^## Other documents\n", text)
        text_block = "\n".join(block) + "\n"
        text = (text[: marker.start()] + text_block + "\n" + text[marker.start():]) if marker else (text.rstrip("\n") + "\n\n" + text_block)
    text = text.rstrip("\n") + (
        "\n\n## Archived JavaScript-era material\n"
        "- `docs/js-reference/` — the JavaScript requirement files (`AGENTS.md` per module), art templates and manual-test notes; start at its README.\n"
        "- `docs/PLAYER_GUIDE.md` — the player guide written for the JavaScript release (controls, levels, enemies).\n"
        "- `docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md` — the former root agent instructions.\n"
        "- `docs/project/` — former project documents (acceptance checklist, architecture, agent handoffs, deployment files for the JavaScript site).\n"
        "- `docs/level-design/` and the other files in `docs/` — design documents.\n"
        "- `docs/archive/root-test-reports/` — stale test reports that were stored at the old repository root.\n")
    write_text(agents, text, nl)

    # plain-text mentions in every markdown file
    for fin in md_files:
        path = fs(root, fin)
        text, nl = read_text(path)
        original = text
        for pattern, repl in MENTION_RULES:
            text = re.sub(pattern, repl, text)
        if text != original:
            write_text(path, text, nl)

    # new / adjusted documents
    ref = fs(root, "docs/js-reference/README.md")
    write_text(ref, f"""# JavaScript reference (archived)

The original JavaScript implementation of Orca Adventure was removed from `main` when the Python/Pygame port became the
whole repository.

- **Last commit that contains it:** `{head}` — tag **`{args.tag}`**.
- **Browse it:** `git show {args.tag}:src/worlds/puzzle-data.js`, or check it out next to this repository:
  `git worktree add ../orca-js {args.tag}`.
- **Paths in these documents** such as `src/worlds/puzzle-data.js` refer to that tag.

## What is archived here
- `AGENTS.md` and `<module>/AGENTS.md` — the per-module requirement files of the JavaScript game (the behavioural reference).
- `assets/` — the art template guides and notes; `tests/manual/README.md` — notes for the old manual browser checks.
- Other documents moved from the old root: `../PLAYER_GUIDE.md`, `../legacy/`, `../project/` (the deployment files there
  describe the JavaScript site and are historical; `PROJECT_STRUCTURE.txt` describes the old layout), `../level-design/`.

## Regenerating the puzzle-data parity fixture
`tests/fixtures/puzzle-data-parity.json` was produced by `tools/export-puzzle-data-parity.mjs` from the JavaScript source.
It is now a frozen contract. To refresh it deliberately:

```bash
git worktree add ../orca-js {args.tag}
cd ../orca-js
node --experimental-default-type=module tools/export-puzzle-data-parity.mjs > ../<this repo>/tests/fixtures/puzzle-data-parity.json
```

Removed together with the JavaScript: the Node test suite, the browser build, `index.html` and the `node-tests.yml` workflow.
""")
    banner_js = (f"> **Archived (JavaScript era).** Paths such as `src/...` refer to tag `{args.tag}`. "
                 "The Python/Pygame port is the current implementation; see the repository `AGENTS.md`.")
    for path, text_banner in [
        (fs(root, "docs/js-reference/AGENTS.md"), banner_js),
        (fs(root, "docs/legacy/ROOT_AGENTS_JAVASCRIPT_ERA.md"), banner_js + " Only the repository-wide rules were carried into `AGENTS.md`."),
        (fs(root, "docs/PLAYER_GUIDE.md"),
         "> **Written for the JavaScript release.** The controls, levels and enemies apply to the port as well; "
         "the 'Start playing' and 'Developer guide' parts describe tooling that was removed. See `README.md` for how to run the current game."),
    ]:
        if path.exists():
            add_banner(path, text_banner)
    readme = fs(root, "README.md")
    if readme.exists():
        add_banner(readme, "> Player guide: [docs/PLAYER_GUIDE.md](docs/PLAYER_GUIDE.md) (written for the JavaScript release). "
                           "The JavaScript implementation was removed; see [docs/js-reference/README.md](docs/js-reference/README.md).")

    git(root, "add", "-A")
    commit("Update paths, CI workflows, tests and documentation for the new repository layout")

    # ------------------------------------------------------------ checks
    say("")
    say("CHECKS")
    final_files = tracked(root)
    final_set = set(final_files)
    broken: list[str] = []
    for fin in final_files:
        if not fin.endswith(".md"):
            continue
        text, _ = read_text(fs(root, fin))
        for m in LINK.finditer(text):
            url = m.group(2)
            if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", url) or url.startswith(("#", "/")):
                continue
            target = posixpath.normpath(posixpath.join(posixpath.dirname(fin), url.partition("#")[0])) if url.partition("#")[0] else None
            if target and target not in final_set and not any(f.startswith(target.rstrip("/") + "/") for f in final_set):
                broken.append(f"{fin} -> {url}")
    say(f"  markdown links rewritten: {rewritten};  links to removed JavaScript turned into plain text: {dead}")
    say(f"  links that do not resolve now: {len(broken)}" + ("  (first ones below)" if broken else ""))
    for item in broken[:15]:
        say("     " + item)
    left = [f for f in final_files if f.endswith((".yml", ".yaml")) and "ports/" in fs(root, f).read_text(encoding="utf-8")]
    say(f"  workflow files still mentioning ports/: {len(left)}")
    say(f"  top level now: {', '.join(sorted(p.name for p in root.iterdir() if p.name != '.git'))}")

    exit_code = 0
    if verify and baseline is not None:
        say("Running the test suite AFTER...")
        after = run_suite(root, "")
        say(f"  after:  {after['tests']} tests, {len(after['failed'])} failing, {after['skipped']} skipped")
        newly = sorted(after["failed"] - baseline["failed"])
        fixed = sorted(baseline["failed"] - after["failed"])
        if newly:
            exit_code = 2
            say("  NEWLY FAILING tests (do not merge until explained):")
            for item in newly[:30]:
                say("     " + item)
        else:
            say("  no test fails that did not already fail before the restructure.")
        if fixed:
            say(f"  tests that failed before and pass now: {len(fixed)}")
        if after["tests"] != baseline["tests"]:
            say(f"  note: collected test count changed ({baseline['tests']} -> {after['tests']})")

    say("")
    say(f"Done on branch {args.branch}. Review with:  git log --stat --follow -5   and   git diff {head[:10]} --stat")
    say(f"Then:  git push origin {args.branch} {args.tag}   and open a pull request.")
    say('Re-install in your environment:  python -m pip install -e ".[test]"')
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
