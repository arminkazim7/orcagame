from orca_game.controls import InputState, PLAYER_TWO_DEFAULT_ACTION_BINDINGS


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



def test_player_two_defaults_match_javascript_coop_keyboard_layout():
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    player_two = InputState()
    player_two.configure_bindings(DEFAULT_CONTROL_BINDINGS["player2"])
    cases = {
        "left": ("left", "left"),
        "right": ("right", "right"),
        "up": ("up", "up"),
        "down": ("down", "down"),
        "shoot": ("enter", "shoot"),
        "interact": ("keypad 0", "interact"),
        "sonar": ("keypad decimal", "sonar"),
        "call_whistle": ("keypad multiply", "call_whistle"),
        "call_pulse": ("keypad add", "call_pulse"),
        "call_contact": ("keypad subtract", "call_contact"),
    }
    for key, action in cases.values():
        player_two.release_all()
        player_two.press_key(key)
        assert player_two.is_down(action), (key, action)

    for alias in ("keypad enter", "/", "slash"):
        player_two.release_all()
        player_two.press_key(alias)
        assert player_two.is_down("shoot")


def test_default_player_two_layout_keeps_legacy_interaction_aliases():
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    player_two = InputState()
    player_two.configure_bindings(DEFAULT_CONTROL_BINDINGS["player2"])
    for key in ("e", "right shift"):
        player_two.release_all()
        player_two.press_key(key)
        assert player_two.is_down("interact")

    player_two.release_all()
    player_two.press_key("right ctrl")
    assert player_two.is_down("shoot")


def test_player_two_keypad_aliases_are_normalized_consistently():
    player_two = InputState()
    player_two.configure_bindings({
        "left": "left", "right": "right", "up": "up", "down": "down",
        "shoot": "enter", "interact": "keypad 0", "sonar": "keypad decimal",
        "call_whistle": "keypad multiply", "call_pulse": "keypad add",
        "call_contact": "keypad subtract",
    })
    for physical_name, action in (
        ("kp 0", "interact"), ("keypad .", "sonar"), ("kp *", "call_whistle"),
        ("keypad plus", "call_pulse"), ("keypad minus", "call_contact"),
    ):
        player_two.release_all()
        player_two.press_key(physical_name)
        assert player_two.is_down(action)



def test_player_two_code_default_matches_saved_default_bindings():
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    assert PLAYER_TWO_DEFAULT_ACTION_BINDINGS == DEFAULT_CONTROL_BINDINGS["player2"]
