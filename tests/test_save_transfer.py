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


def test_desktop_export_rejects_non_text_and_oversized_content_before_replacement(tmp_path: Path):
    destination = tmp_path / "save.json"
    destination.write_text("previous save", encoding="utf-8")
    with pytest.raises(ValueError, match="must be text"):
        save_transfer.write_desktop_export(destination, b"not text")
    with pytest.raises(ValueError, match="1 MB limit"):
        save_transfer.write_desktop_export(destination, "x" * (save_transfer.MAX_TRANSFER_BYTES + 1))
    assert destination.read_text(encoding="utf-8") == "previous save"
    assert list(tmp_path.iterdir()) == [destination]


def test_browser_transfer_requires_safe_json_filename_and_callable_listener(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import sys
    from types import ModuleType, SimpleNamespace

    listeners = []
    downloads = []
    platform = ModuleType("platform")
    platform.window = SimpleNamespace(
        dlg_multifile=SimpleNamespace(hidden=True),
        MM=SimpleNamespace(download=lambda filename: downloads.append(filename)),
    )
    platform.EventTarget = SimpleNamespace(
        addEventListener=lambda target, event, callback: listeners.append((target, event, callback))
    )
    monkeypatch.setitem(sys.modules, "platform", platform)
    monkeypatch.setattr(save_transfer, "is_browser", lambda: True)
    monkeypatch.chdir(tmp_path)

    assert save_transfer.download_browser_text('{"score": 42}') == "orca-adventure-save.json"
    assert (tmp_path / "orca-adventure-save.json").read_text(encoding="utf-8") == '{"score": 42}'
    assert downloads == ["orca-adventure-save.json"]
    with pytest.raises(ValueError, match="safe JSON basename"):
        save_transfer.download_browser_text("{}", "../escape.json")
    with pytest.raises(ValueError, match="safe JSON basename"):
        save_transfer.download_browser_text("{}", "save.txt")
    with pytest.raises(ValueError, match="callable"):
        save_transfer.add_browser_upload_listener(None)
    callback = lambda *_args: None
    save_transfer.add_browser_upload_listener(callback)
    assert listeners == [(None, "upload", callback)]


def test_desktop_import_picker_caps_file_size_and_always_destroys_dialog_root(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import sys
    from types import ModuleType, SimpleNamespace

    oversized = tmp_path / "large.json"
    oversized.write_bytes(b"x" * (save_transfer.MAX_TRANSFER_BYTES + 1))
    calls = []
    root = SimpleNamespace(withdraw=lambda: calls.append("withdraw"), destroy=lambda: calls.append("destroy"))
    tkinter = ModuleType("tkinter")
    tkinter.Tk = lambda: root
    filedialog = ModuleType("tkinter.filedialog")
    filedialog.askopenfilename = lambda **_kwargs: str(oversized)
    tkinter.filedialog = filedialog
    monkeypatch.setitem(sys.modules, "tkinter", tkinter)
    monkeypatch.setitem(sys.modules, "tkinter.filedialog", filedialog)
    monkeypatch.setattr(save_transfer, "is_browser", lambda: False)

    with pytest.raises(ValueError, match="1 MB limit"):
        save_transfer.pick_desktop_import_text()
    assert calls == ["withdraw", "destroy"]


def test_desktop_import_picker_returns_none_on_cancel_and_reads_utf8(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    import sys
    from types import ModuleType, SimpleNamespace

    path = tmp_path / "valid.json"
    path.write_text('{"name": "orca"}', encoding="utf-8")
    selected = [""]
    root = SimpleNamespace(withdraw=lambda: None, destroy=lambda: None)
    tkinter = ModuleType("tkinter")
    tkinter.Tk = lambda: root
    filedialog = ModuleType("tkinter.filedialog")
    filedialog.askopenfilename = lambda **_kwargs: selected[0]
    tkinter.filedialog = filedialog
    monkeypatch.setitem(sys.modules, "tkinter", tkinter)
    monkeypatch.setitem(sys.modules, "tkinter.filedialog", filedialog)
    monkeypatch.setattr(save_transfer, "is_browser", lambda: False)

    assert save_transfer.pick_desktop_import_text() is None
    selected[0] = str(path)
    assert save_transfer.pick_desktop_import_text() == '{"name": "orca"}'
