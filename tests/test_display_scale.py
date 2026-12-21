from __future__ import annotations

import pytest

from orca_game.display_scale import fit, to_logical

LOGICAL = (960, 540)


def test_fit_is_identity_at_native_size():
    assert fit((960, 540), LOGICAL) == (1.0, 0, 0, 960, 540)


def test_fit_letterboxes_wide_and_tall_windows():
    scale, left, top, width, height = fit((1920, 1200), LOGICAL)
    assert (scale, left, top, width, height) == (2.0, 0, 60, 1920, 1080)
    scale, left, top, width, height = fit((960, 1080), LOGICAL)
    assert (scale, left, top, width, height) == (1.0, 0, 270, 960, 540)
    scale, left, top, width, height = fit((2400, 540), LOGICAL)
    assert (left, top, width, height) == (720, 0, 960, 540)


def test_fit_survives_a_minimised_window():
    scale, _left, _top, width, height = fit((0, 0), LOGICAL)
    assert scale > 0 and width >= 1 and height >= 1


def test_pointer_positions_map_back_to_logical_coordinates():
    assert to_logical((0, 60), (1920, 1200), LOGICAL) == (0, 0)
    assert to_logical((1920, 1140), (1920, 1200), LOGICAL) == (960, 540)
    assert to_logical((960, 600), (1920, 1200), LOGICAL) == (480, 270)
    assert to_logical((720 + 480, 270), (2400, 540), LOGICAL) == (480, 270)


def test_mouse_and_touch_events_are_remapped():
    pygame = pytest.importorskip("pygame")
    from orca_game.display_scale import map_event

    click = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"pos": (960, 600), "button": 1})
    assert map_event(click, (1920, 1200), LOGICAL).pos == (480, 270)
    finger = pygame.event.Event(pygame.FINGERDOWN, {"x": 0.5, "y": 0.5, "dx": 0.0, "dy": 0.0})
    mapped = map_event(finger, (1920, 1200), LOGICAL)
    assert (mapped.x, mapped.y) == (pytest.approx(0.5), pytest.approx(0.5))
    other = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_a, "mod": 0})
    assert map_event(other, (1920, 1200), LOGICAL) is other

def test_touch_events_in_letterbox_bars_remain_outside_the_canvas():
    pygame = pytest.importorskip("pygame")
    from orca_game.display_scale import map_event

    top = pygame.event.Event(pygame.FINGERDOWN, {"x": 0.5, "y": 0.01})
    bottom = pygame.event.Event(pygame.FINGERDOWN, {"x": 0.5, "y": 0.99})
    left = pygame.event.Event(pygame.FINGERDOWN, {"x": 0.1, "y": 0.5})
    right = pygame.event.Event(pygame.FINGERDOWN, {"x": 0.9, "y": 0.5})

    assert map_event(top, (1920, 1200), LOGICAL).y < 0.0
    assert map_event(bottom, (1920, 1200), LOGICAL).y > 1.0
    assert map_event(left, (2400, 540), LOGICAL).x < 0.0
    assert map_event(right, (2400, 540), LOGICAL).x > 1.0
