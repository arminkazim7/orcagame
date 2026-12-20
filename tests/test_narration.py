import sys
import threading
import types

from orca_game.narration import Narrator


class FakeSpeechSynthesis:
    def __init__(self):
        self.spoken = []
        self.cancelled = 0

    def cancel(self):
        self.cancelled += 1

    def speak(self, utterance):
        self.spoken.append(utterance.text)


def test_browser_narrator_uses_web_speech_api(monkeypatch):
    speech = FakeSpeechSynthesis()

    class Utterance:
        @classmethod
        def new(cls):
            return cls()

    browser_platform = types.ModuleType("platform")
    browser_platform.window = types.SimpleNamespace(
        speechSynthesis=speech,
        SpeechSynthesisUtterance=Utterance,
    )
    monkeypatch.setitem(sys.modules, "platform", browser_platform)
    monkeypatch.setattr(sys, "platform", "emscripten")

    narrator = Narrator(enabled=True)
    assert narrator.available
    assert narrator.backend == "browser Web Speech API"
    narrator.speak("Choose a world.")
    assert speech.spoken == ["Choose a world."]
    assert speech.cancelled == 1
    narrator.close()
    assert speech.cancelled == 2


def test_browser_narrator_handles_missing_web_speech(monkeypatch):
    browser_platform = types.ModuleType("platform")
    browser_platform.window = types.SimpleNamespace(speechSynthesis=None)
    monkeypatch.setitem(sys.modules, "platform", browser_platform)
    monkeypatch.setattr(sys, "platform", "emscripten")

    narrator = Narrator(enabled=True)
    assert not narrator.available
    assert "speechSynthesis" in narrator.error



def install_fake_screen_reader(monkeypatch, active=True):
    spoken = []
    delivered = threading.Event()

    class FakeAuto:
        def get_first_available_output(self):
            return self if active else None

        def output(self, message):
            spoken.append(message)
            delivered.set()

    package = types.ModuleType("accessible_output3")
    outputs = types.ModuleType("accessible_output3.outputs")
    auto = types.ModuleType("accessible_output3.outputs.auto")
    auto.Auto = FakeAuto
    monkeypatch.setitem(sys.modules, "accessible_output3", package)
    monkeypatch.setitem(sys.modules, "accessible_output3.outputs", outputs)
    monkeypatch.setitem(sys.modules, "accessible_output3.outputs.auto", auto)
    return spoken, delivered


def test_desktop_narrator_uses_active_native_screen_reader(monkeypatch):
    spoken, delivered = install_fake_screen_reader(monkeypatch, active=True)
    monkeypatch.setattr(sys, "platform", "win32")

    narrator = Narrator(enabled=True)
    assert narrator.available
    narrator.speak("Screen reader announcement")
    assert delivered.wait(1.0)
    narrator.close()
    assert spoken == ["Screen reader announcement"]


def test_desktop_narrator_falls_back_to_system_speech_without_active_reader(monkeypatch):
    spoken, delivered = install_fake_screen_reader(monkeypatch, active=False)
    monkeypatch.setattr(sys, "platform", "linux")

    class FakeSpeechEngine:
        def stop(self):
            pass

        def say(self, message):
            spoken.append(message)

        def runAndWait(self):
            delivered.set()

    pyttsx3 = types.ModuleType("pyttsx3")
    pyttsx3.init = FakeSpeechEngine
    monkeypatch.setitem(sys.modules, "pyttsx3", pyttsx3)

    narrator = Narrator(enabled=True)
    narrator.speak("Fallback announcement")
    assert delivered.wait(1.0)
    assert narrator.backend == "system speech synthesis"
    narrator.close()
    assert spoken == ["Fallback announcement"]
