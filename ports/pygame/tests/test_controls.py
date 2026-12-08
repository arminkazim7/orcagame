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
