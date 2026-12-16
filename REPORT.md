# Orca Adventure Pygame port test report

- Generated: 2026-12-16T10:01:11+00:00
- Commit: `1f3be6aa6d02c709062e1ad686fd7490ed1ceaaa` (`main`)
- Commit subject: Merge pull request #224 from testuserforme123777-byte/fix/latest-test-report-17-regressions
- Total: 1484  ·  passed 1481  ·  failed 3  ·  errors 0  ·  skipped 0
- Result: **FAIL**

## Failures (3)

### FAILED: tests.test_custom_level :: test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver

- Where: `tests.test_custom_level`
- Message: assert 1.0269562977782698e-15 == 0.0

```
def test_custom_level_fifteen_frost_profile_tracks_exposure_recovery_and_damage_per_diver() -> None:
        document = from_campaign_level(create_campaign_level(15))
        profile = document["objective"]["campaign_runtime"]["frost_zones"][0]
        assert [profile[key] for key in ("x", "y", "w", "h")] == [2760.0, 250.0, 520.0, 205.0]
        assert profile["max_exposure_seconds"] == 9.0
        assert profile["recovery_seconds"] == 5.0
        assert profile["damage_interval_seconds"] == 2.5
    
        puzzle = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
        puzzle.states["vault-beacon"] = True
        assert puzzle._interact_campaign_mechanic("vault-frost-relay", "Vault frost relay")
        assert puzzle.states["vault-frost-relay"] is True
        assert puzzle.frost_control_active is True
    
        def diver(x: float, y: float):
            return type("Diver", (), {
                "x": x, "y": y, "width": 40.0, "height": 30.0,
                "center_x": x + 20.0, "center_y": y + 15.0,
                "vx": 0.0, "vy": 0.0,
                "current_flow_x": 0.0, "current_flow_y": 0.0,
            })()
    
        exposed = diver(2800.0, 270.0)
        safe = diver(3400.0, 270.0)
        damaged = ()
        for _ in range(90):
            damaged = puzzle.update_environment((exposed, safe), 0.1)
    
        assert exposed in damaged
        assert puzzle.frost_exposure_by_player == [9.0, 0.0]
        assert puzzle.frost_damage_cooldown_by_player == [2.5, 0.0]
        assert puzzle.boss_station_safe_seconds_by_player[0] == 0.0
        assert puzzle.boss_station_safe_seconds_by_player[1] == pytest.approx(9.0)
    
        snapshot = puzzle.snapshot_ecosystem_state()
        restored = CustomLevelPuzzle(
            document["objective"],
            devices=document["puzzle_devices"],
            sonar_range=document["sonar_range"],
            light_network=document.get("light_network"),
        )
        restored.restore_ecosystem_state(snapshot)
        assert restored.frost_exposure_by_player == puzzle.frost_exposure_by_player
        assert restored.frost_recovery_by_player == puzzle.frost_recovery_by_player
        assert restored.frost_damage_cooldown_by_player ==
```

### FAILED: tests.test_editor_school_companion_inspector :: test_deleting_school_and_companion_devices_removes_invalid_dependent_records

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert {'lure-device...'task-device'} == {'prerequisite-device'}

```
def test_deleting_school_and_companion_devices_removes_invalid_dependent_records():
        from orca_game.custom_level import validate_level
    
        editor = _editor()
        editor.doc["puzzle_devices"] = [
            {"id": "lure-device", "label": "School lure", "x": 400.0, "y": 200.0, "initial_state": False},
            {"id": "task-device", "label": "Companion task", "x": 500.0, "y": 200.0, "initial_state": False},
            {"id": "prerequisite-device", "label": "Prerequisite", "x": 600.0, "y": 200.0, "initial_state": False},
        ]
        editor.doc["objective"].update({
            "school": {
                "start": {"x": 100.0, "y": 100.0},
                "bounds": [0.0, 0.0, 4800.0, 840.0],
                "member_count": 5,
                "member_offsets": [-18.0, -9.0, 0.0, 9.0, 18.0],
                "lure": {
                    "device_id": "lure-device", "x": 400.0, "y": 200.0,
                    "radius": 500.0, "arrival_radius": 40.0,
                },
            },
            "companion": {
                "enabled": True,
                "task": {
                    "x": 500.0, "y": 200.0, "device_id": "task-device",
                    "prerequisites": [{"id": "prerequisite-device", "state": True}],
                },
            },
        })
        editor._detach_references({"lure-device", "task-device"})
        assert "lure" not in editor.doc["objective"]["school"]
        assert "task" not in editor.doc["objective"]["companion"]
>       assert {item["id"] for item in editor.doc["puzzle_devices"]} == {"prerequisite-device"}
E       AssertionError: assert {'lure-device...'task-device'} == {'prerequisite-device'}
E         Extra items in the left set:
E         'task-device'
E         'lure-device'
E         Use -v to get more diff

tests/test_editor_school_companion_inspector.py:452: AssertionError
```

### FAILED: tests.test_editor_school_companion_inspector :: test_deleting_a_duet_role_device_removes_the_incomplete_duet_profile

- Where: `tests.test_editor_school_companion_inspector`
- Message: AssertionError: assert 'dawn' not in {'cache', 'dawn', 'dusk', 'solo'}

```
def test_deleting_a_duet_role_device_removes_the_incomplete_duet_profile():
        from orca_game.custom_level import validate_level
    
        editor = _editor()
        editor.doc["puzzle_devices"] = [
            {"id": "dawn", "label": "Dawn role", "x": 100.0, "y": 100.0, "initial_state": False},
            {"id": "dusk", "label": "Dusk role", "x": 300.0, "y": 100.0, "initial_state": False},
            {"id": "solo", "label": "Solo release", "x": 500.0, "y": 100.0, "initial_state": False},
            {"id": "cache", "label": "Duet cache", "x": 700.0, "y": 100.0, "initial_state": False},
        ]
        editor.doc["objective"].update({
            "duet": {
                "min_players": 2, "dawn_device": "dawn", "dusk_device": "dusk",
                "solo_switch_device": "solo", "cache_device": "cache",
            },
            "diver_plates": [
                {"id": "dawn-plate", "role": "Dawn", "device_id": "dawn",
                 "x": 50.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 0},
                {"id": "dusk-plate", "role": "Dusk", "device_id": "dusk",
                 "x": 250.0, "y": 50.0, "w": 100.0, "h": 50.0, "actor_index": 1},
            ],
        })
        editor._detach_references({"dawn"})
        assert "duet" not in editor.doc["objective"]
        assert [plate["id"] for plate in editor.doc["objective"]["diver_plates"]] == ["dusk-plate"]
>       assert "dawn" not in {device["id"] for device in editor.doc["puzzle_devices"]}
E       AssertionError: assert 'dawn' not in {'cache', 'dawn', 'dusk', 'solo'}

tests/test_editor_school_companion_inspector.py:484: AssertionError
```

## Slowest tests

- 4.07s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 3.87s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 2.62s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 2.52s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.75s  tests.test_editor_fuzz :: test_seeded_mouse_keyboard_and_wheel_sequences_do_not_crash_editor[313]

