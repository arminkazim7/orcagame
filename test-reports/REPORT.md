# Orca Adventure Pygame port test report

- Generated: 2026-12-29T14:58:48+00:00
- Commit: `d9d5bf19ee91c9cd348331f9bb0dfaf26449ef0a` (`main`)
- Commit subject: t
- Total: 1929  ·  passed 1905  ·  failed 15  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (15)

### FAILED: tests.test_custom_level :: test_editor_tab_cycle_includes_nested_and_mechanic_canvas_objects

- Where: `tests.test_custom_level`
- Message: AssertionError: assert {('authored_p...lds', 0), ...} <= {('authored_p...ons', 0), ...}

```
def test_editor_tab_cycle_includes_nested_and_mechanic_canvas_objects() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.doc.update({
            "puzzle_devices": [{"id": "switch", "x": 180, "y": 120}],
            "moving_platforms": [{"id": "lift", "x": 260, "y": 120, "w": 80, "h": 20}],
            "movable_objects": [{"id": "crate", "x": 340, "y": 150, "w": 40, "h": 40}],
            "movable_fields": [{"id": "magnet", "center": [420, 160], "radius": 40}],
            "ecosystem_fields": [{"id": "ecosystem", "center": [520, 160], "radius": 40}],
            "gravity_fields": [{"id": "gravity", "center": [620, 160], "radius": 40}],
            "current_zones": [{"id": "current", "x": 680, "y": 120, "w": 80, "h": 80}],
            "echo_surfaces": [{"id": "echo", "x": 780, "y": 120, "w": 80, "h": 20}],
            "kelp_fields": [{"id": "kelp", "x": 880, "y": 120, "w": 80, "h": 100}],
            "boss": {"id": "coral-warden"},
            "authored_puzzle": {"devices": [{"id": "source-device", "x": 980, "y": 160}]},
        })
        editor.doc["surface_profile"] = {
            "waterline_y": 100,
            "holes": [{"id": "opening", "x": 1080, "y": 100, "w": 48, "h": 16}],
        }
        editor.doc["predator_prey"] = {
            "roster": [{"id": "prey", "x": 1160, "y": 160, "species_id": "reef-minnow"}],
            "refuges": [{"id": "refuge", "x": 1220, "y": 120, "w": 80, "h": 60}],
        }
        editor.doc["light_network"] = {
            "sources": [{"id": "source", "x": 1340, "y": 160}],
            "mirrors": [{"deviceId": "mirror", "x": 1420, "y": 160, "radius": 20}],
            "receivers": [{"id": "receiver", "x": 1500, "y": 160, "radius": 20}],
        }
        editor.doc["objective"]["boss_station"] = {
            "id": "station", "x": 1580, "y": 160, "radius": 24,
        }
        editor.selected = None
        editor.selected_items.clear()
    
        visited = set()
        first = None
        for _ in range(100):
            editor.cycle_selection()
            if first is None:
                first = editor.selected
            elif editor.selected == first:
                break
            visited.add(editor.selected)
    
        # The first selected item starts the cycle and is not visited again
        # before the loop stops, so include it in the complete
```

### FAILED: tests.test_editor_native_profile_authoring :: test_layer_panel_scroll_range_includes_native_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert 32 == 14

```
def test_layer_panel_scroll_range_includes_native_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.screen = pygame.Surface((1280, 720))
            editor.layer_panel_open = True
            editor.doc["predator_prey"] = {
                "occluders": [
                    {"id": f"occluder-{index}", "x": 100.0 + index * 110.0,
                     "y": 180.0, "w": 70.0, "h": 40.0}
                    for index in range(14)
                ],
            }
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEWHEEL, y=-1,
                pos=(editor.screen.get_width() - INSPECTOR - 110, 150),
            ))
            assert editor.layer_scroll == 1
>           assert len(editor._layer_items()) == 14
E           AssertionError: assert 32 == 14
E            +  where 32 = len([('platforms', 0, {'id': 'platform-1', 'x': 0, 'y': 480, 'w': 760, ...}), ('platforms', 1, {'id': 'platform-2', 'x': 4...0, 'w': 70.0, ...}), ('predator_prey_occluders', 3, {'id': 'occluder-3', 'x': 430.0, 'y': 180.0, 'w': 70.0, ...}), ...])
E            +    where [('platforms', 0, {'id': 'platform-1', 'x': 0, 'y': 480, 'w': 760, ...}), ('platforms', 1, {'id': 'platform-2', 'x': 4...0, 'w': 70.0, ...}), ('predator_prey_occluders', 3, {'id': 'occluder-3', 'x': 430.0, 'y': 180.0, 'w': 70.0, ...}), ...] = _layer_items()
E            +      where _layer_items = <orca_game.editor.app.Editor object at 0x00000204DB40C550>._layer_items

tests\test_editor_native_profile_authoring.py:880: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_inspector_drag_and_delete_paths

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert (260.0, 200.0) == (264.0, 192.0)

```
def test_light_prism_inspector_drag_and_delete_paths() -> None:
        editor = Editor(create_window=False)
        try:
            prism = {"id": "prism-interactions", "x": 240.0, "y": 180.0,
                     "w": 48.0, "h": 48.0, "orientation": 0}
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [], "prisms": [prism],
            }
            assert editor._item("light_prisms", 0) is prism
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            start = (SIDEBAR + 240, 42 + 180)
            end = (SIDEBAR + 264, 42 + 192)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=start,
            ))
            assert editor.selected == ("light_prisms", 0)
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEMOTION, pos=end, rel=(24, 12), buttons=(1, 0, 0),
            ))
            # The editor commits canvas translation on pointer release; exercise
            # the complete down/move/up sequence rather than only down/up.
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=end,
            ))
>           assert (prism["x"], prism["y"]) == (264.0, 192.0)
E           assert (260.0, 200.0) == (264.0, 192.0)
E             
E             At index 0 diff: #x1B[0m#x1B[94m260.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m264.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:1156: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_obstacles_are_native_canvas_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: assert (308.0, 236.0) == (312.0, 228.0)

```
def test_light_obstacles_are_native_canvas_objects() -> None:
        editor = Editor(create_window=False)
        try:
            editor.tool = "light_obstacle"
            editor.place((320.0, 240.0))
            obstacles = editor.doc["light_network"]["obstacles"]
            assert len(obstacles) == 1
            obstacle = obstacles[0]
            target = ("light_obstacles", 0)
    
            assert obstacle["id"].startswith("light-obstacle-")
            assert (obstacle["x"], obstacle["y"], obstacle["w"], obstacle["h"]) == (
                288.0, 216.0, 64.0, 48.0,
            )
            assert editor.object_bounds(*target) == pygame.Rect(288, 216, 64, 48)
            assert editor.hit_test((300.0, 230.0)) == target
            assert editor._item(*target) is obstacle
            assert [item[:2] for item in editor._layer_items()].count(target) == 1
    
            editor.select_all()
            assert target in editor.selected_items
    
            editor.screen = pygame.Surface((1280, 720))
            editor.zoom = 1.0
            editor.camera_x = editor.camera_y = 0.0
            from orca_game.editor.shared import SIDEBAR
            editor.tool = "select"
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=(SIDEBAR + 320, 42 + 240),
            ))
            editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONUP, button=1, pos=(SIDEBAR + 344, 42 + 252),
            ))
            assert editor.selected == target
>           assert (obstacle["x"], obstacle["y"]) == (312.0, 228.0)
E           assert (308.0, 236.0) == (312.0, 228.0)
E             
E             At index 0 diff: #x1B[0m#x1B[94m308.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m312.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:1253: AssertionError
```

### FAILED: tests.test_editor_smoke :: test_every_palette_tool_can_be_placed_and_saved

- Where: `tests.test_editor_smoke`
- Message: AssertionError: tide_pool did not add or update an authored item

```
make_editor = <function make_editor.<locals>.factory at 0x00000204DB3CA5C0>
tmp_path = WindowsPath('C:/Users/Armin/AppData/Local/Temp/pytest-of-Armin/pytest-34/test_every_palette_tool_can_be0')

    def test_every_palette_tool_can_be_placed_and_saved(make_editor, tmp_path) -> None:
        """Exercise every palette entry, then verify the resulting document survives save/load."""
        from orca_game.editor.app import PALETTE, new_document
        from orca_game.custom_level import load_level
    
        editor = make_editor()
        document = new_document()
        # Magnetic fields require both references to exist before the tool is used.
        document["puzzle_devices"].append({
            "id": "test-device", "label": "Test device", "x": 200, "y": 300,
            "initial_state": False, "required": True, "interaction_radius": 112,
            "requires": [],
        })
        document["movable_objects"] = [{
            "id": "test-object", "x": 260, "y": 300, "w": 32, "h": 32,
        }]
        editor.doc = document
    
        no_op_tools = {"pan", "erase", "select"}
        for index, (_, tool) in enumerate(PALETTE):
            # Campaign runtime kinds are mutually exclusive typed contracts. Test
            # each campaign palette tool from a clean runtime section rather than
            # carrying the previous tool's kind into an unrelated placement.
            if tool.startswith("campaign_"):
                editor.doc.setdefault("objective", {}).pop("campaign_runtime", None)
            before = dumps_level(editor.doc)
            editor.tool = tool
            if tool in {"breath_zone", "pressure_zone", "pressure_dome", "pressure_field"}:
                x = 300 + index * 3
                editor.place_rectangle((x, 280), (x + 80, 360))
            else:
                editor.place((300 + index * 3, 320))
            after = dumps_level(editor.doc)
            if tool == "acoustic_chamber":
                bounds = editor.doc["objective"]["acoustic_memory"]["bounds"]
                assert bounds == {
                    "x": max(0.0, 300.0 + index * 3 - 180.0),
                    "y": 200.0, "w": 360.0, "h": 240.0,
                }
            if tool in no_op_tools:
                assert after == before, f"{tool} unexpectedly changed the document"
            else:
>               assert after != before, f"{tool} did not add or
```

### FAILED: tests.test_gameplay :: test_powerup_pickup_applies_original_sea_berry_effect

- Where: `tests.test_gameplay`
- Message: assert 1.0 == 1.4

```
def test_powerup_pickup_applies_original_sea_berry_effect():
        game = Game()
        game.player.x, game.player.y = 520, 350
    
        game._collect_items()
    
>       assert game.player.size_scale == 1.4
E       assert 1.0 == 1.4
E        +  where 1.0 = Player(x=520, y=350, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False).size_scale
E        +    where Player(x=520, y=350, base_width=66.0, base_height=43.0, vx=0.0, vy=0.0, facing=1, grounded=False, size_scale=1.0, jump...0.9, protection_hits=0, active_power_up=None, double_shot=False, kelp_anchor_id=None, kelp_anchor_launch_impulse=False) = <orca_game.game.Game object at 0x00000204DB4DF210>.player

tests\test_gameplay.py:21: AssertionError
```

### FAILED: tests.test_gameplay :: test_last_life_recovery_restores_three_lives_at_checkpoint

- Where: `tests.test_gameplay`
- Message: assert (2200, 457.0) == (2200, 387.0)

```
def test_last_life_recovery_restores_three_lives_at_checkpoint():
        game = Game()
        game.checkpoint = (2200, 372)
        game.lives = 1
        game.player.active_power_up = "sea-berry"
        game.player.size_scale = 1.4
        game.player.protection_hits = 0
        game.player.invulnerability_seconds = 0
    
        game._take_damage("test hazard")
    
        assert game.lives == 3
        assert game.deaths == 1
>       assert (game.player.x, game.player.y) == (2200, 430 - game.player.height)
E       assert (2200, 457.0) == (2200, 387.0)
E         
E         At index 1 diff: #x1B[0m#x1B[94m457.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m387.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_gameplay.py:71: AssertionError
```

### FAILED: tests.test_level_six :: test_level_six_checkpoint_and_campaign_badge_are_on_the_floor

- Where: `tests.test_level_six`
- Message: assert (4510, 442) == (3500, 442)

```
def test_level_six_checkpoint_and_campaign_badge_are_on_the_floor():
        level = create_campaign_level(6)
        items = {item.id: item for item in level.collectibles}
    
        assert len(items) == 6
        assert (items["checkpoint-6-5"].x, items["checkpoint-6-5"].y) == (3000, 465)
>       assert (items["badge-6"].x, items["badge-6"].y) == (3500, 442)
E       assert (4510, 442) == (3500, 442)
E         
E         At index 0 diff: #x1B[0m#x1B[94m4510#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m3500#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_level_six.py:59: AssertionError
```

### FAILED: tests.test_level_two_gameplay :: test_level_two_school_geometry_follows_the_authored_device_table

- Where: `tests.test_level_two_gameplay`
- Message: assert 606.2805125421798 < 520.0

```
def test_level_two_school_geometry_follows_the_authored_device_table():
        puzzle = LevelTwoPuzzle(ecosystem_fields=[])
        puzzle._static_devices = tuple(
            replace(device, x=400.0, y=100.0)
            if device.id == "garden-lantern" else device
            for device in puzzle._static_devices
        )
        puzzle._optional_devices = tuple(
            replace(device, x=520.0, y=100.0)
            if device.id == "garden-ecosystem-plate" else device
            for device in puzzle._optional_devices
        )
        for device_id in ("blue-anemone", "crosscurrent-anemone", "shell-plate",
                          "hollow-anemone"):
            puzzle.states[device_id] = True
        puzzle.school_x, puzzle.school_y = 520.0, 100.0
    
        # The next route step is the lantern, but the unclaimed creature plate
        # takes priority. The school is already at its authored position.
        for _ in range(5):
            puzzle.update(0.1)
    
        assert puzzle.states["garden-ecosystem-plate"] is True
        assert puzzle.garden_ecosystem_plate_position == (520.0, 100.0)
        assert puzzle.school_runtime.bounds == puzzle.school_bounds
    
        # Once the plate is claimed, the route falls through to the authored
        # lantern position. Moving the table entry left must turn the school left.
        puzzle.states["garden-lantern"] = True
        puzzle.update(0.1)
>       assert puzzle.school_x < 520.0
E       assert 606.2805125421798 < 520.0
E        +  where 606.2805125421798 = <orca_game.puzzle.LevelTwoPuzzle object at 0x00000204DB8CCA10>.school_x

tests\test_level_two_gameplay.py:580: AssertionError
```

### FAILED: tests.test_presentation :: test_journal_hotkeys_navigation_and_screen_reader_field_notes

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'Entry 2 of 11' in 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

```
def test_journal_hotkeys_navigation_and_screen_reader_field_notes():
        from orca_game.journal import SPECIES_CATALOG
    
        pygame.init()
        ui = Presentation()
    
        # The title screen and atlas both provide a direct Journal entry point.
        ui.handle_event(key(pygame.K_j))
        assert ui.mode == "journal"
        assert "Coral Coast" in ui.narration_text()
        assert "Unknown creature" in ui.narration_text()
        assert "Sideways locomotion" not in ui.narration_text()
    
        # Browsing moves the narrated entry; changing realm resets its scroll.
        ui.handle_event(key(pygame.K_DOWN))
        assert ui.journal_scroll == 1
>       assert "Entry 2 of 11" in ui.narration_text()
E       AssertionError: assert 'Entry 2 of 11' in 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'
E        +  where 'Expedition Journal. 0 of 85 discoveries recorded. Coral Coast. 0 of 14 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.' = narration_text()
E        +    where narration_text = <orca_game.presentation.Presentation object at 0x00000204DB8367D0>.narration_text

tests\test_presentation.py:29: AssertionError
```

### FAILED: tests.test_resume_data :: test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore

- Where: `tests.test_resume_data`
- Message: KeyError: 'predator_prey'

```
def test_level_two_predator_prey_checkpoint_is_fully_validated_before_restore():
        import pytest
    
        snapshot = snapshot_game(Game(2))
>       predator_state = snapshot["ecosystem_resume"]["predator_prey"]
                         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'predator_prey'

tests\test_resume_data.py:760: KeyError
```

### FAILED: tests.test_save_data :: test_v11_default_coop_controls_migrate_to_javascript_layout

- Where: `tests.test_save_data`
- Message: assert 14 == 13

```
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
>       assert migrated["version"] == SAVE_VERSION == 13
E       assert 14 == 13

tests\test_save_data.py:511: AssertionError
```

### FAILED: tests.test_save_data :: test_browser_v11_default_coop_controls_migrate_to_v13_key

- Where: `tests.test_save_data`
- Message: assert 14 == 13

```
def test_browser_v11_default_coop_controls_migrate_to_v13_key():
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
    
>       assert loaded["version"] == SAVE_VERSION == 13
E       assert 14 == 13

tests\test_save_data.py:540: AssertionError
```

### FAILED: tests.test_world_map :: test_completion_colours_distinguish_explorer_easy_and_hard_clears

- Where: `tests.test_world_map`
- Message: assert (113, 62, 75) == (54, 166, 104)

```
def test_completion_colours_distinguish_explorer_easy_and_hard_clears():
        pygame.font.init()
        surface = pygame.Surface((960, 540))
        draw_world_map(
            surface, {1, 2, 3}, selected=4,
            explorer_completed={1}, easy_completed={2}, hard_completed={3},
        )
        rect = pygame.Rect(round(960 * MAP_RECT[0]), round(540 * MAP_RECT[1]),
                           round(960 * MAP_RECT[2]), round(540 * MAP_RECT[3]))
        explorer_point = level_position(1, rect)
        easy_point = level_position(2, rect)
        hard_point = level_position(3, rect)
        explorer = surface.get_at((explorer_point[0] + 9, explorer_point[1] + 8))[:3]
        easy = surface.get_at((easy_point[0] + 9, easy_point[1] + 8))[:3]
        hard = surface.get_at((hard_point[0] + 9, hard_point[1] + 8))[:3]
>       assert explorer == (54, 166, 104)
E       assert (113, 62, 75) == (54, 166, 104)
E         
E         At index 0 diff: #x1B[0m#x1B[94m113#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m54#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_world_map.py:73: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_game_level_number_branches_are_fully_audited

- Where: `tests.test_wp7_engine_hardening`
- Message: AssertionError: assert {'level_numbe...r==2': 1, ...} == {'level_numbe...r==4': 2, ...}

```
def test_game_level_number_branches_are_fully_audited() -> None:
        """Pin the complete set of number comparisons; a new branch requires an explicit audit."""
        game_source = (Path(__file__).resolve().parents[1] / "orca_game" / "game.py").read_text()
        actual = {}
        for owner, number in re.findall(
            r"\b(level_number|self\.world\.number)\s*==\s*(\d+)", game_source
        ):
            key = f"{owner}=={number}"
            actual[key] = actual.get(key, 0) + 1
        expected = {
            "level_number==1": 2, "level_number==2": 2, "level_number==3": 2,
            "level_number==4": 2, "level_number==5": 2, "level_number==6": 2,
            "level_number==7": 1, "level_number==8": 2, "level_number==9": 2,
            "level_number==10": 2, "level_number==11": 2, "level_number==12": 2,
            "level_number==13": 2, "level_number==14": 2, "level_number==15": 2,
            "level_number==16": 2, "level_number==17": 2, "level_number==18": 4,
            "level_number==19": 4, "level_number==20": 2, "level_number==21": 2,
            "self.world.number==1": 1, "self.world.number==2": 2,
            "self.world.number==3": 1, "self.world.number==4": 2,
            "self.world.number==5": 2, "self.world.number==6": 2,
            "self.world.number==8": 1, "self.world.number==9": 2,
            "self.world.number==10": 3, "self.world.number==11": 3,
            "self.world.number==12": 2, "self.world.number==13": 1,
            "self.world.number==14": 3, "self.world.number==15": 1,
            "self.world.number==16": 2, "self.world.number==17": 3,
            "self.world.number==18": 3, "self.world.number==19": 2,
            "self.world.number==20": 1, "self.world.number==21": 1,
        }
>       assert actual == expected
E       AssertionError: assert {'level_numbe...r==2': 1, ...} == {'level_numbe...r==4': 2, ...}
E         
E         Omitting 13 identical items, use -vv to show
E         Differing items:
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==17#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m1#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m != #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==17#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m2#x1B[39;49;00m}#x1B[90m#x1B[39;49;00m
E         #x1B[0m{#x1B[33m'#x1B[39;49;00m#x1B[33mlevel_number==19#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m: #x1B[94m3#x1B[39;
```

## Slowest tests

- 5.58s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 3.11s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 3.05s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.85s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.44s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

## Skipped (9)

- tests.test_puzzle_data_parity :: test_fixture_is_fresh_from_javascript_source
- tests.test_puzzle_data_parity :: test_all_21_source_layouts_are_present_in_the_python_campaign
- tests.test_puzzle_data_parity :: test_authored_campaign_school_anchors_and_routes_match_python
- tests.test_puzzle_data_parity :: test_level_two_and_level_eleven_school_routes_match_source
- tests.test_puzzle_data_parity :: test_source_companions_match_python_follow_and_task_contracts
- tests.test_puzzle_data_parity :: test_campaign_and_bonus_light_networks_keep_their_authored_bindings
- tests.test_puzzle_data_parity :: test_all_guardian_gameplay_tuning_matches_javascript_definitions
- tests.test_puzzle_data_parity :: test_campaign_and_echo_phase_records_match_python_tuning
- tests.test_puzzle_data_parity :: test_echo_and_convergence_puzzle_contracts_match_python_data

