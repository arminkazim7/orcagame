from orca_game.controls import InputState


def test_keyboard_aliases_map_to_expected_actions():
    controls = InputState()
    controls.press_key("A")
    controls.press_key("space")
    controls.press_key("q")

    assert controls.is_down("left")
    assert controls.is_down("up")
    assert controls.is_down("sonar")


def test_releasing_a_key_does_not_release_other_keys_for_same_action():
    controls = InputState()
    controls.press_key("a")
    controls.press_key("left")
    controls.release_key("a")

    assert controls.is_down("left")


def test_release_all_clears_held_controls():
    controls = InputState()
    controls.press_key("d")
    controls.press_key("space")
    controls.release_all()

    assert not controls.is_down("right")
    assert not controls.is_down("up")



def test_custom_bindings_remap_actions_and_reject_duplicate_keys():
    controls = InputState()
    controls.configure_bindings({
        "left": "j", "right": "l", "up": "i", "down": "k",
        "shoot": "u", "interact": "o", "sonar": "p",
        "call_whistle": "h", "call_pulse": "n", "call_contact": "m",
    })
    controls.press_key("j")
    controls.press_key("p")
    assert controls.is_down("left")
    assert controls.is_down("sonar")
    assert not controls.is_down("right")
    try:
        controls.configure_bindings({**controls.bindings, "right": "j"})
    except ValueError:
        pass
    else:
        raise AssertionError("duplicate key bindings must be rejected")


def test_two_players_can_use_independent_bindings():
    player_one = InputState()
    player_two = InputState()
    player_one.configure_bindings({"left": "a", "right": "d", "up": "w", "down": "s", "shoot": "x", "interact": "e", "sonar": "q", "call_whistle": "c", "call_pulse": "v", "call_contact": "b"})
    player_two.configure_bindings({"left": "j", "right": "l", "up": "i", "down": "k", "shoot": "u", "interact": "o", "sonar": "p", "call_whistle": "h", "call_pulse": "n", "call_contact": "m"})
    player_two.press_key("j")
    assert player_two.is_down("left")
    assert not player_one.is_down("left")
