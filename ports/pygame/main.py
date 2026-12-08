"""Launch Orca Adventure's Python migration build."""

import asyncio

from orca_game.app import main


if __name__ == "__main__":
    asyncio.run(main())
