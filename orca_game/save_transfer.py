"""Desktop and Pygbag browser file-transfer helpers for portable JSON saves.

Requirements: OG-PERSIST-003.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

MAX_TRANSFER_BYTES = 1_000_000


def _validate_transfer_text(text: str) -> None:
    if type(text) is not str:
        raise ValueError("Portable save transfer content must be text.")
    if len(text.encode("utf-8")) > MAX_TRANSFER_BYTES:
        raise ValueError("Portable save transfer exceeds the 1 MB limit.")


def _validate_browser_filename(filename: str) -> None:
    if (
        type(filename) is not str or not filename
        or filename in (".", "..") or "/" in filename or "\\" in filename
        or filename.lower().endswith(".json") is False
        or any(ord(char) < 32 or ord(char) == 127 for char in filename)
    ):
        raise ValueError("Browser export filename must be a safe JSON basename.")


def is_browser() -> bool:
    return sys.platform == "emscripten"


def open_import_picker() -> None:
    if is_browser():
        from platform import window
        window.dlg_multifile.hidden = False
        return
    raise RuntimeError("The desktop import picker requires a file-selection callback.")


def add_browser_upload_listener(callback) -> None:
    if not callable(callback):
        raise ValueError("Browser upload callback must be callable.")
    if not is_browser():
        raise RuntimeError("Browser upload events are only available in Pygbag.")
    from platform import EventTarget
    EventTarget.addEventListener(None, "upload", callback)


def download_browser_text(text: str, filename: str = "orca-adventure-save.json") -> str:
    _validate_transfer_text(text)
    _validate_browser_filename(filename)
    if not is_browser():
        raise RuntimeError("Browser download is only available in Pygbag.")
    Path(filename).write_text(text, encoding="utf-8")
    from platform import window
    window.MM.download(filename)
    return filename


def write_desktop_export(path: str | Path, text: str) -> None:
    """Atomically replace a desktop export without truncating an existing save."""
    _validate_transfer_text(text)
    destination = Path(path)
    if not destination.name:
        raise ValueError("Desktop export destination must name a file.")
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as stream:
            temporary_path = Path(stream.name)
            stream.write(text)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_path, destination)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def pick_desktop_import_text() -> str | None:
    if is_browser():
        raise RuntimeError("Use the Pygbag upload event for browser imports.")
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception as error:
        raise RuntimeError(f"Native file picker is unavailable: {error}") from error
    root = tk.Tk()
    root.withdraw()
    try:
        path = filedialog.askopenfilename(
            title="Import Orca Adventure save",
            filetypes=(("JSON saves", "*.json"), ("All files", "*.*")),
        )
        if not path:
            return None
        with Path(path).open("rb") as stream:
            content = stream.read(MAX_TRANSFER_BYTES + 1)
        if len(content) > MAX_TRANSFER_BYTES:
            raise ValueError("Portable save import exceeds the 1 MB limit.")
        try:
            return content.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ValueError("Portable save import must be UTF-8 text.") from error
    finally:
        root.destroy()


def pick_desktop_export_path() -> Path | None:
    if is_browser():
        raise RuntimeError("Use the Pygbag download flow for browser exports.")
    try:
        import tkinter as tk
        from tkinter import filedialog
    except Exception as error:
        raise RuntimeError(f"Native file picker is unavailable: {error}") from error
    root = tk.Tk()
    root.withdraw()
    try:
        path = filedialog.asksaveasfilename(
            title="Export Orca Adventure save",
            defaultextension=".json",
            initialfile="orca-adventure-save.json",
            filetypes=(("JSON saves", "*.json"),),
        )
        return Path(path) if path else None
    finally:
        root.destroy()
