"""Keyboard-to-action mapping, independent of the Pygame event system.

Requirements: OG-INPUT-001, OG-INPUT-002.
"""

from __future__ import annotations

from dataclasses import dataclass, field

KEY_NAME_ALIASES = {
    "keypad enter": "enter", "return": "enter", "/": "enter", "slash": "enter",
    "kp 0": "keypad 0", "keypad .": "keypad decimal", "kp .": "keypad decimal",
    "keypad *": "keypad multiply", "kp *": "keypad multiply",
    "keypad +": "keypad add", "keypad plus": "keypad add", "kp +": "keypad add",
    "keypad -": "keypad subtract", "keypad minus": "keypad subtract", "kp -": "keypad subtract",
    "keypad /": "keypad divide", "keypad divide": "keypad divide", "kp /": "keypad divide",
}


def normalize_key_name(key_name: str) -> str:
    key = str(key_name).strip().lower()
    return KEY_NAME_ALIASES.get(key, key)


KEY_TO_ACTION = {
    "a": "left", "left": "left",
    "d": "right", "right": "right",
    "w": "up", "space": "up", "up": "up",
    "s": "down", "down": "down",
    "x": "shoot", "f": "shoot", "e": "interact", "q": "sonar",
    "c": "call_whistle", "v": "call_pulse", "b": "call_contact",
    # Player 2's default keyboard is also accepted by an uncustomized input
    # state, preserving the legacy shared InputState API used by game callers.
    "right ctrl": "shoot", "right shift": "interact", "right alt": "sonar",
    "1": "call_whistle", "2": "call_pulse", "3": "call_contact",
}

DEFAULT_ACTION_BINDINGS = {
    "left": "a", "right": "d", "up": "w", "down": "s",
    "shoot": "x", "interact": "e", "sonar": "q",
    "call_whistle": "c", "call_pulse": "v", "call_contact": "b",
    "shade_record": "r", "shade_play": "t",
}

# Keep this layout aligned with save_data.DEFAULT_CONTROL_BINDINGS["player2"].
PLAYER_TWO_DEFAULT_ACTION_BINDINGS = {
    # Current source-compatible keypad layout from save_data.DEFAULT_CONTROL_BINDINGS.
    "left": "left", "right": "right", "up": "up", "down": "down",
    "shoot": "enter", "interact": "keypad 0", "sonar": "keypad decimal",
    "call_whistle": "keypad multiply", "call_pulse": "keypad add",
    "call_contact": "keypad subtract",
    "shade_record": "keypad divide", "shade_play": "keypad 5",
}


@dataclass(slots=True)
class InputState:
    """Tracks held game actions using per-player configurable key bindings."""

    held_keys: set[str] = field(default_factory=set)
    bindings: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_ACTION_BINDINGS))

    def configure_bindings(self, bindings: dict[str, str]) -> None:
        if not isinstance(bindings, dict) or not set(bindings).issubset(DEFAULT_ACTION_BINDINGS):
            raise ValueError("Bindings may only define supported actions.")
        normalized = {
            action: normalize_key_name(bindings.get(action, default))
            for action, default in DEFAULT_ACTION_BINDINGS.items()
        }
        if any(not key for key in normalized.values()) or len(set(normalized.values())) != len(normalized):
            raise ValueError("Each action must have a distinct, non-empty key.")
        if normalized != self.bindings:
            self.bindings = normalized
            self.release_all()

    def press_key(self, key_name: str) -> None:
        self.held_keys.add(normalize_key_name(key_name))

    def release_key(self, key_name: str) -> None:
        self.held_keys.discard(normalize_key_name(key_name))

    def release_all(self) -> None:
        self.held_keys.clear()

    def action_for_key(self, key_name: str) -> str | None:
        key = normalize_key_name(key_name)
        for action, binding in self.bindings.items():
            if binding == key:
                return action
        # Preserve the source runtime's cross-player aliases for either built-in
        # default layout. Custom remaps remain strict and never inherit aliases.
        if self.bindings in (DEFAULT_ACTION_BINDINGS, PLAYER_TWO_DEFAULT_ACTION_BINDINGS):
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
