"""Optional spoken UI narration for desktop accessibility.

Install the `accessibility` extra to enable local speech synthesis. The module
fails closed when the optional speech engine or an audio backend is unavailable.
"""
from __future__ import annotations

import queue
import threading


class Narrator:
    """Queue concise UI announcements without blocking the Pygame frame loop."""

    def __init__(self, enabled: bool = False) -> None:
        self.enabled = bool(enabled)
        self.available = False
        self.error = ""
        self._queue: queue.Queue[str | None] = queue.Queue(maxsize=8)
        self._thread: threading.Thread | None = None
        self._attempted = False
        if self.enabled:
            self._attempted = True
            try:
                import pyttsx3  # noqa: F401
                self.available = True
                self._thread = threading.Thread(target=self._run, name="orca-narrator", daemon=True)
                self._thread.start()
            except Exception as exc:
                self.error = str(exc)

    def _run(self) -> None:
        try:
            import pyttsx3
            engine = pyttsx3.init()
            while True:
                message = self._queue.get()
                if message is None:
                    break
                engine.stop()
                engine.say(message)
                engine.runAndWait()
        except Exception as exc:
            self.available = False
            self.error = str(exc)

    def set_enabled(self, enabled: bool) -> None:
        enabled = bool(enabled)
        if enabled and not self._attempted:
            self._attempted = True
            try:
                import pyttsx3  # noqa: F401
                self.available = True
                self._thread = threading.Thread(target=self._run, name="orca-narrator", daemon=True)
                self._thread.start()
            except Exception as exc:
                self.error = str(exc)
        self.enabled = enabled

    def speak(self, message: str) -> None:
        if not self.enabled or not self.available or not message:
            return
        try:
            while self._queue.full():
                self._queue.get_nowait()
            self._queue.put_nowait(message[:500])
        except queue.Full:
            pass

    def close(self) -> None:
        if self._thread is not None:
            while not self._queue.empty():
                try:
                    self._queue.get_nowait()
                except queue.Empty:
                    break
            try:
                self._queue.put_nowait(None)
            except queue.Full:
                pass
