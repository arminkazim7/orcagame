"""Desktop and browser entry point (Pygbag-compatible async game loop)."""

from __future__ import annotations

import asyncio

import pygame

from .game import Game
from .renderer import Renderer
from .config import TARGET_FPS, WINDOW_HEIGHT, WINDOW_WIDTH


async def main() -> None:
    pygame.init()
    pygame.display.set_caption("Orca Adventure — Python Migration")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    clock = pygame.time.Clock()
    game = Game()
    renderer = Renderer()

    while game.running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.stop()
            elif event.type == pygame.KEYDOWN:
                character_keys = {
                    pygame.K_1: "orca",
                    pygame.K_2: "raccoon",
                    pygame.K_3: "octopus",
                    pygame.K_4: "fox",
                }
                if event.key == pygame.K_ESCAPE:
                    game.stop()
                elif event.key == pygame.K_F1:
                    game = Game(level_number=1)
                elif event.key == pygame.K_F2:
                    game = Game(level_number=2)
                elif event.key == pygame.K_F3:
                    game = Game(level_number=3)
                elif event.key == pygame.K_F4:
                    game = Game(level_number=4)
                elif event.key == pygame.K_F5:
                    game = Game(level_number=5)
                elif event.key == pygame.K_F6:
                    game = Game(level_number=6)
                elif event.key in character_keys:
                    game.select_character(character_keys[event.key])
                else:
                    game.input.press_key(pygame.key.name(event.key))
            elif event.type == pygame.KEYUP:
                game.input.release_key(pygame.key.name(event.key))
            elif event.type == pygame.WINDOWFOCUSLOST:
                game.input.release_all()

        delta_time = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
        game.update(delta_time)
        renderer.draw(screen, game)
        pygame.display.flip()

        # Pygbag needs the event loop to regain control every rendered frame.
        await asyncio.sleep(0)

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
