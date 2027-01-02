"""Requirements: OG-PERSIST-001."""

import json

from orca_game.save_data import (
    SAVE_VERSION,
    SaveDataStore,
    default_save,
    migrate_save,
    validate_save,
)


def test_default_document_is_valid_and_versioned():
    data = default_save()
    assert data["version"] == SAVE_VERSION
    assert validate_save(data) == (True, [])


def test_store_round_trips_progression_and_avoids_redundant_writes(tmp_path):
    path = tmp_path / "nested" / "progress.json"
    store = SaveDataStore(path)
    data = default_save()
    data["profile_name"] = "Reef Pilot"
    data["completed_levels"] = [1, 2, 8]
    data["echo_cleared"] = [1, 3, 7]
    data["records"] = {"8": {"best_score": 4200, "completions": 2}}

    assert store.save_if_changed(data) is True
    assert store.save_if_changed(data) is False
    loaded = SaveDataStore(path).load()
    assert loaded == data


def test_save_store_recreates_file_removed_after_a_successful_load(tmp_path):
    path = tmp_path / "progress.json"
    store = SaveDataStore(path)
    data = default_save()
    data["profile_name"] = "Restored after external deletion"
    assert store.save_if_changed(data)
    assert store.load() == data

    path.unlink()
    assert store.load() == default_save()

    assert store.save_if_changed(data)
    assert json.loads(path.read_text(encoding="utf-8"))["profile_name"] == data["profile_name"]


def test_save_store_replace_failure_preserves_previous_file_and_cleans_temp(
    tmp_path, monkeypatch
):
    path = tmp_path / "progress.json"
    store = SaveDataStore(path)
    original = default_save()
    store.save(original)
    previous = path.read_bytes()
    replacement = default_save()
    replacement["profile_name"] = "Replacement profile"

    def fail_replace(_source, _target):
        raise OSError("injected replace failure")

    monkeypatch.setattr("orca_game.save_data.os.replace", fail_replace)
    import pytest
    with pytest.raises(OSError, match="injected replace failure"):
        store.save(replacement)

    assert path.read_bytes() == previous
    assert list(tmp_path.glob("progress.json.*.tmp")) == []


def test_unversioned_legacy_progress_is_migrated(tmp_path):
    legacy = {
        "profile_name": "Old Diver",
        "character": "fox",
        "difficulty": "hard",
        "completed_levels": [1, 4],
        "echo_cleared": [2],
        "options": {"large_text": True},
    }
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["profile_name"] == "Old Diver"
    assert migrated["options"]["large_text"] is True
    assert migrated["options"]["sonar_hints"] is True
    assert migrated["options"]["sound_radar_enabled"] is True
    assert migrated["options"]["sonar_captions_enabled"] is True
    store = SaveDataStore(tmp_path / "legacy.json")
    store.path.write_text(json.dumps(legacy), encoding="utf-8")
    assert store.load() == migrated


def test_invalid_or_future_save_is_rejected_without_overwriting_file(tmp_path):
    path = tmp_path / "progress.json"
    path.write_text('{"version":99,"important":"keep"}', encoding="utf-8")
    store = SaveDataStore(path)
    loaded = store.load()
    assert loaded == default_save()
    assert store.last_error
    assert store.save_if_changed(loaded) is False
    assert json.loads(path.read_text(encoding="utf-8"))["version"] == 99


def test_validation_rejects_duplicate_and_out_of_range_stage_ids():
    data = default_save()
    data["echo_cleared"] = [1, 1]
    valid, errors = validate_save(data)
    assert not valid
    assert any("echo_cleared" in error for error in errors)

    data = default_save()
    data["completed_levels"] = [22]
    valid, errors = validate_save(data)
    assert not valid
    assert any("completed_levels" in error for error in errors)


def test_save_write_is_atomic_and_creates_parent_directory(tmp_path):
    path = tmp_path / "profile" / "progress.json"
    store = SaveDataStore(path)
    store.save(default_save())
    assert path.is_file()
    assert list(path.parent.glob("*.tmp")) == []



def javascript_save(version=3):
    return {
        "version": version,
        "savedAt": "2026-12-09T08:00:00.000Z",
        "player": {
            "name": "JavaScript Explorer",
            "colour": "#168AAD",
            "characterType": "fox",
            "badges": [1, 4],
            "journalSpecies": [],
        },
        "difficulty": "hard",
        "settings": {"soundRadarEnabled": False, "sonarCaptionsEnabled": False, "musicEnabled": False, "soundEnabled": True},
        "progression": {
            "totalLevels": 21,
            "bonusStages": 7,
            "currentLevel": 5,
            "unlockedLevels": [1, 2, 3, 4, 5],
            "completedLevels": {
                "1": {"easy": True, "hard": True},
                "3": {"easy": True, "hard": False},
                "5": {"easy": False, "hard": False},
            },
            "records": {
                "easy": {
                    "1": {"completions": 2, "bestScore": 1200, "bestTime": 75},
                    "3": {"completions": 1, "bestScore": 800, "bestTime": 90},
                },
                "hard": {
                    "1": {"completions": 1, "bestScore": 1700, "bestTime": 80},
                    "3": {"completions": 0, "bestScore": 0, "bestTime": 95},
                },
            },
            "goldLevels": [],
            "unlockedBosses": ["coral-warden"],
            "defeatedBosses": [],
            "orcalordUnlocked": False,
            "bonusCampaignUnlocked": False,
            "completedBonusLevels": [1, 3, 7],
            "finalStageCompleted": False,
        },
        "score": 900,
        "lives": 2,
        "deathCount": 4,
        "levelStart": {"x": 80, "y": 300},
        "activePowerUp": None,
        "powerUpProtectionHits": 0,
        "checkpoint": None,
        "nextBonusLifeThreshold": 10000,
        "awardedBonusLifeThresholds": [],
        "gameplayState": {"world": {"level": 5, "encounter": {}}},
    }


def test_javascript_save_manager_versions_one_to_three_migrate_progress():
    for version in (1, 2, 3):
        migrated = migrate_save(javascript_save(version))

        assert migrated["version"] == SAVE_VERSION
        assert migrated["profile_name"] == "JavaScript Explorer"
        assert migrated["character"] == "fox"
        assert migrated["difficulty"] == "hard"
        assert migrated["completed_levels"] == [1, 3]
        assert migrated["echo_cleared"] == [1, 3, 7]
        assert migrated["convergence_complete"] is False
        assert migrated["records"] == {
            "1": {"best_score": 1700, "completions": 3, "best_time": 75.0},
            "3": {"best_score": 800, "completions": 1, "best_time": 90.0},
        }
        assert migrated["options"]["sonar_hints"] is False
        assert migrated["options"]["music_enabled"] is False
        assert migrated["options"]["sound_enabled"] is True


def test_javascript_save_is_migrated_when_loaded_from_desktop_store(tmp_path):
    path = tmp_path / "javascript-export.json"
    path.write_text(json.dumps(javascript_save()), encoding="utf-8")
    store = SaveDataStore(path)

    loaded = store.load()

    assert loaded["profile_name"] == "JavaScript Explorer"
    assert loaded["completed_levels"] == [1, 3]
    assert store.last_error is None


class FakeLocalStorage:
    def __init__(self):
        self.items = {}

    def getItem(self, key):
        return self.items.get(key)

    def setItem(self, key, value):
        self.items[key] = value

    def removeItem(self, key):
        self.items.pop(key, None)


def test_progress_store_uses_injected_browser_local_storage():
    storage = FakeLocalStorage()
    store = SaveDataStore(browser_storage=storage)
    data = default_save()
    data["profile_name"] = "Browser Explorer"
    data["completed_levels"] = [1, 2]

    assert store.load() == default_save()
    assert store.save_if_changed(data)
    assert SaveDataStore(browser_storage=storage).load() == data



def test_browser_save_store_recreates_key_removed_after_a_successful_load():
    from orca_game.save_data import BROWSER_PROGRESS_KEY

    storage = FakeLocalStorage()
    store = SaveDataStore(browser_storage=storage)
    data = default_save()
    data["profile_name"] = "Restored browser profile"
    assert store.save_if_changed(data)
    assert store.load() == data

    storage.removeItem(BROWSER_PROGRESS_KEY)
    assert store.load() == default_save()

    assert store.save_if_changed(data)
    assert json.loads(storage.getItem(BROWSER_PROGRESS_KEY))["profile_name"] == data["profile_name"]


def test_version_one_pygame_progress_migrates_to_current_version():
    old = default_save()
    old["version"] = 1

    migrated = migrate_save(old)

    assert migrated["version"] == SAVE_VERSION
    assert validate_save(migrated) == (True, [])


def test_portable_import_recognizes_javascript_save_without_converting_live_run():
    from orca_game.save_data import parse_portable_save

    progress, resume, source = parse_portable_save(json.dumps(javascript_save()))

    assert source == "JavaScript save (progress/profile only)"
    assert progress["completed_levels"] == [1, 3]
    assert resume is None


def test_javascript_sonar_caption_setting_maps_without_sound_radar_override():
    data = javascript_save()
    data["settings"] = {"soundRadarEnabled": True, "sonarCaptionsEnabled": False}

    migrated = migrate_save(data)

    assert migrated["options"]["sonar_hints"] is False



def test_v2_pygame_progress_migrates_with_audio_defaults():
    old = default_save()
    old["version"] = 2
    old["options"].pop("music_enabled")
    old["options"].pop("sound_enabled")

    migrated = migrate_save(old)

    assert migrated["version"] == SAVE_VERSION
    assert migrated["options"]["music_enabled"] is True
    assert migrated["options"]["sound_enabled"] is True
    assert validate_save(migrated) == (True, [])



def test_browser_progress_v2_key_migrates_to_v3_storage_key():
    from orca_game.save_data import BROWSER_PROGRESS_KEY

    storage = FakeLocalStorage()
    old = default_save()
    old["version"] = 2
    old["options"].pop("music_enabled")
    old["options"].pop("sound_enabled")
    storage.items["orca-adventure:pygame:progress:v2"] = json.dumps(old)

    loaded = SaveDataStore(browser_storage=storage).load()

    assert loaded["version"] == SAVE_VERSION
    assert loaded["options"]["music_enabled"] is True
    assert loaded["options"]["sound_enabled"] is True
    assert BROWSER_PROGRESS_KEY in storage.items
    assert json.loads(storage.items[BROWSER_PROGRESS_KEY])["version"] == SAVE_VERSION


def test_v3_profile_save_migrates_with_new_customization_defaults():
    legacy = default_save()
    legacy["version"] = 3
    legacy.pop("profile_title")
    legacy.pop("palette")
    legacy.pop("tide_records")
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["profile_title"] == "Ocean Explorer"
    assert migrated["palette"] == "ocean"
    assert migrated["tide_records"] == {}


def test_tide_trial_best_times_are_validated_and_persisted(tmp_path):
    data = default_save()
    data["tide_records"] = {
        "2026-12-09:hard": {"best_time_ms": 42350, "clears": 2}
    }
    assert validate_save(data) == (True, [])
    store = SaveDataStore(tmp_path / "tide-progress.json")
    store.save(data)
    assert SaveDataStore(store.path).load()["tide_records"] == data["tide_records"]

    data["tide_records"]["not-a-date:hard"] = {"best_time_ms": 1, "clears": 1}
    valid, errors = validate_save(data)
    assert not valid
    assert any("tide_records" in error for error in errors)

def test_v4_profile_save_migrates_with_cosmetic_defaults_and_preserves_progress():
    old = default_save()
    old["version"] = 4
    old["completed_levels"] = [2, 7, 19]
    old.pop("profile_palette")
    old.pop("trail_style")
    old.pop("victory_effect")
    migrated = migrate_save(old)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["profile_palette"] == "classic"
    assert migrated["trail_style"] == "bubbles"
    assert migrated["victory_effect"] == "aurora"
    assert migrated["completed_levels"] == [2, 7, 19]
    assert validate_save(migrated) == (True, [])


def test_profile_cosmetics_are_validated():
    data = default_save()
    data.update(profile_palette="arctic", trail_style="stardust", victory_effect="burst")
    assert validate_save(data) == (True, [])
    data["profile_palette"] = "invisible"
    valid, errors = validate_save(data)
    assert not valid
    assert any("profile_palette" in error for error in errors)


def test_browser_progress_v4_key_migrates_to_v5_storage_key():
    from orca_game.save_data import BROWSER_PROGRESS_KEY
    storage = FakeLocalStorage()
    old = default_save()
    old["version"] = 4
    old.pop("profile_palette")
    old.pop("trail_style")
    old.pop("victory_effect")
    storage.items["orca-adventure:pygame:progress:v4"] = json.dumps(old)
    loaded = SaveDataStore(browser_storage=storage).load()
    assert loaded["version"] == SAVE_VERSION
    assert loaded["profile_palette"] == "classic"
    assert BROWSER_PROGRESS_KEY in storage.items



def test_v13_progress_migrates_with_easy_defaults_and_new_explorer_tracking():
    legacy = default_save()
    legacy["version"] = 13
    legacy["completed_levels"] = [1, 2, 3]
    legacy["hard_completed_levels"] = [3]
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["easy_completed_levels"] == [1, 2]
    assert migrated["hard_completed_levels"] == [3]
    assert migrated["explorer_completed_levels"] == []
    assert validate_save(migrated) == (True, [])


def test_new_accessibility_settings_and_layout_are_valid_and_persisted():
    data = default_save()
    data["options"]["screen_reader"] = True
    data["control_bindings"]["player1"]["left"] = "j"
    data["touch_layout"]["left"] = [0.5, 0.5]
    assert validate_save(data) == (True, [])
    migrated = migrate_save(data)
    assert migrated["options"]["screen_reader"] is True
    assert migrated["control_bindings"]["player1"]["left"] == "j"
    assert migrated["touch_layout"]["left"] == [0.5, 0.5]


def test_legacy_v5_progress_migrates_with_default_accessibility_layouts():
    legacy = default_save()
    legacy["version"] = 5
    legacy.pop("control_bindings")
    legacy.pop("touch_layout")
    legacy["options"].pop("screen_reader")
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["options"]["screen_reader"] is False
    assert migrated["control_bindings"]["player1"]["left"] == "a"
    assert migrated["touch_layout"]["left"] == [0.09, 0.88]



def test_v6_accessibility_save_migrates_with_player_two_touch_defaults():
    data = default_save()
    data["version"] = 6
    data.pop("touch_layout_player2")
    migrated = migrate_save(data)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["touch_layout_player2"]["left"] == [0.91, 0.66]
    assert validate_save(migrated) == (True, [])


def test_both_player_touch_layouts_are_validated_and_persisted():
    data = default_save()
    data["touch_layout_player2"]["left"] = [0.8, 0.5]
    assert validate_save(data) == (True, [])
    data["touch_layout_player2"]["left"] = [1.2, 0.5]
    valid, errors = validate_save(data)
    assert not valid
    assert any("touch_layout_player2" in error for error in errors)



def test_difficulty_completion_lists_are_validated_and_round_trip():
    save = default_save()
    save["completed_levels"] = [1, 2, 3]
    save["explorer_completed_levels"] = [1]
    save["easy_completed_levels"] = [2]
    save["hard_completed_levels"] = [3]
    assert validate_save(save) == (True, [])
    restored = migrate_save(save)
    assert restored["explorer_completed_levels"] == [1]
    assert restored["easy_completed_levels"] == [2]
    assert restored["hard_completed_levels"] == [3]
    invalid = dict(save, explorer_completed_levels=[22])
    assert validate_save(invalid)[0] is False


def test_campaign_badges_are_validated_and_round_trip_in_progress_saves():
    save = default_save()
    save["badges"] = [1, 7, 21]
    assert validate_save(save) == (True, [])
    assert migrate_save(save)["badges"] == [1, 7, 21]

    duplicate = dict(save, badges=[1, 1])
    assert validate_save(duplicate)[0] is False
    out_of_range = dict(save, badges=[22])
    assert validate_save(out_of_range)[0] is False


def test_legacy_v8_progress_migrates_without_losing_existing_fields():
    legacy = default_save()
    legacy["version"] = 8
    legacy["completed_levels"] = [1, 2]
    legacy.pop("badges")
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["completed_levels"] == [1, 2]
    assert migrated["badges"] == []


def test_javascript_profile_badges_are_imported():
    from orca_game.save_data import migrate_javascript_save

    javascript = {
        "version": 3,
        "player": {"name": "Badge Diver", "characterType": "orca", "badges": [2, 5, 21]},
        "progression": {"completedLevels": {}},
    }
    migrated = migrate_javascript_save(javascript)
    assert migrated["badges"] == [2, 5, 21]


def test_version_ten_save_migrates_orcalord_fields_and_derives_unlock():
    legacy = default_save()
    legacy["version"] = 10
    legacy["hard_completed_levels"] = list(range(1, 22))
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["hard_completed_levels"] == list(range(1, 22))
    assert migrated["orcalord_unlocked"] is True


def test_orcalord_fields_round_trip_through_portable_json():
    from orca_game.save_data import create_portable_save, parse_portable_save

    progress = default_save()
    progress["hard_completed_levels"] = list(range(1, 22))
    progress["orcalord_unlocked"] = True
    envelope = create_portable_save(progress)
    restored, resume, source = parse_portable_save(json.dumps(envelope))
    assert resume is None
    assert source == "Pygame transfer"
    assert restored["hard_completed_levels"] == list(range(1, 22))
    assert restored["orcalord_unlocked"] is True


def test_javascript_profile_import_carries_orcalord_and_hard_completions():
    from orca_game.save_data import migrate_javascript_save

    javascript = {
        "version": 3,
        "player": {"name": "Orcalord Diver", "characterType": "orca"},
        "progression": {
            "completedLevels": {str(level): {"easy": True, "hard": level != 21} for level in range(1, 22)},
            "orcalordUnlocked": False,
        },
    }
    migrated = migrate_javascript_save(javascript)
    assert migrated["hard_completed_levels"] == list(range(1, 21))
    assert migrated["orcalord_unlocked"] is False
    javascript["progression"]["completedLevels"]["21"]["hard"] = True
    migrated = migrate_javascript_save(javascript)
    assert migrated["orcalord_unlocked"] is True


def test_version_nine_save_defaults_new_sonar_options_to_enabled():
    legacy = default_save()
    legacy["version"] = 9
    legacy["options"].pop("sound_radar_enabled")
    legacy["options"].pop("sonar_captions_enabled")
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["options"]["sound_radar_enabled"] is True
    assert migrated["options"]["sonar_captions_enabled"] is True



def test_v11_default_coop_controls_migrate_to_javascript_layout():
    from orca_game.save_data import DEFAULT_CONTROL_BINDINGS

    legacy = default_save()
    legacy["version"] = 11
    legacy["control_bindings"]["player2"] = {
        "left": "left", "right": "right", "up": "up", "down": "down",
        "shoot": "right ctrl", "interact": "right shift", "sonar": "right alt",
        "call_whistle": "1", "call_pulse": "2", "call_contact": "3",
    }
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["control_bindings"]["player2"] == DEFAULT_CONTROL_BINDINGS["player2"]
    assert validate_save(migrated) == (True, [])


def test_v11_custom_coop_controls_are_preserved_during_migration():
    legacy = default_save()
    legacy["version"] = 11
    legacy["control_bindings"]["player2"]["shoot"] = "u"
    migrated = migrate_save(legacy)
    assert migrated["control_bindings"]["player2"]["shoot"] == "u"



def test_browser_v11_default_coop_controls_migrate_to_current_key():
    from orca_game.save_data import BROWSER_PROGRESS_KEY, DEFAULT_CONTROL_BINDINGS

    storage = FakeLocalStorage()
    legacy = default_save()
    legacy["version"] = 11
    legacy["control_bindings"]["player2"] = {
        "left": "left", "right": "right", "up": "up", "down": "down",
        "shoot": "right ctrl", "interact": "right shift", "sonar": "right alt",
        "call_whistle": "1", "call_pulse": "2", "call_contact": "3",
    }
    storage.items["orca-adventure:pygame:progress:v11"] = json.dumps(legacy)

    loaded = SaveDataStore(browser_storage=storage).load()

    assert loaded["version"] == SAVE_VERSION
    assert loaded["control_bindings"]["player2"] == DEFAULT_CONTROL_BINDINGS["player2"]
    assert BROWSER_PROGRESS_KEY in storage.items
    assert json.loads(storage.items[BROWSER_PROGRESS_KEY])["version"] == SAVE_VERSION

def test_version_twelve_migrates_cheat_flag_to_false():
    old = default_save()
    old["version"] = 12
    old.pop("cheat_unlocked", None)

    migrated = migrate_save(old)

    assert migrated["version"] == SAVE_VERSION
    assert migrated["cheat_unlocked"] is False
    assert validate_save(migrated) == (True, [])


def test_cheat_flag_is_validated_and_round_trips_in_portable_progress():
    from orca_game.save_data import create_portable_save, parse_portable_save

    progress = default_save()
    progress["cheat_unlocked"] = True
    envelope = create_portable_save(progress)
    restored, resume, source = parse_portable_save(envelope)

    assert restored["cheat_unlocked"] is True
    assert resume is None
    assert source == "Pygame transfer"

    progress["cheat_unlocked"] = 1
    valid, errors = validate_save(progress)
    assert not valid
    assert any("cheat_unlocked" in error for error in errors)


def test_javascript_cheat_flag_is_imported_without_fabricating_hard_clears():
    source = javascript_save()
    source["cheatUnlocked"] = True

    migrated = migrate_save(source)

    assert migrated["cheat_unlocked"] is True
    assert migrated["badges"] == [1, 4]
    assert migrated["hard_completed_levels"] == [1]
    assert migrated["orcalord_unlocked"] is False

    source["cheatUnlocked"] = "true"
    import pytest
    with pytest.raises(ValueError, match="cheatUnlocked must be boolean"):
        migrate_save(source)

def test_level_best_time_is_optional_validated_and_portable():
    from orca_game.save_data import create_portable_save, parse_portable_save

    progress = default_save()
    progress["completed_levels"] = [4]
    progress["records"] = {"4": {"best_score": 2100, "completions": 2}}
    assert validate_save(progress) == (True, [])

    progress["records"]["4"]["best_time"] = 42.75
    envelope = create_portable_save(progress)
    restored, resume, _source = parse_portable_save(json.dumps(envelope))
    assert resume is None
    assert restored["records"]["4"]["best_time"] == 42.75

    for invalid in (-0.01, float("inf"), float("nan"), True, "42"):
        progress["records"]["4"]["best_time"] = invalid
        valid, errors = validate_save(progress)
        assert not valid
        assert any("records" in error for error in errors)

    progress["records"]["4"]["best_time"] = None
    assert validate_save(progress) == (True, [])


def test_old_version_records_without_best_time_migrate_unchanged():
    old = default_save()
    old["version"] = 12
    old["completed_levels"] = [4]
    old["records"] = {"4": {"best_score": 2100, "completions": 2}}

    migrated = migrate_save(old)

    assert migrated["records"] == {"4": {"best_score": 2100, "completions": 2}}
    assert validate_save(migrated) == (True, [])


def test_javascript_best_time_import_uses_fastest_finite_mode_time():
    source = javascript_save()
    source["progression"]["records"]["hard"]["1"]["bestTime"] = 68.5
    source["progression"]["records"]["easy"]["3"]["bestTime"] = None
    source["progression"]["records"]["hard"]["3"] = {"bestTime": 90.0}

    migrated = migrate_save(source)

    assert migrated["records"]["1"]["best_time"] == 68.5
    assert migrated["records"]["3"]["best_time"] == 90.0


def test_tide_records_reject_impossible_calendar_dates():
    data = default_save()
    data["tide_records"] = {
        "2026-02-30:easy": {"best_time_ms": 1200, "clears": 1},
    }
    valid, errors = validate_save(data)
    assert not valid
    assert any("tide_records" in error for error in errors)


def test_tide_records_accept_real_leap_day():
    data = default_save()
    data["tide_records"] = {
        "2024-02-29:hard": {"best_time_ms": 1200, "clears": 1},
    }
    assert validate_save(data) == (True, [])



def test_defeated_bosses_are_validated_and_legacy_current_saves_default_empty():
    from orca_game.save_data import default_save, migrate_save, validate_save

    saved = default_save()
    assert saved["defeated_bosses"] == []
    saved["defeated_bosses"] = ["coral-warden", "primordial-convergence"]
    assert validate_save(saved) == (True, [])

    saved["defeated_bosses"] = ["not-a-boss"]
    assert validate_save(saved)[0] is False

    legacy_current = default_save()
    legacy_current.pop("defeated_bosses")
    assert migrate_save(legacy_current)["defeated_bosses"] == []


def test_v14_save_migrates_with_default_shade_bindings():
    legacy = default_save()
    legacy["version"] = 14
    for player in ("player1", "player2"):
        legacy["control_bindings"][player].pop("shade_record", None)
        legacy["control_bindings"][player].pop("shade_play", None)

    migrated = migrate_save(legacy)

    assert migrated["version"] == SAVE_VERSION
    assert migrated["control_bindings"]["player1"]["shade_record"] == "r"
    assert migrated["control_bindings"]["player1"]["shade_play"] == "t"
    assert migrated["control_bindings"]["player2"]["shade_record"] == "keypad divide"
    assert migrated["control_bindings"]["player2"]["shade_play"] == "keypad 5"
    assert validate_save(migrated) == (True, [])

def test_save_and_portable_envelope_versions_require_exact_integers():
    import pytest
    from orca_game.save_data import create_portable_save, parse_portable_save

    current = default_save()
    for version in (15.0, True, "15"):
        invalid = dict(current, version=version)
        assert validate_save(invalid)[0] is False
        with pytest.raises(ValueError):
            migrate_save(invalid)

    envelope = create_portable_save(current)
    for version in (1.0, True, "1"):
        invalid_envelope = dict(envelope, format_version=version)
        with pytest.raises(ValueError, match="Unsupported or malformed"):
            parse_portable_save(invalid_envelope)
