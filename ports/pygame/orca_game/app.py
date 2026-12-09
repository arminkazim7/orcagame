"""Desktop and browser entry point with title, menu and touch flows."""

from __future__ import annotations

import asyncio
import math
import struct
import pygame

from .config import TARGET_FPS, WINDOW_HEIGHT, WINDOW_WIDTH
from .game import Game
from .presentation import Presentation
from .renderer import Renderer
from .save_data import SaveDataStore
from .resume_data import ResumeDataStore, restore_game, snapshot_game

LEVEL_KEYS = {
    pygame.K_F1: 1, pygame.K_F2: 2, pygame.K_F3: 3,
    pygame.K_F4: 4, pygame.K_F5: 5, pygame.K_F6: 6,
    pygame.K_F7: 7, pygame.K_F8: 8, pygame.K_F9: 9,
    pygame.K_F10: 10, pygame.K_F11: 11, pygame.K_F12: 12,
    pygame.K_F13: 13, pygame.K_F14: 14, pygame.K_F15: 15,
    **({pygame.K_F16: 16} if hasattr(pygame, "K_F16") else {}),
    **({pygame.K_F17: 17} if hasattr(pygame, "K_F17") else {}),
    **({pygame.K_F18: 18} if hasattr(pygame, "K_F18") else {}),
    **({pygame.K_F19: 19} if hasattr(pygame, "K_F19") else {}),
    **({pygame.K_F20: 20} if hasattr(pygame, "K_F20") else {}),
    **({pygame.K_F21: 21} if hasattr(pygame, "K_F21") else {}),
}
ECHO_KEYS = {
    pygame.K_b: 1, pygame.K_n: 2, pygame.K_m: 3,
    pygame.K_g: 4, pygame.K_h: 5, pygame.K_j: 6, pygame.K_k: 7,
}
PLAYER_TWO_KEYS = {"left", "right", "up", "down", "right ctrl", "right shift", "right alt", "1", "2"}



def _play_level_seven_audio(game: Game) -> None:
    """Synthesize short sonar and material-return tones from Level 7 events."""
    events = getattr(game.puzzle, "audio_events", None)
    if not events:
        return
    pending = list(events)
    events.clear()
    if not pygame.mixer.get_init():
        return
    sample_rate = pygame.mixer.get_init()[0]
    frequencies = {
        "pulse": (260.0, 720.0), "sharp": (980.0, 760.0),
        "ring": (540.0, 880.0), "damped": (190.0, 130.0),
    }
    for signature, intensity in pending:
        start_hz, end_hz = frequencies.get(signature, (420.0, 620.0))
        duration = 0.16 if signature == "pulse" else 0.22
        count = max(1, int(sample_rate * duration))
        samples = bytearray()
        volume = max(0.0, min(1.0, float(intensity))) * 0.22
        for index in range(count):
            progress = index / count
            envelope = min(1.0, progress * 18.0) * max(0.0, 1.0 - progress) ** 1.7
            frequency = start_hz + (end_hz - start_hz) * progress
            sample = int(32767 * volume * envelope * math.sin(2.0 * math.pi * frequency * index / sample_rate))
            samples.extend(struct.pack("<h", sample))
        try:
            sound = pygame.mixer.Sound(buffer=bytes(samples))
            channel = pygame.mixer.find_channel(True)
            if channel is not None:
                channel.play(sound)
        except pygame.error:
            break

async def main() -> None:
    pygame.init()
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
    except pygame.error:
        pass
    pygame.display.set_caption("Orca Adventure")
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.RESIZABLE)
    clock = pygame.time.Clock()
    game: Game | None = None
    renderer = Renderer()
    presentation = Presentation()
    save_store = SaveDataStore()
    resume_store = ResumeDataStore()
    resume_snapshot = resume_store.load()
    if resume_store.last_error:
        presentation.save_notice = "Resume unavailable: " + resume_store.last_error
    presentation.resume_available = resume_snapshot is not None
    resume_save_elapsed = 0.0
    presentation.restore_progress(save_store.load())
    if save_store.last_error:
        presentation.save_notice = "Save not loaded: " + save_store.last_error

    while presentation.mode != "quit":
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                presentation.mode = "quit"
                if game is not None:
                    game.stop()
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and presentation.mode == "title" and resume_snapshot is not None:
                try:
                    game = Game(
                        level_number=resume_snapshot["level"],
                        difficulty=resume_snapshot["difficulty"],
                        bonus_stage=resume_snapshot["bonus_stage"],
                        coop=resume_snapshot["coop"],
                    )
                    restore_game(game, resume_snapshot)
                    game.profile_name = presentation.profile_name
                    game.accessibility = dict(presentation.options)
                    presentation.mode = "playing"
                    presentation._last_deaths = game.deaths
                    resume_snapshot = None
                    presentation.resume_available = False
                except (ValueError, TypeError, KeyError) as error:
                    presentation.save_notice = "Resume failed: " + str(error)
                continue

            if event.type == pygame.KEYDOWN and presentation.mode == "playing" and game is not None:
                if event.key in LEVEL_KEYS:
                    game = presentation.begin(level=LEVEL_KEYS[event.key])
                    resume_snapshot = None
                    presentation.resume_available = False
                    continue
                if event.key in ECHO_KEYS:
                    game = presentation.begin(bonus=ECHO_KEYS[event.key])
                    resume_snapshot = None
                    presentation.resume_available = False
                    continue
                if game.shade is not None and event.key == pygame.K_r:
                    game.toggle_shade_recording()
                    continue
                if game.shade is not None and event.key == pygame.K_t:
                    game.play_shade()
                    continue
                if event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                    game.select_character(("orca", "raccoon", "octopus", "fox")[event.key - pygame.K_1])
                    continue

            replacement = presentation.handle_event(event, game)
            if replacement is not None:
                game = replacement
                resume_snapshot = None
                presentation.resume_available = False

            if event.type == pygame.KEYDOWN and presentation.mode == "playing" and game is not None:
                key_name = pygame.key.name(event.key)
                if key_name in PLAYER_TWO_KEYS and game.partner is not None:
                    game.partner_input.press_key(key_name)
                elif event.key not in (pygame.K_ESCAPE, pygame.K_p, pygame.K_F2):
                    game.input.press_key(key_name)
            elif event.type == pygame.KEYUP and game is not None:
                key_name = pygame.key.name(event.key)
                game.input.release_key(key_name)
                game.partner_input.release_key(key_name)
            elif event.type == pygame.WINDOWFOCUSLOST and game is not None:
                game.input.release_all()
                game.partner_input.release_all()
            if game is not None:
                game.accessibility = dict(presentation.options)
                game.profile_name = presentation.profile_name
            save_store.save_if_changed(presentation.export_progress())
            if save_store.last_error:
                presentation.save_notice = "Save warning: " + save_store.last_error

        dt = min(clock.tick(TARGET_FPS) / 1000.0, 1.0 / 15.0)
        if game is not None and presentation.mode == "playing":
            game.update(dt)
            if game.world.number == 7:
                _play_level_seven_audio(game)
            presentation.observe(game)
            resume_save_elapsed += dt
            if game.level_complete:
                resume_store.clear()
                resume_snapshot = None
                presentation.resume_available = False
            elif resume_save_elapsed >= 1.0:
                resume_store.save_if_changed(snapshot_game(game))
                resume_save_elapsed = 0.0
            save_store.save_if_changed(presentation.export_progress())
            if save_store.last_error:
                presentation.save_notice = "Save warning: " + save_store.last_error
        if game is not None:
            renderer.draw(screen, game)
        else:
            screen.fill((5, 37, 67))
        presentation.draw(screen, game)
        pygame.display.flip()
        await asyncio.sleep(0)

    if game is not None and not game.level_complete:
        resume_store.save_if_changed(snapshot_game(game))
    save_store.save_if_changed(presentation.export_progress())
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
