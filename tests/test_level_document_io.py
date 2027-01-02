"""Requirements referenced by this module: OG-CUSTOM-001, OG-CUSTOM-002, OG-CUSTOM-007."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from orca_game import custom_level
from orca_game.custom_level import LevelFileError, dumps_level, load_level, loads_level, save_level


def test_load_rejects_non_utf8_file_with_readable_error(tmp_path: Path) -> None:
    source = tmp_path / "broken.orcalevel.json"
    source.write_bytes(b'{"name":"\xff"}')

    with pytest.raises(LevelFileError, match="not valid UTF-8"):
        load_level(source)


def test_load_enforces_size_limit_before_parsing(tmp_path: Path, monkeypatch) -> None:
    source = tmp_path / "oversized.orcalevel.json"
    source.write_text('{"name":"a much longer value"}', encoding="utf-8")
    monkeypatch.setattr(custom_level, "MAX_LEVEL_FILE_BYTES", 8)

    with pytest.raises(LevelFileError, match="too large"):
        load_level(source)


def test_load_reports_excessive_json_nesting(tmp_path: Path) -> None:
    source = tmp_path / "deep.orcalevel.json"
    source.write_text("[" * 1500 + "0" + "]" * 1500, encoding="utf-8")

    with pytest.raises(LevelFileError, match="nesting is too deep"):
        load_level(source)


def test_load_and_save_preserve_extensions_and_keep_previous_backup(tmp_path: Path) -> None:
    destination = tmp_path / "nested" / "sample.orcalevel.json"
    first = {"format": "orca-level", "version": 1, "extension": {"kept": [1, 2]}}
    second = {"format": "orca-level", "version": 1, "extension": {"kept": [3, 4]}}

    save_level(destination, first)
    first_bytes = destination.read_bytes()
    save_level(destination, second)

    assert load_level(destination)["extension"] == {"kept": [3, 4]}
    assert json.loads(destination.with_suffix(destination.suffix + ".bak").read_text()) == first
    assert destination.with_suffix(destination.suffix + ".bak").read_bytes() == first_bytes
    assert not list(destination.parent.glob("*.tmp"))


def test_save_rejects_non_json_values_as_level_file_error() -> None:
    with pytest.raises(LevelFileError, match="Could not serialize"):
        dumps_level({"not_finite": float("nan")})


def test_failed_final_replace_keeps_original_level_and_cleans_temporary_files(
    tmp_path: Path, monkeypatch
) -> None:
    destination = tmp_path / "sample.orcalevel.json"
    original = {"format": "orca-level", "version": 1, "name": "original"}
    save_level(destination, original)
    original_bytes = destination.read_bytes()
    real_replace = custom_level.os.replace

    def fail_destination_replace(source, target):
        if Path(target) == destination:
            raise OSError("simulated atomic replace failure")
        return real_replace(source, target)

    monkeypatch.setattr(custom_level.os, "replace", fail_destination_replace)
    with pytest.raises(OSError, match="simulated"):
        save_level(destination, {"format": "orca-level", "version": 1, "name": "changed"})

    assert destination.read_bytes() == original_bytes
    assert json.loads(destination.with_suffix(destination.suffix + ".bak").read_text()) == original
    assert not list(tmp_path.glob("*.tmp"))


def test_failed_open_does_not_delete_current_recovery_copy(make_editor, tmp_path: Path) -> None:
    editor = make_editor()
    recovery = tmp_path / "current.autosave.json"
    recovery.write_text('{"recovery":true}', encoding="utf-8")
    invalid = tmp_path / "invalid.orcalevel.json"
    invalid.write_bytes(b"not json")
    editor.recovery_path = recovery
    editor.pending_action = ("open", str(invalid))
    original_document = editor.doc

    try:
        editor._perform_pending_action()
        assert recovery.exists()
        assert editor.doc is original_document
        assert "Could not open level" in editor.message
    finally:
        editor.running = False
