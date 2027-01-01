"""Requirements referenced by this module: OG-CUSTOM-008."""

from __future__ import annotations

from pathlib import Path

import pygame

from orca_game.app import (
    _save_campaign_progress,
    _save_campaign_resume,
    create_custom_level_game,
)
from orca_game.custom_level import save_level
from orca_game.custom_level_catalog import scan_custom_levels
from orca_game.editor.app import new_document
from orca_game.presentation import Presentation


class RecordingStore:
    def __init__(self) -> None:
        self.writes = []

    def save_if_changed(self, value) -> bool:
        self.writes.append(value)
        return True


def test_catalog_lists_valid_and_invalid_files_but_excludes_recovery(tmp_path: Path) -> None:
    valid = new_document()
    valid["name"] = "A Test Reef"
    valid["author"] = "QA"
    save_level(tmp_path / "reef.orcalevel.json", valid)
    (tmp_path / "broken.orcalevel.json").write_text("{not-json", encoding="utf-8")
    (tmp_path / "reef.autosave.orcalevel.json").write_text("{not-json", encoding="utf-8")
    (tmp_path / "backup.orcalevel.json.bak").write_text("{not-json", encoding="utf-8")

    entries = scan_custom_levels(tmp_path)

    assert [entry["filename"] for entry in entries] == [
        "broken.orcalevel.json", "reef.orcalevel.json",
    ]
    broken, ready = entries
    assert broken["valid"] is False
    assert broken["status"] == "Invalid"
    assert broken["detail"]
    assert ready["valid"] is True
    assert ready["name"] == "A Test Reef"
    assert ready["author"] == "QA"
    assert ready["status"].startswith("Ready")


def test_catalog_missing_directory_is_an_empty_list(tmp_path: Path) -> None:
    assert scan_custom_levels(tmp_path / "not-created") == []


def test_custom_game_factory_validates_and_starts_the_selected_file(tmp_path: Path) -> None:
    pygame.init()
    document = new_document()
    document["name"] = "Playable Reef"
    path = tmp_path / "playable.orcalevel.json"
    save_level(path, document)

    game = create_custom_level_game(path)
    try:
        assert game.world.name == "Playable Reef"
        assert game.world.number == 0
    finally:
        game.stop()
        pygame.quit()


def test_custom_run_does_not_write_campaign_progress_or_resume(tmp_path: Path) -> None:
    pygame.init()
    document = new_document()
    path = tmp_path / "isolated.orcalevel.json"
    save_level(path, document)
    game = create_custom_level_game(path)
    presentation = Presentation()
    before = presentation.export_progress()
    progress_store = RecordingStore()
    resume_store = RecordingStore()
    try:
        for _ in range(5):
            game.update(1 / 60)
        assert _save_campaign_progress(progress_store, presentation, custom_mode=True) is False
        assert _save_campaign_resume(resume_store, game, custom_mode=True) is False
        assert progress_store.writes == []
        assert resume_store.writes == []
        assert presentation.export_progress() == before
    finally:
        game.stop()
        pygame.quit()
