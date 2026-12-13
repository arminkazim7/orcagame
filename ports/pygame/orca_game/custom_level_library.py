"""Safe discovery of playable custom levels for the in-game browser."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .custom_level import LevelFileError, load_level, validate_level


LEVEL_SUFFIX = ".orcalevel.json"


@dataclass(frozen=True, slots=True)
class CustomLevelEntry:
    path: Path
    name: str
    author: str
    valid: bool
    status: str


def list_custom_levels(directory: str | Path) -> list[CustomLevelEntry]:
    """List level files without allowing one broken document to break the browser."""
    root = Path(directory)
    try:
        paths = sorted(
            (
                path for path in root.iterdir()
                if path.is_file()
                and path.name.endswith(LEVEL_SUFFIX)
                and not path.name.startswith(".")
                and not any(token in path.name.lower() for token in ("autosave", "recovery", ".bak", ".tmp"))
            ),
            key=lambda path: path.name.casefold(),
        )
    except OSError:
        return []

    entries: list[CustomLevelEntry] = []
    for path in paths:
        try:
            document = load_level(path)
            errors = [
                issue.message for issue in validate_level(document)
                if issue.severity == "error"
            ]
            name = str(document.get("name") or path.name[:-len(LEVEL_SUFFIX)])
            author = str(document.get("author") or "Unknown author")
            valid = not errors
            status = "Valid" if valid else "Invalid: " + "; ".join(errors[:2])
        except (OSError, ValueError, TypeError, KeyError, RecursionError) as error:
            name = path.name[:-len(LEVEL_SUFFIX)]
            author = "Unknown author"
            valid = False
            status = f"Invalid: {error}"
        entries.append(CustomLevelEntry(path, name, author, valid, status))
    return entries
