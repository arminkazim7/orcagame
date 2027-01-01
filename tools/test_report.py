#!/usr/bin/env python3
"""Requirements: OG-TOOL-004."""

"""Turn JUnit XML test results into an agent-friendly summary.

Usage: python3 tools/test_report.py <junit.xml|directory> [...] [--out DIR] [--title TEXT]

Writes ``REPORT.md`` (short, failure-first) and ``report.json`` (machine readable)
next to the XML (or into ``--out``). Standard library only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

MAX_DETAIL_CHARS = 2400
# Node's JUnit reporter has no per-case file attribute, so recover it from the stack trace.
_STACK_FILE = re.compile(r"((?:tests|src)/[\w./-]+\.(?:test\.)?m?js):(\d+)")


def _collect(paths: list[Path]) -> list[Path]:
    files: list[Path] = []
    for path in paths:
        files.extend(sorted(path.rglob("*.xml")) if path.is_dir() else [path])
    return [file for file in files if file.name != "REPORT.xml"]


def _commit_info() -> dict:
    """Identify the exact checkout that produced this report."""
    repo_root = Path(__file__).resolve().parents[1]
    sha = os.environ.get("GITHUB_SHA", "").strip()
    if not sha:
        try:
            sha = subprocess.run(
                ["git", "rev-parse", "HEAD"], cwd=repo_root, check=True,
                capture_output=True, text=True,
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            sha = ""

    branch = os.environ.get("GITHUB_REF_NAME", "").strip()
    if not branch:
        try:
            branch = subprocess.run(
                ["git", "branch", "--show-current"], cwd=repo_root, check=True,
                capture_output=True, text=True,
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            branch = ""

    subject = ""
    if sha:
        try:
            subject = subprocess.run(
                ["git", "show", "-s", "--format=%s", sha], cwd=repo_root,
                check=True, capture_output=True, text=True,
            ).stdout.strip()
        except (OSError, subprocess.CalledProcessError):
            # GITHUB_SHA is still authoritative if commit objects are unavailable.
            pass

    return {
        "sha": sha or None,
        "short_sha": sha[:12] if sha else None,
        "branch": branch or None,
        "subject": subject or None,
    }


def parse(files: list[Path]) -> dict:
    cases: list[dict] = []
    for file in files:
        try:
            root = ET.parse(file).getroot()
        except (ET.ParseError, OSError) as error:
            cases.append({"suite": str(file), "name": "<unreadable report>", "status": "error",
                          "message": str(error), "detail": "", "time": 0.0, "file": str(file)})
            continue
        for case in root.iter("testcase"):
            status, message, detail = "passed", "", ""
            for tag, label in (("failure", "failed"), ("error", "error"), ("skipped", "skipped")):
                node = case.find(tag)
                if node is not None:
                    status, message = label, (node.get("message") or "").strip()
                    detail = (node.text or "").strip()
                    break
            located = _STACK_FILE.search(detail)
            cases.append({
                "wrapper": status == "failed" and (case.get("name") or "").endswith((".test.js", ".test.mjs")),
                "location": f"{located.group(1)}:{located.group(2)}" if located else "",
                "suite": case.get("classname") or "",
                "name": case.get("name") or "",
                "file": case.get("file") or case.get("classname") or "",
                "status": status,
                "message": message,
                "detail": detail[:MAX_DETAIL_CHARS],
                "time": float(case.get("time") or 0.0),
            })
    counts = {key: sum(c["status"] == key for c in cases) for key in ("passed", "failed", "error", "skipped")}
    return {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "commit": _commit_info(), "total": len(cases), **counts, "cases": cases}


def render_markdown(report: dict, title: str) -> str:
    commit = report.get("commit") or {}
    commit_line = f"- Commit: `{commit.get('sha') or 'unknown'}`"
    if commit.get("branch"):
        commit_line += f" (`{commit['branch']}`)"
    lines = [f"# {title}", "",
             f"- Generated: {report['generated']}",
             commit_line,
             f"- Commit subject: {commit.get('subject') or 'unknown'}",
             f"- Total: {report['total']}  ·  passed {report['passed']}  ·  failed {report['failed']}"
             f"  ·  errors {report['error']}  ·  skipped {report['skipped']}",
             f"- Result: **{'PASS' if not (report['failed'] or report['error']) else 'FAIL'}**", ""]
    bad = [c for c in report["cases"] if c["status"] in ("failed", "error") and not c.get("wrapper")]
    files = [c["name"] for c in report["cases"] if c.get("wrapper")]
    if files:
        lines += [f"## Test files with failures ({len(files)})", ""] + [f"- `{name}`" for name in files] + [""]
    if bad:
        lines += [f"## Failures ({len(bad)})", ""]
        for case in bad:
            lines += [f"### {case['status'].upper()}: {case['suite']} :: {case['name']}", "",
                      f"- Where: `{case['location'] or case['file']}`"]
            if case["message"]:
                lines.append(f"- Message: {case['message'].splitlines()[0][:300]}")
            if case["detail"]:
                lines += ["", "```", case["detail"], "```"]
            lines.append("")
    slow = sorted(report["cases"], key=lambda c: c["time"], reverse=True)[:5]
    if slow and slow[0]["time"] > 0:
        lines += ["## Slowest tests", ""] + [f"- {c['time']:.2f}s  {c['suite']} :: {c['name']}" for c in slow] + [""]
    skipped = [c for c in report["cases"] if c["status"] == "skipped"]
    if skipped:
        lines += [f"## Skipped ({len(skipped)})", ""] + [f"- {c['suite']} :: {c['name']}" for c in skipped[:40]] + [""]
    return "\n".join(lines) + "\n"


def write_reports(inputs: list[Path], out: Path | None = None, title: str = "Test report") -> dict:
    files = _collect(inputs)
    report = parse(files)
    target = out or (inputs[0] if inputs[0].is_dir() else inputs[0].parent)
    target.mkdir(parents=True, exist_ok=True)
    (target / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (target / "REPORT.md").write_text(render_markdown(report, title), encoding="utf-8")
    return report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--title", default="Test report")
    args = parser.parse_args(argv)
    report = write_reports(args.inputs, args.out, args.title)
    print(f"Test report: {report['passed']}/{report['total']} passed, {report['failed'] + report['error']} failing "
          f"-> {((args.out or (args.inputs[0] if args.inputs[0].is_dir() else args.inputs[0].parent)) / 'REPORT.md').as_posix()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
