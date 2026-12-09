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

def test_v1_save_migrates_without_an_interrupted_run():
    legacy = default_save()
    legacy["version"] = 1
    migrated = migrate_save(legacy)
    assert migrated["version"] == SAVE_VERSION
    assert migrated["active_run"] is None


def test_active_run_descriptor_is_validated():
    data = default_save()
    data["active_run"] = {"kind": "echo", "stage": 8}
    assert validate_save(data) == (True, [])

    data["active_run"] = {"kind": "campaign", "stage": 22}
    valid, errors = validate_save(data)
    assert not valid
    assert any("active_run" in error for error in errors)
