"""Desktop and Pygbag browser file-transfer helpers for portable JSON saves."""

from __future__ import annotations

import sys
from pathlib import Path


def is_browser() -> bool:
    return sys.platform == "emscripten"


def open_import_picker() -> None:
    if is_browser():
        from platform import window
        window.dlg_multifile.hidden = False
        return
    raise RuntimeError("The desktop import picker requires a file-selection callback.")


def add_browser_upload_listener(callback) -> None:
    if not is_browser():
        raise RuntimeError("Browser upload events are only available in Pygbag.")
    from platform import EventTarget
    EventTarget.addEventListener(None, "upload", callback)


def download_browser_text(text: str, filename: str = "orca-adventure-save.json") -> str:
    if not is_browser():
        raise RuntimeError("Browser download is only available in Pygbag.")
    Path(filename).write_text(text, encoding="utf-8")
    from platform import window
    window.MM.download(filename)
    return filename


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
        return Path(path).read_text(encoding="utf-8") if path else None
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
