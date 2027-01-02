"""Screen-reader announcements and speech output for desktop and Pygbag.

Desktop builds prefer installed screen-reader speech/Braille APIs through
accessible-output3, then fall back to the operating system speech engine.
Pygbag uses the browser Web Speech API; no desktop speech dependency is loaded
in WebAssembly builds.


Requirements: OG-NARRATION-001.
"""
from __future__ import annotations

import queue
import sys
import threading


def _browser_available() -> bool:
    if sys.platform != "emscripten":
        return False
    try:
        from platform import window
        return bool(window.speechSynthesis and window.SpeechSynthesisUtterance)
    except Exception:
        return False


def _browser_speak(message: str) -> None:
    from platform import window
    synthesis = window.speechSynthesis
    constructor = window.SpeechSynthesisUtterance
    try:
        utterance = constructor.new()
    except AttributeError:
        utterance = constructor()
    utterance.text = message[:500]
    synthesis.cancel()
    synthesis.speak(utterance)


class Narrator:
    """Deliver concise UI announcements without blocking the Pygame frame loop."""

    def __init__(self, enabled: bool = False) -> None:
        self.enabled = bool(enabled)
        self.available = False
        self.error = ""
        self.backend = ""
        self._browser = sys.platform == "emscripten"
        self._queue: queue.Queue[str | None] = queue.Queue(maxsize=8)
        self._thread: threading.Thread | None = None
        self._attempted = False
        if self.enabled:
            self._start()

    def _start(self) -> None:
        if self._attempted:
            return
        self._attempted = True
        if self._browser:
            self.available = _browser_available()
            self.backend = "browser Web Speech API" if self.available else ""
            if not self.available:
                self.error = "This browser does not expose speechSynthesis."
            return
        try:
            import accessible_output3.outputs.auto  # noqa: F401
            self.backend = "installed screen reader"
        except Exception:
            try:
                import pyttsx3  # noqa: F401
                self.backend = "system speech synthesis"
            except Exception as exc:
                self.error = str(exc)
                return
        self.available = True
        self._thread = threading.Thread(target=self._run, name="orca-narrator", daemon=True)
        self._thread.start()

    def _run(self) -> None:
        engine = None
        screen_reader = False
        try:
            try:
                from accessible_output3.outputs.auto import Auto
                candidate = Auto()
                if candidate.get_first_available_output() is not None:
                    engine = candidate
                    screen_reader = True
                else:
                    import pyttsx3
                    engine = pyttsx3.init()
                    self.backend = "system speech synthesis"
            except Exception:
                import pyttsx3
                engine = pyttsx3.init()
                self.backend = "system speech synthesis"
            while True:
                message = self._queue.get()
                if message is None:
                    break
                if screen_reader:
                    engine.output(message)
                else:
                    engine.stop()
                    engine.say(message)
                    engine.runAndWait()
        except Exception as exc:
            self.available = False
            self.error = str(exc)
        finally:
            if engine is not None and not screen_reader:
                try:
                    engine.stop()
                except Exception:
                    pass

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = bool(enabled)
        if self.enabled and not self.available and not self._attempted:
            self._start()
        if not self.enabled and self._browser and self.available:
            try:
                from platform import window
                window.speechSynthesis.cancel()
            except Exception:
                pass

    def speak(self, message: str) -> None:
        if not self.enabled or not self.available or not message:
            return
        if self._browser:
            try:
                _browser_speak(message)
            except Exception as exc:
                self.available = False
                self.error = str(exc)
            return
        try:
            while self._queue.full():
                self._queue.get_nowait()
            self._queue.put_nowait(message[:500])
        except queue.Full:
            pass

    def close(self) -> None:
        if self._browser:
            if self.available:
                try:
                    from platform import window
                    window.speechSynthesis.cancel()
                except Exception:
                    pass
            return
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
            self._thread.join(timeout=1.0)
