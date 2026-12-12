"""Launch Orca Adventure or its Pygame-only level editor."""

import asyncio
import sys


if __name__ == "__main__" and "--editor" in sys.argv:
    from orca_game.editor import main
    main()
else:
    from orca_game.app import main
    if __name__ == "__main__":
        asyncio.run(main())
