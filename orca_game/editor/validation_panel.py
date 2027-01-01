"""Window-independent helpers for the editor validation panel.

Requirements: OG-EDITOR-REQ-008.
"""
from __future__ import annotations

from typing import Iterable, Any


def visible_issues(issues: Iterable[Any], limit: int = 8) -> list[Any]:
    """Return the first bounded set of validation issues for compact panel display."""
    return list(issues)[:max(0, limit)]


def issue_is_error(issue: Any) -> bool:
    return getattr(issue, "severity", "") == "error"


def issue_label(issue: Any) -> str:
    marker = "!" if issue_is_error(issue) else "△"
    return f"{marker} {str(issue)[:29]}"
