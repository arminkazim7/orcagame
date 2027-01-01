"""Launch Orca Adventure or its Pygame-only level editor.

Requirements: OG-DOC-001.
"""

import asyncio
import sys
from urllib.parse import parse_qs


def _editor_requested(argv=None, browser_query=None, *, browser=None) -> bool:
    """Return whether the editor was explicitly requested on desktop or web."""
    arguments = list(sys.argv[1:] if argv is None else argv)
    if "--editor" in arguments:
        return True
    if browser is None:
        browser = sys.platform == "emscripten"
    if not browser:
        return False
    if browser_query is None:
        try:
            from platform import window
            browser_query = str(window.location.search)
        except (ImportError, AttributeError, RuntimeError):
            return False
    query = parse_qs(str(browser_query).lstrip("?"))
    return query.get("editor", [""])[0].lower() in {"1", "true", "yes"}


if __name__ == "__main__":
    if _editor_requested():
        from orca_game.editor import main_async
        editor_args = [argument for argument in sys.argv[1:] if argument != "--editor"]
        asyncio.run(main_async(editor_args[0] if editor_args else ""))
    else:
        from orca_game.app import main
        from orca_game.app import parse_level_argument
        asyncio.run(main(level_path=parse_level_argument(sys.argv[1:])))
