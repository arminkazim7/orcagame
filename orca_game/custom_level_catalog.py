"""Discovery helpers for user-authored Pygame levels.

Requirements: OG-CUSTOM-008.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .custom_level import LevelFileError, load_level, validate_level


def scan_custom_levels(directory: str | Path) -> list[dict[str, Any]]:
    """Return a stable, display-ready catalog; unreadable files remain visible."""
    root = Path(directory)
    try:
        paths = sorted(root.glob("*.orcalevel.json"), key=lambda item: item.name.casefold())
    except OSError:
        return []

    entries: list[dict[str, Any]] = []
    for path in paths:
        name_lower = path.name.casefold()
        if any(token in name_lower for token in (".autosave", ".recovery", ".bak")):
            continue
        entry: dict[str, Any] = {
            "path": str(path.resolve()),
            "filename": path.name,
            "name": path.name.removesuffix(".orcalevel.json"),
            "author": "",
            "valid": False,
            "status": "Invalid",
            "detail": "",
            "warnings": 0,
        }
        try:
            document = load_level(path)
            issues = validate_level(document)
            errors = [issue.message for issue in issues if issue.severity == "error"]
            warnings = [issue.message for issue in issues if issue.severity == "warning"]
            entry["name"] = str(document.get("name") or entry["name"])
            entry["author"] = str(document.get("author") or "")
            entry["warnings"] = len(warnings)
            if errors:
                entry["detail"] = errors[0]
            else:
                entry["valid"] = True
                entry["status"] = f"Ready · {len(warnings)} warning(s)" if warnings else "Ready"
                entry["detail"] = warnings[0] if warnings else "Validated and ready to play"
        except (OSError, LevelFileError, ValueError, TypeError, KeyError, RecursionError) as error:
            entry["detail"] = str(error) or error.__class__.__name__
        entries.append(entry)
    return entries
