#!/usr/bin/env python3
"""Fail PRs when changed Python files are not linked to owning feature requirements.

Requirements: OG-TOOL-006.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import subprocess
import sys
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENT_ID = re.compile(r"\bOG-[A-Z0-9-]+-\d{3}\b")
HEADER_LINES = 60

BASE_REQUIREMENT_DOCS = (
    "AGENTS.md",
    "docs/project/REQUIREMENTS_FIRST_DEVELOPMENT.md",
    "orca_game/REQUIREMENTS.md",
    "orca_game/PERSISTENCE_REQUIREMENTS.md",
    "orca_game/editor/AGENTS.md",
    "orca_game/bonus/AGENTS.md",
    "tests/REQUIREMENTS.md",
    "tools/REQUIREMENTS.md",
    "assets/REQUIREMENTS.md",
    ".github/REQUIREMENTS.md",
    "docs/REQUIREMENTS.md",
)


def requirement_documents(root: Path = ROOT) -> dict[str, str]:
    """Load normative documents and authored level-design references."""
    paths = [root / item for item in BASE_REQUIREMENT_DOCS]
    level_design = root / "docs" / "level-design"
    if level_design.is_dir():
        paths.extend(sorted(level_design.glob("*.md")))
    return {
        path.relative_to(root).as_posix(): path.read_text(encoding="utf-8")
        for path in paths
        if path.is_file()
    }


def changed_python_paths(base: str, head: str = "HEAD", root: Path = ROOT) -> list[str]:
    """Return added/modified/renamed Python paths in the base...head diff."""
    result = subprocess.run(
        [
            "git", "diff", "--name-only", "--diff-filter=ACMRT",
            f"{base}...{head}",
        ],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
    )
    return sorted(
        path.strip()
        for path in result.stdout.splitlines()
        if path.strip().endswith(".py")
    )


def owner_document(path: str) -> str | None:
    """Return the document that owns this Python artifact's requirement."""
    if path == "main.py":
        return "AGENTS.md"
    if path == "conftest.py":
        return "tests/REQUIREMENTS.md"
    if path == "review_004_orca_game_world_map.py":
        return "tools/REQUIREMENTS.md"
    if path.startswith("orca_game/editor/"):
        return "orca_game/editor/AGENTS.md"
    if path.startswith("orca_game/bonus/") or path == "orca_game/bonus_runtime.py":
        return "orca_game/bonus/AGENTS.md"
    if path.startswith("orca_game/"):
        persistence = {
            "orca_game/save_data.py",
            "orca_game/resume_data.py",
            "orca_game/save_transfer.py",
            "orca_game/import_transaction.py",
            "orca_game/javascript_live_import.py",
        }
        return (
            "orca_game/PERSISTENCE_REQUIREMENTS.md"
            if path in persistence else "orca_game/REQUIREMENTS.md"
        )
    if path.startswith("tests/"):
        return "tests/REQUIREMENTS.md"
    if path.startswith("tools/"):
        return "tools/REQUIREMENTS.md"
    if path.startswith("assets/"):
        return "assets/REQUIREMENTS.md"
    if path.startswith(".github/"):
        return ".github/REQUIREMENTS.md"
    return "docs/REQUIREMENTS.md"


def validate_python_file(
    path: str,
    documents: dict[str, str],
    root: Path = ROOT,
) -> list[str]:
    """Validate header requirement IDs against the owning normative document."""
    full_path = root / path
    if not full_path.is_file():
        return []
    text = full_path.read_text(encoding="utf-8")
    header = "\n".join(text.splitlines()[:HEADER_LINES])
    ids = sorted(set(REQUIREMENT_ID.findall(header)))
    errors: list[str] = []
    owner = owner_document(path)
    owner_text = documents.get(owner or "", "")

    if not ids:
        return [f"{path}: add a feature-level Requirements: ID reference in the first {HEADER_LINES} lines"]
    if owner is None or not owner_text:
        errors.append(f"{path}: owning requirement document is missing ({owner})")

    if path.startswith("tests/"):
        if f"`{path}`" not in owner_text:
            errors.append(f"{path}: add a per-file ownership row to tests/REQUIREMENTS.md")
        feature_ids = [item for item in ids if "-MOD-" not in item]
        if not feature_ids:
            errors.append(f"{path}: add at least one feature/tool/asset requirement ID; a module locator is not enough")
    else:
        owner_ids = set(REQUIREMENT_ID.findall(owner_text))
        missing_from_owner = [item for item in ids if item not in owner_ids]
        if missing_from_owner:
            errors.append(
                f"{path}: requirement IDs not defined in owning document {owner}: "
                f"{', '.join(missing_from_owner)}"
            )
        if not any("-MOD-" not in item for item in ids):
            errors.append(f"{path}: module locator IDs do not authorize a feature; add a feature-level requirement ID")

    all_ids = set().union(*(set(REQUIREMENT_ID.findall(value)) for value in documents.values()))
    unresolved = [item for item in ids if item not in all_ids]
    if unresolved:
        errors.append(f"{path}: requirement IDs do not resolve to normative documents: {', '.join(unresolved)}")
    return errors


def validate_paths(paths: Iterable[str], root: Path = ROOT) -> list[str]:
    documents = requirement_documents(root)
    errors: list[str] = []
    for path in sorted(set(paths)):
        if path.endswith(".py"):
            errors.extend(validate_python_file(path, documents, root))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="Base commit SHA for the three-dot diff")
    parser.add_argument("--head", default="HEAD", help="Candidate commit or ref")
    args = parser.parse_args()
    try:
        paths = changed_python_paths(args.base, args.head)
        errors = validate_paths(paths)
    except (OSError, subprocess.CalledProcessError) as exc:
        print(f"Requirement traceability check failed to run: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Requirement traceability passed for {len(paths)} changed Python file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
