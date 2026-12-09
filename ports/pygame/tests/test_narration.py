import sys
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
