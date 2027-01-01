"""Deterministic interaction fuzzing for the real Pygame level editor.

Requirements referenced by this module: OG-EDITOR-REQ-003, OG-EDITOR-REQ-005, OG-EDITOR-REQ-006, OG-EDITOR-REQ-015, OG-EDITOR-REQ-016, OG-EDITOR-REQ-017.
"""

from __future__ import annotations

import random

import pygame
import pytest


SEEDS = (7, 29, 101, 313, 997, 2027, 8191, 65537)
EVENTS_PER_SEED = 30

_KEY_CHOICES = (
    pygame.K_LEFT,
    pygame.K_RIGHT,
    pygame.K_UP,
    pygame.K_DOWN,
    pygame.K_HOME,
    pygame.K_END,
    pygame.K_PAGEUP,
    pygame.K_PAGEDOWN,
    pygame.K_TAB,
    pygame.K_RETURN,
    pygame.K_ESCAPE,
    pygame.K_BACKSPACE,
    pygame.K_DELETE,
    pygame.K_SPACE,
    pygame.K_g,
    pygame.K_i,
    pygame.K_j,
    pygame.K_k,
    pygame.K_l,
    pygame.K_p,
    pygame.K_s,
    pygame.K_v,
    pygame.K_0,
    pygame.K_1,
    pygame.K_2,
    pygame.K_3,
    pygame.K_4,
    pygame.K_5,
    pygame.K_6,
    pygame.K_7,
    pygame.K_8,
    pygame.K_F1,
    pygame.K_F6,
    pygame.K_F7,
    pygame.K_F8,
    pygame.K_F9,
    pygame.K_LEFTBRACKET,
    pygame.K_RIGHTBRACKET,
    pygame.K_EQUALS,
    pygame.K_MINUS,
)


def _random_event(rng: random.Random, size: tuple[int, int]) -> tuple[pygame.event.Event, tuple[int, int] | None]:
    """Build one deterministic event and, for pointer events, its cursor position."""
    width, height = size
    pos = (rng.randrange(4, max(5, width - 4)), rng.randrange(44, max(45, height - 30)))
    event_kind = rng.choice((
        pygame.MOUSEMOTION,
        pygame.MOUSEBUTTONDOWN,
        pygame.MOUSEBUTTONUP,
        pygame.MOUSEWHEEL,
        pygame.KEYDOWN,
        pygame.KEYUP,
        pygame.TEXTINPUT,
    ))

    if event_kind == pygame.MOUSEMOTION:
        rel = (rng.randrange(-24, 25), rng.randrange(-24, 25))
        buttons = tuple(int(rng.random() < 0.12) for _ in range(3))
        return pygame.event.Event(
            pygame.MOUSEMOTION, pos=pos, rel=rel, buttons=buttons
        ), pos

    if event_kind in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        button = rng.choice((1, 1, 1, 2, 3))
        return pygame.event.Event(
            event_kind, pos=pos, button=button, clicks=1, touch=False
        ), pos

    if event_kind == pygame.MOUSEWHEEL:
        return pygame.event.Event(
            pygame.MOUSEWHEEL, x=rng.choice((-1, 0, 1)),
            y=rng.choice((-1, 1)), flipped=False,
        ), pos

    if event_kind in (pygame.KEYDOWN, pygame.KEYUP):
        key = rng.choice(_KEY_CHOICES)
        mod = pygame.KMOD_SHIFT if rng.random() < 0.2 else 0
        if event_kind == pygame.KEYDOWN:
            unicode = chr(key) if pygame.K_a <= key <= pygame.K_z else ""
            return pygame.event.Event(
                pygame.KEYDOWN, key=key, mod=mod, unicode=unicode, scancode=0
            ), None
        return pygame.event.Event(pygame.KEYUP, key=key, mod=mod), None

    return pygame.event.Event(
        pygame.TEXTINPUT, text=rng.choice(("reef", "x", " ", "gate", "-"))
    ), None


@pytest.mark.parametrize("seed", SEEDS)
def test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor(make_editor, seed):
    """Drive the real window-backed Editor; call draw after every generated event.

    This exercises handle()/draw() directly rather than Editor.run(), whose
    production exception guard intentionally converts crashes into an error
    screen. Any unexpected exception therefore fails this test immediately.
    """
    editor = make_editor()
    # Recovery prompts are covered by their own focused tests. Start this fuzz
    # run in the ordinary canvas state so each seed explores the same surface.
    editor.dialog = ""
    editor.menu_open = None
    editor.context_open = False
    editor.help_open = False

    rng = random.Random(seed)
    size = editor.screen.get_size()

    for event_index in range(EVENTS_PER_SEED):
        event, pointer_pos = _random_event(rng, size)
        try:
            if pointer_pos is not None:
                pygame.mouse.set_pos(pointer_pos)
            editor.handle(event)
            editor.draw()
        except Exception as error:
            pytest.fail(
                f"Editor raised for seed={seed}, event={event_index}, "
                f"event={event!r}: {type(error).__name__}: {error}",
                pytrace=True,
            )
