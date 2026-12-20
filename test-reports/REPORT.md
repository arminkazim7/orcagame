# Orca Adventure Pygame port test report

- Generated: 2026-12-20T18:49:04+00:00
- Commit: `336de65020254ccbe16f898f41d0cf7f50ca7a39` (`main`)
- Commit subject: Merge pull request #522 from arminkazim7/docs/consolidate-pygame-agents
- Total: 1778  ·  passed 1753  ·  failed 16  ·  errors 0  ·  skipped 9
- Result: **FAIL**

## Failures (16)

### FAILED: tests.test_campaign :: test_level_one_matches_authored_coral_coast_geometry

- Where: `tests.test_campaign`
- Message: AssertionError: assert 11 == 9

```
def test_level_one_matches_authored_coral_coast_geometry():
        level = create_campaign_level(1)
    
        assert level.id == "level-01"
        assert level.name == "Coral Coast — Dive 1"
        assert level.width == 4_800
        assert len(level.platforms) == 19
        assert len(level.hazards) == 2
>       assert len(level.decorations) == 9
E       AssertionError: assert 11 == 9
E        +  where 11 = len((Decoration(kind='coral', x=350, y=470, scale=1.2), Decoration(kind='coral', x=1510, y=470, scale=1.0), Decoration(kin...0), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...))
E        +    where (Decoration(kind='coral', x=350, y=470, scale=1.2), Decoration(kind='coral', x=1510, y=470, scale=1.0), Decoration(kin...0), Decoration(kind='coral-arch', x=680, y=470, scale=1.3), Decoration(kind='reef-fan', x=1450, y=470, scale=1.4), ...) = CampaignLevel(number=1, id='level-01', name='Coral Coast — Dive 1', world_id='coral-coast', world_name='Coral Coast', ...breath_profile=None, pressure_profile=None, gravity_fields=(), moving_platforms=(), kelp_fields=(), predator_prey=None).decorations

tests\test_campaign.py:14: AssertionError
```

### FAILED: tests.test_campaign :: test_kelp_forest_level_ten_static_layout_matches_authored_source

- Where: `tests.test_campaign`
- Message: AssertionError: assert {'badge-10', ...clam-10', ...} == {'badge-10', ...a-berry-10-1'}

```
def test_kelp_forest_level_ten_static_layout_matches_authored_source():
        level = create_campaign_level(10)
    
        assert level.id == "level-10"
        assert level.name == "Kelp Forest — Dive 1"
        assert level.world_id == "kelp-forest"
        assert level.world_name == "Kelp Forest"
        assert level.width == 4_800
        assert len(level.platforms) == 4
        assert len(level.hazards) == 3
        assert len(level.decorations) == 14
        assert len(level.enemy_spawn_points) == 4
        assert [platform.id for platform in level.platforms] == [
            "kelp-bank", "kelp-clearing", "forest-floor", "grove-exit"
        ]
        assert [(platform.x, platform.width) for platform in level.platforms] == [
            (0, 740), (900, 900), (1960, 820), (2940, 1860)
        ]
        assert [hazard.id for hazard in level.hazards] == [
            "thorn-root", "spore-vent", "thorn-bed"
        ]
        assert [point.platform_index for point in level.enemy_spawn_points] == [1, 1, 3, 3]
    
        items = {item.id: item for item in level.collectibles}
>       assert set(items) == {
            "sea-berry-10-1", "golden-krill-10-2", "bubble-shell-10-3",
            "life-10-4", "checkpoint-10-5", "badge-10"
        }
E       AssertionError: assert {'badge-10', ...clam-10', ...} == {'badge-10', ...a-berry-10-1'}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-10#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_campaign.py:203: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_keyboard_selection_nudge_copy_paste_and_delete

- Where: `tests.test_custom_level`
- Message: AssertionError: assert 6 == 8

```
def test_editor_keyboard_selection_nudge_copy_paste_and_delete() -> None:
        from orca_game.editor.app import Editor
    
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        editor.selected = None
        editor.selected_items = set()
        editor.clipboard = []
        editor.grid = 20
        editor.undo = []
        editor.redo = []
        editor.dirty = False
        editor.message = ""
        editor.select_all()
>       assert len(editor.selected_items) == 8
E       AssertionError: assert 6 == 8
E        +  where 6 = len({('collectibles', 0), ('decorations', 0), ('enemies', 0), ('hazards', 0), ('platforms', 0), ('platforms', 1)})
E        +    where {('collectibles', 0), ('decorations', 0), ('enemies', 0), ('hazards', 0), ('platforms', 0), ('platforms', 1)} = <orca_game.editor.app.Editor object at 0x000001D8204BBA50>.selected_items

tests\test_custom_level.py:609: AssertionError
```

### FAILED: tests.test_custom_level :: test_level_six_current_zones_are_extracted_and_state_gated

- Where: `tests.test_custom_level`
- Message: assert (0.0, 0.0) == (90.0, -12.0)

```
def test_level_six_current_zones_are_extracted_and_state_gated() -> None:
        authored = create_campaign_level(6)
        document = from_campaign_level(authored)
        zones = {zone["id"]: zone for zone in document["current_zones"]}
        assert set(zones) == {"colossus-upper-current", "colossus-lower-current"}
        assert zones["colossus-upper-current"]["requires"] == [{"id": "engine-valve-a", "state": True}]
        assert zones["colossus-lower-current"]["requires"] == [{"id": "engine-valve-b", "state": True}]
        level = to_campaign_level(loads_level(dumps_level(document)))
        assert level.current_zones == tuple(document["current_zones"])
        game = Game(custom_level=level, custom_objective={"type": "reach_exit"})
        game.player.x, game.player.y = 3300, 330
        game.puzzle.states["engine-valve-a"] = False
        game._update_custom_currents(game.player)
        assert (game.player.current_flow_x, game.player.current_flow_y) == (0.0, 0.0)
        game.puzzle.states["engine-valve-a"] = True
        game._update_custom_currents(game.player)
>       assert (game.player.current_flow_x, game.player.current_flow_y) == (90.0, -12.0)
E       assert (0.0, 0.0) == (90.0, -12.0)
E         
E         At index 0 diff: #x1B[0m#x1B[94m0.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[94m90.0#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_custom_level.py:1907: AssertionError
```

### FAILED: tests.test_custom_level :: test_editor_reverse_tab_cycle_starts_at_last_canvas_object

- Where: `tests.test_custom_level`
- Message: KeyError: 'surface_profile'

```
def test_editor_reverse_tab_cycle_starts_at_last_canvas_object() -> None:
        editor = Editor(create_window=False)
        editor.doc = sample_level()
        # Isolate this traversal contract from default anchors and geometry so
        # the rightmost authored object is unambiguous.
        for key in (
            "platforms", "hazards", "enemies", "collectibles", "decorations",
            "movable_objects", "movable_fields", "ecosystem_fields", "gravity_fields",
            "current_zones", "echo_surfaces", "kelp_fields", "moving_platforms",
        ):
            editor.doc[key] = []
        editor.doc["start"] = None
        editor.doc["exit"] = None
        editor.doc["boss"] = None
>       editor.doc["surface_profile"]["holes"] = []
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E       KeyError: 'surface_profile'

tests\test_custom_level.py:6470: KeyError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle

- Where: `tests.test_editor_native_profile_authoring`
- Message: KeyError: 'surface_profile'

```
def test_predator_prey_hunt_occluders_participate_in_keyboard_selection_cycle() -> None:
        editor = Editor(create_window=False)
        try:
            # Keep this focused on the two occluders, not unrelated starter objects.
            for key in (
                "platforms", "hazards", "enemies", "collectibles", "decorations",
                "puzzle_devices", "movable_objects", "movable_fields", "ecosystem_fields",
                "gravity_fields", "current_zones", "echo_surfaces", "kelp_fields",
                "moving_platforms",
            ):
                editor.doc[key] = []
            editor.doc["start"] = None
            editor.doc["exit"] = None
            editor.doc["boss"] = None
>           editor.doc["surface_profile"]["holes"] = []
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
E           KeyError: 'surface_profile'

tests\test_editor_native_profile_authoring.py:59: KeyError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_keyboard_selection_cycle_follows_horizontal_world_order_across_types

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert ('exit', 0) == ('hazards', 0)

```
def test_keyboard_selection_cycle_follows_horizontal_world_order_across_types() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["platforms"] = [{"id": "p1", "x": 300, "y": 300, "w": 120, "h": 20, "one_way": False, "angle": 0.0}]
            editor.doc["hazards"] = [{"id": "h1", "kind": "spikes", "x": 100, "y": 300, "w": 40, "h": 20}]
            editor.doc["enemies"] = [{"id": "e1", "type": "walker", "x": 400, "y": 260, "platform": "p1"}]
            editor.doc["collectibles"] = [{"id": "c1", "kind": "badge", "x": 200, "y": 260}]
    
            editor.selected = ("platforms", 0)
            editor.cycle_selection()
            assert editor.selected == ("enemies", 0)
            editor.cycle_selection()
>           assert editor.selected == ("hazards", 0)
E           AssertionError: assert ('exit', 0) == ('hazards', 0)
E             
E             At index 0 diff: #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mexit#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m != #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mhazards#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E             Use -v to get more diff

tests\test_editor_native_profile_authoring.py:89: AssertionError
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

tests\test_editor_native_profile_authoring.py:103: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\events.py:19: in handle
    self._handle_event(event)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001D822C87ED0>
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

tests\test_editor_native_profile_authoring.py:858: error
```

### FAILED: tests.test_editor_native_profile_authoring :: test_select_all_includes_native_profile_objects_and_anchors

- Where: `tests.test_editor_native_profile_authoring`
- Message: AssertionError: assert ('start', 0) in {('authored_puzzle_devices', 0), ('light_prisms', 0), ('platforms', 0), ('platforms', 1)}

```
def test_select_all_includes_native_profile_objects_and_anchors() -> None:
        editor = Editor(create_window=False)
        try:
            editor.doc["start"] = {"x": 120.0, "y": 180.0}
            editor.doc["authored_puzzle"] = {
                "devices": [{"id": "authored-device", "x": 420.0, "y": 180.0,
                             "w": 48.0, "h": 48.0}]
            }
            editor.doc["light_network"] = {
                "sources": [], "mirrors": [], "receivers": [],
                "prisms": [{"id": "prism-a", "x": 620.0, "y": 180.0,
                            "w": 36.0, "h": 36.0}],
            }
            editor.select_all()
>           assert ("start", 0) in editor.selected_items
E           AssertionError: assert ('start', 0) in {('authored_puzzle_devices', 0), ('light_prisms', 0), ('platforms', 0), ('platforms', 1)}
E            +  where {('authored_puzzle_devices', 0), ('light_prisms', 0), ('platforms', 0), ('platforms', 1)} = <orca_game.editor.app.Editor object at 0x000001D82292EC90>.selected_items

tests\test_editor_native_profile_authoring.py:881: AssertionError
```

### FAILED: tests.test_editor_native_profile_authoring :: test_light_prisms_support_complete_selection_copy_paste_and_delete

- Where: `tests.test_editor_native_profile_authoring`
- Message: IndexError: pop index out of range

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
            assert editor.selected == target
            editor.copy_selection()
            editor.paste_selection()
            prisms = editor.doc["light_network"]["prisms"]
            assert len(prisms) == 2
            assert prisms[1]["id"] != prisms[0]["id"]
            assert prisms[1]["x"] == prisms[0]["x"] + editor.grid
>           editor.delete_selection()

tests\test_editor_native_profile_authoring.py:909: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
orca_game\editor\editing.py:918: in delete_selection
    self._delete_selection_now(targets)
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001D822B32990>, targets = {('light_prisms', 1)}, detach = False

    def _delete_selection_now(self, targets: set[tuple[str, int]], *, detach: bool = False) -> None:
        removable = [(key, index) for key, index in targets
                     if isinstance(self.doc.get(key), list)
                     and 0 <= index < len(self.doc.get(key, []))]
        nested_keys = {
            "predator_prey_roster": "roster",
            "predator_prey_refuges": "refuges",
            "predator_prey_occluders": "occluders",
        }
        profile = self.doc.get("predator_prey", {})
        removable_nested = [
            (key, index) for key, index in targets
            if key in nested_keys and isinstance(profile, dict)
            and 0 <= index < len(profile.get(nested_keys[key], []))
        ]
        removable_surface_openings = [
            (key, index) for k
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

tests\test_editor_native_profile_authoring.py:1119: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001D8221B92D0>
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

tests\test_editor_native_profile_authoring.py:1215: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

self = <orca_game.editor.app.Editor object at 0x000001D822F78590>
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

### FAILED: tests.test_level_nineteen :: test_level_nineteen_matches_authored_rune_fjords_layout

- Where: `tests.test_level_nineteen`
- Message: AssertionError: assert {'badge-19', ...clam-19', ...} == {'badge-19', ...a-berry-19-1'}

```
def test_level_nineteen_matches_authored_rune_fjords_layout():
        level = create_campaign_level(19)
    
        assert level.id == "level-19"
        assert level.name == "Nordic Realms — Dive 1"
        assert level.world_id == "nordic-realms"
        assert level.world_name == "Nordic Realms"
        assert level.boss_id is None
        assert [(p.id, p.x, p.width) for p in level.platforms] == [
            ("fjord-shore", 0, 700),
            ("rune-bridge", 860, 880),
            ("frozen-rootway", 1900, 900),
            ("valhalla-road", 2960, 1840),
        ]
        assert [(h.id, h.kind, h.x) for h in level.hazards] == [
            ("rune-thorns", "spikes", 620),
            ("frost-geyser", "vent", 1510),
            ("broken-rune", "spikes", 2760),
        ]
        assert len(level.decorations) == 14
        assert [(p.x, p.y, p.platform_index) for p in level.enemy_spawn_points] == [
            (450, 255, 0), (2400, 260, 2), (3100, 330, 3), (4550, 310, 3)
        ]
        items = {item.id: item for item in level.collectibles}
>       assert set(items) == {
            "sea-berry-19-1", "golden-krill-19-2", "bubble-shell-19-3",
            "life-19-4", "checkpoint-19-5", "badge-19",
        }
E       AssertionError: assert {'badge-19', ...clam-19', ...} == {'badge-19', ...a-berry-19-1'}
E         
E         Extra items in the left set:
E         #x1B[0m#x1B[33m'#x1B[39;49;00m#x1B[33mpearl-clam-19#x1B[39;49;00m#x1B[33m'#x1B[39;49;00m#x1B[90m#x1B[39;49;00m
E         Use -v to get more diff

tests\test_level_nineteen.py:45: AssertionError
```

### FAILED: tests.test_presentation :: test_journal_hotkeys_navigation_and_screen_reader_field_notes

- Where: `tests.test_presentation`
- Message: AssertionError: assert 'Sideways locomotion' in 'Expedition Journal. 1 of 64 discoveries recorded. Coral Coast. 1 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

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
        ui.journal_scroll = 0
        ui.journal_species.add("reef-crab")
        spoken = ui.narration_text()
>       assert "Sideways locomotion" in spoken
E       AssertionError: assert 'Sideways locomotion' in 'Expedition Journal. 1 of 64 discoveries recorded. Coral Coast. 1 of 11 discoveries in this realm. Reward Coral Bloom:...near the creature to record it. Use left and right arrows for realms, up and down to browse entries, Escape for atlas.'

tests\test_presentation.py:38: AssertionError
```

### FAILED: tests.test_wp7_engine_hardening :: test_campaign_spawn_snapshot_matches_pre_editor_commit

- Where: `tests.test_wp7_engine_hardening`
- Message: NotADirectoryError: [WinError 267] The directory name is invalid

```
def test_campaign_spawn_snapshot_matches_pre_editor_commit() -> None:
        """Compare every campaign spawn against the reviewed authored-campaign baseline."""
        root = Path(__file__).resolve().parents[1]
        env = os.environ.copy()
        env.setdefault("SDL_VIDEODRIVER", "dummy")
        env.setdefault("SDL_AUDIODRIVER", "dummy")
        script = r"""
    import json
    from orca_game.enemies import WalkerSystem
    from orca_game.world import create_campaign_level
    result = {}
    for difficulty in ("easy", "hard"):
        for number in range(1, 22):
            system = WalkerSystem(create_campaign_level(number), difficulty=difficulty)
            result[f"{number}:{difficulty}"] = [
                {
                    "type": enemy.type,
                    "x": round(enemy.x, 6),
                    "y": round(enemy.y, 6),
                    "patrol_min": round(enemy.patrol_min, 6),
                    "patrol_max": round(enemy.patrol_max, 6),
                }
                for enemy in system.enemies
            ]
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    """
        with tempfile.TemporaryDirectory(prefix="orca-pre-editor-") as directory:
            baseline = Path(directory) / "baseline"
            subprocess.run(
                ["git", "worktree", "add", "--detach", str(baseline), PRE_EDITOR_COMMIT],
                cwd=root, check=True, capture_output=True, text=True,
            )
            try:
>               completed = subprocess.run(
                    [sys.executable, "-c", script],
                    cwd=baseline / "ports" / "pygame",
                    env=env, check=True, capture_output=True, text=True,
                )

tests\test_wp7_engine_hardening.py:76: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0\Lib\subprocess.py:548: in run
    with Popen(*popenargs, **kwargs) as process:
         ^^^^^^^^^^^^^^^^^^^^^^^^^^^
C:\Program Files\WindowsApps\PythonSoftwareFoundation.Python.3.11_3.11.2544.0_x64__qbz5n2kfra8p0\Lib\subprocess.py:1026: in __init__
    self._execute_child(args, executable, preexec_fn, close_fds,
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
```

## Slowest tests

- 4.50s  tests.test_rendering_parity :: test_friendly_ambient_creatures_render_in_all_seven_worlds
- 2.63s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[campaign]
- 1.61s  tests.test_editor_smoke :: test_editor_document_fuzz_is_readable_and_never_crashes
- 1.49s  tests.test_editor_smoke :: test_real_editor_and_custom_runtime_smoke[examples]
- 1.43s  tests.test_custom_level :: test_every_editor_palette_item_has_a_procedural_icon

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

