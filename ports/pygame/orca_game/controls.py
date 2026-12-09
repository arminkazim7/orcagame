"""Keyboard-to-action mapping, independent of the Pygame event system."""

from __future__ import annotations

from dataclasses import dataclass, field

KEY_TO_ACTION = {
    "a": "left", "left": "left",
    "d": "right", "right": "right",
    "w": "up", "space": "up", "up": "up",
    "s": "down", "down": "down",
    "x": "shoot", "f": "shoot", "e": "interact", "q": "sonar",
    "c": "call_whistle", "v": "call_pulse", "b": "call_contact",
    "1": "call_whistle", "2": "call_pulse",
    "right ctrl": "shoot", "right shift": "interact", "right alt": "sonar",
}

DEFAULT_ACTION_BINDINGS = {
    "left": "a", "right": "d", "up": "w", "down": "s",
    "shoot": "x", "interact": "e", "sonar": "q",
    "call_whistle": "c", "call_pulse": "v", "call_contact": "b",
}


@dataclass(slots=True)
class InputState:
    """Tracks held game actions using per-player configurable key bindings."""

    held_keys: set[str] = field(default_factory=set)
    bindings: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_ACTION_BINDINGS))

    def configure_bindings(self, bindings: dict[str, str]) -> None:
        if set(bindings) != set(DEFAULT_ACTION_BINDINGS):
            raise ValueError("Bindings must define every supported action.")
        normalized = {action: str(key).lower() for action, key in bindings.items()}
        if any(not key for key in normalized.values()) or len(set(normalized.values())) != len(normalized):
            raise ValueError("Each action must have a distinct, non-empty key.")
        if normalized != self.bindings:
            self.bindings = normalized
            self.release_all()

    def press_key(self, key_name: str) -> None:
        self.held_keys.add(key_name.lower())

    def release_key(self, key_name: str) -> None:
        self.held_keys.discard(key_name.lower())

    def release_all(self) -> None:
        self.held_keys.clear()

    def action_for_key(self, key_name: str) -> str | None:
        key = key_name.lower()
        for action, binding in self.bindings.items():
            if binding == key:
                return action
        # Keep legacy aliases for callers using an uncustomized default map.
        if self.bindings == DEFAULT_ACTION_BINDINGS:
            return KEY_TO_ACTION.get(key)
        return None

    def accepts_key(self, key_name: str) -> bool:
        return self.action_for_key(key_name) is not None

    def is_down(self, action: str) -> bool:
        return any(self.action_for_key(key) == action for key in self.held_keys)

    def pressed_actions(self) -> frozenset[str]:
        return frozenset(
            action for key in self.held_keys
            if (action := self.action_for_key(key)) is not None
        )
