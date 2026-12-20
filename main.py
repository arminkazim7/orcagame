"""Launch Orca Adventure or its Pygame-only level editor."""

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
        level_path = None
        if "--level" in sys.argv:
            index = sys.argv.index("--level")
            if index + 1 >= len(sys.argv):
                raise SystemExit("Usage: py main.py --level path/to/level.orcalevel.json")
            level_path = sys.argv[index + 1]
        asyncio.run(main(level_path=level_path))
