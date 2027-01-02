"""PP-14 regression guards for presentation counts and compact layouts.

Requirements referenced by this module: OG-UI-001, OG-UI-002, OG-UI-003, OG-UI-004.
"""

import pygame

from orca_game.presentation import Presentation


def _draw(mode: str, size: tuple[int, int], earned: set[int] | None = None):
    pygame.init()
    ui = Presentation()
    ui.mode = mode
    ui.badges.update(earned or set())
    ui.journal_species.update(
        entry[0] for entry in __import__("orca_game.journal", fromlist=["SPECIES_CATALOG"]).SPECIES_CATALOG
    )
    surface = pygame.Surface(size)
    surface.fill((5, 37, 67))
    ui.draw(surface)
    return ui, surface


def test_badge_count_uses_only_valid_campaign_ids():
    ui, surface = _draw("badges", (960, 540), {1, 3, 21, 22, 0, -1})
    assert "3 of 21 campaign badges earned" in ui.narration_text()
    assert surface.get_size() == (960, 540)
    pygame.quit()


def test_badge_collection_renders_without_overflow_at_supported_view_sizes():
    for size in ((960, 540), (800, 600), (1280, 720)):
        _ui, surface = _draw("badges", size, set(range(1, 22)))
        assert surface.get_at((size[0] // 2, 35))[:3] != (5, 37, 67)
    pygame.quit()


def test_journal_discovery_count_and_realm_progress_stay_consistent():
    from orca_game.journal import SPECIES_CATALOG

    ui, surface = _draw("journal", (960, 540))
    assert f"{len(SPECIES_CATALOG)} of {len(SPECIES_CATALOG)} discoveries" in ui.narration_text()
    assert surface.get_size() == (960, 540)
    pygame.quit()


def test_journal_renders_guardian_and_creature_entries_at_multiple_sizes():
    from orca_game.journal import SPECIES_CATALOG

    ids = {entry[0] for entry in SPECIES_CATALOG}
    for size in ((960, 540), (800, 600), (1280, 720)):
        ui, surface = _draw("journal", size)
        ui.journal_species = set(ids)
        ui.journal_realm_index = 0
        ui.journal_scroll = 0
        ui.draw(surface)
        assert surface.get_at((round(size[0] * .1), 215))[:3] != (5, 37, 67)
    pygame.quit()
