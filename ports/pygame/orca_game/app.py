"""Desktop and browser entry point (Pygbag-compatible async game loop)."""

from __future__ import annotations

import asyncio

import pygame

from .game import Game
from .renderer import Renderer
from .config import TARGET_FPS, WINDOW_HEIGHT, WINDOW_WIDTH


LEVEL_KEYS = {
    pygame.K_F1: 1,
    pygame.K_F2: 2,
    pygame.K_F3: 3,
    pygame.K_F4: 4,
    pygame.K_F5: 5,
    pygame.K_F6: 6,
    pygame.K_F7: 7,
    pygame.K_F8: 8,
    pygame.K_F9: 9,
    pygame.K_F10: 10,
    pygame.K_F11: 11,
    pygame.K_F12: 12,
    pygame.K_F13: 13,
    pygame.K_F14: 14,
    pygame.K_F15: 15,
    **({pygame.K_F16: 16} if hasattr(pygame, "K_F16") else {}),
    **({pygame.K_F17: 17} if hasattr(pygame, "K_F17") else {}),
    **({pygame.K_F18: 18} if hasattr(pygame, "K_F18") else {}),
    **({pygame.K_F19: 19} if hasattr(pygame, "K_F19") else {}),
    **({pygame.K_F20: 20} if hasattr(pygame, "K_F20") else {}),
    **({pygame.K_F21: 21} if hasattr(pygame, "K_F21") else {}),
}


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
                elif event.key in LEVEL_KEYS:
                    game = Game(level_number=LEVEL_KEYS[event.key])
                elif event.key == pygame.K_b:
                    game = Game(bonus_stage=1)
                elif event.key == pygame.K_n:
                    game = Game(bonus_stage=2)
                elif event.key == pygame.K_m:
                    game = Game(bonus_stage=3)
                elif event.key == pygame.K_g:
                    game = Game(bonus_stage=4)
                elif event.key == pygame.K_h:
                    game = Game(bonus_stage=5)
                elif event.key == pygame.K_j:
                    game = Game(bonus_stage=6)
                elif event.key == pygame.K_k:
                    game = Game(bonus_stage=7)
                elif event.key == pygame.K_r:
                    game.toggle_shade_recording()
                elif event.key == pygame.K_t:
                    game.play_shade()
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
