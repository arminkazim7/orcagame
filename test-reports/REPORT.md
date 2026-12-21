# Orca Adventure Pygame port test report

- Generated: 2026-12-20T20:17:39+00:00
- Commit: `5a3fd83fc4403472db06ed29165fb0807d62096e` (`main`)
- Commit subject: Merge pull request #531 from arminkazim7/art/polish-boss-sprites-lifelike
- Total: 1780  ·  passed 1762  ·  failed 9  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (9)

### FAILED: tests.test_campaign :: test_level_one_matches_authored_coral_coast_geometry

- Where: `tests.test_campaign`
- Message: AssertionError: assert 'reef-rise-step' == 'coral-arch'

```
def test_level_one_matches_authored_coral_coast_geometry():
        level = create_campaign_level(1)
    
        assert level.id == "level-01"
        assert level.name == "Coral Coast — Dive 1"
        assert level.width == 4_800
        assert len(level.platforms) == 19
        assert len(level.hazards) == 2
        assert len(level.decorations) == 11
        assert len(level.enemy_spawn_points) == 4
    
        assert level.platforms[0].id == "reef-west"
        assert level.platforms[0].one_way is False
>       assert level.platforms[4].id == "coral-arch"
E       AssertionError: assert 'reef-rise-step' == 'coral-arch'
E         
E         #x1B[0m#x1B[91m- coral-arch#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         #x1B[92m+ reef-rise-step#x1B[39;49;00m#x1B[90m#x1B[39;49;00m

tests\test_campaign.py:19: AssertionError
```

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
    
        expected = {
            ("puzzle_devices", 0), ("moving_platforms", 0), ("movable_objects", 0),
            ("movable_fields", 0)
```

### FAILED: tests.test_editor_native_profile_authoring :: test_shift_f10_opens_keyboard_context_menu_for_selection

- Where: `tests.test_editor_native_profile_authoring`
- Message: pygame.error: video system not initialized

```
def test_shift_f10_opens_keyboard_context_menu_for_selection() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["platforms"] = [{"id": "platform-1", "x": 120, "y": 300, "w": 160, "h": 20, "one_way": False, "angle": 0.0}]
            editor.selected = ("platforms", 0)
            editor.selected_items = {editor.selected}
    
>           editor.handle(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F10, mod=pygame.KMOD_SHIFT, unicode=""))

tests\test_editor_native_profile_authoring.py:116: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\events.py:19: in handle
    self._handle_event(event)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001B3084216D0>
event = <Event(768-KeyDown {'key': 1073741891, 'mod': 3, 'unicode': ''})>

    def _handle_event(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors and event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
                    targets = set(self.pending_delete_targets)
                    self.pending_delete_targets.clear()
                    self.pending_delete_dependents.clear()
                    self.dialog = ""
                    self._delete_selection_now(targets, detach=True)
                el
```

### FAILED: tests.test_editor_native_profile_authoring :: test_layer_panel_scroll_range_includes_native_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: pygame.error: video system not initialized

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
>           pygame.mouse.set_pos((editor.screen.get_width() - INSPECTOR - 110, 150))
E           pygame.error: video system not initialized

tests\test_editor_native_profile_authoring.py:871: error
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prisms_support_complete_selection_copy_paste_and_delete

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert ('platforms', 0) == ('light_prisms', 0)

```
def test_light_prisms_support_complete_selection_copy_paste_and_delete() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["light_network"] = {
                "maxBounces": 4, "maxSegments": 64, "sources": [], "mirrors": [],
                "receivers": [], "obstacles": [],
                "prisms": [{"id": "prism-a", "x": 240.0, "y": 180.0,
                            "w": 48.0, "h": 48.0, "orientation": 0}],
            }
            target = ("light_prisms", 0)
            assert target in {(key, index) for key, index, _ in editor._layer_items()}
            editor.selected = target
            editor.selected_items = {target}
            editor.cycle_selection()
>           assert editor.selected == target
E           AssertionError: assert ('platforms', 0) == ('light_prisms', 0)
E             
E             At index 0 diff: #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mplatforms#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mlight_prisms#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:915: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prism_inspector_drag_and_delete_paths

- Where: `tests.test_editor_native_profile_authoring`
- Message: pygame.error: video system not initialized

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
>           editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=start,
            ))

tests\test_editor_native_profile_authoring.py:1132: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001B3084827D0>
event = <Event(1025-MouseButtonDown {'button': 1, 'pos': (430, 222)})>

    def _handle_event(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors and event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focus_index is None:
                self.space_pan_held = True
                return
        if event.type == pygame.QUIT:
            if self.dirty: self._request_action("quit")
            else: self.running = False
        elif self.dialog and event.type == pygame.KEYDOWN:
            if self.dialog == "delete_references":
                if event.key == pygame.K_d:
     
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_obstacles_are_native_canvas_objects

- Where: `tests.test_editor_native_profile_authoring`
- Message: pygame.error: video system not initialized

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
>           editor._handle_event(pygame.event.Event(
                pygame.MOUSEBUTTONDOWN, button=1, pos=(SIDEBAR + 320, 42 + 240),
            ))

tests\test_editor_native_profile_authoring.py:1234: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001B309BABF50>
event = <Event(1025-MouseButtonDown {'button': 1, 'pos': (510, 282)})>

    def _handle_event(self, event: pygame.event.Event) -> None:
        errors = self._document_errors()
        if errors and event.type == pygame.QUIT:
            self.running = False
            return
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE:
            if self.space_pan_held:
                self.drag_start = None
            self.space_pan_held = False
            return
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE and not self.dialog:
            mouse_x, mouse_y = pygame.mouse.get_pos()
            on_canvas = SIDEBAR <= mouse_x < self.screen.get_width() - INSPECTOR and mouse_y >= 42
            if on_canvas and not self.palette_search_focus and self.inspector_focu
```

### FAILED: tests.test_presentation :: test_journal_hotkeys_navigation_and_screen_reader_field_notes

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'Coral Warden' in 'Expedition Journal. 2 of 64 discoveries recorded. Coral Coast. 2 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

```
def test_journal_hotkeys_navigation_and_screen_reader_field_notes():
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
        assert "Entry 2 of 11" in ui.narration_text()
        ui.handle_event(key(pygame.K_RIGHT))
        assert ui.journal_realm_index == 1
        assert ui.journal_scroll == 0
        assert "Sunken Ruins" in ui.narration_text()
    
        # A discovered entry exposes its field note and source domain to narration.
        ui.journal_realm_index = 0
        ui.journal_scroll = 3  # reef-crab is the fourth Coral Coast catalogue entry.
        ui.journal_species.add("reef-crab")
        spoken = ui.narration_text()
        assert "Sideways locomotion" in spoken
        assert "pubmed.ncbi.nlm.nih.gov" in spoken
    
        ui.journal_species.add("coral-warden")
        ui.journal_scroll = 4
        guardian_spoken = ui.narration_text()
>       assert "Coral Warden" in guardian_spoken
E       AssertionError: assert 'Coral Warden' in 'Expedition Journal. 2 of 64 discoveries recorded. Coral Coast. 2 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

tests\test_presentation.py:44: AssertionError
```

### FAILED: tests.test_presentation :: test_expedition_journal_uses_original_creature_and_guardian_sprite_sheets

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'coral-warden' in {}

```
def test_expedition_journal_uses_original_creature_and_guardian_sprite_sheets():
        import os
    
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        pygame.init()
        screen = pygame.Surface((960, 540))
        screen.fill((5, 37, 67))
        ui = Presentation()
        ui.mode = "journal"
        ui.journal_species.update({"reef-crab", "coral-warden"})
        font = pygame.font.Font(None, 26)
        small = pygame.font.Font(None, 20)
        title = pygame.font.Font(None, 38)
    
        # Reef crab maps to the original walker sheet in the species catalogue.
        ui.journal_scroll = 0
        ui._draw_journal(screen, title, font, small, (225, 240, 245), (90, 220, 195), (130, 155, 170))
        assert ui._journal_enemy_sheets is not None
        assert "walker" in ui._journal_enemy_sheets._frames, ui._journal_enemy_sheets.errors
        assert ui._journal_enemy_sheets._frames["walker"][0][0].get_bounding_rect().width > 0
    
        # The guardian entry uses the original Coral Warden boss sheet.
        screen.fill((5, 37, 67))
        ui.journal_scroll = 4
        ui._draw_journal(screen, title, font, small, (225, 240, 245), (90, 220, 195), (130, 155, 170))
        assert ui._journal_boss_sheets is not None
>       assert "coral-warden" in ui._journal_boss_sheets._frames
E       AssertionError: assert 'coral-warden' in {}
E        +  where {} = <orca_game.boss_sprites.BossSpriteSheets object at 0x000001B30898D510>._frames
E        +    where <orca_game.boss_sprites.BossSpriteSheets object at 0x000001B30898D510> = <orca_game.presentation.Presentation object at 0x000001B3089256D0>._journal_boss_sheets

tests\test_presentation.py:659: AssertionError
```

## Slowest tests

- 6.53s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 2.65s  tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit
- 1.72s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.69s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon
- 1.33s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes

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

