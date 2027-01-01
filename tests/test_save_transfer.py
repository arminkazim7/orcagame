"""Requirements: OG-PERSIST-003."""

from pathlib import Path

import pytest

from orca_game import save_transfer


def test_desktop_export_replaces_file_with_complete_text(tmp_path: Path) -> None:
    destination = tmp_path / "save.json"
    destination.write_text("old save", encoding="utf-8")

    save_transfer.write_desktop_export(destination, '{"score": 42}\\n')

    assert destination.read_text(encoding="utf-8") == '{"score": 42}\\n'
    assert list(tmp_path.iterdir()) == [destination]


def test_desktop_export_preserves_original_when_replace_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    destination = tmp_path / "save.json"
    destination.write_text("previous valid save", encoding="utf-8")

    def fail_replace(source, target):
        raise OSError("injected replace failure")

    monkeypatch.setattr(save_transfer.os, "replace", fail_replace)

    with pytest.raises(OSError, match="injected replace failure"):
        save_transfer.write_desktop_export(destination, "new save")

    assert destination.read_text(encoding="utf-8") == "previous valid save"
    assert list(tmp_path.iterdir()) == [destination]
