"""Launch Orca Adventure or its Pygame-only level editor."""

import asyncio
import sys


if __name__ == "__main__" and "--editor" in sys.argv:
    from orca_game.editor import main
    editor_args = [argument for argument in sys.argv[1:] if argument != "--editor"]
    main(editor_args[0] if editor_args else None)
else:
    from orca_game.app import main
    if __name__ == "__main__":
        level_path = None
        if "--level" in sys.argv:
            index = sys.argv.index("--level")
            if index + 1 >= len(sys.argv):
                raise SystemExit("Usage: py main.py --level path/to/level.orcalevel.json")
            level_path = sys.argv[index + 1]
        asyncio.run(main(level_path=level_path))
