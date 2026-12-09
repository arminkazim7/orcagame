"""Keyboard-to-action mapping, independent of the Pygame event system."""

from __future__ import annotations

from dataclasses import dataclass, field

KEY_TO_ACTION = {
    "a": "left",
    "left": "left",
    "d": "right",
    "right": "right",
    "w": "up",
    "space": "up",
    "up": "up",
    "s": "down",
    "down": "down",
    "x": "shoot",
    "f": "shoot",
    "e": "interact",
    "q": "sonar",
    "c": "call_whistle",
    "v": "call_pulse",
    "b": "call_contact",
    "1": "call_whistle",
    "2": "call_pulse",
    "right ctrl": "shoot",
    "right shift": "interact",
    "right alt": "sonar",
}


@dataclass(slots=True)
class InputState:
    """Tracks held game actions; callers feed it normalized key names."""

    held_keys: set[str] = field(default_factory=set)

    def press_key(self, key_name: str) -> None:
        self.held_keys.add(key_name.lower())

    def release_key(self, key_name: str) -> None:
        self.held_keys.discard(key_name.lower())

    def release_all(self) -> None:
        self.held_keys.clear()

    def is_down(self, action: str) -> bool:
        return any(KEY_TO_ACTION.get(key) == action for key in self.held_keys)

    def pressed_actions(self) -> frozenset[str]:
        return frozenset(
            action for key in self.held_keys
            if (action := KEY_TO_ACTION.get(key)) is not None
        )
